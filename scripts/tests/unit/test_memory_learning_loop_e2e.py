#!/usr/bin/env python3
"""Three-run black-box learning-loop proof driven by canonical run-next actions."""

from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from qa_harness_lib.orchestration.run_next_contract import HARNESS_PATH
from scripts.tests.unit.learning_loop_e2e_fixtures import (
    SOURCE_ASSIGNMENT_ID,
    TARGET_ASSIGNMENT_ID,
    _read,
    _run_ok,
    drive_run_next_learning_run,
)
from scripts.tests.unit.test_memory_cli import (
    enable_learning_workspace,
    read_physical_packets,
)
from scripts.tests.unit.test_memory_e2e import QUERY_AS_OF, _plan_for_run
from scripts.tests.unit.test_memory_retrieval import initialize_catalog


RUN_B_EVALUATED_AT = "2026-09-05T15:14:00Z"
RUN_C_AS_OF = "2026-09-05T15:15:00Z"
RUN_C_EVALUATED_AT = "2026-09-05T15:16:00Z"


def _scenario_plan(run_id: str) -> dict:
    plan = _plan_for_run(run_id)
    secondary = copy.deepcopy(plan["workflows"][0])
    secondary["workflow_id"] = "place-order-regression"
    secondary["title"] = "Exercise the regression order path"
    plan["workflows"].append(secondary)
    for case in plan["coverage"]:
        if case["case_id"] == "checkout.regression.desktop":
            case["workflow_id"] = secondary["workflow_id"]
    return qh.validate_plan(plan)


def _learning_plan(run_id: str) -> dict:
    plan = _scenario_plan(run_id)
    target = next(
        item
        for item in plan["agent_assignments"]
        if item["agent_id"] == TARGET_ASSIGNMENT_ID
    )
    target["knowledge_depends_on_assignment_ids"] = [SOURCE_ASSIGNMENT_ID]
    return qh.validate_plan(plan)


def _action(
    actions: list[dict], reason: str, *, assignment_id: str | None = None
) -> dict:
    return next(
        row
        for row in actions
        if row["reason_code"] == reason
        and (
            assignment_id is None
            or row["assignment"]["assignment_id"] == assignment_id
        )
    )


def _authority(action: dict, name: str) -> dict:
    return next(row for row in action["authority_digests"] if row["name"] == name)


