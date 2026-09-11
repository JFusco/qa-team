"""Artifact-derived retention and review state for ``memory-doctor``."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    expect_object,
    read_json,
    verify_artifact_seal,
)
from ..execution.ledger import load_handoffs
from .artifacts import validate_memory_artifact
from .artifacts import validate_console_observations
from .configuration import (
    LEARNING_CANDIDATES_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
    LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
)
from .review import (
    validate_learning_report,
    validate_memory_review_queue,
    validate_memory_review_receipt,
)
from .review_transaction import (
    REVIEW_TRANSACTION_RELATIVE_PATH,
    validate_review_transaction,
)
from .finalization_failure import (
    FINALIZATION_FAILURE_RELATIVE_PATH,
    validate_finalization_failure,
)
from .run_finalization import (
    FINALIZATION_TRANSACTION_RELATIVE_PATH,
    validate_finalization_transaction,
)
from .run_finalization_artifacts import (
    CONTRADICTION_QUARANTINE_RELATIVE_PATH,
    load_finalization_recall,
    resolve_finalization_authority,
    validate_contradiction_quarantine,
)
from .store import MemoryStore

_FINAL_OUTPUTS = {
    "candidates": LEARNING_CANDIDATES_RELATIVE_PATH,
    "contradiction_quarantine": CONTRADICTION_QUARANTINE_RELATIVE_PATH,
    "promotion": MEMORY_PROMOTION_RELATIVE_PATH,
    "review_queue": MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    "learning_report": LEARNING_REPORT_RELATIVE_PATH,
}
_REVIEW_OUTPUTS = {
    "promotion": MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
    "receipt": MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
    "report": LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
}

__all__ = ["diagnose_retention"]


def _check(
    check_id: str, status: str, code: str, next_action: str
) -> dict[str, str]:
    return {
        "check_id": check_id,
        "status": status,
        "code": code,
        "next_action": next_action,
    }


def _exists(path: Path) -> bool:
    return path.exists() or path.is_symlink()


def _output_state(run_dir: Path, outputs: Mapping[str, Path]) -> tuple[bool, bool]:
    presence = [_exists(run_dir / path) for path in outputs.values()]
    return any(presence), all(presence)


def _read_object(path: Path) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_RETENTION_PATH_UNSAFE",
            "retention artifact must be a regular non-symlink file",
            path=str(path),
        )
    return expect_object(read_json(path), str(path))


def _console_authority(
    run_dir: Path, plan: Mapping[str, Any]
) -> list[dict[str, Any]]:
    directory = run_dir / "observations" / "console"
    if not directory.exists():
        return []
    if directory.is_symlink() or not directory.is_dir():
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_CONSOLE_DIRECTORY_UNSAFE",
            "console learning observations must use a regular canonical directory",
            path=str(directory),
        )
    paths = sorted(directory.iterdir(), key=lambda item: item.name)
    if any(
        path.is_symlink() or not path.is_file() or path.suffix != ".json"
        for path in paths
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_CONSOLE_ARTIFACT_UNSAFE",
            "console learning observations must be regular JSON files",
            path=str(directory),
        )
    return [
        validate_console_observations(_read_object(path), dict(plan), f"{path}:$")
        for path in paths
    ]


def _validate_transaction(
    run_dir: Path,
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
    selection: Mapping[str, Any],
    packet_index: Mapping[str, Any],
    feedback: Mapping[str, Any],
) -> dict[str, Any]:
    path = run_dir / FINALIZATION_TRANSACTION_RELATIVE_PATH
    transaction = _read_object(path)
    recall = load_finalization_recall(run_dir, session, plan)
    if canonical_json(recall["selection"]) != canonical_json(selection):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_SELECTION_MISMATCH",
            "doctor selection differs from the exact persisted recall chain",
            path=str(run_dir / "learning" / "selection.json"),
        )
    if run_dir.joinpath("handoffs").is_symlink():
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_HANDOFF_DIRECTORY_UNSAFE",
            "finalization handoff directory must not be a symlink",
            path=str(run_dir / "handoffs"),
        )
    handoffs = load_handoffs(run_dir / "handoffs", dict(plan), run_dir=run_dir)
    triage_path = run_dir / "triage.json"
    triage = _read_object(triage_path) if _exists(triage_path) else None
    authority = resolve_finalization_authority(
        run_dir,
        session,
        plan,
        _read_object(run_dir / "ledger.json"),
        handoffs,
        triage,
        _read_object(run_dir / "report.json"),
        _console_authority(run_dir, plan),
        evaluated_at=transaction["evaluated_at"],
    )
    return validate_finalization_transaction(
        transaction,
        authority,
        dict(selection),
        dict(packet_index),
        dict(feedback),
    )


def _validate_failure_state(
    run_dir: Path, session: Mapping[str, Any]
) -> dict[str, Any]:
    path = run_dir / FINALIZATION_FAILURE_RELATIVE_PATH
    failure = validate_finalization_failure(
        _read_object(path),
        run_id=session["run_id"],
        namespace=session["namespace"],
    )
    report = _read_object(run_dir / "report.json")
    verify_artifact_seal(report, "final-report:$")
    learning = expect_object(report.get("learning"), "final-report:$.learning")
    expected_failure = {
        **failure["failure"],
        "authority_digest": failure["content_digest"],
    }
    if (
        learning.get("status") != "blocked"
        or learning.get("reason_code") != failure["failure"]["code"]
        or learning.get("next_action") != "memory-doctor"
        or canonical_json(learning.get("failure"))
        != canonical_json(expected_failure)
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FAILURE_REPORT_MISMATCH",
            "blocked report differs from its sealed learning failure authority",
            path=str(run_dir / "report.json"),
        )
    transaction_digest = failure["transaction_digest"]
    if transaction_digest is not None:
        transaction = _read_object(
            run_dir / FINALIZATION_TRANSACTION_RELATIVE_PATH
        )
        verify_artifact_seal(transaction, "learning-finalization-transaction:$")
        if transaction.get("content_digest") != transaction_digest:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_FAILURE_TRANSACTION_MISMATCH",
                "failure receipt differs from the sealed retention transaction",
                path=str(path),
            )
    return failure


def _validate_catalog_recovery_state(
    session: Mapping[str, Any],
    transaction: Mapping[str, Any],
    *,
    complete: bool,
    review: bool = False,
) -> None:
    catalog = MemoryStore(session["memory_dir"], session["namespace"]).load()
    after_field = (
        "catalog_after_digest" if review else "catalog_after_promotion_digest"
    )
    allowed = {
        transaction["catalog_before"]["content_digest"],
        transaction[after_field],
    }
    if not review:
        allowed.add(transaction["catalog_after_quarantine_digest"])
    expected = {transaction[after_field]} if complete else allowed
    if catalog["content_digest"] not in expected:
        raise HarnessError(
            EXIT_VALIDATION,
            (
                "MEMORY_REVIEW_RECOVERY_CONFLICT"
                if review
                else "LEARNING_FINALIZATION_RECOVERY_CONFLICT"
            ),
            "live catalog is outside the exact transaction recovery state",
            details={
                "expected": sorted(expected),
                "actual": catalog["content_digest"],
            },
        )


def _validate_stored_outputs(
    run_dir: Path, transaction: Mapping[str, Any], outputs: Mapping[str, Path]
) -> bool:
    complete = True
    for field, relative_path in outputs.items():
        path = run_dir / relative_path
        if not _exists(path):
            complete = False
            continue
        if canonical_json(_read_object(path)) != canonical_json(
            transaction["outputs"][field]
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_TRANSACTION_OUTPUT_MISMATCH",
                "persisted output differs from its sealed transaction",
                path=str(path),
            )
    return complete


def _validate_final_outputs(
    run_dir: Path,
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
    feedback: Mapping[str, Any],
) -> dict[str, Any]:
    candidates = validate_memory_artifact(
        _read_object(run_dir / LEARNING_CANDIDATES_RELATIVE_PATH),
        "memory-candidates",
        plan=dict(plan),
    )
    quarantine = validate_contradiction_quarantine(
        _read_object(run_dir / CONTRADICTION_QUARANTINE_RELATIVE_PATH),
        session=session,
        feedback=feedback,
        candidates=candidates,
    )
    promotion = validate_memory_artifact(
        _read_object(run_dir / MEMORY_PROMOTION_RELATIVE_PATH),
        "memory-promotion",
        candidates=candidates,
    )
    queue = validate_memory_review_queue(
        _read_object(run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH),
        session=session,
        candidates=candidates,
    )
    report = validate_learning_report(
        _read_object(run_dir / LEARNING_REPORT_RELATIVE_PATH)
    )
    expected_report = {
        "run_id": session["run_id"],
        "session_digest": session["content_digest"],
        "candidates_digest": candidates["content_digest"],
        "review_queue_digest": queue["content_digest"],
        "review_receipt_digest": None,
        "promotion_digest": promotion["content_digest"],
        "evaluated_at": promotion["evaluated_at"],
        "status": "partial" if queue["held"] else "complete",
        "next_action": "memory-review" if queue["held"] else "none",
    }
    actual_report = {field: report[field] for field in expected_report}
    if (
        promotion["catalog_before_digest"] != quarantine["catalog_after_digest"]
        or queue["catalog_digest"] != promotion["catalog_after_digest"]
        or report["catalog_health"]["catalog_digest"]
        != promotion["catalog_after_digest"]
        or canonical_json(actual_report) != canonical_json(expected_report)
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_RETENTION_LINEAGE_MISMATCH",
            "retention outputs do not form one exact catalog lineage",
            path=str(run_dir / "learning"),
        )
    return report


def _review_state(
    run_dir: Path,
    session: Mapping[str, Any],
    report: Mapping[str, Any],
) -> dict[str, str]:
    any_outputs, _ = _output_state(run_dir, _REVIEW_OUTPUTS)
    transaction_path = run_dir / REVIEW_TRANSACTION_RELATIVE_PATH
    has_transaction = _exists(transaction_path)
    if not any_outputs and not has_transaction:
        if report["status"] == "partial":
            return _check(
                "review", "pending", "MEMORY_REVIEW_PENDING", "memory-review"
            )
        return _check("review", "pass", "MEMORY_REVIEW_NOT_REQUIRED", "none")
    if any_outputs and not has_transaction:
        return _check(
            "review", "fail", "MEMORY_REVIEW_OUTPUTS_ORPHANED", "memory-doctor"
        )
    candidates = validate_memory_artifact(
        _read_object(run_dir / LEARNING_CANDIDATES_RELATIVE_PATH),
        "memory-candidates",
    )
    queue = validate_memory_review_queue(
        _read_object(run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH),
        session=session,
        candidates=candidates,
    )
    initial_promotion = validate_memory_artifact(
        _read_object(run_dir / MEMORY_PROMOTION_RELATIVE_PATH),
        "memory-promotion",
        candidates=candidates,
    )
    raw_transaction = _read_object(transaction_path)
    approval = expect_object(
        raw_transaction.get("approval"), "memory-review-transaction:$.approval"
    )
    transaction = validate_review_transaction(
        raw_transaction,
        session=session,
        candidates=candidates,
        queue=queue,
        approval=approval,
        initial_promotion=initial_promotion,
        initial_report=report,
        path=transaction_path,
    )
    approved_candidates = validate_memory_artifact(
        transaction["approved_candidates"], "memory-candidates"
    )
    complete = _validate_stored_outputs(run_dir, transaction, _REVIEW_OUTPUTS)
    _validate_catalog_recovery_state(
        session, transaction, complete=complete, review=True
    )
    if not complete:
        return _check(
            "review", "pending", "MEMORY_REVIEW_RECOVERY_PENDING", "memory-review"
        )
    promotion = validate_memory_artifact(
        _read_object(run_dir / MEMORY_REVIEW_PROMOTION_RELATIVE_PATH),
        "memory-promotion",
        candidates=approved_candidates,
    )
    receipt = validate_memory_review_receipt(
        _read_object(run_dir / MEMORY_REVIEW_RECEIPT_RELATIVE_PATH)
    )
    reviewed = validate_learning_report(
        _read_object(run_dir / LEARNING_REVIEWED_REPORT_RELATIVE_PATH)
    )
    if (
        transaction["authority_digests"]["approval"]
        != receipt["approval_digest"]
        or receipt["session_digest"] != session["content_digest"]
        or receipt["candidates_digest"] != candidates["content_digest"]
        or receipt["review_queue_digest"] != queue["content_digest"]
        or receipt["promotion_digest"] != promotion["content_digest"]
        or reviewed["promotion_digest"] != promotion["content_digest"]
        or reviewed["review_receipt_digest"] != receipt["content_digest"]
        or reviewed["status"]
        != ("partial" if receipt["status"] == "held" else "complete")
        or reviewed["next_action"] != receipt["next_action"]
        or promotion["catalog_before_digest"]
        != transaction["catalog_before"]["content_digest"]
        or promotion["catalog_after_digest"] != transaction["catalog_after_digest"]
        or receipt["catalog_after_digest"] != transaction["catalog_after_digest"]
        or reviewed["catalog_health"]["catalog_digest"]
        != transaction["catalog_after_digest"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_LINEAGE_MISMATCH",
            "review outputs do not form one exact lineage",
            path=str(run_dir / "learning"),
        )
    return _check(
        "review",
        "pass" if receipt["status"] == "complete" else "partial",
        (
            "MEMORY_REVIEW_COMPLETE"
            if receipt["status"] == "complete"
            else "MEMORY_REVIEW_HELD"
        ),
        "none",
    )


def diagnose_retention(
    run_dir: Path,
    session: Mapping[str, Any],
    plan: Mapping[str, Any] | None,
    selection: Mapping[str, Any] | None,
    packet_index: Mapping[str, Any] | None,
    feedback: Mapping[str, Any] | None,
) -> list[dict[str, str]]:
    """Reduce persisted retention artifacts to typed health and next actions."""

    any_final, _ = _output_state(run_dir, _FINAL_OUTPUTS)
    any_review, _ = _output_state(run_dir, _REVIEW_OUTPUTS)
    has_transactions = any(
        _exists(run_dir / path)
        for path in (
            FINALIZATION_TRANSACTION_RELATIVE_PATH,
            REVIEW_TRANSACTION_RELATIVE_PATH,
        )
    )
    has_failure = _exists(run_dir / FINALIZATION_FAILURE_RELATIVE_PATH)
    if session["effective_mode"] != "read-write":
        if any_final or any_review or has_transactions or has_failure:
            return [
                _check(
                    "retention",
                    "fail",
                    "LEARNING_RETENTION_AUTHORITY_VIOLATION",
                    "memory-doctor",
                )
            ]
        return [
            _check(
                "retention", "disabled", "LEARNING_RETENTION_DISABLED", "none"
            )
        ]
    if has_failure:
        try:
            _validate_failure_state(run_dir, session)
        except (HarnessError, KeyError, TypeError) as exc:
            code = (
                exc.error_code
                if isinstance(exc, HarnessError)
                else "LEARNING_FINALIZATION_FAILURE_INVALID"
            )
            return [_check("retention", "fail", code, "memory-doctor")]
        return [
            _check(
                "retention",
                "fail",
                "LEARNING_FINALIZATION_FAILURE_RECORDED",
                "memory-doctor",
            )
        ]
    if any(item is None for item in (plan, selection, packet_index, feedback)):
        return [
            _check(
                "retention", "pending", "LEARNING_RETENTION_PENDING", "finalize"
            )
        ]
    transaction_path = run_dir / FINALIZATION_TRANSACTION_RELATIVE_PATH
    if not _exists(transaction_path):
        if any_final:
            return [
                _check(
                    "retention",
                    "fail",
                    "LEARNING_FINALIZATION_OUTPUTS_ORPHANED",
                    "memory-doctor",
                )
            ]
        return [
            _check(
                "retention", "pending", "LEARNING_RETENTION_PENDING", "finalize"
            )
        ]
    try:
        transaction = _validate_transaction(
            run_dir, session, plan, selection, packet_index, feedback
        )
        complete = _validate_stored_outputs(
            run_dir, transaction, _FINAL_OUTPUTS
        )
        if not (
            complete
            and _exists(run_dir / REVIEW_TRANSACTION_RELATIVE_PATH)
        ):
            _validate_catalog_recovery_state(
                session, transaction, complete=complete
            )
        if not complete:
            return [
                _check(
                    "retention",
                    "pending",
                    "LEARNING_FINALIZATION_RECOVERY_PENDING",
                    "finalize",
                )
            ]
        report = _validate_final_outputs(run_dir, session, plan, feedback)
        review = _review_state(run_dir, session, report)
        reviewed_path = run_dir / LEARNING_REVIEWED_REPORT_RELATIVE_PATH
        effective_report = (
            validate_learning_report(_read_object(reviewed_path))
            if _exists(reviewed_path)
            else report
        )
    except (HarnessError, KeyError, TypeError) as exc:
        code = (
            exc.error_code
            if isinstance(exc, HarnessError)
            else "LEARNING_RETENTION_INVALID"
        )
        return [
            _check("retention", "fail", code, "memory-doctor")
        ]
    retention = _check(
        "retention",
        "pass" if effective_report["status"] == "complete" else "partial",
        (
            "LEARNING_RETENTION_COMPLETE"
            if effective_report["status"] == "complete"
            else (
                "LEARNING_RETENTION_HELD"
                if effective_report["next_action"] == "none"
                else "LEARNING_RETENTION_REVIEW_REQUIRED"
            )
        ),
        effective_report["next_action"],
    )
    return [retention, review]
