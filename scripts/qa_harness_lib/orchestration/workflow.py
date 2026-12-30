"""Supported producers for canonical browser-orchestration state."""
from __future__ import annotations
from typing import Any
from ..constants import SCHEMA_VERSION
from ..core import (
    build_agent_identity,
    build_assignment_identity,
    canonical_json,
    expect_enum,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    document_digest,
    fail,
    seal_artifact,
    validate_agent_identity,
    validate_assignment_identity,
)
from ..planning.routing import validate_agent_packet
from ..planning.plan import knowledge_assignment_waves, validate_plan
from .contract import validate_orchestration_state
from .aliases import bind_browser_session_alias
from .attachment_lease import (
    append_browser_attachment_lease,
    attachment_lease_status,
    attachment_lease_covers_call,
)
from .browser_completion import complete_browser_call
from .bootstrap import (
    validate_browser_bootstrap_bindings,
    validate_browser_bootstrap_decision,
)
from .knowledge import validate_peer_claim_authority
from .lead_execution import can_start_unbound_lead_claim, is_unbound_lead_execution
from .fallback import _claim_event, transition_to_lead_fallback
from .queue_progress import project_execution_queue
from .lanes import (
    build_assignment_lanes,
    replace_assignment_lane,
    validate_assignment_lane,
)
from .resources import (
    browser_session_alias,
    validate_browser_resources,
    validate_serialization_locks,
)
__all__ = ["advance_browser_claim", "bind_browser_session_alias",
           "build_initial_orchestration_state", "complete_browser_call",
           "renew_browser_attachment_lease", "start_browser_call",
           "transition_to_lead_fallback"]
CLAIM_COMMAND_EVENTS = {"claim-requested", "claim-granted", "claim-accepted",
                        "release-requested", "release-confirmed"}
def _seal_state(state: dict[str, Any], *, allow_open_final: bool = False,
                expected_plan: dict[str, Any] | None = None) -> dict[str, Any]:
    sealed = seal_artifact(state)
    return validate_orchestration_state(sealed, allow_open_final=allow_open_final,
                                        expected_plan=expected_plan)
def renew_browser_attachment_lease(
    state: dict[str, Any], observation: Any, *, evaluated_at: str
) -> dict[str, Any]:
    """Validate and append one short-lived adapter live-tab attestation."""
    current = validate_orchestration_state(state, allow_open_final=True)
    updated = append_browser_attachment_lease(
        current, observation, evaluated_at=evaluated_at
    )
    updated.pop("content_digest", None)
    updated["generation"] = current["generation"] + 1
    lease = updated["attachment_leases"][-1]
    lane = next(
        item
        for item in current["assignment_lanes"]
        if item["assignment_id"] == lease["assignment_id"]
    )
    if lane["status"] != "active":
        fail(
            "attachment lease requires an active assignment binding",
            "assignment_lane.status",
        )
    next_lane = dict(lane)
    next_lane.pop("content_digest", None)
    next_lane.update(
        {
            "revision": lane["revision"] + 1,
            "last_transition_id": (
                f"lease-renew-{lane['assignment_id']}-{lane['revision'] + 1}"
            ),
        }
    )
    updated["assignment_lanes"] = replace_assignment_lane(
        updated["assignment_lanes"],
        validate_assignment_lane(seal_artifact(next_lane)),
    )
    return validate_orchestration_state(seal_artifact(updated))
