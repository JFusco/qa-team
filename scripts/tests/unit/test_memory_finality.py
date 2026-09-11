#!/usr/bin/env python3
"""Exact final-report authority tests for cross-run QA memory."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
import qa_harness_lib.memory.run_finalization as run_finalization_module
from qa_harness_lib.core import EXIT_VALIDATION, HarnessError

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_binding import materialize_canonical_learning_run
from scripts.tests.unit.test_memory_cli import AS_OF, run_cli, write_json
from scripts.tests.unit.test_memory_promotion import (
    init_memory,
    materialize_completed_run,
)
from scripts.tests.unit.test_memory_retrieval import (
    memory_record,
)


class MemoryFinalityTests(unittest.TestCase):
    def _assert_no_post_final_learning_artifacts(self, run_dir: Path) -> None:
        for name in (
            "candidates.json",
            "contradiction-quarantine.json",
            "promotion.json",
            "review-queue.json",
            "report.json",
        ):
            self.assertFalse((run_dir / "learning" / name).exists(), name)

    def test_finalize_and_memory_share_exact_report_rederivation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run", functional_pass=True)

            reproduced_path = root / "reproduced-report.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--out",
                str(reproduced_path),
            )
            self.assertEqual(qh.FINAL_PASS, code, error)
            self.assertEqual(
                run["report_value"],
                json.loads(reproduced_path.read_text(encoding="utf-8")),
            )

            memory_dir = root / "memory"
            init_memory(memory_dir)
            candidates_path = root / "memory-candidates.json"
            canonical_arguments = (
                "memory-candidates",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--evaluated-at",
                AS_OF,
            )
            code, _, error = run_cli(
                *canonical_arguments,
                "--report",
                str(run["report"]),
                "--out",
                str(candidates_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            forged = copy.deepcopy(run["report_value"])
            forged["cleanup_status"] = "incomplete"
            forged_path = write_json(root / "forged-report.json", forged)
            rejected_path = root / "rejected-candidates.json"
            code, _, error = run_cli(
                *canonical_arguments,
                "--report",
                str(forged_path),
                "--out",
                str(rejected_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_FINAL_REPORT_MISMATCH", error[-1]["error"]["code"]
            )
            self.assertFalse(rejected_path.exists())

    def test_stable_finalization_materializes_the_guarded_learning_chain(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            run = materialize_canonical_learning_run(
                root / "workspace",
                plan=plan,
                records=[memory_record("workflow", plan)],
                functional_pass=True,
            )
            report_path = run["run_dir"] / "report.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--learning-evaluated-at",
                AS_OF,
                "--out",
                str(report_path),
            )
            self.assertEqual(qh.FINAL_PASS, code, error)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual("partial", report["learning"]["status"])
            self.assertEqual("memory-review", report["learning"]["next_action"])
            self.assertEqual("read-write", report["learning"]["effective_mode"])
            self.assertEqual(AS_OF, report["learning"]["as_of"])
            self.assertNotIn("memory", report)

            expected = {
                "candidates.json": "memory-candidates",
                "contradiction-quarantine.json": "memory-contradiction-quarantine",
                "promotion.json": "memory-promotion",
                "review-queue.json": "memory-review-queue",
                "report.json": "learning-report",
            }
            artifacts = {}
            for name, kind in expected.items():
                path = run["run_dir"] / "learning" / name
                self.assertTrue(path.is_file(), name)
                artifact = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(qh.MEMORY_SCHEMA_VERSION, artifact["schema_version"])
                self.assertEqual(kind, artifact["kind"])
                self.assertEqual(plan["run_id"], artifact["run_id"])
                qh.verify_artifact_seal(artifact, name)
                artifacts[name] = artifact

            self.assertEqual(
                artifacts["candidates.json"]["content_digest"],
                artifacts["promotion.json"]["candidates_digest"],
            )
            self.assertEqual(
                artifacts["candidates.json"]["content_digest"],
                artifacts["review-queue.json"]["candidates_digest"],
            )
            self.assertEqual(
                artifacts["review-queue.json"]["content_digest"],
                artifacts["report.json"]["review_queue_digest"],
            )
            self.assertEqual(
                artifacts["promotion.json"]["content_digest"],
                artifacts["report.json"]["promotion_digest"],
            )
            self.assertEqual(AS_OF, artifacts["promotion.json"]["evaluated_at"])
            self.assertEqual(AS_OF, artifacts["report.json"]["evaluated_at"])
            self.assertEqual(
                report["learning"]["status"], artifacts["report.json"]["status"]
            )
            self.assertEqual(
                report["learning"]["next_action"],
                artifacts["report.json"]["next_action"],
            )

    def test_finalize_retry_projects_from_sealed_pre_mutation_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            run = materialize_canonical_learning_run(
                root / "workspace",
                plan=plan,
                records=[memory_record("workflow", plan)],
                functional_pass=True,
            )
            report_path = run["run_dir"] / "report.json"
            catalog_path = run["memory_dir"] / "checkout-staging" / "catalog.json"
            arguments = (
                "finalize",
                "--plan", str(run["plan"]),
                "--ledger", str(run["ledger"]),
                "--handoffs-dir", str(run["handoffs_dir"]),
                "--triage", str(run["triage"]),
                "--manifest", str(run["manifest"]),
                "--learning-evaluated-at", AS_OF,
                "--out", str(report_path),
            )
            original = run_finalization_module.promote_memory

            def crash(*args: Any, **kwargs: Any) -> dict[str, Any]:
                original(*args, **kwargs)
                raise HarnessError(
                    EXIT_VALIDATION,
                    "INJECTED_FINALIZE_CRASH",
                    "injected after catalog mutation",
                )

            with patch.object(
                run_finalization_module, "promote_memory", side_effect=crash
            ):
                first = run_cli(*arguments)

            self.assertEqual(run["baseline_exit_code"], first[0], first[2])
            self.assertEqual(
                "blocked",
                json.loads(report_path.read_text(encoding="utf-8"))["learning"]["status"],
            )
            transaction = run["run_dir"] / "learning" / "finalization-transaction.json"
            self.assertTrue(transaction.is_file())
            catalog_after_crash = catalog_path.read_bytes()

            retried = run_cli(*arguments)

            self.assertEqual(run["baseline_exit_code"], retried[0], retried[2])
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual("partial", report["learning"]["status"])
            self.assertEqual("memory-review", report["learning"]["next_action"])
            self.assertEqual(catalog_after_crash, catalog_path.read_bytes())
            candidates = json.loads(
                (run["run_dir"] / "learning" / "candidates.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(
                qh.document_digest(report),
                candidates["authority_digests"]["report"],
            )

    def test_missing_learning_time_blocks_learning_but_preserves_product_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            run = materialize_canonical_learning_run(
                root / "workspace",
                plan=plan,
                records=[memory_record("workflow", plan)],
                functional_pass=True,
            )
            catalog_path = run["memory_dir"] / "checkout-staging" / "catalog.json"
            catalog_before = catalog_path.read_bytes()
            report_path = run["run_dir"] / "report.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--out",
                str(report_path),
            )
            self.assertEqual(run["baseline_exit_code"], code, error)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(
                run["baseline_report_value"]["verdict"], report["verdict"]
            )
            self.assertEqual("blocked", report["learning"]["status"])
            self.assertEqual("memory-doctor", report["learning"]["next_action"])
            self.assertEqual(catalog_before, catalog_path.read_bytes())
            self._assert_no_post_final_learning_artifacts(run["run_dir"])

    def test_noncanonical_report_path_blocks_learning_but_preserves_product_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            run = materialize_canonical_learning_run(
                root / "workspace",
                plan=plan,
                records=[memory_record("workflow", plan)],
                functional_pass=True,
            )
            catalog_path = run["memory_dir"] / "checkout-staging" / "catalog.json"
            catalog_before = catalog_path.read_bytes()
            report_path = root / "noncanonical-report.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--learning-evaluated-at",
                AS_OF,
                "--out",
                str(report_path),
            )
            self.assertEqual(run["baseline_exit_code"], code, error)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(
                run["baseline_report_value"]["verdict"], report["verdict"]
            )
            self.assertEqual("blocked", report["learning"]["status"])
            self.assertEqual("memory-doctor", report["learning"]["next_action"])
            self.assertEqual(catalog_before, catalog_path.read_bytes())
            self._assert_no_post_final_learning_artifacts(run["run_dir"])


if __name__ == "__main__":
    unittest.main()
