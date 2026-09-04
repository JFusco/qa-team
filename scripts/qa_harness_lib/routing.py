"""Cost-aware physical-agent routing packet projection."""
from __future__ import annotations

from typing import Any, Callable, Iterable

from .core import ROLES, SCHEMA_VERSION, canonical_json, digest
from .cms import project_cms_contract

__all__ = [
    "build_agent_packets",
]

def build_agent_packets(plan: dict[str, Any]) -> dict[str, Any]:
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

    for assignment in sorted(plan["agent_assignments"], key=lambda item: item["agent_id"]):
        cases = [coverage_by_id[case_id] for case_id in assignment["case_ids"]]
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
            "roles": sorted(assignment["roles"]),
            "role_guidance": {
                role: ROLES[role] for role in sorted(assignment["roles"])
            },
            "case_ids": sorted(assignment["case_ids"]),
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
            "agent_invocations": len(packets),
            "total_context_bytes": sum(packet["context_bytes"] for packet in packets),
        },
        "packets": packets,
    }
