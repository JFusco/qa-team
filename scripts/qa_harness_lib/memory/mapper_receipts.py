"""Deterministic Mapper-memory delivery, probe, and receipt projections.

Mapper recall is advisory.  A workflow record is physically delivered when it
appears in the exact sealed Mapper packet. It is causally used only when the Mapper
returns a packet-compiled, read-only probe result bound to fresh discovery
evidence.  Similarity between remembered and newly mapped workflow prose is
deliberately irrelevant.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ..core import (
    canonical_json,
    digest,
    document_digest,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    validate_action_observation,
)
from .security import timestamp_value, validate_timestamp
from .records import memory_record_source_run_ids

MAPPER_MEMORY_STATUSES = {
    "disabled",
    "empty",
    "omitted",
    "delivered",
    "delivered-with-omissions",
}

__all__ = [
    "MAPPER_MEMORY_STATUSES",
    "build_mapper_memory_projection",
    "build_mapper_memory_probe_result",
    "project_mapper_memory_receipts",
    "validate_mapper_memory_probe_results",
]


def _record_payload(record: Mapping[str, Any]) -> Mapping[str, Any]:
    aggregate = record.get("aggregate_payload")
    if aggregate is not None:
        return expect_object(aggregate, "mapper-memory:$.record.aggregate_payload")
    observations = list(record["observations"])
    return max(
        observations,
        key=lambda item: (
            timestamp_value(item["observed_at"]),
            item["observation_id"],
        ),
    )["payload"]


def _compile_record_probes(record: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Compile only read-only typed workflow operations from one record."""

    workflow = _record_payload(record)["workflow"]
    rows: list[dict[str, Any]] = []
    for step in workflow["steps"]:
        for operation in step["execution"]:
            if operation["mutation"] != "none":
                continue
            payload = {
                "memory_id": record["memory_id"],
                "record_digest": record["content_digest"],
                "workflow_id": workflow["workflow_id"],
                "workflow_step_id": step["step_id"],
                "operation_id": operation["operation_id"],
                "action": operation["action"],
                "target": dict(operation["target"]),
                "parameters": dict(operation["parameters"]),
                "expected": dict(operation["expected"]),
                "timeout_ms": operation["timeout_ms"],
            }
            rows.append({"action_id": digest("qamap", payload), **payload})
    return sorted(
        rows,
        key=lambda row: (
            row["memory_id"],
            row["workflow_id"],
            row["workflow_step_id"],
            row["operation_id"],
            row["action_id"],
        ),
    )


