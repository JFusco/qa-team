"""Model capability blocks and physical-agent assignment validation."""
from __future__ import annotations

from typing import Any

from ..core import (
    ESCALATION_MODEL,
    ESCALATION_REASONING_EFFORT,
    MODEL_REASONING_EFFORTS,
    RFC3339_RE,
    ROUTINE_MODEL,
    ROUTINE_REASONING_EFFORT,
    SPECIALIST_ROLE_VALUES,
    validate_assignment_identity,
    expect_enum,
    expect_bool,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
)


def validate_model_capability_blocks(
    plan: dict[str, Any], path: str
) -> dict[str, dict[str, Any]]:
    blocks: dict[str, dict[str, Any]] = {}
    blocked_agent_ids: set[str] = set()
    allowed_roles = {*SPECIALIST_ROLE_VALUES, "mapper"}
    raw_blocks = expect_list(
        plan.get("model_capability_blocks", []),
        f"{path}.model_capability_blocks",
    )
    for index, raw_block in enumerate(raw_blocks):
        block_path = f"{path}.model_capability_blocks[{index}]"
        block = expect_object(raw_block, block_path)
        expect_keys(
            block,
            block_path,
            required={
                "block_id",
                "agent_id",
                "model",
                "reasoning_effort",
                "roles",
                "case_ids",
                "observed_at",
                "reason",
                "execution_surface",
                "error_category",
                "runtime_error_code",
                "delegation_attempt_id",
                "failure_phase",
                "runtime_evidence",
                "ui_model_picker_visible",
                "terra_authorization",
            },
        )
        block_id = expect_stable_id(block["block_id"], f"{block_path}.block_id")
        if block_id in blocks:
            fail("duplicate model-capability block_id", f"{block_path}.block_id")
        agent_id = expect_stable_id(block["agent_id"], f"{block_path}.agent_id")
        if agent_id in blocked_agent_ids:
            fail(
                "a blocked Luna agent may appear in only one model-capability block",
                f"{block_path}.agent_id",
            )
        blocked_agent_ids.add(agent_id)
        if (
            block["model"] != ROUTINE_MODEL
            or block["reasoning_effort"] != ROUTINE_REASONING_EFFORT
        ):
            fail(
                "model-capability blocks must come from gpt-5.6-luna with low reasoning",
                block_path,
            )
        roles = expect_string_list(block["roles"], f"{block_path}.roles", nonempty=True)
        for role_index, role in enumerate(roles):
            expect_enum(role, f"{block_path}.roles[{role_index}]", allowed_roles)
        case_ids = expect_id_list(block["case_ids"], f"{block_path}.case_ids")
        if "mapper" in roles:
            if set(roles) != {"mapper"} or case_ids:
                fail(
                    "Mapper model-capability blocks require roles ['mapper'] and no case_ids",
                    block_path,
                )
        elif not case_ids:
            fail(
                "specialist model-capability blocks require at least one case_id",
                f"{block_path}.case_ids",
            )
        observed_at = expect_string(block["observed_at"], f"{block_path}.observed_at")
        if not RFC3339_RE.fullmatch(observed_at):
            fail("expected an RFC 3339 timestamp", f"{block_path}.observed_at")
        expect_string(block["reason"], f"{block_path}.reason")
        if block["execution_surface"] != "delegated-agent":
            fail(
                "model-capability blocks require delegated-agent runtime evidence",
                f"{block_path}.execution_surface",
            )
        expect_enum(
            block["error_category"],
            f"{block_path}.error_category",
            {"model-not-supported", "model-unavailable"},
        )
        expect_enum(
            block["runtime_error_code"],
            f"{block_path}.runtime_error_code",
            {"invalid_request_error", "model_not_supported", "model_unavailable"},
        )
        expect_stable_id(
            block["delegation_attempt_id"],
            f"{block_path}.delegation_attempt_id",
        )
        if block["failure_phase"] != "before-execution":
            fail(
                "model-capability evidence must be recorded before browser execution",
                f"{block_path}.failure_phase",
            )
        expect_string(block["runtime_evidence"], f"{block_path}.runtime_evidence")
        expect_bool(
            block["ui_model_picker_visible"],
            f"{block_path}.ui_model_picker_visible",
        )
        authorization = expect_object(
            block["terra_authorization"], f"{block_path}.terra_authorization"
        )
        expect_keys(
            authorization,
            f"{block_path}.terra_authorization",
            required={"source", "observed_at", "evidence"},
        )
        expect_enum(
            authorization["source"],
            f"{block_path}.terra_authorization.source",
            {"user-instruction"},
        )
        authorized_at = expect_string(
            authorization["observed_at"],
            f"{block_path}.terra_authorization.observed_at",
        )
        if not RFC3339_RE.fullmatch(authorized_at):
            fail(
                "expected an RFC 3339 timestamp",
                f"{block_path}.terra_authorization.observed_at",
            )
        expect_string(
            authorization["evidence"],
            f"{block_path}.terra_authorization.evidence",
        )
        blocks[block_id] = block
    return blocks


