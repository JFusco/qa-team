"""CLI boundary for the deterministic post-finalization learning reducer."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Mapping

from ..core import (
    EXIT_VALIDATION,
    FINAL_FAIL,
    FINAL_PASS,
    FINAL_PASS_WITH_ISSUES,
    HarnessError,
    atomic_write_json,
    atomic_write_text,
    expect_object,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from ..execution.result_handoff import render_final_report
from ..memory import (
    finalize_run_learning,
    project_final_report_learning,
    validate_console_observations,
)
from ..memory.finalization_failure import (
    FINALIZATION_FAILURE_RELATIVE_PATH,
    build_finalization_failure,
    validate_finalization_failure,
)
from ..memory.store import MemoryStore
from ..memory.run_finalization_artifacts import (
    persist_finalization_artifacts,
    read_canonical_finalization_artifact,
)
from .authority import load_finalization_authority

Emit = Callable[[Any], None]

__all__ = ["finalize_command", "rederive_persisted_final_report"]

_FINALIZATION_TRANSACTION = Path("learning/finalization-transaction.json")


def _console_observations(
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
        validate_console_observations(read_json(path), dict(plan), f"{path}:$")
        for path in paths
    ]


def reduce_persisted_learning(
    args: Any, authority: Mapping[str, Any]
) -> dict[str, Any] | None:
    """Run retention only for a canonical complete read-write run."""

    session = authority["learning_session"]
    if (
        session is None
        or authority["learning_failure"] is not None
        or session["effective_mode"] != "read-write"
        or authority["report"]["completion_status"] != "complete"
    ):
        return None
    run_dir = Path(args.plan).resolve().parent
    canonical_report = run_dir / "report.json"
    if Path(args.out).resolve() != canonical_report:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINAL_REPORT_PATH_INVALID",
            "read-write learning requires finalization at the canonical run report",
            path=str(args.out),
            details={"expected": str(canonical_report)},
        )
    evaluated_at = getattr(args, "learning_evaluated_at", None)
    if evaluated_at is None:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_EVALUATED_AT_REQUIRED",
            "complete read-write learning requires --learning-evaluated-at",
            path="--learning-evaluated-at",
        )
    return finalize_run_learning(
        run_dir,
        session,
        authority["plan"],
        authority["ledger"],
        authority["handoffs"],
        authority["triage"],
        authority["report"],
        authority["memory_feedback"],
        authority.get("console_observations")
        or _console_observations(run_dir, authority["plan"]),
        evaluated_at=evaluated_at,
    )


def _project_guarded_review(
    authority: Mapping[str, Any], *, evaluated_at: str | None
) -> dict[str, Any]:
    """Seal the pure catalog-aware review state before any write."""

    session = authority["learning_session"]
    if (
        session is None
        or authority["learning_failure"] is not None
        or session["effective_mode"] != "read-write"
        or authority["report"]["completion_status"] != "complete"
    ):
        return dict(authority)
    run_dir = Path(authority["plan_path"]).resolve().parent
    if evaluated_at is None:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_EVALUATED_AT_REQUIRED",
            "complete read-write learning requires --learning-evaluated-at",
            path="--learning-evaluated-at",
        )
    observations = _console_observations(run_dir, authority["plan"])
    transaction_path = run_dir / _FINALIZATION_TRANSACTION
    if transaction_path.exists() or transaction_path.is_symlink():
        transaction = expect_object(
            read_canonical_finalization_artifact(transaction_path),
            "learning-finalization-transaction:$",
        )
        verify_artifact_seal(transaction, "learning-finalization-transaction:$")
        catalog = expect_object(
            transaction.get("catalog_before"),
            "learning-finalization-transaction:$.catalog_before",
        )
    elif (run_dir / FINALIZATION_FAILURE_RELATIVE_PATH).exists() or (
        run_dir / FINALIZATION_FAILURE_RELATIVE_PATH
    ).is_symlink():
        failure = _load_persisted_failure(run_dir, authority)
        if failure["evaluated_at"] != evaluated_at:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_FAILURE_TIME_MISMATCH",
                "failure receipt differs from the recovered learning clock",
                path=str(run_dir / FINALIZATION_FAILURE_RELATIVE_PATH),
            )
        catalog = failure["catalog_before"]
    else:
        catalog = MemoryStore(
            session["memory_dir"], session["namespace"]
        ).load()
    report = project_final_report_learning(
        session=session,
        plan=authority["plan"],
        ledger=authority["ledger"],
        handoffs=authority["handoffs"],
        triage=authority["triage"],
        final_report=authority["report"],
        feedback=authority["memory_feedback"],
        console_observations=observations,
        catalog_before=catalog,
        evaluated_at=evaluated_at,
    )
    return {
        **authority,
        "report": report,
        "console_observations": observations,
        "learning_projection_catalog": catalog,
        "learning_projection_evaluated_at": evaluated_at,
    }


def blocked_post_finalization_report(
    report: Mapping[str, Any], error: HarnessError,
    failure_authority: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Expose a retention fault without changing product-derived fields."""

    learning = {
        **dict(report["learning"]),
        "status": "blocked",
        "reason_code": error.error_code,
        "next_action": "memory-doctor",
        "failure": {
            "code": error.error_code,
            "path": error.path,
            **(
                {"authority_digest": failure_authority["content_digest"]}
                if failure_authority is not None
                else {}
            ),
        },
    }
    unsealed = {key: value for key, value in report.items() if key != "content_digest"}
    unsealed["learning"] = learning
    return seal_artifact(unsealed)


