#!/usr/bin/env python3
"""Adversarial doctor checks for resealed learning-loop authority."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import atomic_write_json, seal_artifact
from qa_harness_lib.memory.doctor import diagnose_memory
from qa_harness_lib.memory.doctor_retention import diagnose_retention
from scripts.tests.unit.test_memory_review_cli_v2 import (
    _approval,
    _invoke,
    _review_ready,
)
from scripts.tests.unit.test_memory_run_finalization_v2 import _prepared, _read


class MemoryDoctorAuthorityV2Tests(unittest.TestCase):
    def test_reviewed_clean_run_without_triage_has_healthy_retention(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary), triage_absent=True)
            run_dir = value["run_dir"]
            self.assertFalse((run_dir / "triage.json").exists())
            code, _, errors = _invoke(value, _approval(value))
            self.assertEqual(0, code, errors)

            diagnosis = diagnose_memory(
                run_dir.parents[2], run_id=value["plan"]["run_id"]
            )
            retention = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "retention"
            )
            review = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "review"
            )
            self.assertEqual(
                {
                    "check_id": "retention",
                    "status": "pass",
                    "code": "LEARNING_RETENTION_COMPLETE",
                    "next_action": "none",
                },
                retention,
            )
            self.assertEqual("pass", review["status"])
            self.assertEqual("MEMORY_REVIEW_COMPLETE", review["code"])

    def test_reviewed_run_with_malformed_supplied_triage_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary), triage_absent=True)
            run_dir = value["run_dir"]
            code, _, errors = _invoke(value, _approval(value))
            self.assertEqual(0, code, errors)
            atomic_write_json(run_dir / "triage.json", {"malformed": True})

            checks = diagnose_retention(
                run_dir,
                value["session"],
                value["plan"],
                value["selection"],
                value["packet_index"],
                value["feedback"],
            )
            retention = next(
                item
                for item in checks
                if item["check_id"] == "retention"
            )
            self.assertEqual("fail", retention["status"])
            self.assertEqual("VALIDATION_ERROR", retention["code"])
            self.assertEqual("memory-doctor", retention["next_action"])

            diagnosis = diagnose_memory(
                run_dir.parents[2], run_id=value["plan"]["run_id"]
            )
            feedback = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "feedback"
            )
            self.assertEqual("unhealthy", diagnosis["status"])
            self.assertEqual("fail", feedback["status"])
            self.assertEqual("VALIDATION_ERROR", feedback["code"])

    def test_doctor_rejects_resealed_noncanonical_recall_query(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            learning_dir = value["run_dir"] / "learning"
            query = _read(learning_dir / "plan-query.json")
            query_value = {
                key: item for key, item in query.items() if key != "content_digest"
            }
            query_value["selectors"]["terms"] = ["unplanned-selector"]
            query = seal_artifact(query_value)
            atomic_write_json(learning_dir / "plan-query.json", query)

            results = _read(learning_dir / "plan-results.json")
            results = seal_artifact(
                {
                    **{
                        key: item
                        for key, item in results.items()
                        if key != "content_digest"
                    },
                    "query_digest": query["content_digest"],
                }
            )
            atomic_write_json(learning_dir / "plan-results.json", results)
            selection = _read(learning_dir / "selection.json")
            selection = seal_artifact(
                {
                    **{
                        key: item
                        for key, item in selection.items()
                        if key != "content_digest"
                    },
                    "query_digest": query["content_digest"],
                    "results_digest": results["content_digest"],
                }
            )
            atomic_write_json(learning_dir / "selection.json", selection)
            impact = _read(learning_dir / "plan-impact.json")
            impact = seal_artifact(
                {
                    **{
                        key: item
                        for key, item in impact.items()
                        if key != "content_digest"
                    },
                    "query_digest": query["content_digest"],
                    "results_digest": results["content_digest"],
                    "selection_digest": selection["content_digest"],
                }
            )
            atomic_write_json(learning_dir / "plan-impact.json", impact)

            diagnosis = diagnose_memory(
                value["run_dir"].parents[2], run_id=value["plan"]["run_id"]
            )
            recall = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "recall"
            )
            self.assertEqual("fail", recall["status"])
            self.assertEqual("LEARNING_FINALIZATION_QUERY_MISMATCH", recall["code"])

    def test_doctor_rejects_resealed_feedback_without_ledger_semantics(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            path = value["run_dir"] / "learning" / "feedback.json"
            original = _read(path)
            invalid_entries = []
            not_exercised = copy.deepcopy(original["entries"])
            not_exercised[0]["use"] = "not-exercised"
            invalid_entries.append(not_exercised)
            fabricated = copy.deepcopy(original["entries"])
            fabricated[0]["attempt_ids"] = ["fabricated-attempt"]
            invalid_entries.append(fabricated)

            for entries in invalid_entries:
                feedback = {
                    key: item
                    for key, item in original.items()
                    if key != "content_digest"
                }
                feedback["entries"] = entries
                atomic_write_json(path, seal_artifact(feedback))
                diagnosis = diagnose_memory(
                    value["run_dir"].parents[2],
                    run_id=value["plan"]["run_id"],
                )
                check = next(
                    item
                    for item in diagnosis["checks"]
                    if item["check_id"] == "feedback"
                )
                self.assertEqual("fail", check["status"])
                self.assertEqual("start-new-run", check["next_action"])


if __name__ == "__main__":
    unittest.main()
