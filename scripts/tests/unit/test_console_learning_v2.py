#!/usr/bin/env python3
"""Deterministic known-console annotation tests for learning v2."""

from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory.configuration import (
    build_unconfigured_learning_session,
)
from qa_harness_lib.memory.doctor import _run_lifecycle_checks

from scripts.tests.unit.test_console_observations import console_observations_fixture
from scripts.tests.unit.test_memory_retrieval import memory_record
from scripts.tests.unit.test_peer_learning_v2 import (
    NAMESPACE,
    learning_plan,
    learning_session,
)


AS_OF = "2026-09-10T12:00:00Z"
EVALUATED_AT = "2026-09-10T12:01:00Z"


def observations(plan: dict, *, message: str = "ResizeObserver loop completed.") -> dict:
    value = console_observations_fixture(plan=plan, message=message)
    value["schema_version"] = qh.MEMORY_SCHEMA_VERSION
    value["namespace"] = copy.deepcopy(NAMESPACE)
    return qh.seal_artifact(value)


def selection(
    plan: dict,
    *,
    as_of: str = AS_OF,
    records: list[dict] | None = None,
) -> dict:
    selected_records = records or [memory_record("known-console-noise", plan)]
    matches = [
        {
            "rank": index,
            "score": 9000 - index,
            "audience": "specialist",
            "qualification": "exact",
            "matched_selectors": ["case_ids"],
            "target_case_ids": ["checkout.rapid-submit.desktop"],
            "record": record,
        }
        for index, record in enumerate(selected_records, start=1)
    ]
    rows = [
        {
            "case_id": case["case_id"],
            "memories": (
                matches if case["case_id"] == "checkout.rapid-submit.desktop" else []
            ),
        }
        for case in sorted(plan["coverage"], key=lambda item: item["case_id"])
    ]
    value = qh.seal_artifact(
        {
            "schema_version": qh.MEMORY_SCHEMA_VERSION,
            "kind": "memory-selection",
            "run_id": plan["run_id"],
            "namespace": copy.deepcopy(NAMESPACE),
            "plan_digest": qh.document_digest(plan),
            "results_digest": qh.document_digest({"results": "test"}),
            "query_digest": qh.document_digest({"query": "test"}),
            "catalog_digest": qh.document_digest({"catalog": "test"}),
            "intake_digest": qh.document_digest(plan["contract"]["intake"]),
            "status": "matched",
            "evaluated_at": as_of,
            "authority": "advisory-only",
            "satisfies_current_run_evidence": False,
            "selections": rows,
            "lead_only_matches": [],
        }
    )
    return qh.validate_memory_artifact(value, "memory-selection", plan=plan)


