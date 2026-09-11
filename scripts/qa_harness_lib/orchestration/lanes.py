"""Per-assignment orchestration lanes and deterministic ready-set scheduling."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    document_digest,
    expect_digest,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from .resources import (
    derive_assignment_lock_keys,
    validate_browser_resources,
    validate_serialization_locks,
)

__all__ = [
    "ASSIGNMENT_LANE_STATUSES",
    "BROWSER_EXECUTION_MODES",
    "ACTIVE_ASSIGNMENT_LANE_STATUSES",
    "assignment_lane_authority_digest",
    "assignment_lane_authority_projection",
    "build_assignment_lanes",
    "is_pending_binding_recovery",
    "replace_assignment_lane",
    "reserve_conflict_free_ready_lanes",
    "select_conflict_free_ready_assignments",
    "transition_assignment_to_lead_fallback",
    "validate_assignment_lane",
    "validate_assignment_lanes",
]


ASSIGNMENT_LANE_STATUSES = {
    "pending",
    "reserved",
    "active",
    "fallback-pending",
    "blocked",
    "completed",
}
BROWSER_EXECUTION_MODES = {
    "unbound",
    "specialist-owned",
    "lead-owned-degraded",
}
ACTIVE_ASSIGNMENT_LANE_STATUSES = {
    "reserved",
    "active",
    "fallback-pending",
}


def is_pending_binding_recovery(lane: Mapping[str, Any]) -> bool:
    """Return whether an active lane is fenced for its one resume attempt."""

    assignment_id = lane.get("assignment_id")
    transition_id = lane.get("last_transition_id")
    return bool(
        lane.get("status") == "active"
        and lane.get("recovery_attempts") == 1
        and isinstance(assignment_id, str)
        and isinstance(transition_id, str)
        and transition_id.startswith(f"recovery-fence-{assignment_id}-")
    )


def _optional_stable_id(value: Any, path: str) -> str | None:
    return None if value is None else expect_stable_id(value, path)


def _optional_digest(value: Any, path: str) -> str | None:
    return None if value is None else expect_digest(value, path)


def validate_assignment_lane(
    value: Any,
    path: str = "assignment_lane",
    *,
    expected_assignment_id: str | None = None,
) -> dict[str, Any]:
    """Validate one independently fenced orchestration lane."""

    lane = expect_object(value, path)
    expect_keys(
        lane,
        path,
        required={
            "schema_version",
            "kind",
            "assignment_id",
            "revision",
            "status",
            "execution_mode",
            "dispatch_id",
            "worker_ref_digest",
            "binding_id",
            "binding_generation",
            "recovery_attempts",
            "open_call_id",
            "blocker_id",
            "last_transition_id",
            "content_digest",
        },
    )
    if lane["schema_version"] != SCHEMA_VERSION:
        fail(
            f"assignment lane schema_version must be {SCHEMA_VERSION}",
            f"{path}.schema_version",
        )
    if lane["kind"] != "orchestration-assignment-lane":
        fail("assignment lane kind is invalid", f"{path}.kind")
    assignment_id = expect_stable_id(
        lane["assignment_id"], f"{path}.assignment_id"
    )
    if expected_assignment_id is not None and assignment_id != expected_assignment_id:
        fail("assignment lane references the wrong assignment", f"{path}.assignment_id")
    revision = expect_int(lane["revision"], f"{path}.revision", minimum=0)
    status = expect_enum(
        lane["status"], f"{path}.status", ASSIGNMENT_LANE_STATUSES
    )
    mode = expect_enum(
        lane["execution_mode"],
        f"{path}.execution_mode",
        BROWSER_EXECUTION_MODES,
    )
    dispatch_id = _optional_stable_id(lane["dispatch_id"], f"{path}.dispatch_id")
    _optional_digest(lane["worker_ref_digest"], f"{path}.worker_ref_digest")
    binding_id = _optional_stable_id(lane["binding_id"], f"{path}.binding_id")
    binding_generation = lane["binding_generation"]
    if binding_generation is not None:
        expect_int(binding_generation, f"{path}.binding_generation", minimum=1)
    recovery_attempts = expect_int(
        lane["recovery_attempts"], f"{path}.recovery_attempts", minimum=0
    )
    if recovery_attempts > 1:
        fail("an assignment lane permits at most one recovery attempt", f"{path}.recovery_attempts")
    _optional_stable_id(lane["open_call_id"], f"{path}.open_call_id")
    blocker_id = _optional_stable_id(lane["blocker_id"], f"{path}.blocker_id")
    last_transition_id = _optional_stable_id(
        lane["last_transition_id"], f"{path}.last_transition_id"
    )

    if (binding_id is None) != (binding_generation is None):
        fail(
            "binding_id and binding_generation must be present together",
            f"{path}.binding_id",
        )
    if revision == 0 and last_transition_id is not None:
        fail("an unmodified lane cannot have a transition ID", f"{path}.last_transition_id")
    if revision > 0 and last_transition_id is None:
        fail("a modified lane requires a transition ID", f"{path}.last_transition_id")
    if status == "pending":
        if mode != "unbound" or any(
            lane[key] is not None
            for key in (
                "dispatch_id",
                "worker_ref_digest",
                "binding_id",
                "binding_generation",
                "open_call_id",
                "blocker_id",
            )
        ) or recovery_attempts != 0:
            fail("a pending lane must be pristine and unbound", path)
    elif status == "reserved":
        if (
            dispatch_id is None
            or lane["open_call_id"] is not None
            or blocker_id is not None
            or recovery_attempts != 0
        ):
            fail("a reserved lane requires only its dispatch fence", path)
    elif status == "active":
        if mode == "unbound" or dispatch_id is None:
            fail("an executing lane requires a dispatch and execution mode", path)
        if mode == "specialist-owned" and binding_id is None:
            fail("a specialist executing lane requires a live binding", path)
        if blocker_id is not None:
            fail("an executing lane cannot carry a blocker", f"{path}.blocker_id")
        if (
            isinstance(last_transition_id, str)
            and last_transition_id.startswith(f"recovery-fence-{assignment_id}-")
            and not is_pending_binding_recovery(lane)
        ):
            fail(
                "a recovery fence requires one active specialist resume attempt",
                f"{path}.last_transition_id",
            )
    elif status == "fallback-pending":
        if (
            mode != "lead-owned-degraded"
            or dispatch_id is None
            or binding_id is not None
            or lane["open_call_id"] is not None
            or blocker_id is not None
        ):
            fail("fallback-pending requires a fenced, unbound Lead lane", path)
    elif status == "blocked":
        if blocker_id is None or lane["open_call_id"] is not None:
            fail("a blocked lane requires one blocker and no open call", path)
    elif status == "completed" and (
        lane["open_call_id"] is not None or blocker_id is not None
    ):
        fail("a completed lane cannot retain an open call or blocker", path)
    verify_artifact_seal(lane, path)
    return lane


def build_assignment_lanes(assignments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Create one pristine, digest-addressed lane per assignment."""

    assignment_ids = sorted(
        expect_stable_id(item.get("assignment_id"), "assignment.assignment_id")
        for item in assignments
    )
    if len(assignment_ids) != len(set(assignment_ids)):
        fail("assignment lanes require unique assignment IDs", "assignments")
    return [
        validate_assignment_lane(
            seal_artifact(
                {
                    "schema_version": SCHEMA_VERSION,
                    "kind": "orchestration-assignment-lane",
                    "assignment_id": assignment_id,
                    "revision": 0,
                    "status": "pending",
                    "execution_mode": "unbound",
                    "dispatch_id": None,
                    "worker_ref_digest": None,
                    "binding_id": None,
                    "binding_generation": None,
                    "recovery_attempts": 0,
                    "open_call_id": None,
                    "blocker_id": None,
                    "last_transition_id": None,
                }
            )
        )
        for assignment_id in assignment_ids
    ]


