#!/usr/bin/env python3
"""End-to-end proof for Lead takeover handoff authority."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit import test_orchestration_contract as orchestration_fixtures
from scripts.tests.unit import test_orchestration_recovery_edges as recovery_fixtures
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_result_fixtures import passing_handoff
from scripts.tests.unit.test_memory_cli import run_cli, write_json


LEAD_ID = orchestration_fixtures.LEAD_ID
RESOURCE_ID = orchestration_fixtures.RESOURCE_ID


class LeadTakeoverHandoffTests(
    unittest.TestCase, orchestration_fixtures.OrchestrationFixtures
):
    def _specialist_orchestration_state(
        self,
        plan: dict,
        packet: dict,
        *,
        interrupted: bool = False,
    ) -> dict:
        """Build one ordinary specialist segment with exact readiness proof."""

        with mock.patch.multiple(
            orchestration_fixtures,
            RUN_ID=plan["run_id"],
            ASSIGNMENT_ID=packet["assignment_id"],
            LINEAGE_ID=packet["attempt_lineage_id"],
        ):
            readiness = self.before(
                "specialist-readiness",
                1,
                claim_event_id="claim-event-03",
                operation_kind="accessibility-readiness",
            )
            readiness_after = self.after(
                readiness, accessibility=self.accessibility()
            )
            operation = self.before(
                "specialist-product-check",
                2,
                claim_event_id="claim-event-04",
                predecessor=readiness_after["content_digest"],
            )
            operation_after = (
                self.after(
                    operation,
                    status="timed-out",
                    state_class="access-interruption",
                    interruption_reason="browser-timeout",
                    worker_responsive=True,
                )
                if interrupted
                else self.after(operation)
            )
            document = qh.seal_artifact({
                "schema_version": qh.SCHEMA_VERSION,
                "kind": "orchestration-state",
                "run_id": plan["run_id"],
                "plan_digest": qh.document_digest(plan),
                "lead_agent_id": LEAD_ID,
                "browser_resources": [self.resource()],
                "assignment_locks": [self.assignment()],
                "authorizations": [],
                "claim_history": self.claim_history(
                    specialist_readiness=(
                        readiness["call_id"],
                        readiness_after["content_digest"],
                    )
                ),
                "attempt_lineages": [
                    self.lineage(
                        specialist_status=(
                            "timed-out" if interrupted else "completed"
                        )
                    )
                ],
                "browser_calls": [
                    {"before": readiness, "after": readiness_after},
                    {"before": operation, "after": operation_after},
                ],
                "blockers": [],
            })
        return document

    def _ordinary_handoff(self, packet: dict) -> dict:
        handoff = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "ordinary"
        )
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        handoff["cleanup"]["artifacts"] = [{
            "artifact_id": "cleanup-context",
            "kind": "application-draft",
            "ownership": "current-run",
            "disposition": "discarded",
            "evidence_ids": ["ev-ordinary-cleanup"],
        }]
        return handoff

    def _orchestration_state(self, plan: dict, packet: dict) -> dict:
        with mock.patch.multiple(
            orchestration_fixtures,
            RUN_ID=plan["run_id"],
            ASSIGNMENT_ID=packet["assignment_id"],
            LINEAGE_ID=packet["attempt_lineage_id"],
        ):
            claims, calls = (
                recovery_fixtures.AggregateAndFallbackTests.fallback_calls(
                    self
                )
            )
            document = qh.seal_artifact({
                "schema_version": qh.SCHEMA_VERSION,
                "kind": "orchestration-state",
                "run_id": plan["run_id"],
                "plan_digest": qh.document_digest(plan),
                "lead_agent_id": LEAD_ID,
                "browser_resources": [self.resource()],
                "assignment_locks": [self.assignment()],
                "authorizations": [],
                "claim_history": claims,
                "attempt_lineages": [
                    self.lineage(
                        with_lead=True, specialist_status="interrupted"
                    )
                ],
                "browser_calls": calls,
                "blockers": [],
            })
        return qh.validate_orchestration_state(document)

    def _lead_handoff(
        self, packet: dict, orchestration_state: dict
    ) -> dict:
        handoff = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "lead"
        )
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        handoff["source"] = {
            "agent_id": LEAD_ID,
            "model": "gpt-5.6-terra",
            "reasoning_effort": "medium",
            "roles": ["functional"],
        }
        execution = handoff["executions"][0]
        execution["segment_id"] = "segment-lead"
        execution["evidence"].extend([
            {
                "evidence_id": "ev-lead-console",
                "kind": "console",
                "summary": "No correlated console exception.",
                "redaction_status": "reviewed-safe",
            },
            {
                "evidence_id": "ev-lead-network",
                "kind": "network",
                "summary": "POST /orders returned one successful response.",
                "redaction_status": "reviewed-safe",
            },
        ])
        handoff["cleanup"]["artifacts"] = [{
            "artifact_id": "cleanup-context",
            "kind": "application-draft",
            "ownership": "current-run",
            "disposition": "discarded",
            "evidence_ids": ["ev-lead-cleanup"],
        }]
        handoff["execution_authority"] = {
            "assignment_id": packet["assignment_id"],
            "attempt_lineage_id": packet["attempt_lineage_id"],
            "executor_agent_id": LEAD_ID,
            "executor_role": "lead",
            "segment_id": "segment-lead",
            "browser_resource_id": RESOURCE_ID,
            "claim_id": "claim-lead",
            "lease_generation": 2,
            "handoff_tip_id": "handoff-tip",
            "cleanup_artifact_id": "cleanup-context",
            "orchestration_state_digest": orchestration_state["content_digest"],
        }
        return handoff

    def test_recovered_lead_tip_is_the_only_merged_product_result(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        orchestration_state = self._orchestration_state(plan, packet)
        handoff = self._lead_handoff(packet, orchestration_state)
        receipt = qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=orchestration_state
        )
        lineage_id = packet["attempt_lineage_id"]
        with self.assertRaises(qh.HarnessError) as missing_state:
            qh.merge_run(
                plan,
                [("lead.json", handoff)],
                None,
                {lineage_id: receipt},
            )
        self.assertEqual(
            "TAKEOVER_ORCHESTRATION_STATE_REQUIRED",
            missing_state.exception.error_code,
        )
        ledger = qh.merge_run(
            plan,
            [("lead.json", handoff)],
            None,
            {lineage_id: receipt},
            orchestration_state=orchestration_state,
        )

        row = ledger["coverage"][0]
        self.assertEqual("pass", row["disposition"])
        self.assertEqual(1, len(row["executions"]))
        execution = row["executions"][0]
        self.assertEqual(
            (LEAD_ID, packet["assignment_id"], "segment-lead"),
            (
                execution["source_agent"],
                execution["source_assignment_id"],
                execution["segment_id"],
            ),
        )
        self.assertEqual([], ledger["findings"])
        self.assertEqual(1, len(ledger["sources"]))
        self.assertEqual(1, len(ledger["cleanup"]))
        self.assertEqual(
            ["cleanup-context"],
            [
                item["artifact_id"]
                for item in ledger["cleanup"][0]["artifacts"]
            ],
        )
        self.assertEqual(packet["assignment_id"], receipt["assignment_id"])
        self.assertEqual(LEAD_ID, receipt["source_agent_id"])

        manifest = qh.build_manifest(plan, ledger, None)
        summary = qh.build_orchestration_summary(
            plan["run_id"],
            [],
            [{
                "incident_id": "specialist-browser-timeout",
                "status": "recovered",
            }],
        )
        report, exit_code = qh.finalize_run(
            plan,
            ledger,
            manifest,
            None,
            orchestration_summary=summary,
            observation_log=qh.build_observation_log(plan["run_id"]),
        )
        self.assertEqual(qh.FINAL_PASS, exit_code)
        self.assertEqual("pass", report["product_verdict"])
        self.assertEqual("recovered", report["qa_orchestration_status"])
        self.assertEqual("complete", report["completion_status"])
        self.assertEqual(
            "invoked", report["orchestration"]["agents"][0]["status"]
        )

        with self.assertRaises(qh.HarnessError) as caught:
            qh.merge_run(
                plan,
                [
                    ("lead.json", handoff),
                    ("duplicate-tip.json", copy.deepcopy(handoff)),
                ],
                None,
                {lineage_id: receipt},
                orchestration_state=orchestration_state,
            )
        self.assertEqual(
            "DUPLICATE_HANDOFF_LINEAGE", caught.exception.error_code
        )

    def test_ordinary_handoff_binds_latest_segment_tip_and_cleanup_identity(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        orchestration_state = qh.validate_orchestration_state(
            self._specialist_orchestration_state(plan, packet)
        )
        handoff = self._ordinary_handoff(packet)

        qh.validate_handoff(
            handoff, plan, orchestration_state=orchestration_state
        )
        receipt = qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=orchestration_state
        )
        ledger = qh.merge_run(
            plan,
            [("ordinary.json", handoff)],
            None,
            {packet["attempt_lineage_id"]: receipt},
            orchestration_state=orchestration_state,
        )

        authority = ledger["sources"][0]["lineage_authority"]
        self.assertEqual("handoff-tip", authority["handoff_tip_id"])
        self.assertEqual("cleanup-context", authority["cleanup_artifact_id"])
        self.assertEqual(packet["attempt_lineage_id"], ledger["cleanup"][0]["attempt_lineage_id"])
        self.assertEqual("handoff-tip", ledger["cleanup"][0]["handoff_tip_id"])
        self.assertEqual("cleanup-context", ledger["cleanup"][0]["cleanup_artifact_id"])

    def test_stale_or_timed_out_specialist_handoff_is_not_accepted(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        ordinary = self._ordinary_handoff(packet)

        lead_state = self._orchestration_state(plan, packet)
        with self.assertRaises(qh.HarnessError):
            qh.validate_handoff(
                ordinary, plan, orchestration_state=lead_state
            )

        timed_out_state = self._specialist_orchestration_state(
            plan, packet, interrupted=True
        )
        with self.assertRaises(qh.HarnessError):
            qh.validate_handoff(
                ordinary, plan, orchestration_state=timed_out_state
            )

    def test_cli_receipt_resolves_takeover_to_the_specialist_packet(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        orchestration_state = self._orchestration_state(plan, packet)
        handoff = self._lead_handoff(packet, orchestration_state)

        with tempfile.TemporaryDirectory() as temporary:
            run_dir = qh.initialize_run_layout(
                temporary, plan["run_id"]
            )["run_dir"]
            plan_path = write_json(run_dir / "plan.json", plan)
            handoff_path = write_json(
                run_dir / "handoffs" / "lead.json", handoff
            )
            write_json(
                run_dir
                / "packets"
                / packet["assignment_id"]
                / "packet.json",
                packet,
            )
            write_json(
                run_dir / "orchestration" / "state.json",
                orchestration_state,
            )
            receipt_path = (
                run_dir
                / "orchestration"
                / "handoff-validations"
                / f"{packet['attempt_lineage_id']}.specialist.json"
            )
            code, stdout, stderr = run_cli(
                "validate",
                "--kind",
                "handoff",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(handoff_path),
                "--receipt-out",
                str(receipt_path),
            )

            self.assertEqual(qh.EXIT_OK, code, stderr)
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual(stdout[0], receipt)
            self.assertEqual(packet["assignment_id"], receipt["assignment_id"])
            self.assertEqual(LEAD_ID, receipt["source_agent_id"])


if __name__ == "__main__":
    unittest.main()
