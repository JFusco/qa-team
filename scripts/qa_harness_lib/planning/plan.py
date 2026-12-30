"""QA run-plan contract validation."""
from __future__ import annotations

import copy
from typing import Any, Mapping

from ..core import (
    RISK_VALUES,
    expect_enum,
    expect_id_list,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    has_secret,
    validate_top,
)
from .intake import validate_plan_intake
from .agents import validate_agent_assignments, validate_model_capability_blocks
from .assertions import check_urls
from .cases import validate_coverage, validate_workflows
from .contract import validate_contract

__all__ = [
    "derive_knowledge_dependencies",
    "knowledge_assignment_waves",
    "project_knowledge_dependencies",
    "validate_plan",
]


_KNOWLEDGE_RISK_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def derive_knowledge_dependencies(
    value: Mapping[str, Any], path: str = "$",
) -> dict[str, list[str]]:
    """Derive exact risk-ordered peer-learning edges from cases and scopes."""

    plan = expect_object(dict(value), path)
    coverage = expect_list(plan.get("coverage"), f"{path}.coverage", nonempty=True)
    cases: dict[str, tuple[str, int]] = {}
    for index, raw_case in enumerate(coverage):
        case_path = f"{path}.coverage[{index}]"
        case = expect_object(raw_case, case_path)
        case_id = expect_stable_id(case.get("case_id"), f"{case_path}.case_id")
        if case_id in cases:
            fail("duplicate case_id", f"{case_path}.case_id")
        scope_id = expect_stable_id(case.get("scope_id"), f"{case_path}.scope_id")
        risk = expect_enum(case.get("risk"), f"{case_path}.risk", RISK_VALUES)
        cases[case_id] = (scope_id, _KNOWLEDGE_RISK_RANK[risk])

    assignments = expect_list(
        plan.get("agent_assignments"), f"{path}.agent_assignments", nonempty=True
    )
    assignment_facts: dict[str, tuple[int, set[str]]] = {}
    for index, raw_assignment in enumerate(assignments):
        assignment_path = f"{path}.agent_assignments[{index}]"
        assignment = expect_object(raw_assignment, assignment_path)
        assignment_id = expect_stable_id(
            assignment.get("agent_id"), f"{assignment_path}.agent_id"
        )
        if assignment_id in assignment_facts:
            fail("duplicate agent_id", f"{assignment_path}.agent_id")
        case_ids = expect_id_list(
            assignment.get("case_ids"), f"{assignment_path}.case_ids", nonempty=True
        )
        unknown = sorted(set(case_ids) - set(cases))
        if unknown:
            fail(
                "agent assignment references unknown cases",
                f"{assignment_path}.case_ids",
                details=unknown,
            )
        assignment_facts[assignment_id] = (
            max(cases[case_id][1] for case_id in case_ids),
            {cases[case_id][0] for case_id in case_ids},
        )

    if plan.get("knowledge_policy") == "explicit":
        from .dependencies import case_dependency_waves
        by_case = {row["case_id"]: row for row in coverage}
        case_dependency_waves(by_case)
        owner = {case_id: row["agent_id"] for row in assignments for case_id in row["case_ids"]}
        return {
            row["agent_id"]: sorted({
                owner[source]
                for case_id in row["case_ids"]
                for source in by_case[case_id].get("depends_on_case_ids", [])
                if owner[source] != row["agent_id"]
            })
            for row in assignments
        }
    dependencies: dict[str, list[str]] = {}
    for target_id in sorted(assignment_facts):
        target_risk, target_scopes = assignment_facts[target_id]
        dependencies[target_id] = sorted(
            source_id
            for source_id, (source_risk, source_scopes) in assignment_facts.items()
            if source_id != target_id
            and source_risk > target_risk
            and bool(source_scopes & target_scopes)
        )
    return dependencies


def project_knowledge_dependencies(
    value: Mapping[str, Any], path: str = "$",
) -> dict[str, Any]:
    """Return a plan copy with caller-authored knowledge edges overwritten."""

    plan = copy.deepcopy(expect_object(dict(value), path))
    dependencies = derive_knowledge_dependencies(plan, path)
    for assignment in plan["agent_assignments"]:
        assignment["knowledge_depends_on_assignment_ids"] = dependencies[
            assignment["agent_id"]
        ]
    return plan


def _validate_knowledge_dependencies(
    plan: dict[str, Any], assignments: list[Any], path: str
) -> dict[str, list[str]]:
    expected = derive_knowledge_dependencies(plan, path)
    for index, raw_assignment in enumerate(assignments):
        assignment_path = f"{path}.agent_assignments[{index}]"
        assignment = expect_object(raw_assignment, assignment_path)
        assignment_id = expect_stable_id(
            assignment.get("agent_id"), f"{assignment_path}.agent_id"
        )
        received = expect_id_list(
            assignment.get("knowledge_depends_on_assignment_ids"),
            f"{assignment_path}.knowledge_depends_on_assignment_ids",
        )
        if received != expected[assignment_id]:
            fail(
                "knowledge dependencies must exactly match the risk-and-scope projection",
                f"{assignment_path}.knowledge_depends_on_assignment_ids",
                details={"expected": expected[assignment_id], "received": received},
            )
    return expected


