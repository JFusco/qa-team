"""Cost-aware physical-agent routing packet projection."""
from __future__ import annotations

from typing import Any, Callable, Iterable

from ..core import (
    ROLES,
    SCHEMA_VERSION,
    canonical_json,
    digest,
    document_digest,
    fail,
)
from ..cms.contract import project_cms_contract
from ..memory.artifacts import validate_memory_artifact
from .intake import blocking_intake_questions

__all__ = [
    "assignment_intake_projection",
    "build_agent_packets",
]

MEMORY_PACKET_MAX_BYTES = 24 * 1024


def _project_memory_selection(
    memory_selection: dict[str, Any] | None,
    plan: dict[str, Any],
    case_ids: list[str],
) -> dict[str, Any] | None:
    if memory_selection is None:
        return None
    memory_selection = validate_memory_artifact(
        dict(memory_selection), "memory-selection", plan=plan
    )
    if memory_selection.get("run_id") != plan["run_id"]:
        fail("memory selection run_id does not match plan", "memory-selection:$.run_id")
    if memory_selection.get("plan_digest") != document_digest(plan):
        fail("memory selection is bound to a different plan", "memory-selection:$.plan_digest")
    selected_cases = [
        selection
        for selection in memory_selection.get("selections", [])
        if selection.get("case_id") in set(case_ids) and selection.get("memories")
    ]
    if not selected_cases:
        return None
    projection = {
        "selection_digest": memory_selection["content_digest"],
        "namespace": memory_selection["namespace"],
        "authority": "advisory-only",
        "satisfies_current_run_evidence": False,
        "selections": selected_cases,
    }
    projection_bytes = len(canonical_json(projection).encode("utf-8"))
    if projection_bytes > MEMORY_PACKET_MAX_BYTES:
        fail(
            "memory projection exceeds the 24 KiB specialist packet limit",
            "memory-selection:$.selections",
            details={"limit": MEMORY_PACKET_MAX_BYTES, "received": projection_bytes},
        )
    return projection


def assignment_intake_projection(
    plan: dict[str, Any], assignment: dict[str, Any]
) -> dict[str, Any]:
    """Return executable and blocked cases for one physical assignment."""

    coverage_by_id = {case["case_id"]: case for case in plan["coverage"]}
    blocking = blocking_intake_questions(plan["contract"]["intake"])
    blocked: list[dict[str, Any]] = []
    executable_case_ids: list[str] = []
    for case_id in sorted(assignment["case_ids"]):
        role = coverage_by_id[case_id]["owner"]
        question_ids = sorted(
            set(blocking["cases"].get(case_id, []))
            | set(blocking["roles"].get(role, []))
            | set(blocking["scopes"].get(coverage_by_id[case_id]["scope_id"], []))
        )
        if question_ids:
            blocked.append(
                {"case_id": case_id, "role": role, "question_ids": question_ids}
            )
        else:
            executable_case_ids.append(case_id)
    if blocked and "escalation_of" in assignment:
        all_question_ids = sorted(
            {question_id for item in blocked for question_id in item["question_ids"]}
        )
        blocked = [
            {
                "case_id": case_id,
                "role": coverage_by_id[case_id]["owner"],
                "question_ids": all_question_ids,
            }
            for case_id in sorted(assignment["case_ids"])
        ]
        executable_case_ids = []
    return {
        "case_ids": executable_case_ids,
        "roles": sorted({coverage_by_id[case_id]["owner"] for case_id in executable_case_ids}),
        "blocked_cases": blocked,
    }

