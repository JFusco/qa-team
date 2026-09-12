"""Compile deterministic physical assignments from typed coverage intent."""
from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from typing import Any

from ..core import (
    ROUTINE_MODEL, ROUTINE_REASONING_EFFORT, build_assignment_identity,
    canonical_json, digest, expect_list, expect_object, fail,
)

from .dependencies import case_dependency_waves


def compile_plan_assignments(value: Any) -> dict[str, Any]:
    """Fill derived routing for intent-only plans; retain explicit historical inputs.

    Compatible cases use stable first-fit independent groups. Sorting is based
    on actual structured inputs, so permutation of coverage never changes IDs.
    """
    from .plan import project_knowledge_dependencies, validate_plan

    plan = deepcopy(expect_object(value, "plan-input"))
    if "agent_assignments" in plan:
        return validate_plan(plan)
    if plan.get("model_capability_blocks"):
        fail("model escalation requires its existing explicit assignments", "model_capability_blocks")
    rows = expect_list(plan.get("coverage"), "coverage", nonempty=True)
    cases = {row["case_id"]: row for row in rows}
    if len(cases) != len(rows):
        fail("coverage case IDs must be unique", "coverage")
    waves = case_dependency_waves(cases)
    buckets: dict[str, list[list[dict[str, Any]]]] = defaultdict(list)
    for case in sorted(rows, key=lambda item: item["case_id"]):
        key = canonical_json([case["owner"], case["variants"], waves[case["case_id"]]])
        groups = buckets[key]
        for group in groups:
            if all(
                other["case_id"] not in case.get("independent_from_case_ids", [])
                and case["case_id"] not in other.get("independent_from_case_ids", [])
                for other in group
            ):
                group.append(case)
                break
        else:
            groups.append([case])
    assignments = []
    for key in sorted(buckets):
        for group in buckets[key]:
            case_ids = [case["case_id"] for case in group]
            role = group[0]["owner"]
            assignments.append({
                "agent_id": digest("qa-agent", {"run_id": plan["run_id"], "role": role, "case_ids": case_ids}),
                "model": ROUTINE_MODEL,
                "reasoning_effort": ROUTINE_REASONING_EFFORT,
                "roles": [role], "case_ids": case_ids,
                "knowledge_depends_on_assignment_ids": [],
            })
    slots: dict[str, int] = defaultdict(int)
    for assignment in sorted(assignments, key=lambda item: item["agent_id"]):
        role = assignment["roles"][0]
        slots[role] += 1
        identity = build_assignment_identity(assignment["agent_id"], role, slots[role])
        assignment.update({key: identity[key] for key in ("title", "roster_slot", "task_label")})
    plan["coverage"] = sorted(rows, key=lambda item: item["case_id"])
    plan["agent_assignments"] = sorted(assignments, key=lambda item: item["agent_id"])
    plan["knowledge_policy"] = "explicit"
    return validate_plan(project_knowledge_dependencies(plan))