def validate_escalation_provenance(
    *,
    model: str,
    reasoning_effort: str,
    escalation_of: Any,
    agent_id: str,
    roles: list[str],
    case_ids: list[str],
    blocks: dict[str, dict[str, Any]],
    path: str,
) -> str | None:
    if model == ESCALATION_MODEL:
        if reasoning_effort != ESCALATION_REASONING_EFFORT:
            fail("the escalation model requires medium reasoning", f"{path}.reasoning_effort")
        if escalation_of is None:
            fail(
                "the escalation model requires escalation_of provenance",
                f"{path}.escalation_of",
            )
        block_id = expect_stable_id(escalation_of, f"{path}.escalation_of")
        block = blocks.get(block_id)
        if block is None:
            fail(
                "escalation_of must resolve to a recorded model-capability block",
                f"{path}.escalation_of",
                details={"block_id": block_id},
            )
        if block["agent_id"] == agent_id:
            fail(
                "the escalation agent must differ from the blocked Luna agent",
                f"{path}.agent_id",
            )
        if set(block["roles"]) != set(roles):
            fail(
                "model-capability block roles must match the escalated assignment",
                f"{path}.roles",
                details={"block_id": block_id, "blocked_roles": block["roles"]},
            )
        if set(block["case_ids"]) != set(case_ids):
            fail(
                "model-capability block case_ids must match the escalated assignment",
                f"{path}.case_ids",
                details={"block_id": block_id, "blocked_case_ids": block["case_ids"]},
            )
        return block_id

    if model != ROUTINE_MODEL or reasoning_effort != ROUTINE_REASONING_EFFORT:
        fail("routine browser assignments require gpt-5.6-luna with low reasoning", path)
    if escalation_of is not None:
        fail(
            "escalation_of is allowed only with the escalation model",
            f"{path}.escalation_of",
        )
    return None