def validate_assignment_lanes(
    value: Any,
    assignments: list[dict[str, Any]],
    path: str = "assignment_lanes",
) -> list[dict[str, Any]]:
    """Validate exact, sorted one-to-one coverage of assignment locks."""

    expected_ids = sorted(
        expect_stable_id(item.get("assignment_id"), "assignment.assignment_id")
        for item in assignments
    )
    lanes = [
        validate_assignment_lane(raw, f"{path}[{index}]")
        for index, raw in enumerate(expect_list(value, path))
    ]
    received_ids = [lane["assignment_id"] for lane in lanes]
    if received_ids != expected_ids:
        fail(
            "assignment lanes must exactly cover assignment locks in stable order",
            path,
            details={"expected": expected_ids, "received": received_ids},
        )
    return lanes


def replace_assignment_lane(
    lanes: list[dict[str, Any]], updated_lane: dict[str, Any]
) -> list[dict[str, Any]]:
    """Replace exactly one lane while retaining stable assignment order."""

    replacement = validate_assignment_lane(updated_lane)
    matches = sum(
        lane["assignment_id"] == replacement["assignment_id"] for lane in lanes
    )
    if matches != 1:
        fail("lane replacement must resolve exactly once", "assignment_lanes")
    return [
        replacement if lane["assignment_id"] == replacement["assignment_id"] else lane
        for lane in lanes
    ]


