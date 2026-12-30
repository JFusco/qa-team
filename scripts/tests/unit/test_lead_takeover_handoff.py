#!/usr/bin/env python3
"""End-to-end proof for Lead takeover handoff authority."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit import test_orchestration_contract as orchestration_fixtures
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_execution_fixtures import (
    bind_handoff_action_results,
    reserve_ready_assignment,
)
from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attest_fixture_browser_binding,
    bootstrap_decision,
    lead_attachment_lease_observation,
    renew_attachment_lease,
    revoke_fixture_browser_binding,
)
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
        handoff: dict,
        *,
        interrupted: bool = False,
    ) -> dict:
        """Build one ordinary specialist segment from the compiled queue."""

        state = self._initial_state(plan, packet)
        state = reserve_ready_assignment(state, packet["assignment_id"])
        state = attest_fixture_browser_binding(state, packet["assignment_id"])
        claim_id = "claim-specialist"
        for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
            state = qh.advance_browser_claim(
                state,
                event_type=event_type,
                assignment_id=packet["assignment_id"],
                claim_id=claim_id,
            )
        state = renew_attachment_lease(state, packet["assignment_id"])
        for index, action in enumerate(packet["execution_queue"]["actions"]):
            state = qh.start_browser_call(
                state, plan, packet, action["action_id"],
                evaluated_at=LEASE_EVALUATED_AT,
            )
            if interrupted and index == 1:
                return state
            state = self._complete_action(state, action, handoff)
        state = qh.advance_browser_claim(
            state,
            plan=plan,
            event_type="release-requested",
            assignment_id=packet["assignment_id"],
            claim_id=claim_id,
        )
        state = revoke_fixture_browser_binding(
            state, packet["assignment_id"]
        )
        state = qh.advance_browser_claim(
            state,
            plan=plan,
            event_type="release-confirmed",
            assignment_id=packet["assignment_id"],
            claim_id=claim_id,
        )
        bind_handoff_action_results(
            state, plan, handoff, packet["assignment_id"]
        )
        return state

    def _initial_state(
        self, plan: dict, packet: dict, *, lead_owned: bool = False
    ) -> dict:
        resource = self.resource()
        for alias in resource["session_aliases"]:
            if alias["agent_id"] == "functional-a":
                alias["agent_id"] = packet["assignment_id"]
        if lead_owned:
            resource["session_aliases"] = [
                alias
                for alias in resource["session_aliases"]
                if alias["agent_id"] == LEAD_ID
            ]
        setup = {
            "lead_agent_id": LEAD_ID,
            "lead": qh.build_agent_identity(LEAD_ID, "lead"),
            "browser_resources": [resource],
            "assignments": [{
                "assignment_id": packet["assignment_id"],
                "title": packet["title"],
                "roster_slot": packet["roster_slot"],
                "task_label": packet["task_label"],
                "role": packet["roles"][0],
                "browser_resource_id": RESOURCE_ID,
                "authentication_state_id": "auth-a",
                "mutation_keys": ["record-a"],
                "namespace_keys": ["qa-run"],
                "depends_on_assignment_ids": [],
                "execution_wave": 0,
            }],
        }
        bootstrap = (
            qh.build_browser_bootstrap_decision(
                run_id=plan["run_id"],
                plan_digest=qh.document_digest(plan),
                observation={
                    "coordination": {
                        "checked_before_allocation": True,
                        "mid_turn_coordinate_handoff": False,
                        "same_turn_resume": False,
                        "collaboration_channel": True,
                        "max_concurrent_bindings": 0,
                        "evidence_ids": ["delegation-capability-probe"],
                    },
                    "allocations": [],
                },
            )
            if lead_owned
            else bootstrap_decision(plan, setup)
        )
        return qh.build_initial_orchestration_state(
            plan,
            setup,
            {packet["assignment_id"]: packet},
            bootstrap,
        )

    def _complete_action(
        self, state: dict, action: dict, handoff: dict
    ) -> dict:
        checkpoint = next(
            (
                result
                for execution in handoff["executions"]
                if execution["case_id"] == action["case_id"]
                for result in execution["checkpoint_results"]
                if result["checkpoint_id"] == action["checkpoint_id"]
            ),
            None,
        )
        evidence_ids = [] if checkpoint is None else sorted(checkpoint["evidence_ids"])
        observed = action["expected"]
        if checkpoint is not None and checkpoint["status"] == "fail":
            observed = {
                "predicate": action["expected"]["predicate"],
                "value": not action["expected"]["value"],
            }
        result = {
            "call_id": state["browser_calls"][-1]["before"]["call_id"],
            "executor_agent_id": state["browser_calls"][-1]["before"][
                "executor_agent_id"
            ],
            "executor_role": state["browser_calls"][-1]["before"]["executor_role"],
            "executor": state["browser_calls"][-1]["before"]["executor"],
            "status": "completed",
            "mutation_outcome": (
                "applied" if action["mutation_intent"] else "not-applicable"
            ),
            "observed": observed,
            "evidence_ids": evidence_ids,
        }
        if action["operation_kind"] == "accessibility-readiness":
            result["accessibility"] = self.accessibility(
                owner=state["browser_calls"][-1]["before"]["owner_agent_id"]
            )
        return qh.complete_browser_call(state, result)

    def _ordinary_handoff(self, packet: dict) -> dict:
        handoff = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "ordinary"
        )
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        handoff["cleanup"]["artifacts"] = [{
            "artifact_id": f"{packet['attempt_lineage_id']}-cleanup",
            "kind": "application-draft",
            "ownership": "current-run",
            "disposition": "discarded",
            "evidence_ids": ["ev-ordinary-cleanup"],
        }]
        return handoff

    def _orchestration_state(self, plan: dict, packet: dict) -> dict:
        projection = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "lead"
        )
        state = self._initial_state(plan, packet)
        state = reserve_ready_assignment(state, packet["assignment_id"])
        state = attest_fixture_browser_binding(state, packet["assignment_id"])
        claim_id = "claim-specialist"
        for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
            state = qh.advance_browser_claim(
                state,
                event_type=event_type,
                assignment_id=packet["assignment_id"],
                claim_id=claim_id,
            )
        state = renew_attachment_lease(state, packet["assignment_id"])
        readiness = packet["execution_queue"]["actions"][0]
        state = qh.start_browser_call(
            state, plan, packet, readiness["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        failed_call_id = state["browser_calls"][-1]["before"]["call_id"]
        failed_before = state["browser_calls"][-1]["before"]
        state = qh.complete_browser_call(
            state,
            {
                "call_id": failed_call_id,
                "executor_agent_id": failed_before["executor_agent_id"],
                "executor_role": failed_before["executor_role"],
                "executor": failed_before["executor"],
                "status": "interrupted",
                "mutation_outcome": "not-applicable",
                "observed": {"predicate": "accessible", "value": False},
                "evidence_ids": [],
                "interruption_reason": "ownership-conflict",
                "worker_responsive": True,
            },
        )
        state = revoke_fixture_browser_binding(
            state, packet["assignment_id"], reason="fallback"
        )
        state = attest_fixture_browser_binding(state, packet["assignment_id"])
        state = qh.transition_to_lead_fallback(
            state,
            {
                "assignment_id": packet["assignment_id"],
                "failed_call_id": failed_call_id,
                "lead_claim_id": "claim-lead",
                "lead_readiness_call_id": "lead-readiness",
                "status": "interrupted",
                "interruption_reason": "ownership-conflict",
                "worker_responsive": True,
                "observed": {"predicate": "accessible", "value": False},
                "evidence_ids": [],
                "evaluated_at": LEASE_EVALUATED_AT,
                "attachment_lease": lead_attachment_lease_observation(
                    state, packet["assignment_id"]
                ),
            },
        )
        state = self._complete_action(state, readiness, projection)
        for action in packet["execution_queue"]["actions"][1:]:
            state = qh.start_browser_call(
                state, plan, packet, action["action_id"],
                evaluated_at=LEASE_EVALUATED_AT,
            )
            state = self._complete_action(state, action, projection)
        state = qh.advance_browser_claim(
            state,
            plan=plan,
            event_type="release-requested",
            assignment_id=packet["assignment_id"],
            claim_id="claim-lead",
        )
        state = revoke_fixture_browser_binding(
            state, packet["assignment_id"]
        )
        state = qh.advance_browser_claim(
            state,
            plan=plan,
            event_type="release-confirmed",
            assignment_id=packet["assignment_id"],
            claim_id="claim-lead",
        )
        return state

    def _lead_owned_degraded_state(
        self, plan: dict, packet: dict, *, reject_empty_evidence: bool = False
    ) -> dict:
        """Execute the exact queue in one Lead-first degraded lineage."""

        projection = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "lead"
        )
        state = self._initial_state(plan, packet, lead_owned=True)
        state = reserve_ready_assignment(state, packet["assignment_id"])
        state = attest_fixture_browser_binding(state, packet["assignment_id"])
        claim_id = "claim-lead-owned"
        for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
            state = qh.advance_browser_claim(
                state,
                event_type=event_type,
                assignment_id=packet["assignment_id"],
                claim_id=claim_id,
            )
        state = renew_attachment_lease(state, packet["assignment_id"])
        for action in packet["execution_queue"]["actions"]:
            state = qh.start_browser_call(
                state,
                plan,
                packet,
                action["action_id"],
                evaluated_at=LEASE_EVALUATED_AT,
            )
            if reject_empty_evidence and action["checkpoint_id"] != "accessibility-readiness":
                original = copy.deepcopy(state)
                missing_evidence = copy.deepcopy(projection)
                for execution in missing_evidence["executions"]:
                    for checkpoint in execution["checkpoint_results"]:
                        checkpoint["evidence_ids"] = []
                with self.assertRaises(qh.HarnessError) as caught:
                    self._complete_action(state, action, missing_evidence)
                self.assertEqual("browser-call-result:$.evidence_ids", caught.exception.path)
                self.assertEqual(original, state)
            state = self._complete_action(state, action, projection)
        state = qh.advance_browser_claim(
            state,
            plan=plan,
            event_type="release-requested",
            assignment_id=packet["assignment_id"],
            claim_id=claim_id,
        )
        state = revoke_fixture_browser_binding(
            state, packet["assignment_id"]
        )
        state = qh.advance_browser_claim(
            state,
            plan=plan,
            event_type="release-confirmed",
            assignment_id=packet["assignment_id"],
            claim_id=claim_id,
        )
        return state

    def _lead_handoff(
        self, plan: dict, packet: dict, orchestration_state: dict
    ) -> dict:
        handoff = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "lead"
        )
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        handoff["source"] = {
            "agent_id": LEAD_ID,
            "model": "gpt-6-sol",
            "reasoning_effort": "medium",
            "roles": ["functional"],
        }
        terminal = qh.validate_handoff_terminal_segment(
            orchestration_state,
            attempt_lineage_id=packet["attempt_lineage_id"],
            assignment_id=packet["assignment_id"],
            source_agent_id=LEAD_ID,
        )
        execution = handoff["executions"][0]
        execution["segment_id"] = terminal["segment_id"]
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
            "artifact_id": terminal["cleanup_artifact_id"],
            "kind": "application-draft",
            "ownership": "current-run",
            "disposition": "discarded",
            "evidence_ids": ["ev-lead-cleanup"],
        }]
        handoff["execution_authority"] = terminal
        bind_handoff_action_results(
            orchestration_state,
            plan,
            handoff,
            packet["assignment_id"],
        )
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
        handoff = self._lead_handoff(plan, packet, orchestration_state)
        execution = handoff["executions"][0]
        handoff["referrals"] = [{
            "requested_role": "ux-accessibility",
            "reason_code": "accessibility-review",
            "case_ids": [execution["case_id"]],
            "evidence_ids": [execution["evidence"][0]["evidence_id"]],
        }]
        receipt = qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=orchestration_state
        )
        cleanup_referral = copy.deepcopy(handoff)
        cleanup_referral["referrals"][0]["evidence_ids"] = ["ev-lead-cleanup"]
        with self.assertRaisesRegex(qh.HarnessError, "referral evidence"):
            qh.build_handoff_validation_receipt(
                plan, cleanup_referral, orchestration_state=orchestration_state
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
            (LEAD_ID, packet["assignment_id"], "claim-lead-lead"),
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
            [f"{packet['attempt_lineage_id']}-cleanup"],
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
        agent_summary = report["orchestration"]["agents"][0]
        self.assertNotIn("name", agent_summary["assigned_actor"])
        self.assertEqual(
            qh.build_agent_identity(LEAD_ID, "lead"),
            {
                field: agent_summary["actual_executors"][0][field]
                for field in ("agent_id", "title", "role")
            },
        )
        self.assertEqual(
            [(LEAD_ID, "QA Lead")],
            [
                (actor["agent_id"], actor["title"])
                for actor in report["orchestration"]["actors"]
            ],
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

    def test_lead_owned_degraded_run_finalizes_after_evidence_correction(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        state = self._lead_owned_degraded_state(plan, packet, reject_empty_evidence=True)
        lineage = state["attempt_lineages"][0]
        self.assertEqual(1, len(lineage["segments"]))
        self.assertEqual(
            (LEAD_ID, "lead", "completed"),
            tuple(
                lineage["segments"][0][field]
                for field in ("executor_agent_id", "role", "status")
            ),
        )

        handoff = self._lead_handoff(plan, packet, state)
        receipt = qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=state
        )
        ledger = qh.merge_run(
            plan,
            [("lead-owned.json", handoff)],
            None,
            {packet["attempt_lineage_id"]: receipt},
            orchestration_state=state,
        )

        self.assertEqual(LEAD_ID, handoff["source"]["agent_id"])
        self.assertEqual(
            lineage["segments"][0]["segment_id"],
            handoff["executions"][0]["segment_id"],
        )
        self.assertEqual(packet["assignment_id"], receipt["assignment_id"])
        self.assertEqual(LEAD_ID, receipt["source_agent_id"])
        self.assertEqual(packet["assignment_id"], ledger["sources"][0]["assignment_id"])
        self.assertEqual(LEAD_ID, ledger["sources"][0]["agent_id"])

        report, exit_code = qh.finalize_run(
            plan, ledger, qh.build_manifest(plan, ledger, None), None,
            orchestration_summary=qh.build_orchestration_summary(plan["run_id"], [], []),
            observation_log=qh.build_observation_log(plan["run_id"]),
        )
        self.assertEqual(qh.FINAL_PASS, exit_code)
        self.assertEqual("pass", report["product_verdict"])
        self.assertEqual("complete", report["completion_status"])

        ordinary = copy.deepcopy(handoff)
        ordinary.pop("execution_authority")
        ordinary["executions"][0].pop("segment_id")
        with self.assertRaises(qh.HarnessError):
            qh.validate_handoff(ordinary, plan, orchestration_state=state)

    def test_lead_runtime_provenance_survives_receipt_and_ledger_without_guessing(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        state = self._lead_owned_degraded_state(plan, packet)
        for model, effort in (("unreported", "unreported"), ("host-reported-model", "high")):
            with self.subTest(model=model):
                handoff = self._lead_handoff(plan, packet, state)
                from scripts.qa_harness_lib.planning.model_policy import model_for_role
                handoff["source"].update(model=model, reasoning_effort=effort)
                handoff["source"]["runtime"] = {
                    "requested": model_for_role("functional"), "observed": None, "evidence_source": "unreported",
                }
                with self.assertRaises(qh.HarnessError):
                    qh.build_handoff_validation_receipt(plan, handoff, orchestration_state=state)
                handoff["source"]["runtime"]["requested"] = model_for_role("lead")
                receipt = qh.build_handoff_validation_receipt(plan, handoff, orchestration_state=state)
                ledger = qh.merge_run(
                    plan, [("lead.json", handoff)], None,
                    {packet["attempt_lineage_id"]: receipt}, orchestration_state=state,
                )
                qh.validate_ledger(ledger, plan)
                self.assertEqual((model, effort), tuple(ledger["sources"][0][key] for key in ("model", "reasoning_effort")))
                ordinary = copy.deepcopy(handoff)
                ordinary.pop("execution_authority")
                with self.assertRaises(qh.HarnessError):
                    qh.validate_handoff(ordinary, plan, orchestration_state=state)

    def test_planned_specialist_cannot_use_unreported_runtime_provenance(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        handoff = self._ordinary_handoff(packet)
        state = self._specialist_orchestration_state(plan, packet, handoff)
        handoff["source"].update(model="unreported", reasoning_effort="unreported")
        with self.assertRaises(qh.HarnessError):
            qh.validate_handoff(handoff, plan, orchestration_state=state)

    def test_mutation_free_lead_owned_handoff_needs_no_artifact_inventory(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        terminal_operation = plan["workflows"][0]["steps"][-1]["execution"][0]
        terminal_operation.update(
            {
                "action": "assert-visible",
                "expected": {"predicate": "visible", "value": True},
                "mutation": "none",
            }
        )
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        state = self._lead_owned_degraded_state(plan, packet)
        handoff = self._lead_handoff(plan, packet, state)
        completed_without_inventory = copy.deepcopy(handoff)
        completed_without_inventory["cleanup"]["artifacts"] = []
        qh.validate_handoff(
            completed_without_inventory, plan, orchestration_state=state
        )
        handoff["cleanup"] = {
            "status": "not-required",
            "evidence": [],
            "artifacts": [],
            "notes": "The exact compiled queue contains no persistent mutation intent.",
        }

        validated = qh.validate_handoff(
            handoff, plan, orchestration_state=state
        )
        receipt = qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=state
        )
        ledger = qh.merge_run(
            plan,
            [("lead-owned-read-only.json", handoff)],
            None,
            {packet["attempt_lineage_id"]: receipt},
            orchestration_state=state,
        )

        self.assertEqual("not-required", validated["cleanup"]["status"])
        self.assertEqual([], ledger["cleanup"][0]["artifacts"])
        self.assertEqual(
            state["attempt_lineages"][0]["cleanup_artifact_id"],
            ledger["cleanup"][0]["cleanup_artifact_id"],
        )

    def test_mutating_takeover_still_requires_cleanup_and_lineage_inventory(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        state = self._orchestration_state(plan, packet)
        self.assertEqual(
            ["specialist", "lead"],
            [segment["role"] for segment in state["attempt_lineages"][0]["segments"]],
        )
        handoff = self._lead_handoff(plan, packet, state)

        not_required = copy.deepcopy(handoff)
        not_required["cleanup"] = {
            "status": "not-required",
            "evidence": [],
            "artifacts": [],
            "notes": "Incorrectly claims the mutating queue created no cleanup duty.",
        }
        with self.assertRaises(qh.HarnessError) as missing_cleanup:
            qh.validate_handoff(not_required, plan, orchestration_state=state)
        self.assertEqual(
            "not-required cleanup is allowed only for a mutation-free execution queue",
            missing_cleanup.exception.message,
        )
        self.assertEqual("$.cleanup.status", missing_cleanup.exception.path)

        missing_identity = copy.deepcopy(handoff)
        missing_identity["cleanup"]["artifacts"] = []
        with self.assertRaises(qh.HarnessError) as missing_inventory:
            qh.validate_handoff(missing_identity, plan, orchestration_state=state)
        self.assertEqual(
            "takeover cleanup does not contain its stable lineage artifact identity",
            missing_inventory.exception.message,
        )
        self.assertEqual("$.cleanup.artifacts", missing_inventory.exception.path)

    def test_escalated_specialist_packet_to_ledger(self):
        from scripts.tests.unit.test_memory_cli import initialize_run_for_plan, run_cli, write_json
        from scripts.tests.unit.test_model_routing_contract import ModelRoutingContractTests
        from qa_harness_lib.planning.model_policy import model_for_role
        from qa_harness_lib.execution.ledger_sources import validate_ledger_sources
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = plan["coverage"][:1]
        plan["agent_assignments"] = plan["agent_assignments"][:1]
        refresh_plan_intake(plan)
        with tempfile.TemporaryDirectory() as tmp:
            root = initialize_run_for_plan(Path(tmp), plan)
            qh.atomic_write_json(root / "intake.json", plan["contract"]["intake"])
            path = write_json(root / "plan.json", plan)
            event = write_json(root / "rejection.json", ModelRoutingContractTests.rejection_event())
            for args in [
                ("model-capability-escalate", "--input", str(event), "--plan", str(path), "--out", str(path)),
                ("agent-packets", "--plan", str(path)),
                ("run-next", "--evaluated-at", "2026-09-10T15:30:00Z"),
            ]:
                code, _, errors = run_cli(*args, "--run-dir", str(root))
                self.assertEqual(0, code, errors)
            plan = json.loads(path.read_text())
            packet = json.loads((root / "packets/functional-sol/packet.json").read_text())
            self.assertEqual([packet], qh.build_agent_packets(plan)["packets"])
        handoff = self._ordinary_handoff(packet)
        handoff["source"].update(agent_id="functional-sol", **model_for_role("lead"))
        handoff["source"]["runtime"] = {
            "requested": model_for_role("lead"), "observed": None, "evidence_source": "unreported",
        }
        state = self._specialist_orchestration_state(plan, packet, handoff)
        receipt = qh.build_handoff_validation_receipt(plan, handoff, orchestration_state=state)
        ledger = qh.merge_run(plan, [("sol.json", handoff)], None,
                              {packet["attempt_lineage_id"]: receipt}, orchestration_state=state)
        qh.validate_ledger(ledger, plan)
        sources = copy.deepcopy(ledger["sources"])
        sources[0]["runtime"]["requested"] = model_for_role("functional")
        with self.assertRaises(qh.HarnessError):
            validate_ledger_sources(sources, {"functional-sol": plan["agent_assignments"][0]}, "ledger")

    def test_ordinary_handoff_binds_latest_segment_tip_and_cleanup_identity(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packet = qh.build_agent_packets(plan)["packets"][0]
        handoff = self._ordinary_handoff(packet)
        orchestration_state = qh.validate_orchestration_state(
            self._specialist_orchestration_state(plan, packet, handoff)
        )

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
        self.assertEqual(
            f"{packet['attempt_lineage_id']}-handoff",
            authority["handoff_tip_id"],
        )
        self.assertEqual(
            f"{packet['attempt_lineage_id']}-cleanup",
            authority["cleanup_artifact_id"],
        )
        self.assertEqual(packet["attempt_lineage_id"], ledger["cleanup"][0]["attempt_lineage_id"])
        self.assertEqual(
            f"{packet['attempt_lineage_id']}-handoff",
            ledger["cleanup"][0]["handoff_tip_id"],
        )
        self.assertEqual(
            f"{packet['attempt_lineage_id']}-cleanup",
            ledger["cleanup"][0]["cleanup_artifact_id"],
        )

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
            plan, packet, ordinary, interrupted=True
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
        handoff = self._lead_handoff(plan, packet, orchestration_state)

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