def build_initial_orchestration_state(
    plan: dict[str, Any],
    setup: Any,
    packets: dict[str, dict[str, Any]],
    bootstrap: Any | None = None,
) -> dict[str, Any]:
    """Build the first canonical state from generated packets and real tab coordinates."""
    validated_plan = validate_plan(plan, "plan:$.orchestration-init")
    plan_assignments = {
        item["agent_id"]: item for item in validated_plan["agent_assignments"]
    }
    knowledge_waves = knowledge_assignment_waves(
        validated_plan, "plan:$.orchestration-init"
    )
    source = expect_object(setup, "orchestration-setup:$")
    expect_keys(
        source,
        "orchestration-setup:$",
        required={"lead_agent_id", "lead", "browser_resources", "assignments"},
        optional={"authorizations", "parallel_browser_execution"},
    )
    lead_agent_id = expect_stable_id(source["lead_agent_id"], "orchestration-setup:$.lead_agent_id")
    lead_identity = validate_agent_identity(
        source["lead"],
        "orchestration-setup:$.lead",
        expected_agent_id=lead_agent_id,
        expected_role="lead",
    )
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
                "title",
                "roster_slot",
                "task_label",
                "role",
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
        plan_assignment = plan_assignments.get(assignment_id)
        if plan_assignment is None:
            fail("orchestration assignment is not present in the plan", f"{item_path}.assignment_id")
        validate_agent_packet(
            packet, validated_plan, expected_assignment_id=assignment_id
        )
        expected_identity = build_assignment_identity(
            assignment_id, packet["roles"][0], packet["roster_slot"]
        )
        validate_assignment_identity(
            {
                "agent_id": assignment_id,
                "title": assignment["title"],
                "role": assignment["role"],
                "roster_slot": assignment["roster_slot"],
                "task_label": assignment["task_label"],
            },
            f"{item_path}.identity",
            expected_agent_id=assignment_id,
            expected_role=packet["roles"][0],
            expected_roster_slot=packet["roster_slot"],
        )
        if {
            "title": assignment["title"],
            "role": assignment["role"],
            "roster_slot": assignment["roster_slot"],
            "task_label": assignment["task_label"],
        } != {
            "title": expected_identity["title"],
            "role": expected_identity["role"],
            "roster_slot": expected_identity["roster_slot"],
            "task_label": expected_identity["task_label"],
        }:
            fail("orchestration assignment identity differs from its packet", item_path)
        assignment_locks.append(
            {
                **assignment,
                "attempt_lineage_id": packet["attempt_lineage_id"],
                "case_ids": list(packet["case_ids"]),
                "packet_digest": packet["content_digest"],
                "execution_queue_digest": packet["execution_queue"]["content_digest"],
                "knowledge_depends_on_assignment_ids": list(
                    plan_assignment["knowledge_depends_on_assignment_ids"]
                ),
                "knowledge_wave": knowledge_waves[assignment_id],
            }
        )
    if validated_plan.get("knowledge_policy") == "explicit":
        rank = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        case_risks = {case["case_id"]: rank[case["risk"]] for case in validated_plan["coverage"]}
        for lock in assignment_locks:
            lock["priority"] = max(case_risks[case_id] for case_id in lock["case_ids"])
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
    if bootstrap is None:
        fail(
            "browser resources require a bootstrap preflight",
            "orchestration-setup:$.browser_resources",
        )
    validated_bootstrap = validate_browser_bootstrap_decision(
        bootstrap,
        "browser-bootstrap:$",
        expected_run_id=validated_plan["run_id"],
        expected_plan_digest=document_digest(validated_plan),
    )
    validate_browser_bootstrap_bindings(
        validated_bootstrap,
        resource_map,
        assignment_locks,
        "browser-bootstrap:$",
    )
    allocations = {
        item["specialist_agent_id"]: item
        for item in validated_bootstrap["allocations"]
    }
    for assignment in assignment_locks:
        resource = resource_map[assignment["browser_resource_id"]]
        aliases = {item["agent_id"] for item in resource["session_aliases"]}
        allocation = allocations.get(assignment["assignment_id"])
        specialist_ready = allocation is not None and (
            allocation["outcome"] == "ready"
            and allocation["binding_status"] == "live"
        )
        if specialist_ready:
            if (
                allocation["browser_resource_id"] != resource["resource_id"]
                or assignment["assignment_id"] not in aliases
            ):
                fail(
                    "specialist execution requires one current live allocated binding",
                    "orchestration-setup:$.browser_resources",
                )
        else:
            if lead_agent_id not in aliases:
                fail(
                    "degraded execution requires a Lead-owned browser alias",
                    "orchestration-setup:$.browser_resources",
                )
            if assignment["assignment_id"] in aliases:
                fail(
                    "expired or unresumable specialist binding cannot enter orchestration",
                    "orchestration-setup:$.browser_resources",
                )
    return _seal_state(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "orchestration-state",
            "run_id": validated_plan["run_id"],
            "generation": 0,
            "parallel_browser_execution": expect_enum(
                source.get("parallel_browser_execution", "auto"),
                "orchestration-setup:$.parallel_browser_execution",
                {"auto", "off"},
            ),
            "plan_digest": document_digest(validated_plan),
            "lead_agent_id": lead_agent_id,
            "lead": lead_identity,
            "browser_resources": resources,
            "assignment_locks": assignment_locks,
            "assignment_lanes": build_assignment_lanes(assignment_locks),
            "authorizations": list(
                expect_list(source.get("authorizations", []), "orchestration-setup:$.authorizations")
            ),
            "claim_history": [],
            "attempt_lineages": [],
            "browser_calls": [],
            "browser_bindings": [],
            "attachment_leases": [],
            "blockers": [],
            "browser_bootstrap": validated_bootstrap,
        },
        expected_plan=validated_plan,
    )


