"""Workflow graph and coverage-row validation for run plans."""
from __future__ import annotations

from typing import Any

from ..cms.contract import validate_cms_case
from ..core import (
    REQUIRED_EVIDENCE_VALUES,
    RISK_VALUES,
    SPECIALIST_ROLE_VALUES,
    STANDARD_VARIANT_KEYS,
    expect_bool,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    validate_expectation_source,
)
from .execution import validate_step_execution


def validate_workflows(
    plan: dict[str, Any], discovery_evidence_ids: set[str], path: str
) -> dict[str, dict[str, Any]]:
    workflows = expect_list(plan["workflows"], f"{path}.workflows", nonempty=True)
    workflow_by_id: dict[str, dict[str, Any]] = {}
    for workflow_index, raw_workflow in enumerate(workflows):
        workflow_path = f"{path}.workflows[{workflow_index}]"
        workflow = expect_object(raw_workflow, workflow_path)
        expect_keys(
            workflow,
            workflow_path,
            required={
                "workflow_id",
                "title",
                "prerequisites",
                "entry_step_ids",
                "terminal_step_ids",
                "steps",
                "transitions",
            },
        )
        workflow_id = expect_stable_id(workflow["workflow_id"], f"{workflow_path}.workflow_id")
        if workflow_id in workflow_by_id:
            fail("duplicate workflow_id", f"{workflow_path}.workflow_id")
        workflow_by_id[workflow_id] = workflow
        expect_string(workflow["title"], f"{workflow_path}.title")
        _validate_prerequisites(workflow, workflow_path, discovery_evidence_ids)
        steps = _validate_steps(workflow, workflow_path, discovery_evidence_ids)
        _validate_transitions(workflow, workflow_path, steps, discovery_evidence_ids)
    return workflow_by_id


def _validate_prerequisites(
    workflow: dict[str, Any], path: str, evidence_ids: set[str]
) -> None:
    seen: set[str] = set()
    prerequisites = expect_list(workflow["prerequisites"], f"{path}.prerequisites")
    for index, raw_prerequisite in enumerate(prerequisites):
        item_path = f"{path}.prerequisites[{index}]"
        item = expect_object(raw_prerequisite, item_path)
        expect_keys(item, item_path, required={"prerequisite_id", "statement", "source"})
        prerequisite_id = expect_stable_id(item["prerequisite_id"], f"{item_path}.prerequisite_id")
        if prerequisite_id in seen:
            fail("duplicate prerequisite_id", f"{item_path}.prerequisite_id")
        seen.add(prerequisite_id)
        expect_string(item["statement"], f"{item_path}.statement")
        validate_expectation_source(item["source"], f"{item_path}.source", evidence_ids)


def _validate_steps(
    workflow: dict[str, Any], path: str, evidence_ids: set[str]
) -> dict[str, dict[str, Any]]:
    steps = expect_list(workflow["steps"], f"{path}.steps", nonempty=True)
    step_by_id: dict[str, dict[str, Any]] = {}
    for index, raw_step in enumerate(steps):
        item_path = f"{path}.steps[{index}]"
        item = expect_object(raw_step, item_path)
        expect_keys(
            item,
            item_path,
            required={"step_id", "action", "expected_state", "execution", "source"},
        )
        step_id = expect_stable_id(item["step_id"], f"{item_path}.step_id")
        if step_id in step_by_id:
            fail("duplicate step_id", f"{item_path}.step_id")
        step_by_id[step_id] = item
        expect_string(item["action"], f"{item_path}.action")
        expect_string(item["expected_state"], f"{item_path}.expected_state")
        validate_step_execution(item["execution"], f"{item_path}.execution")
        validate_expectation_source(item["source"], f"{item_path}.source", evidence_ids)
    return step_by_id