def _load_persisted_failure(
    run_dir: Path,
    authority: Mapping[str, Any],
    *,
    projected_report: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    path = run_dir / FINALIZATION_FAILURE_RELATIVE_PATH
    failure = validate_finalization_failure(
        read_canonical_finalization_artifact(path),
        run_id=authority["plan"]["run_id"],
        namespace=authority["learning_session"]["namespace"],
        projected_report=projected_report,
    )
    transaction_digest = failure["transaction_digest"]
    if transaction_digest is not None:
        transaction_path = run_dir / _FINALIZATION_TRANSACTION
        transaction = expect_object(
            read_canonical_finalization_artifact(transaction_path),
            "learning-finalization-transaction:$",
        )
        verify_artifact_seal(transaction, "learning-finalization-transaction:$")
        if transaction["content_digest"] != transaction_digest:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_FAILURE_TRANSACTION_MISMATCH",
                "failure receipt differs from the sealed retention transaction",
                path=str(path),
            )
    return failure


def _persist_finalization_failure(
    args: Any,
    authority: Mapping[str, Any],
    report: Mapping[str, Any],
    error: HarnessError,
) -> dict[str, Any] | None:
    catalog = authority.get("learning_projection_catalog")
    evaluated_at = authority.get("learning_projection_evaluated_at")
    if catalog is None or evaluated_at is None:
        return None
    run_dir = Path(args.plan).resolve().parent
    failure_path = run_dir / FINALIZATION_FAILURE_RELATIVE_PATH
    if failure_path.exists() or failure_path.is_symlink():
        return _load_persisted_failure(
            run_dir, authority, projected_report=report
        )
    transaction_path = run_dir / _FINALIZATION_TRANSACTION
    transaction_digest = None
    if transaction_path.exists() or transaction_path.is_symlink():
        transaction = expect_object(
            read_canonical_finalization_artifact(transaction_path),
            "learning-finalization-transaction:$",
        )
        verify_artifact_seal(transaction, "learning-finalization-transaction:$")
        transaction_digest = transaction["content_digest"]
    failure = build_finalization_failure(
        run_id=authority["plan"]["run_id"],
        evaluated_at=evaluated_at,
        catalog_before=catalog,
        projected_report=report,
        transaction_digest=transaction_digest,
        error=error,
        namespace=authority["learning_session"]["namespace"],
    )
    persist_finalization_artifacts(
        run_dir, [(FINALIZATION_FAILURE_RELATIVE_PATH, failure)]
    )
    return failure


def _clear_finalization_failure(
    args: Any, authority: Mapping[str, Any], report: Mapping[str, Any]
) -> None:
    run_dir = Path(args.plan).resolve().parent
    path = run_dir / FINALIZATION_FAILURE_RELATIVE_PATH
    if not path.exists() and not path.is_symlink():
        return
    _load_persisted_failure(run_dir, authority, projected_report=report)
    path.unlink()


