#!/usr/bin/env python3
"""Focused post-finalization learning reducer tests for memory v2."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
import qa_harness_lib.memory.run_finalization as run_finalization_module
from qa_harness_lib.core import (
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    document_digest,
    seal_artifact,
)
from qa_harness_lib.memory.configuration import (
    LEARNING_CANDIDATES_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    enable_memory,
)
from qa_harness_lib.memory.candidates import derive_memory_candidates
from qa_harness_lib.memory.doctor import diagnose_memory
from qa_harness_lib.memory.run_finalization import (
    finalize_run_learning,
    project_final_report_learning,
)
from qa_harness_lib.memory.run_finalization_artifacts import (
    CONTRADICTION_QUARANTINE_RELATIVE_PATH,
    validate_contradiction_quarantine,
)
from scripts.tests.unit.memory_run_finalization_fixtures import (
    EVALUATED_AT,
    finalize_prepared_run as _reduce,
    prepared_finalization_run as _prepared,
    read_json as _read,
)


class MemoryRunFinalizationV2Tests(unittest.TestCase):
    def test_review_reason_codes_ignore_candidate_prose(self) -> None:
        candidate = {
            "candidate_id": "qamc-projection-test",
            "memory_id": "qam-projection-test",
            "memory_kind": "flaky-path",
            "review_required": True,
            "reason": "contradiction injected as arbitrary prose",
        }
        queue = {
            "held": [
                {
                    "candidate_id": candidate["candidate_id"],
                    "trigger": "review-required",
                }
            ]
        }
        first = run_finalization_module._projected_learning_fields(
            {"candidates": [candidate]}, queue, set()
        )
        changed = run_finalization_module._projected_learning_fields(
            {"candidates": [{**candidate, "reason": "unrelated words"}]},
            queue,
            set(),
        )

        self.assertEqual(first, changed)
        self.assertEqual(["guarded-candidate"], first["review_reason_codes"])
        contradicted = run_finalization_module._projected_learning_fields(
            {"candidates": [candidate]}, queue, {candidate["memory_id"]}
        )
        self.assertEqual(
            ["contradicted-delivery"], contradicted["review_reason_codes"]
        )

    def test_retry_recovers_crash_after_catalog_transition_before_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(
                Path(temporary),
                contradiction=True,
                canonical_lifecycle=True,
            )
            run_dir = value["run_dir"]
            before = value["store"].load()
            original_promote = run_finalization_module.promote_memory

            def crash_after_promotion(*args: Any, **kwargs: Any) -> dict[str, Any]:
                original_promote(*args, **kwargs)
                raise HarnessError(
                    EXIT_VALIDATION,
                    "INJECTED_FINALIZATION_CRASH",
                    "injected after catalog CAS and before run artifact writes",
                )

            with patch.object(
                run_finalization_module,
                "promote_memory",
                side_effect=crash_after_promotion,
            ):
                with self.assertRaises(HarnessError) as raised:
                    _reduce(value)

            self.assertEqual("INJECTED_FINALIZATION_CRASH", raised.exception.error_code)
            self.assertTrue(
                (run_dir / "learning" / "finalization-transaction.json").is_file()
            )
            transaction_path = (
                run_dir / "learning" / "finalization-transaction.json"
            )
            transaction = _read(transaction_path)
            tampered = copy.deepcopy(transaction)
            tampered["authority_digests"]["ledger"] = "sha256:" + "0" * 64
            tampered = seal_artifact(
                {
                    key: item
                    for key, item in tampered.items()
                    if key != "content_digest"
                }
            )
            atomic_write_json(transaction_path, tampered)
            rejected = diagnose_memory(
                run_dir.parents[2], run_id=value["plan"]["run_id"]
            )
            rejected_retention = next(
                item
                for item in rejected["checks"]
                if item["check_id"] == "retention"
            )
            self.assertEqual("fail", rejected_retention["status"])
            self.assertNotEqual(
                "LEARNING_FINALIZATION_RECOVERY_PENDING",
                rejected_retention["code"],
            )
            atomic_write_json(transaction_path, transaction)
            after_crash = value["store"].load()
            self.assertNotEqual(before["content_digest"], after_crash["content_digest"])
            for relative in (
                LEARNING_CANDIDATES_RELATIVE_PATH,
                CONTRADICTION_QUARANTINE_RELATIVE_PATH,
                MEMORY_PROMOTION_RELATIVE_PATH,
                MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
                LEARNING_REPORT_RELATIVE_PATH,
            ):
                self.assertFalse((run_dir / relative).exists())
            diagnosis = diagnose_memory(
                run_dir.parents[2], run_id=value["plan"]["run_id"]
            )
            retention = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "retention"
            )
            self.assertEqual(
                {
                    "check_id": "retention",
                    "status": "pending",
                    "code": "LEARNING_FINALIZATION_RECOVERY_PENDING",
                    "next_action": "finalize",
                },
                retention,
            )
            self.assertEqual("finalize", diagnosis["next_action"])

            recovered = _reduce(value)

            self.assertEqual(after_crash, value["store"].load())
            self.assertEqual(recovered, _reduce(value))
            for relative in (
                LEARNING_CANDIDATES_RELATIVE_PATH,
                CONTRADICTION_QUARANTINE_RELATIVE_PATH,
                MEMORY_PROMOTION_RELATIVE_PATH,
                MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
                LEARNING_REPORT_RELATIVE_PATH,
            ):
                self.assertTrue((run_dir / relative).is_file())

    def test_confirmed_feedback_builds_trace_and_exact_retry_is_read_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            product_report_bytes = (value["run_dir"] / "report.json").read_bytes()

            learning = _reduce(value)
            catalog_after = value["store"].load()
            repeated = _reduce(value)

            self.assertEqual(learning, repeated)
            self.assertEqual(catalog_after, value["store"].load())
            self.assertEqual(
                product_report_bytes,
                (value["run_dir"] / "report.json").read_bytes(),
            )
            self.assertNotIn("product_verdict", learning)
            self.assertNotIn("verdict", learning)
            self.assertEqual(
                [
                    {
                        "source_run_id": "checkout-run-delivered",
                        "memory_id": value["record"]["memory_id"],
                        "target_case_id": "checkout.rapid-submit.desktop",
                        "target_assignment_id": "functional-a", "target_agent_id": "functional-a",
                        "target_agent_name": "Theo", "target_agent_title": "Functional QA Specialist", "target_agent_role": "functional",
                        "use": "consulted-no-change",
                        "validation": "confirmed",
                        "evidence_ids": ["ev-a-console", "ev-a-network", "ev-a-ui"],
                    },
                    {
                        "source_run_id": "checkout-run-delivered",
                        "memory_id": value["record"]["memory_id"],
                        "target_case_id": "checkout.regression.desktop",
                        "target_assignment_id": "regression-a", "target_agent_id": "regression-a",
                        "target_agent_name": "Lena", "target_agent_title": "Regression QA Specialist", "target_agent_role": "regression",
                        "use": "consulted-no-change",
                        "validation": "not-evaluated",
                        "evidence_ids": [],
                    },
                    {
                        "source_run_id": "checkout-run-delivered",
                        "memory_id": value["record"]["memory_id"],
                        "target_case_id": "checkout.ux.desktop",
                        "target_assignment_id": "ux-accessibility-a", "target_agent_id": "ux-accessibility-a",
                        "target_agent_name": "Iris", "target_agent_title": "UX & Accessibility Specialist", "target_agent_role": "ux-accessibility",
                        "use": "consulted-no-change",
                        "validation": "not-evaluated",
                        "evidence_ids": [],
                    },
                ],
                learning["trace"],
            )
            quarantine = _read(
                value["run_dir"] / CONTRADICTION_QUARANTINE_RELATIVE_PATH
            )
            self.assertEqual("complete", quarantine["status"])
            self.assertEqual([], quarantine["quarantined"])
            candidates = _read(
                value["run_dir"] / LEARNING_CANDIDATES_RELATIVE_PATH
            )
            self.assertEqual(
                document_digest(value["report"]),
                candidates["authority_digests"]["report"],
            )

    def test_completed_retry_rejects_a_live_catalog_advance(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            _reduce(value)

            def advance(catalog: dict[str, Any]) -> dict[str, Any]:
                catalog["generation"] += 1
                return catalog

            advanced, _ = value["store"].compare_and_swap(advance)
            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "LEARNING_REPORT_CATALOG_MISMATCH",
                raised.exception.error_code,
            )
            self.assertEqual(advanced, value["store"].load())

    def test_resealed_transaction_cannot_replace_catalog_before(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary), contradiction=True)
            _reduce(value)
            catalog = value["store"].load()
            path = value["run_dir"] / "learning" / "finalization-transaction.json"
            transaction = _read(path)
            self.assertNotEqual(
                transaction["catalog_before"]["content_digest"],
                catalog["content_digest"],
            )
            tampered = {
                key: item
                for key, item in transaction.items()
                if key != "content_digest"
            }
            tampered["catalog_before"] = catalog
            atomic_write_json(path, seal_artifact(tampered))

            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "MEMORY_CONTRADICTION_RECORD_CONFLICT",
                raised.exception.error_code,
            )
            self.assertEqual(catalog, value["store"].load())

    def test_contradiction_quarantines_exact_active_revision_and_stays_held(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary), contradiction=True)

            learning = _reduce(value)

            catalog = value["store"].load()
            contradicted = next(
                item
                for item in catalog["records"]
                if item["memory_id"] == value["record"]["memory_id"]
            )
            self.assertEqual("quarantined", contradicted["status"])
            quarantine = validate_contradiction_quarantine(
                _read(value["run_dir"] / CONTRADICTION_QUARANTINE_RELATIVE_PATH),
                session=value["session"],
                feedback=value["feedback"],
                candidates=_read(
                    value["run_dir"] / LEARNING_CANDIDATES_RELATIVE_PATH
                ),
            )
            self.assertEqual("pending", quarantine["status"])
            self.assertEqual(
                [value["record"]["memory_id"]],
                [item["memory_id"] for item in quarantine["quarantined"]],
            )
            queue = _read(value["run_dir"] / MEMORY_REVIEW_QUEUE_RELATIVE_PATH)
            queued = {item["candidate_id"] for item in queue["held"]}
            self.assertTrue(
                set(quarantine["quarantined"][0]["review_candidate_ids"])
                <= queued
            )
            self.assertEqual("partial", learning["status"])
            self.assertEqual("memory-review", learning["next_action"])
            self.assertEqual("contradicted", learning["trace"][0]["validation"])
            promotion = _read(
                value["run_dir"] / MEMORY_PROMOTION_RELATIVE_PATH
            )
            held_ids = {item["memory_id"] for item in promotion["held"]}
            self.assertIn(value["record"]["memory_id"], held_ids)

    def test_generic_promotion_quarantine_is_routed_to_review(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            derived = derive_memory_candidates(
                value["plan"],
                value["session"]["namespace"],
                value["ledger"],
                value["handoffs"],
                value["triage"],
                value["report"],
                [],
                evaluated_at=EVALUATED_AT,
            )
            candidate = next(
                item
                for item in derived["candidates"]
                if item["memory_kind"] == "finding-history"
                and not item["review_required"]
            )
            prior = copy.deepcopy(candidate["record"])
            observation = copy.deepcopy(prior["observations"][0])
            payload = copy.deepcopy(observation["payload"])
            payload["identity"]["failure_code"] = "conflicting-prior-failure"
            payload["finding_key"] = qh.finding_key(payload["identity"])
            prior_time = datetime.fromisoformat(
                observation["observed_at"].replace("Z", "+00:00")
            ) - timedelta(days=1)
            observed_at = prior_time.isoformat().replace("+00:00", "Z")
            observation.update(
                {
                    "observation_id": qh.digest(
                        "qao",
                        {
                            "memory_id": prior["memory_id"],
                            "run_id": "checkout-run-prior",
                            "payload": payload,
                        },
                    ),
                    "run_id": "checkout-run-prior",
                    "observed_at": observed_at,
                    "payload": payload,
                    "payload_digest": document_digest(payload),
                }
            )
            observation = seal_artifact(
                {key: item for key, item in observation.items() if key != "content_digest"}
            )
            expiry = prior_time + timedelta(
                days=qh.DEFAULT_RETENTION_DAYS["finding-history"]
            )
            prior.update(
                {
                    "first_observed_at": observed_at,
                    "last_observed_at": observed_at,
                    "expires_at": expiry.isoformat().replace("+00:00", "Z"),
                    "observations": [observation],
                }
            )
            prior = seal_artifact(
                {key: item for key, item in prior.items() if key != "content_digest"}
            )

            def insert(catalog: dict[str, Any]) -> dict[str, Any]:
                catalog["records"] = sorted(
                    [*catalog["records"], prior],
                    key=lambda item: (item["memory_kind"], item["memory_id"]),
                )
                catalog["generation"] += 1
                return catalog

            value["store"].compare_and_swap(insert)
            value["report"] = project_final_report_learning(
                session=value["session"],
                plan=value["plan"],
                ledger=value["ledger"],
                handoffs=value["handoffs"],
                triage=value["triage"],
                final_report=value["report"],
                feedback=value["feedback"],
                console_observations=[],
                catalog_before=value["store"].load(),
                evaluated_at=EVALUATED_AT,
            )
            atomic_write_json(
                value["run_dir"] / "report.json", value["report"]
            )
            learning = _reduce(value)
            promotion = _read(
                value["run_dir"] / MEMORY_PROMOTION_RELATIVE_PATH
            )
            queue = _read(value["run_dir"] / MEMORY_REVIEW_QUEUE_RELATIVE_PATH)
            quarantined_ids = {
                item["candidate_id"] for item in promotion["quarantined"]
            }
            queued_quarantines = {
                item["candidate_id"]
                for item in queue["held"]
                if item["trigger"] == "quarantined"
            }
            self.assertEqual({candidate["candidate_id"]}, quarantined_ids)
            self.assertEqual(quarantined_ids, queued_quarantines)
            self.assertEqual("partial", learning["status"])
            self.assertEqual("memory-review", learning["next_action"])
            self.assertIn(
                "promotion-quarantined",
                value["report"]["learning"]["review_reason_codes"],
            )
            candidates = _read(
                value["run_dir"] / LEARNING_CANDIDATES_RELATIVE_PATH
            )
            self.assertEqual(
                document_digest(value["report"]),
                candidates["authority_digests"]["report"],
            )

    def test_partial_preexisting_outputs_fail_before_catalog_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            before = value["store"].load()
            atomic_write_json(
                value["run_dir"] / LEARNING_CANDIDATES_RELATIVE_PATH,
                {"partial": True},
            )

            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "LEARNING_FINALIZATION_PARTIAL_STATE",
                raised.exception.error_code,
            )
            self.assertEqual(before, value["store"].load())
            self.assertFalse(
                (value["run_dir"] / LEARNING_REPORT_RELATIVE_PATH).exists()
            )

    def test_report_cannot_claim_complete_when_guarded_review_is_pending(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            before = value["store"].load()
            learning = {
                **value["report"]["learning"],
                "status": "complete",
                "reason_code": "delivery-feedback-validated",
                "next_action": "none",
            }
            unsealed = {
                key: item
                for key, item in value["report"].items()
                if key != "content_digest"
            }
            unsealed["learning"] = learning
            value["report"] = seal_artifact(unsealed)
            atomic_write_json(value["run_dir"] / "report.json", value["report"])

            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "LEARNING_FINAL_REPORT_REVIEW_STATE_MISMATCH",
                raised.exception.error_code,
            )
            self.assertEqual(before, value["store"].load())
            for relative in (
                LEARNING_CANDIDATES_RELATIVE_PATH,
                CONTRADICTION_QUARANTINE_RELATIVE_PATH,
                MEMORY_PROMOTION_RELATIVE_PATH,
                MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
                LEARNING_REPORT_RELATIVE_PATH,
            ):
                self.assertFalse((value["run_dir"] / relative).exists())

    def test_narrowed_read_only_session_does_not_mutate_or_persist(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary), requested_mode="read-only")
            before = value["store"].load()

            self.assertIsNone(_reduce(value))

            self.assertEqual(before, value["store"].load())
            for relative in (
                LEARNING_CANDIDATES_RELATIVE_PATH,
                CONTRADICTION_QUARANTINE_RELATIVE_PATH,
                MEMORY_PROMOTION_RELATIVE_PATH,
                MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
                LEARNING_REPORT_RELATIVE_PATH,
            ):
                self.assertFalse((value["run_dir"] / relative).exists())

    def test_evaluation_cannot_predate_run_start_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            before = value["store"].load()

            with self.assertRaises(HarnessError) as raised:
                finalize_run_learning(
                    value["run_dir"],
                    value["session"],
                    value["plan"],
                    value["ledger"],
                    value["handoffs"],
                    value["triage"],
                    value["report"],
                    value["feedback"],
                    [],
                    evaluated_at="2026-09-02T15:09:59Z",
                )

            self.assertEqual(
                "LEARNING_FINALIZATION_TIME_INVALID",
                raised.exception.error_code,
            )
            self.assertEqual(before, value["store"].load())


if __name__ == "__main__":
    unittest.main()
