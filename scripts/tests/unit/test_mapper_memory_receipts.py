#!/usr/bin/env python3
"""Native Mapper recall remains advisory under the v16 discovery contract."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from scripts.tests.unit.test_memory_mapper_gate import _validated_mapper_run
from scripts.tests.unit.mapper_discovery_fixture import materialize_mapper_discovery
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_cli import initialize_run_for_plan

EVALUATED_AT = "2026-09-10T14:06:00Z"


def disabled_run(root):
    plan = plan_fixture(mode="off")
    run = initialize_run_for_plan(root, plan)
    intake = copy.deepcopy(plan["contract"]["intake"])
    intake.pop("content_digest")
    next(row for row in intake["role_assessments"] if row["role"] == "mapper")["status"] = "required"
    intake = qh.seal_artifact(intake)
    qh.atomic_write_json(run / "intake.json", intake)
    qh.atomic_write_json(run / "mapper-packet.json", qh.build_mapper_packet(intake))
    result = materialize_mapper_discovery(run, plan, intake)
    context = qh.load_mapper_packet_authority(run, intake)
    receipt = qh.build_mapper_validation_receipt(result, context["packet"], context["source_intake"], run_dir=run, evaluated_at=EVALUATED_AT)
    qh.atomic_write_json(run / "orchestration/mapper-validation.json", receipt)
    plan["contract"]["intake"] = intake
    return run, plan, intake


class MapperMemoryReceiptTests(unittest.TestCase):
    def test_disabled_empty_and_delivered_recall_never_claim_probe_use(self):
        # Failure: delivering recalled knowledge fabricates browser validation or causal use.
        scenarios = [("disabled", None), ("empty", 0), ("delivered", 1)]
        for status, records in scenarios:
            with self.subTest(status=status), tempfile.TemporaryDirectory() as temporary:
                run, plan, _ = disabled_run(Path(temporary)) if records is None else _validated_mapper_run(Path(temporary), records=records)
                authority = qh.require_plan_mapper_execution_authority(run, plan)
                result, receipt = authority["result"], authority["receipt"]
                self.assertEqual([], result["memory_probe_results"])
                self.assertEqual([], result["attestation"]["memory_probe_action_ids"])
                self.assertEqual(status, receipt["memory"]["status"])
                for row in receipt["memory"]["records"]:
                    self.assertEqual("not-exercised", row["use"])
                    self.assertEqual("not-evaluated", row["validation"])
                    self.assertEqual("none", row["impact"])
                    self.assertEqual([], row["executed_probe_action_ids"])
                    self.assertEqual([], row["evidence"])

    def test_resealed_recall_receipt_cannot_forge_use_or_source_run(self):
        with tempfile.TemporaryDirectory() as temporary:
            run, plan, _ = _validated_mapper_run(Path(temporary), records=1)
            authority = qh.require_plan_mapper_execution_authority(run, plan)
            receipt = copy.deepcopy(authority["receipt"])
            row = receipt["memory"]["records"][0]
            row.pop("content_digest")
            row["use"] = "applied"
            row["source_run_ids"] = ["forged-source-run"]
            receipt["memory"]["records"][0] = qh.seal_artifact(row)
            receipt.pop("content_digest")
            with self.assertRaisesRegex(qh.HarnessError, "canonical authority"):
                qh.validate_mapper_validation_receipt(qh.seal_artifact(receipt), authority["result"], authority["packet"], authority["source_intake"], run_dir=run)

    def test_resealed_result_cannot_claim_packet_probe_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            run, plan, _ = _validated_mapper_run(Path(temporary), records=1)
            authority = qh.require_plan_mapper_execution_authority(run, plan)
            result = copy.deepcopy(authority["result"])
            result.pop("content_digest")
            result["memory_probe_results"] = [{"action_id": "invented-probe"}]
            with self.assertRaisesRegex(qh.HarnessError, "advisory"):
                qh.validate_mapper_result(qh.seal_artifact(result), authority["packet"], authority["source_intake"], run_dir=run)

    def test_stale_packet_cannot_validate_a_native_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            run, plan, _ = _validated_mapper_run(Path(temporary))
            authority = qh.require_plan_mapper_execution_authority(run, plan)
            packet = copy.deepcopy(authority["packet"])
            packet.pop("content_digest")
            packet["context_bytes"] += 1
            with self.assertRaisesRegex(qh.HarnessError, "authority digest is stale"):
                qh.build_mapper_validation_receipt(authority["result"], qh.seal_artifact(packet), authority["source_intake"], run_dir=run, evaluated_at=EVALUATED_AT)


if __name__ == "__main__":
    unittest.main()