def advance_browser_claim(
    state: dict[str, Any],
    *,
    plan: dict[str, Any] | None = None,
    event_type: str,
    assignment_id: str,
    claim_id: str,
    peer_insights: Any | None = None,
    accepted_peer_insights_digest: str | None = None,
    accepted_peer_insights_state_digest: str | None = None,
) -> dict[str, Any]:
    """Advance one explicit claim/release handshake transition."""

    if event_type in {"release-requested", "release-confirmed"} and plan is None:
        fail(
            "browser release requires the exact canonical plan",
            "plan",
        )
    validated_plan = (
        validate_plan(plan, "plan:$.browser-claim-event")
        if plan is not None
        else None
    )
    current = validate_orchestration_state(
        state, allow_open_final=True, expected_plan=validated_plan
    )
    if event_type not in CLAIM_COMMAND_EVENTS:
        fail("unsupported browser claim event", "event_type", details=event_type)
    if event_type != "claim-requested" and any(
        value is not None
        for value in (
            peer_insights,
            accepted_peer_insights_digest,
            accepted_peer_insights_state_digest,
        )
    ):
        fail("peer-insights authority is accepted only on claim-requested", "event_type")
    assignment_id = expect_stable_id(assignment_id, "assignment_id")
    claim_id = expect_stable_id(claim_id, "claim_id")
    assignment = next(
        (item for item in current["assignment_locks"] if item["assignment_id"] == assignment_id),
        None,
    )
    if assignment is None:
        fail("unknown orchestration assignment", "assignment_id", details=assignment_id)
    lane = next(
        item
        for item in current["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    allowed_lane_statuses = (
        {"reserved"}
        if event_type == "release-confirmed"
        else {"active"}
    )
    starting_unbound_lead = (
        event_type == "claim-requested" and can_start_unbound_lead_claim(current, lane)
    )
    if starting_unbound_lead:
        allowed_lane_statuses = {"reserved"}
    if lane["status"] not in allowed_lane_statuses:
        fail(
            "browser claim transition requires the assignment's active binding fence",
            "assignment_lane.status",
            details={
                "event_type": event_type,
                "status": lane["status"],
                "allowed": sorted(allowed_lane_statuses),
            },
        )
    resource = next(
        item
        for item in current["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    claim_events = [item for item in current["claim_history"] if item["claim_id"] == claim_id]
    updated = {**current, "claim_history": list(current["claim_history"]), "attempt_lineages": list(current["attempt_lineages"])}
    updated.pop("content_digest", None)
    updated["generation"] = current["generation"] + 1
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
        degraded = lane["execution_mode"] == "lead-owned-degraded"
        owner = current["lead_agent_id"] if degraded else assignment_id
        role = "lead" if degraded else "specialist"
        knowledge_binding = validate_peer_claim_authority(
            current,
            assignment,
            peer_insights,
            accepted_peer_insights_digest=accepted_peer_insights_digest,
            accepted_peer_insights_state_digest=accepted_peer_insights_state_digest,
        )
        updated["attempt_lineages"].append(
            {
                "attempt_lineage_id": assignment["attempt_lineage_id"],
                "assignment_id": assignment_id,
                "specialist_agent_id": assignment_id,
                "lead_agent_id": current["lead_agent_id"],
                "browser_resource_id": resource["resource_id"],
                "knowledge_wave": assignment["knowledge_wave"],
                "knowledge_depends_on_assignment_ids": list(
                    assignment["knowledge_depends_on_assignment_ids"]
                ),
                **({} if knowledge_binding is None else knowledge_binding),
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
            updated,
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
    next_lane = dict(lane)
    next_lane.pop("content_digest", None)
    next_lane["revision"] = lane["revision"] + 1
    next_lane["last_transition_id"] = (
        f"{event_type}-{claim_id}-{next_lane['revision']}"
    )
    if starting_unbound_lead:
        next_lane["status"] = "active"
    if event_type == "release-requested" and is_unbound_lead_execution(current, lane):
        next_lane["status"] = "reserved"
    if event_type == "release-confirmed":
        if lane["binding_id"] is not None:
            fail(
                "release confirmation requires confirmed browser binding revocation",
                "assignment_lane.binding_id",
            )
        next_lane.update(
            {
                "status": "completed",
                "worker_ref_digest": None,
                "open_call_id": None,
            }
        )
    updated["assignment_lanes"] = replace_assignment_lane(
        updated["assignment_lanes"],
        validate_assignment_lane(seal_artifact(next_lane)),
    )
    return _seal_state(updated, expected_plan=validated_plan)


def start_browser_call(
    state: dict[str, Any],
    plan: dict[str, Any],
    packet: dict[str, Any],
    action_id: str,
    *,
    evaluated_at: str,
) -> dict[str, Any]:
    """Append the next immutable plan-compiled browser action.

    The caller supplies only an action ID.  Every operation, locator, value,
    mutation declaration, expectation, and timeout is rederived from the
    sealed packet queue.
    """

    validated_plan = validate_plan(plan, "plan:$.browser-call-start")
    current = validate_orchestration_state(
        state, allow_open_final=True, expected_plan=validated_plan
    )
    assignment_id = expect_stable_id(
        packet.get("assignment_id"), "packet:$.assignment_id"
    )
    validated_packet = validate_agent_packet(
        packet,
        validated_plan,
        expected_assignment_id=assignment_id,
        path="packet:$",
    )
    queue = validated_packet["execution_queue"]
    action_id = expect_stable_id(action_id, "action_id")
    queued = next(
        (item for item in queue["actions"] if item["action_id"] == action_id),
        None,
    )
    if queued is None:
        fail("unknown packet execution action", "action_id", details=action_id)
    assignment = next(
        (item for item in current["assignment_locks"] if item["assignment_id"] == assignment_id),
        None,
    )
    if assignment is None:
        fail("unknown orchestration assignment", "packet:$.assignment_id")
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
        fail("assignment has no browser claim", "packet:$.assignment_id")
    latest_claim = claim_events[-1]
    current_claim_events = [item for item in claim_events if item["claim_id"] == latest_claim["claim_id"]]
    event_by_type = {item["event_type"]: item for item in current_claim_events}
    claim_event = (
        event_by_type.get("claim-accepted")
        if queued["operation_kind"] == "accessibility-readiness"
        else event_by_type.get("accessibility-verified")
    )
    if claim_event is None:
        fail("browser claim has not reached the required readiness state", "action_id")
    lineage_calls = [
        pair
        for pair in current["browser_calls"]
        if pair["before"]["attempt_lineage_id"] == assignment["attempt_lineage_id"]
    ]
    progress = project_execution_queue(lineage_calls, queue)
    if lineage_calls and (lineage_calls[-1].get("after") or {}).get("status") != "completed":
        fail("unresolved browser action cannot be skipped in the canonical queue", "action_id")
    if progress.next_action is None:
        fail("assignment execution queue is already exhausted", "action_id")
    expected_action = progress.next_action
    if queued["action"] == "assert-url":
        from ..planning.assertions import resolve_url
        resolve_url(queued, "browser-call.assert-url", resource)
    if queued != expected_action:
        fail(
            "browser action is not the next packet-compiled action",
            "action_id",
            details={"expected": expected_action["action_id"], "received": action_id},
        )
    lease_status, attachment_lease = attachment_lease_status(
        current, assignment_id, evaluated_at=evaluated_at
    )
    if lease_status != "current" or attachment_lease is None:
        fail(
            "browser call requires a current exact attachment lease",
            "attachment_leases",
            details={"status": lease_status},
        )
    if not attachment_lease_covers_call(
        attachment_lease,
        evaluated_at=evaluated_at,
        timeout_ms=queued["timeout_ms"],
    ):
        fail(
            "browser call timeout exceeds remaining attachment lease; renew first",
            "attachment_leases",
        )
    call_sequence = len(lineage_calls) + 1 if progress.retry_of_call_id else queued["sequence"]
    call_id = f"call-{call_sequence}-{queued['action_id']}"
    executor_identity = (
        current["lead"]
        if latest_claim["owner_agent_id"] == current["lead_agent_id"]
        else build_agent_identity(latest_claim["owner_agent_id"], assignment["role"])
    )
    before = {
        "schema_version": SCHEMA_VERSION,
        "kind": "browser-call-before",
        "run_id": current["run_id"],
        "call_id": call_id,
        "sequence": len(lineage_calls) + 1,
        "resource_id": resource["resource_id"],
        "browser_id": resource["browser_id"],
        "tab_id": resource["tab_id"],
        "claim_id": latest_claim["claim_id"],
        "claim_event_id": claim_event["event_id"],
        "lease_generation": latest_claim["lease_generation"],
        "owner_agent_id": latest_claim["owner_agent_id"],
        "executor_agent_id": latest_claim["owner_agent_id"],
        "executor_role": (
            "lead"
            if latest_claim["owner_agent_id"] == current["lead_agent_id"]
            else "specialist"
        ),
        "executor": executor_identity,
        "assignment_id": assignment_id,
        "attempt_lineage_id": assignment["attempt_lineage_id"],
        "operation": queued["action"],
        "operation_kind": queued["operation_kind"],
        "mutation_intent": queued["mutation_intent"],
        "timeout_ms": queued["timeout_ms"],
        "repeatability": queued["repeatability"],
        "intended_effect": queued["action_id"],
        "expected_state": canonical_json(queued["expected"]),
        "execution_queue_digest": queue["content_digest"],
        "execution_action": queued,
        "attachment_lease_digest": attachment_lease["content_digest"],
        "evaluated_at": evaluated_at,
    }
    before["session_browser_id"] = browser_session_alias(
        resource, latest_claim["owner_agent_id"]
    )
    if progress.retry_of_call_id is not None:
        before["replay_of_call_id"] = progress.retry_of_call_id
    if lineage_calls:
        prior_after = lineage_calls[-1].get("after")
        if prior_after is None:
            fail("the prior browser call is still open", "action_id")
        before["predecessor_digest"] = prior_after["content_digest"]
    before = seal_artifact(before)
    updated = {**current, "browser_calls": [*current["browser_calls"], {"before": before}]}
    updated.pop("content_digest", None)
    updated["generation"] = current["generation"] + 1
    lane = next(
        item
        for item in current["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    if lane["status"] != "active":
        fail(
            "browser call start requires an active assignment binding",
            "assignment_lane.status",
        )
    if lane["open_call_id"] is not None:
        fail(
            "assignment lane already has an open browser call",
            "assignment_lane.open_call_id",
        )
    next_lane = dict(lane)
    next_lane.pop("content_digest", None)
    next_lane.update(
        {
            "revision": lane["revision"] + 1,
            "open_call_id": call_id,
            "last_transition_id": (
                f"call-start-{assignment_id}-{lane['revision'] + 1}"
            ),
        }
    )
    updated["assignment_lanes"] = replace_assignment_lane(
        updated["assignment_lanes"],
        validate_assignment_lane(seal_artifact(next_lane)),
    )
    return _seal_state(updated, allow_open_final=True)
