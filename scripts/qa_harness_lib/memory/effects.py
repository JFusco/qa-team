"""Canonical structural effects for specialist memory bindings."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..core import (
    canonical_json,
    digest,
    document_digest,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_object,
    expect_stable_id,
    fail,
)
from .records import validate_memory_record
from .security import timestamp_value

__all__ = [
    "derive_memory_effects",
    "MEMORY_EFFECT_FIELDS",
    "memory_effect_for_binding",
    "validate_memory_effect",
]


EFFECT_KINDS = {"exact-workflow", "none"}
PLANNED_IMPACTS = {"focused-retest", "none"}
MEMORY_EFFECT_FIELDS = (
    "effect_id",
    "assignment_id",
    "case_id",
    "memory_id",
    "record_digest",
    "effect_kind",
    "planned_impact",
    "target_action_ids",
    "target_checkpoint_ids",
    "plan_digest",
)


def _record_payload(record: Mapping[str, Any]) -> dict[str, Any]:
    if "aggregate_payload" in record:
        return dict(record["aggregate_payload"])
    observation = max(
        record["observations"],
        key=lambda item: (
            timestamp_value(item["observed_at"]),
            item["observation_id"],
        ),
    )
    return dict(observation["payload"])


def _assignment_for_case(
    plan: Mapping[str, Any], case_id: str
) -> dict[str, Any]:
    matches = [
        assignment
        for assignment in plan["agent_assignments"]
        if case_id in assignment["case_ids"]
    ]
    if len(matches) != 1:
        fail(
            "memory effect case must resolve to one specialist assignment",
            "memory-effect.case_id",
            details={"case_id": case_id, "assignment_count": len(matches)},
        )
    return matches[0]


def _execution_queue(
    plan: Mapping[str, Any], assignment: Mapping[str, Any], case_id: str
) -> dict[str, Any] | None:
    from ..planning.execution import build_assignment_execution_queue

    intake = plan["contract"]["intake"]
    open_ids = {
        item["question_id"]
        for item in intake["questions"]
        if item["status"] == "open"
    }
    blocking_by_case: dict[str, set[str]] = {}
    blocking_by_role: dict[str, set[str]] = {}
    blocking_by_scope: dict[str, set[str]] = {}
    for question in intake["questions"]:
        if question["question_id"] not in open_ids:
            continue
        for blocked_case_id in question["gates"]["case_ids"]:
            blocking_by_case.setdefault(blocked_case_id, set()).add(
                question["question_id"]
            )
        for role in question["gates"]["roles"]:
            blocking_by_role.setdefault(role, set()).add(question["question_id"])
    for block in intake["blocked_work"]:
        question_ids = set(block["question_ids"]) & open_ids
        for blocked_case_id in block["case_ids"]:
            blocking_by_case.setdefault(blocked_case_id, set()).update(question_ids)
        for role in block["role_ids"]:
            blocking_by_role.setdefault(role, set()).update(question_ids)
        if not block["role_ids"] and not block["case_ids"]:
            for scope_id in block["scope_ids"]:
                blocking_by_scope.setdefault(scope_id, set()).update(question_ids)
    coverage = {item["case_id"]: item for item in plan["coverage"]}
    executable = [
        assigned_case_id
        for assigned_case_id in sorted(assignment["case_ids"])
        if not (
            blocking_by_case.get(assigned_case_id, set())
            | blocking_by_role.get(coverage[assigned_case_id]["owner"], set())
            | blocking_by_scope.get(coverage[assigned_case_id]["scope_id"], set())
        )
    ]
    if len(executable) != len(assignment["case_ids"]) and "escalation_of" in assignment:
        executable = []
    if case_id not in executable:
        return None
    return build_assignment_execution_queue(
        plan, assignment["agent_id"], executable
    )


def memory_effect_for_binding(
    plan: Mapping[str, Any],
    case_id: str,
    record: Mapping[str, Any],
    *,
    execution_queue: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Derive the only currently supported specialist plan effect.

    Delivery alone never proves influence.  A workflow record qualifies only
    when its complete typed workflow is byte-equivalent to the final plan and
    the packet contains exact executable actions for the bound case.
    """

    record_value = validate_memory_record(dict(record), "memory-effect.record")
    case_matches = [item for item in plan["coverage"] if item["case_id"] == case_id]
    if len(case_matches) != 1:
        fail("memory effect case is not uniquely planned", "memory-effect.case_id")
    case = case_matches[0]
    workflow_matches = [
        item
        for item in plan["workflows"]
        if item["workflow_id"] == case["workflow_id"]
    ]
    if len(workflow_matches) != 1:
        fail(
            "memory effect workflow is not uniquely planned",
            "memory-effect.case_id",
        )
    assignment = _assignment_for_case(plan, case_id)
    queue = (
        dict(execution_queue)
        if execution_queue is not None
        else _execution_queue(plan, assignment, case_id)
    )
    if queue is not None:
        if queue["assignment_id"] != assignment["agent_id"]:
            fail(
                "memory effect queue belongs to a different assignment",
                "memory-effect.assignment_id",
            )
        if case_id not in queue["case_ids"]:
            fail(
                "memory effect queue does not carry the bound case",
                "memory-effect.case_id",
            )
    actions = [] if queue is None else [
        action
        for action in queue["actions"]
        if action["case_id"] == case_id
        and action["checkpoint_id"] != "accessibility-readiness"
    ]
    payload = _record_payload(record_value)
    exact_workflow = (
        record_value["memory_kind"] == "workflow"
        and canonical_json(payload.get("workflow"))
        == canonical_json(workflow_matches[0])
        and bool(actions)
    )
    core = {
        "assignment_id": assignment["agent_id"],
        "case_id": case_id,
        "memory_id": record_value["memory_id"],
        "record_digest": record_value["content_digest"],
        "effect_kind": "exact-workflow" if exact_workflow else "none",
        "planned_impact": "focused-retest" if exact_workflow else "none",
        "target_action_ids": (
            sorted(action["action_id"] for action in actions)
            if exact_workflow
            else []
        ),
        "target_checkpoint_ids": (
            sorted({action["checkpoint_id"] for action in actions})
            if exact_workflow
            else []
        ),
        "plan_digest": document_digest(dict(plan)),
    }
    return validate_memory_effect(
        {"effect_id": digest("qame", core), **core}, "memory-effect:$"
    )


