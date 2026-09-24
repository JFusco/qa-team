"""Close packet-compiled browser calls with fenced executor proof."""
from __future__ import annotations

from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    canonical_json,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    validate_action_observation,
    validate_agent_identity,
)
from .contract import validate_orchestration_state
from .lanes import replace_assignment_lane, validate_assignment_lane

__all__ = ["complete_browser_call"]


def _seal_state(state: dict[str, Any]) -> dict[str, Any]:
    # Independent lanes may legitimately retain their own open calls while
    # this assignment completes out of order.
    return validate_orchestration_state(seal_artifact(state), allow_open_final=True)


def complete_browser_call(state: dict[str, Any], result: Any) -> dict[str, Any]:
    """Close the current call and bind the result to its fenced executor."""

    current = validate_orchestration_state(state, allow_open_final=True)
    source = expect_object(result, "browser-call-result:$")
    required = {
        "call_id",
        "executor_agent_id",
        "executor_role",
        "executor",
        "status",
        "mutation_outcome",
        "evidence_ids",
        "observed",
    }
    optional = {
        "interruption_reason",
        "worker_responsive",
        "accessibility",
        "authorized_intermediate",
        "access_recovered",
        "reconciled_mutation_outcome",
    }
    expect_keys(source, "browser-call-result:$", required=required, optional=optional)
    call_id = expect_stable_id(source["call_id"], "browser-call-result:$.call_id")
    open_matches = [
        (index, pair)
        for index, pair in enumerate(current["browser_calls"])
        if "after" not in pair and pair["before"]["call_id"] == call_id
    ]
    if len(open_matches) != 1:
        fail(
            "browser call result must match one open assignment-local call",
            "browser-call-result:$.call_id",
        )
    open_index, open_pair = open_matches[0]
    before = open_pair["before"]
    compiled = before.get("execution_action")
    if compiled is None:
        fail(
            "canonical browser completion requires a packet-compiled action",
            "browser-call-result:$",
        )
    expect_id_list(
        source["evidence_ids"],
        "browser-call-result:$.evidence_ids",
        nonempty=compiled["checkpoint_id"] != "accessibility-readiness",
    )
    executor_agent_id = expect_stable_id(
        source["executor_agent_id"], "browser-call-result:$.executor_agent_id"
    )
    executor_role = expect_enum(
        source["executor_role"],
        "browser-call-result:$.executor_role",
        {"specialist", "lead"},
    )
    if executor_agent_id != before["executor_agent_id"]:
        fail(
            "browser call result executor does not match the currently fenced call",
            "browser-call-result:$.executor_agent_id",
        )
    if executor_role != before["executor_role"]:
        fail(
            "browser call result executor role does not match the currently fenced call",
            "browser-call-result:$.executor_role",
        )
    executor = validate_agent_identity(
        source["executor"],
        "browser-call-result:$.executor",
        expected_agent_id=executor_agent_id,
    )
    if executor != before["executor"]:
        fail(
            "browser call result identity does not match the currently fenced call",
            "browser-call-result:$.executor",
        )
    observed = validate_action_observation(
        source["observed"], "browser-call-result:$.observed"
    )
    expectation_outcome = (
        "matched"
        if canonical_json(observed) == canonical_json(compiled["expected"])
        else "mismatched"
    )
    if (
        before["operation_kind"] == "accessibility-readiness"
        and source["status"] == "completed"
        and expectation_outcome != "matched"
    ):
        fail(
            "completed accessibility readiness must match its compiled expectation",
            "browser-call-result:$.observed",
        )
    derived = {
        "observed": observed,
        "expectation_outcome": expectation_outcome,
        "state_class": (
            "access-interruption"
            if source["status"] != "completed"
            else "terminal" if compiled["terminal"] else "ordinary"
        ),
        "resulting_state": canonical_json(observed),
    }
    after = {
        "schema_version": SCHEMA_VERSION,
        "kind": "browser-call-after",
        "run_id": current["run_id"],
        **{
            key: before[key]
            for key in (
                "call_id",
                "sequence",
                "resource_id",
                "browser_id",
                "tab_id",
                "claim_id",
                "claim_event_id",
                "lease_generation",
                "owner_agent_id",
                "executor_agent_id",
                "executor_role",
                "executor",
                "assignment_id",
                "attempt_lineage_id",
                "session_browser_id",
                "attachment_lease_digest",
                "evaluated_at",
            )
            if key in before
        },
        "before_digest": before["content_digest"],
        **{
            key: source[key]
            for key in required
            - {"call_id", "observed", "state_class", "resulting_state"}
        },
        **derived,
        **{key: source[key] for key in optional if key in source},
    }
    after = seal_artifact(after)
    calls = [dict(pair) for pair in current["browser_calls"]]
    calls[open_index]["after"] = after
    updated = {
        **current,
        "browser_calls": calls,
        "claim_history": list(current["claim_history"]),
        "generation": current["generation"] + 1,
    }
    updated.pop("content_digest", None)
    if (
        before["operation_kind"] == "accessibility-readiness"
        and after["status"] == "completed"
        and after["state_class"] != "access-interruption"
    ):
        sequence = len(updated["claim_history"]) + 1
        event = {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-claim-event",
            "run_id": current["run_id"],
            "event_id": f"{before['claim_id']}-accessibility-verified-{sequence}",
            "sequence": sequence,
            "event_type": "accessibility-verified",
            "actor_agent_id": before["owner_agent_id"],
            "owner_agent_id": before["owner_agent_id"],
            "assignment_id": before["assignment_id"],
            "attempt_lineage_id": before["attempt_lineage_id"],
            "resource_id": before["resource_id"],
            "browser_id": before["browser_id"],
            "tab_id": before["tab_id"],
            "claim_id": before["claim_id"],
            "lease_generation": before["lease_generation"],
            "predecessor_digest": updated["claim_history"][-1]["content_digest"],
            "accessibility": source["accessibility"],
            "readiness_call_id": before["call_id"],
            "readiness_after_digest": after["content_digest"],
        }
        event["session_browser_id"] = before["session_browser_id"]
        updated["claim_history"].append(seal_artifact(event))
    lane = next(
        item
        for item in current["assignment_lanes"]
        if item["assignment_id"] == before["assignment_id"]
    )
    if lane["open_call_id"] != call_id:
        fail(
            "browser completion call_id differs from its assignment lane fence",
            "assignment_lane.open_call_id",
        )
    next_lane = dict(lane)
    next_lane.pop("content_digest", None)
    next_lane.update(
        {
            "revision": lane["revision"] + 1,
            "open_call_id": None,
            "last_transition_id": (
                f"call-complete-{before['assignment_id']}-{lane['revision'] + 1}"
            ),
        }
    )
    updated["assignment_lanes"] = replace_assignment_lane(
        updated["assignment_lanes"],
        validate_assignment_lane(seal_artifact(next_lane)),
    )
    return _seal_state(updated)