def build_agent_packets(
    plan: dict[str, Any],
    memory_selection: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Project a validated plan into the smallest deterministic physical-agent contexts."""

    contract = plan["contract"]
    coverage_by_id = {case["case_id"]: case for case in plan["coverage"]}
    workflows_by_id = {workflow["workflow_id"]: workflow for workflow in plan["workflows"]}
    profile_by_id = {profile["profile_id"]: profile for profile in contract["browser_profiles"]}
    persona_by_id = {persona["persona_id"]: persona for persona in contract["personas"]}
    scope_by_id = {scope["scope_id"]: scope for scope in contract["scope"]}
    capture = contract["capture"]
    spec_by_id = {spec["spec_id"]: spec for spec in capture.get("repro_specs", [])}
    capability_block_by_id = {
        block["block_id"]: block for block in plan.get("model_capability_blocks", [])
    }
    packets: list[dict[str, Any]] = []
    blocked_assignments: list[dict[str, Any]] = []

    for assignment in sorted(plan["agent_assignments"], key=lambda item: item["agent_id"]):
        projection = assignment_intake_projection(plan, assignment)
        if projection["blocked_cases"]:
            blocked_assignments.append(
                {
                    "agent_id": assignment["agent_id"],
                    "blocked_cases": projection["blocked_cases"],
                }
            )
        if not projection["case_ids"]:
            continue
        cases = [coverage_by_id[case_id] for case_id in projection["case_ids"]]
        cases.sort(key=lambda item: item["case_id"])
        workflow_cases: dict[str, list[dict[str, Any]]] = {}
        for case in cases:
            workflow_cases.setdefault(case["workflow_id"], []).append(case)

        projected_workflows = []
        for workflow_id in sorted(workflow_cases):
            workflow = workflows_by_id[workflow_id]
            relevant_cases = workflow_cases[workflow_id]
            step_ids = {
                checkpoint["workflow_step_id"]
                for case in relevant_cases
                for checkpoint in case["checkpoints"]
            }
            transition_ids = {
                checkpoint["via_transition_id"]
                for case in relevant_cases
                for checkpoint in case["checkpoints"]
                if "via_transition_id" in checkpoint
            }
            transitions = [
                transition
                for transition in workflow["transitions"]
                if transition["transition_id"] in transition_ids
            ]
            step_ids.update(
                endpoint
                for transition in transitions
                for endpoint in (transition["from_step_id"], transition["to_step_id"])
            )
            projected_workflows.append(
                {
                    "workflow_id": workflow["workflow_id"],
                    "title": workflow["title"],
                    "prerequisites": workflow["prerequisites"],
                    "entry_step_ids": sorted(set(workflow["entry_step_ids"]) & step_ids),
                    "terminal_step_ids": sorted(set(workflow["terminal_step_ids"]) & step_ids),
                    "steps": [step for step in workflow["steps"] if step["step_id"] in step_ids],
                    "transitions": transitions,
                }
            )

        profile_ids = sorted({case["variants"]["browser_profile"] for case in cases})
        persona_ids = {case["variants"]["persona"] for case in cases}
        if "cms-authoring" in assignment["roles"]:
            cms_actors = contract["cms_authoring"]["actors"]
            persona_ids.update(
                cms_actors[actor_role]
                for case in cases
                for actor_role in case["cms_actor_roles"]
                if cms_actors.get(actor_role) is not None
            )
        persona_ids = sorted(persona_ids)
        scope_ids = sorted({case["scope_id"] for case in cases})
        spec_ids = sorted(
            {case["capture_spec_id"] for case in cases if "capture_spec_id" in case}
        )
        projected_capture = {"screenshots": capture["screenshots"]}
        if capture["screenshots"] == "required":
            projected_capture.update(
                {
                    key: capture[key]
                    for key in (
                        "adapter",
                        "playwright_version",
                        "browser_engine",
                        "initial_index_path",
                        "retest_index_path",
                    )
                }
            )
            projected_capture["repro_specs"] = [spec_by_id[spec_id] for spec_id in spec_ids]

        projected_contract = {
            "objective": contract["objective"],
            "completion_tier": contract["completion_tier"],
            "scope": [scope_by_id[scope_id] for scope_id in scope_ids],
            "target": contract["target"],
            "browser_profiles": [profile_by_id[profile_id] for profile_id in profile_ids],
            "personas": [persona_by_id[persona_id] for persona_id in persona_ids],
            "capture": projected_capture,
            "safety": contract["safety"],
        }
        if "cms-authoring" in assignment["roles"]:
            projected_contract["cms_authoring"] = project_cms_contract(
                contract["cms_authoring"],
                [case["cms_case_kind"] for case in cases],
                [
                    actor_role
                    for case in cases
                    for actor_role in case["cms_actor_roles"]
                ],
            )

        packet: dict[str, Any] = {
            "agent_id": assignment["agent_id"],
            "model": assignment["model"],
            "reasoning_effort": assignment["reasoning_effort"],
            "roles": projection["roles"],
            "role_guidance": {
                role: ROLES[role] for role in projection["roles"]
            },
            "case_ids": projection["case_ids"],
            "fork_turns": "none",
            "contract": projected_contract,
            "workflows": projected_workflows,
            "assignments": cases,
            "handoff_kind": "handoff",
        }
        if "escalation_of" in assignment:
            packet["escalation_of"] = assignment["escalation_of"]
            capability_block = capability_block_by_id[assignment["escalation_of"]]
            packet["model_capability_block"] = {
                **capability_block,
                "roles": sorted(capability_block["roles"]),
                "case_ids": sorted(capability_block["case_ids"]),
            }
        memory_projection = _project_memory_selection(
            memory_selection, plan, projection["case_ids"]
        )
        if memory_projection is not None:
            packet["memory"] = memory_projection
        packet["context_bytes"] = len(canonical_json(packet).encode("utf-8"))
        packet["context_digest"] = digest("qap", packet)
        packets.append(packet)

    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "agent-packets",
        "run_id": plan["run_id"],
        "cost_proxy": {
            "metric": "serialized-context-bytes",
            "exact_token_count_available": False,
            "planned_agent_count": len(plan["agent_assignments"]),
            "agent_invocations": len(packets),
            "blocked_case_count": sum(
                len(item["blocked_cases"]) for item in blocked_assignments
            ),
            "total_context_bytes": sum(packet["context_bytes"] for packet in packets),
        },
        "packets": packets,
        "blocked_assignments": blocked_assignments,
        "blocked_work": plan["contract"]["intake"]["blocked_work"],
    }
