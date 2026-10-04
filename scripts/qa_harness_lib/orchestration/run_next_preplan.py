"""Canonical intake and Mapper gates for the ``run-next`` reducer."""
from __future__ import annotations

from collections.abc import Mapping
import json
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import atomic_write_json, expect_object, fail
from ..memory.lifecycle import (
    MAPPER_QUERY_RELATIVE_PATH,
    MAPPER_RESULTS_RELATIVE_PATH,
    load_mapper_memory_recall,
    load_plan_mapper_memory_recall,
    recall_mapper_memory,
)
from ..planning.intake import validate_intake
from .mapper_execution import (
    MAPPER_RESULT_RELATIVE_PATH,
    MAPPER_VALIDATION_RELATIVE_PATH,
    load_mapper_packet_authority,
    require_mapper_execution_authority,
    validate_mapper_plan_result,
    validate_mapper_result,
)
from .run_next_authority import read_regular
from .run_next_contract import build_run_next_action, command_argv, input_schema
from .mapper_discovery_reducer import discovery_action

INTAKE_RELATIVE_PATH = Path("intake.json")
PREVIOUS_INTAKE_RELATIVE_PATH = Path("intake.previous.json")
MAPPER_PACKET_RELATIVE_PATH = Path("mapper-packet.json")

__all__ = ["reduce_preplan"]


