"""Receipt-bound execution authority for the pre-plan Workflow Mapper."""
from __future__ import annotations

from collections.abc import Mapping
import json
from pathlib import Path
from typing import Any

from ..core import (
    SCHEMA_VERSION,
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    document_digest,
    expect_digest,
    expect_enum,
    expect_keys,
    expect_list,
    expect_object,
    expect_string_list,
    fail,
    has_secret,
    read_json,
    seal_artifact,
    validate_agent_identity,
    validate_cleanup,
    validate_evidence,
    verify_artifact_seal,
)
from ..memory.lifecycle import (
    load_plan_mapper_memory_recall,
    load_run_learning_session,
)
from ..memory.mapper_receipts import (
    project_mapper_memory_receipts,
    validate_mapper_memory_probe_results,
)
from ..memory.security import validate_timestamp
from ..planning.intake import validate_intake, validate_mapper_packet
from ..planning.cases import validate_workflows

MAPPER_RESULT_RELATIVE_PATH = Path("mapper-result.json")
MAPPER_VALIDATION_RELATIVE_PATH = Path("orchestration/mapper-validation.json")

__all__ = [
    "MAPPER_RESULT_RELATIVE_PATH",
    "MAPPER_VALIDATION_RELATIVE_PATH",
    "build_mapper_result",
    "build_mapper_validation_receipt",
    "load_mapper_packet_authority",
    "read_mapper_authority",
    "require_mapper_execution_authority",
    "require_plan_mapper_execution_authority",
    "validate_mapper_plan_result",
    "validate_mapper_result",
    "validate_mapper_validation_receipt",
]