def validate_agent_assignments(
    plan: dict[str, Any],
    cases: dict[str, Any],
    blocks: dict[str, dict[str, Any]],
    referenced_blocks: list[str],
    critical_scope_ids: set[str],
    path: str,
) -> None:
    case_ids = cases["case_ids"]
    coverage_by_id = cases["coverage_by_id"]
    independence_by_case = cases["independence_by_case"]
    for block_id, block in blocks.items():
        unknown_cases = sorted(set(block["case_ids"]) - case_ids)
        if unknown_cases:
            fail(
                "model-capability block references unknown coverage cases",
                f"{path}.model_capability_blocks",
                details={"block_id": block_id, "unknown": unknown_cases},
            )
        if block["roles"] != ["mapper"]:
            owners = {coverage_by_id[case_id]["owner"] for case_id in block["case_ids"]}
            if set(block["roles"]) != owners:
                fail(
                    "model-capability block roles must match its case owners",
                    f"{path}.model_capability_blocks",
                    details={
                        "block_id": block_id,
                        "expected": sorted(owners),
                        "received": sorted(block["roles"]),
                    },
                )

    assignments = expect_list(
        plan["agent_assignments"], f"{path}.agent_assignments", nonempty=True
    )
    assigned_case_ids: set[str] = set()
    agent_ids: set[str] = set()
    identities_by_role: dict[str, list[tuple[str, int]]] = {}
    for index, raw_assignment in enumerate(assignments):
        assignment_path = f"{path}.agent_assignments[{index}]"
        assignment = expect_object(raw_assignment, assignment_path)
        expect_keys(
            assignment,
            assignment_path,
            required={
                "agent_id",
                "name",
                "title",
                "roster_slot",
                "task_label",
                "model",
                "reasoning_effort",
                "roles",
                "case_ids",
                "knowledge_depends_on_assignment_ids",
            },
            optional={"escalation_of"},
        )
        agent_id = expect_stable_id(assignment["agent_id"], f"{assignment_path}.agent_id")
        if agent_id in agent_ids:
            fail("duplicate agent_id", f"{assignment_path}.agent_id")
        agent_ids.add(agent_id)
        model = expect_enum(
            assignment["model"], f"{assignment_path}.model", set(MODEL_REASONING_EFFORTS)
        )
        reasoning_effort = expect_enum(
            assignment["reasoning_effort"],
            f"{assignment_path}.reasoning_effort",
            set().union(*MODEL_REASONING_EFFORTS.values()),
        )
        if reasoning_effort not in MODEL_REASONING_EFFORTS[model]:
            fail(
                "reasoning_effort is not allowed for the selected model",
                f"{assignment_path}.reasoning_effort",
            )
        roles = expect_string_list(
            assignment["roles"], f"{assignment_path}.roles", nonempty=True
        )
        for role_index, role in enumerate(roles):
            expect_enum(role, f"{assignment_path}.roles[{role_index}]", SPECIALIST_ROLE_VALUES)
        if len(roles) != 1:
            fail(
                "each physical QA assignment requires exactly one roster role",
                f"{assignment_path}.roles",
                details={"received": roles},
            )
        role = roles[0]
        roster_slot = assignment["roster_slot"]
        validate_assignment_identity(
            {
                "agent_id": agent_id,
                "name": assignment["name"],
                "title": assignment["title"],
                "role": role,
                "roster_slot": roster_slot,
                "task_label": assignment["task_label"],
            },
            f"{assignment_path}.identity",
            expected_agent_id=agent_id,
            expected_role=role,
        )
        identities_by_role.setdefault(role, []).append((agent_id, roster_slot))
        assignment_case_ids = expect_id_list(
            assignment["case_ids"], f"{assignment_path}.case_ids", nonempty=True
        )
        knowledge_dependencies = expect_id_list(
            assignment["knowledge_depends_on_assignment_ids"],
            f"{assignment_path}.knowledge_depends_on_assignment_ids",
        )
        if knowledge_dependencies != sorted(knowledge_dependencies):
            fail(
                "knowledge dependencies must be sorted deterministically",
                f"{assignment_path}.knowledge_depends_on_assignment_ids",
            )
        unknown_cases = sorted(set(assignment_case_ids) - case_ids)
        if unknown_cases:
            fail("agent assignment references unknown cases", assignment_path, details=unknown_cases)
        duplicate_cases = sorted(set(assignment_case_ids) & assigned_case_ids)
        if duplicate_cases:
            fail(
                "coverage cases must be assigned exactly once",
                assignment_path,
                details=duplicate_cases,
            )
        assigned_case_ids.update(assignment_case_ids)
        owned_roles = {coverage_by_id[case_id]["owner"] for case_id in assignment_case_ids}
        if set(roles) != owned_roles:
            fail(
                "agent assignment roles must exactly match its case owners",
                f"{assignment_path}.roles",
                details={"expected": sorted(owned_roles), "received": sorted(roles)},
            )
        if "cms-authoring" in roles and set(roles) != {"cms-authoring"}:
            fail(
                "cms-authoring coverage requires a dedicated physical agent",
                f"{assignment_path}.roles",
            )
        block_id = validate_escalation_provenance(
            model=model,
            reasoning_effort=reasoning_effort,
            escalation_of=assignment.get("escalation_of"),
            agent_id=agent_id,
            roles=roles,
            case_ids=assignment_case_ids,
            blocks=blocks,
            path=assignment_path,
        )
        if block_id is not None:
            referenced_blocks.append(block_id)
        variants = [coverage_by_id[case_id]["variants"] for case_id in assignment_case_ids]
        if any(item != variants[0] for item in variants[1:]):
            fail(
                "coalesced cases must share the complete variants object",
                f"{assignment_path}.case_ids",
                details=[
                    {"case_id": case_id, "variants": coverage_by_id[case_id]["variants"]}
                    for case_id in sorted(assignment_case_ids)
                ],
            )
        for case_id in assignment_case_ids:
            conflicts = sorted(set(independence_by_case[case_id]) & set(assignment_case_ids))
            if conflicts:
                fail(
                    "independent coverage cases cannot share an agent",
                    f"{assignment_path}.case_ids",
                    details={"case_id": case_id, "conflicts": conflicts},
                )

    for role, identities in identities_by_role.items():
        expected = [
            (agent_id, offset)
            for offset, (agent_id, _) in enumerate(sorted(identities), start=1)
        ]
        if sorted(identities) != expected:
            fail(
                "same-role roster slots must be contiguous in agent_id order",
                f"{path}.agent_assignments",
                details={"role": role, "expected": expected, "received": sorted(identities)},
            )

    missing = sorted(case_ids - assigned_case_ids)
    if missing:
        fail(
            "every coverage case must be assigned exactly once",
            f"{path}.agent_assignments",
            details=missing,
        )
    reused = sorted(
        block_id
        for block_id in set(referenced_blocks)
        if referenced_blocks.count(block_id) > 1
    )
    if reused:
        fail(
            "a model-capability block may authorize only one escalation",
            f"{path}.model_capability_blocks",
            details=reused,
        )
    orphaned = sorted(set(blocks) - set(referenced_blocks))
    if orphaned:
        fail(
            "every model-capability block must authorize exactly one escalation",
            f"{path}.model_capability_blocks",
            details=orphaned,
        )
    missing_critical = critical_scope_ids - cases["scopes_with_critical_rows"]
    if missing_critical:
        fail(
            "each critical scope requires at least one critical coverage row",
            f"{path}.coverage",
            details=sorted(missing_critical),
        )