def _validate_transitions(
    workflow: dict[str, Any],
    path: str,
    steps: dict[str, dict[str, Any]],
    evidence_ids: set[str],
) -> None:
    entry_ids = expect_id_list(workflow["entry_step_ids"], f"{path}.entry_step_ids", nonempty=True)
    terminal_ids = expect_id_list(
        workflow["terminal_step_ids"], f"{path}.terminal_step_ids", nonempty=True
    )
    for field, values in (("entry_step_ids", entry_ids), ("terminal_step_ids", terminal_ids)):
        unknown = sorted(set(values) - set(steps))
        if unknown:
            fail("unknown workflow step", f"{path}.{field}", details=unknown)
    transition_ids: set[str] = set()
    outgoing_terminal_steps: set[str] = set()
    for index, raw_transition in enumerate(expect_list(workflow["transitions"], f"{path}.transitions")):
        item_path = f"{path}.transitions[{index}]"
        item = expect_object(raw_transition, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "transition_id",
                "from_step_id",
                "to_step_id",
                "condition",
                "unmet_behavior",
                "source",
            },
        )
        transition_id = expect_stable_id(item["transition_id"], f"{item_path}.transition_id")
        if transition_id in transition_ids:
            fail("duplicate transition_id", f"{item_path}.transition_id")
        transition_ids.add(transition_id)
        from_id = expect_stable_id(item["from_step_id"], f"{item_path}.from_step_id")
        to_id = expect_stable_id(item["to_step_id"], f"{item_path}.to_step_id")
        for field, step_id in (("from_step_id", from_id), ("to_step_id", to_id)):
            if step_id not in steps:
                fail("unknown workflow step", f"{item_path}.{field}", details={"step_id": step_id})
        if from_id in terminal_ids:
            outgoing_terminal_steps.add(from_id)
        expect_string(item["condition"], f"{item_path}.condition")
        expect_string(item["unmet_behavior"], f"{item_path}.unmet_behavior")
        validate_expectation_source(item["source"], f"{item_path}.source", evidence_ids)
    if outgoing_terminal_steps:
        fail(
            "terminal workflow steps cannot have outgoing transitions",
            f"{path}.transitions",
            details=sorted(outgoing_terminal_steps),
        )


def _validate_checkpoints(item: dict[str, Any], workflow: dict[str, Any], path: str) -> None:
    workflow_steps = {step["step_id"]: step for step in workflow["steps"]}
    transitions = {item["transition_id"]: item for item in workflow["transitions"]}
    checkpoints = expect_list(item["checkpoints"], f"{path}.checkpoints", nonempty=True)
    checkpoint_ids: set[str] = set()
    previous_step_id: str | None = None
    for index, raw_checkpoint in enumerate(checkpoints):
        checkpoint_path = f"{path}.checkpoints[{index}]"
        checkpoint = expect_object(raw_checkpoint, checkpoint_path)
        expect_keys(
            checkpoint,
            checkpoint_path,
            required={"checkpoint_id", "workflow_step_id"},
            optional={"via_transition_id"},
        )
        checkpoint_id = expect_stable_id(
            checkpoint["checkpoint_id"], f"{checkpoint_path}.checkpoint_id"
        )
        if checkpoint_id in checkpoint_ids:
            fail("duplicate checkpoint_id", f"{checkpoint_path}.checkpoint_id")
        checkpoint_ids.add(checkpoint_id)
        step_id = expect_stable_id(
            checkpoint["workflow_step_id"], f"{checkpoint_path}.workflow_step_id"
        )
        if step_id not in workflow_steps:
            fail("unknown workflow step", f"{checkpoint_path}.workflow_step_id")
        if index == 0:
            if "via_transition_id" in checkpoint:
                fail("the first checkpoint cannot use a transition", f"{checkpoint_path}.via_transition_id")
            if step_id not in workflow["entry_step_ids"]:
                fail("the first checkpoint must reference an entry step", f"{checkpoint_path}.workflow_step_id")
        else:
            if "via_transition_id" not in checkpoint:
                fail("non-entry checkpoints require via_transition_id", checkpoint_path)
            transition_id = expect_stable_id(
                checkpoint["via_transition_id"], f"{checkpoint_path}.via_transition_id"
            )
            transition = transitions.get(transition_id)
            if transition is None:
                fail("unknown workflow transition", f"{checkpoint_path}.via_transition_id")
            if transition["from_step_id"] != previous_step_id or transition["to_step_id"] != step_id:
                fail(
                    "checkpoint transition does not connect the preceding and current workflow steps",
                    f"{checkpoint_path}.via_transition_id",
                )
        previous_step_id = step_id


