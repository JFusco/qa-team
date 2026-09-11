"""Global-CAS scheduling for deterministic, conflict-free assignment lanes."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..core import expect_int, expect_list, expect_object, expect_stable_id, fail
from .lanes import reserve_conflict_free_ready_lanes

__all__ = [
    "derive_assignment_execution_modes",
    "derive_specialist_capacity",
    "schedule_ready_assignments",
]


def _allocation_map(state: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    bootstrap = expect_object(state.get("browser_bootstrap"), "browser_bootstrap")
    allocations = expect_list(bootstrap.get("allocations"), "browser_bootstrap.allocations")
    result: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(allocations):
        allocation = expect_object(raw, f"browser_bootstrap.allocations[{index}]")
        assignment_id = expect_stable_id(
            allocation.get("specialist_agent_id"),
            f"browser_bootstrap.allocations[{index}].specialist_agent_id",
        )
        if assignment_id in result:
            fail(
                "browser bootstrap contains duplicate assignment allocations",
                "browser_bootstrap.allocations",
                details=assignment_id,
            )
        result[assignment_id] = allocation
    return result


def derive_assignment_execution_modes(
    state: Mapping[str, Any],
) -> dict[str, str]:
    """Derive a mode independently for every pending assignment.

    A retained bootstrap allocation is evidence that a specialist lane was
    successfully opened.  It is not a run-wide switch: an unusable or absent
    allocation degrades only that assignment.  ``off`` is the sealed rollback
    path and routes every new lane through the single-capacity Lead executor.
    """

    parallel = state.get("parallel_browser_execution")
    if parallel not in {"auto", "off"}:
        fail(
            "parallel_browser_execution must be auto or off",
            "parallel_browser_execution",
        )
    allocations = _allocation_map(state)
    modes: dict[str, str] = {}
    for raw in expect_list(state.get("assignment_locks"), "assignment_locks"):
        assignment = expect_object(raw, "assignment_locks[]")
        assignment_id = expect_stable_id(
            assignment.get("assignment_id"), "assignment_locks[].assignment_id"
        )
        allocation = allocations.get(assignment_id)
        specialist_ready = allocation is not None and (
            allocation.get("outcome") == "ready"
            and allocation.get("binding_status") == "live"
        )
        modes[assignment_id] = (
            "specialist-owned"
            if parallel == "auto" and specialist_ready
            else "lead-owned-degraded"
        )
    return modes


def derive_specialist_capacity(state: Mapping[str, Any]) -> int:
    """Return the sealed effective specialist capacity for this bootstrap.

    The current v11 bootstrap allocates at most one durable binding per
    specialist and one resource per allocation.  The count of independently
    usable allocations is therefore its advertised effective capacity.  A
    future adapter may narrow this with ``max_concurrent_bindings`` in the
    sealed coordination observation.
    """

    if state.get("parallel_browser_execution") == "off":
        return 0
    bootstrap = expect_object(state.get("browser_bootstrap"), "browser_bootstrap")
    coordination = expect_object(
        bootstrap.get("coordination"), "browser_bootstrap.coordination"
    )
    allocations = _allocation_map(state)
    allocated_capacity = sum(
        allocation.get("outcome") == "ready"
        and allocation.get("binding_status") == "live"
        for allocation in allocations.values()
    )
    advertised = coordination.get("max_concurrent_bindings")
    if advertised is None:
        return allocated_capacity
    return min(
        allocated_capacity,
        expect_int(
            advertised,
            "browser_bootstrap.coordination.max_concurrent_bindings",
            minimum=0,
        ),
    )


def schedule_ready_assignments(
    state: Mapping[str, Any],
    *,
    specialist_capacity: int | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Reserve one deterministic maximal independent set in a snapshot copy.

    The caller must commit the returned snapshot with a global state-digest
    compare-and-swap.  No mutation is produced when nothing is currently
    schedulable.
    """

    current = dict(state)
    capacity = (
        derive_specialist_capacity(current)
        if specialist_capacity is None
        else expect_int(specialist_capacity, "specialist_capacity", minimum=0)
    )
    modes = derive_assignment_execution_modes(current)
    lanes, selected = reserve_conflict_free_ready_lanes(
        current.get("assignment_locks"),
        current.get("browser_resources"),
        current.get("assignment_lanes"),
        execution_modes=modes,
        specialist_capacity=capacity,
        lead_capacity=1,
    )
    if not selected:
        return current, []
    generation = expect_int(current.get("generation"), "generation", minimum=0)
    updated = dict(current)
    updated.pop("content_digest", None)
    updated["assignment_lanes"] = lanes
    updated["generation"] = generation + 1
    return updated, selected
