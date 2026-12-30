"""Exact browser-result projections consumed by specialist handoffs."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    canonical_json,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string_list,
    fail,
    validate_action_observation,
    validate_evidence,
)
from .capture import validate_evidence_capture_reference

__all__ = [
    "execution_proof_index",
    "validate_action_result_projection",
    "validate_checkpoint_execution_projection",
    "validate_execution_case_projection",
    "validate_execution_evidence",
]

CALL_STATUSES = {"completed", "error", "timed-out", "interrupted"}
EXPECTATION_OUTCOMES = {"matched", "mismatched"}


def validate_execution_evidence(
    execution: dict[str, Any], execution_case_id: str, status: str, item_path: str,
    context: dict[str, Any], evidence_ids: set[str],
) -> tuple[dict[str, dict[str, Any]], set[str]]:
    """Validate one execution's evidence and exact capture-index coverage."""

    bound_capture_digests = set(
        expect_string_list(
            execution.get("capture_index_digests", []),
            f"{item_path}.capture_index_digests",
            nonempty=context["capture_mode"] == "required",
        )
    )
    unknown_capture_indexes = sorted(
        bound_capture_digests - set(context["capture_indexes"])
    )
    if unknown_capture_indexes:
        fail(
            "execution references an unknown capture index",
            f"{item_path}.capture_index_digests",
            details=unknown_capture_indexes,
        )
    for capture_digest in bound_capture_digests:
        capture_index = context["capture_indexes"][capture_digest]
        if (
            capture_index["case_id"] != execution_case_id
            or capture_index["browser_profile_id"] != execution["browser_profile"]
            or capture_index["persona_id"] != execution["persona"]
        ):
            fail(
                "execution capture index context does not match the execution",
                f"{item_path}.capture_index_digests",
            )
    execution_evidence_ids: set[str] = set()
    execution_evidence: dict[str, dict[str, Any]] = {}
    observed_capture_refs: set[tuple[str, str]] = set()
    evidence_values = expect_list(execution["evidence"], f"{item_path}.evidence")
    for evidence_index, raw_evidence in enumerate(evidence_values):
        evidence_path = f"{item_path}.evidence[{evidence_index}]"
        evidence = validate_evidence(raw_evidence, evidence_path)
        evidence_id = evidence["evidence_id"]
        if evidence_id in evidence_ids:
            fail(
                "duplicate evidence_id within handoff",
                f"{evidence_path}.evidence_id",
            )
        evidence_ids.add(evidence_id)
        execution_evidence_ids.add(evidence_id)
        execution_evidence[evidence_id] = evidence
        capture_ref = validate_evidence_capture_reference(
            evidence,
            context["capture_indexes"],
            bound_capture_digests,
            evidence_path,
        )
        if capture_ref is not None:
            if capture_ref in observed_capture_refs:
                fail(
                    "a Playwright checkpoint may be bound to only one evidence record",
                    evidence_path,
                )
            observed_capture_refs.add(capture_ref)
    expected_capture_refs = {
        (capture_digest, capture["checkpoint_id"])
        for capture_digest in bound_capture_digests
        for capture in context["capture_indexes"][capture_digest]["captures"]
        if capture["status"] == "succeeded"
    }
    if observed_capture_refs != expected_capture_refs:
        fail(
            "execution screenshot evidence must bind every successful Playwright checkpoint",
            f"{item_path}.evidence",
            details={
                "expected": sorted([list(item) for item in expected_capture_refs]),
                "received": sorted([list(item) for item in observed_capture_refs]),
            },
        )
    if (
        context["capture_mode"] == "required"
        and not expected_capture_refs
        and status != "blocked"
    ):
        fail(
            "a screenshot-required execution without a successful capture must be blocked",
            item_path,
        )
    return execution_evidence, execution_evidence_ids


def validate_action_result_projection(
    value: Any, path: str = "action-result-projection:$", *, stored: bool = False
) -> dict[str, Any]:
    """Validate one lossless projection of a persisted compiled-action result."""

    row = expect_object(value, path)
    expect_keys(
        row,
        path,
        required={
            "sequence",
            "case_id",
            "checkpoint_id",
            "action_id",
            "action_digest",
            "result_id",
            "result_digest",
            "status",
            "expectation_outcome",
            "observed",
            "evidence_ids",
        },
    )
    expect_int(row["sequence"], f"{path}.sequence", minimum=1)
    for field in ("case_id", "checkpoint_id", "action_id", "result_id"):
        expect_stable_id(row[field], f"{path}.{field}")
    for field in ("action_digest", "result_digest"):
        expect_digest(row[field], f"{path}.{field}")
    expect_enum(row["status"], f"{path}.status", CALL_STATUSES)
    expect_enum(
        row["expectation_outcome"],
        f"{path}.expectation_outcome",
        EXPECTATION_OUTCOMES,
    )
    validate_action_observation(row["observed"], f"{path}.observed", stored=stored)
    evidence_ids = expect_id_list(row["evidence_ids"], f"{path}.evidence_ids")
    if evidence_ids != sorted(evidence_ids):
        fail("action-result evidence IDs must be sorted", f"{path}.evidence_ids")
    return row


