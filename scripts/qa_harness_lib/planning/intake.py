"""Adaptive Lead-QA intake validation and pre-plan routing gates."""
from __future__ import annotations

import copy
from typing import Any

from ..core import (
    ROUTINE_MODEL,
    ROUTINE_REASONING_EFFORT,
    SCHEMA_VERSION,
    SPECIALIST_ROLE_VALUES,
    build_assignment_identity,
    canonical_json,
    digest,
    document_digest,
    expect_object,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from ..memory.artifacts import validate_memory_artifact
from ..memory.mapper_receipts import build_mapper_memory_projection
from .intake_lineage import validate_intake_lineage
from .intake_validation import validate_intake_snapshot

MEMORY_PACKET_MAX_BYTES = 24 * 1024

__all__ = [
    "bind_intake",
    "blocking_intake_questions",
    "build_intake_template",
    "build_mapper_packet",
    "validate_intake",
    "validate_mapper_packet",
    "validate_plan_intake",
]



def build_intake_template(
    run_id: str,
    *,
    objective: str = "Replace with the observable QA objective.",
    base_url: str = "REPLACE_WITH_TARGET_URL",
    environment: str = "REPLACE_WITH_ENVIRONMENT_NAME",
    environment_class: str = "staging",
    allowed_origins: list[str] | None = None,
    browser_profile_id: str = "chrome-desktop",
    persona_id: str = "default-user",
    mutation_policy: str = "test-data-only",
    test_data_namespace: str = "qa-example",
    forbidden_actions: list[str] | None = None,
    cleanup: str = "required",
    deployment_identity: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return a sealed, author-editable intake starting shape."""

    from ..deployment import unverified_template
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "intake",
            "run_id": run_id,
            "revision": 1,
            "status": "not-required",
            "complexity": {
                "signals": ["multi-step"],
                "material_unknowns": False,
                "interview_required": False,
                "reasons": ["The example workflow is fully specified by the run request."],
            },
            "discovery_boundary": {
                "objective": objective,
                "target": {
                    "base_url": base_url,
                    "deployment_identity": copy.deepcopy(deployment_identity) if deployment_identity is not None else unverified_template(base_url),
                    "environment": environment,
                    "environment_class": environment_class,
                    "allowed_origins": allowed_origins or ["REPLACE_WITH_ALLOWED_ORIGIN"],
                },
                "browser_profile_id": browser_profile_id,
                "persona_id": persona_id,
                "authentication_boundary": "Use the resolved sanitized QA account and authenticated browser state.",
                "safety": {
                    "mutation_policy": mutation_policy,
                    "test_data_namespace": test_data_namespace,
                    "forbidden_actions": forbidden_actions
                    or ["real-purchase", "real-recipient-message"],
                    "cleanup": cleanup,
                },
                "requirement_sources": [
                    {
                        "kind": "user-instruction",
                        "reference": "replace-with-run-request-reference",
                    }
                ],
            },
            "batches": [],
            "questions": [],
            "role_assessments": [
                {
                    "role": "mapper",
                    "status": "not-needed",
                    "reasons": ["The workflow path is already specified."],
                    "question_ids": [],
                },
                {
                    "role": "functional",
                    "status": "required",
                    "reasons": ["The primary workflow requires functional coverage."],
                    "question_ids": [],
                },
                {
                    "role": "regression",
                    "status": "required",
                    "reasons": ["The completion tier requires regression coverage."],
                    "question_ids": [],
                },
                {
                    "role": "ux-accessibility",
                    "status": "required",
                    "reasons": ["The visible workflow requires UX and accessibility coverage."],
                    "question_ids": [],
                },
                {
                    "role": "cms-authoring",
                    "status": "not-needed",
                    "reasons": ["No human CMS authoring criterion is in scope."],
                    "question_ids": [],
                },
            ],
            "blocked_work": [],
        }
    )


def validate_intake(
    value: Any,
    path: str = "$",
    *,
    previous_intake: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate one intake and, after revision 1, its exact predecessor edge."""

    intake = validate_intake_snapshot(value, path)
    if intake["revision"] == 1:
        if previous_intake is not None:
            fail("revision 1 must not supply a previous intake artifact", f"{path}.revision")
        return intake
    if previous_intake is None:
        fail(
            "later intake revisions require the exact previous intake artifact",
            f"{path}.previous_intake_digest",
        )
    previous = validate_intake_snapshot(previous_intake, "previous-intake:$")
    validate_intake_lineage(intake, previous, path)
    return intake


def blocking_intake_questions(intake: dict[str, Any]) -> dict[str, Any]:
    """Return deterministic open-question gates for routing and reporting."""

    open_questions = [question for question in intake["questions"] if question["status"] == "open"]
    role_questions: dict[str, set[str]] = {}
    case_questions: dict[str, set[str]] = {}
    scope_questions: dict[str, set[str]] = {}
    mapper_questions: set[str] = set()
    ticket_questions: set[str] = set()
    for question in open_questions:
        question_id = question["question_id"]
        gates = question["gates"]
        if gates["mapper"]:
            mapper_questions.add(question_id)
        if gates["ticketing"]:
            ticket_questions.add(question_id)
        for role in gates["roles"]:
            role_questions.setdefault(role, set()).add(question_id)
        for case_id in gates["case_ids"]:
            case_questions.setdefault(case_id, set()).add(question_id)
    for block in intake["blocked_work"]:
        question_ids = set(block["question_ids"]) & {
            question["question_id"] for question in open_questions
        }
        for role in block["role_ids"]:
            role_questions.setdefault(role, set()).update(question_ids)
        for case_id in block["case_ids"]:
            case_questions.setdefault(case_id, set()).update(question_ids)
        if not block["role_ids"] and not block["case_ids"]:
            for scope_id in block["scope_ids"]:
                scope_questions.setdefault(scope_id, set()).update(question_ids)
    return {
        "mapper": sorted(mapper_questions),
        "ticketing": sorted(ticket_questions),
        "roles": {role: sorted(values) for role, values in sorted(role_questions.items())},
        "cases": {case_id: sorted(values) for case_id, values in sorted(case_questions.items())},
        "scopes": {scope_id: sorted(values) for scope_id, values in sorted(scope_questions.items())},
    }


def _project_mapper_memory(
    memory_results: dict[str, Any] | None, intake: dict[str, Any]
) -> dict[str, Any] | None:
    if memory_results is None:
        return None
    memory_results = validate_memory_artifact(
        dict(memory_results), "memory-results"
    )
    if memory_results.get("run_id") != intake["run_id"]:
        fail("memory results run_id does not match intake", "memory-results:$.run_id")
    if memory_results.get("intake_digest") != document_digest(intake):
        fail(
            "memory results are bound to a different intake revision",
            "memory-results:$.intake_digest",
        )
    verify_artifact_seal(memory_results, "memory-results:$")
    eligible = [
        match
        for match in sorted(
            memory_results.get("matches", []),
            key=lambda item: (
                item.get("rank", 0),
                item.get("record", {}).get("memory_id", ""),
            ),
        )
        if match.get("record", {}).get("memory_kind") == "workflow"
    ]
    return build_mapper_memory_projection(
        memory_results,
        eligible,
        max_bytes=MEMORY_PACKET_MAX_BYTES,
    )


def build_mapper_packet(
    intake: dict[str, Any],
    *,
    previous_intake: dict[str, Any] | None = None,
    memory_results: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a minimal mapper packet only after its intake gates are resolved."""

    validated = validate_intake(
        intake, "intake:$", previous_intake=previous_intake
    )
    return _build_mapper_packet(validated, memory_results=memory_results)


def _build_mapper_packet(
    intake: dict[str, Any], *, memory_results: dict[str, Any] | None
) -> dict[str, Any]:
    assessments = {item["role"]: item for item in intake["role_assessments"]}
    mapper_status = assessments["mapper"]["status"]
    mapper_questions = blocking_intake_questions(intake)["mapper"]
    if mapper_questions:
        fail(
            "mapper packet is blocked by unresolved intake questions",
            "intake:$.questions",
            details={"question_ids": mapper_questions},
        )
    if mapper_status != "required":
        fail(
            "mapper packet requires a resolved required mapper assessment",
            "intake:$.role_assessments",
            details={"status": mapper_status},
        )
    mapper_identity = build_assignment_identity("workflow-mapper", "mapper", 1)
    packet: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "mapper-packet",
        "run_id": intake["run_id"],
        "intake_digest": intake["content_digest"],
        "intake_revision": intake["revision"],
        "agent_id": mapper_identity["agent_id"],
        "title": mapper_identity["title"],
        "roster_slot": mapper_identity["roster_slot"],
        "task_label": mapper_identity["task_label"],
        "model": ROUTINE_MODEL,
        "reasoning_effort": ROUTINE_REASONING_EFFORT,
        "roles": ["mapper"],
        "fork_turns": "none",
        "role_guidance": [
            "Map prerequisites, visible steps, branches, gates, terminal states, persistence, unknowns, and cleanup.",
            "Treat requirements and browser observations as separate sources; never invent expected behavior or file findings.",
            "Return source-tagged discovery evidence to the Lead and stop before specialist coverage.",
        ],
        "discovery_boundary": copy.deepcopy(intake["discovery_boundary"]),
        "resolved_inputs": [
            {
                "question_id": question["question_id"],
                "stage": question["stage"],
                "topic": question["topic"],
                "prompt": question["prompt"],
                "status": question["status"],
                "answer": question["answer"],
                "answer_source": question["answer_source"],
                "impacts": question["impacts"],
                "targets": question["targets"],
            }
            for question in intake["questions"]
            if question["status"] != "open"
        ],
        "known_open_questions": [
            {
                "question_id": question["question_id"],
                "stage": question["stage"],
                "topic": question["topic"],
                "prompt": question["prompt"],
                "source": question["source"],
                "impacts": question["impacts"],
                "targets": question["targets"],
                "gates": question["gates"],
            }
            for question in intake["questions"]
            if question["status"] == "open"
        ],
    }
    memory_projection = _project_mapper_memory(memory_results, intake)
    if memory_projection is not None:
        packet["memory"] = memory_projection
    packet["context_bytes"] = len(canonical_json(packet).encode("utf-8"))
    packet["context_digest"] = digest("qamp", packet)
    return seal_artifact(packet)


def validate_mapper_packet(
    value: Any,
    intake: dict[str, Any],
    *,
    memory_results: dict[str, Any] | None = None,
    path: str = "mapper-packet:$",
) -> dict[str, Any]:
    """Validate a packet against an already lineage-validated intake snapshot."""

    intake_value = validate_intake_snapshot(intake, "mapper-intake:$")
    packet = expect_object(value, path)
    verify_artifact_seal(packet, path)
    expected = _build_mapper_packet(
        intake_value, memory_results=memory_results
    )
    if canonical_json(packet) != canonical_json(expected):
        fail(
            "canonical Mapper packet does not match its intake and recall authority",
            path,
            details={
                "expected": document_digest(expected),
                "received": document_digest(packet),
            },
        )
    return packet


def bind_intake(
    plan: dict[str, Any],
    intake: dict[str, Any],
    *,
    previous_intake: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Bind a validated sealed intake snapshot into an author-edited plan."""

    validate_intake(intake, "intake:$", previous_intake=previous_intake)
    plan_object = expect_object(plan, "plan:$")
    if plan_object.get("schema_version") != SCHEMA_VERSION:
        fail(
            f"schema_version must be {SCHEMA_VERSION}; start new browser QA from the current template",
            "plan:$.schema_version",
        )
    if plan_object.get("kind") != "plan":
        fail(f"expected an unsealed {SCHEMA_VERSION} plan", "plan:$")
    if plan_object.get("run_id") != intake["run_id"]:
        fail(
            "plan and intake run_id values must match",
            "plan:$.run_id",
            details={"plan": plan_object.get("run_id"), "intake": intake["run_id"]},
        )
    contract = expect_object(plan_object.get("contract"), "plan:$.contract")
    bound = copy.deepcopy(plan_object)
    bound["contract"] = copy.deepcopy(contract)
    bound["contract"]["intake"] = copy.deepcopy(intake)
    return bound


def validate_plan_intake(
    intake_value: Any,
    *,
    run_id: str,
    objective: str,
    target: dict[str, Any],
    browser_profile_ids: set[str],
    persona_ids: set[str],
    safety: dict[str, Any],
    discovery: dict[str, Any],
    ticketing: dict[str, Any],
    scope_ids: set[str],
    workflow_ids: set[str],
    coverage: list[dict[str, Any]],
    path: str,
) -> dict[str, Any]:
    """Cross-check an embedded intake against its final plan."""

    intake = validate_intake_snapshot(intake_value, path)
    if intake["run_id"] != run_id:
        fail("embedded intake run_id must match the plan", f"{path}.run_id")
    boundary = intake["discovery_boundary"]
    if boundary["objective"] != objective:
        fail("intake objective must match the plan contract", f"{path}.discovery_boundary.objective")
    expected_target = {
        key: target[key]
        for key in ("base_url", "environment", "environment_class", "allowed_origins")
    }
    from ..archive import HISTORICAL_SCHEMA_VERSION
    if not HISTORICAL_SCHEMA_VERSION:
        expected_target["deployment_identity"] = target["deployment_identity"]
    if boundary["target"] != expected_target:
        fail("intake target must match the plan contract", f"{path}.discovery_boundary.target")
    if boundary["browser_profile_id"] not in browser_profile_ids:
        fail("intake references an unknown browser profile", f"{path}.discovery_boundary.browser_profile_id")
    if boundary["persona_id"] not in persona_ids:
        fail("intake references an unknown persona", f"{path}.discovery_boundary.persona_id")
    expected_safety = {
        key: safety[key]
        for key in ("mutation_policy", "test_data_namespace", "forbidden_actions", "cleanup")
    }
    if boundary["safety"] != expected_safety:
        fail("intake safety boundary must match the plan contract", f"{path}.discovery_boundary.safety")

    case_by_id = {case["case_id"]: case for case in coverage}
    case_ids = set(case_by_id)
    assessments = {item["role"]: item for item in intake["role_assessments"]}
    blocking = blocking_intake_questions(intake)
    discovery_status = discovery["status"]
    discovery_evidence_ids = {
        evidence["evidence_id"] for evidence in discovery.get("evidence", [])
    }
    for question in intake["questions"]:
        targets = question["targets"]
        unknown_scopes = sorted(set(targets["scope_ids"]) - scope_ids)
        unknown_workflows = sorted(set(targets["workflow_ids"]) - workflow_ids)
        unknown_cases = sorted(set(question["gates"]["case_ids"]) - case_ids)
        unknown_target_cases = sorted(set(targets["case_ids"]) - case_ids)
        if unknown_scopes or unknown_workflows or unknown_cases or unknown_target_cases:
            fail(
                "intake question targets or gates reference unknown plan entities",
                f"{path}.questions",
                details={
                    "question_id": question["question_id"],
                    "scope_ids": unknown_scopes,
                    "workflow_ids": unknown_workflows,
                    "case_ids": sorted(set(unknown_cases) | set(unknown_target_cases)),
                },
            )
        if (
            question["stage"] == "post-discovery"
            and question["source"]["reference"] not in discovery_evidence_ids
        ):
            fail(
                "post-discovery question must reference mapper discovery evidence",
                f"{path}.questions",
                details={"question_id": question["question_id"]},
            )
    for block in intake["blocked_work"]:
        unknown_scopes = sorted(set(block["scope_ids"]) - scope_ids)
        unknown_cases = sorted(set(block["case_ids"]) - case_ids)
        if unknown_scopes or unknown_cases:
            fail(
                "blocked work references unknown plan scope or cases",
                f"{path}.blocked_work",
                details={"block_id": block["block_id"], "scope_ids": unknown_scopes, "case_ids": unknown_cases},
            )

    owners = {case["owner"] for case in coverage}
    blocked_work_roles = {
        role for block in intake["blocked_work"] for role in block["role_ids"]
    }
    for role in SPECIALIST_ROLE_VALUES:
        assessment_status = assessments[role]["status"]
        if role in owners and assessment_status == "not-needed":
            fail("planned coverage cannot use a role assessed as not-needed", f"{path}.role_assessments", details={"role": role})
        if role not in owners and assessment_status == "required":
            fail("a required specialist role must own planned coverage", f"{path}.role_assessments", details={"role": role})
        if role not in owners and assessment_status in {"candidate", "blocked"} and role not in blocked_work_roles:
            fail("candidate or blocked roles without coverage require blocked-work provenance", f"{path}.role_assessments", details={"role": role})

    mapper_status = assessments["mapper"]["status"]
    expected_mapper_statuses = {
        "performed": {"required"},
        "not-required": {"not-needed"},
        "intake-blocked": {"candidate", "blocked"},
    }[discovery_status]
    if mapper_status not in expected_mapper_statuses:
        fail(
            "mapper assessment is inconsistent with discovery status",
            f"{path}.role_assessments",
            details={"assessment": mapper_status, "discovery": discovery_status},
        )
    if discovery_status == "intake-blocked" and not blocking["mapper"]:
        fail("intake-blocked discovery requires an open mapper question", f"{path}.questions")
    if blocking["ticketing"]:
        if ticketing["mode"] != "draft" or "target" in ticketing:
            fail(
                "open ticketing questions require provider-neutral draft mode",
                f"{path}.questions",
                details={"question_ids": blocking["ticketing"]},
            )
    return intake
