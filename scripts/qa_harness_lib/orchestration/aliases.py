"""Canonical executor-local browser alias binding."""
from __future__ import annotations

from typing import Any

from ..core import expect_object, expect_stable_id, fail, seal_artifact
from .contract import validate_orchestration_state
from .resources import validate_browser_identity_observation

__all__ = ["bind_browser_session_alias"]


def bind_browser_session_alias(state: dict[str, Any], observation: Any) -> dict[str, Any]:
    """Append one proven executor-local alias to a stable browser identity."""

    current = validate_orchestration_state(state, allow_open_final=True)
    source = expect_object(observation, "browser-alias-observation:$")
    assignment_id = expect_stable_id(
        source.get("assignment_id"), "browser-alias-observation:$.assignment_id"
    )
    assignment = next(
        (
            item
            for item in current["assignment_locks"]
            if item["assignment_id"] == assignment_id
        ),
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
    validated = validate_browser_identity_observation(
        source, resource, "browser-alias-observation:$"
    )
    agent_id = validated["agent_id"]
    if agent_id not in {assignment_id, current["lead_agent_id"]}:
        fail(
            "browser alias may be bound only for the assigned specialist or Lead",
            "browser-alias-observation:$.agent_id",
        )
    expected_role = "lead" if agent_id == current["lead_agent_id"] else assignment["role"]
    if validated["role"] != expected_role:
        fail(
            "browser alias actor role does not match its orchestration authority",
            "browser-alias-observation:$.role",
        )
    bootstrap = current.get("browser_bootstrap")
    lane = next(
        item
        for item in current["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    allocation = next(
        (
            item
            for item in ([] if bootstrap is None else bootstrap["allocations"])
            if item["specialist_agent_id"] == assignment_id
        ),
        None,
    )
    specialist_ready = allocation is not None and (
        allocation["outcome"] == "ready"
        and allocation["binding_status"] == "live"
    )
    specialist_forbidden = (
        lane["execution_mode"] == "lead-owned-degraded"
        or (
            lane["execution_mode"] == "unbound"
            and not specialist_ready
        )
    )
    if specialist_forbidden and agent_id != current["lead_agent_id"]:
        fail(
            "this assignment lane cannot bind a specialist browser session",
            "browser-alias-observation:$.agent_id",
        )
    existing = [
        item for item in resource["session_aliases"] if item["agent_id"] == agent_id
    ]
    if existing:
        if existing[0]["session_browser_id"] != validated["session_browser_id"]:
            fail(
                "an executor's session-local browser alias is immutable",
                "browser-alias-observation:$.session_browser_id",
            )
        return current
    resources = [
        {
            **item,
            "session_aliases": [dict(alias) for alias in item["session_aliases"]],
        }
        for item in current["browser_resources"]
    ]
    resources[resource_index]["session_aliases"].append(
        {"agent_id": agent_id, "session_browser_id": validated["session_browser_id"]}
    )
    updated = {**current, "browser_resources": resources}
    updated.pop("content_digest", None)
    updated["generation"] = current["generation"] + 1
    return validate_orchestration_state(seal_artifact(updated), allow_open_final=True)