def validate_memory_effect(
    value: Any, path: str = "memory-effect:$"
) -> dict[str, Any]:
    effect = expect_object(value, path)
    expect_keys(
        effect,
        path,
        required={
            "effect_id",
            "assignment_id",
            "case_id",
            "memory_id",
            "record_digest",
            "effect_kind",
            "planned_impact",
            "target_action_ids",
            "target_checkpoint_ids",
            "plan_digest",
        },
    )
    for field in ("effect_id", "assignment_id", "case_id", "memory_id"):
        expect_stable_id(effect[field], f"{path}.{field}")
    for field in ("record_digest", "plan_digest"):
        expect_digest(effect[field], f"{path}.{field}")
    kind = expect_enum(effect["effect_kind"], f"{path}.effect_kind", EFFECT_KINDS)
    impact = expect_enum(
        effect["planned_impact"], f"{path}.planned_impact", PLANNED_IMPACTS
    )
    action_ids = expect_id_list(
        effect["target_action_ids"], f"{path}.target_action_ids"
    )
    checkpoint_ids = expect_id_list(
        effect["target_checkpoint_ids"], f"{path}.target_checkpoint_ids"
    )
    if action_ids != sorted(set(action_ids)):
        fail("memory effect action IDs must be unique and sorted", f"{path}.target_action_ids")
    if checkpoint_ids != sorted(set(checkpoint_ids)):
        fail(
            "memory effect checkpoint IDs must be unique and sorted",
            f"{path}.target_checkpoint_ids",
        )
    if kind == "exact-workflow":
        if impact != "focused-retest" or not action_ids or not checkpoint_ids:
            fail(
                "exact workflow effect requires focused-retest action and checkpoint targets",
                path,
            )
    elif impact != "none" or action_ids or checkpoint_ids:
        fail("effect-free memory binding cannot claim targets or impact", path)
    core = {key: value for key, value in effect.items() if key != "effect_id"}
    if effect["effect_id"] != digest("qame", core):
        fail("memory effect ID is not derived from its exact targets", f"{path}.effect_id")
    return effect


def derive_memory_effects(
    plan: Mapping[str, Any], selection: Mapping[str, Any]
) -> list[dict[str, Any]]:
    effects = [
        memory_effect_for_binding(plan, row["case_id"], match["record"])
        for row in selection["selections"]
        for match in row["memories"]
    ]
    effects.sort(
        key=lambda item: (
            item["assignment_id"],
            item["case_id"],
            item["memory_id"],
        )
    )
    if len({item["effect_id"] for item in effects}) != len(effects):
        fail("memory plan effects must be unique", "memory-plan-impact.effects")
    return effects
