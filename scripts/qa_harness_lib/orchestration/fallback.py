"""Fenced specialist-to-Lead browser fallback transitions."""
from __future__ import annotations

from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    canonical_json,
    expect_bool,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    seal_artifact,
)
from .attachment_lease import append_browser_attachment_lease
from .browser import ELIGIBLE_ACCESS_INTERRUPTION_REASONS
from .contract import validate_orchestration_state
from .lanes import replace_assignment_lane, validate_assignment_lane
from .queue_progress import is_repeat_safe_interruption
from .resources import browser_session_alias

__all__ = ["transition_to_lead_fallback"]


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
    event["session_browser_id"] = browser_session_alias(resource, owner_agent_id)
    if state["claim_history"]:
        event["predecessor_digest"] = state["claim_history"][-1]["content_digest"]
    if event_type == "claim-requested":
        lineage = next(
            (
                item
                for item in state["attempt_lineages"]
                if item["attempt_lineage_id"] == attempt_lineage_id
            ),
            None,
        )
        if lineage is None:
            fail("claim-requested requires an initialized attempt lineage", "claim_id")
        for field in (
            "peer_insights_digest",
            "peer_insights_accepted_state_digest",
        ):
            if field in lineage:
                event[field] = lineage[field]
    return seal_artifact(event)