def _validate_case(
    raw_case: Any,
    index: int,
    contract: dict[str, Any],
    workflows: dict[str, dict[str, Any]],
    seen_case_ids: set[str],
    path: str,
) -> dict[str, Any]:
    item_path = f"{path}.coverage[{index}]"
    item = expect_object(raw_case, item_path)
    expect_keys(
        item,
        item_path,
        required={
            "case_id",
            "scope_id",
            "workflow_id",
            "scenario_id",
            "title",
            "risk",
            "critical",
            "owner",
            "variants",
            "expected_invariants",
            "required_evidence",
            "checkpoints",
        },
        optional={
            "module_id",
            "capture_spec_id",
            "independent_from_case_ids",
            "depends_on_case_ids",
            "cms_case_kind",
            "cms_actor_roles",
        },
    )
    case_id = expect_stable_id(item["case_id"], f"{item_path}.case_id")
    if case_id in seen_case_ids:
        fail("duplicate case_id", f"{item_path}.case_id")
    seen_case_ids.add(case_id)
    if expect_stable_id(item["scope_id"], f"{item_path}.scope_id") not in contract["scope_ids"]:
        fail("unknown scope_id", f"{item_path}.scope_id")
    workflow_id = expect_stable_id(item["workflow_id"], f"{item_path}.workflow_id")
    if workflow_id not in workflows:
        fail("unknown workflow_id", f"{item_path}.workflow_id")
    expect_stable_id(item["scenario_id"], f"{item_path}.scenario_id")
    if "module_id" in item:
        expect_stable_id(item["module_id"], f"{item_path}.module_id")
    expect_string(item["title"], f"{item_path}.title")
    risk = expect_enum(item["risk"], f"{item_path}.risk", RISK_VALUES)
    critical = expect_bool(item["critical"], f"{item_path}.critical")
    if critical != (risk == "critical"):
        fail(
            "critical flag must be true exactly when risk is critical",
            item_path,
            details={"risk": risk, "critical": critical},
        )
    owner = expect_enum(item["owner"], f"{item_path}.owner", SPECIALIST_ROLE_VALUES)
    _validate_variants(item, contract, item_path)
    expect_id_list(item["expected_invariants"], f"{item_path}.expected_invariants", nonempty=True)
    _validate_case_evidence(item, item_path)
    if owner == "cms-authoring":
        if contract["cms"] is None:
            fail("cms-authoring coverage requires contract.cms_authoring", item_path)
        validate_cms_case(
            item,
            contract["cms"],
            persona=item["variants"]["persona"],
            path=item_path,
        )
    elif "cms_case_kind" in item or "cms_actor_roles" in item:
        fail("CMS case fields are allowed only for cms-authoring coverage", item_path)
    if contract["capture_mode"] in {"best-effort", "required"}:
        spec_id = expect_stable_id(item.get("capture_spec_id"), f"{item_path}.capture_spec_id")
        if spec_id not in contract["capture_spec_ids"]:
            fail("unknown capture_spec_id", f"{item_path}.capture_spec_id")
    elif "capture_spec_id" in item:
        fail("capture-off coverage must not reference a capture spec", f"{item_path}.capture_spec_id")
    _validate_checkpoints(item, workflows[workflow_id], item_path)
    return item


