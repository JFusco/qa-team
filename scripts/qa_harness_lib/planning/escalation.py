"""Deterministic delegated-runtime Luna rejection to Sol escalation."""
from __future__ import annotations

from typing import Any

from ..core import (
    ESCALATION_MODEL,
    ESCALATION_REASONING_EFFORT,
    RFC3339_RE,
    ROUTINE_MODEL,
    ROUTINE_REASONING_EFFORT,
    expect_bool,
    expect_enum,
    expect_keys,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    has_secret,
)
from .plan import project_knowledge_dependencies, validate_plan

__all__ = ["escalate_delegated_model_rejection"]


def escalate_delegated_model_rejection(
    plan: dict[str, Any], event: Any
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Bind genuine pre-execution Luna rejection evidence to one Sol retry.

    The transition is intentionally atomic: the returned plan contains both the
    capability block and its exactly-one Sol escalation, so no orphaned block
    can be mistaken for authority. UI picker visibility is retained only as
    diagnostic context and never influences the routing decision.
    """

    current = validate_plan(plan, "plan:$")
    source = expect_object(event, "model-rejection:$")
    expect_keys(
        source,
        "model-rejection:$",
        required={
            "block_id",
            "blocked_agent_id",
            "escalation_agent_id",
            "execution_surface",
            "error_category",
            "runtime_error_code",
            "delegation_attempt_id",
            "failure_phase",
            "observed_at",
            "runtime_evidence",
            "ui_model_picker_visible",
            "authorization_source",
            "authorization_observed_at",
            "authorization_evidence",
        },
    )
    block_id = expect_stable_id(source["block_id"], "model-rejection:$.block_id")
    blocked_agent_id = expect_stable_id(
        source["blocked_agent_id"], "model-rejection:$.blocked_agent_id"
    )
    escalation_agent_id = expect_stable_id(
        source["escalation_agent_id"], "model-rejection:$.escalation_agent_id"
    )
    if escalation_agent_id == blocked_agent_id:
        fail("the Sol retry must use a new agent identity", "model-rejection:$.escalation_agent_id")
    if source["execution_surface"] != "delegated-agent":
        fail(
            "only delegated-agent runtime rejection is model-capability evidence",
            "model-rejection:$.execution_surface",
        )
    expect_enum(
        source["error_category"],
        "model-rejection:$.error_category",
        {"model-not-supported", "model-unavailable"},
    )
    expect_enum(
        source["runtime_error_code"],
        "model-rejection:$.runtime_error_code",
        {"invalid_request_error", "model_not_supported", "model_unavailable"},
    )
    expect_stable_id(
        source["delegation_attempt_id"],
        "model-rejection:$.delegation_attempt_id",
    )
    if source["failure_phase"] != "before-execution":
        fail(
            "the Luna rejection must occur before browser execution",
            "model-rejection:$.failure_phase",
        )
    for field in ("observed_at", "authorization_observed_at"):
        value = expect_string(source[field], f"model-rejection:$.{field}")
        if not RFC3339_RE.fullmatch(value):
            fail("expected an RFC 3339 timestamp", f"model-rejection:$.{field}")
    evidence = expect_string(source["runtime_evidence"], "model-rejection:$.runtime_evidence")
    expect_bool(source["ui_model_picker_visible"], "model-rejection:$.ui_model_picker_visible")
    if source["authorization_source"] not in {"user-instruction", "lead-policy"}:
        fail(
            "Sol escalation requires explicit user or scoped Lead policy authority",
            "model-rejection:$.authorization_source",
        )
    expect_string(source["authorization_evidence"], "model-rejection:$.authorization_evidence")
    if has_secret(source):
        fail("model rejection evidence contains a secret-like value", "model-rejection:$")

    matches = [
        (index, assignment)
        for index, assignment in enumerate(current["agent_assignments"])
        if assignment["agent_id"] == blocked_agent_id
    ]
    if len(matches) != 1:
        fail(
            "blocked_agent_id must resolve to one planned assignment",
            "model-rejection:$.blocked_agent_id",
        )
    assignment_index, assignment = matches[0]
    if (
        assignment["model"] != ROUTINE_MODEL
        or assignment["reasoning_effort"] != ROUTINE_REASONING_EFFORT
        or "escalation_of" in assignment
    ):
        fail(
            "only an un-escalated Luna/high assignment may record this transition",
            "model-rejection:$.blocked_agent_id",
        )
    if any(item["agent_id"] == escalation_agent_id for item in current["agent_assignments"]):
        fail("escalation_agent_id is already in use", "model-rejection:$.escalation_agent_id")
    if any(item["agent_id"] == escalation_agent_id for item in current.get("model_capability_blocks", [])):
        fail("cannot reuse a rejected executor identity", "model-rejection:$.escalation_agent_id")
    if any(item["block_id"] == block_id for item in current.get("model_capability_blocks", [])):
        fail("model capability block already exists", "model-rejection:$.block_id")

    block = {
        "block_id": block_id,
        "agent_id": blocked_agent_id,
        "model": ROUTINE_MODEL,
        "reasoning_effort": ROUTINE_REASONING_EFFORT,
        "roles": list(assignment["roles"]),
        "case_ids": list(assignment["case_ids"]),
        "observed_at": source["observed_at"],
        "reason": evidence,
        "execution_surface": source["execution_surface"],
        "error_category": source["error_category"],
        "runtime_error_code": source["runtime_error_code"],
        "delegation_attempt_id": source["delegation_attempt_id"],
        "failure_phase": source["failure_phase"],
        "runtime_evidence": evidence,
        "ui_model_picker_visible": source["ui_model_picker_visible"],
        "escalation_authorization": {
            "source": source["authorization_source"],
            "observed_at": source["authorization_observed_at"],
            "evidence": source["authorization_evidence"],
        },
    }
    updated = {**current}
    updated.pop("content_digest", None)
    updated["model_capability_blocks"] = [
        *current.get("model_capability_blocks", []),
        block,
    ]
    updated_assignments = [dict(item) for item in current["agent_assignments"]]
    updated_assignments[assignment_index].update(
        {
            "agent_id": escalation_agent_id,
            "model": ESCALATION_MODEL,
            "reasoning_effort": ESCALATION_REASONING_EFFORT,
            "escalation_of": block_id,
        }
    )
    updated["agent_assignments"] = updated_assignments
    updated = project_knowledge_dependencies(updated, "plan:$")
    return validate_plan(updated, "plan:$"), block