def read_mapper_authority(path: Path) -> Any:
    if path.is_symlink() or not path.is_file():
        raise HarnessError(
            EXIT_VALIDATION,
            "MAPPER_AUTHORITY_PATH_INVALID",
            "Mapper authority must be a regular non-symlink file",
            path=str(path),
        )
    value = read_json(path)
    expected = (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    if path.read_bytes() != expected:
        raise HarnessError(
            EXIT_VALIDATION,
            "MAPPER_AUTHORITY_ENCODING_INVALID",
            "Mapper authority bytes do not match the harness encoding",
            path=str(path),
        )
    return value


def _packet_identity(packet: Mapping[str, Any]) -> dict[str, Any]:
    identity = {
        key: packet.get(key)
        for key in ("agent_id", "title", "role")
    }
    # Mapper packets express the role as a singleton roles array.
    identity["role"] = "mapper"
    return validate_agent_identity(
        identity,
        "mapper-packet:$.identity",
        expected_agent_id="workflow-mapper",
        expected_role="mapper",
    )


def _source_intake(
    packet: Mapping[str, Any],
    current: dict[str, Any],
    previous: dict[str, Any] | None,
) -> dict[str, Any]:
    packet_digest = expect_digest(
        packet.get("intake_digest"), "mapper-packet:$.intake_digest"
    )
    candidates = {
        item["content_digest"]: item
        for item in (current, previous)
        if item is not None
    }
    source = candidates.get(packet_digest)
    if source is None:
        fail(
            "Mapper packet is not bound to the final intake or its immediate predecessor",
            "mapper-packet:$.intake_digest",
        )
    return source


def load_mapper_packet_authority(
    run_dir: Path,
    intake: Mapping[str, Any],
) -> dict[str, Any]:
    """Load the exact packet/source lineage in enabled and disabled learning modes."""

    resolved = Path(run_dir).resolve()
    previous_path = resolved / "intake.previous.json"
    previous_raw = (
        read_mapper_authority(previous_path)
        if previous_path.exists() or previous_path.is_symlink()
        else None
    )
    supplied = validate_intake(
        dict(intake), "intake:$", previous_intake=previous_raw
    )
    current = validate_intake(
        read_mapper_authority(resolved / "intake.json"),
        "canonical-intake:$",
        previous_intake=previous_raw,
    )
    if canonical_json(supplied) != canonical_json(current):
        fail(
            "supplied Mapper intake differs from the canonical run intake",
            "intake:$",
        )
    mapper_status = next(
        row["status"]
        for row in current["role_assessments"]
        if row["role"] == "mapper"
    )
    if mapper_status != "required":
        fail(
            "Mapper execution authority requires a required Mapper assessment",
            "intake:$.role_assessments",
        )
    session = load_run_learning_session(resolved)
    if session["effective_mode"] != "off":
        lineage = load_plan_mapper_memory_recall(resolved, current)
        assert lineage is not None and lineage["packet"] is not None
        return {
            "packet": lineage["packet"],
            "source_intake": lineage["source_intake"],
        }
    packet_path = resolved / "mapper-packet.json"
    packet = expect_object(read_mapper_authority(packet_path), "mapper-packet:$")
    source = _source_intake(packet, current, previous_raw)
    packet = validate_mapper_packet(packet, source, memory_results=None)
    return {"packet": packet, "source_intake": source}


def _validate_discovery(value: Any, packet: Mapping[str, Any], path: str) -> dict[str, Any]:
    discovery = expect_object(value, path)
    expect_keys(
        discovery,
        path,
        required={
            "policy", "status", "reasons", "evidence", "unknowns", "cleanup",
            "agent_id", "model", "reasoning_effort", "observed_at",
            "browser_profile", "persona",
        },
    )
    if discovery["policy"] != "risk-triggered":
        fail("Mapper discovery policy must be risk-triggered", f"{path}.policy")
    expect_enum(discovery["status"], f"{path}.status", {"performed"})
    expect_string_list(discovery["reasons"], f"{path}.reasons", nonempty=True)
    expect_string_list(discovery["unknowns"], f"{path}.unknowns")
    evidence = expect_list(discovery["evidence"], f"{path}.evidence", nonempty=True)
    evidence_ids: list[str] = []
    for index, row in enumerate(evidence):
        validated = validate_evidence(row, f"{path}.evidence[{index}]")
        evidence_ids.append(validated["evidence_id"])
    if evidence_ids != sorted(set(evidence_ids)):
        fail("Mapper discovery evidence must be unique and sorted", f"{path}.evidence")
    validate_cleanup(
        discovery["cleanup"], f"{path}.cleanup", used_evidence_ids=set(evidence_ids)
    )
    expected_identity = _packet_identity(packet)
    if discovery["agent_id"] != expected_identity["agent_id"]:
        fail("Mapper discovery agent must match the delivered packet", f"{path}.agent_id")
    if (
        discovery["model"] != packet["model"]
        or discovery["reasoning_effort"] != packet["reasoning_effort"]
    ):
        fail("Mapper discovery model must match the delivered packet", path)
    validate_timestamp(discovery["observed_at"], f"{path}.observed_at")
    boundary = expect_object(packet["discovery_boundary"], "mapper-packet:$.discovery_boundary")
    if discovery["browser_profile"] != boundary["browser_profile_id"]:
        fail("Mapper discovery browser profile must match the packet", f"{path}.browser_profile")
    if discovery["persona"] != boundary["persona_id"]:
        fail("Mapper discovery persona must match the packet", f"{path}.persona")
    return discovery


def build_mapper_result(
    packet: Mapping[str, Any],
    source_intake: Mapping[str, Any],
    discovery: Mapping[str, Any],
    workflows: list[Mapping[str, Any]],
    *,
    run_dir: Path,
    memory_probe_results: list[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Project one sealed Mapper result from structured browser discovery."""

    identity = _packet_identity(packet)
    discovery_value = dict(discovery)
    probe_results = [dict(row) for row in (memory_probe_results or [])]
    payload = {
        "schema_version": SCHEMA_VERSION,
        "kind": "mapper-result",
        "run_id": packet["run_id"],
        "mapper_packet_digest": document_digest(dict(packet)),
        "intake_digest": document_digest(dict(source_intake)),
        "actor": identity,
        "attestation": {
            "packet_status": "received",
            "execution_status": discovery_value["status"],
            "browser_evidence_ids": sorted(
                row["evidence_id"] for row in discovery_value["evidence"]
            ),
            "memory_probe_action_ids": sorted(
                row["action_id"] for row in probe_results
            ),
        },
        "discovery": discovery_value,
        "memory_probe_results": probe_results,
        "workflows": [dict(workflow) for workflow in workflows],
    }
    return validate_mapper_result(
        seal_artifact(payload), packet, source_intake, run_dir=run_dir
    )


def validate_mapper_result(
    value: Any,
    packet: Mapping[str, Any],
    source_intake: Mapping[str, Any],
    path: str = "mapper-result:$",
    *,
    run_dir: Path,
) -> dict[str, Any]:
    result = expect_object(value, path)
    expect_keys(
        result,
        path,
        required={
            "schema_version", "kind", "run_id", "mapper_packet_digest",
            "intake_digest", "actor", "attestation", "discovery",
            "memory_probe_results", "workflows", "content_digest",
        },
    )
    if result["schema_version"] != SCHEMA_VERSION or result["kind"] != "mapper-result":
        fail("Mapper result must use the current schema contract", path)
    if result["run_id"] != packet["run_id"]:
        fail("Mapper result run_id must match the packet", f"{path}.run_id")
    expected_links = {
        "mapper_packet_digest": document_digest(dict(packet)),
        "intake_digest": document_digest(dict(source_intake)),
    }
    for field, expected in expected_links.items():
        expect_digest(result[field], f"{path}.{field}")
        if result[field] != expected:
            fail("Mapper result authority digest is stale", f"{path}.{field}")
    actor = validate_agent_identity(
        result["actor"],
        f"{path}.actor",
        expected_agent_id="workflow-mapper",
        expected_role="mapper",
    )
    if actor != _packet_identity(packet):
        fail("Mapper result actor must match the delivered packet", f"{path}.actor")
    discovery = _validate_discovery(
        result["discovery"], packet, f"{path}.discovery"
    )
    from .mapper_discovery import (discovery_projection, load_rounds, read_native,
                                   round_path, validate_read_only_workflows)
    native_discovery, receipts = discovery_projection(run_dir)
    resource, _, observations = load_rounds(run_dir)
    if discovery != native_discovery:
        fail("Mapper discovery differs from its native receipts", f"{path}.discovery")
    draft = read_native(run_dir, round_path(len(receipts)) / "draft.json")
    if result["workflows"] != draft["workflows"]:
        fail("Mapper workflows differ from the completed native draft", f"{path}.workflows")
    validate_read_only_workflows(result["workflows"], resource, observations, dict(packet))
    if result["memory_probe_results"] != []:
        fail("Mapper recall is advisory and cannot claim probe execution", f"{path}.memory_probe_results")
    memory_probe_results = validate_mapper_memory_probe_results(
        result["memory_probe_results"],
        packet,
        discovery,
        f"{path}.memory_probe_results",
    )
    evidence_ids = {
        row["evidence_id"] for row in discovery["evidence"]
    }
    validate_workflows(
        {"workflows": result["workflows"]}, evidence_ids, path
    )
    expected_attestation = {
        "packet_status": "received",
        "execution_status": discovery["status"],
        "browser_evidence_ids": sorted(evidence_ids),
        "memory_probe_action_ids": sorted(
            row["action_id"] for row in memory_probe_results
        ),
    }
    if result["attestation"] != expected_attestation:
        fail(
            "Mapper result attestation does not match its execution evidence",
            f"{path}.attestation",
        )
    if has_secret(result):
        fail("Mapper result contains secret-like content", path)
    verify_artifact_seal(result, path)
    return result


def _evidence_receipts(result: Mapping[str, Any]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for phase, evidence in (
        ("discovery", result["discovery"]["evidence"]),
        ("cleanup", result["discovery"]["cleanup"]["evidence"]),
    ):
        rows.extend(
            {
                "evidence_id": row["evidence_id"],
                "phase": phase,
                "evidence_digest": document_digest(row),
            }
            for row in evidence
        )
    return sorted(rows, key=lambda row: (row["evidence_id"], row["phase"]))


def build_mapper_validation_receipt(
    result: Mapping[str, Any],
    packet: Mapping[str, Any],
    source_intake: Mapping[str, Any],
    *,
    run_dir: Path,
    evaluated_at: str,
) -> dict[str, Any]:
    validate_timestamp(evaluated_at, "evaluated_at")
    validated = validate_mapper_result(result, packet, source_intake, run_dir=run_dir)
    from .mapper_discovery import load_rounds
    _, receipts, _ = load_rounds(run_dir)
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "mapper-validation",
            "run_id": validated["run_id"],
            "status": "accepted",
            "validation_scope": "native-host-discovery-provenance",
            "round_receipt_digests": [document_digest(row) for row in receipts],
            "evaluated_at": evaluated_at,
            "actor": dict(validated["actor"]),
            "mapper_packet_digest": document_digest(dict(packet)),
            "intake_digest": document_digest(dict(source_intake)),
            "mapper_result_digest": document_digest(validated),
            "browser_evidence": _evidence_receipts(validated),
            "memory": project_mapper_memory_receipts(packet, validated),
        }
    )


def validate_mapper_validation_receipt(
    value: Any,
    result: Mapping[str, Any],
    packet: Mapping[str, Any],
    source_intake: Mapping[str, Any],
    path: str = "mapper-validation:$",
    *,
    run_dir: Path,
) -> dict[str, Any]:
    receipt = expect_object(value, path)
    expect_keys(
        receipt,
        path,
        required={
            "schema_version", "kind", "run_id", "status", "evaluated_at",
            "validation_scope", "round_receipt_digests",
            "actor", "mapper_packet_digest", "intake_digest",
            "mapper_result_digest", "browser_evidence", "memory",
            "content_digest",
        },
    )
    if receipt["schema_version"] != SCHEMA_VERSION or receipt["kind"] != "mapper-validation":
        fail("Mapper validation must use the current schema contract", path)
    if receipt["status"] != "accepted":
        fail("Mapper validation status must be accepted", f"{path}.status")
    if receipt["validation_scope"] != "native-host-discovery-provenance":
        fail("Mapper validation scope is not supported", f"{path}.validation_scope")
    validate_timestamp(receipt["evaluated_at"], f"{path}.evaluated_at")
    expected = build_mapper_validation_receipt(
        result, packet, source_intake, run_dir=run_dir, evaluated_at=receipt["evaluated_at"]
    )
    if canonical_json(receipt) != canonical_json(expected):
        fail("Mapper validation differs from its canonical authority", path)
    return receipt


def require_mapper_execution_authority(
    run_dir: Path,
    packet: Mapping[str, Any],
    source_intake: Mapping[str, Any],
) -> dict[str, Any]:
    result_path = Path(run_dir) / MAPPER_RESULT_RELATIVE_PATH
    receipt_path = Path(run_dir) / MAPPER_VALIDATION_RELATIVE_PATH
    result = validate_mapper_result(
        read_mapper_authority(result_path), packet, source_intake, run_dir=run_dir
    )
    receipt = validate_mapper_validation_receipt(
        read_mapper_authority(receipt_path), result, packet, source_intake, run_dir=run_dir
    )
    return {"run_dir": Path(run_dir), "result": result, "receipt": receipt}


def validate_mapper_plan_result(
    plan: Mapping[str, Any], result: Mapping[str, Any]
) -> None:
    contract = expect_object(plan.get("contract"), "plan:$.contract")
    discovery = expect_object(contract.get("discovery"), "plan:$.contract.discovery")
    if canonical_json(discovery) != canonical_json(result["discovery"]):
        fail(
            "final plan discovery must exactly match the accepted Mapper result",
            "plan:$.contract.discovery",
        )
    if canonical_json(plan.get("workflows")) != canonical_json(result["workflows"]):
        fail(
            "final plan workflows must exactly match the accepted Mapper workflow map",
            "plan:$.workflows",
        )


def require_plan_mapper_execution_authority(
    run_dir: Path, plan: Mapping[str, Any]
) -> dict[str, Any] | None:
    """Require Mapper execution exactly when the plan routes that role."""

    intake = expect_object(plan.get("contract"), "plan:$.contract").get("intake")
    intake_value = expect_object(intake, "plan:$.contract.intake")
    mapper_required = next(
        row["status"]
        for row in intake_value["role_assessments"]
        if row["role"] == "mapper"
    ) == "required"
    if not mapper_required:
        return None
    mapper = load_mapper_packet_authority(run_dir, intake_value)
    execution = require_mapper_execution_authority(
        run_dir, mapper["packet"], mapper["source_intake"]
    )
    validate_mapper_plan_result(plan, execution["result"])
    return {**mapper, **execution}