def _validate_fallback_request(
    state: dict[str, Any], transition: Any
) -> dict[str, Any]:
    current = validate_orchestration_state(state, allow_open_final=True)
    source = expect_object(transition, "browser-lead-fallback:$")
    required = {
        "assignment_id", "failed_call_id", "lead_claim_id",
        "lead_readiness_call_id", "status", "interruption_reason",
        "worker_responsive", "observed", "evidence_ids", "evaluated_at",
        "attachment_lease",
    }
    expect_keys(source, "browser-lead-fallback:$", required=required)
    assignment_id = expect_stable_id(
        source["assignment_id"], "browser-lead-fallback:$.assignment_id"
    )
    failed_call_id = expect_stable_id(
        source["failed_call_id"], "browser-lead-fallback:$.failed_call_id"
    )
    lead_claim_id = expect_stable_id(
        source["lead_claim_id"], "browser-lead-fallback:$.lead_claim_id"
    )
    lead_call_id = expect_stable_id(
        source["lead_readiness_call_id"],
        "browser-lead-fallback:$.lead_readiness_call_id",
    )
    status = expect_enum(
        source["status"],
        "browser-lead-fallback:$.status",
        {"error", "timed-out", "interrupted"},
    )
    interruption_reason = expect_string(
        source["interruption_reason"],
        "browser-lead-fallback:$.interruption_reason",
    )
    worker_responsive = expect_bool(
        source["worker_responsive"],
        "browser-lead-fallback:$.worker_responsive",
    )
    evidence_ids = expect_id_list(
        source["evidence_ids"], "browser-lead-fallback:$.evidence_ids"
    )
    observed = expect_object(source["observed"], "browser-lead-fallback:$.observed")
    expect_keys(
        observed,
        "browser-lead-fallback:$.observed",
        required={"predicate", "value"},
    )
    lane = next(
        item
        for item in current["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    if (
        lane["status"] != "active"
        or lane["execution_mode"] != "lead-owned-degraded"
        or lane["binding_id"] is None
        or lane["open_call_id"] is not None
    ):
        fail(
            "Lead fallback requires a revoked specialist fence and active Lead binding",
            "assignment_lane",
        )
    if (
        interruption_reason in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
        and worker_responsive
        and lane["recovery_attempts"] == 0
    ):
        fail(
            "eligible responsive specialist interruption must use same-worker recovery",
            "browser-lead-fallback:$.interruption_reason",
        )
    if lead_claim_id == lead_call_id:
        fail(
            "Lead claim and readiness call require distinct stable IDs",
            "browser-lead-fallback:$",
        )
    closed_matches = [
        pair
        for pair in current["browser_calls"]
        if "after" in pair
        and pair["before"]["call_id"] == failed_call_id
        and pair["before"]["assignment_id"] == assignment_id
    ]
    if len(closed_matches) != 1:
        fail(
            "fallback requires one exact closed specialist interruption",
            "browser-lead-fallback:$",
        )
    specialist_pair = closed_matches[0]
    before = specialist_pair["before"]
    after = specialist_pair["after"]
    if (
        before["call_id"] != failed_call_id
        or before["assignment_id"] != assignment_id
        or before["owner_agent_id"] == current["lead_agent_id"]
    ):
        fail(
            "fallback does not match the specialist call",
            "browser-lead-fallback:$.failed_call_id",
        )
    if (
        after["status"] != status
        or after.get("interruption_reason") != interruption_reason
        or after.get("worker_responsive") != worker_responsive
        or after["observed"] != observed
        or after["evidence_ids"] != evidence_ids
        or after["state_class"] != "access-interruption"
    ):
        fail(
            "fallback input differs from the persisted specialist interruption",
            "browser-lead-fallback:$",
        )
    if before["operation_kind"] == "accessibility-readiness":
        if observed != {"predicate": "accessible", "value": False}:
            fail("readiness fallback requires an inaccessible observation", "browser-lead-fallback:$.observed")
    elif not is_repeat_safe_interruption(specialist_pair):
        fail("Lead retry requires a repeat-safe nonmutating interruption", "browser-lead-fallback:$.failed_call_id")
    if before.get("execution_action") is None or "execution_queue_digest" not in before:
        fail(
            "Lead fallback requires the interrupted packet-compiled action",
            "browser-lead-fallback:$.failed_call_id",
        )
    readiness_calls = [
        pair for pair in current["browser_calls"]
        if pair["before"]["attempt_lineage_id"] == before["attempt_lineage_id"]
        and pair["before"]["operation_kind"] == "accessibility-readiness"
        and pair["before"].get("execution_queue_digest") == before["execution_queue_digest"]
        and "lead_fallback_of_call_id" not in pair["before"]
    ]
    if len(readiness_calls) != 1:
        fail("Lead fallback requires the exact original compiled readiness", "browser-lead-fallback:$.failed_call_id")
    compiled_readiness = readiness_calls[0]["before"]["execution_action"]
    if any(
        item["claim_id"] == lead_claim_id for item in current["claim_history"]
    ):
        fail(
            "Lead fallback claim_id already exists",
            "browser-lead-fallback:$.lead_claim_id",
        )
    if any(
        pair["before"]["call_id"] == lead_call_id
        for pair in current["browser_calls"]
    ):
        fail(
            "Lead readiness call_id already exists",
            "browser-lead-fallback:$.lead_readiness_call_id",
        )
    assignment = next(
        item
        for item in current["assignment_locks"]
        if item["assignment_id"] == assignment_id
    )
    resource = next(
        item
        for item in current["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    return {
        "current": current,
        "source": source,
        "assignment_id": assignment_id,
        "failed_call_id": failed_call_id,
        "lead_claim_id": lead_claim_id,
        "lead_call_id": lead_call_id,
        "status": status,
        "lane": lane,
        "before": before,
        "after": after,
        "compiled_readiness": compiled_readiness,
        "assignment": assignment,
        "resource": resource,
    }


def transition_to_lead_fallback(
    state: dict[str, Any], transition: Any
) -> dict[str, Any]:
    """Transfer a closed specialist interruption after revocation and Lead attach."""

    context = _validate_fallback_request(state, transition)
    current = context["current"]
    source = context["source"]
    assignment_id = context["assignment_id"]
    failed_call_id = context["failed_call_id"]
    lead_claim_id = context["lead_claim_id"]
    lead_call_id = context["lead_call_id"]
    status = context["status"]
    lane = context["lane"]
    before = context["before"]
    after = context["after"]
    compiled_readiness = context["compiled_readiness"]
    assignment = context["assignment"]
    resource = context["resource"]
    lead_alias = browser_session_alias(
        resource, current["lead_agent_id"], "browser-lead-fallback:$"
    )
    calls = [dict(pair) for pair in current["browser_calls"]]
    history = list(current["claim_history"])

    def append_event(
        event_type: str, owner: str, claim_id: str, generation: int
    ) -> dict[str, Any]:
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

    append_event(
        "revoked",
        before["owner_agent_id"],
        before["claim_id"],
        before["lease_generation"],
    )
    lead_generation = max(
        (
            item["lease_generation"]
            for item in current["claim_history"]
            if item["resource_id"] == resource["resource_id"]
        ),
        default=before["lease_generation"],
    ) + 1
    append_event(
        "claim-requested", current["lead_agent_id"], lead_claim_id, lead_generation
    )
    append_event(
        "claim-granted", current["lead_agent_id"], lead_claim_id, lead_generation
    )
    accepted = append_event(
        "claim-accepted", current["lead_agent_id"], lead_claim_id, lead_generation
    )
    lineage = next(
        item
        for item in current["attempt_lineages"]
        if item["attempt_lineage_id"] == assignment["attempt_lineage_id"]
    )
    segments = [dict(item) for item in lineage["segments"]]
    segments[-1]["status"] = (
        "timed-out" if status == "timed-out" else "interrupted"
    )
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
        {**item, "segments": segments}
        if item["attempt_lineage_id"] == lineage["attempt_lineage_id"]
        else item
        for item in current["attempt_lineages"]
    ]
    lease_state = append_browser_attachment_lease(
        {
            **current,
            "claim_history": history,
            "attempt_lineages": lineages,
            "browser_calls": calls,
        },
        source["attachment_lease"],
        evaluated_at=source["evaluated_at"],
    )
    attachment_lease = lease_state["attachment_leases"][-1]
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
            "session_browser_id": lead_alias,
            "claim_id": lead_claim_id,
            "claim_event_id": accepted["event_id"],
            "lease_generation": lead_generation,
            "owner_agent_id": current["lead_agent_id"],
            "executor_agent_id": current["lead_agent_id"],
            "executor_role": "lead",
            "executor": current["lead"],
            "assignment_id": assignment_id,
            "attempt_lineage_id": assignment["attempt_lineage_id"],
            "operation": compiled_readiness["action"],
            "operation_kind": compiled_readiness["operation_kind"],
            "mutation_intent": compiled_readiness["mutation_intent"],
            "timeout_ms": compiled_readiness["timeout_ms"],
            "repeatability": compiled_readiness["repeatability"],
            "intended_effect": compiled_readiness["action_id"],
            "expected_state": canonical_json(compiled_readiness["expected"]),
            "execution_queue_digest": before["execution_queue_digest"],
            "execution_action": compiled_readiness,
            "lead_fallback_of_call_id": failed_call_id,
            "attachment_lease_digest": attachment_lease["content_digest"],
            "evaluated_at": source["evaluated_at"],
            "predecessor_digest": after["content_digest"],
        }
    )
    calls.append({"before": lead_before})
    updated = {
        **lease_state,
        "claim_history": history,
        "attempt_lineages": lineages,
        "browser_calls": calls,
        "generation": current["generation"] + 1,
    }
    updated.pop("content_digest", None)
    next_lane = dict(lane)
    next_lane.pop("content_digest", None)
    next_lane.update(
        {
            "revision": lane["revision"] + 1,
            "status": "active",
            "execution_mode": "lead-owned-degraded",
            "open_call_id": lead_call_id,
            "last_transition_id": (
                f"lead-fallback-{assignment_id}-{lane['revision'] + 1}"
            ),
        }
    )
    updated["assignment_lanes"] = replace_assignment_lane(
        updated["assignment_lanes"],
        validate_assignment_lane(seal_artifact(next_lane)),
    )
    return validate_orchestration_state(
        seal_artifact(updated), allow_open_final=True
    )
