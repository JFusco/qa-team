#!/usr/bin/env python3
"""Adversarial coverage for plan-compiled browser execution authority."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.core import canonical_json, digest
from qa_harness_lib.orchestration.contract import validate_orchestration_state
from qa_harness_lib.orchestration.run_next_contract import (
    build_run_next_action,
    validate_run_next_action,
)
from qa_harness_lib.orchestration.workflow import (
    advance_browser_claim,
    complete_browser_call,
    start_browser_call,
    transition_to_lead_fallback,
)
from qa_harness_lib.planning.execution import validate_execution_queue
from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attest_fixture_browser_binding,
    lead_attachment_lease_observation,
    renew_attachment_lease,
    revoke_fixture_browser_binding,
)
from scripts.tests.unit.harness_execution_fixtures import reserve_ready_assignment
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import checkpoint_result_fixture
from scripts.tests.unit.test_memory_retrieval import memory_record
from scripts.tests.unit.test_orchestration_knowledge_gate import initial_state


ASSIGNMENT_ID = "functional-a"
CLAIM_ID = "claim-functional-a"


def _plan_packet_state() -> tuple[dict, dict, dict]:
    plan = qh.validate_plan(plan_fixture(mode="off"))
    packet = next(
        item
        for item in qh.build_agent_packets(plan)["packets"]
        if item["assignment_id"] == ASSIGNMENT_ID
    )
    state = initial_state(plan)
    state = reserve_ready_assignment(state, ASSIGNMENT_ID)
    state = attest_fixture_browser_binding(state, ASSIGNMENT_ID)
    for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
        state = advance_browser_claim(
            state,
            event_type=event_type,
            assignment_id=ASSIGNMENT_ID,
            claim_id=CLAIM_ID,
        )
    state = renew_attachment_lease(state, ASSIGNMENT_ID)
    return plan, packet, state


def _finish_readiness(state: dict, plan: dict, packet: dict) -> dict:
    readiness = packet["execution_queue"]["actions"][0]
    state = start_browser_call(
        state, plan, packet, readiness["action_id"],
        evaluated_at=LEASE_EVALUATED_AT,
    )
    return complete_browser_call(
        state,
        {
            "call_id": state["browser_calls"][-1]["before"]["call_id"],
            "executor_agent_id": state["browser_calls"][-1]["before"][
                "executor_agent_id"
            ],
            "executor_role": state["browser_calls"][-1]["before"]["executor_role"],
            "executor": state["browser_calls"][-1]["before"]["executor"],
            "status": "completed",
            "mutation_outcome": "not-applicable",
            "observed": readiness["expected"],
            "evidence_ids": [],
            "accessibility": {
                "browser_id": "chrome",
                "tab_id": f"tab-{ASSIGNMENT_ID}",
                "session_browser_id": state["browser_calls"][-1]["before"][
                    "session_browser_id"
                ],
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "readable",
            },
        },
    )


def _finish_queue(state: dict, plan: dict, packet: dict) -> dict:
    for action in packet["execution_queue"]["actions"]:
        if action["sequence"] == 1:
            state = _finish_readiness(state, plan, packet)
            continue
        state = start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        state = complete_browser_call(
            state,
            {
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
                "observed": action["expected"],
                "evidence_ids": [f"ev-{action['action_id']}"],
            },
        )
    return state


def _transition_to_bound_lead_fallback(
    state: dict,
) -> tuple[dict, str]:
    """Close the specialist call, revoke it, bind Lead, and transfer lineage."""

    before = state["browser_calls"][-1]["before"]
    specialist_call_id = before["call_id"]
    state = complete_browser_call(
        state,
        {
            "call_id": specialist_call_id,
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
            "status": "interrupted",
            "mutation_outcome": "not-applicable",
            "observed": {"predicate": "accessible", "value": False},
            "evidence_ids": [],
            "interruption_reason": "ownership-conflict",
            "worker_responsive": True,
        },
    )
    state = revoke_fixture_browser_binding(
        state, ASSIGNMENT_ID, reason="fallback"
    )
    state = attest_fixture_browser_binding(state, ASSIGNMENT_ID)
    return (
        transition_to_lead_fallback(
            state,
            {
                "assignment_id": ASSIGNMENT_ID,
                "failed_call_id": specialist_call_id,
                "lead_claim_id": "claim-lead-functional-a",
                "lead_readiness_call_id": "lead-readiness-functional-a",
                "status": "interrupted",
                "interruption_reason": "ownership-conflict",
                "worker_responsive": True,
                "observed": {"predicate": "accessible", "value": False},
                "evidence_ids": [],
                "evaluated_at": LEASE_EVALUATED_AT,
                "attachment_lease": lead_attachment_lease_observation(
                    state, ASSIGNMENT_ID
                ),
            },
        ),
        specialist_call_id,
    )


def _reseal_action(action: dict, **changes: object) -> dict:
    value = copy.deepcopy(action)
    value.pop("content_digest")
    value.pop("action_id")
    value.update(changes)
    value["action_id"] = digest("qaxa", value)
    return qh.seal_artifact(value)


class ExecutionQueueAdversarialTests(unittest.TestCase):
    def test_checkpoint_evidence_rejection_leaves_call_open_for_correction(self) -> None:
        plan, packet, state = _plan_packet_state()
        state = _finish_readiness(state, plan, packet)
        action = packet["execution_queue"]["actions"][1]
        state = start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        original = copy.deepcopy(state)
        before = state["browser_calls"][-1]["before"]
        result = {
            **{key: before[key] for key in (
                "call_id", "executor_agent_id", "executor_role", "executor"
            )},
            "status": "completed", "mutation_outcome": "not-applicable",
            "observed": action["expected"], "evidence_ids": [],
        }
        variants = [
            {},
            {"observed": {"predicate": "url-equals", "value": "https://staging.example.test/wrong"}},
            *({"status": status, "interruption_reason": "ownership-conflict",
               "worker_responsive": True}
              for status in ("interrupted", "failed", "timed-out")),
            *({"evidence_ids": ids} for ids in (None, "ev-ui", ["bad id"], ["ev-ui", "ev-ui"])),
        ]
        for changes in variants:
            with self.subTest(changes=changes):
                with self.assertRaises(qh.HarnessError) as caught:
                    complete_browser_call(state, {**result, **changes})
                self.assertTrue(caught.exception.path.startswith("browser-call-result:$.evidence_ids"))
                # Includes generation, state/lane digests, revision, and open_call_id.
                self.assertEqual(original, state)
                self.assertNotIn("after", state["browser_calls"][-1])

        completed = complete_browser_call(state, {**result, "evidence_ids": ["ev-page-observation"]})
        self.assertEqual(["ev-page-observation"], completed["browser_calls"][-1]["after"]["evidence_ids"])
        lane = next(item for item in completed["assignment_lanes"] if item["assignment_id"] == ASSIGNMENT_ID)
        self.assertIsNone(lane["open_call_id"])
        self.assertEqual(original, state)

    def test_paired_checkpoint_validation_rejects_resealed_empty_evidence(self) -> None:
        plan, packet, state = _plan_packet_state()
        state = _finish_queue(state, plan, packet)
        pair = state["browser_calls"][1]
        after = dict(pair["after"])
        after.pop("content_digest")
        after["evidence_ids"] = []
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_browser_call_after(
                qh.seal_artifact(after), pair["before"], state["browser_resources"]
            )
        self.assertEqual("after.evidence_ids", caught.exception.path)

    def test_stored_workflow_checkpoint_distinguishes_blank_text_from_absence(self) -> None:
        from qa_harness_lib.memory.records import validate_memory_record

        plan = plan_fixture(mode="off")
        case = plan["coverage"][0]
        for value, absent in (("", False), ("   ", False), ("", True)):
            with self.subTest(value=value, absent=absent):
                observed = {"predicate": "text-equals", "value": value}
                if absent:
                    observed["present"] = False
                record = memory_record("workflow", plan)
                observation = record["observations"][0]
                payload = observation["payload"]
                checkpoint = checkpoint_result_fixture(
                    case_id=case["case_id"], checkpoint_id="open", sequence=2,
                    status="fail", observed=observed, evidence_ids=["text-read"],
                )
                payload["checkpoint_reachability"] = [{
                    **checkpoint, "case_id": case["case_id"], "attempt_id": "attempt-text",
                    "workflow_step_id": payload["workflow"]["steps"][0]["step_id"],
                    "source": {"kind": "browser-observation", "reference": "text-read"},
                }]
                payload["case_variants"] = [{"case_id": case["case_id"], "variants": case["variants"]}]
                observation["payload_digest"] = qh.document_digest(payload)
                record["observations"] = [qh.seal_artifact(observation)]
                record = qh.seal_artifact(record)
                if absent:
                    self.assertEqual(record, validate_memory_record(record))
                else:
                    with self.assertRaises(qh.HarnessError) as caught:
                        validate_memory_record(record)
                    self.assertTrue(caught.exception.path.endswith(".action_results[0].observed.value"))

    def test_readiness_keeps_empty_evidence_for_success_and_interruption(self) -> None:
        plan, packet, state = _plan_packet_state()
        completed = _finish_readiness(state, plan, packet)
        self.assertEqual([], completed["browser_calls"][-1]["after"]["evidence_ids"])
        readiness = packet["execution_queue"]["actions"][0]
        opened = start_browser_call(
            state, plan, packet, readiness["action_id"], evaluated_at=LEASE_EVALUATED_AT
        )
        recovered, _ = _transition_to_bound_lead_fallback(opened)
        self.assertEqual("interrupted", recovered["browser_calls"][0]["after"]["status"])
        self.assertEqual([], recovered["browser_calls"][0]["after"]["evidence_ids"])

    @staticmethod
    def _append_enabled_assertion(plan: dict, *, predicate: str = "enabled", value: object = True) -> None:
        plan["workflows"][0]["steps"][1]["execution"].append(
            {
                "operation_id": "assert-place-order-enabled",
                "action": "assert-enabled",
                "target": {
                    "kind": "role",
                    "role": "button",
                    "name": "Place order",
                    "exact": True,
                },
                "parameters": {},
                "expected": {"predicate": predicate, "value": value},
                "mutation": "none",
                "timeout_ms": 10000,
            }
        )

    def test_assert_enabled_compiles_as_boolean_read_only_authority(self) -> None:
        plan = plan_fixture(mode="off")
        self._append_enabled_assertion(plan)
        plan = qh.validate_plan(plan)
        packet = next(
            item
            for item in qh.build_agent_packets(plan)["packets"]
            if item["assignment_id"] == ASSIGNMENT_ID
        )
        action = next(
            item
            for item in packet["execution_queue"]["actions"]
            if item["operation_id"] == "assert-place-order-enabled"
        )

        self.assertEqual("assert-enabled", action["action"])
        self.assertEqual({"predicate": "enabled", "value": True}, action["expected"])
        self.assertEqual("none", action["mutation"])
        self.assertFalse(action["mutation_intent"])
        validate_execution_queue(packet["execution_queue"], plan=plan)

    def test_assert_enabled_rejects_non_boolean_or_substitute_predicate(self) -> None:
        non_boolean = plan_fixture(mode="off")
        self._append_enabled_assertion(non_boolean, value="true")
        with self.assertRaisesRegex(qh.HarnessError, "expected a boolean"):
            qh.validate_plan(non_boolean)

        substitute = plan_fixture(mode="off")
        self._append_enabled_assertion(substitute, predicate="visible")
        with self.assertRaisesRegex(
            qh.HarnessError, "assert-enabled requires the enabled predicate"
        ):
            qh.validate_plan(substitute)

    def test_text_and_value_accept_empty_observations(self) -> None:
        self.assertEqual(
            {"predicate": "value-equals", "value": ""},
            qh.validate_action_observation(
                {"predicate": "value-equals", "value": ""},
                "observed:$",
            ),
        )
        for text in ("", "   "):
            item = {"predicate":"text-equals", "value":text}
            self.assertEqual(qh.validate_action_observation(item, "observed:$"), item)
        for predicate in ("url-equals",):
            with self.subTest(predicate=predicate):
                with self.assertRaisesRegex(qh.HarnessError, "string must not be empty"):
                    qh.validate_action_observation(
                        {"predicate": predicate, "value": ""},
                        "observed:$",
                    )

    def test_explicit_absence_requires_empty_text_or_value_and_false_presence(self) -> None:
        # Gap: native completion rejected the host's confirmed text absence.
        for predicate in ("text-equals", "value-equals"):
            with self.subTest(predicate=predicate):
                observation = {"predicate": predicate, "value": "", "present": False}
                self.assertEqual(
                    observation, qh.validate_action_observation(observation, "observed:$")
                )
        invalid = {
            "empty-url": {"predicate": "url-equals", "value": "", "present": False},
            "nonempty-absence": {"predicate": "text-equals", "value": "Found", "present": False},
            "present-marker": {"predicate": "text-equals", "value": "", "present": True},
            "nonboolean-marker": {"predicate": "text-equals", "value": "", "present": 0},
        }
        for name, observation in invalid.items():
            with self.subTest(case=name), self.assertRaises(qh.HarnessError):
                qh.validate_action_observation(observation, "observed:$")

    def test_post_setup_actions_use_the_persisted_lead_identity(self) -> None:
        lead = qh.build_agent_identity("run-lead-a", "lead")
        action = build_run_next_action(
            run_id="checkout-run-001",
            evaluated_at="2026-09-10T14:00:00Z",
            action_kind="command",
            reason_code="ledger-merge-required",
            command="python3",
            argv=["qa_harness.py", "merge"],
            paths={"ledger": Path("/tmp/ledger.json")},
            authorities={
                "orchestration-state": (Path("/tmp/state.json"), {"lead": lead})
            },
        )
        self.assertEqual(lead, action["required_actor"])
        tampered = copy.deepcopy(action)
        tampered.pop("content_digest")
        tampered["required_actor"]["title"] = "Release Manager"
        with self.assertRaisesRegex(qh.HarnessError, "fixed QA roster"):
            validate_run_next_action(qh.seal_artifact(tampered))

    def test_prose_assignment_dispatch_is_not_a_supported_action_kind(self) -> None:
        with self.assertRaisesRegex(qh.HarnessError, "unsupported run-next action kind"):
            build_run_next_action(
                run_id="dispatch-run",
                evaluated_at="2026-09-10T14:10:00Z",
                action_kind="assignment-dispatch",
                reason_code="browser-call-start-required",
                command="dispatch-assignment",
                argv=["dispatch-assignment"],
                paths={},
                authorities={},
            )

    def test_missing_workflow_step_execution_fails_plan_validation(self) -> None:
        plan = plan_fixture(mode="off")
        plan["workflows"][0]["steps"][0].pop("execution")

        with self.assertRaisesRegex(qh.HarnessError, "missing required field"):
            qh.validate_plan(plan)

    def test_resealed_execution_action_cannot_override_plan_compilation(self) -> None:
        plan, packet, _ = _plan_packet_state()
        queue = packet["execution_queue"]
        changed = _reseal_action(queue["actions"][1], timeout_ms=29999)
        tampered = copy.deepcopy(queue)
        tampered.pop("content_digest")
        tampered["actions"][1] = changed
        tampered = qh.seal_artifact(tampered)

        with self.assertRaisesRegex(qh.HarnessError, "canonical plan compilation"):
            validate_execution_queue(tampered, plan=plan)

    def test_out_of_order_action_id_fails_before_browser_call_is_opened(self) -> None:
        plan, packet, state = _plan_packet_state()
        state = _finish_readiness(state, plan, packet)
        actions = packet["execution_queue"]["actions"]

        with self.assertRaisesRegex(qh.HarnessError, "not the next packet-compiled action"):
            start_browser_call(
                state, plan, packet, actions[2]["action_id"],
                evaluated_at=LEASE_EVALUATED_AT,
            )

    def test_release_request_fails_until_the_exact_queue_is_exhausted(self) -> None:
        plan, packet, state = _plan_packet_state()
        state = _finish_readiness(state, plan, packet)

        with self.assertRaisesRegex(qh.HarnessError, "closed, exhausted"):
            advance_browser_claim(
                state,
                plan=plan,
                event_type="release-requested",
                assignment_id=ASSIGNMENT_ID,
                claim_id=CLAIM_ID,
            )

    def test_resealed_release_cannot_hide_a_truncated_queue(self) -> None:
        plan, packet, state = _plan_packet_state()
        state = _finish_queue(state, plan, packet)
        state = advance_browser_claim(
            state,
            plan=plan,
            event_type="release-requested",
            assignment_id=ASSIGNMENT_ID,
            claim_id=CLAIM_ID,
        )
        state = revoke_fixture_browser_binding(state, ASSIGNMENT_ID)
        state = advance_browser_claim(
            state,
            plan=plan,
            event_type="release-confirmed",
            assignment_id=ASSIGNMENT_ID,
            claim_id=CLAIM_ID,
        )
        truncated = copy.deepcopy(state)
        truncated.pop("content_digest")
        truncated["browser_calls"] = truncated["browser_calls"][:1]
        truncated = qh.seal_artifact(truncated)

        with self.assertRaisesRegex(qh.HarnessError, "closed, exhausted"):
            validate_orchestration_state(truncated, expected_plan=plan)

    def test_resealed_state_cannot_substitute_action_or_queue(self) -> None:
        plan, packet, state = _plan_packet_state()
        state = _finish_readiness(state, plan, packet)
        queue = packet["execution_queue"]
        state = start_browser_call(
            state, plan, packet, queue["actions"][1]["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )

        substituted_action = copy.deepcopy(state)
        substituted_action.pop("content_digest")
        before = substituted_action["browser_calls"][-1]["before"]
        replacement = queue["actions"][2]
        changed_before = {
            **before,
            "call_id": f"call-{replacement['sequence']}-{replacement['action_id']}",
            "operation": replacement["action"],
            "operation_kind": replacement["operation_kind"],
            "mutation_intent": replacement["mutation_intent"],
            "timeout_ms": replacement["timeout_ms"],
            "repeatability": replacement["repeatability"],
            "intended_effect": replacement["action_id"],
            "expected_state": canonical_json(replacement["expected"]),
            "execution_action": replacement,
        }
        changed_before.pop("content_digest")
        substituted_action["browser_calls"][-1]["before"] = qh.seal_artifact(
            changed_before
        )
        lane = next(
            item
            for item in substituted_action["assignment_lanes"]
            if item["assignment_id"] == ASSIGNMENT_ID
        )
        lane.pop("content_digest")
        lane["open_call_id"] = changed_before["call_id"]
        substituted_action["assignment_lanes"] = qh.replace_assignment_lane(
            substituted_action["assignment_lanes"], qh.seal_artifact(lane)
        )
        substituted_action = qh.seal_artifact(substituted_action)

        with self.assertRaisesRegex(qh.HarnessError, "canonical execution queue prefix"):
            validate_orchestration_state(
                substituted_action,
                allow_open_final=True,
                expected_plan=plan,
            )

        substituted_queue = copy.deepcopy(state)
        substituted_queue.pop("content_digest")
        foreign_digest = "sha256:" + "f" * 64
        lock = next(
            item
            for item in substituted_queue["assignment_locks"]
            if item["assignment_id"] == ASSIGNMENT_ID
        )
        lock["execution_queue_digest"] = foreign_digest
        changed_before = substituted_queue["browser_calls"][-1]["before"]
        changed_before = {
            **changed_before,
            "execution_queue_digest": foreign_digest,
        }
        changed_before.pop("content_digest")
        substituted_queue["browser_calls"][-1]["before"] = qh.seal_artifact(
            changed_before
        )
        substituted_queue = qh.seal_artifact(substituted_queue)

        with self.assertRaisesRegex(qh.HarnessError, "execution queue digest is stale"):
            validate_orchestration_state(
                substituted_queue,
                allow_open_final=True,
                expected_plan=plan,
            )

    def test_lead_fallback_retries_typed_readiness_without_advancing_queue(self) -> None:
        plan, packet, state = _plan_packet_state()
        readiness = packet["execution_queue"]["actions"][0]
        state = start_browser_call(
            state, plan, packet, readiness["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        state, specialist_call_id = _transition_to_bound_lead_fallback(state)

        lead_before = state["browser_calls"][-1]["before"]
        self.assertEqual(readiness, lead_before["execution_action"])
        self.assertEqual(
            packet["execution_queue"]["content_digest"],
            lead_before["execution_queue_digest"],
        )
        self.assertEqual(
            specialist_call_id, lead_before["lead_fallback_of_call_id"]
        )
        validate_orchestration_state(
            state, allow_open_final=True, expected_plan=plan
        )

        result = {
            "call_id": lead_before["call_id"],
            "executor_agent_id": lead_before["executor_agent_id"],
            "executor_role": lead_before["executor_role"],
            "executor": lead_before["executor"],
            "status": "completed",
            "mutation_outcome": "not-applicable",
            "observed": readiness["expected"],
            "evidence_ids": [],
            "accessibility": {
                "browser_id": "chrome",
                "tab_id": f"tab-{ASSIGNMENT_ID}",
                "session_browser_id": lead_before["session_browser_id"],
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "readable",
            },
        }
        spoofed_title = copy.deepcopy(result)
        spoofed_title["executor"]["title"] = "Browser Operator"
        with self.assertRaisesRegex(qh.HarnessError, "fixed QA roster"):
            complete_browser_call(state, spoofed_title)
        stale_specialist = copy.deepcopy(result)
        stale_specialist.update(
            {
                "executor_agent_id": ASSIGNMENT_ID,
                "executor_role": "specialist",
                "executor": qh.build_agent_identity(ASSIGNMENT_ID, "functional"),
            }
        )
        with self.assertRaisesRegex(qh.HarnessError, "currently fenced call"):
            complete_browser_call(state, stale_specialist)

        state = complete_browser_call(state, result)
        next_action = packet["execution_queue"]["actions"][1]
        continued = start_browser_call(
            state, plan, packet, next_action["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        self.assertEqual(
            next_action,
            continued["browser_calls"][-1]["before"]["execution_action"],
        )

    def test_canonical_completion_rejects_prose_only_lead_fallback(self) -> None:
        plan, packet, state = _plan_packet_state()
        readiness = packet["execution_queue"]["actions"][0]
        state = start_browser_call(
            state, plan, packet, readiness["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        state, _ = _transition_to_bound_lead_fallback(state)
        tampered = copy.deepcopy(state)
        tampered.pop("content_digest")
        before = tampered["browser_calls"][-1]["before"]
        before.pop("content_digest")
        before.pop("execution_action")
        before.pop("execution_queue_digest")
        before.pop("lead_fallback_of_call_id")
        before.update(
            {
                "operation": "Read whatever the prose asks for.",
                "intended_effect": "Trust the operator-authored fallback.",
                "expected_state": "Assume the page is ready.",
            }
        )
        tampered["browser_calls"][-1]["before"] = qh.seal_artifact(before)
        tampered = qh.seal_artifact(tampered)

        with self.assertRaisesRegex(qh.HarnessError, "packet-compiled action"):
            complete_browser_call(
                tampered,
                {
                    "call_id": before["call_id"],
                    "executor_agent_id": before["executor_agent_id"],
                    "executor_role": before["executor_role"],
                    "executor": before["executor"],
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "observed": {"predicate": "accessible", "value": True},
                    "evidence_ids": [],
                },
            )


if __name__ == "__main__":
    unittest.main()