def _validate_variants(item: dict[str, Any], contract: dict[str, Any], path: str) -> None:
    variants = expect_object(item["variants"], f"{path}.variants")
    missing = {"browser_profile", "persona"} - set(variants)
    if missing:
        fail(
            "coverage variants require browser_profile and persona",
            f"{path}.variants",
            details=sorted(missing),
        )
    allowed_keys = STANDARD_VARIANT_KEYS | set(contract["declared_variant_values"])
    unknown_keys = sorted(set(variants) - allowed_keys)
    if unknown_keys:
        fail("unknown variant dimension", f"{path}.variants", details=unknown_keys)
    profile = expect_stable_id(variants["browser_profile"], f"{path}.variants.browser_profile")
    persona = expect_stable_id(variants["persona"], f"{path}.variants.persona")
    if profile not in contract["profile_ids"]:
        fail("unknown browser_profile", f"{path}.variants.browser_profile")
    if persona not in contract["persona_ids"]:
        fail("unknown persona", f"{path}.variants.persona")
    for dimension, allowed_values in contract["declared_variant_values"].items():
        if dimension in variants and variants[dimension] not in allowed_values:
            fail(
                "variant value is not declared by the contract",
                f"{path}.variants.{dimension}",
                details={"allowed": allowed_values},
            )


def _validate_case_evidence(item: dict[str, Any], path: str) -> None:
    values = expect_string_list(item["required_evidence"], f"{path}.required_evidence", nonempty=True)
    for index, value in enumerate(values):
        expect_enum(value, f"{path}.required_evidence[{index}]", REQUIRED_EVIDENCE_VALUES)
    evidence = set(values)
    if "ui" not in evidence:
        fail("browser coverage cases require ui evidence", f"{path}.required_evidence")
    if item["critical"] and not {"ui", "console", "network"}.issubset(evidence):
        fail("critical cases require ui, console, and network evidence", f"{path}.required_evidence")
    if item["owner"] == "ux-accessibility" and "accessibility" not in evidence:
        fail("ux-accessibility cases require accessibility evidence", f"{path}.required_evidence")
    if "accessibility" in evidence and item["owner"] != "ux-accessibility":
        fail("accessibility human checks must be owned by ux-accessibility", f"{path}.owner")


def validate_coverage(
    plan: dict[str, Any],
    contract: dict[str, Any],
    workflows: dict[str, dict[str, Any]],
    path: str,
) -> dict[str, Any]:
    coverage = expect_list(plan["coverage"], f"{path}.coverage", nonempty=True)
    case_ids: set[str] = set()
    coverage_by_id: dict[str, dict[str, Any]] = {}
    independence_by_case: dict[str, list[str]] = {}
    owners: set[str] = set()
    critical_scopes: set[str] = set()
    for index, raw_case in enumerate(coverage):
        item = _validate_case(raw_case, index, contract, workflows, case_ids, path)
        case_id = item["case_id"]
        coverage_by_id[case_id] = item
        independence_by_case[case_id] = expect_id_list(
            item.get("independent_from_case_ids", []),
            f"{path}.coverage[{index}].independent_from_case_ids",
        )
        owners.add(item["owner"])
        if item["critical"]:
            critical_scopes.add(item["scope_id"])
    if contract["cms"] is not None and "cms-authoring" not in owners:
        fail(
            "contract.cms_authoring must be omitted when no CMS coverage is planned",
            f"{path}.contract.cms_authoring",
        )
    regression_tiers = {
        "targeted-regression",
        "adjacent-integration",
        "broad-workflow-regression",
        "exhaustive",
    }
    if contract["contract"]["completion_tier"] in regression_tiers and "regression" not in owners:
        fail(
            "the selected regression completion tier requires regression coverage",
            f"{path}.coverage",
        )
    for case_id, independent_ids in independence_by_case.items():
        if case_id in independent_ids:
            fail("a case cannot require independence from itself", f"{path}.coverage")
        unknown = sorted(set(independent_ids) - case_ids)
        if unknown:
            fail(
                "independent_from_case_ids references unknown coverage",
                f"{path}.coverage",
                details={"case_id": case_id, "unknown": unknown},
            )
    return {
        "coverage": coverage,
        "case_ids": case_ids,
        "coverage_by_id": coverage_by_id,
        "independence_by_case": independence_by_case,
        "scopes_with_critical_rows": critical_scopes,
    }