class MemoryThreeRunLearningLoopTests(unittest.TestCase):
    def assertReasonsInOrder(self, actions: list[dict], *reasons: str) -> None:
        sequence = [row["reason_code"] for row in actions]
        cursor = -1
        for reason in reasons:
            cursor = sequence.index(reason, cursor + 1)

    def assertReducerTail(self, run: dict) -> None:
        self.assertReasonsInOrder(
            run["actions"],
            "ledger-merge-required",
            "feedback-seal-required",
            "manifest-generation-required",
            "finalization-required",
            "memory-review-approval-required",
        )
        run_dir = run["run_dir"]
        ledger = _action(run["actions"], "ledger-merge-required")
        self.assertEqual(
            [
                HARNESS_PATH,
                "merge",
                "--plan",
                str(run_dir / "plan.json"),
                "--run-dir",
                str(run_dir),
                "--handoffs-dir",
                str(run_dir / "handoffs"),
                "--triage",
                str(run_dir / "triage.json"),
                "--out",
                str(run_dir / "ledger.json"),
            ],
            ledger["argv"],
        )
        feedback = _action(run["actions"], "feedback-seal-required")
        self.assertEqual(
            [
                HARNESS_PATH,
                "learning-feedback",
                "--run-dir",
                str(run_dir),
                "--plan",
                str(run_dir / "plan.json"),
                "--ledger",
                str(run_dir / "ledger.json"),
            ],
            feedback["argv"],
        )
        finalization = _action(run["actions"], "finalization-required")
        self.assertEqual("python3", finalization["command"])
        self.assertEqual([HARNESS_PATH, "finalize"], finalization["argv"][:2])
        self.assertIn("--learning-evaluated-at", finalization["argv"])

    def test_current_schema_learning_is_recalled_consumed_forwarded_and_recalled_again(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workspace = root / "workspace"
            memory_dir = enable_learning_workspace(workspace)
            initialize_catalog(memory_dir)

            run_a = drive_run_next_learning_run(
                workspace,
                _scenario_plan("checkout-run-a"),
                as_of=QUERY_AS_OF,
                evaluated_at=QUERY_AS_OF,
                functional_pass=False,
            )
            self.assertReducerTail(run_a)
            self.assertReasonsInOrder(
                run_a["actions"],
                "intake-required",
                "plan-required",
                "orchestration-setup-required",
                "browser-bootstrap-observation-required",
                "orchestration-init-required",
                "claim-request-required",
            )
            recall_a = _action(run_a["actions"], "plan-required")
            self.assertEqual(
                {"mapper-query", "mapper-results"},
                {
                    row["name"]
                    for row in recall_a["authority_digests"]
                    if row["name"].startswith("mapper-")
                },
            )
            packet_delivery_a = _action(
                run_a["actions"], "orchestration-setup-required"
            )
            packet_authorities_a = {
                row["name"] for row in packet_delivery_a["authority_digests"]
            }
            self.assertIn("memory-selection", packet_authorities_a)
            self.assertIn("packet-index", packet_authorities_a)

            report_a = run_a["report_value"]
            promotion_a = _read(run_a["run_dir"] / "learning" / "promotion.json")
            catalog_path = memory_dir / "checkout-staging" / "catalog.json"
            catalog_a = _read(catalog_path)
            activated_ids = {row["memory_id"] for row in promotion_a["activated"]}
            source_record = next(
                record
                for record in catalog_a["records"]
                if record["memory_kind"] == "workflow"
                and record["memory_id"] in activated_ids
                and record["observations"][0]["payload"]["workflow"]["workflow_id"]
                == "place-order-regression"
            )
            self.assertEqual(qh.SCHEMA_VERSION, report_a["schema_version"])
            self.assertEqual(qh.MEMORY_SCHEMA_VERSION, promotion_a["schema_version"])
            self.assertEqual("active", source_record["status"])
            self.assertEqual(
                {"checkout-run-a"},
                {row["run_id"] for row in source_record["observations"]},
            )
            self.assertEqual(
                promotion_a["catalog_after_digest"], catalog_a["content_digest"]
            )

            plan_b = _learning_plan("checkout-run-b")
            run_b = drive_run_next_learning_run(
                workspace,
                plan_b,
                as_of=QUERY_AS_OF,
                evaluated_at=RUN_B_EVALUATED_AT,
                functional_pass=False,
            )
            self.assertReducerTail(run_b)
            run_b_dir = run_b["run_dir"]
            canonical_plan_b = _read(run_b["plan"])
            results_b = _read(run_b_dir / "learning" / "plan-results.json")
            selection_b = _read(run_b_dir / "learning" / "selection.json")
            packet_index_b = _read(run_b_dir / "packets" / "index.json")
            packets_b = read_physical_packets(run_b_dir)
            packets_by_assignment = {
                packet["assignment_id"]: packet for packet in packets_b
            }
            source_match = next(
                match
                for match in results_b["matches"]
                if match["record"]["memory_id"] == source_record["memory_id"]
            )
            consumer_packet = packets_by_assignment[TARGET_ASSIGNMENT_ID]
            next(
                row
                for row in consumer_packet["memory"]["bindings"]
                if row["memory_id"] == source_record["memory_id"]
                and row["case_id"] == "checkout.regression.desktop"
            )
            source_packet_record = next(
                row
                for row in consumer_packet["memory"]["records"]
                if row["memory_id"] == source_record["memory_id"]
            )
            recall_b = _action(run_b["actions"], "plan-required")
            self.assertEqual(
                qh.document_digest(
                    _read(run_b_dir / "learning" / "mapper-results.json")
                ),
                _authority(recall_b, "mapper-results")["digest"],
            )
            self.assertEqual(
                [
                    HARNESS_PATH,
                    "agent-packets",
                    "--plan",
                    str(run_b_dir / "plan-input.json"),
                    "--run-dir",
                    str(run_b_dir),
                ],
                recall_b["argv"],
            )
            packet_delivery_b = _action(
                run_b["actions"], "orchestration-setup-required"
            )
            self.assertEqual(
                qh.document_digest(selection_b),
                _authority(packet_delivery_b, "memory-selection")["digest"],
            )
            self.assertEqual(qh.SCHEMA_VERSION, canonical_plan_b["schema_version"])
            self.assertEqual(qh.MEMORY_SCHEMA_VERSION, results_b["schema_version"])
            self.assertEqual(catalog_a["content_digest"], results_b["catalog_digest"])
            self.assertEqual(results_b["content_digest"], selection_b["results_digest"])
            self.assertEqual(source_record, source_match["record"])
            self.assertEqual(source_record, source_packet_record["record"])
            self.assertEqual(
                consumer_packet["content_digest"],
                next(
                    row["packet_digest"]
                    for row in packet_index_b["entries"]
                    if row["assignment_id"] == TARGET_ASSIGNMENT_ID
                ),
            )

            source_handoff = _read(
                run_b_dir / "handoffs" / f"{SOURCE_ASSIGNMENT_ID}.json"
            )
            source_receipt = _read(
                run_b_dir
                / "orchestration"
                / "handoff-validations"
                / f"{source_handoff['attempt_lineage_id']}.specialist.json"
            )
            peer_path = (
                run_b_dir
                / "learning"
                / "peer-insights"
                / f"{TARGET_ASSIGNMENT_ID}.json"
            )
            peer = _read(peer_path)
            finding_insight = next(
                row
                for row in peer["insights"]
                if row["signal_kind"] == "validated-finding"
            )
            self.assertEqual(qh.MEMORY_SCHEMA_VERSION, peer["schema_version"])
            self.assertEqual(qh.document_digest(plan_b), peer["plan_digest"])
            self.assertEqual(
                source_receipt["content_digest"],
                finding_insight["validation_receipt_digest"],
            )
            self.assertEqual(
                source_receipt["handoff_digest"],
                finding_insight["source_handoff_digest"],
            )
            self.assertEqual(SOURCE_ASSIGNMENT_ID, finding_insight["source_assignment_id"])
            self.assertEqual(TARGET_ASSIGNMENT_ID, finding_insight["target_assignment_id"])
            self.assertEqual(0, finding_insight["source_wave"])
            self.assertEqual(1, finding_insight["target_wave"])

            target_claim = _action(
                run_b["actions"],
                "claim-request-required",
                assignment_id=TARGET_ASSIGNMENT_ID,
            )
            target_claim_state = run_b["action_states"][target_claim["action_id"]]
            target_lane = next(
                row
                for row in target_claim_state["assignment_lanes"]
                if row["assignment_id"] == TARGET_ASSIGNMENT_ID
            )
            self.assertEqual(
                [
                    HARNESS_PATH,
                    "browser-claim-event",
                    "--run-dir",
                    str(run_b_dir),
                    "--event-type",
                    "claim-requested",
                    "--assignment-id",
                    TARGET_ASSIGNMENT_ID,
                    "--claim-id",
                    f"claim-{TARGET_ASSIGNMENT_ID}",
                ],
                target_claim["argv"][:10],
            )
            self.assertEqual(
                [
                    "--expected-lane-revision",
                    str(target_lane["revision"]),
                    "--expected-lane-digest",
                    qh.assignment_lane_authority_digest(
                        target_claim_state, TARGET_ASSIGNMENT_ID
                    ),
                ],
                target_claim["argv"][10:],
            )
            self.assertEqual(
                qh.document_digest(peer),
                _authority(
                    target_claim, f"peer-insights-{TARGET_ASSIGNMENT_ID}"
                )["digest"],
            )
            final_state_b = _read(run_b_dir / "orchestration" / "state.json")
            target_lineage = next(
                row
                for row in final_state_b["attempt_lineages"]
                if row["assignment_id"] == TARGET_ASSIGNMENT_ID
            )
            self.assertEqual(peer["content_digest"], target_lineage["peer_insights_digest"])
            self.assertEqual(
                target_lineage["peer_insights_accepted_state_digest"],
                target_claim_state["content_digest"],
            )
            self.assertEqual(
                qh.document_digest(target_claim_state),
                _authority(target_claim, "orchestration-state")["digest"],
            )
            target_handoff_required = _action(
                run_b["actions"],
                "handoff-required",
                assignment_id=TARGET_ASSIGNMENT_ID,
            )
            self.assertEqual(
                str(run_b_dir / "handoffs" / f"{TARGET_ASSIGNMENT_ID}.json"),
                target_handoff_required["required_input"]["path"],
            )
            self.assertEqual(
                f"{qh.SCHEMA_VERSION}#handoff",
                target_handoff_required["required_input"]["schema_id"],
            )

            feedback_b = _read(run_b_dir / "learning" / "feedback.json")
            confirmed_feedback = next(
                row
                for row in feedback_b["entries"]
                if row["memory_id"] == source_record["memory_id"]
                and row["assignment_id"] == TARGET_ASSIGNMENT_ID
            )
            self.assertEqual("exercised", confirmed_feedback["use"])
            self.assertEqual("none", confirmed_feedback["impact"])
            self.assertEqual("confirmed", confirmed_feedback["validation"])
            self.assertEqual(
                consumer_packet["content_digest"], confirmed_feedback["packet_digest"]
            )
            self.assertEqual(
                source_record["content_digest"], confirmed_feedback["record_digest"]
            )

            report_b = run_b["report_value"]
            learning_b = _read(run_b_dir / "learning" / "report.json")
            promotion_b = _read(run_b_dir / "learning" / "promotion.json")
            transaction_b = _read(
                run_b_dir / "learning" / "finalization-transaction.json"
            )
            catalog_b = _read(catalog_path)
            updated_record = next(
                record
                for record in catalog_b["records"]
                if record["memory_id"] == source_record["memory_id"]
            )
            source_outcome = next(
                (
                    (bucket, row)
                    for bucket in (
                        "activated",
                        "updated-active",
                        "aggregated-pending",
                        "quarantined",
                        "held",
                        "noop",
                    )
                    for row in promotion_b[bucket]
                    if row["memory_id"] == source_record["memory_id"]
                ),
                None,
            )
            self.assertIsNotNone(source_outcome)
            assert source_outcome is not None
            source_outcome_bucket, updated_outcome = source_outcome
            self.assertEqual("updated-active", source_outcome_bucket)
            confirmed_trace = next(
                row
                for row in learning_b["trace"]
                if row["memory_id"] == source_record["memory_id"]
                and row["target_agent_id"] == TARGET_ASSIGNMENT_ID
            )
            self.assertEqual("partial", report_b["learning"]["status"])
            self.assertEqual("memory-review", report_b["learning"]["next_action"])
            self.assertGreaterEqual(
                report_b["learning"]["feedback"]["validation"]["confirmed"], 1
            )
            self.assertEqual("confirmed", confirmed_trace["validation"])
            self.assertEqual("exercised", confirmed_trace["use"])
            self.assertEqual(["ev-regression-ui"], confirmed_trace["evidence_ids"])
            self.assertEqual("active", updated_record["status"])
            self.assertNotEqual(
                source_record["content_digest"], updated_record["content_digest"]
            )
            self.assertEqual(
                updated_record["content_digest"], updated_outcome["record_digest"]
            )
            self.assertEqual(
                {"checkout-run-a", "checkout-run-b"},
                {row["run_id"] for row in updated_record["observations"]},
            )
            self.assertEqual(
                promotion_b["catalog_after_digest"], catalog_b["content_digest"]
            )
            self.assertEqual(
                qh.MEMORY_SCHEMA_VERSION, transaction_b["schema_version"]
            )
            self.assertEqual(
                "learning-finalization-transaction", transaction_b["kind"]
            )
            self.assertEqual(
                selection_b["content_digest"],
                transaction_b["authority_digests"]["selection"],
            )
            self.assertEqual(
                packet_index_b["content_digest"],
                transaction_b["authority_digests"]["packet_index"],
            )
            self.assertEqual(
                feedback_b["content_digest"],
                transaction_b["authority_digests"]["feedback"],
            )
            self.assertEqual(promotion_b, transaction_b["outputs"]["promotion"])
            self.assertEqual(learning_b, transaction_b["outputs"]["learning_report"])
            final_doctor = _run_ok(
                "memory-doctor",
                "--workspace-root",
                str(workspace),
                "--run-id",
                plan_b["run_id"],
            )[-1]
            self.assertEqual("healthy", final_doctor["status"])
            self.assertEqual("none", final_doctor["next_action"])
            review_check = next(
                row for row in final_doctor["checks"] if row["check_id"] == "review"
            )
            self.assertEqual("pass", review_check["status"])
            self.assertEqual("MEMORY_REVIEW_COMPLETE", review_check["code"])

            run_c = drive_run_next_learning_run(
                workspace,
                _scenario_plan("checkout-run-c"),
                as_of=RUN_C_AS_OF,
                evaluated_at=RUN_C_EVALUATED_AT,
                functional_pass=True,
            )
            self.assertReducerTail(run_c)
            results_c = _read(run_c["run_dir"] / "learning" / "plan-results.json")
            selection_c = _read(run_c["run_dir"] / "learning" / "selection.json")
            match_c = next(
                row
                for row in results_c["matches"]
                if row["record"]["memory_id"] == updated_record["memory_id"]
            )
            packet_c = next(
                packet
                for packet in read_physical_packets(run_c["run_dir"])
                if packet["assignment_id"] == SOURCE_ASSIGNMENT_ID
            )
            packet_record_c = next(
                row["record"]
                for row in packet_c["memory"]["records"]
                if row["memory_id"] == updated_record["memory_id"]
            )
            recall_c = _action(run_c["actions"], "plan-required")
            self.assertEqual(
                qh.document_digest(
                    _read(run_c["run_dir"] / "learning" / "mapper-results.json")
                ),
                _authority(recall_c, "mapper-results")["digest"],
            )
            self.assertEqual(qh.MEMORY_SCHEMA_VERSION, results_c["schema_version"])
            self.assertEqual(catalog_b["content_digest"], results_c["catalog_digest"])
            self.assertEqual(results_c["content_digest"], selection_c["results_digest"])
            self.assertEqual(updated_record, match_c["record"])
            self.assertEqual(updated_record, packet_record_c)
            self.assertEqual("active", packet_record_c["status"])
            self.assertEqual(
                {"checkout-run-a", "checkout-run-b"},
                {row["run_id"] for row in packet_record_c["observations"]},
            )
            report_c = run_c["report_value"]
            self.assertEqual(qh.SCHEMA_VERSION, report_c["schema_version"])
            self.assertGreater(report_c["learning"]["delivery"]["binding_count"], 0)


if __name__ == "__main__":
    unittest.main()