def execution_proof_index(
    proof: Mapping[str, Any] | None,
) -> tuple[dict[tuple[str, str], list[dict[str, Any]]], set[str]]:
    """Index one validated proof by planned checkpoint and executable case."""

    by_checkpoint: dict[tuple[str, str], list[dict[str, Any]]] = {}
    case_ids: set[str] = set()
    for row in [] if proof is None else proof["action_results"]:
        by_checkpoint.setdefault(
            (row["case_id"], row["checkpoint_id"]), []
        ).append(row)
        if row["checkpoint_id"] != "accessibility-readiness":
            case_ids.add(row["case_id"])
    return by_checkpoint, case_ids


def validate_checkpoint_execution_projection(
    proof: Mapping[str, Any] | None,
    proof_by_checkpoint: Mapping[tuple[str, str], list[dict[str, Any]]],
    *,
    case_id: str,
    checkpoint_id: str,
    checkpoint_status: str,
    action_results: Any,
    evidence_ids: list[str],
    source_kind: str,
    path: str,
    stored: bool = False,
) -> list[dict[str, Any]]:
    """Require a checkpoint to equal its ordered persisted browser results."""

    rows = [
        validate_action_result_projection(item, f"{path}.action_results[{index}]", stored=stored)
        for index, item in enumerate(
            expect_list(
                action_results,
                f"{path}.action_results",
                nonempty=checkpoint_status != "not-run",
            )
        )
    ]
    if rows != sorted(rows, key=lambda item: item["sequence"]):
        fail(
            "checkpoint action results must follow browser queue order",
            f"{path}.action_results",
        )
    action_ids = [row["action_id"] for row in rows]
    result_ids = [row["result_id"] for row in rows]
    sequences = [row["sequence"] for row in rows]
    if (
        len(action_ids) != len(set(action_ids))
        or len(result_ids) != len(set(result_ids))
        or len(sequences) != len(set(sequences))
    ):
        fail(
            "checkpoint action results must have unique action, result, and sequence IDs",
            f"{path}.action_results",
        )
    for index, row in enumerate(rows):
        if row["case_id"] != case_id:
            fail(
                "checkpoint action result belongs to a different case",
                f"{path}.action_results[{index}].case_id",
            )
        if row["checkpoint_id"] != checkpoint_id:
            fail(
                "checkpoint action result belongs to a different checkpoint",
                f"{path}.action_results[{index}].checkpoint_id",
            )

    if proof is not None:
        expected_rows = list(proof_by_checkpoint.get((case_id, checkpoint_id), []))
        if not expected_rows and (rows or checkpoint_status != "not-run"):
            fail("checkpoint has no packet-compiled browser result proof", path)
        if canonical_json(rows) != canonical_json(expected_rows):
            fail(
                "checkpoint action results do not match persisted browser result proof",
                f"{path}.action_results",
                details={
                    "expected_action_ids": [row["action_id"] for row in expected_rows],
                    "received_action_ids": action_ids,
                    "expected_result_digests": [
                        row["result_digest"] for row in expected_rows
                    ],
                    "received_result_digests": [
                        row["result_digest"] for row in rows
                    ],
                },
            )

    if not rows:
        expected_status = "not-run"
    elif any(row["status"] != "completed" for row in rows):
        expected_status = "blocked"
    elif source_kind == "unknown":
        expected_status = "needs-product-decision"
    elif any(row["expectation_outcome"] == "mismatched" for row in rows):
        expected_status = "fail"
    else:
        expected_status = "pass"
    expected_evidence_ids = sorted(
        {
            evidence_id
            for row in rows
            for evidence_id in row["evidence_ids"]
        }
    )
    if checkpoint_status != expected_status:
        fail(
            "checkpoint status does not match its exact browser action results",
            f"{path}.status",
            details={
                "expected": expected_status,
                "received": checkpoint_status,
                "action_ids": [row["action_id"] for row in rows],
                "result_digests": [row["result_digest"] for row in rows],
            },
        )
    if evidence_ids != expected_evidence_ids:
        fail(
            "checkpoint evidence does not match its exact browser action results",
            f"{path}.evidence_ids",
            details={
                "expected": expected_evidence_ids,
                "received": evidence_ids,
            },
        )
    return rows


def validate_execution_case_projection(
    proof: Mapping[str, Any] | None,
    execution_case_ids: set[str],
    proof_case_ids: set[str],
    path: str,
) -> None:
    """Require one handoff execution for every case represented by the queue."""

    if proof is not None and execution_case_ids != proof_case_ids:
        fail(
            "handoff executions must exactly cover the completed browser queue cases",
            f"{path}.executions",
            details={
                "missing": sorted(proof_case_ids - execution_case_ids),
                "unexpected": sorted(execution_case_ids - proof_case_ids),
            },
        )
