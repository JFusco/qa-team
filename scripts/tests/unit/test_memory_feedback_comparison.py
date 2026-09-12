#!/usr/bin/env python3
"""Adversarial tests for machine-derived memory feedback outcomes."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory.feedback_comparison import (
    derive_feedback_evaluation,
    require_derived_feedback_evaluation,
)
from qa_harness_lib.memory.effects import memory_effect_for_binding
from qa_harness_lib.planning.execution import build_assignment_execution_queue

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import passing_handoff
from scripts.tests.unit.test_memory_retrieval import memory_record


def _plan() -> dict[str, Any]:
    return qh.validate_plan(plan_fixture(mode="off"))


CASE_ID = "checkout.rapid-submit.desktop"


def _packets(record: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
    effect = memory_effect_for_binding(plan, CASE_ID, record)
    return {
        "packets": [
            {
                "assignment_id": "functional-a",
                "memory": {
                    "records": [
                        {
                            "memory_id": record["memory_id"],
                            "rank": 1,
                            "record": record,
                        }
                    ],
                    "bindings": [
                        {
                            "case_id": CASE_ID,
                            "memory_id": record["memory_id"],
                            "rank": 1,
                            "score": 10_000,
                            "qualification": "exact",
                            "matched_selectors": ["case_ids"],
                            **effect,
                        }
                    ],
                },
            }
        ]
    }


def _ledger(execution: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
    current = dict(execution)
    current["source_agent"] = "functional-a"
    current["source_assignment_id"] = "functional-a"
    current["source_attempt_lineage_id"] = "lineage-functional-a"
    action_results = []
    queue = build_assignment_execution_queue(plan, "functional-a", [CASE_ID])
    actions = [
        action
        for action in queue["actions"]
        if action["checkpoint_id"] != "accessibility-readiness"
    ]
    checkpoints = {
        item["checkpoint_id"]: item for item in current["checkpoint_results"]
    }
    for sequence, action in enumerate(actions, start=1):
        checkpoint = checkpoints[action["checkpoint_id"]]
        action_id = action["action_id"]
        result_id = f"result-functional-a-{sequence}"
        action_results.append(
            {
                "sequence": sequence,
                "case_id": current["case_id"],
                "checkpoint_id": checkpoint["checkpoint_id"],
                "action_id": action_id,
                "action_digest": action["content_digest"],
                "result_id": result_id,
                "result_digest": qh.document_digest({"result_id": result_id}),
                "status": "completed",
                "expectation_outcome": (
                    "mismatched" if checkpoint["status"] == "fail" else "matched"
                ),
                "observed": checkpoint["action_results"][-1]["observed"],
                "evidence_ids": sorted(checkpoint["evidence_ids"]),
            }
        )
    execution_proof = qh.validate_execution_proof(
        qh.seal_artifact(
            {
                "schema_version": qh.SCHEMA_VERSION,
                "kind": "browser-execution-proof",
                "run_id": "checkout-smoke",
                "plan_digest": qh.document_digest({"plan": "checkout-smoke"}),
                "assignment_id": "functional-a",
                "attempt_lineage_id": "lineage-functional-a",
                "executor_agent_id": "functional-a",
                "segment_id": "segment-functional-a",
                "execution_queue_digest": queue["content_digest"],
                "action_results": action_results,
            }
        )
    )
    return {
        "sources": [
            {
                "agent_id": "functional-a",
                "assignment_id": "functional-a",
                "attempt_lineage_id": "lineage-functional-a",
                "execution_proof": execution_proof,
            }
        ],
        "coverage": [
            {
                "case": {"case_id": "checkout.rapid-submit.desktop"},
                "executions": [current],
            }
        ],
        "findings": [],
    }


class MemoryFeedbackComparisonTests(unittest.TestCase):
    def test_unexecuted_binding_is_not_exercised_without_witnesses(self) -> None:
        plan = _plan()
        record = memory_record("workflow", plan, suffix="unexecuted")
        ledger = {"sources": [], "coverage": [], "findings": []}

        evaluation = derive_feedback_evaluation(
            plan=plan,
            ledger=ledger,
            packets=_packets(record, plan),
            assignment_id="functional-a",
            case_id=CASE_ID,
            memory_id=record["memory_id"],
        )

        self.assertEqual("not-exercised", evaluation["use"])
        self.assertEqual("none", evaluation["impact"])
        self.assertEqual("not-evaluated", evaluation["validation"])
        self.assertEqual([], evaluation["attempt_ids"])

    def test_missing_execution_source_fails_closed_with_typed_error(self) -> None:
        plan = _plan()
        record = memory_record("workflow", plan, suffix="missing-proof")
        execution = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "missing-proof"
        )["executions"][0]
        ledger = _ledger(execution, plan)
        ledger.pop("sources")

        with self.assertRaises(qh.HarnessError) as raised:
            derive_feedback_evaluation(
                plan=plan,
                ledger=ledger,
                packets=_packets(record, plan),
                assignment_id="functional-a",
                case_id="checkout.rapid-submit.desktop",
                memory_id=record["memory_id"],
            )

        self.assertEqual(
            "feedback requires one exact browser execution proof",
            raised.exception.message,
        )
        self.assertEqual(
            "memory-feedback-comparison.execution_proof", raised.exception.path
        )

    def test_workflow_confirmation_is_derived_from_all_typed_checkpoints(self) -> None:
        plan = _plan()
        record = memory_record("workflow", plan, suffix="machine-confirmed")
        execution = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "comparison"
        )["executions"][0]

        evaluation = derive_feedback_evaluation(
            plan=plan,
            ledger=_ledger(execution, plan),
            packets=_packets(record, plan),
            assignment_id="functional-a",
            case_id="checkout.rapid-submit.desktop",
            memory_id=record["memory_id"],
        )

        self.assertEqual("confirmed", evaluation["validation"])
        self.assertEqual("pass", evaluation["comparison"]["product_conformance"])
        self.assertEqual("exercised", evaluation["use"])
        self.assertEqual("none", evaluation["impact"])
        self.assertEqual(
            ["open", "order-submitted", "payment-ready"],
            evaluation["checkpoint_ids"],
        )
        self.assertEqual(
            "workflow-checkpoint-status",
            evaluation["comparison"]["comparison_type"],
        )
        self.assertEqual(
            "machine-comparable", evaluation["comparison"]["comparability"]
        )

    def test_partial_checkpoint_execution_cannot_confirm_product_or_workflow(self) -> None:
        plan = _plan()
        record = memory_record("workflow", plan, suffix="partial-checkpoints")
        execution = passing_handoff("functional", CASE_ID, "partial")["executions"][0]
        ledger = _ledger(execution, plan)
        execution["checkpoint_results"].pop()
        evaluation = derive_feedback_evaluation(
            plan=plan, ledger=ledger, packets=_packets(record, plan),
            assignment_id="functional-a", case_id=CASE_ID, memory_id=record["memory_id"],
        )
        self.assertEqual("not-evaluated", evaluation["comparison"]["product_conformance"])
        self.assertEqual("not-evaluated", evaluation["validation"])
        self.assertEqual("none", evaluation["impact"])

    def test_confirmed_to_contradicted_enum_flip_is_rejected(self) -> None:
        plan = _plan()
        record = memory_record("workflow", plan, suffix="flip-rejected")
        execution = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "flip"
        )["executions"][0]
        ledger = _ledger(execution, plan)
        expected = derive_feedback_evaluation(
            plan=plan,
            ledger=ledger,
            packets=_packets(record, plan),
            assignment_id="functional-a",
            case_id="checkout.rapid-submit.desktop",
            memory_id=record["memory_id"],
        )
        entry = {
            "assignment_id": "functional-a",
            "case_id": "checkout.rapid-submit.desktop",
            "memory_id": record["memory_id"],
            **expected,
        }
        entry["validation"] = "contradicted"

        with self.assertRaises(qh.HarnessError) as raised:
            require_derived_feedback_evaluation(
                entry,
                plan=plan,
                ledger=ledger,
                packets=_packets(record, plan),
                path="feedback.entries[0]",
            )

        self.assertIn("machine-derived comparison", raised.exception.message)
        self.assertEqual("feedback.entries[0].validation", raised.exception.path)

    def test_authored_effect_claim_is_rejected_even_when_enum_is_supported(self) -> None:
        plan = _plan()
        record = memory_record("flaky-path", plan, suffix="impact-flip")
        execution = passing_handoff("functional", CASE_ID, "impact-flip")[
            "executions"
        ][0]
        ledger = _ledger(execution, plan)
        expected = derive_feedback_evaluation(
            plan=plan,
            ledger=ledger,
            packets=_packets(record, plan),
            assignment_id="functional-a",
            case_id=CASE_ID,
            memory_id=record["memory_id"],
        )
        entry = {
            "assignment_id": "functional-a",
            "case_id": CASE_ID,
            "memory_id": record["memory_id"],
            **expected,
            "impact": "raised-risk",
        }

        with self.assertRaises(qh.HarnessError) as raised:
            require_derived_feedback_evaluation(
                entry,
                plan=plan,
                ledger=ledger,
                packets=_packets(record, plan),
                path="feedback.entries[0]",
            )
        self.assertEqual("feedback.entries[0].impact", raised.exception.path)

    def test_product_failure_does_not_contradict_the_remembered_workflow(self) -> None:
        plan = _plan()
        record = memory_record("workflow", plan, suffix="machine-contradicted")
        execution = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "failed"
        )["executions"][0]
        execution["checkpoint_results"][-1]["status"] = "fail"
        last_action = execution["checkpoint_results"][-1]["action_results"][-1]
        last_action["expectation_outcome"] = "mismatched"
        last_action["observed"]["value"] = False
        execution["status"] = "fail"

        evaluation = derive_feedback_evaluation(
            plan=plan,
            ledger=_ledger(execution, plan),
            packets=_packets(record, plan),
            assignment_id="functional-a",
            case_id="checkout.rapid-submit.desktop",
            memory_id=record["memory_id"],
        )

        self.assertEqual("not-evaluated", evaluation["validation"])
        self.assertEqual("fail", evaluation["comparison"]["product_conformance"])
        self.assertTrue(evaluation["evidence_ids"])
        self.assertEqual(
            "product-checkpoint-failed-memory-validity-unresolved",
            evaluation["comparison"]["reason_code"],
        )

    def test_non_machine_comparable_record_cannot_claim_contradiction(self) -> None:
        plan = _plan()
        record = memory_record("flaky-path", plan, suffix="held")
        execution = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "held"
        )["executions"][0]
        ledger = _ledger(execution, plan)
        expected = derive_feedback_evaluation(
            plan=plan,
            ledger=ledger,
            packets=_packets(record, plan),
            assignment_id="functional-a",
            case_id="checkout.rapid-submit.desktop",
            memory_id=record["memory_id"],
        )
        self.assertEqual("not-evaluated", expected["validation"])
        self.assertEqual("held", expected["comparison"]["review_disposition"])
        entry = {
            "assignment_id": "functional-a",
            "case_id": "checkout.rapid-submit.desktop",
            "memory_id": record["memory_id"],
            **expected,
        }
        entry["validation"] = "contradicted"

        with self.assertRaises(qh.HarnessError):
            require_derived_feedback_evaluation(
                entry,
                plan=plan,
                ledger=ledger,
                packets=_packets(record, plan),
                path="feedback.entries[0]",
            )


if __name__ == "__main__":
    unittest.main()