def _intake_required(
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    authorities: Mapping[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    intake_path = run_dir / INTAKE_RELATIVE_PATH
    command, argv = command_argv(
        "validate", "--kind", "intake", "--input", str(intake_path)
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="intake-required",
        command=command,
        argv=argv,
        paths={"intake": intake_path},
        authorities=authorities,
        required_input=input_schema(
            intake_path,
            f"{SCHEMA_VERSION}#intake",
            [
                "batches", "blocked_work", "complexity", "discovery_boundary",
                "kind", "questions", "revision", "role_assessments", "run_id",
                "schema_version", "status",
            ],
        ),
    )


def _mapper_generation_required(
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    intake_path: Path,
    previous_path: Path | None,
    authorities: Mapping[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    packet_path = run_dir / MAPPER_PACKET_RELATIVE_PATH
    arguments = ["--intake", str(intake_path)]
    if previous_path is not None:
        arguments.extend(["--previous-intake", str(previous_path)])
    arguments.extend(
        ["--run-dir", str(run_dir), "--out", str(packet_path)]
    )
    command, argv = command_argv("mapper-packet", *arguments)
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="mapper-packet-generation-required",
        command=command,
        argv=argv,
        paths={"intake": intake_path, "mapper-packet": packet_path},
        authorities=authorities,
    )


def _plan_required(
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    authorities: Mapping[str, tuple[Path, Mapping[str, Any]]],
    *,
    mapper_packet_path: Path | None,
) -> dict[str, Any]:
    plan_path = run_dir / "plan-input.json"
    command, argv = command_argv(
        "agent-packets", "--plan", str(plan_path), "--run-dir", str(run_dir)
    )
    paths: dict[str, Path] = {
        "intake": run_dir / INTAKE_RELATIVE_PATH,
        "plan": plan_path,
    }
    reuse_catalog = run_dir / "learning/reuse-catalog.json"
    if reuse_catalog.is_file():
        paths["workflow-reuse-catalog"] = reuse_catalog
    if mapper_packet_path is not None:
        paths["mapper-packet"] = mapper_packet_path
        from ..planning.plan_templates import build_plan_input_template
        from .mapper_discovery import physical_path
        from .mapper_execution import read_mapper_authority
        result = read_mapper_authority(run_dir / MAPPER_RESULT_RELATIVE_PATH)
        template = build_plan_input_template(run_id)
        template["contract"]["intake"] = read_mapper_authority(run_dir / INTAKE_RELATIVE_PATH)
        boundary = template["contract"]["intake"]["discovery_boundary"]
        template["contract"]["target"].update(boundary["target"])
        template["contract"]["objective"] = boundary["objective"]
        template["contract"]["safety"].update(boundary["safety"])
        template["contract"]["discovery"] = result["discovery"]
        template["workflows"] = result["workflows"]
        template_path = physical_path(run_dir, "plan-input-template.json")
        encoded = (json.dumps(template, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
        if not template_path.exists() or template_path.read_bytes() != encoded:
            atomic_write_json(template_path, template)
        paths["plan-input-template"] = template_path
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="plan-required",
        command=command,
        argv=argv,
        paths=paths,
        authorities=authorities,
        required_input=input_schema(
            plan_path,
            f"{SCHEMA_VERSION}#plan-input",
            [
                "contract", "coverage", "kind", "run_id",
                "schema_version", "workflows",
            ],
        ),
    )


def _mapper_validation_argv(
    run_dir: Path, evaluated_at: str
) -> tuple[str, list[str]]:
    return command_argv(
        "validate",
        "--kind", "mapper-result",
        "--input", str(run_dir / MAPPER_RESULT_RELATIVE_PATH),
        "--run-dir", str(run_dir),
        "--receipt-out", str(run_dir / MAPPER_VALIDATION_RELATIVE_PATH),
        "--evaluated-at", evaluated_at,
    )


def _mapper_validation_required(
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    authorities: Mapping[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    command, argv = _mapper_validation_argv(run_dir, evaluated_at)
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="mapper-result-validation-required",
        command=command,
        argv=argv,
        paths={
            "mapper-result": run_dir / MAPPER_RESULT_RELATIVE_PATH,
            "mapper-validation": run_dir / MAPPER_VALIDATION_RELATIVE_PATH,
        },
        authorities=authorities,
    )


def _load_mapper_packet(
    run_dir: Path,
    intake: dict[str, Any],
    previous: dict[str, Any] | None,
    session: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> Path | None:
    assessments = {row["role"]: row for row in intake["role_assessments"]}
    if assessments["mapper"]["status"] != "required":
        return None
    packet_path = run_dir / MAPPER_PACKET_RELATIVE_PATH
    if not packet_path.exists() and not packet_path.is_symlink():
        if session["effective_mode"] != "off":
            recall_mapper_memory(run_dir, intake)
            lineage = load_mapper_memory_recall(run_dir, intake)
            assert lineage is not None
            authorities["mapper-query"] = (
                run_dir / MAPPER_QUERY_RELATIVE_PATH,
                lineage["query"],
            )
            authorities["mapper-results"] = (
                run_dir / MAPPER_RESULTS_RELATIVE_PATH,
                lineage["results"],
            )
        return packet_path
    if session["effective_mode"] != "off":
        lineage = load_plan_mapper_memory_recall(run_dir, intake)
        assert lineage is not None and lineage["packet"] is not None
        authorities["mapper-query"] = (
            run_dir / MAPPER_QUERY_RELATIVE_PATH,
            lineage["query"],
        )
        authorities["mapper-results"] = (
            run_dir / MAPPER_RESULTS_RELATIVE_PATH,
            lineage["results"],
        )
        authorities["mapper-packet"] = (packet_path, lineage["packet"])
        return None
    packet = load_mapper_packet_authority(run_dir, intake)["packet"]
    authorities["mapper-packet"] = (packet_path, packet)
    return None


def _load_mapper_recall(
    run_dir: Path,
    intake: dict[str, Any],
    session: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any] | None:
    if session["effective_mode"] == "off":
        return None
    query_path = run_dir / MAPPER_QUERY_RELATIVE_PATH
    results_path = run_dir / MAPPER_RESULTS_RELATIVE_PATH
    paths = (query_path, results_path)
    any_recall = any(path.exists() or path.is_symlink() for path in paths)
    plan_path = run_dir / "plan.json"
    packet_path = run_dir / MAPPER_PACKET_RELATIVE_PATH
    late = any(
        path.exists() or path.is_symlink()
        for path in (plan_path, packet_path)
    )
    if not any_recall and not late:
        recall_mapper_memory(run_dir, intake)
    lineage = load_mapper_memory_recall(run_dir, intake)
    assert lineage is not None
    authorities["mapper-query"] = (query_path, lineage["query"])
    authorities["mapper-results"] = (results_path, lineage["results"])
    return lineage["results"]


def reduce_preplan(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    session: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Return an action until canonical intake/Mapper/plan gates are satisfied."""

    intake_path = run_dir / INTAKE_RELATIVE_PATH
    if not intake_path.exists() and not intake_path.is_symlink():
        return _intake_required(run_dir, run_id, evaluated_at, authorities), {}
    previous_path = run_dir / PREVIOUS_INTAKE_RELATIVE_PATH
    previous = (
        read_regular(previous_path)
        if previous_path.exists() or previous_path.is_symlink()
        else None
    )
    intake = validate_intake(
        read_regular(intake_path), "intake:$", previous_intake=previous
    )
    if intake["run_id"] != run_id:
        fail("canonical intake run_id differs from the run directory", "intake:$.run_id")
    authorities["intake"] = (intake_path, intake)
    if previous is not None:
        authorities["previous-intake"] = (previous_path, previous)

    mapper_path = _load_mapper_packet(
        run_dir, intake, previous, session, authorities
    )
    if mapper_path is not None:
        return (
            _mapper_generation_required(
                run_dir,
                run_id,
                evaluated_at,
                intake_path,
                previous_path if previous is not None else None,
                authorities,
            ),
            intake,
        )
    mapper_required = next(
        row for row in intake["role_assessments"] if row["role"] == "mapper"
    )["status"] == "required"
    mapper_execution: dict[str, Any] | None = None
    if mapper_required:
        packet_context = load_mapper_packet_authority(run_dir, intake)
        packet = packet_context["packet"]
        source_intake = packet_context["source_intake"]
        result_path = run_dir / MAPPER_RESULT_RELATIVE_PATH
        receipt_path = run_dir / MAPPER_VALIDATION_RELATIVE_PATH
        result_present = result_path.exists() or result_path.is_symlink()
        receipt_present = receipt_path.exists() or receipt_path.is_symlink()
        if not result_present:
            if receipt_present:
                fail(
                    "Mapper validation cannot exist without its result",
                    str(receipt_path),
                )
            return (
                discovery_action(
                    run_dir, run_id, evaluated_at, packet, authorities
                ),
                intake,
            )
        result = validate_mapper_result(
            read_regular(result_path), packet, source_intake, run_dir=run_dir
        )
        authorities["mapper-result"] = (result_path, result)
        if not receipt_present:
            return (
                _mapper_validation_required(
                    run_dir, run_id, evaluated_at, authorities
                ),
                intake,
            )
        mapper_execution = require_mapper_execution_authority(
            run_dir, packet, source_intake
        )
        authorities["mapper-validation"] = (
            receipt_path, mapper_execution["receipt"]
        )
    if not mapper_required:
        _load_mapper_recall(run_dir, intake, session, authorities)
    plan_path = run_dir / "plan.json"
    if not plan_path.exists():
        required_mapper = next(
            row for row in intake["role_assessments"] if row["role"] == "mapper"
        )["status"] == "required"
        return (
            _plan_required(
                run_dir,
                run_id,
                evaluated_at,
                authorities,
                mapper_packet_path=(
                    run_dir / MAPPER_PACKET_RELATIVE_PATH
                    if required_mapper
                    else None
                ),
            ),
            intake,
        )
    if mapper_execution is not None:
        validate_mapper_plan_result(
            expect_object(read_regular(plan_path), "plan:$"),
            mapper_execution["result"],
        )
    return None, intake