class ConsoleLearningV2Tests(unittest.TestCase):
    def test_exact_known_noise_is_annotated_without_suppressing_fresh_evidence(self) -> None:
        plan = learning_plan()
        session = learning_session(plan, as_of=AS_OF)
        source = observations(plan)
        memory = selection(plan)

        first = qh.build_console_annotations(
            plan,
            session,
            source,
            memory,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )
        second = qh.build_console_annotations(
            plan,
            session,
            source,
            memory,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )

        self.assertEqual(first, second)
        self.assertTrue(first["fresh_evidence_preserved"])
        self.assertFalse(first["suppresses_current_run_evidence"])
        annotation = first["annotations"][0]
        self.assertEqual("known-console-noise", annotation["status"])
        self.assertEqual(
            source["observations"][0]["evidence_ids"], annotation["evidence_ids"]
        )
        self.assertEqual(
            memory["selections"][0]["memories"][0]["record"]["memory_id"],
            annotation["memory_id"],
        )
        qh.validate_console_annotations(first, plan, session, source, memory)

    def test_changed_context_and_expired_authority_remain_unexplained(self) -> None:
        plan = learning_plan()
        session = learning_session(plan, as_of=AS_OF)
        memory = selection(plan)

        changed = observations(plan, message="ResizeObserver loop limit exceeded.")
        annotation = qh.build_console_annotations(
            plan,
            session,
            changed,
            memory,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )["annotations"][0]
        self.assertEqual("unexplained-console", annotation["status"])
        self.assertIsNone(annotation["memory_id"])

        too_many = observations(plan)
        too_many["observations"][0]["occurrence_count"] = 3
        too_many = qh.seal_artifact(too_many)
        annotation = qh.build_console_annotations(
            plan,
            session,
            too_many,
            memory,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )["annotations"][0]
        self.assertEqual("unexplained-console", annotation["status"])

        expired_as_of = "2026-10-05T12:00:00Z"
        expired = qh.build_console_annotations(
            plan,
            learning_session(plan, as_of=expired_as_of),
            observations(plan),
            selection(plan, as_of=expired_as_of),
            as_of=expired_as_of,
            evaluated_at="2026-10-05T12:01:00Z",
        )["annotations"][0]
        self.assertEqual("unexplained-console", expired["status"])

    def test_tampered_ambiguous_and_snapshot_mismatch_fail_closed(self) -> None:
        plan = learning_plan()
        session = learning_session(plan, as_of=AS_OF)
        source = observations(plan)
        memory = selection(plan)
        artifact = qh.build_console_annotations(
            plan,
            session,
            source,
            memory,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )
        artifact["annotations"][0]["memory_record_digest"] = "sha256:" + "f" * 64
        artifact = qh.seal_artifact(artifact)
        with self.assertRaisesRegex(qh.HarnessError, "deterministic authority"):
            qh.validate_console_annotations(artifact, plan, session, source, memory)

        duplicate = memory_record("known-console-noise", plan, suffix="b")
        with self.assertRaisesRegex(qh.HarnessError, "multiple known-noise"):
            qh.build_console_annotations(
                plan,
                session,
                source,
                selection(
                    plan,
                    records=[memory_record("known-console-noise", plan), duplicate],
                ),
                as_of=AS_OF,
                evaluated_at=EVALUATED_AT,
            )

        with self.assertRaisesRegex(qh.HarnessError, "memory selection"):
            qh.build_console_annotations(
                plan,
                learning_session(plan, as_of="2026-09-10T11:59:00Z"),
                source,
                memory,
                as_of="2026-09-10T11:59:00Z",
                evaluated_at=EVALUATED_AT,
            )

    def test_cross_run_off_still_classifies_fresh_console_for_same_run_peers(self) -> None:
        plan = learning_plan()
        session = learning_session(plan, mode="off", as_of=AS_OF)
        source = observations(plan, message="ResizeObserver loop limit exceeded.")

        first = qh.build_console_annotations(
            plan,
            session,
            source,
            None,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )
        second = qh.build_console_annotations(
            plan,
            session,
            source,
            None,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )

        self.assertEqual(first, second)
        self.assertIsNone(first["memory_selection_digest"])
        self.assertEqual("unexplained-console", first["annotations"][0]["status"])
        self.assertIsNone(first["annotations"][0]["memory_id"])
        qh.validate_console_annotations(first, plan, session, source, None)

        with self.assertRaisesRegex(qh.HarnessError, "disabled cross-run memory"):
            qh.build_console_annotations(
                plan,
                session,
                source,
                selection(plan),
                as_of=AS_OF,
                evaluated_at=EVALUATED_AT,
            )

        with self.assertRaisesRegex(qh.HarnessError, "persisted memory selection"):
            qh.build_console_annotations(
                plan,
                learning_session(plan, as_of=AS_OF),
                source,
                None,
                as_of=AS_OF,
                evaluated_at=EVALUATED_AT,
            )

    def test_unconfigured_session_classifies_console_without_namespace_authority(self) -> None:
        plan = learning_plan()
        session = build_unconfigured_learning_session(
            plan["run_id"], as_of=AS_OF
        )
        source = observations(plan, message="ResizeObserver loop limit exceeded.")

        first = qh.build_console_annotations(
            plan,
            session,
            source,
            None,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )
        second = qh.build_console_annotations(
            plan,
            session,
            source,
            None,
            as_of=AS_OF,
            evaluated_at=EVALUATED_AT,
        )

        self.assertEqual(first, second)
        self.assertEqual(source["namespace"], first["namespace"])
        self.assertIsNone(first["memory_selection_digest"])
        self.assertEqual("unexplained-console", first["annotations"][0]["status"])
        qh.validate_console_annotations(first, plan, session, source, None)

        with tempfile.TemporaryDirectory() as temporary:
            run_dir = Path(temporary)
            annotation_dir = run_dir / "learning" / "console-annotations"
            annotation_dir.mkdir(parents=True)
            source_key = first["source_observations_digest"].split(":", 1)[1]
            qh.atomic_write_json(annotation_dir / f"{source_key}.json", first)
            checks = _run_lifecycle_checks(run_dir, session)
        self.assertEqual("disabled", checks[0]["status"])
        self.assertEqual("LEARNING_SESSION_UNCONFIGURED", checks[0]["code"])


if __name__ == "__main__":
    unittest.main()
