#!/usr/bin/env python3
"""Deterministic observability for pre-plan Mapper memory."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_retrieval import (
    initialize_catalog,
    memory_record,
)

AS_OF = "2026-09-10T14:00:00Z"
OBSERVED_AT = "2026-09-10T14:05:00Z"
EVALUATED_AT = "2026-09-10T14:06:00Z"
NAMESPACE = {
    "namespace_id": "checkout-staging",
    "application": "storefront",
    "environment_class": "staging",
    "tenant": "shop-staging",
}


def _mapper_intake(plan: dict) -> dict:
    intake = copy.deepcopy(plan["contract"]["intake"])
    intake.pop("content_digest")
    assessment = next(
        row for row in intake["role_assessments"] if row["role"] == "mapper"
    )
    assessment["status"] = "required"
    assessment["reasons"] = ["Browser discovery is required."]
    return qh.seal_artifact(intake)


def _discovery() -> dict:
    return {
        "policy": "risk-triggered",
        "status": "performed",
        "reasons": ["Browser discovery resolved the workflow path."],
        "agent_id": "workflow-mapper",
        "model": "gpt-5.6-luna",
        "reasoning_effort": "low",
        "observed_at": OBSERVED_AT,
        "browser_profile": "chrome-desktop",
        "persona": "buyer",
        "evidence": [
            {
                "evidence_id": "mapper-path",
                "kind": "ui",
                "summary": "The mapped checkout path was observed.",
                "redaction_status": "reviewed-safe",
            }
        ],
        "unknowns": [],
        "cleanup": {
            "status": "not-required",
            "evidence": [],
            "artifacts": [],
            "notes": "Discovery did not mutate application data.",
        },
    }


def _packet_with_records(
    root: Path, plan: dict, intake: dict, count: int
) -> tuple[dict, dict]:
    memory_dir = root / "memory"
    initialize_catalog(
        memory_dir,
        records=[
            memory_record("workflow", plan, suffix=f"mapper-{index:02d}")
            for index in range(count)
        ],
    )
    query = qh.build_memory_query(
        intake,
        NAMESPACE,
        {"memory_kinds": ["workflow"]},
        {"per_kind": 10, "total": 40, "max_bytes": 65_536},
        phase="mapper",
        as_of=AS_OF,
    )
    results = qh.retrieve_memory(query, memory_dir)
    return qh.build_mapper_packet(intake, memory_results=results), results


def _result(
    packet: dict,
    intake: dict,
    plan: dict,
    *,
    probe_results: list[dict] | None = None,
) -> dict:
    return qh.build_mapper_result(
        packet,
        intake,
        _discovery(),
        plan["workflows"],
        memory_probe_results=probe_results,
    )


class MapperMemoryReceiptTests(unittest.TestCase):
    def test_delivery_is_sealed_without_inferred_causal_use(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, _ = _packet_with_records(root, plan, intake, 1)

            # The mapped workflow intentionally equals the remembered workflow.
            # Equality alone must never be treated as evidence of causal use.
            result = _result(packet, intake, plan)
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT
            )

            self.assertNotIn("name", packet)
            self.assertEqual("Workflow Mapper", packet["title"])
            self.assertEqual("workflow_mapper", packet["task_label"])
            self.assertEqual("delivered", receipt["memory"]["status"])
            row = receipt["memory"]["records"][0]
            self.assertEqual("not-exercised", row["use"])
            self.assertEqual("none", row["impact"])
            self.assertEqual("not-evaluated", row["validation"])
            self.assertEqual([], row["executed_probe_action_ids"])
            self.assertEqual([], row["evidence"])
            self.assertEqual(
                packet["memory"]["deliveries"][0]["delivery_digest"],
                row["delivery_digest"],
            )
            self.assertEqual(
                packet["memory"]["deliveries"][0]["source_run_ids"],
                row["source_run_ids"],
            )
            qh.verify_artifact_seal(row, "mapper-memory-receipt:$")

    def test_packet_compiled_probe_proves_use_and_fresh_validation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, _ = _packet_with_records(root, plan, intake, 1)
            probes = packet["memory"]["probes"]
            proofs = [
                qh.build_mapper_memory_probe_result(
                    probe,
                    probe["expected"],
                    ["mapper-path"],
                    observed_at=OBSERVED_AT,
                )
                for probe in probes
            ]

            result = _result(
                packet, intake, plan, probe_results=proofs
            )
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT
            )

            row = receipt["memory"]["records"][0]
            self.assertEqual("applied", row["use"])
            self.assertEqual("focused-retest", row["impact"])
            self.assertEqual("confirmed", row["validation"])
            self.assertEqual("pass", row["product_conformance"])
            self.assertEqual(
                sorted(probe["action_id"] for probe in probes),
                row["executed_probe_action_ids"],
            )
            self.assertEqual("mapper-path", row["evidence"][0]["evidence_id"])

    def test_product_probe_mismatch_does_not_invalidate_the_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, _ = _packet_with_records(root, plan, intake, 1)
            proofs = []
            for index, probe in enumerate(packet["memory"]["probes"]):
                observed = dict(probe["expected"])
                if index == 0:
                    observed["value"] = (
                        not observed["value"] if isinstance(observed["value"], bool)
                        else str(observed["value"]) + "-changed"
                    )
                proofs.append(qh.build_mapper_memory_probe_result(
                    probe, observed, ["mapper-path"], observed_at=OBSERVED_AT,
                ))
            result = _result(packet, intake, plan, probe_results=proofs)
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT,
            )
            row = receipt["memory"]["records"][0]
            self.assertEqual("fail", row["product_conformance"])
            self.assertEqual("not-evaluated", row["validation"])
            self.assertTrue(row["evidence"])

    def test_partial_probe_set_cannot_confirm_or_apply_a_record(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, _ = _packet_with_records(root, plan, intake, 1)
            self.assertGreater(len(packet["memory"]["probes"]), 1)
            probe = packet["memory"]["probes"][0]
            proof = qh.build_mapper_memory_probe_result(
                probe,
                probe["expected"],
                ["mapper-path"],
                observed_at=OBSERVED_AT,
            )

            result = _result(packet, intake, plan, probe_results=[proof])
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT
            )

            row = receipt["memory"]["records"][0]
            self.assertEqual("delivered", row["use"])
            self.assertEqual("not-evaluated", row["validation"])
            self.assertEqual("none", row["impact"])
            self.assertEqual([probe["action_id"]], row["executed_probe_action_ids"])
            self.assertNotEqual(
                row["probe_action_ids"], row["executed_probe_action_ids"]
            )

    def test_packet_byte_cap_omissions_are_preserved_in_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, results = _packet_with_records(root, plan, intake, 5)
            self.assertEqual(5, len(results["matches"]))
            self.assertGreater(packet["memory"]["omissions"]["record_count"], 0)

            result = _result(packet, intake, plan)
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT
            )

            self.assertEqual(
                "delivered-with-omissions", receipt["memory"]["status"]
            )
            self.assertEqual(
                packet["memory"]["omissions"], receipt["memory"]["omissions"]
            )
            delivered_ids = {
                row["memory_id"] for row in receipt["memory"]["records"]
            }
            self.assertFalse(
                delivered_ids & set(receipt["memory"]["omissions"]["memory_ids"])
            )

    def test_resealed_receipt_and_probe_tampering_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, _ = _packet_with_records(root, plan, intake, 1)
            probe = packet["memory"]["probes"][0]
            proof = qh.build_mapper_memory_probe_result(
                probe,
                probe["expected"],
                ["mapper-path"],
                observed_at=OBSERVED_AT,
            )
            result = _result(packet, intake, plan, probe_results=[proof])
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT
            )

            tampered_proof = copy.deepcopy(proof)
            tampered_proof["action_digest"] = "sha256:" + "0" * 64
            with self.assertRaisesRegex(qh.HarnessError, "different action"):
                _result(
                    packet, intake, plan, probe_results=[tampered_proof]
                )

            tampered_receipt = copy.deepcopy(receipt)
            record = tampered_receipt["memory"]["records"][0]
            record.pop("content_digest")
            record["source_run_ids"] = ["forged-source-run"]
            tampered_receipt["memory"]["records"][0] = qh.seal_artifact(record)
            tampered_receipt.pop("content_digest")
            tampered_receipt = qh.seal_artifact(tampered_receipt)
            with self.assertRaisesRegex(qh.HarnessError, "canonical authority"):
                qh.validate_mapper_validation_receipt(
                    tampered_receipt, result, packet, intake
                )

    def test_stale_packet_cannot_validate_existing_result(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, _ = _packet_with_records(root, plan, intake, 1)
            result = _result(packet, intake, plan)
            stale = copy.deepcopy(packet)
            stale.pop("content_digest")
            stale["context_bytes"] += 1
            stale = qh.seal_artifact(stale)

            with self.assertRaisesRegex(qh.HarnessError, "authority digest is stale"):
                qh.build_mapper_validation_receipt(
                    result, stale, intake, evaluated_at=EVALUATED_AT
                )

    def test_no_memory_packet_reports_disabled_without_receipts(self) -> None:
        plan = plan_fixture(mode="off")
        intake = _mapper_intake(plan)
        packet = qh.build_mapper_packet(intake)
        result = _result(packet, intake, plan)
        receipt = qh.build_mapper_validation_receipt(
            result, packet, intake, evaluated_at=EVALUATED_AT
        )

        self.assertEqual("disabled", receipt["memory"]["status"])
        self.assertIsNone(receipt["memory"]["results_digest"])
        self.assertEqual([], receipt["memory"]["records"])
        self.assertEqual(0, receipt["memory"]["omissions"]["record_count"])

    def test_empty_enabled_recall_reports_empty_without_receipts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = _mapper_intake(plan)
            packet, results = _packet_with_records(root, plan, intake, 0)
            result = _result(packet, intake, plan)
            receipt = qh.build_mapper_validation_receipt(
                result, packet, intake, evaluated_at=EVALUATED_AT
            )

            self.assertEqual(results["status"], receipt["memory"]["recall_status"])
            self.assertEqual("empty", receipt["memory"]["status"])
            self.assertEqual([], receipt["memory"]["records"])
            self.assertEqual(
                qh.document_digest([]), receipt["memory"]["delivery_set_digest"]
            )


if __name__ == "__main__":
    unittest.main()
