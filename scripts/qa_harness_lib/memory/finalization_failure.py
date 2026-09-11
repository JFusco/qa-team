"""Sealed authority for a failed post-finalization learning reduction."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    document_digest,
    expect_digest,
    expect_keys,
    expect_object,
    expect_stable_id,
    expect_string,
    seal_artifact,
    verify_artifact_seal,
)
from .artifacts import validate_memory_catalog
from .constants import MEMORY_SCHEMA_VERSION
from .security import validate_timestamp

FINALIZATION_FAILURE_RELATIVE_PATH = Path(
    "learning/finalization-failure.json"
)

__all__ = [
    "FINALIZATION_FAILURE_RELATIVE_PATH",
    "build_finalization_failure",
    "validate_finalization_failure",
]


def validate_finalization_failure(
    value: Any,
    *,
    run_id: str,
    namespace: Mapping[str, Any],
    projected_report: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate the exact projection snapshot and typed failure receipt."""

    receipt = expect_object(value, "learning-finalization-failure:$")
    expect_keys(
        receipt,
        "learning-finalization-failure:$",
        required={
            "schema_version",
            "kind",
            "run_id",
            "evaluated_at",
            "catalog_before",
            "projected_report_digest",
            "transaction_digest",
            "failure",
            "content_digest",
        },
    )
    if (
        receipt["schema_version"] != MEMORY_SCHEMA_VERSION
        or receipt["kind"] != "learning-finalization-failure"
        or expect_stable_id(receipt["run_id"], "learning-finalization-failure:$.run_id")
        != run_id
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FAILURE_IDENTITY_INVALID",
            "learning finalization failure belongs to a different run or schema",
            path="learning-finalization-failure:$",
        )
    validate_timestamp(
        receipt["evaluated_at"],
        "learning-finalization-failure:$.evaluated_at",
    )
    validate_memory_catalog(
        receipt["catalog_before"],
        "learning-finalization-failure:$.catalog_before",
        namespace=namespace,
    )
    expected_report_digest = expect_digest(
        receipt["projected_report_digest"],
        "learning-finalization-failure:$.projected_report_digest",
    )
    transaction_digest = receipt["transaction_digest"]
    if transaction_digest is not None:
        expect_digest(
            transaction_digest,
            "learning-finalization-failure:$.transaction_digest",
        )
    failure = expect_object(
        receipt["failure"], "learning-finalization-failure:$.failure"
    )
    expect_keys(
        failure,
        "learning-finalization-failure:$.failure",
        required={"code", "path"},
    )
    expect_string(failure["code"], "learning-finalization-failure:$.failure.code")
    if failure["path"] is not None:
        expect_string(
            failure["path"], "learning-finalization-failure:$.failure.path"
        )
    verify_artifact_seal(receipt, "learning-finalization-failure:$")
    if (
        projected_report is not None
        and document_digest(projected_report) != expected_report_digest
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FAILURE_REPORT_MISMATCH",
            "failure receipt differs from the canonically projected final report",
            path="learning-finalization-failure:$.projected_report_digest",
            details={
                "expected": document_digest(projected_report),
                "received": expected_report_digest,
            },
        )
    return receipt


def build_finalization_failure(
    *,
    run_id: str,
    evaluated_at: str,
    catalog_before: Mapping[str, Any],
    projected_report: Mapping[str, Any],
    transaction_digest: str | None,
    error: HarnessError,
    namespace: Mapping[str, Any],
) -> dict[str, Any]:
    """Seal the immutable inputs needed to reproduce a blocked report."""

    receipt = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "learning-finalization-failure",
            "run_id": run_id,
            "evaluated_at": evaluated_at,
            "catalog_before": dict(catalog_before),
            "projected_report_digest": document_digest(projected_report),
            "transaction_digest": transaction_digest,
            "failure": {"code": error.error_code, "path": error.path},
        }
    )
    return validate_finalization_failure(
        receipt,
        run_id=run_id,
        namespace=namespace,
        projected_report=projected_report,
    )
