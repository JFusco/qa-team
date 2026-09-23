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
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from ..constants import SKILL_VERSION
from ..cms.contract import project_cms_contract
from ..memory.artifacts import validate_memory_artifact
from ..memory.delivery import project_memory_delivery, validate_packet_memory
from .intake import blocking_intake_questions
from .companions import project_companions
from .execution import (
    build_assignment_execution_queue,
    validate_execution_queue,
)

__all__ = [
    "assignment_intake_projection",
    "build_agent_packet_index",
    "build_agent_packets",
    "validate_agent_packet",
    "validate_persisted_agent_packets",
]

def _attempt_lineage_id(run_id: str, assignment_id: str) -> str:
    """Return the stable lineage shared by the specialist and any Lead takeover."""

    return digest("qal", {"run_id": run_id, "assignment_id": assignment_id})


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

    if memory_selection is not None:
        memory_selection = validate_memory_artifact(
            dict(memory_selection), "memory-selection", plan=plan
        )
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
                    "title": assignment["title"],
                    "roster_slot": assignment["roster_slot"],
                    "task_label": assignment["task_label"],
                    "role": assignment["roles"][0],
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
            "browser_backend": contract.get("browser_backend", "playwright"),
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
            "title": assignment["title"],
            "roster_slot": assignment["roster_slot"],
            "task_label": assignment["task_label"],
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
            "execution_queue": build_assignment_execution_queue(
                plan, assignment["agent_id"], projection["case_ids"]
            ),
            "handoff_kind": "handoff",
        }
        packet["companions"] = project_companions(contract, projection["case_ids"], packet["execution_queue"]["actions"])
        if "referral_context" in plan:
            packet["referral_context"] = plan["referral_context"]
        if "escalation_of" in assignment:
            packet["escalation_of"] = assignment["escalation_of"]
            capability_block = capability_block_by_id[assignment["escalation_of"]]
            packet["model_capability_block"] = {
                **capability_block,
                "roles": sorted(capability_block["roles"]),
                "case_ids": sorted(capability_block["case_ids"]),
            }
        memory_projection = project_memory_delivery(
            memory_selection,
            plan,
            projection["case_ids"],
            execution_queue=packet["execution_queue"],
        )
        if memory_projection is not None:
            packet["memory"] = memory_projection
        packet["context_bytes"] = len(canonical_json(packet).encode("utf-8"))
        packet["context_digest"] = digest("qap", packet)
        packets.append(seal_artifact(packet))

    packet_set = {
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
    if memory_selection is not None:
        packet_set["memory_selection_digest"] = memory_selection["content_digest"]
    return packet_set


def build_agent_packet_index(
    plan: dict[str, Any], packet_set: dict[str, Any]
) -> dict[str, Any]:
    """Build the Lead-only index without duplicating specialist packet contents."""

    entries = []
    for packet in sorted(packet_set["packets"], key=lambda item: item["assignment_id"]):
        entry = {
            "assignment_id": packet["assignment_id"],
            "agent_id": packet["agent_id"],
            "title": packet["title"],
            "roster_slot": packet["roster_slot"],
            "task_label": packet["task_label"],
            "role": packet["roles"][0],
            "attempt_lineage_id": packet["attempt_lineage_id"],
            "packet_path": f"{packet['assignment_id']}/packet.json",
            "packet_digest": packet["content_digest"],
            "context_bytes": packet["context_bytes"],
        }
        if "memory" in packet:
            memory = packet["memory"]
            entry["memory_delivery"] = {
                "selection_digest": memory["selection_digest"],
                "projection_digest": document_digest(memory),
                "record_count": len(memory["records"]),
                "binding_count": len(memory["bindings"]),
                "omitted_record_count": memory["omissions"]["record_count"],
                "omitted_binding_count": memory["omissions"]["binding_count"],
            }
        entries.append(entry)
    index = {
        "schema_version": SCHEMA_VERSION,
        "skill_version": SKILL_VERSION,
        "kind": "agent-packet-index",
        "run_id": plan["run_id"],
        "plan_digest": document_digest(plan),
        "entries": entries,
        "blocked_assignments": packet_set["blocked_assignments"],
        "blocked_work": packet_set["blocked_work"],
    }
    if "memory_selection_digest" in packet_set:
        index["memory_selection_digest"] = packet_set["memory_selection_digest"]
    return seal_artifact(index)


def validate_agent_packet(
    value: Any,
    plan: dict[str, Any],
    *,
    expected_assignment_id: str | None = None,
    memory_selection: dict[str, Any] | None = None,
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
            "title",
            "roster_slot",
            "task_label",
            "model",
            "reasoning_effort",
            "roles",
            "role_guidance",
            "case_ids",
            "fork_turns",
            "contract",
            "workflows",
            "assignments",
            "execution_queue",
            "handoff_kind",
            "companions",
            "context_bytes",
            "context_digest",
            "content_digest",
        },
        optional={"escalation_of", "model_capability_block", "memory", "referral_context"},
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
        "title": assignment["title"],
        "roster_slot": assignment["roster_slot"],
        "task_label": assignment["task_label"],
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
    if "memory" in packet:
        validate_packet_memory(
            packet["memory"],
            case_ids=projection["case_ids"],
            assignment_id=assignment_id,
            plan_digest=packet["plan_digest"],
            path=f"{path}.memory",
        )
    if memory_selection is not None:
        expected_memory = project_memory_delivery(
            memory_selection,
            plan,
            projection["case_ids"],
            execution_queue=packet["execution_queue"],
        )
        if canonical_json(packet.get("memory")) != canonical_json(expected_memory):
            fail(
                "agent packet memory does not match the bound selection projection",
                f"{path}.memory",
            )
    validate_execution_queue(
        packet["execution_queue"],
        plan=plan,
        assignment_id=assignment_id,
        path=f"{path}.execution_queue",
    )
    expected_companions = project_companions(plan["contract"], projection["case_ids"], packet["execution_queue"]["actions"])
    if packet["companions"] != expected_companions:
        fail("companions must match the selected case scope and operations", f"{path}.companions")
    if packet["contract"].get("browser_backend") != plan["contract"].get("browser_backend", "playwright"):
        fail("browser backend differs from the plan", f"{path}.contract.browser_backend")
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
    if packet.get("referral_context") != plan.get("referral_context"):
        fail("packet referral context must match its source-bound plan", f"{path}.referral_context")
    verify_artifact_seal(packet, path)
    return packet


def validate_persisted_agent_packets(
    plan: dict[str, Any],
    packet_index: Any,
    packets: Any,
    *,
    memory_selection: dict[str, Any] | None = None,
    path: str = "packets",
) -> dict[str, Any]:
    """Validate persisted packet bytes and their Lead-only index as exact authority."""

    if memory_selection is not None:
        memory_selection = validate_memory_artifact(
            dict(memory_selection), "memory-selection", plan=plan
        )
    index = expect_object(packet_index, f"{path}.index")
    expect_keys(
        index,
        f"{path}.index",
        required={
            "schema_version", "skill_version", "kind", "run_id", "plan_digest",
            "entries", "blocked_assignments", "blocked_work", "content_digest",
        },
        optional={"memory_selection_digest"},
    )
    if index["schema_version"] != SCHEMA_VERSION or index["kind"] != "agent-packet-index":
        fail("expected a sealed agent packet index", f"{path}.index")
    if index["skill_version"] != SKILL_VERSION:
        fail("packet index skill_version does not match this harness", f"{path}.index.skill_version")
    if index["run_id"] != plan["run_id"]:
        fail("packet index run_id does not match plan", f"{path}.index.run_id")
    if expect_digest(index["plan_digest"], f"{path}.index.plan_digest") != document_digest(plan):
        fail("packet index is bound to a different plan", f"{path}.index.plan_digest")
    if memory_selection is not None:
        if index.get("memory_selection_digest") != memory_selection["content_digest"]:
            fail(
                "packet index is not bound to the supplied memory selection",
                f"{path}.index.memory_selection_digest",
            )
    elif "memory_selection_digest" in index:
        expect_digest(
            index["memory_selection_digest"], f"{path}.index.memory_selection_digest"
        )
    verify_artifact_seal(index, f"{path}.index")

    raw_packet_rows = packets.get("packets") if isinstance(packets, dict) else packets
    packet_rows = expect_list(raw_packet_rows, f"{path}.values")
    validated_packets: list[dict[str, Any]] = []
    packets_by_assignment: dict[str, dict[str, Any]] = {}
    for offset, raw_packet in enumerate(packet_rows):
        packet = validate_agent_packet(
            raw_packet,
            plan,
            memory_selection=memory_selection,
            path=f"{path}.values[{offset}]",
        )
        assignment_id = packet["assignment_id"]
        if assignment_id in packets_by_assignment:
            fail("persisted packet assignments must be unique", f"{path}.values[{offset}]")
        packets_by_assignment[assignment_id] = packet
        validated_packets.append(packet)
    if validated_packets != sorted(
        validated_packets, key=lambda item: item["assignment_id"]
    ):
        fail("persisted packets must be sorted by assignment", f"{path}.values")

    entries = expect_list(index["entries"], f"{path}.index.entries")
    seen_entries: set[str] = set()
    for offset, raw_entry in enumerate(entries):
        entry_path = f"{path}.index.entries[{offset}]"
        entry = expect_object(raw_entry, entry_path)
        expect_keys(
            entry,
            entry_path,
            required={
                "assignment_id", "agent_id", "title", "roster_slot",
                "task_label", "role",
                "attempt_lineage_id", "packet_path", "packet_digest", "context_bytes",
            },
            optional={"memory_delivery"},
        )
        assignment_id = expect_stable_id(
            entry["assignment_id"], f"{entry_path}.assignment_id"
        )
        if assignment_id in seen_entries:
            fail("packet index assignments must be unique", f"{entry_path}.assignment_id")
        seen_entries.add(assignment_id)
        packet = packets_by_assignment.get(assignment_id)
        if packet is None:
            fail("packet index references missing persisted packet bytes", entry_path)
        expected_entry = {
            "assignment_id": assignment_id,
            "agent_id": packet["agent_id"],
            "title": packet["title"],
            "roster_slot": packet["roster_slot"],
            "task_label": packet["task_label"],
            "role": packet["roles"][0],
            "attempt_lineage_id": packet["attempt_lineage_id"],
            "packet_path": f"{assignment_id}/packet.json",
            "packet_digest": packet["content_digest"],
            "context_bytes": packet["context_bytes"],
        }
        if "memory" in packet:
            memory = packet["memory"]
            expected_entry["memory_delivery"] = {
                "selection_digest": memory["selection_digest"],
                "projection_digest": document_digest(memory),
                "record_count": len(memory["records"]),
                "binding_count": len(memory["bindings"]),
                "omitted_record_count": memory["omissions"]["record_count"],
                "omitted_binding_count": memory["omissions"]["binding_count"],
            }
        if canonical_json(entry) != canonical_json(expected_entry):
            fail("packet index entry does not match persisted packet bytes", entry_path)
    if entries != sorted(entries, key=lambda item: item["assignment_id"]):
        fail("packet index entries must be sorted", f"{path}.index.entries")
    if seen_entries != set(packets_by_assignment):
        fail(
            "persisted packet bytes are missing from the packet index",
            f"{path}.index.entries",
            details=sorted(set(packets_by_assignment) - seen_entries),
        )

    # Recompute only as a validator.  The returned packet set always contains
    # the supplied persisted packet bytes, never the derived copies.
    expected_set = build_agent_packets(plan, memory_selection)
    expected_index = build_agent_packet_index(plan, expected_set)
    if canonical_json(index) != canonical_json(expected_index):
        fail("persisted packet index does not match canonical routing", f"{path}.index")
    expected_by_assignment = {
        packet["assignment_id"]: packet for packet in expected_set["packets"]
    }
    for assignment_id, packet in packets_by_assignment.items():
        if canonical_json(packet) != canonical_json(expected_by_assignment.get(assignment_id)):
            fail(
                "persisted packet bytes do not match canonical routing",
                f"{path}.{assignment_id}",
            )

    persisted_set = dict(expected_set)
    persisted_set["packets"] = validated_packets
    return persisted_set
