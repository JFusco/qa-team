"""Execution helpers kept outside the bounded run-next test module."""
from __future__ import annotations

import qa_harness as qh

from scripts.tests.unit.harness_browser_fixtures import renew_attachment_lease

EVALUATED_AT = "2026-09-10T14:10:00Z"
UX_ASSIGNMENT_ID = "ux-accessibility-a"


def finish_ux_assignment(state: dict, plan: dict) -> dict:
    claim_id = "claim-ux-accessibility-a"
    for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
        state = qh.advance_browser_claim(
            state, event_type=event_type, assignment_id=UX_ASSIGNMENT_ID,
            claim_id=claim_id,
        )
    packet = next(
        item for item in qh.build_agent_packets(plan)["packets"]
        if item["assignment_id"] == UX_ASSIGNMENT_ID
    )
    state = renew_attachment_lease(
        state, UX_ASSIGNMENT_ID, evaluated_at=EVALUATED_AT
    )
    for action in packet["execution_queue"]["actions"]:
        state = qh.start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=EVALUATED_AT,
        )
        before = state["browser_calls"][-1]["before"]
        result = {
            "call_id": before["call_id"],
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
            "status": "completed",
            "mutation_outcome": "applied" if action["mutation_intent"] else "not-applicable",
            "observed": action["expected"],
            "evidence_ids": [],
        }
        if action["action"] == "accessibility-readiness":
            result["accessibility"] = {
                "browser_id": "chrome",
                "tab_id": "tab-ux-accessibility-a",
                "session_browser_id": "ux-accessibility-a",
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "readable",
            }
        state = qh.complete_browser_call(state, result)
    for event_type in ("release-requested", "release-confirmed"):
        state = qh.advance_browser_claim(
            state, plan=plan, event_type=event_type,
            assignment_id=UX_ASSIGNMENT_ID, claim_id=claim_id,
        )
    return state