def knowledge_assignment_waves(
    value: Mapping[str, Any], path: str = "$",
) -> dict[str, int]:
    """Derive deterministic peer-learning waves from the plan-only dependency DAG."""

    plan = expect_object(dict(value), path)
    assignments = expect_list(
        plan.get("agent_assignments"), f"{path}.agent_assignments", nonempty=True
    )
    _validate_knowledge_dependencies(plan, assignments, path)
    dependencies: dict[str, list[str]] = {}
    assignment_paths: dict[str, str] = {}
    for index, raw_assignment in enumerate(assignments):
        assignment_path = f"{path}.agent_assignments[{index}]"
        assignment = expect_object(raw_assignment, assignment_path)
        assignment_id = expect_stable_id(
            assignment.get("agent_id"), f"{assignment_path}.agent_id"
        )
        if assignment_id in dependencies:
            fail("duplicate agent_id", f"{assignment_path}.agent_id")
        dependency_ids = expect_id_list(
            assignment.get("knowledge_depends_on_assignment_ids"),
            f"{assignment_path}.knowledge_depends_on_assignment_ids",
        )
        if dependency_ids != sorted(dependency_ids):
            fail(
                "knowledge dependencies must be sorted deterministically",
                f"{assignment_path}.knowledge_depends_on_assignment_ids",
            )
        dependencies[assignment_id] = dependency_ids
        assignment_paths[assignment_id] = assignment_path

    known_assignment_ids = set(dependencies)
    for assignment_id, dependency_ids in dependencies.items():
        dependency_path = (
            f"{assignment_paths[assignment_id]}.knowledge_depends_on_assignment_ids"
        )
        if assignment_id in dependency_ids:
            fail("an assignment cannot depend on its own knowledge", dependency_path)
        unknown = sorted(set(dependency_ids) - known_assignment_ids)
        if unknown:
            fail(
                "knowledge dependency references an unknown assignment",
                dependency_path,
                details=unknown,
            )

    visiting: list[str] = []
    resolved: dict[str, int] = {}

    def resolve(assignment_id: str) -> int:
        if assignment_id in resolved:
            return resolved[assignment_id]
        if assignment_id in visiting:
            cycle_start = visiting.index(assignment_id)
            fail(
                "knowledge dependencies must be acyclic",
                f"{assignment_paths[assignment_id]}.knowledge_depends_on_assignment_ids",
                details=visiting[cycle_start:] + [assignment_id],
            )
        visiting.append(assignment_id)
        dependency_waves = [resolve(item) for item in dependencies[assignment_id]]
        visiting.pop()
        resolved[assignment_id] = (
            max(dependency_waves) + 1 if dependency_waves else 0
        )
        return resolved[assignment_id]

    for assignment_id in sorted(dependencies):
        resolve(assignment_id)
    return {assignment_id: resolved[assignment_id] for assignment_id in sorted(resolved)}


def validate_plan(value: Any, path: str = "$") -> dict[str, Any]:
    """Validate the plan in contract, workflow, coverage, and routing order."""

    plan = validate_top(
        value,
        "plan",
        path,
        required={"contract", "workflows", "coverage", "agent_assignments"},
        optional={"model_capability_blocks", "knowledge_policy", "referral_policy", "referral_context"},
    )
    if "referral_context" in plan:
        from .referral_contract import validate_referral_context
        validate_referral_context(plan["referral_context"], f"{path}.referral_context")
    if "knowledge_policy" in plan:
        expect_enum(plan["knowledge_policy"], f"{path}.knowledge_policy", {"explicit", "risk-ordered"})
    if "referral_policy" in plan:
        from ..core import expect_int, expect_keys
        policy = expect_object(plan["referral_policy"], "referral_policy")
        expect_keys(policy, "referral_policy", required={"max_children", "max_depth"})
        for field, ceiling in (("max_children", 16), ("max_depth", 4)):
            if expect_int(policy[field], f"referral_policy.{field}", minimum=0) > ceiling:
                fail("referral policy exceeds its bounded ceiling", f"referral_policy.{field}")
    blocks = validate_model_capability_blocks(plan, path)
    contract = validate_contract(plan, blocks, path)
    workflows = validate_workflows(plan, contract["discovery_evidence_ids"], path)
    check_urls(workflows.values(), plan["contract"]["target"])
    cases = validate_coverage(plan, contract, workflows, path)
    validate_agent_assignments(
        plan,
        cases,
        blocks,
        contract["referenced_blocks"],
        contract["critical_scope_ids"],
        path,
    )
    knowledge_assignment_waves(plan, path)
    validate_plan_intake(
        contract["contract"]["intake"],
        run_id=plan["run_id"],
        objective=contract["contract"]["objective"],
        target=contract["target"],
        browser_profile_ids=contract["profile_ids"],
        persona_ids=contract["persona_ids"],
        safety=contract["safety"],
        discovery=contract["discovery"],
        ticketing=contract["ticketing"],
        scope_ids=contract["scope_ids"],
        workflow_ids=set(workflows),
        coverage=cases["coverage"],
        path=f"{path}.contract.intake",
    )
    if has_secret(plan):
        fail("plan contains a secret-like value; redact it before validation", path)
    return plan
