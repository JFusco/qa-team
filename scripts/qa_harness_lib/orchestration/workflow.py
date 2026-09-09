"""Supported producers for canonical browser-orchestration state.

These builders deliberately accept small, unsealed operator observations and
derive every binding, sequence, predecessor digest, and fenced identity from
the current canonical state.  Callers therefore do not need to hand-author a
sealed ``orchestration/state.json`` document, and cannot add browser evidence
after the corresponding call has already happened.
"""
from __future__ import annotations

from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    document_digest,
    fail,
    seal_artifact,
)
from ..planning.routing import validate_agent_packet
from .contract import validate_orchestration_state
from .resources import validate_browser_resources, validate_serialization_locks

__all__ = [
    "advance_browser_claim",
    "build_initial_orchestration_state",
    "complete_browser_call",
    "start_browser_call",
]


CLAIM_COMMAND_EVENTS = {
    "claim-requested",
    "claim-granted",
    "claim-accepted",
    "release-requested",
    "release-confirmed",
}


def _seal_state(state: dict[str, Any], *, allow_open_final: bool = False) -> dict[str, Any]:
    sealed = seal_artifact(state)
    return validate_orchestration_state(sealed, allow_open_final=allow_open_final)


def build_initial_orchestration_state(
    plan: dict[str, Any],
    setup: Any,
    packets: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Build the first canonical state from generated packets and real tab coordinates."""

    source = expect_object(setup, "orchestration-setup:$")
    expect_keys(
        source,
        "orchestration-setup:$",
        required={"lead_agent_id", "browser_resources", "assignments"},
        optional={"authorizations"},
    )
    lead_agent_id = expect_stable_id(source["lead_agent_id"], "orchestration-setup:$.lead_agent_id")
    resources = list(
        expect_list(source["browser_resources"], "orchestration-setup:$.browser_resources", nonempty=True)
    )
    resource_map = validate_browser_resources(resources, "orchestration-setup:$.browser_resources")
    raw_assignments = expect_list(
        source["assignments"], "orchestration-setup:$.assignments", nonempty=True
    )
    assignment_locks: list[dict[str, Any]] = []
    received_ids: set[str] = set()
    for index, raw in enumerate(raw_assignments):
        item_path = f"orchestration-setup:$.assignments[{index}]"
        assignment = expect_object(raw, item_path)
        expect_keys(
            assignment,
            item_path,
            required={
                "assignment_id",
                "browser_resource_id",
                "authentication_state_id",
                "mutation_keys",
                "namespace_keys",
                "depends_on_assignment_ids",
                "execution_wave",
            },
        )
        assignment_id = expect_stable_id(assignment["assignment_id"], f"{item_path}.assignment_id")
        if assignment_id in received_ids:
            fail("duplicate orchestration assignment", f"{item_path}.assignment_id")
        received_ids.add(assignment_id)
        packet = packets.get(assignment_id)
        if packet is None:
            fail("orchestration assignment has no generated packet", f"{item_path}.assignment_id")
        validate_agent_packet(packet, plan, expected_assignment_id=assignment_id)
        assignment_locks.append(
            {
                **assignment,
                "attempt_lineage_id": packet["attempt_lineage_id"],
            }
        )
    expected_ids = set(packets)
    if received_ids != expected_ids:
        missing = sorted(expected_ids - received_ids)
        extra = sorted(received_ids - expected_ids)
        fail(
            "orchestration assignments must exactly match generated packets",
            "orchestration-setup:$.assignments",
            details={"missing": missing, "extra": extra},
        )
    validate_serialization_locks(assignment_locks, resource_map)
    return _seal_state(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "orchestration-state",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "lead_agent_id": lead_agent_id,
            "browser_resources": resources,
            "assignment_locks": assignment_locks,
            "authorizations": list(
                expect_list(source.get("authorizations", []), "orchestration-setup:$.authorizations")
            ),
            "claim_history": [],
            "attempt_lineages": [],
            "browser_calls": [],
            "blockers": [],
        }
    )


def _claim_event(
    state: dict[str, Any],
    *,
    event_type: str,
    owner_agent_id: str,
    assignment_id: str,
    attempt_lineage_id: str,
    resource: dict[str, Any],
    claim_id: str,
    lease_generation: int,
) -> dict[str, Any]:
    sequence = len(state["claim_history"]) + 1
    event = {
        "schema_version": SCHEMA_VERSION,
        "kind": "browser-claim-event",
        "run_id": state["run_id"],
        "event_id": f"{claim_id}-{event_type}-{sequence}",
        "sequence": sequence,
        "event_type": event_type,
        "actor_agent_id": (
            state["lead_agent_id"]
            if event_type in {"claim-granted", "release-confirmed"}
            else owner_agent_id
        ),
        "owner_agent_id": owner_agent_id,
        "assignment_id": assignment_id,
        "attempt_lineage_id": attempt_lineage_id,
        "resource_id": resource["resource_id"],
        "browser_id": resource["browser_id"],
        "tab_id": resource["tab_id"],
        "claim_id": claim_id,
        "lease_generation": lease_generation,
    }
    if state["claim_history"]:
        event["predecessor_digest"] = state["claim_history"][-1]["content_digest"]
    return seal_artifact(event)


def advance_browser_claim(
    state: dict[str, Any],
    *,
    event_type: str,
    assignment_id: str,
    claim_id: str,
) -> dict[str, Any]:
    """Advance one explicit claim/release handshake transition."""

    current = validate_orchestration_state(state)
    if event_type not in CLAIM_COMMAND_EVENTS:
        fail("unsupported browser claim event", "event_type", details=event_type)
    assignment_id = expect_stable_id(assignment_id, "assignment_id")
    claim_id = expect_stable_id(claim_id, "claim_id")
    assignment = next(
        (item for item in current["assignment_locks"] if item["assignment_id"] == assignment_id),
        None,
    )
    if assignment is None:
        fail("unknown orchestration assignment", "assignment_id", details=assignment_id)
    resource = next(
        item
        for item in current["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    claim_events = [item for item in current["claim_history"] if item["claim_id"] == claim_id]
    updated = {**current, "claim_history": list(current["claim_history"]), "attempt_lineages": list(current["attempt_lineages"])}
    updated.pop("content_digest", None)
    if event_type == "claim-requested":
        if claim_events:
            fail("claim already exists", "claim_id", details=claim_id)
        if any(item["attempt_lineage_id"] == assignment["attempt_lineage_id"] for item in updated["attempt_lineages"]):
            fail(
                "attempt lineage already exists",
                "assignment_id",
                details=assignment["attempt_lineage_id"],
            )
        generations = [
            item["lease_generation"]
            for item in current["claim_history"]
            if item["resource_id"] == resource["resource_id"]
        ]
        generation = max(generations, default=0) + 1
        owner = assignment_id
        updated["attempt_lineages"].append(
            {
                "attempt_lineage_id": assignment["attempt_lineage_id"],
                "assignment_id": assignment_id,
                "specialist_agent_id": owner,
                "lead_agent_id": current["lead_agent_id"],
                "browser_resource_id": resource["resource_id"],
                "segments": [
                    {
                        "segment_id": f"{claim_id}-specialist",
                        "executor_agent_id": owner,
                        "role": "specialist",
                        "browser_resource_id": resource["resource_id"],
                        "claim_id": claim_id,
                        "lease_generation": generation,
                        "status": "active",
                    }
                ],
            }
        )
    else:
        if not claim_events:
            fail("unknown claim", "claim_id", details=claim_id)
        latest = claim_events[-1]
        owner = latest["owner_agent_id"]
        generation = latest["lease_generation"]
    updated["claim_history"].append(
        _claim_event(
            current,
            event_type=event_type,
            owner_agent_id=owner,
            assignment_id=assignment_id,
            attempt_lineage_id=assignment["attempt_lineage_id"],
            resource=resource,
            claim_id=claim_id,
            lease_generation=generation,
        )
    )
    if event_type == "release-confirmed":
        lineage = next(
            item
            for item in updated["attempt_lineages"]
            if item["attempt_lineage_id"] == assignment["attempt_lineage_id"]
        )
        lineage = {**lineage, "segments": [dict(item) for item in lineage["segments"]]}
        lineage["segments"][-1]["status"] = "completed"
        lineage["handoff_tip_id"] = f"{assignment['attempt_lineage_id']}-handoff"
        lineage["cleanup_artifact_id"] = f"{assignment['attempt_lineage_id']}-cleanup"
        updated["attempt_lineages"] = [
            lineage if item["attempt_lineage_id"] == assignment["attempt_lineage_id"] else item
            for item in updated["attempt_lineages"]
        ]
    return _seal_state(updated)


def start_browser_call(state: dict[str, Any], intent: Any) -> dict[str, Any]:
    """Append and seal the immutable before-state for the next browser call."""

    current = validate_orchestration_state(state)
    source = expect_object(intent, "browser-call-intent:$")
    required = {
        "assignment_id",
        "call_id",
        "operation",
        "operation_kind",
        "mutation_intent",
        "timeout_ms",
        "repeatability",
        "intended_effect",
        "expected_state",
    }
    optional = {
        "replay_of_call_id",
        "reconciles_call_id",
        "recovery_steps",
        "authorization_id",
        "action_id",
    }
    expect_keys(source, "browser-call-intent:$", required=required, optional=optional)
    assignment_id = expect_stable_id(source["assignment_id"], "browser-call-intent:$.assignment_id")
    assignment = next(
        (item for item in current["assignment_locks"] if item["assignment_id"] == assignment_id),
        None,
    )
    if assignment is None:
        fail("unknown orchestration assignment", "browser-call-intent:$.assignment_id")
    resource = next(
        item
        for item in current["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    claim_events = [
        item
        for item in current["claim_history"]
        if item["assignment_id"] == assignment_id
    ]
    if not claim_events:
        fail("assignment has no browser claim", "browser-call-intent:$.assignment_id")
    latest_claim = claim_events[-1]
    current_claim_events = [item for item in claim_events if item["claim_id"] == latest_claim["claim_id"]]
    event_by_type = {item["event_type"]: item for item in current_claim_events}
    claim_event = (
        event_by_type.get("claim-accepted")
        if source["operation_kind"] == "accessibility-readiness"
        else event_by_type.get("accessibility-verified")
    )
    if claim_event is None:
        fail("browser claim has not reached the required readiness state", "browser-call-intent:$")
    lineage_calls = [
        pair
        for pair in current["browser_calls"]
        if pair["before"]["attempt_lineage_id"] == assignment["attempt_lineage_id"]
    ]
    before = {
        "schema_version": SCHEMA_VERSION,
        "kind": "browser-call-before",
        "run_id": current["run_id"],
        "call_id": source["call_id"],
        "sequence": len(lineage_calls) + 1,
        "resource_id": resource["resource_id"],
        "browser_id": resource["browser_id"],
        "tab_id": resource["tab_id"],
        "claim_id": latest_claim["claim_id"],
        "claim_event_id": claim_event["event_id"],
        "lease_generation": latest_claim["lease_generation"],
        "owner_agent_id": latest_claim["owner_agent_id"],
        "assignment_id": assignment_id,
        "attempt_lineage_id": assignment["attempt_lineage_id"],
        **{key: source[key] for key in required - {"assignment_id", "call_id"}},
        **{key: source[key] for key in optional if key in source},
    }
    if lineage_calls:
        prior_after = lineage_calls[-1].get("after")
        if prior_after is None:
            fail("the prior browser call is still open", "browser-call-intent:$")
        before["predecessor_digest"] = prior_after["content_digest"]
    before = seal_artifact(before)
    updated = {**current, "browser_calls": [*current["browser_calls"], {"before": before}]}
    updated.pop("content_digest", None)
    return _seal_state(updated, allow_open_final=True)


def complete_browser_call(state: dict[str, Any], result: Any) -> dict[str, Any]:
    """Close the current call and, for readiness, bind the access proof to its result."""

    current = validate_orchestration_state(state, allow_open_final=True)
    source = expect_object(result, "browser-call-result:$")
    required = {
        "call_id",
        "status",
        "mutation_outcome",
        "state_class",
        "resulting_state",
        "evidence_ids",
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
    open_pairs = [pair for pair in current["browser_calls"] if "after" not in pair]
    if len(open_pairs) != 1 or open_pairs[0] is not current["browser_calls"][-1]:
        fail("exactly one latest browser call must be open", "browser-call-result:$")
    before = open_pairs[0]["before"]
    if source["call_id"] != before["call_id"]:
        fail("browser call result does not match the open call", "browser-call-result:$.call_id")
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
                "assignment_id",
                "attempt_lineage_id",
            )
        },
        "before_digest": before["content_digest"],
        **{key: source[key] for key in required - {"call_id"}},
        **{key: source[key] for key in optional if key in source},
    }
    after = seal_artifact(after)
    calls = [dict(pair) for pair in current["browser_calls"]]
    calls[-1]["after"] = after
    updated = {**current, "browser_calls": calls, "claim_history": list(current["claim_history"])}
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
        updated["claim_history"].append(seal_artifact(event))
    return _seal_state(updated)