def _delivery(match: Mapping[str, Any], probes: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    record = match["record"]
    payload = {
        "memory_id": record["memory_id"],
        "memory_kind": record["memory_kind"],
        "record_digest": record["content_digest"],
        "match_digest": document_digest(dict(match)),
        "source_run_ids": memory_record_source_run_ids(record),
        "probe_action_ids": sorted(
            row["action_id"]
            for row in probes
            if row["memory_id"] == record["memory_id"]
        ),
    }
    return {**payload, "delivery_digest": document_digest(payload)}


def build_mapper_memory_projection(
    memory_results: Mapping[str, Any],
    eligible_matches: Sequence[Mapping[str, Any]],
    *,
    max_bytes: int,
) -> dict[str, Any]:
    """Project a bounded packet surface with exact deliveries and safe probes."""

    matches = [dict(match) for match in eligible_matches]
    omitted: list[str] = []
    while True:
        probes = [
            probe
            for match in matches
            for probe in _compile_record_probes(match["record"])
        ]
        probes.sort(key=lambda row: (row["memory_id"], row["action_id"]))
        deliveries = [_delivery(match, probes) for match in matches]
        projection = {
            "results_digest": memory_results["content_digest"],
            "namespace": memory_results["namespace"],
            "status": memory_results["status"],
            "evaluated_at": memory_results["evaluated_at"],
            "authority": "advisory-only",
            "satisfies_current_run_evidence": False,
            "matches": matches,
            "deliveries": deliveries,
            "delivery_set_digest": document_digest(deliveries),
            "probes": probes,
            "omissions": {
                "reason": "packet-byte-cap" if omitted else "none",
                "record_count": len(omitted),
                "memory_ids": sorted(omitted),
            },
        }
        if len(canonical_json(projection).encode("utf-8")) <= max_bytes:
            return projection
        if not matches:
            fail(
                "mapper memory projection metadata exceeds its deterministic byte cap",
                "memory-results:$",
            )
        omitted.append(matches.pop()["record"]["memory_id"])


def build_mapper_memory_probe_result(
    probe: Mapping[str, Any],
    observed: Mapping[str, Any],
    evidence_ids: Sequence[str],
    *,
    observed_at: str,
) -> dict[str, Any]:
    """Build one explicit result for a packet-compiled Mapper probe."""

    return {
        "memory_id": probe["memory_id"],
        "action_id": probe["action_id"],
        "action_digest": document_digest(dict(probe)),
        "status": "completed",
        "observed_at": observed_at,
        "observed": dict(observed),
        "evidence_ids": sorted(set(evidence_ids)),
    }


def _packet_probes(packet: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    memory = packet.get("memory")
    if memory is None:
        return {}
    return {row["action_id"]: row for row in memory["probes"]}


def validate_mapper_memory_probe_results(
    value: Any,
    packet: Mapping[str, Any],
    discovery: Mapping[str, Any],
    path: str,
) -> list[dict[str, Any]]:
    """Validate explicit probe execution against packet actions and fresh evidence."""

    probes = _packet_probes(packet)
    evidence = {row["evidence_id"]: row for row in discovery["evidence"]}
    rows = expect_list(value, path)
    validated: list[dict[str, Any]] = []
    for index, raw in enumerate(rows):
        item_path = f"{path}[{index}]"
        row = expect_object(raw, item_path)
        expect_keys(
            row,
            item_path,
            required={
                "memory_id",
                "action_id",
                "action_digest",
                "status",
                "observed_at",
                "observed",
                "evidence_ids",
            },
        )
        memory_id = expect_stable_id(row["memory_id"], f"{item_path}.memory_id")
        action_id = expect_stable_id(row["action_id"], f"{item_path}.action_id")
        probe = probes.get(action_id)
        if probe is None:
            fail(
                "Mapper memory probe result is not packet-compiled",
                f"{item_path}.action_id",
            )
        if memory_id != probe["memory_id"]:
            fail(
                "Mapper memory probe result belongs to a different record",
                f"{item_path}.memory_id",
            )
        action_digest = expect_digest(
            row["action_digest"], f"{item_path}.action_digest"
        )
        if action_digest != document_digest(dict(probe)):
            fail(
                "Mapper memory probe result is bound to a different action",
                f"{item_path}.action_digest",
            )
        if expect_enum(
            row["status"], f"{item_path}.status", {"completed"}
        ) != "completed":
            raise AssertionError("unreachable")
        observed_at = validate_timestamp(
            row["observed_at"], f"{item_path}.observed_at"
        )
        if observed_at != discovery["observed_at"]:
            fail(
                "Mapper memory probe evidence is stale for this discovery",
                f"{item_path}.observed_at",
            )
        observed = validate_action_observation(
            row["observed"], f"{item_path}.observed", stored=True
        )
        if observed["predicate"] != probe["expected"]["predicate"]:
            fail(
                "Mapper memory probe observation is not comparable to its expected predicate",
                f"{item_path}.observed.predicate",
            )
        evidence_ids = expect_id_list(
            row["evidence_ids"], f"{item_path}.evidence_ids", nonempty=True
        )
        if evidence_ids != sorted(set(evidence_ids)):
            fail(
                "Mapper memory probe evidence IDs must be unique and sorted",
                f"{item_path}.evidence_ids",
            )
        missing = sorted(set(evidence_ids) - set(evidence))
        if missing:
            fail(
                "Mapper memory probe references evidence outside this discovery",
                f"{item_path}.evidence_ids",
                details={"missing": missing},
            )
        unsafe = sorted(
            evidence_id
            for evidence_id in evidence_ids
            if evidence[evidence_id]["redaction_status"] != "reviewed-safe"
        )
        if unsafe:
            fail(
                "Mapper memory probe requires reviewed-safe discovery evidence",
                f"{item_path}.evidence_ids",
                details={"unsafe": unsafe},
            )
        validated.append(row)
    expected = sorted(validated, key=lambda row: (row["memory_id"], row["action_id"]))
    if validated != expected:
        fail("Mapper memory probe results must be sorted", path)
    action_ids = [row["action_id"] for row in validated]
    if len(action_ids) != len(set(action_ids)):
        fail("Mapper memory probe actions may be reported only once", path)
    return validated


def _memory_status(memory: Mapping[str, Any] | None) -> str:
    if memory is None:
        return "disabled"
    if memory["omissions"]["record_count"] and not memory["deliveries"]:
        return "omitted"
    if not memory["deliveries"]:
        return "empty"
    if memory["omissions"]["record_count"]:
        return "delivered-with-omissions"
    return "delivered"


def project_mapper_memory_receipts(
    packet: Mapping[str, Any], result: Mapping[str, Any]
) -> dict[str, Any]:
    """Derive sealed per-record receipts solely from packet and explicit proof."""

    memory = packet.get("memory")
    proofs = result.get("memory_probe_results", [])
    proofs_by_memory: dict[str, list[Mapping[str, Any]]] = {}
    for proof in proofs:
        proofs_by_memory.setdefault(proof["memory_id"], []).append(proof)
    evidence = {
        row["evidence_id"]: row for row in result["discovery"]["evidence"]
    }
    records: list[dict[str, Any]] = []
    for delivery in [] if memory is None else memory["deliveries"]:
        delivered_proofs = proofs_by_memory.get(delivery["memory_id"], [])
        evidence_ids = sorted(
            {
                evidence_id
                for proof in delivered_proofs
                for evidence_id in proof["evidence_ids"]
            }
        )
        matched = [
            proof
            for proof in delivered_proofs
            if canonical_json(proof["observed"])
            == canonical_json(
                next(
                    probe
                    for probe in memory["probes"]
                    if probe["action_id"] == proof["action_id"]
                )["expected"]
            )
        ]
        required_probe_ids = set(delivery["probe_action_ids"])
        executed_probe_ids = {
            proof["action_id"] for proof in delivered_proofs
        }
        complete_probe_set = bool(required_probe_ids) and (
            required_probe_ids == executed_probe_ids
        )
        if not delivered_proofs:
            use = "not-exercised"
            validation = "not-evaluated"
            impact = "none"
        elif not complete_probe_set:
            use = "delivered"
            validation = "not-evaluated"
            impact = "none"
        else:
            use = "applied"
            validation = (
                "confirmed"
                if len(matched) == len(required_probe_ids)
                else "not-evaluated"
            )
            impact = "focused-retest"
        records.append(
            seal_artifact(
                {
                    "memory_id": delivery["memory_id"],
                    "memory_kind": delivery["memory_kind"],
                    "record_digest": delivery["record_digest"],
                    "delivery_digest": delivery["delivery_digest"],
                    "source_run_ids": delivery["source_run_ids"],
                    "use": use,
                    "validation": validation,
                    "product_conformance": (
                        "fail" if len(matched) < len(delivered_proofs)
                        else "pass" if complete_probe_set
                        else "not-evaluated"
                    ),
                    "impact": impact,
                    "probe_action_ids": delivery["probe_action_ids"],
                    "executed_probe_action_ids": sorted(
                        proof["action_id"] for proof in delivered_proofs
                    ),
                    "evidence": [
                        {
                            "evidence_id": evidence_id,
                            "evidence_digest": document_digest(evidence[evidence_id]),
                        }
                        for evidence_id in evidence_ids
                    ],
                }
            )
        )
    records.sort(key=lambda row: row["memory_id"])
    omissions = (
        {"reason": "none", "record_count": 0, "memory_ids": []}
        if memory is None
        else dict(memory["omissions"])
    )
    return {
        "status": _memory_status(memory),
        "recall_status": None if memory is None else memory["status"],
        "results_digest": None if memory is None else memory["results_digest"],
        "delivery_set_digest": (
            None if memory is None else memory["delivery_set_digest"]
        ),
        "receipt_set_digest": document_digest(records),
        "records": records,
        "omissions": omissions,
    }