def _persisted_learning_evaluated_at(
    args: Any, authority: Mapping[str, Any]
) -> str | None:
    """Recover the immutable learning clock used by a completed transition."""

    run_dir = Path(args.plan).resolve().parent
    transaction_path = run_dir / _FINALIZATION_TRANSACTION
    if not transaction_path.exists() and not transaction_path.is_symlink():
        failure_path = run_dir / FINALIZATION_FAILURE_RELATIVE_PATH
        if failure_path.exists() or failure_path.is_symlink():
            return _load_persisted_failure(run_dir, authority)["evaluated_at"]
        return getattr(args, "learning_evaluated_at", None)
    transaction = expect_object(
        read_canonical_finalization_artifact(transaction_path),
        "learning-finalization-transaction:$",
    )
    verify_artifact_seal(transaction, "learning-finalization-transaction:$")
    if (
        transaction.get("kind") != "learning-finalization-transaction"
        or transaction.get("run_id") != authority["plan"]["run_id"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_TRANSACTION_IDENTITY_INVALID",
            "finalization transaction does not belong to the canonical run",
            path=str(transaction_path),
        )
    evaluated_at = transaction.get("evaluated_at")
    if not isinstance(evaluated_at, str):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_TRANSACTION_TIME_INVALID",
            "finalization transaction has no deterministic evaluation timestamp",
            path=str(transaction_path),
        )
    return evaluated_at


def rederive_persisted_final_report(args: Any) -> dict[str, Any]:
    """Purely rederive the report bytes that a canonical finalize may persist.

    This deliberately stops before catalog retention.  The guarded projection is
    pure and, once retention began, is evaluated against the sealed transaction's
    pre-mutation catalog and clock instead of the caller's current clock.
    """

    authority = load_finalization_authority(args)
    report = authority["report"]
    try:
        if authority["learning_failure"] is None:
            authority = _project_guarded_review(
                {**authority, "plan_path": args.plan},
                evaluated_at=_persisted_learning_evaluated_at(args, authority),
            )
            report = authority["report"]
            run_dir = Path(args.plan).resolve().parent
            failure_path = run_dir / FINALIZATION_FAILURE_RELATIVE_PATH
            if failure_path.exists() or failure_path.is_symlink():
                failure = _load_persisted_failure(
                    run_dir, authority, projected_report=report
                )
                persisted_error = HarnessError(
                    EXIT_VALIDATION,
                    failure["failure"]["code"],
                    "persisted post-finalization learning failure",
                    path=failure["failure"]["path"],
                )
                report = blocked_post_finalization_report(
                    report, persisted_error, failure
                )
    except HarnessError as error:
        report = blocked_post_finalization_report(report, error)
    return report


def finalize_command(args: Any, emit: Emit) -> int:
    """Persist product finality, then run learning as an isolated reducer."""

    authority = load_finalization_authority(args)
    report = authority["report"]
    exit_code = authority["exit_code"]
    learning_report = None
    try:
        if authority["learning_failure"] is None:
            authority = _project_guarded_review(
                {**authority, "plan_path": args.plan},
                evaluated_at=_persisted_learning_evaluated_at(args, authority),
            )
            report = authority["report"]
            atomic_write_json(args.out, report)
            learning_report = reduce_persisted_learning(args, authority)
            if learning_report is not None:
                _clear_finalization_failure(args, authority, report)
        else:
            atomic_write_json(args.out, report)
    except HarnessError as error:
        failure = _persist_finalization_failure(args, authority, report, error)
        if failure is not None:
            error = HarnessError(
                EXIT_VALIDATION,
                failure["failure"]["code"],
                "persisted post-finalization learning failure",
                path=failure["failure"]["path"],
            )
        report = blocked_post_finalization_report(report, error, failure)
        atomic_write_json(args.out, report)
    human_report = Path(args.out).with_name("final.md")
    atomic_write_text(human_report, render_final_report(report))
    emit(
        {
            "ok": exit_code in {FINAL_PASS, FINAL_PASS_WITH_ISSUES, FINAL_FAIL},
            "command": "finalize",
            "output": str(args.out),
            "human_report": str(human_report),
            "verdict": report["verdict"],
            "completion_status": report["completion_status"],
            "learning_status": report["learning"]["status"],
            "learning_report_digest": (
                None if learning_report is None else learning_report["content_digest"]
            ),
            "exit_code": exit_code,
        }
    )
    return exit_code
