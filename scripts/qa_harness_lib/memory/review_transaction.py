"""Immutable recovery plans for guarded memory review transitions."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    expect_object,
    seal_artifact,
    verify_artifact_seal,
)
from .artifacts import validate_memory_artifact, validate_memory_catalog
from .configuration import (
    LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
    MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
    build_memory_review_queue,
    validate_learning_session,
)
from .operations import plan_memory_promotion
from .review import (
    build_learning_report,
    build_memory_review_receipt,
    validate_learning_report,
    validate_memory_review_approval,
    validate_memory_review_queue,
)
from .run_finalization_artifacts import read_canonical_finalization_artifact

REVIEW_TRANSACTION_RELATIVE_PATH = Path("learning/review-transaction.json")
REVIEW_OUTPUT_RELATIVE_PATHS = {
    "promotion": MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
    "receipt": MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
    "report": LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
}

__all__ = [
    "REVIEW_OUTPUT_RELATIVE_PATHS",
    "REVIEW_TRANSACTION_RELATIVE_PATH",
    "build_review_transaction",
    "review_output_state",
    "validate_review_outputs",
    "validate_review_transaction",
]


def review_output_state(paths: Mapping[str, Path]) -> tuple[bool, bool]:
    existing = [path.exists() or path.is_symlink() for path in paths.values()]
    return any(existing), all(existing)


def _approved_candidates(
    candidates: Mapping[str, Any], approval: Mapping[str, Any]
) -> dict[str, Any]:
    by_id = {item["candidate_id"]: item for item in candidates["candidates"]}
    filtered = {
        key: value for key, value in candidates.items() if key != "content_digest"
    }
    filtered["candidates"] = [
        by_id[item["candidate_id"]]
        for item in approval["decisions"]
        if item["decision"] == "approve"
    ]
    return validate_memory_artifact(seal_artifact(filtered), "memory-candidates")


def _promotion_approval(approval: Mapping[str, Any]) -> dict[str, Any]:
    approved = [
        item for item in approval["decisions"] if item["decision"] == "approve"
    ]
    return {
        "approved": [item["candidate_id"] for item in approved],
        "details": {
            item["candidate_id"]: item["details"] for item in approved
        },
    }


def _authority_digests(
    session: Mapping[str, Any],
    candidates: Mapping[str, Any],
    queue: Mapping[str, Any],
    approval: Mapping[str, Any],
    initial_promotion: Mapping[str, Any],
    initial_report: Mapping[str, Any],
) -> dict[str, str]:
    return {
        "session": session["content_digest"],
        "candidates": candidates["content_digest"],
        "review_queue": queue["content_digest"],
        "approval": approval["content_digest"],
        "initial_promotion": initial_promotion["content_digest"],
        "initial_report": initial_report["content_digest"],
    }


def build_review_transaction(
    *,
    session: Mapping[str, Any],
    candidates: Mapping[str, Any],
    queue: Mapping[str, Any],
    approval: Mapping[str, Any],
    initial_promotion: Mapping[str, Any],
    initial_report: Mapping[str, Any],
    catalog_before: Mapping[str, Any],
) -> dict[str, Any]:
    """Purely derive an exact review transition before catalog mutation."""

    session_value = validate_learning_session(session)
    candidates_value = validate_memory_artifact(
        dict(candidates), "memory-candidates"
    )
    before = validate_memory_catalog(
        dict(catalog_before),
        "memory-review-transaction:$.catalog_before",
        namespace=session_value["namespace"],
    )
    initial_promotion_value = validate_memory_artifact(
        dict(initial_promotion), "memory-promotion", candidates=candidates_value
    )
    queue_value = validate_memory_review_queue(
        queue, session=session_value, candidates=candidates_value
    )
    expected_queue = build_memory_review_queue(
        session_value, candidates_value, initial_promotion_value
    )
    approval_value = validate_memory_review_approval(
        approval,
        queue=queue_value,
        session=session_value,
        candidates=candidates_value,
    )
    if before["content_digest"] != approval_value["expected_catalog_digest"]:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "MEMORY_CATALOG_CONFLICT",
            "catalog snapshot differs from the exact review approval authority",
            details={
                "expected": approval_value["expected_catalog_digest"],
                "actual": before["content_digest"],
            },
        )
    initial_report_value = validate_learning_report(
        initial_report, catalog=before
    )
    expected_report_bindings = {
        "session_digest": session_value["content_digest"],
        "candidates_digest": candidates_value["content_digest"],
        "review_queue_digest": queue_value["content_digest"],
        "review_receipt_digest": None,
        "promotion_digest": initial_promotion_value["content_digest"],
        "status": "partial",
        "next_action": "memory-review",
    }
    if (
        canonical_json(queue_value) != canonical_json(expected_queue)
        or initial_promotion_value["catalog_after_digest"]
        != before["content_digest"]
        or any(
            initial_report_value[field] != expected
            for field, expected in expected_report_bindings.items()
        )
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_INITIAL_LINEAGE_MISMATCH",
            "initial review artifacts do not form one exact catalog lineage",
        )
    approved_candidates = _approved_candidates(candidates_value, approval_value)
    promotion, catalog_after = plan_memory_promotion(
        approved_candidates,
        before,
        _promotion_approval(approval_value),
        evaluated_at=approval_value["evaluated_at"],
    )
    receipt = build_memory_review_receipt(
        session=session_value,
        queue=queue_value,
        approval=approval_value,
        candidates=candidates_value,
        promotion=promotion,
    )
    report = build_learning_report(
        session=session_value,
        candidates=candidates_value,
        queue=queue_value,
        promotion=promotion,
        review_receipt=receipt,
        catalog=catalog_after,
        trace=initial_report_value["trace"],
    )
    return seal_artifact(
        {
            "schema_version": candidates_value["schema_version"],
            "kind": "memory-review-transaction",
            "run_id": session_value["run_id"],
            "evaluated_at": approval_value["evaluated_at"],
            "authority_digests": _authority_digests(
                session_value,
                candidates_value,
                queue_value,
                approval_value,
                initial_promotion_value,
                initial_report_value,
            ),
            "approval": approval_value,
            "catalog_before": before,
            "catalog_after_digest": catalog_after["content_digest"],
            "approved_candidates": approved_candidates,
            "outputs": {
                "promotion": promotion,
                "receipt": receipt,
                "report": report,
            },
        }
    )


def validate_review_transaction(
    value: Any,
    *,
    session: Mapping[str, Any],
    candidates: Mapping[str, Any],
    queue: Mapping[str, Any],
    approval: Mapping[str, Any],
    initial_promotion: Mapping[str, Any],
    initial_report: Mapping[str, Any],
    path: Path,
) -> dict[str, Any]:
    transaction = expect_object(value, "memory-review-transaction:$")
    required = {
        "schema_version",
        "kind",
        "run_id",
        "evaluated_at",
        "authority_digests",
        "approval",
        "catalog_before",
        "catalog_after_digest",
        "approved_candidates",
        "outputs",
        "content_digest",
    }
    if set(transaction) != required:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_TRANSACTION_INVALID",
            "review recovery transaction fields are invalid",
            path=str(path),
        )
    verify_artifact_seal(transaction, "memory-review-transaction:$")
    authority = expect_object(
        transaction["authority_digests"],
        "memory-review-transaction:$.authority_digests",
    )
    if authority.get("approval") != approval["content_digest"]:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_CONFLICT",
            "existing review transaction is bound to a different approval",
            path=str(path),
        )
    expected = build_review_transaction(
        session=session,
        candidates=candidates,
        queue=queue,
        approval=approval,
        initial_promotion=initial_promotion,
        initial_report=initial_report,
        catalog_before=expect_object(
            transaction["catalog_before"],
            "memory-review-transaction:$.catalog_before",
        ),
    )
    if canonical_json(transaction) != canonical_json(expected):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_TRANSACTION_CONFLICT",
            "review recovery transaction differs from exact review authority",
            path=str(path),
        )
    return transaction


def validate_review_outputs(
    paths: Mapping[str, Path], transaction: Mapping[str, Any]
) -> tuple[bool, bool]:
    any_outputs, all_outputs = review_output_state(paths)
    for field, path in paths.items():
        if not path.exists() and not path.is_symlink():
            continue
        stored = read_canonical_finalization_artifact(path)
        if canonical_json(stored) != canonical_json(transaction["outputs"][field]):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_ARTIFACT_CONFLICT",
                "partial review output differs from the recovery transaction",
                path=str(path),
            )
    return any_outputs, all_outputs