def _assignment_rows(value: Any, resources: Any) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    resource_map = validate_browser_resources(resources, "browser_resources")
    assignments = validate_serialization_locks(value, resource_map, "assignment_locks")
    return assignments, resource_map


def select_conflict_free_ready_assignments(
    assignment_locks: Any,
    browser_resources: Any,
    assignment_lanes: Any,
    *,
    execution_modes: Mapping[str, str],
    specialist_capacity: int,
    lead_capacity: int = 1,
) -> list[str]:
    """Select a deterministic maximal ready set under locks and actor capacity."""

    assignments, resources = _assignment_rows(assignment_locks, browser_resources)
    lanes = validate_assignment_lanes(assignment_lanes, assignments)
    capacity = expect_int(specialist_capacity, "specialist_capacity", minimum=0)
    lead_limit = expect_int(lead_capacity, "lead_capacity", minimum=0)
    assignment_by_id = {item["assignment_id"]: item for item in assignments}
    lane_by_id = {item["assignment_id"]: item for item in lanes}
    unknown_modes = sorted(set(execution_modes) - set(assignment_by_id))
    if unknown_modes:
        fail("execution mode references unknown assignments", "execution_modes", details=unknown_modes)
    completed = {
        lane["assignment_id"] for lane in lanes if lane["status"] == "completed"
    }
    held_keys: set[str] = set()
    active_specialists = 0
    active_lead = 0
    for lane in lanes:
        if lane["status"] not in ACTIVE_ASSIGNMENT_LANE_STATUSES:
            continue
        held_keys.update(
            derive_assignment_lock_keys(assignment_by_id[lane["assignment_id"]], resources)
        )
        if lane["execution_mode"] == "lead-owned-degraded":
            active_lead += 1
        else:
            active_specialists += 1

    candidates = sorted(
        (
            assignment
            for assignment in assignments
            if lane_by_id[assignment["assignment_id"]]["status"] == "pending"
            and set(assignment["depends_on_assignment_ids"]).issubset(completed)
            and set(assignment["knowledge_depends_on_assignment_ids"]).issubset(completed)
        ),
        key=lambda item: (
            -item.get("priority", 0),
            item["knowledge_wave"],
            item["execution_wave"],
            item["assignment_id"],
        ),
    )
    selected: list[str] = []
    for assignment in candidates:
        assignment_id = assignment["assignment_id"]
        mode = expect_enum(
            execution_modes.get(assignment_id),
            f"execution_modes.{assignment_id}",
            BROWSER_EXECUTION_MODES - {"unbound"},
        )
        keys = set(derive_assignment_lock_keys(assignment, resources))
        if keys & held_keys:
            continue
        if mode == "lead-owned-degraded":
            if active_lead >= lead_limit:
                continue
            active_lead += 1
        else:
            if active_specialists >= capacity:
                continue
            active_specialists += 1
        selected.append(assignment_id)
        held_keys.update(keys)
    return selected


