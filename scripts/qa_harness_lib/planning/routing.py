"""Cost-aware physical-agent routing packet projection."""
from __future__ import annotations

from typing import Any

from ..core import (
    ROLES,
    SCHEMA_VERSION,
    canonical_json,
    digest,
    document_digest,
    expect_digest,
    expect_int,
    expect_keys,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from ..constants import SKILL_VERSION
from ..cms.contract import project_cms_contract
from ..memory.artifacts import validate_memory_artifact
from .intake import blocking_intake_questions

__all__ = [
    "assignment_intake_projection",
    "build_agent_packet_index",
    "build_agent_packets",
    "validate_agent_packet",
]

MEMORY_PACKET_MAX_BYTES = 24 * 1024


def _attempt_lineage_id(run_id: str, assignment_id: str) -> str:
    """Return the stable lineage shared by the specialist and any Lead takeover."""

    return digest("qal", {"run_id": run_id, "assignment_id": assignment_id})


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
        if capture["screenshots"] in {"best-effort", "required"}:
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
            "schema_version": SCHEMA_VERSION,
            "skill_version": SKILL_VERSION,
            "kind": "agent-packet",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "assignment_id": assignment["agent_id"],
            "attempt_lineage_id": _attempt_lineage_id(
                plan["run_id"], assignment["agent_id"]
            ),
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
        packets.append(seal_artifact(packet))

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


def build_agent_packet_index(
    plan: dict[str, Any], packet_set: dict[str, Any]
) -> dict[str, Any]:
    """Build the Lead-only index without duplicating specialist packet contents."""

    entries = [
        {
            "assignment_id": packet["assignment_id"],
            "agent_id": packet["agent_id"],
            "attempt_lineage_id": packet["attempt_lineage_id"],
            "packet_path": f"{packet['assignment_id']}/packet.json",
            "packet_digest": packet["content_digest"],
            "context_bytes": packet["context_bytes"],
        }
        for packet in sorted(packet_set["packets"], key=lambda item: item["assignment_id"])
    ]
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "skill_version": SKILL_VERSION,
            "kind": "agent-packet-index",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "entries": entries,
            "blocked_assignments": packet_set["blocked_assignments"],
            "blocked_work": packet_set["blocked_work"],
        }
    )


def validate_agent_packet(
    value: Any,
    plan: dict[str, Any],
    *,
    expected_assignment_id: str | None = None,
    path: str = "$",
) -> dict[str, Any]:
    """Validate the immutable physical packet used to authorize one handoff."""

    packet = expect_object(value, path)
    expect_keys(
        packet,
        path,
        required={
            "schema_version",
            "skill_version",
            "kind",
            "run_id",
            "plan_digest",
            "assignment_id",
            "attempt_lineage_id",
            "agent_id",
            "model",
            "reasoning_effort",
            "roles",
            "role_guidance",
            "case_ids",
            "fork_turns",
            "contract",
            "workflows",
            "assignments",
            "handoff_kind",
            "context_bytes",
            "context_digest",
            "content_digest",
        },
        optional={"escalation_of", "model_capability_block", "memory"},
    )
    if packet["schema_version"] != SCHEMA_VERSION or packet["kind"] != "agent-packet":
        fail("expected a sealed agent packet", path)
    if packet["skill_version"] != SKILL_VERSION:
        fail("agent packet skill_version does not match this harness", f"{path}.skill_version")
    if packet["run_id"] != plan["run_id"]:
        fail("agent packet run_id does not match plan", f"{path}.run_id")
    if expect_digest(packet["plan_digest"], f"{path}.plan_digest") != document_digest(plan):
        fail("agent packet is bound to a different plan", f"{path}.plan_digest")
    assignment_id = expect_stable_id(
        packet["assignment_id"], f"{path}.assignment_id"
    )
    if expected_assignment_id is not None and assignment_id != expected_assignment_id:
        fail("agent packet assignment does not match its path", f"{path}.assignment_id")
    if packet["agent_id"] != assignment_id:
        fail("agent packet agent_id must equal assignment_id", f"{path}.agent_id")
    assignment = next(
        (
            item
            for item in plan["agent_assignments"]
            if item["agent_id"] == assignment_id
        ),
        None,
    )
    if assignment is None:
        fail("agent packet references an unknown assignment", f"{path}.assignment_id")
    projection = assignment_intake_projection(plan, assignment)
    expected_fields = {
        "model": assignment["model"],
        "reasoning_effort": assignment["reasoning_effort"],
        "roles": projection["roles"],
        "case_ids": projection["case_ids"],
    }
    for field, expected in expected_fields.items():
        if packet[field] != expected:
            fail(
                f"agent packet {field} does not match its planned assignment",
                f"{path}.{field}",
            )
    expect_stable_id(packet["attempt_lineage_id"], f"{path}.attempt_lineage_id")
    if packet["attempt_lineage_id"] != _attempt_lineage_id(plan["run_id"], assignment_id):
        fail("agent packet attempt lineage is not deterministic", f"{path}.attempt_lineage_id")
    context_bytes = expect_int(packet["context_bytes"], f"{path}.context_bytes", minimum=1)
    context_payload = dict(packet)
    context_payload.pop("content_digest")
    context_digest = context_payload.pop("context_digest")
    context_payload_without_size = dict(context_payload)
    context_payload_without_size.pop("context_bytes")
    if context_bytes != len(canonical_json(context_payload_without_size).encode("utf-8")):
        fail("agent packet context_bytes is not derived from its context", f"{path}.context_bytes")
    if context_digest != digest("qap", context_payload):
        fail("agent packet context_digest does not match its context", f"{path}.context_digest")
    verify_artifact_seal(packet, path)
    return packet
