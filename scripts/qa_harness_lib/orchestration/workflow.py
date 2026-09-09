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
    expect_bool,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    document_digest,
    fail,
    seal_artifact,
)
from ..planning.routing import validate_agent_packet
from .contract import validate_orchestration_state
from .browser import ELIGIBLE_ACCESS_INTERRUPTION_REASONS
from .bootstrap import validate_browser_bootstrap_decision
from .resources import (
    browser_session_alias,
    validate_browser_identity_observation,
    validate_browser_resources,
    validate_serialization_locks,
)

__all__ = [
    "advance_browser_claim",
    "bind_browser_session_alias",
    "build_initial_orchestration_state",
    "complete_browser_call",
    "start_browser_call",
    "transition_to_lead_fallback",
]


CLAIM_COMMAND_EVENTS = {
    "claim-requested",
    "claim-granted",
    "claim-accepted",
    "release-requested",
    "release-confirmed",
}


def bind_browser_session_alias(state: dict[str, Any], observation: Any) -> dict[str, Any]:
    """Append one proven executor-local alias to an existing stable browser identity."""

    current = validate_orchestration_state(state)
    source = expect_object(observation, "browser-alias-observation:$")
    assignment_id = expect_stable_id(source.get("assignment_id"), "browser-alias-observation:$.assignment_id")
    assignment = next(
        (item for item in current["assignment_locks"] if item["assignment_id"] == assignment_id),
        None,
    )
    if assignment is None:
        fail("unknown orchestration assignment", "browser-alias-observation:$.assignment_id")
    resource_index = next(
        index
        for index, item in enumerate(current["browser_resources"])
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    resource = current["browser_resources"][resource_index]
    if "browser_identity" not in resource:
        fail("browser alias binding requires a stable browser_identity resource", "browser-alias-observation:$")
    validated = validate_browser_identity_observation(source, resource, "browser-alias-observation:$")
    agent_id = validated["agent_id"]
    if agent_id not in {assignment_id, current["lead_agent_id"]}:
        fail("browser alias may be bound only for the assigned specialist or Lead", "browser-alias-observation:$.agent_id")
    bootstrap = current.get("browser_bootstrap")
    if (
        bootstrap is not None
        and bootstrap["browser_execution_mode"] == "lead-owned-degraded"
        and agent_id != current["lead_agent_id"]
    ):
        fail("degraded Lead-owned execution cannot bind a specialist browser session", "browser-alias-observation:$.agent_id")
    existing = [item for item in resource["session_aliases"] if item["agent_id"] == agent_id]
    if existing:
        if existing[0]["session_browser_id"] != validated["session_browser_id"]:
            fail("an executor's session-local browser alias is immutable", "browser-alias-observation:$.session_browser_id")
        return current
    resources = [{**item, "session_aliases": [dict(alias) for alias in item.get("session_aliases", [])]} for item in current["browser_resources"]]
    resources[resource_index]["session_aliases"].append(
        {"agent_id": agent_id, "session_browser_id": validated["session_browser_id"]}
    )
    updated = {**current, "browser_resources": resources}
    updated.pop("content_digest", None)
    return _seal_state(updated)


def _seal_state(state: dict[str, Any], *, allow_open_final: bool = False) -> dict[str, Any]:
    sealed = seal_artifact(state)
    return validate_orchestration_state(sealed, allow_open_final=allow_open_final)


def build_initial_orchestration_state(
    plan: dict[str, Any],
    setup: Any,
    packets: dict[str, dict[str, Any]],
    bootstrap: Any | None = None,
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
    alias_aware = any("browser_identity" in item for item in resources)
    validated_bootstrap = None
    if alias_aware:
        if bootstrap is None:
            fail("alias-aware browser resources require a bootstrap preflight", "orchestration-setup:$.browser_resources")
        validated_bootstrap = validate_browser_bootstrap_decision(
            bootstrap,
            "browser-bootstrap:$",
            expected_run_id=plan["run_id"],
            expected_plan_digest=document_digest(plan),
        )
        mode = validated_bootstrap["browser_execution_mode"]
        allocations = {
            item["specialist_agent_id"]: item
            for item in validated_bootstrap["allocations"]
        }
        for assignment in assignment_locks:
            resource = resource_map[assignment["browser_resource_id"]]
            if "browser_identity" not in resource:
                continue
            aliases = {item["agent_id"] for item in resource["session_aliases"]}
            if mode == "specialist-owned":
                allocation = allocations.get(assignment["assignment_id"])
                if (
                    allocation is None
                    or allocation["browser_resource_id"] != resource["resource_id"]
                    or allocation["outcome"] != "ready"
                    or allocation["binding_status"] != "live"
                    or assignment["assignment_id"] not in aliases
                ):
                    fail("specialist execution requires one current live allocated binding", "orchestration-setup:$.browser_resources")
            else:
                if lead_agent_id not in aliases:
                    fail("degraded execution requires a Lead-owned browser alias", "orchestration-setup:$.browser_resources")
                if assignment["assignment_id"] in aliases:
                    fail("expired or unresumable specialist binding cannot enter orchestration", "orchestration-setup:$.browser_resources")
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
            **({"browser_bootstrap": validated_bootstrap} if validated_bootstrap is not None else {}),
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
            if event_type in {"claim-granted", "release-confirmed", "revoked"}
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
    session_browser_id = browser_session_alias(resource, owner_agent_id)
    if session_browser_id is not None:
        event["session_browser_id"] = session_browser_id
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
        bootstrap = current.get("browser_bootstrap")
        degraded = (
            bootstrap is not None
            and bootstrap["browser_execution_mode"] == "lead-owned-degraded"
        )
        owner = current["lead_agent_id"] if degraded else assignment_id
        role = "lead" if degraded else "specialist"
        updated["attempt_lineages"].append(
            {
                "attempt_lineage_id": assignment["attempt_lineage_id"],
                "assignment_id": assignment_id,
                "specialist_agent_id": assignment_id,
                "lead_agent_id": current["lead_agent_id"],
                "browser_resource_id": resource["resource_id"],
                "segments": [
                    {
                        "segment_id": f"{claim_id}-{role}",
                        "executor_agent_id": owner,
                        "role": role,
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
    session_browser_id = browser_session_alias(resource, latest_claim["owner_agent_id"])
    if session_browser_id is not None:
        before["session_browser_id"] = session_browser_id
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
                "session_browser_id",
            )
            if key in before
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
        if "session_browser_id" in before:
            event["session_browser_id"] = before["session_browser_id"]
        updated["claim_history"].append(seal_artifact(event))
    return _seal_state(updated)


def transition_to_lead_fallback(state: dict[str, Any], transition: Any) -> dict[str, Any]:
    """Seal an ineligible specialist readiness interruption and open fenced Lead readiness."""

    current = validate_orchestration_state(state, allow_open_final=True)
    source = expect_object(transition, "browser-lead-fallback:$")
    expect_keys(
        source,
        "browser-lead-fallback:$",
        required={
            "assignment_id",
            "failed_call_id",
            "lead_claim_id",
            "lead_readiness_call_id",
            "status",
            "interruption_reason",
            "worker_responsive",
            "resulting_state",
            "evidence_ids",
        },
    )
    assignment_id = expect_stable_id(source["assignment_id"], "browser-lead-fallback:$.assignment_id")
    failed_call_id = expect_stable_id(source["failed_call_id"], "browser-lead-fallback:$.failed_call_id")
    lead_claim_id = expect_stable_id(source["lead_claim_id"], "browser-lead-fallback:$.lead_claim_id")
    lead_call_id = expect_stable_id(
        source["lead_readiness_call_id"], "browser-lead-fallback:$.lead_readiness_call_id"
    )
    status = expect_enum(
        source["status"], "browser-lead-fallback:$.status", {"error", "timed-out", "interrupted"}
    )
    interruption_reason = expect_string(
        source["interruption_reason"], "browser-lead-fallback:$.interruption_reason"
    )
    worker_responsive = expect_bool(
        source["worker_responsive"], "browser-lead-fallback:$.worker_responsive"
    )
    evidence_ids = expect_id_list(source["evidence_ids"], "browser-lead-fallback:$.evidence_ids")
    resulting_state = expect_string(source["resulting_state"], "browser-lead-fallback:$.resulting_state")
    if interruption_reason in ELIGIBLE_ACCESS_INTERRUPTION_REASONS and worker_responsive:
        fail(
            "eligible responsive specialist interruption must use same-worker recovery",
            "browser-lead-fallback:$.interruption_reason",
        )
    if lead_claim_id == lead_call_id:
        fail("Lead claim and readiness call require distinct stable IDs", "browser-lead-fallback:$")
    open_pairs = [pair for pair in current["browser_calls"] if "after" not in pair]
    if len(open_pairs) != 1 or open_pairs[0] is not current["browser_calls"][-1]:
        fail("exactly one latest specialist readiness call must be open", "browser-lead-fallback:$")
    specialist_pair = open_pairs[0]
    before = specialist_pair["before"]
    if (
        before["call_id"] != failed_call_id
        or before["assignment_id"] != assignment_id
        or before["operation_kind"] != "accessibility-readiness"
        or before["owner_agent_id"] == current["lead_agent_id"]
    ):
        fail("fallback does not match the open specialist readiness call", "browser-lead-fallback:$.failed_call_id")
    if any(item["claim_id"] == lead_claim_id for item in current["claim_history"]):
        fail("Lead fallback claim_id already exists", "browser-lead-fallback:$.lead_claim_id")
    if any(pair["before"]["call_id"] == lead_call_id for pair in current["browser_calls"]):
        fail("Lead readiness call_id already exists", "browser-lead-fallback:$.lead_readiness_call_id")
    assignment = next(
        item for item in current["assignment_locks"] if item["assignment_id"] == assignment_id
    )
    resource = next(
        item for item in current["browser_resources"] if item["resource_id"] == assignment["browser_resource_id"]
    )
    lead_alias = browser_session_alias(resource, current["lead_agent_id"], "browser-lead-fallback:$")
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
                "session_browser_id",
            )
            if key in before
        },
        "before_digest": before["content_digest"],
        "status": status,
        "mutation_outcome": "not-applicable",
        "state_class": "access-interruption",
        "resulting_state": resulting_state,
        "evidence_ids": evidence_ids,
        "interruption_reason": interruption_reason,
        "worker_responsive": worker_responsive,
    }
    after = seal_artifact(after)
    calls = [dict(pair) for pair in current["browser_calls"]]
    calls[-1] = {"before": before, "after": after}
    history = list(current["claim_history"])

    def append_event(event_type: str, owner: str, claim_id: str, generation: int) -> dict[str, Any]:
        event_state = {**current, "claim_history": history}
        event = _claim_event(
            event_state,
            event_type=event_type,
            owner_agent_id=owner,
            assignment_id=assignment_id,
            attempt_lineage_id=assignment["attempt_lineage_id"],
            resource=resource,
            claim_id=claim_id,
            lease_generation=generation,
        )
        history.append(event)
        return event

    append_event("revoked", before["owner_agent_id"], before["claim_id"], before["lease_generation"])
    lead_generation = before["lease_generation"] + 1
    append_event("claim-requested", current["lead_agent_id"], lead_claim_id, lead_generation)
    append_event("claim-granted", current["lead_agent_id"], lead_claim_id, lead_generation)
    accepted = append_event("claim-accepted", current["lead_agent_id"], lead_claim_id, lead_generation)
    lineage = next(
        item for item in current["attempt_lineages"] if item["attempt_lineage_id"] == assignment["attempt_lineage_id"]
    )
    segments = [dict(item) for item in lineage["segments"]]
    segments[-1]["status"] = "timed-out" if status == "timed-out" else "interrupted"
    segments[-1]["termination_confirmed"] = True
    segments.append(
        {
            "segment_id": f"{lead_claim_id}-lead",
            "executor_agent_id": current["lead_agent_id"],
            "role": "lead",
            "browser_resource_id": resource["resource_id"],
            "claim_id": lead_claim_id,
            "lease_generation": lead_generation,
            "status": "active",
        }
    )
    lineages = [
        {**item, "segments": segments} if item["attempt_lineage_id"] == lineage["attempt_lineage_id"] else item
        for item in current["attempt_lineages"]
    ]
    lead_before = seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-call-before",
            "run_id": current["run_id"],
            "call_id": lead_call_id,
            "sequence": before["sequence"] + 1,
            "resource_id": resource["resource_id"],
            "browser_id": resource["browser_id"],
            "tab_id": resource["tab_id"],
            **({"session_browser_id": lead_alias} if lead_alias is not None else {}),
            "claim_id": lead_claim_id,
            "claim_event_id": accepted["event_id"],
            "lease_generation": lead_generation,
            "owner_agent_id": current["lead_agent_id"],
            "assignment_id": assignment_id,
            "attempt_lineage_id": assignment["attempt_lineage_id"],
            "operation": "Read the claimed tab accessibility tree after fenced Lead takeover.",
            "operation_kind": "accessibility-readiness",
            "mutation_intent": False,
            "timeout_ms": 30000,
            "repeatability": "repeat-safe",
            "intended_effect": "Verify the Lead can read the same stable browser resource through its local alias.",
            "expected_state": "The claimed application document is attributable and readable to the Lead.",
            "predecessor_digest": after["content_digest"],
        }
    )
    calls.append({"before": lead_before})
    updated = {
        **current,
        "claim_history": history,
        "attempt_lineages": lineages,
        "browser_calls": calls,
    }
    updated.pop("content_digest", None)
    return _seal_state(updated, allow_open_final=True)
