#!/usr/bin/env python3
"""Cross-role final learning summary and trace projections."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory.feedback import build_memory_feedback
from qa_harness_lib.memory.learning_identity import build_learning_trace
from qa_harness_lib.memory.learning_summary import (
    finalize_memory_learning_summary,
    summarize_memory_learning,
    validate_mapper_learning_authority,
)

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_mapper_memory_receipts import (
    EVALUATED_AT,
    _discovery,
    _mapper_intake,
    _packet_with_records,
    _result,
)
from scripts.tests.unit.test_memory_delivery_v2 import _completed_authority


def _lead_only_authority() -> dict:
    empty = _completed_authority(with_record=False)
    populated = _completed_authority(with_record=True)
    match = copy.deepcopy(
        next(
            match
            for row in populated["selection"]["selections"]
            for match in row["memories"]
        )
    )
    match["audience"] = "lead-only"
    match["target_case_ids"] = []
    selection = {
        key: value
        for key, value in empty["selection"].items()
        if key != "content_digest"
    }
    selection["status"] = "matched"
    selection["lead_only_matches"] = [match]
    selection = qh.validate_memory_artifact(
        qh.seal_artifact(selection),
        "memory-selection",
        plan=empty["plan"],
    )
    feedback = build_memory_feedback(
        plan=empty["plan"],
        memory_selection=selection,
        packet_index=empty["packet_index"],
        packets=empty["packet_set"],
        validation_receipts=empty["receipts"],
        ledger=empty["ledger"],
    )
    return {**empty, "selection": selection, "feedback": feedback}


class CrossRoleLearningProjectionTests(unittest.TestCase):
    def test_lead_only_selection_projects_role_without_specialist_delivery(self) -> None:
        authority = _lead_only_authority()
        summary = summarize_memory_learning(
            memory_selection=authority["selection"],
            packet_index=authority["packet_index"],
            packets=authority["packet_set"],
            validation_receipts=authority["receipts"],
            feedback=authority["feedback"],
        )

        self.assertEqual(["qa-lead"], summary["target_agent_ids"])
        self.assertNotIn("name", summary["target_agents"][0])
        self.assertEqual("QA Lead", summary["target_agents"][0]["title"])
        self.assertEqual(0, summary["delivery"]["specialist"]["binding_count"])
        self.assertEqual(1, summary["delivery"]["lead"]["binding_count"])
        self.assertEqual(1, summary["feedback"]["lead_entry_count"])
        self.assertEqual(1, summary["feedback"]["use"]["not-exercised"])
        trace = build_learning_trace(
            authority["selection"],
            authority["packet_index"],
            authority["feedback"],
        )
        self.assertEqual({"qa-lead"}, {row["target_agent_id"] for row in trace})
        self.assertTrue(all("target_agent_name" not in row for row in trace))
        self.assertTrue(all(row["target_case_id"] is None for row in trace))
        self.assertTrue(all(row["use"] == "not-exercised" for row in trace))

    def test_mapper_receipt_projects_role_and_rejects_resealed_forgery(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, _ = _packet_with_records(
                Path(temporary), plan, intake, 1
            )
            result = _result(packet, intake, plan)
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT
            )
            mapped_plan = copy.deepcopy(plan)
            mapped_plan["contract"]["intake"] = intake
            mapped_plan["contract"]["discovery"] = _discovery()
            mapper_authority = {
                "packet": packet,
                "source_intake": intake,
                "result": result,
                "receipt": receipt,
            }
            self.assertEqual(
                receipt,
                validate_mapper_learning_authority(
                    mapper_authority, plan=mapped_plan
                ),
            )

            authority = _completed_authority(with_record=False)
            summary = summarize_memory_learning(
                memory_selection=authority["selection"],
                packet_index=authority["packet_index"],
                packets=authority["packet_set"],
                validation_receipts=authority["receipts"],
                feedback=authority["feedback"],
                mapper_validation=receipt,
            )
            self.assertEqual(["workflow-mapper"], summary["target_agent_ids"])
            self.assertNotIn("name", summary["target_agents"][0])
            self.assertEqual("Workflow Mapper", summary["target_agents"][0]["title"])
            self.assertEqual(1, summary["delivery"]["mapper"]["binding_count"])
            self.assertEqual(
                1, summary["feedback"]["use"]["not-exercised"]
            )
            trace = build_learning_trace(
                authority["selection"],
                authority["packet_index"],
                authority["feedback"],
                mapper_validation=receipt,
            )
            self.assertEqual({"workflow-mapper"}, {row["target_agent_id"] for row in trace})
            self.assertTrue(all("target_agent_name" not in row for row in trace))
            self.assertTrue(all(row["use"] == "not-exercised" for row in trace))
            self.assertTrue(all(row["validation"] == "not-evaluated" for row in trace))

            tampered = copy.deepcopy(receipt)
            record = tampered["memory"]["records"][0]
            record.pop("content_digest")
            record["source_run_ids"] = ["forged-source-run"]
            tampered["memory"]["records"][0] = qh.seal_artifact(record)
            tampered.pop("content_digest")
            mapper_authority["receipt"] = qh.seal_artifact(tampered)
            with self.assertRaisesRegex(qh.HarnessError, "canonical authority"):
                validate_mapper_learning_authority(
                    mapper_authority, plan=mapped_plan
                )

    def test_guarded_review_uses_the_candidate_reachability_predicate(self) -> None:
        authority = _completed_authority(with_record=False)
        summary = {"status": "complete", "contradiction_count": 0}
        no_reachability = copy.deepcopy(authority["ledger"])
        for row in no_reachability["coverage"]:
            for execution in row["executions"]:
                execution["checkpoint_results"] = []

        source_only = finalize_memory_learning_summary(
            summary,
            plan=authority["plan"],
            ledger=no_reachability,
            completion_status="complete",
        )
        observed = finalize_memory_learning_summary(
            summary,
            plan=authority["plan"],
            ledger=authority["ledger"],
            completion_status="complete",
        )

        self.assertEqual("complete", source_only["status"])
        self.assertEqual([], source_only["review_reason_codes"])
        self.assertEqual("partial", observed["status"])
        self.assertEqual("memory-review", observed["next_action"])
        self.assertEqual(
            ["observational-workflow"], observed["review_reason_codes"]
        )


if __name__ == "__main__":
    unittest.main()
