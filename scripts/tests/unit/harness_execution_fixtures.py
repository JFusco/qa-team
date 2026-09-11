"""Canonical compiled-browser execution helpers shared by result fixtures."""
from __future__ import annotations

import copy

import qa_harness as qh
from qa_harness_lib.orchestration.scheduler import schedule_ready_assignments
from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attest_fixture_browser_binding,
    renew_attachment_lease,
    revoke_fixture_browser_binding,
)


def reserve_ready_assignment(state: dict, assignment_id: str) -> dict:
    """Apply the canonical scheduler reservation required before fixture claims."""

    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    if lane["status"] == "pending":
        state, selected = schedule_ready_assignments(state)
        state = qh.validate_orchestration_state(qh.seal_artifact(state))
        if assignment_id not in selected:
            raise AssertionError(
                f"fixture assignment {assignment_id} was not scheduler-ready"
            )
        lane = next(
            item
            for item in state["assignment_lanes"]
            if item["assignment_id"] == assignment_id
        )
    if lane["status"] != "reserved":
        raise AssertionError(
            f"fixture assignment {assignment_id} has lane status {lane['status']}"
        )
    return state


def bind_handoff_action_results(
    state: dict,
    plan: dict,
    handoff: dict,
    assignment_id: str,
) -> dict:
    """Project the exact persisted browser results into a synthetic handoff."""

    proof = qh.derive_handoff_execution_proof(
        state,
        plan,
        attempt_lineage_id=handoff["attempt_lineage_id"],
        assignment_id=assignment_id,
        source_agent_id=handoff["source"]["agent_id"],
    )
    for execution in handoff["executions"]:
        for checkpoint in execution["checkpoint_results"]:
            checkpoint["action_results"] = [
                copy.deepcopy(row)
                for row in proof["action_results"]
                if row["case_id"] == execution["case_id"]
                and row["checkpoint_id"] == checkpoint["checkpoint_id"]
            ]
    return proof


def finish_assignment(
    state: dict,
    plan: dict,
    packet: dict,
    assignment_id: str,
    peer: dict | None,
    handoff: dict,
) -> dict:
    state = reserve_ready_assignment(state, assignment_id)
    state = attest_fixture_browser_binding(state, assignment_id)
    claim_id = f"claim-{assignment_id}"
    peer_args = {} if peer is None else {
        "peer_insights": peer,
        "accepted_peer_insights_digest": peer["content_digest"],
        "accepted_peer_insights_state_digest": state["content_digest"],
    }
    state = qh.advance_browser_claim(
        state, event_type="claim-requested", assignment_id=assignment_id,
        claim_id=claim_id, **peer_args,
    )
    for event_type in ("claim-granted", "claim-accepted"):
        state = qh.advance_browser_claim(
            state, event_type=event_type, assignment_id=assignment_id,
            claim_id=claim_id,
        )
    state = renew_attachment_lease(state, assignment_id)
    for action in packet["execution_queue"]["actions"]:
        state = qh.start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        checkpoint = next(
            (
                item
                for execution in handoff["executions"]
                if execution["case_id"] == action["case_id"]
                for item in execution["checkpoint_results"]
                if item["checkpoint_id"] == action["checkpoint_id"]
            ),
            None,
        )
        observed = action["expected"]
        if checkpoint is not None:
            checkpoint["evidence_ids"] = sorted(checkpoint["evidence_ids"])
        if checkpoint is not None and checkpoint["status"] == "fail":
            expected_value = action["expected"]["value"]
            observed = {
                "predicate": action["expected"]["predicate"],
                "value": (
                    not expected_value
                    if isinstance(expected_value, bool)
                    else expected_value + 1
                    if isinstance(expected_value, int)
                    else f"{expected_value}-mismatch"
                ),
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
            "evidence_ids": (
                [] if checkpoint is None else checkpoint["evidence_ids"]
            ),
        }
        if action["action"] == "accessibility-readiness":
            result["accessibility"] = {
                "browser_id": "chrome",
                "tab_id": f"tab-{assignment_id}",
                "session_browser_id": state["browser_calls"][-1]["before"][
                    "session_browser_id"
                ],
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "The claimed test tab exposed a readable document.",
            }
        state = qh.complete_browser_call(state, result)
    state = qh.advance_browser_claim(
        state, plan=plan, event_type="release-requested",
        assignment_id=assignment_id, claim_id=claim_id,
    )
    state = revoke_fixture_browser_binding(state, assignment_id)
    state = qh.advance_browser_claim(
        state, plan=plan, event_type="release-confirmed",
        assignment_id=assignment_id, claim_id=claim_id,
    )
    bind_handoff_action_results(state, plan, handoff, assignment_id)
    return state
