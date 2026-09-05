"""QA run-plan contract validation."""
from __future__ import annotations

from typing import Any

from ..core import fail, has_secret, validate_top
from .intake import validate_plan_intake
from .agents import validate_agent_assignments, validate_model_capability_blocks
from .cases import validate_coverage, validate_workflows
from .contract import validate_contract

__all__ = ["validate_plan"]


def validate_plan(value: Any, path: str = "$") -> dict[str, Any]:
    """Validate the plan in contract, workflow, coverage, and routing order."""

    plan = validate_top(
        value,
        "plan",
        path,
        required={"contract", "workflows", "coverage", "agent_assignments"},
        optional={"model_capability_blocks"},
    )
    blocks = validate_model_capability_blocks(plan, path)
    contract = validate_contract(plan, blocks, path)
    workflows = validate_workflows(plan, contract["discovery_evidence_ids"], path)
    cases = validate_coverage(plan, contract, workflows, path)
    validate_agent_assignments(
        plan,
        cases,
        blocks,
        contract["referenced_blocks"],
        contract["critical_scope_ids"],
        path,
    )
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
