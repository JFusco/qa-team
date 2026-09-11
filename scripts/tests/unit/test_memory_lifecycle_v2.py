#!/usr/bin/env python3
"""Focused deterministic run-lifecycle tests for learning memory v2."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError, document_digest
from qa_harness_lib.memory.configuration import enable_memory
from qa_harness_lib.memory.constants import MEMORY_SCHEMA_VERSION
from qa_harness_lib.memory.lifecycle import (
    MAINTENANCE_RELATIVE_PATH,
    MAPPER_QUERY_RELATIVE_PATH,
    MAPPER_RESULTS_RELATIVE_PATH,
    MEMORY_SELECTION_RELATIVE_PATH,
    PLAN_IMPACT_RELATIVE_PATH,
    PLAN_QUERY_RELATIVE_PATH,
    PLAN_RESULTS_RELATIVE_PATH,
    initialize_run_learning,
    load_run_learning_session,
    recall_mapper_memory,
    recall_plan_memory,
    validate_memory_plan_impact,
)
from qa_harness_lib.orchestration.storage import initialize_run_layout

from scripts.tests.unit.harness_plan_fixtures import plan_fixture

AS_OF = "2026-09-10T14:00:00Z"
RUN_ID = "checkout-run-001"


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _workspace(root: Path) -> Path:
    subprocess.run(
        ["git", "init", "--quiet", str(root)],
        check=True,
        capture_output=True,
        text=True,
    )
    (root / ".gitignore").write_text(".qa/\n", encoding="utf-8")
    return root


def _run(root: Path, *, configured: bool) -> Path:
    workspace = _workspace(root)
    if configured:
        enable_memory(
            workspace,
            mode="read-write",
            namespace_id="checkout-staging",
            application="Checkout",
            environment_class="staging",
        )
    return initialize_run_layout(workspace, RUN_ID)["run_dir"]


class MemoryLifecycleV2Tests(unittest.TestCase):
    def test_unconfigured_run_freezes_explicit_disabled_session(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = _run(workspace, configured=False)

            session, maintenance = initialize_run_learning(
                workspace,
                run_dir,
                RUN_ID,
                as_of=AS_OF,
            )

            self.assertIsNone(maintenance)
            self.assertEqual(MEMORY_SCHEMA_VERSION, session["schema_version"])
            self.assertEqual("off", session["effective_mode"])
            self.assertEqual("memory-not-configured", session["reason"])
            self.assertNotIn("next_action", session)
            self.assertEqual(AS_OF, session["as_of"])
            self.assertNotIn("config_digest", session)
            self.assertNotIn("namespace", session)
            self.assertEqual(session, load_run_learning_session(run_dir))
            self.assertFalse((run_dir / MAINTENANCE_RELATIVE_PATH).exists())
            plan = plan_fixture(mode="off")
            self.assertIsNone(
                recall_mapper_memory(run_dir, plan["contract"]["intake"])
            )
            self.assertIsNone(recall_plan_memory(run_dir, plan))

    def test_enabled_initialization_prunes_once_at_exact_run_start(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = _run(workspace, configured=True)

            session, maintenance = initialize_run_learning(
                workspace,
                run_dir,
                RUN_ID,
                as_of=AS_OF,
            )
            session_bytes = (run_dir / "learning/session.json").read_bytes()
            maintenance_bytes = (
                run_dir / MAINTENANCE_RELATIVE_PATH
            ).read_bytes()

            self.assertEqual("read-write", session["effective_mode"])
            self.assertEqual("memory-prune", maintenance["kind"])
            self.assertEqual(AS_OF, maintenance["as_of"])
            self.assertEqual(0, maintenance["generation_before"])
            self.assertEqual(0, maintenance["generation_after"])
            self.assertEqual([], maintenance["pruned"])
            with mock.patch(
                "qa_harness_lib.memory.lifecycle.prune_memory"
            ) as prune:
                repeated = initialize_run_learning(
                    workspace,
                    run_dir,
                    RUN_ID,
                    as_of=AS_OF,
                )
            prune.assert_not_called()
            self.assertEqual((session, maintenance), repeated)
            self.assertEqual(
                session_bytes, (run_dir / "learning/session.json").read_bytes()
            )
            self.assertEqual(
                maintenance_bytes,
                (run_dir / MAINTENANCE_RELATIVE_PATH).read_bytes(),
            )

    def test_narrowed_read_only_initialization_never_mutates_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = _run(workspace, configured=True)

            with mock.patch(
                "qa_harness_lib.memory.lifecycle.prune_memory"
            ) as prune:
                session, maintenance = initialize_run_learning(
                    workspace,
                    run_dir,
                    RUN_ID,
                    as_of=AS_OF,
                    requested_mode="read-only",
                )

            prune.assert_not_called()
            self.assertEqual("read-only", session["effective_mode"])
            self.assertIsNone(maintenance)
            self.assertFalse((run_dir / MAINTENANCE_RELATIVE_PATH).exists())

    def test_mapper_recall_is_bounded_and_byte_immutable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = _run(workspace, configured=True)
            initialize_run_learning(
                workspace,
                run_dir,
                RUN_ID,
                as_of=AS_OF,
            )
            intake = plan_fixture(mode="off")["contract"]["intake"]

            results = recall_mapper_memory(run_dir, intake)
            query_path = run_dir / MAPPER_QUERY_RELATIVE_PATH
            results_path = run_dir / MAPPER_RESULTS_RELATIVE_PATH
            query = _read(query_path)

            self.assertEqual("mapper", query["phase"])
            self.assertEqual(AS_OF, query["as_of"])
            self.assertEqual(
                {"max_bytes": 24576, "per_kind": 5, "total": 5},
                query["limits"],
            )
            self.assertEqual(["workflow"], query["selectors"]["memory_kinds"])
            self.assertEqual("empty-catalog", results["status"])
            self.assertEqual(query["content_digest"], results["query_digest"])
            results_bytes = results_path.read_bytes()
            query_path.write_bytes(query_path.read_bytes() + b" \n")
            with self.assertRaises(HarnessError) as raised:
                recall_mapper_memory(run_dir, intake)
            self.assertEqual(
                "LEARNING_ARTIFACT_ENCODING_INVALID",
                raised.exception.error_code,
            )
            self.assertEqual(results_bytes, results_path.read_bytes())

    def test_plan_recall_persists_fresh_selection_and_sealed_impact(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = _run(workspace, configured=True)
            session, _ = initialize_run_learning(
                workspace,
                run_dir,
                RUN_ID,
                as_of=AS_OF,
            )
            plan = plan_fixture(mode="off")
            recall_mapper_memory(run_dir, plan["contract"]["intake"])

            selection = recall_plan_memory(run_dir, plan)
            query = _read(run_dir / PLAN_QUERY_RELATIVE_PATH)
            results = _read(run_dir / PLAN_RESULTS_RELATIVE_PATH)
            stored_selection = _read(run_dir / MEMORY_SELECTION_RELATIVE_PATH)
            impact_path = run_dir / PLAN_IMPACT_RELATIVE_PATH
            impact = _read(impact_path)

            self.assertEqual("plan", query["phase"])
            self.assertEqual(AS_OF, query["as_of"])
            self.assertEqual(document_digest(plan), query["plan_digest"])
            self.assertEqual(
                {"max_bytes": 65536, "per_kind": 10, "total": 40},
                query["limits"],
            )
            self.assertEqual(len(plan["coverage"]), len(query["case_selectors"]))
            self.assertEqual("no-memory", selection["status"])
            self.assertEqual(selection, stored_selection)
            self.assertEqual(selection["content_digest"], impact["selection_digest"])
            self.assertEqual(results["catalog_digest"], impact["catalog_digest"])
            self.assertEqual(session["content_digest"], impact["session_digest"])
            self.assertEqual(AS_OF, impact["evaluated_at"])
            self.assertEqual(
                {
                    "case_count": len(plan["coverage"]),
                    "cases_with_memory": 0,
                    "effect_count": 0,
                    "focused_retest_effect_count": 0,
                    "lead_only_record_count": 0,
                    "specialist_binding_count": 0,
                    "unique_record_count": 0,
                },
                impact["counts"],
            )
            validate_memory_plan_impact(
                impact,
                session=session,
                plan=plan,
                query=query,
                results=results,
                selection=selection,
            )
            impact_bytes = impact_path.read_bytes()
            self.assertEqual(selection, recall_plan_memory(run_dir, plan))
            self.assertEqual(impact_bytes, impact_path.read_bytes())


if __name__ == "__main__":
    unittest.main()
