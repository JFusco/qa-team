#!/usr/bin/env python3
"""Recovery of one interrupted compiled fill without losing its completed prefix."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.orchestration.run_next import reduce_run_next
from qa_harness_lib.orchestration.run_next_contract import validate_run_next_action
from qa_harness_lib.orchestration.scheduler import schedule_ready_assignments
from scripts.tests.unit.harness_browser_fixtures import LEASE_EVALUATED_AT
from scripts.tests.unit.harness_execution_fixtures import finish_assignment
from scripts.tests.unit.harness_result_fixtures import passing_handoff
from scripts.tests.unit.lead_mid_queue_fixtures import ASSIGNMENT_ID, MidQueueFixture


class LeadMidQueueFallbackTests(unittest.TestCase):
    def ready_lead(self, fixture: MidQueueFixture) -> tuple[dict, dict]:
        state = fixture.lead_bound(fixture.interrupted())
        request = fixture.request(state)
        state = qh.transition_to_lead_fallback(state, request)
        return fixture.complete(state, fixture.actions[0]), request

    def test_interrupted_fill_recovers_prefix_then_completes_dependent_and_report(self):
        fixture = MidQueueFixture(dependent=True)
        state = fixture.lead_bound(fixture.interrupted())
        specialist_calls = copy.deepcopy(state["browser_calls"])
        request = fixture.request(state)
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = fixture.materialize(Path(temporary), state)
            action = reduce_run_next(
                run_dir, evaluated_at=LEASE_EVALUATED_AT,
                assignment_id=ASSIGNMENT_ID,
            )
            validate_run_next_action(action)
            self.assertEqual("lead-fallback-required", action["reason_code"])
            self.assertEqual("input-required", action["action_kind"])
            self.assertIsNone(action["execution_action"])
            session = qh.read_json(run_dir / "learning" / "session.json")

        state = qh.transition_to_lead_fallback(state, request)
        self.assertEqual(specialist_calls, state["browser_calls"][:3])
        readiness = state["browser_calls"][-1]["before"]
        self.assertEqual("lead", readiness["executor_role"])
        self.assertEqual(request["failed_call_id"], readiness["lead_fallback_of_call_id"])
        self.assertEqual(fixture.actions[0], readiness["execution_action"])
        self.assertNotEqual(
            specialist_calls[-1]["before"]["attachment_lease_digest"],
            readiness["attachment_lease_digest"],
        )
        with self.assertRaises(qh.HarnessError):
            qh.start_browser_call(state, fixture.plan, fixture.packet,
                                  fixture.actions[2]["action_id"], evaluated_at=LEASE_EVALUATED_AT)
        state = fixture.complete(state, fixture.actions[0])
        _, ready = schedule_ready_assignments(state)
        self.assertEqual([], ready)

        for action in fixture.actions[2:]:
            state = qh.start_browser_call(
                state, fixture.plan, fixture.packet, action["action_id"],
                evaluated_at=LEASE_EVALUATED_AT,
            )
            state = fixture.complete(state, action)
        self.assertEqual(6, len(state["browser_calls"]))
        retry = state["browser_calls"][4]
        self.assertEqual(request["failed_call_id"], retry["before"]["replay_of_call_id"])
        self.assertEqual(fixture.actions[2], retry["before"]["execution_action"])
        self.assertEqual("lead", retry["before"]["executor_role"])
        self.assertEqual("matched", retry["after"]["expectation_outcome"])
        self.assertEqual(1, sum(pair["before"]["execution_action"]["action"] == "navigate"
                                for pair in state["browser_calls"]))
        self.assertEqual(1, sum("replay_of_call_id" in pair["before"]
                                for pair in state["browser_calls"]))
        with self.assertRaises(qh.HarnessError):
            qh.start_browser_call(state, fixture.plan, fixture.packet,
                                  fixture.actions[2]["action_id"], evaluated_at=LEASE_EVALUATED_AT)

        state = fixture.release(state)
        handoff = fixture.handoff(state)
        receipt = qh.build_handoff_validation_receipt(
            fixture.plan, handoff, orchestration_state=state
        )
        accepted_handoff, accepted_receipt = copy.deepcopy(handoff), copy.deepcopy(receipt)
        proof = qh.derive_handoff_execution_proof(
            state, fixture.plan, attempt_lineage_id=fixture.packet["attempt_lineage_id"],
            assignment_id=ASSIGNMENT_ID, source_agent_id="lead",
        )
        self.assertEqual("lead", receipt["source_agent_id"])
        self.assertEqual(specialist_calls, state["browser_calls"][:3])
        self.assertEqual(len(fixture.actions), len(proof["action_results"]))
        self.assertEqual(
            [request["lead_readiness_call_id"], specialist_calls[1]["before"]["call_id"], retry["before"]["call_id"],
             state["browser_calls"][-1]["before"]["call_id"]],
            [row["result_id"] for row in proof["action_results"]],
        )
        _, ready = schedule_ready_assignments(state)
        self.assertEqual(["regression-a"], ready)
        regression_packet = fixture.packets["regression-a"]
        regression = passing_handoff("regression", "checkout.regression.desktop", "regression")
        regression.update(packet_digest=regression_packet["content_digest"],
                          attempt_lineage_id=regression_packet["attempt_lineage_id"])
        regression["cleanup"]["artifacts"] = [{
            "artifact_id": f"{regression_packet['attempt_lineage_id']}-cleanup",
            "kind": "application-draft", "ownership": "current-run",
            "disposition": "discarded", "evidence_ids": ["ev-regression-cleanup"],
        }]
        peer = qh.build_peer_insights(
            fixture.plan, session, "regression-a", [("lead.json", handoff)],
            {fixture.packet["attempt_lineage_id"]: receipt},
            evaluated_at=LEASE_EVALUATED_AT, orchestration_state=state,
        )
        state = finish_assignment(state, fixture.plan, regression_packet, "regression-a", peer, regression)
        regression_receipt = qh.build_handoff_validation_receipt(
            fixture.plan, regression, orchestration_state=state
        )
        self.assertEqual(accepted_handoff, handoff)
        self.assertEqual(accepted_receipt, receipt)
        self.assertNotEqual(handoff["execution_authority"]["orchestration_state_digest"],
                            state["content_digest"])
        for field, value in (("claim_id", "different-claim"), ("lease_generation", 99),
                             ("handoff_tip_id", "different-tip"), ("cleanup_artifact_id", "different-cleanup")):
            with self.subTest(terminal_authority_changed=field):
                changed = copy.deepcopy(handoff)
                changed["execution_authority"][field] = value
                with self.assertRaises(qh.HarnessError):
                    qh.validate_handoff(changed, fixture.plan, orchestration_state=state)
        ledger = qh.merge_run(
            fixture.plan, [("lead.json", handoff), ("regression.json", regression)], None,
            {fixture.packet["attempt_lineage_id"]: receipt,
             regression_packet["attempt_lineage_id"]: regression_receipt},
            orchestration_state=state,
        )
        report, code = qh.finalize_run(
            fixture.plan, ledger, qh.build_manifest(fixture.plan, ledger, None), None,
            orchestration_summary=qh.build_orchestration_summary(
                fixture.plan["run_id"], [], [{"incident_id": "specialist-interrupted", "status": "recovered"}]
            ),
            observation_log=qh.build_observation_log(fixture.plan["run_id"]),
        )
        self.assertEqual(qh.FINAL_PASS, code)
        self.assertEqual("complete", report["completion_status"])
        self.assertEqual("pass", report["product_verdict"])

    def test_retry_requires_readiness_current_lease_and_exact_next_action(self):
        fixture = MidQueueFixture()
        state, _ = self.ready_lead(fixture)
        with self.assertRaises(qh.HarnessError):
            fixture.release(state)
        for action in (fixture.actions[1], fixture.actions[3]):
            with self.subTest(skipped_or_repeated=action["action"]):
                with self.assertRaises(qh.HarnessError):
                    qh.start_browser_call(state, fixture.plan, fixture.packet,
                                          action["action_id"], evaluated_at=LEASE_EVALUATED_AT)
        with self.assertRaises(qh.HarnessError) as stale:
            qh.start_browser_call(state, fixture.plan, fixture.packet,
                                  fixture.actions[2]["action_id"], evaluated_at="2026-09-11T14:10:00Z")
        self.assertRegex(stale.exception.message.lower(), "lease|expired|fresh")

    def test_fallback_rejects_unrevoked_binding_and_changed_observation_or_tab(self):
        fixture = MidQueueFixture()
        interrupted = fixture.interrupted()
        with self.assertRaises(qh.HarnessError):
            qh.transition_to_lead_fallback(interrupted, fixture.request(interrupted))
        state = fixture.lead_bound(interrupted)
        request = fixture.request(state)
        for field in ("observed", "failed_call_id", "provider_tab_id"):
            with self.subTest(changed=field):
                changed = copy.deepcopy(request)
                if field == "observed":
                    changed[field] = {"predicate": "accessible", "value": False}
                elif field == "failed_call_id":
                    changed[field] = state["browser_calls"][1]["before"]["call_id"]
                else:
                    changed["attachment_lease"]["attachment_verification"][field] = "different-tab"
                with self.assertRaises(qh.HarnessError):
                    qh.transition_to_lead_fallback(state, changed)
        stale = copy.deepcopy(request)
        stale["evaluated_at"] = "2026-09-11T14:10:00Z"
        with self.assertRaises(qh.HarnessError):
            qh.transition_to_lead_fallback(state, stale)

    def test_mutating_fill_with_unknown_effect_is_not_automatically_replayed(self):
        fixture = MidQueueFixture(mutating=True)
        state = fixture.interrupted(mutation_outcome="unknown")
        self.assertFalse(fixture.actions[2]["repeatability"] == "repeat-safe")
        with self.assertRaises(qh.HarnessError):
            state = fixture.lead_bound(state)
            qh.transition_to_lead_fallback(state, fixture.request(state))

    def test_interrupted_retry_of_final_action_cannot_release_or_handoff(self):
        fixture = MidQueueFixture(final_fill=True)
        state, _ = self.ready_lead(fixture)
        final = fixture.actions[-1]
        state = qh.start_browser_call(
            state, fixture.plan, fixture.packet, final["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        state = fixture.interrupt_open(state)
        with self.assertRaises(qh.HarnessError):
            fixture.release(state)
        with self.assertRaises(qh.HarnessError):
            fixture.handoff(state)
        with self.assertRaises(qh.HarnessError):
            qh.start_browser_call(state, fixture.plan, fixture.packet,
                                  final["action_id"], evaluated_at=LEASE_EVALUATED_AT)
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = fixture.materialize(Path(temporary), state)
            with self.assertRaisesRegex(qh.HarnessError, "must be resolved before release"):
                reduce_run_next(run_dir, evaluated_at=LEASE_EVALUATED_AT,
                                assignment_id=ASSIGNMENT_ID)

    def test_proof_preserves_specialist_prefix_ownership_and_exact_action(self):
        fixture = MidQueueFixture()
        state, _ = self.ready_lead(fixture)
        for action in fixture.actions[2:]:
            state = qh.start_browser_call(
                state, fixture.plan, fixture.packet, action["action_id"],
                evaluated_at=LEASE_EVALUATED_AT,
            )
            state = fixture.complete(state, action)
        state = fixture.release(state)
        for field, value in (("owner_agent_id", "lead"), ("claim_id", "claim-lead"),
                             ("lease_generation", 2), ("resource_id", "different-resource"),
                             ("execution_action", {**fixture.actions[1], "action_id": "different-action"})):
            with self.subTest(changed=field):
                changed = copy.deepcopy(state)
                changed["browser_calls"][1]["before"][field] = value
                with self.assertRaises(qh.HarnessError):
                    qh.derive_handoff_execution_proof(
                        changed, fixture.plan,
                        attempt_lineage_id=fixture.packet["attempt_lineage_id"],
                        assignment_id=ASSIGNMENT_ID, source_agent_id="lead",
                    )


if __name__ == "__main__":
    unittest.main()
