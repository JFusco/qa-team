"""Assigned-specialist and actual-executor reporting for finalization."""
from __future__ import annotations

from typing import Any

from ..core import (
    SPECIALIST_ROLE_VALUES,
    build_agent_identity,
    build_assignment_identity,
)
from ..planning.intake import blocking_intake_questions
from ..planning.routing import build_agent_packets

__all__ = ["summarize_agents"]


def _actual_executors(
    assignment: dict[str, Any], executions: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for execution in executions:
        grouped.setdefault(execution["source_agent"], []).append(execution)
    output = []
    for agent_id, rows in sorted(grouped.items()):
        technical_role = (
            "specialist" if agent_id == assignment["agent_id"] else "lead"
        )
        role = assignment["roles"][0] if technical_role == "specialist" else "lead"
        output.append(
            {
                **build_agent_identity(agent_id, role),
                "execution_role": technical_role,
                "assignment_id": assignment["agent_id"],
                "attempt_ids": sorted(item["attempt_id"] for item in rows),
                "case_ids": sorted({item["case_id"] for item in rows}),
            }
        )
    return output


def _invoked_actors(
    agent_summaries: list[dict[str, Any]], discovery: dict[str, Any]
) -> list[dict[str, Any]]:
    actors: dict[tuple[str, str], dict[str, Any]] = {}
    for summary in agent_summaries:
        for executor in summary["actual_executors"]:
            key = (executor["agent_id"], executor["role"])
            row = actors.setdefault(
                key,
                {
                    **{
                        field: executor[field]
                        for field in ("agent_id", "name", "title", "role")
                    },
                    "invocation": "browser-execution",
                    "assignment_ids": [],
                    "case_ids": [],
                },
            )
            row["assignment_ids"] = sorted(
                {*row["assignment_ids"], executor["assignment_id"]}
            )
            row["case_ids"] = sorted({*row["case_ids"], *executor["case_ids"]})
    if discovery["status"] in {"performed", "blocked"}:
        mapper = build_agent_identity(discovery["agent_id"], "mapper")
        actors[(mapper["agent_id"], "mapper")] = {
            **mapper,
            "invocation": "workflow-discovery",
            "status": discovery["status"],
            "model": discovery["model"],
            "reasoning_effort": discovery["reasoning_effort"],
        }
    return [actors[key] for key in sorted(actors)]


def summarize_agents(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    fix_handoffs: list[tuple[str, dict[str, Any]]] | None,
    retest_handoffs: list[dict[str, Any]] | None,
    critical_gaps: list[str],
    residual: list[str],
    agent_packets: dict[str, Any] | None = None,
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    set[str],
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, Any],
    list[dict[str, Any]],
    dict[str, Any],
    dict[str, Any],
]:
    """Keep planned assignment identity separate from observed executors."""

    executions_by_agent: dict[str, list[dict[str, Any]]] = {}
    for row in ledger["coverage"]:
        for execution in row["executions"]:
            assignment_id = execution.get(
                "source_assignment_id", execution["source_agent"]
            )
            executions_by_agent.setdefault(assignment_id, []).append(execution)
    agent_packets = agent_packets or build_agent_packets(plan)
    packet_by_agent = {
        packet["agent_id"]: packet for packet in agent_packets["packets"]
    }
    blocked_by_agent = {
        item["agent_id"]: item["blocked_cases"]
        for item in agent_packets["blocked_assignments"]
    }
    planned_agent_summaries = []
    for assignment in sorted(
        plan["agent_assignments"], key=lambda item: item["agent_id"]
    ):
        executions = executions_by_agent.get(assignment["agent_id"], [])
        packet = packet_by_agent.get(assignment["agent_id"])
        blocked_cases = blocked_by_agent.get(assignment["agent_id"], [])
        executable_case_ids = packet["case_ids"] if packet else []
        assigned_actor = build_assignment_identity(
            assignment["agent_id"], assignment["roles"][0], assignment["roster_slot"]
        )
        planned_agent_summaries.append(
            {
                **assigned_actor,
                "assigned_actor": assigned_actor,
                "actual_executors": _actual_executors(assignment, executions),
                "model": assignment["model"],
                "reasoning_effort": assignment["reasoning_effort"],
                "roles": assignment["roles"],
                "planned_case_ids": assignment["case_ids"],
                "executable_case_ids": executable_case_ids,
                "blocked_cases": blocked_cases,
                "executed_case_ids": sorted({item["case_id"] for item in executions}),
                "status": (
                    "invoked"
                    if executions
                    else "blocked-by-intake"
                    if blocked_cases and not executable_case_ids
                    else "not-invoked"
                ),
                "context_bytes": packet["context_bytes"] if packet else 0,
                "context_digest": packet["context_digest"] if packet else None,
                **(
                    {"escalation_of": assignment["escalation_of"]}
                    if "escalation_of" in assignment
                    else {}
                ),
            }
        )
    observed_executions = [
        execution
        for row in ledger["coverage"]
        for execution in row["executions"]
        if execution["status"] in {"pass", "fail", "needs-product-decision"}
    ]
    if not observed_executions:
        reason = "run: no browser execution reached an observable pass, fail, or product-decision outcome"
        critical_gaps.append(reason)
        residual.append(reason)
    if not any("ui" in row["evidence_dimensions"] for row in ledger["coverage"]):
        reason = "run: no reviewed browser UI evidence was recorded"
        critical_gaps.append(reason)
        residual.append(reason)
    discovery = plan["contract"]["discovery"]
    if discovery["status"] == "blocked":
        reason = f"discovery: blocked ({'; '.join(discovery['reasons'])})"
        critical_gaps.append(reason)
        residual.append(reason)
    if discovery["status"] == "intake-blocked":
        reason = f"discovery: blocked by intake ({'; '.join(discovery['reasons'])})"
        critical_gaps.append(reason)
        residual.append(reason)
    if discovery["cleanup"]["status"] in {"blocked", "pending"}:
        reason = f"discovery: cleanup {discovery['cleanup']['status']}"
        residual.append(reason)
        if plan["contract"]["safety"]["cleanup"] == "required":
            critical_gaps.append(reason)

    invoked_roles = {
        execution["source_role"]
        for row in ledger["coverage"]
        for execution in row["executions"]
    }
    if discovery["status"] in {"performed", "blocked"}:
        invoked_roles.add("mapper")
    for _, handoff in fix_handoffs or []:
        invoked_roles.update(handoff["source"]["roles"])
    for handoff in retest_handoffs or []:
        invoked_roles.update(handoff["source"]["roles"])
    role_reasons = {
        "mapper": "workflow discovery was not required by the risk triggers",
        "functional": "no functional coverage was routed",
        "regression": "no regression tier, shared-risk, explicit regression, or remediation-retest coverage was routed",
        "ux-accessibility": "no matching usability, responsive, keyboard, focus, semantic, or visual human criteria were routed",
        "cms-authoring": "no human CMS authoring criteria were routed",
        "fixer": "authorized remediation did not require a fixer",
        "independent-retest": "no remediated change required independent retest",
    }
    intake = plan["contract"]["intake"]
    intake_blocking = blocking_intake_questions(intake)
    open_intake_questions = [
        {
            "question_id": question["question_id"],
            "topic": question["topic"],
            "prompt": question["prompt"],
            "source": question["source"],
            "impacts": question["impacts"],
            "targets": question["targets"],
            "gates": question["gates"],
        }
        for question in intake["questions"]
        if question["status"] == "open"
    ]
    for question in open_intake_questions:
        reason = f"intake question {question['question_id']}: unresolved"
        critical_gaps.append(reason)
        residual.append(reason)
    for block in intake["blocked_work"]:
        reason = f"intake blocked work {block['block_id']}: {block['description']}"
        critical_gaps.append(reason)
        residual.append(reason)
    blocked_role_questions: dict[str, set[str]] = {
        role: set(question_ids)
        for role, question_ids in intake_blocking["roles"].items()
    }
    if intake_blocking["mapper"]:
        blocked_role_questions["mapper"] = set(intake_blocking["mapper"])
    for block in intake["blocked_work"]:
        for role in block["role_ids"]:
            blocked_role_questions.setdefault(role, set()).update(block["question_ids"])
    blocked_roles = [
        {"role": role, "question_ids": sorted(question_ids)}
        for role, question_ids in sorted(blocked_role_questions.items())
    ]
    planned_roles = {
        role for packet in agent_packets["packets"] for role in packet["roles"]
    }
    all_roles = {"mapper", *SPECIALIST_ROLE_VALUES, "fixer", "independent-retest"}
    skipped_roles = [
        {"role": role, "reason": role_reasons[role]}
        for role in sorted(
            all_roles - invoked_roles - planned_roles - set(blocked_role_questions)
        )
    ]
    return (
        planned_agent_summaries,
        _invoked_actors(planned_agent_summaries, discovery),
        invoked_roles,
        blocked_roles,
        skipped_roles,
        agent_packets,
        open_intake_questions,
        intake,
        discovery,
    )
