"""Roster-bound target identity projections for observable learning."""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    build_agent_identity,
    expect_stable_id,
    validate_agent_identity,
)
from .records import validate_memory_record

__all__ = [
    "build_learning_trace",
    "build_persisted_learning_trace",
    "load_persisted_mapper_validation",
    "project_target_agents",
]


def _target_agent(entry: Mapping[str, Any]) -> dict[str, str]:
    assignment_id = expect_stable_id(
        entry.get("assignment_id"), "packet-index:$.assignment_id"
    )
    identity = validate_agent_identity(
        {
            "agent_id": entry.get("agent_id"),
            "name": entry.get("name"),
            "title": entry.get("title"),
            "role": entry.get("role"),
        },
        f"packet-index:{assignment_id}.identity",
        expected_agent_id=entry.get("agent_id"),
        expected_role=entry.get("role"),
    )
    return {"assignment_id": assignment_id, **identity}


def project_target_agents(
    packet_index: Mapping[str, Any], assignment_ids: Iterable[str]
) -> list[dict[str, str]]:
    """Project exact fixed-roster identities from validated packet-index rows."""

    entries = {
        entry["assignment_id"]: entry for entry in packet_index["entries"]
    }
    output = []
    for assignment_id in sorted(set(assignment_ids)):
        entry = entries.get(assignment_id)
        if entry is None:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_TARGET_AGENT_MISSING",
                "learning target is absent from the packet index",
                path=assignment_id,
            )
        output.append(_target_agent(entry))
    return output


def _fixed_target(agent_id: str, role: str) -> dict[str, str]:
    return {"assignment_id": agent_id, **build_agent_identity(agent_id, role)}


def _selection_records(
    selection: Mapping[str, Any],
) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    matches = [
        match
        for row in selection["selections"]
        for match in row["memories"]
    ] + list(selection.get("lead_only_matches", []))
    for match in matches:
        record = validate_memory_record(match["record"])
        previous = records.get(record["memory_id"])
        if (
            previous is not None
            and previous["content_digest"] != record["content_digest"]
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_TRACE_RECORD_CONFLICT",
                "selection contains two revisions of one memory record",
                path=record["memory_id"],
            )
        records[record["memory_id"]] = record
    return records


def _trace_row(
    *,
    source_run_id: str,
    memory_id: str,
    target: Mapping[str, str],
    case_id: str | None,
    use: str,
    validation: str,
    evidence_ids: list[str],
) -> dict[str, Any]:
    return {
        "source_run_id": source_run_id,
        "memory_id": memory_id,
        "target_case_id": case_id,
        "target_assignment_id": target["assignment_id"],
        "target_agent_id": target["agent_id"],
        "target_agent_name": target["name"],
        "target_agent_title": target["title"],
        "target_agent_role": target["role"],
        "use": use,
        "validation": validation,
        "evidence_ids": evidence_ids,
    }


def build_learning_trace(
    selection: Mapping[str, Any],
    packet_index: Mapping[str, Any],
    feedback: Mapping[str, Any],
    *,
    mapper_validation: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Build cross-role source-to-evidence rows from persisted receipts."""

    records = _selection_records(selection)
    agents = {
        row["assignment_id"]: row
        for row in project_target_agents(
            packet_index,
            (entry["assignment_id"] for entry in feedback["entries"]),
        )
    }
    trace = []
    for entry in feedback["entries"]:
        record = records.get(entry["memory_id"])
        if record is None or record["content_digest"] != entry["record_digest"]:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_TRACE_RECORD_MISMATCH",
                "feedback record is absent from the exact selection",
                path=entry["memory_id"],
            )
        target = agents[entry["assignment_id"]]
        for source_run_id in sorted(
            {item["run_id"] for item in record["observations"]}
        ):
            trace.append(
                _trace_row(
                    source_run_id=source_run_id,
                    memory_id=entry["memory_id"],
                    target=target,
                    case_id=entry["case_id"],
                    use=entry["use"],
                    validation=entry["validation"],
                    evidence_ids=entry["evidence_ids"],
                )
            )
    lead = _fixed_target("qa-lead", "lead")
    for match in selection.get("lead_only_matches", []):
        record = records[match["record"]["memory_id"]]
        for source_run_id in sorted(
            {item["run_id"] for item in record["observations"]}
        ):
            trace.append(
                _trace_row(
                    source_run_id=source_run_id,
                    memory_id=record["memory_id"],
                    target=lead,
                    case_id=None,
                    use="not-exercised",
                    validation="not-evaluated",
                    evidence_ids=[],
                )
            )
    if mapper_validation is not None:
        mapper = _fixed_target("workflow-mapper", "mapper")
        for receipt in mapper_validation["memory"]["records"]:
            evidence_ids = [row["evidence_id"] for row in receipt["evidence"]]
            for source_run_id in receipt["source_run_ids"]:
                trace.append(
                    _trace_row(
                        source_run_id=source_run_id,
                        memory_id=receipt["memory_id"],
                        target=mapper,
                        case_id=None,
                        use=receipt["use"],
                        validation=receipt["validation"],
                        evidence_ids=evidence_ids,
                    )
                )
    return sorted(
        trace,
        key=lambda item: (
            item["source_run_id"],
            item["memory_id"],
            item["target_case_id"] or "",
            item["target_assignment_id"],
            item["target_agent_id"],
        ),
    )


def load_persisted_mapper_validation(
    run_dir: Any, plan: Mapping[str, Any]
) -> dict[str, Any] | None:
    """Load and fully revalidate Maya's physical packet/result/receipt chain."""

    from ..orchestration.mapper_execution import (
        require_plan_mapper_execution_authority,
    )

    authority = require_plan_mapper_execution_authority(run_dir, plan)
    return None if authority is None else authority["receipt"]


def build_persisted_learning_trace(
    run_dir: Any,
    plan: Mapping[str, Any],
    selection: Mapping[str, Any],
    packet_index: Mapping[str, Any],
    feedback: Mapping[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    """Build trace only after reloading the canonical Mapper validation."""

    mapper_validation = load_persisted_mapper_validation(run_dir, plan)
    return (
        build_learning_trace(
            selection,
            packet_index,
            feedback,
            mapper_validation=mapper_validation,
        ),
        mapper_validation,
    )
