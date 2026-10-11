"""Private cross-artifact checks used by the orchestration state contract."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import build_agent_identity, canonical_json, fail
from ..planning.execution import build_assignment_execution_queue
from .browser_bindings import validate_browser_binding_records
from .queue_progress import project_execution_queue, readonly_lead_interruption, terminal_interruption_not_applied


_DEFERRED_RECOVERY_LANE_STATUSES = frozenset({"active", "fallback-pending"})


def _deferred_recovery_assignment_ids(
    lanes: list[dict[str, Any]],
) -> frozenset[str]:
    """Return assignments whose lane proves recovery/fallback is in flight."""

    return frozenset(
        lane["assignment_id"]
        for lane in lanes
        if lane["status"] in _DEFERRED_RECOVERY_LANE_STATUSES
    )


def _validate_binding_lane_authority(
    document: Mapping[str, Any],
    assignments: list[dict[str, Any]],
    resources: Mapping[str, dict[str, Any]],
    lanes: list[dict[str, Any]],
    path: str,
) -> None:
    binding_records = validate_browser_binding_records(
        document["browser_bindings"], f"{path}.browser_bindings"
    )
    active_bindings: dict[str, dict[str, Any]] = {}
    assignment_by_id = {item["assignment_id"]: item for item in assignments}
    resource_by_id = {item["resource_id"]: item for item in resources.values()}
    for index, record in enumerate(binding_records):
        latest = record["attestations"][-1]
        assignment = assignment_by_id.get(latest["assignment_id"])
        if assignment is None:
            fail(
                "browser binding references an unknown assignment",
                f"{path}.browser_bindings[{index}]",
            )
        if latest["run_id"] != document["run_id"]:
            fail(
                "browser binding run_id does not match orchestration state",
                f"{path}.browser_bindings[{index}]",
            )
        if (
            latest["assignment_role"] != assignment["role"]
            or latest["assignment_title"] != assignment["title"]
            or latest["roster_slot"] != assignment["roster_slot"]
            or latest["browser_resource_id"] != assignment["browser_resource_id"]
        ):
            fail(
                "browser binding escaped its assignment authority",
                f"{path}.browser_bindings[{index}]",
            )
        resource = resource_by_id[latest["browser_resource_id"]]
        if latest["browser_identity"] != resource["browser_identity"]:
            fail(
                "browser binding identity differs from its assigned resource",
                f"{path}.browser_bindings[{index}]",
            )
        if "revocation" not in record:
            active_bindings[latest["assignment_id"]] = latest
    for index, lane in enumerate(lanes):
        binding = active_bindings.get(lane["assignment_id"])
        if lane["status"] == "active":
            if binding is None:
                if (
                    lane["execution_mode"] == "specialist-owned"
                    or lane["binding_id"] is not None
                ):
                    fail(
                        "executing assignment lane requires its exact active browser binding",
                        f"{path}.assignment_lanes[{index}]",
                    )
            else:
                if (
                    lane["binding_id"], lane["binding_generation"]
                ) != (binding["binding_id"], binding["binding_generation"]):
                    fail(
                        "executing assignment lane requires its exact active browser binding",
                        f"{path}.assignment_lanes[{index}]",
                    )
                expected_executor_role = (
                    "specialist"
                    if lane["execution_mode"] == "specialist-owned"
                    else "lead"
                )
                if binding["executor_role"] != expected_executor_role:
                    fail(
                        "active browser binding executor role differs from its lane execution mode",
                        f"{path}.browser_bindings",
                        details={
                            "assignment_id": lane["assignment_id"],
                            "execution_mode": lane["execution_mode"],
                            "executor_role": binding["executor_role"],
                        },
                    )
        elif binding is not None:
            fail(
                "active browser binding requires an executing assignment lane",
                f"{path}.assignment_lanes[{index}]",
            )


def _validate_lane_lineage_authority(
    lanes: list[dict[str, Any]],
    lineages: Mapping[str, dict[str, Any]],
    path: str,
) -> None:
    lineage_by_assignment = {
        lineage["assignment_id"]: lineage for lineage in lineages.values()
    }
    for assignment_id, lane in {
        lane["assignment_id"]: lane for lane in lanes
    }.items():
        lineage = lineage_by_assignment.get(assignment_id)
        lineage_status = (
            None if lineage is None else lineage["segments"][-1]["status"]
        )
        if lane["status"] == "pending" and lineage is not None:
            fail(
                "a pending assignment lane cannot have an attempt lineage",
                f"{path}.assignment_lanes",
                details=assignment_id,
            )
        if lane["status"] == "completed" and lineage_status != "completed":
            fail(
                "a completed assignment lane requires a completed lineage",
                f"{path}.assignment_lanes",
                details=assignment_id,
            )
        if lineage_status == "completed" and lane["status"] != "completed":
            fail(
                "a completed lineage requires its assignment lane to be completed",
                f"{path}.attempt_lineages",
                details=assignment_id,
            )


def _validate_takeover_revocation(
    lineages: Mapping[str, dict[str, Any]],
    claims: Mapping[str, Any],
    path: str,
) -> None:
    for lineage in lineages.values():
        if len(lineage["segments"]) != 2:
            continue
        specialist_claim = claims["claims"].get(lineage["segments"][0]["claim_id"])
        if specialist_claim is None or specialist_claim["state"] != "revoked":
            fail(
                "Lead takeover requires an explicitly revoked specialist claim",
                f"{path}.claim_history",
            )


def _validate_open_call_lane_authority(
    calls: list[dict[str, Any]],
    lanes: list[dict[str, Any]],
    path: str,
) -> None:
    open_calls_by_assignment: dict[str, list[str]] = {}
    for pair in calls:
        if pair.get("after") is not None:
            continue
        before = pair["before"]
        open_calls_by_assignment.setdefault(before["assignment_id"], []).append(
            before["call_id"]
        )
    for lane in lanes:
        assignment_id = lane["assignment_id"]
        open_call_ids = open_calls_by_assignment.get(assignment_id, [])
        if len(open_call_ids) > 1:
            fail(
                "an assignment lane may have at most one open browser call",
                f"{path}.browser_calls",
                details=assignment_id,
            )
        expected_open_call_id = open_call_ids[0] if open_call_ids else None
        if lane["open_call_id"] != expected_open_call_id:
            fail(
                "assignment lane open_call_id differs from browser call authority",
                f"{path}.assignment_lanes",
                details={
                    "assignment_id": assignment_id,
                    "expected": expected_open_call_id,
                    "received": lane["open_call_id"],
                },
            )


def _validate_call_executor_bindings(
    calls: list[dict[str, Any]],
    lineages: Mapping[str, dict[str, Any]],
    assignments: list[dict[str, Any]],
    lead: dict[str, Any],
    path: str,
) -> None:
    assignments_by_id = {item["assignment_id"]: item for item in assignments}
    for pair in calls:
        before = pair["before"]
        lineage = lineages.get(before["attempt_lineage_id"])
        matching_segments = [] if lineage is None else [
            segment
            for segment in lineage["segments"]
            if segment["executor_agent_id"] == before["executor_agent_id"]
            and segment["role"] == before["executor_role"]
            and segment["claim_id"] == before["claim_id"]
            and segment["lease_generation"] == before["lease_generation"]
        ]
        if len(matching_segments) != 1:
            fail(
                "browser call executor identity does not match one fenced lineage segment",
                f"{path}.browser_calls",
                details={"call_id": before["call_id"]},
            )
        assignment = assignments_by_id.get(before["assignment_id"])
        if assignment is None:
            fail(
                "browser call executor references an unknown assignment",
                f"{path}.browser_calls",
            )
        expected_executor = (
            lead
            if before["executor_role"] == "lead"
            else build_agent_identity(before["executor_agent_id"], assignment["role"])
        )
        if before["executor"] != expected_executor:
            fail(
                "browser call executor identity differs from its assignment authority",
                f"{path}.browser_calls",
                details={"call_id": before["call_id"]},
            )


def _validate_execution_queue_authority(
    document: Mapping[str, Any],
    expected_plan: Mapping[str, Any],
    assignments: list[dict[str, Any]],
    lineages: Mapping[str, dict[str, Any]],
    claims: Mapping[str, Any],
    calls: list[dict[str, Any]],
    path: str,
) -> None:
    queues = {
        assignment["agent_id"]: build_assignment_execution_queue(
            expected_plan,
            assignment["agent_id"],
            next(
                item["case_ids"]
                for item in assignments
                if item["assignment_id"] == assignment["agent_id"]
            ),
        )
        for assignment in expected_plan["agent_assignments"]
    }
    for assignment_id, queue in queues.items():
        assignment_calls = [
            pair
            for pair in calls
            if pair["before"]["assignment_id"] == assignment_id
            and "execution_action" in pair["before"]
        ]
        progress = project_execution_queue(assignment_calls, queue, f"{path}.browser_calls")
        compiled_pairs = list(progress.effective_calls)
        compiled_calls = [pair["before"] for pair in compiled_pairs]
        if [item["execution_action"] for item in compiled_calls] != queue["actions"][:len(compiled_calls)]:
            fail(
                "browser calls do not match the canonical execution queue prefix",
                f"{path}.browser_calls",
            )
        if any(
            item["execution_queue_digest"] != queue["content_digest"]
            for item in compiled_calls
        ):
            fail(
                "browser call execution queue digest is stale",
                f"{path}.browser_calls",
            )
        lock = next(
            item for item in assignments if item["assignment_id"] == assignment_id
        )
        if (
            lock["execution_queue_digest"] != queue["content_digest"]
            or lock["packet_digest"] == queue["content_digest"]
        ):
            fail(
                "assignment lock is not bound to its packet execution queue",
                f"{path}.assignment_locks",
            )
        released = any(
            claim["assignment_id"] == assignment_id
            and claim["state"] in {"release-requested", "release-confirmed"}
            for claim in claims["claims"].values()
        ) or any(
            lineage["assignment_id"] == assignment_id
            and (
                lineage["segments"][-1]["status"] == "completed"
                or "handoff_tip_id" in lineage
                or "cleanup_artifact_id" in lineage
            )
            for lineage in lineages.values()
        )
        if released and not readonly_lead_interruption(compiled_pairs, queue) and (
            len(compiled_pairs) != len(queue["actions"])
            or any(pair.get("after") is None for pair in compiled_pairs)
            or not compiled_pairs[-1]["before"]["execution_action"]["terminal"]
            or progress.retry_of_call_id is not None
            or any(
                (pair.get("after") or {}).get("status") != "completed"
                and not (index == len(compiled_pairs) - 1 and terminal_interruption_not_applied(pair))
                for index, pair in enumerate(compiled_pairs)
            )
        ):
            fail(
                "browser release requires a closed, exhausted canonical execution queue",
                f"{path}.claim_history",
                details={
                    "assignment_id": assignment_id,
                    "expected_action_count": len(queue["actions"]),
                    "completed_action_count": sum(
                        pair.get("after") is not None for pair in compiled_pairs
                    ),
                },
            )


def _validate_lineage_assignment_authority(
    assignments: list[dict[str, Any]],
    lineages: Mapping[str, dict[str, Any]],
    path: str,
) -> None:
    assignment_by_id = {item["assignment_id"]: item for item in assignments}
    for lineage_id, lineage in lineages.items():
        assignment = assignment_by_id.get(lineage["assignment_id"])
        if assignment is None:
            fail(
                "attempt lineage references an unknown assignment",
                f"{path}.attempt_lineages",
            )
        if assignment["attempt_lineage_id"] != lineage_id:
            fail(
                "assignment and attempt-lineage IDs do not match",
                f"{path}.attempt_lineages",
            )
        if assignment["browser_resource_id"] != lineage["browser_resource_id"]:
            fail(
                "assignment and attempt lineage must retain one browser resource",
                f"{path}.attempt_lineages",
            )


def _validate_claim_assignment_authority(
    assignments: list[dict[str, Any]],
    lineages: Mapping[str, dict[str, Any]],
    claims: Mapping[str, Any],
    path: str,
) -> None:
    assignment_by_id = {item["assignment_id"]: item for item in assignments}
    for claim in claims["claims"].values():
        assignment = assignment_by_id.get(claim["assignment_id"])
        if assignment is None:
            fail(
                "browser claim references an unknown assignment",
                f"{path}.claim_history",
            )
        if (
            assignment["attempt_lineage_id"] != claim["attempt_lineage_id"]
            or assignment["browser_resource_id"] != claim["resource_id"]
        ):
            fail(
                "browser claim escaped its assignment lineage or resource",
                f"{path}.claim_history",
            )
        lineage = lineages.get(claim["attempt_lineage_id"])
        matching_segments = [] if lineage is None else [
            segment
            for segment in lineage["segments"]
            if segment["executor_agent_id"] == claim["owner_agent_id"]
            and segment["claim_id"] == claim["claim_id"]
            and segment["lease_generation"] == claim["lease_generation"]
            and segment["browser_resource_id"] == claim["resource_id"]
        ]
        if len(matching_segments) != 1:
            fail(
                "browser claim does not resolve to one fenced lineage segment",
                f"{path}.claim_history",
            )


def _validate_claim_event_authority(
    document: Mapping[str, Any],
    claims: Mapping[str, Any],
    calls: list[dict[str, Any]],
    path: str,
) -> None:
    for event in claims["events"]:
        if event["run_id"] != document["run_id"]:
            fail(
                "claim event run_id does not match orchestration state",
                f"{path}.claim_history",
            )
        if event["event_type"] != "accessibility-verified":
            continue
        matching_readiness = [
            pair
            for pair in calls
            if pair["before"]["call_id"] == event["readiness_call_id"]
            and pair["before"]["operation_kind"] == "accessibility-readiness"
            and pair["before"]["claim_id"] == event["claim_id"]
            and pair["before"]["lease_generation"] == event["lease_generation"]
            and pair["before"]["resource_id"] == event["resource_id"]
            and pair["before"]["browser_id"] == event["browser_id"]
            and pair["before"]["tab_id"] == event["tab_id"]
            and pair["after"] is not None
            and pair["after"]["content_digest"] == event["readiness_after_digest"]
            and pair["after"]["status"] == "completed"
            and canonical_json(pair["after"].get("accessibility"))
            == canonical_json(event["accessibility"])
        ]
        if len(matching_readiness) != 1:
            fail(
                "accessibility-verified must bind one exact completed readiness call",
                f"{path}.claim_history",
                details={"event_id": event["event_id"]},
            )


def _validate_call_run_authority(
    document: Mapping[str, Any], calls: list[dict[str, Any]], path: str
) -> None:
    for pair in calls:
        if pair["before"]["run_id"] != document["run_id"]:
            fail(
                "browser call run_id does not match orchestration state",
                f"{path}.browser_calls",
            )