def reserve_conflict_free_ready_lanes(
    assignment_locks: Any,
    browser_resources: Any,
    assignment_lanes: Any,
    *,
    execution_modes: Mapping[str, str],
    specialist_capacity: int,
    lead_capacity: int = 1,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Reserve every selected lane with deterministic dispatch fences."""

    assignments, _ = _assignment_rows(assignment_locks, browser_resources)
    lanes = validate_assignment_lanes(assignment_lanes, assignments)
    selected = select_conflict_free_ready_assignments(
        assignments,
        browser_resources,
        lanes,
        execution_modes=execution_modes,
        specialist_capacity=specialist_capacity,
        lead_capacity=lead_capacity,
    )
    selected_set = set(selected)
    reserved: list[dict[str, Any]] = []
    for lane in lanes:
        if lane["assignment_id"] not in selected_set:
            reserved.append(lane)
            continue
        revision = lane["revision"] + 1
        assignment_id = lane["assignment_id"]
        updated = dict(lane)
        updated.pop("content_digest", None)
        updated.update(
            {
                "revision": revision,
                "status": "reserved",
                "execution_mode": execution_modes[assignment_id],
                "dispatch_id": f"dispatch-{assignment_id}-{revision}",
                "last_transition_id": f"reserve-{assignment_id}-{revision}",
            }
        )
        reserved.append(validate_assignment_lane(seal_artifact(updated)))
    return reserved, selected


def assignment_lane_authority_projection(
    state: Mapping[str, Any], assignment_id: str
) -> dict[str, Any]:
    """Project all mutable authority belonging to one assignment lane."""

    stable_id = expect_stable_id(assignment_id, "assignment_id")
    lane = next(
        (
            item
            for item in expect_list(state.get("assignment_lanes"), "assignment_lanes")
            if item.get("assignment_id") == stable_id
        ),
        None,
    )
    assignment = next(
        (
            item
            for item in expect_list(state.get("assignment_locks"), "assignment_locks")
            if item.get("assignment_id") == stable_id
        ),
        None,
    )
    if lane is None or assignment is None:
        fail("lane authority references an unknown assignment", "assignment_id")
    lineage_id = assignment.get("attempt_lineage_id")

    def rows(name: str) -> list[dict[str, Any]]:
        result = []
        for item in expect_list(state.get(name, []), name):
            if item.get("assignment_id") == stable_id:
                result.append(item)
                continue
            before = item.get("before") if isinstance(item, dict) else None
            if isinstance(before, dict) and before.get("assignment_id") == stable_id:
                result.append(item)
                continue
            attestations = item.get("attestations") if isinstance(item, dict) else None
            if (
                isinstance(attestations, list)
                and attestations
                and isinstance(attestations[0], dict)
                and attestations[0].get("assignment_id") == stable_id
            ):
                result.append(item)
                continue
            if item.get("attempt_lineage_id") == lineage_id:
                result.append(item)
        return result

    return {
        "plan_digest": state.get("plan_digest"),
        "assignment_lock": assignment,
        "lane": lane,
        "claim_history": rows("claim_history"),
        "attempt_lineages": rows("attempt_lineages"),
        "browser_calls": rows("browser_calls"),
        "attachment_leases": rows("attachment_leases"),
        "browser_bindings": rows("browser_bindings"),
        "blockers": rows("blockers"),
    }


def assignment_lane_authority_digest(
    state: Mapping[str, Any], assignment_id: str
) -> str:
    return document_digest(assignment_lane_authority_projection(state, assignment_id))


def transition_assignment_to_lead_fallback(
    lane: Mapping[str, Any],
    revocation: Mapping[str, Any],
    *,
    transition_id: str,
) -> dict[str, Any]:
    """Fence one specialist lane after confirmed provider-side revocation."""

    current = validate_assignment_lane(dict(lane))
    if current["status"] != "active":
        fail("only an executing specialist lane may enter fallback", "assignment_lane.status")
    if current["execution_mode"] != "specialist-owned":
        fail("fallback requires specialist-owned execution", "assignment_lane.execution_mode")
    if current["open_call_id"] is not None:
        fail("fallback requires the interrupted call to be sealed first", "assignment_lane.open_call_id")
    if (
        revocation.get("kind") != "browser-binding-revocation"
        or revocation.get("status") != "revoked"
        or revocation.get("assignment_id") != current["assignment_id"]
        or revocation.get("binding_id") != current["binding_id"]
        or revocation.get("binding_generation") != current["binding_generation"]
    ):
        fail("Lead fallback requires the exact confirmed binding revocation", "revocation")
    updated = dict(current)
    updated.pop("content_digest", None)
    updated.update(
        {
            "revision": current["revision"] + 1,
            "status": "fallback-pending",
            "execution_mode": "lead-owned-degraded",
            "worker_ref_digest": None,
            "binding_id": None,
            "binding_generation": None,
            "recovery_attempts": 1,
            "last_transition_id": expect_stable_id(transition_id, "transition_id"),
        }
    )
    return validate_assignment_lane(seal_artifact(updated))
