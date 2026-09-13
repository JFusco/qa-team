#!/usr/bin/env python3
"""Persisted packet delivery, compaction, and feedback gates for memory v2."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory.feedback import (
    build_memory_feedback,
    memory_delivery_bindings,
)
from qa_harness_lib.memory.effects import memory_effect_for_binding
from qa_harness_lib.memory.configuration import validate_learning_session
from qa_harness_lib.memory.records import project_memory_record_for_delivery

from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_knowledge
from scripts.tests.unit.harness_result_fixtures import (
    AuthorityHandoffs,
    handoff_fixture,
    orchestration_state_fixture,
    supporting_handoffs,
    triage_fixture,
)
from scripts.tests.unit.test_memory_retrieval import memory_record
from scripts.tests.unit.test_console_observations import console_observations_fixture


NAMESPACE = {
    "namespace_id": "checkout-staging",
    "application": "storefront",
    "environment_class": "staging",
    "tenant": "shop-staging",
}


def _plan() -> dict[str, Any]:
    return qh.validate_plan(plan_fixture(mode="off"))


def _two_case_functional_assignment(
    plan: dict[str, Any], suffix: str
) -> tuple[dict[str, Any], list[str]]:
    functional = next(
        item for item in plan["agent_assignments"]
        if item["agent_id"] == "functional-a"
    )
    source = next(case for case in plan["coverage"] if case["owner"] == "functional")
    added = copy.deepcopy(source)
    added["case_id"] = f"checkout.rapid-submit-{suffix}.desktop"
    added["scenario_id"] = f"rapid-submit-{suffix}"
    added["title"] = f"Rapid submit {suffix}"
    plan["coverage"].append(added)
    plan["coverage"].sort(key=lambda case: case["case_id"])
    functional["case_ids"] = sorted([*functional["case_ids"], added["case_id"]])
    refresh_plan_knowledge(plan)
    return functional, functional["case_ids"]


def _match(
    record: dict[str, Any],
    *,
    rank: int,
    target_case_ids: list[str],
) -> dict[str, Any]:
    return {
        "rank": rank,
        "score": 10_000 - rank,
        "audience": "specialist",
        "qualification": "exact",
        "matched_selectors": ["case_ids"],
        "target_case_ids": sorted(target_case_ids),
        "record": record,
    }


def _selection(
    plan: dict[str, Any], memories_by_case: dict[str, list[dict[str, Any]]]
) -> dict[str, Any]:
    rows = [
        {
            "case_id": case["case_id"],
            "memories": memories_by_case.get(case["case_id"], []),
        }
        for case in sorted(plan["coverage"], key=lambda item: item["case_id"])
    ]
    selection = qh.seal_artifact(
        {
            "schema_version": qh.MEMORY_SCHEMA_VERSION,
            "kind": "memory-selection",
            "run_id": plan["run_id"],
            "namespace": NAMESPACE,
            "plan_digest": qh.document_digest(plan),
            "results_digest": qh.document_digest("results"),
            "query_digest": qh.document_digest("query"),
            "catalog_digest": qh.document_digest("catalog"),
            "intake_digest": qh.document_digest(plan["contract"]["intake"]),
            "evaluated_at": "2026-09-02T15:10:00Z",
            "status": "matched" if any(row["memories"] for row in rows) else "no-memory",
            "authority": "advisory-only",
            "satisfies_current_run_evidence": False,
            "selections": rows,
            "lead_only_matches": [],
        }
    )
    return qh.validate_memory_artifact(selection, "memory-selection", plan=plan)


def _completed_authority(
    *, with_record: bool = True, memory_kind: str = "finding-history",
    project_record: bool = False,
) -> dict[str, Any]:
    plan = _plan()
    case_id = "checkout.rapid-submit.desktop"
    record = memory_record(memory_kind, plan, suffix="delivered")
    if project_record:
        record = project_memory_record_for_delivery(record)
    selection = _selection(plan, {
        case_id: [
            _match(
                record,
                rank=1,
                target_case_ids=[case_id],
            )
        ] if with_record else []
    })
    packet_set = qh.build_agent_packets(plan, selection)
    packet_index = qh.build_agent_packet_index(plan, packet_set)
    packet_by_assignment = {
        packet["assignment_id"]: packet for packet in packet_set["packets"]
    }
    handoffs = [("functional.json", handoff_fixture()), *supporting_handoffs()]
    bound = []
    for filename, raw_handoff in handoffs:
        handoff = copy.deepcopy(raw_handoff)
        packet = packet_by_assignment[handoff["source"]["agent_id"]]
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        bound.append((filename, handoff))
    orchestration = orchestration_state_fixture(plan, bound)
    accepted = AuthorityHandoffs(bound, orchestration)
    receipts = {
        handoff["attempt_lineage_id"]: qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=orchestration
        )
        for _, handoff in accepted
    }
    ledger = qh.merge_run(
        plan,
        accepted,
        triage_fixture(),
        receipts,
        orchestration_state=orchestration,
    )
    manifest = qh.build_manifest(plan, ledger, None)
    feedback = build_memory_feedback(
        plan=plan,
        memory_selection=selection,
        packet_index=packet_index,
        packets=packet_set,
        validation_receipts=receipts,
        ledger=ledger,
    )
    feedback_entry = feedback["entries"][0] if feedback["entries"] else None
    return {
        "plan": plan,
        "selection": selection,
        "packet_set": packet_set,
        "packet_index": packet_index,
        "receipts": receipts,
        "ledger": ledger,
        "manifest": manifest,
        "feedback_entry": feedback_entry,
        "feedback": feedback,
    }


class MemoryPacketDeliveryV2Tests(unittest.TestCase):
    def test_projected_record_feedback_retains_full_source_lineage(self) -> None:
        authority = _completed_authority(
            memory_kind="flaky-path", project_record=True
        )
        projected = authority["selection"]["selections"][0]["memories"][0]["record"]
        source_run_ids = projected["delivery_projection"]["source_run_ids"]

        self.assertEqual(
            projected["content_digest"],
            authority["feedback_entry"]["record_digest"],
        )
        report, _ = qh.finalize_run(
            authority["plan"],
            authority["ledger"],
            authority["manifest"],
            None,
            memory_selection=authority["selection"],
            agent_packet_index=authority["packet_index"],
            agent_packets=authority["packet_set"],
            handoff_validation_receipts=authority["receipts"],
            memory_feedback=authority["feedback"],
        )
        self.assertEqual(source_run_ids, report["learning"]["source_run_ids"])

    def test_exact_known_console_annotation_derives_use_impact_and_witnesses(self) -> None:
        authority = _completed_authority(memory_kind="known-console-noise")
        plan = authority["plan"]
        session = validate_learning_session(
            qh.seal_artifact(
                {
                    "schema_version": qh.MEMORY_SCHEMA_VERSION,
                    "kind": "learning-session",
                    "run_id": plan["run_id"],
                    "as_of": "2026-09-02T15:10:00Z",
                    "config_digest": qh.document_digest({"config": "test"}),
                    "configured_mode": "read-only",
                    "effective_mode": "read-only",
                    "memory_dir": "/private/tmp/qa-learning-tests/.qa/memory",
                    "namespace": copy.deepcopy(NAMESPACE),
                    "promotion_policy": "guarded-hybrid",
                    "expiry_policy": "on-run-start",
                }
            ),
            run_id=plan["run_id"],
        )
        source = console_observations_fixture(plan=plan)
        source["namespace"] = copy.deepcopy(NAMESPACE)
        source = qh.seal_artifact(source)
        annotations = qh.build_console_annotations(
            plan,
            session,
            source,
            authority["selection"],
            as_of=session["as_of"],
            evaluated_at="2026-09-02T15:11:00Z",
        )
        feedback = build_memory_feedback(
            plan=plan,
            memory_selection=authority["selection"],
            packet_index=authority["packet_index"],
            packets=authority["packet_set"],
            validation_receipts=authority["receipts"],
            ledger=authority["ledger"],
            console_authorities=[(source, annotations)],
        )
        entry = feedback["entries"][0]
        self.assertEqual("applied", entry["use"])
        self.assertEqual("annotation-only", entry["impact"])
        self.assertEqual("confirmed", entry["validation"])
        self.assertEqual(["functional-a:rapid-submit:a"], entry["attempt_ids"])
        self.assertEqual(["order-submitted"], entry["checkpoint_ids"])
        self.assertEqual(["ev-a-console"], entry["evidence_ids"])

        tampered = copy.deepcopy(annotations)
        tampered["annotations"][0]["action_id"] = "unbound-action"
        tampered = qh.seal_artifact(tampered)
        with self.assertRaisesRegex(qh.HarnessError, "compiled action"):
            build_memory_feedback(
                plan=plan,
                memory_selection=authority["selection"],
                packet_index=authority["packet_index"],
                packets=authority["packet_set"],
                validation_receipts=authority["receipts"],
                ledger=authority["ledger"],
                console_authorities=[(source, tampered)],
            )

    def test_packet_stores_one_record_with_explicit_case_bindings(self) -> None:
        plan = _plan()
        functional, case_ids = _two_case_functional_assignment(plan, "shared")
        qh.validate_plan(plan)

        match = _match(
            memory_record("workflow", plan, suffix="shared"),
            rank=1,
            target_case_ids=case_ids,
        )
        selection = _selection(
            plan, {case_id: [copy.deepcopy(match)] for case_id in case_ids}
        )
        packet = next(
            item
            for item in qh.build_agent_packets(plan, selection)["packets"]
            if item["assignment_id"] == "functional-a"
        )

        self.assertEqual(1, len(packet["memory"]["records"]))
        self.assertEqual(
            [
                {
                    "case_id": case_id,
                    "memory_id": match["record"]["memory_id"],
                    "rank": match["rank"],
                    "score": match["score"],
                    "qualification": match["qualification"],
                    "matched_selectors": match["matched_selectors"],
                    **memory_effect_for_binding(plan, case_id, match["record"]),
                }
                for case_id in case_ids
            ],
            packet["memory"]["bindings"],
        )

    def test_case_specific_binding_metadata_does_not_duplicate_record_body(self) -> None:
        plan = _plan()
        functional, case_ids = _two_case_functional_assignment(
            plan, "case-specific"
        )
        qh.validate_plan(plan)

        first_case, second_case = case_ids
        record = memory_record("workflow", plan, suffix="case-specific")
        first = _match(record, rank=2, target_case_ids=[first_case])
        second = {
            **_match(record, rank=2, target_case_ids=[second_case]),
            "score": 7_000,
            "qualification": "corroborated",
            "matched_selectors": ["module_ids", "route_patterns"],
        }
        selection = _selection(plan, {first_case: [first], second_case: [second]})
        packet = next(
            item
            for item in qh.build_agent_packets(plan, selection)["packets"]
            if item["assignment_id"] == "functional-a"
        )

        self.assertEqual(1, len(packet["memory"]["records"]))
        self.assertEqual(
            [10_000 - 2, 7_000],
            [binding["score"] for binding in packet["memory"]["bindings"]],
        )
        self.assertEqual(
            ["exact", "corroborated"],
            [binding["qualification"] for binding in packet["memory"]["bindings"]],
        )

    def test_packet_compaction_trims_lowest_rank_deterministically(self) -> None:
        plan = _plan()
        case_id = "checkout.rapid-submit.desktop"
        matches = [
            _match(
                memory_record("workflow", plan, suffix=f"rank-{rank:02d}"),
                rank=rank,
                target_case_ids=[case_id],
            )
            for rank in range(1, 11)
        ]
        selection = _selection(plan, {case_id: matches})

        first = qh.build_agent_packets(plan, selection)
        second = qh.build_agent_packets(plan, selection)
        packet = next(
            item for item in first["packets"] if item["assignment_id"] == "functional-a"
        )
        memory = packet["memory"]

        self.assertEqual(first, second)
        self.assertLessEqual(
            len(qh.canonical_json(memory).encode("utf-8")),
            qh.SPECIALIST_PACKET_MAX_BYTES,
        )
        self.assertGreater(memory["omissions"]["record_count"], 0)
        retained_ranks = [item["rank"] for item in memory["records"]]
        omitted_ranks = [item["rank"] for item in memory["omissions"]["records"]]
        self.assertTrue(retained_ranks)
        self.assertLess(max(retained_ranks), min(omitted_ranks))
        qh.validate_agent_packet(packet, plan, memory_selection=selection)

    def test_finalization_rejects_recomputed_only_or_missing_feedback(self) -> None:
        authority = _completed_authority()
        common = {
            "memory_selection": authority["selection"],
            "agent_packet_index": authority["packet_index"],
            "agent_packets": authority["packet_set"],
            "handoff_validation_receipts": authority["receipts"],
        }
        with self.assertRaises(qh.HarnessError) as recomputed_only:
            qh.finalize_run(
                authority["plan"],
                authority["ledger"],
                authority["manifest"],
                None,
                memory_selection=authority["selection"],
            )
        self.assertIn(
            "persisted delivery",
            recomputed_only.exception.message,
        )
        with self.assertRaises(qh.HarnessError) as missing_feedback:
            qh.finalize_run(
                authority["plan"],
                authority["ledger"],
                authority["manifest"],
                None,
                **common,
            )
        self.assertIn("memory-feedback", missing_feedback.exception.details)

    def test_zero_match_selection_still_has_persisted_delivery_and_feedback_proof(self) -> None:
        authority = _completed_authority(with_record=False)
        self.assertEqual("no-memory", authority["selection"]["status"])
        self.assertTrue(
            all("memory" in packet for packet in authority["packet_set"]["packets"])
        )
        self.assertEqual([], memory_delivery_bindings(
            authority["packet_index"], authority["packet_set"]
        ))
        report, _ = qh.finalize_run(
            authority["plan"],
            authority["ledger"],
            authority["manifest"],
            None,
            memory_selection=authority["selection"],
            agent_packet_index=authority["packet_index"],
            agent_packets=authority["packet_set"],
            handoff_validation_receipts=authority["receipts"],
            memory_feedback=authority["feedback"],
        )
        self.assertEqual("partial", report["learning"]["status"])
        self.assertEqual("memory-review", report["learning"]["next_action"])
        self.assertEqual(
            ["observational-workflow"],
            report["learning"]["review_reason_codes"],
        )
        self.assertEqual([], report["learning"]["source_run_ids"])
        self.assertEqual([], report["learning"]["target_case_ids"])
        self.assertEqual([], report["learning"]["target_agent_ids"])
        self.assertEqual([], report["learning"]["target_agents"])
        self.assertEqual(0, report["learning"]["contradiction_count"])
        self.assertEqual([], report["learning"]["contradicted_memory_ids"])
        self.assertEqual(0, report["learning"]["selection"]["unique_record_count"])
        self.assertEqual(0, report["learning"]["delivery"]["binding_count"])
        self.assertEqual(0, report["learning"]["feedback"]["entry_count"])

    def test_finalization_rejects_wrong_packet_or_receipt_digest(self) -> None:
        authority = _completed_authority()
        stale_index = copy.deepcopy(authority["packet_index"])
        stale_index["entries"][0]["packet_digest"] = qh.document_digest("wrong")
        stale_index = qh.seal_artifact(stale_index)
        with self.assertRaises(qh.HarnessError):
            qh.finalize_run(
                authority["plan"],
                authority["ledger"],
                authority["manifest"],
                None,
                memory_selection=authority["selection"],
                agent_packet_index=stale_index,
                agent_packets=authority["packet_set"],
                handoff_validation_receipts=authority["receipts"],
                memory_feedback=authority["feedback"],
            )

        stale_identity = copy.deepcopy(authority["packet_index"])
        stale_identity["entries"][0]["name"] = "Arbitrary Specialist"
        stale_identity = qh.seal_artifact(stale_identity)
        with self.assertRaisesRegex(
            qh.HarnessError, "unknown field"
        ):
            qh.finalize_run(
                authority["plan"],
                authority["ledger"],
                authority["manifest"],
                None,
                memory_selection=authority["selection"],
                agent_packet_index=stale_identity,
                agent_packets=authority["packet_set"],
                handoff_validation_receipts=authority["receipts"],
                memory_feedback=authority["feedback"],
            )

        stale_receipts = copy.deepcopy(authority["receipts"])
        lineage_id = sorted(stale_receipts)[0]
        stale_receipts[lineage_id]["packet_digest"] = qh.document_digest("wrong")
        stale_receipts[lineage_id] = qh.seal_artifact(stale_receipts[lineage_id])
        with self.assertRaises(qh.HarnessError):
            qh.finalize_run(
                authority["plan"],
                authority["ledger"],
                authority["manifest"],
                None,
                memory_selection=authority["selection"],
                agent_packet_index=authority["packet_index"],
                agent_packets=authority["packet_set"],
                handoff_validation_receipts=stale_receipts,
                memory_feedback=authority["feedback"],
            )

    def test_resealed_feedback_cannot_remove_derived_execution_witnesses(self) -> None:
        authority = _completed_authority()
        assert authority["feedback_entry"] is not None
        invalid = copy.deepcopy(authority["feedback"])
        invalid.pop("content_digest")
        invalid["entries"][0]["attempt_ids"] = []
        invalid["entries"][0]["checkpoint_ids"] = []
        invalid["entries"][0]["evidence_ids"] = []
        invalid = qh.seal_artifact(invalid)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(
                authority["plan"], authority["ledger"], authority["manifest"], None,
                memory_selection=authority["selection"],
                agent_packet_index=authority["packet_index"],
                agent_packets=authority["packet_set"],
                handoff_validation_receipts=authority["receipts"],
                memory_feedback=invalid,
            )
        self.assertIn("requires attempt, checkpoint, and evidence", caught.exception.message)

    def test_finalization_rejects_resealed_browser_result_proof(self) -> None:
        authority = _completed_authority()
        tampered_ledger = copy.deepcopy(authority["ledger"])
        tampered_ledger.pop("content_digest")
        source = tampered_ledger["sources"][0]
        execution_proof = source["execution_proof"]
        execution_proof.pop("content_digest")
        tampered_result = execution_proof["action_results"][-1]
        tampered_result["result_digest"] = "sha256:" + "f" * 64
        source["execution_proof"] = qh.seal_artifact(execution_proof)
        source["validation"]["execution_proof_digest"] = source[
            "execution_proof"
        ]["content_digest"]
        projected_result = next(
            action_result
            for coverage in tampered_ledger["coverage"]
            for execution in coverage["executions"]
            if execution["source_attempt_lineage_id"]
            == source["attempt_lineage_id"]
            for checkpoint in execution["checkpoint_results"]
            for action_result in checkpoint["action_results"]
            if action_result["result_id"] == tampered_result["result_id"]
        )
        projected_result["result_digest"] = tampered_result["result_digest"]
        tampered_ledger = qh.seal_artifact(tampered_ledger)
        manifest = qh.build_manifest(authority["plan"], tampered_ledger, None)

        with self.assertRaisesRegex(
            qh.HarnessError,
            "execution proof does not match the ledger source",
        ):
            qh.finalize_run(
                authority["plan"],
                tampered_ledger,
                manifest,
                None,
                memory_selection=authority["selection"],
                agent_packet_index=authority["packet_index"],
                agent_packets=authority["packet_set"],
                handoff_validation_receipts=authority["receipts"],
                memory_feedback=authority["feedback"],
            )

    def test_learning_summary_is_separate_from_product_and_completion(self) -> None:
        authority = _completed_authority()
        without_memory, _ = qh.finalize_run(
            authority["plan"],
            authority["ledger"],
            authority["manifest"],
            None,
        )
        with_memory, _ = qh.finalize_run(
            authority["plan"],
            authority["ledger"],
            authority["manifest"],
            None,
            memory_selection=authority["selection"],
            agent_packet_index=authority["packet_index"],
            agent_packets=authority["packet_set"],
            handoff_validation_receipts=authority["receipts"],
            memory_feedback=authority["feedback"],
        )

        self.assertEqual("disabled", without_memory["learning"]["status"])
        self.assertEqual("memory-enable", without_memory["learning"]["next_action"])
        self.assertEqual([], without_memory["learning"]["source_run_ids"])
        self.assertEqual([], without_memory["learning"]["target_case_ids"])
        self.assertEqual([], without_memory["learning"]["target_agent_ids"])
        self.assertEqual([], without_memory["learning"]["target_agents"])
        self.assertEqual(0, without_memory["learning"]["contradiction_count"])
        self.assertEqual([], without_memory["learning"]["contradicted_memory_ids"])
        self.assertEqual("partial", with_memory["learning"]["status"])
        self.assertNotIn("memory", with_memory)
        self.assertEqual("memory-review", with_memory["learning"]["next_action"])
        self.assertEqual(
            ["checkout-run-delivered"],
            with_memory["learning"]["source_run_ids"],
        )
        self.assertEqual(
            ["checkout.rapid-submit.desktop"],
            with_memory["learning"]["target_case_ids"],
        )
        self.assertEqual(
            ["functional-a"], with_memory["learning"]["target_agent_ids"]
        )
        self.assertEqual(
            [
                {
                    "assignment_id": "functional-a",
                    "agent_id": "functional-a",
                    "title": "Functional QA Specialist",
                    "role": "functional",
                }
            ],
            with_memory["learning"]["target_agents"],
        )
        self.assertEqual(0, with_memory["learning"]["contradiction_count"])
        self.assertEqual([], with_memory["learning"]["contradicted_memory_ids"])
        self.assertEqual(
            1, with_memory["learning"]["selection"]["unique_record_count"]
        )
        self.assertEqual(
            1, with_memory["learning"]["delivery"]["unique_record_count"]
        )
        self.assertEqual(
            without_memory["product_verdict"], with_memory["product_verdict"]
        )
        self.assertEqual(
            without_memory["completion_status"], with_memory["completion_status"]
        )
        self.assertEqual(
            1,
            with_memory["learning"]["feedback"]["use"]["delivered"],
        )
        self.assertEqual(
            1, with_memory["learning"]["feedback"]["validation"]["confirmed"]
        )

    def test_packet_effect_tamper_is_rejected_before_feedback(self) -> None:
        authority = _completed_authority()
        packets = copy.deepcopy(authority["packet_set"])
        packet = next(
            item for item in packets["packets"]
            if item["assignment_id"] == "functional-a"
        )
        packet["memory"]["bindings"][0]["planned_impact"] = "focused-retest"
        with self.assertRaises(qh.HarnessError) as raised:
            build_memory_feedback(
                plan=authority["plan"],
                memory_selection=authority["selection"],
                packet_index=authority["packet_index"],
                packets=packets,
                validation_receipts=authority["receipts"],
                ledger=authority["ledger"],
            )
        self.assertIn("effect-free memory binding", raised.exception.message)

    def test_resealed_feedback_enum_flip_is_rejected_at_finalization(self) -> None:
        authority = _completed_authority()
        tampered = copy.deepcopy(authority["feedback"])
        tampered.pop("content_digest")
        tampered["entries"][0]["validation"] = "contradicted"
        tampered = qh.seal_artifact(tampered)

        with self.assertRaises(qh.HarnessError) as raised:
            qh.finalize_run(
                authority["plan"],
                authority["ledger"],
                authority["manifest"],
                None,
                memory_selection=authority["selection"],
                agent_packet_index=authority["packet_index"],
                agent_packets=authority["packet_set"],
                handoff_validation_receipts=authority["receipts"],
                memory_feedback=tampered,
            )

        self.assertIn("machine-derived comparison", raised.exception.message)


if __name__ == "__main__":
    unittest.main()
