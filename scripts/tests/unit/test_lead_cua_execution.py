"""Lead-only CUA claims retain lease, queue, and handoff authority."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.orchestration.lead_execution import can_start_unbound_lead_claim
from scripts.tests.unit.harness_browser_fixtures import (
    attachment_lease_observation, attest_fixture_browser_binding, renew_attachment_lease,
)
from scripts.tests.unit.harness_execution_fixtures import reserve_ready_assignment
from scripts.tests.unit.harness_result_fixtures import passing_handoff
from scripts.tests.unit.lead_cua_fixtures import (
    ASSIGNMENT_ID, CLAIM_ID, EVALUATED_AT, lead_context, materialize_lead_run,
)
from scripts.tests.unit.run_next_test_fixtures import RunNextCliTestCase
from scripts.tests.unit import test_lead_takeover_handoff as takeover
from scripts.tests.unit.test_memory_cli import run_cli


def claimed_context() -> tuple[dict, dict, dict]:
    plan, packet, state = lead_context()
    state = reserve_ready_assignment(state, ASSIGNMENT_ID)
    for event in ("claim-requested", "claim-granted", "claim-accepted"):
        state = qh.advance_browser_claim(
            state, event_type=event, assignment_id=ASSIGNMENT_ID, claim_id=CLAIM_ID,
        )
    return plan, packet, state


class LeadCuaExecutionTests(RunNextCliTestCase):
    def test_cli_runs_queue_releases_and_accepts_lead_handoff_without_binding(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, packet = materialize_lead_run(Path(temporary))
            self._reserve_ready_assignments(run_dir)
            seen = []
            evidence = passing_handoff("functional", "checkout.rapid-submit.desktop", "lead")
            for _ in range(100):
                action = self._run_next(run_dir)
                reason = action["reason_code"]
                seen.append(reason)
                state = qh.read_json(run_dir / "orchestration" / "state.json")
                if reason == "handoff-required":
                    break
                if reason.startswith("browser-attachment-lease"):
                    qh.atomic_write_json(Path(action["required_input"]["path"]),
                                         attachment_lease_observation(state, ASSIGNMENT_ID))
                elif reason == "browser-call-result-required":
                    completed = takeover.LeadTakeoverHandoffTests()._complete_action(
                        state, action["execution_action"], evidence,
                    )
                    after = completed["browser_calls"][-1]["after"]
                    result = {key: after[key] for key in (
                        "call_id", "executor_agent_id", "executor_role", "executor", "status",
                        "mutation_outcome", "observed", "evidence_ids",
                    )}
                    if "accessibility" in after:
                        result["accessibility"] = after["accessibility"]
                    qh.atomic_write_json(Path(action["required_input"]["path"]), result)
                code, _, error = run_cli(*action["argv"][1:])
                self.assertEqual(qh.EXIT_OK, code, error)
            else:
                self.fail("Lead queue did not reach handoff")
            self.assertNotIn("browser-binding-open-required", seen)
            self.assertNotIn("browser-binding-revocation-required", seen)
            self.assertIn("browser-attachment-lease-required", seen)
            self.assertEqual([], state["browser_bindings"])
            self.assertEqual("completed", state["assignment_lanes"][0]["status"])
            handoff = takeover.LeadTakeoverHandoffTests()._lead_handoff(plan, packet, state)
            qh.atomic_write_json(Path(action["required_input"]["path"]), handoff)
            code, output, error = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, error)
            self.assertTrue(output[-1]["ok"])
            receipt = qh.build_handoff_validation_receipt(plan, handoff, orchestration_state=state)
            ledger = qh.merge_run(plan, [("lead.json", handoff)], None,
                                {packet["attempt_lineage_id"]: receipt}, orchestration_state=state)
            execution = ledger["coverage"][0]["executions"][0]
            self.assertEqual("lead", execution["source_agent"])
            self.assertEqual("pass", ledger["coverage"][0]["disposition"])

    def _interrupt_terminal(self, run_dir: Path, packet: dict, outcome: str, *, early: bool = False, status: str = "interrupted") -> tuple[dict, bytes]:
        self._reserve_ready_assignments(run_dir)
        evidence = passing_handoff("functional", "checkout.rapid-submit.desktop", "lead")
        for _ in range(40):
            action = self._run_next(run_dir)
            reason = action["reason_code"]
            state = qh.read_json(run_dir / "orchestration" / "state.json")
            if reason.startswith("browser-attachment-lease"):
                qh.atomic_write_json(Path(action["required_input"]["path"]),
                                     attachment_lease_observation(state, ASSIGNMENT_ID))
            elif reason == "browser-call-result-required":
                compiled = action["execution_action"]
                if compiled["terminal"] or (early and compiled["sequence"] == 2):
                    before = state["browser_calls"][-1]["before"]
                    result = {key: before[key] for key in ("call_id", "executor_agent_id", "executor_role", "executor")}
                    result.update(status=status, mutation_outcome=outcome,
                                  observed={"predicate": compiled["expected"]["predicate"], "value": False if isinstance(compiled["expected"]["value"], bool) else "Tool interruption before observation"},
                                  evidence_ids=["terminal-interruption-proof"], interruption_reason="tool-failure",
                                  worker_responsive=True)
                else:
                    completed = takeover.LeadTakeoverHandoffTests()._complete_action(state, compiled, evidence)
                    after = completed["browser_calls"][-1]["after"]
                    result = {key: value for key, value in after.items() if key in {
                        "call_id", "executor_agent_id", "executor_role", "executor", "status",
                        "mutation_outcome", "observed", "evidence_ids", "accessibility",
                    }}
                qh.atomic_write_json(Path(action["required_input"]["path"]), result)
                code, _, error = run_cli(*action["argv"][1:])
                self.assertEqual(qh.EXIT_OK, code, error)
                if compiled["terminal"] or (early and compiled["sequence"] == 2):
                    state = qh.read_json(run_dir / "orchestration" / "state.json")
                    return state, json.dumps(state["browser_calls"][-1], sort_keys=True).encode()
                continue
            code, _, error = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, error)
        self.fail("fixture did not reach its terminal interruption")

    def test_terminal_not_applied_releases_claim_without_replay_or_evidence_rewrite(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _, packet = materialize_lead_run(Path(temporary))
            state, original = self._interrupt_terminal(run_dir, packet, "not-applied")
            count = len(state["browser_calls"])
            for reason in ("release-request-required", "release-confirm-required"):
                action = self._run_next(run_dir)
                self.assertEqual(reason, action["reason_code"])
                self.assertIsNone(action["execution_action"])
                code, _, error = run_cli(*action["argv"][1:])
                self.assertEqual(qh.EXIT_OK, code, error)
            state = qh.read_json(run_dir / "orchestration" / "state.json")
            self.assertEqual(count, len(state["browser_calls"]))
            self.assertEqual(original, json.dumps(state["browser_calls"][-1], sort_keys=True).encode())
            self.assertEqual("interrupted", state["browser_calls"][-1]["after"]["status"])
            self.assertEqual("handoff-required", self._run_next(run_dir)["reason_code"])

    def test_terminal_unknown_or_applied_mutation_remains_fenced(self) -> None:
        for outcome in ("unknown", "applied"):
            with self.subTest(outcome=outcome), tempfile.TemporaryDirectory() as temporary:
                run_dir, _, packet = materialize_lead_run(Path(temporary))
                self._interrupt_terminal(run_dir, packet, outcome)
                state_path = run_dir / "orchestration" / "state.json"
                original = state_path.read_bytes()
                code, _, error = run_cli("run-next", "--run-dir", str(run_dir), "--evaluated-at", EVALUATED_AT)
                self.assertEqual(qh.EXIT_VALIDATION, code, error)
                self.assertEqual(original, state_path.read_bytes())

    def test_readonly_interruption_releases_prefix_and_preserves_unrun_checkpoints(self) -> None:
        for status in ("interrupted", "error"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as temporary:
                run_dir, plan, packet = materialize_lead_run(Path(temporary), readonly=True)
                state, original = self._interrupt_terminal(run_dir, packet, "not-applicable", early=True, status=status)
                self.assertLess(len(state["browser_calls"]), len(packet["execution_queue"]["actions"]))
                for reason in ("release-request-required", "release-confirm-required"):
                    action = self._run_next(run_dir)
                    self.assertEqual(reason, action["reason_code"])
                    code, _, error = run_cli(*action["argv"][1:])
                    self.assertEqual(qh.EXIT_OK, code, error)
                state = qh.read_json(run_dir / "orchestration" / "state.json")
                self.assertEqual(original, json.dumps(state["browser_calls"][-1], sort_keys=True).encode())
                self.assertEqual("handoff-required", self._run_next(run_dir)["reason_code"])
                handoff = takeover.LeadTakeoverHandoffTests()._lead_handoff(plan, packet, state)
                execution = handoff["executions"][0]
                execution.update(status="blocked", blocked_reason="Read-only tool interruption; suffix was not executed.")
                for checkpoint in execution["checkpoint_results"]:
                    checkpoint["status"] = "blocked" if checkpoint["action_results"] else "not-run"
                    checkpoint["reason"] = "Actual interruption" if checkpoint["action_results"] else "Unexecuted after interruption"
                    checkpoint["evidence_ids"] = sorted({eid for row in checkpoint["action_results"] for eid in row["evidence_ids"]})
                execution["evidence"].append({"evidence_id":"terminal-interruption-proof", "kind":"ui", "summary":"Actual fixture interruption", "redaction_status":"reviewed-safe"})
                qh.validate_handoff(handoff, plan, orchestration_state=state)
                invented = copy.deepcopy(handoff)
                unrun = next(row for row in invented["executions"][0]["checkpoint_results"] if row["status"] == "not-run")
                unrun["status"] = "pass"
                with self.assertRaises(qh.HarnessError):
                    qh.validate_handoff(invented, plan, orchestration_state=state)


    def test_early_interruption_with_future_mutation_stays_fenced(self) -> None:
        for status in ("interrupted", "error"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as temporary:
                run_dir, _, packet = materialize_lead_run(Path(temporary))
                self._interrupt_terminal(run_dir, packet, "not-applicable", early=True, status=status)
                state_path = run_dir / "orchestration" / "state.json"
                original = state_path.read_bytes()
                code, _, error = run_cli("run-next", "--run-dir", str(run_dir), "--evaluated-at", EVALUATED_AT)
                self.assertEqual(qh.EXIT_VALIDATION, code, error)
                self.assertEqual(original, state_path.read_bytes())


    def test_missing_expired_and_replayed_lease_cannot_start(self) -> None:
        plan, packet, state = claimed_context()
        action_id = packet["execution_queue"]["actions"][0]["action_id"]
        with self.assertRaises(qh.HarnessError):
            qh.start_browser_call(state, plan, packet, action_id, evaluated_at=EVALUATED_AT)
        observation = attachment_lease_observation(state, ASSIGNMENT_ID)
        leased = qh.renew_browser_attachment_lease(state, observation, evaluated_at=EVALUATED_AT)
        with self.assertRaises(qh.HarnessError):
            qh.start_browser_call(leased, plan, packet, action_id, evaluated_at="2026-09-10T14:15:00Z")
        with self.assertRaises(qh.HarnessError):
            qh.renew_browser_attachment_lease(leased, observation, evaluated_at=EVALUATED_AT)
        started = qh.start_browser_call(leased, plan, packet, action_id, evaluated_at=EVALUATED_AT)
        self.assertEqual("lead", started["browser_calls"][-1]["before"]["executor_role"])

    def test_bad_attachment_authority_is_rejected(self) -> None:
        _, _, state = claimed_context()
        for field, value in (("provider_tab_id", "wrong-tab"), ("specialist", qh.build_agent_identity("wrong", "lead")),
                             ("evidence", []), ("verification_method", "get-state")):
            with self.subTest(field=field), self.assertRaises(qh.HarnessError):
                observation = attachment_lease_observation(state, ASSIGNMENT_ID)
                observation["attachment_verification"][field] = value
                qh.renew_browser_attachment_lease(state, observation, evaluated_at=EVALUATED_AT)
        observation = attachment_lease_observation(state, ASSIGNMENT_ID)
        observation["packet_digest"] = "sha256:" + "0" * 64
        with self.assertRaises(qh.HarnessError):
            qh.renew_browser_attachment_lease(state, observation, evaluated_at=EVALUATED_AT)

    def test_early_release_and_open_calls_remain_rejected(self) -> None:
        plan, packet, state = claimed_context()
        for current in (state, qh.start_browser_call(
            renew_attachment_lease(state, ASSIGNMENT_ID), plan, packet,
            packet["execution_queue"]["actions"][0]["action_id"], evaluated_at=EVALUATED_AT,
        )):
            for event in ("release-requested", "release-confirmed"):
                with self.subTest(event=event), self.assertRaises(qh.HarnessError):
                    qh.advance_browser_claim(current, plan=plan, event_type=event,
                                             assignment_id=ASSIGNMENT_ID, claim_id=CLAIM_ID)

    def test_auto_bound_and_takeover_paths_cannot_use_fresh_claim_exception(self) -> None:
        _, _, state = lead_context()
        state = reserve_ready_assignment(state, ASSIGNMENT_ID)
        for mode in ("auto",):
            candidate = copy.deepcopy(state)
            candidate["parallel_browser_execution"] = mode
            candidate = qh.seal_artifact(candidate)
            with self.assertRaises(qh.HarnessError):
                qh.advance_browser_claim(candidate, event_type="claim-requested",
                                         assignment_id=ASSIGNMENT_ID, claim_id=CLAIM_ID)
        bound = attest_fixture_browser_binding(state, ASSIGNMENT_ID)
        self.assertFalse(can_start_unbound_lead_claim(bound, bound["assignment_lanes"][0]))
        for status, mode in (("fallback-pending", "lead-owned-degraded"), ("reserved", "specialist-owned")):
            lane = {**state["assignment_lanes"][0], "status": status, "execution_mode": mode}
            self.assertFalse(can_start_unbound_lead_claim(state, lane))
        candidate = copy.deepcopy(state)
        candidate["browser_bootstrap"]["allocations"] = [{
            "specialist_agent_id": ASSIGNMENT_ID, "binding_status": "live",
        }]
        self.assertFalse(can_start_unbound_lead_claim(candidate, candidate["assignment_lanes"][0]))
        _, _, claimed = claimed_context()
        self.assertFalse(can_start_unbound_lead_claim(claimed, claimed["assignment_lanes"][0]))

if __name__ == "__main__":
    unittest.main()
