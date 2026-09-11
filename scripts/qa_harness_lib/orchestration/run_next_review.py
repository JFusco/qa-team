"""Memory-review routing and authority loading for ``run-next``."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..core import expect_object, fail
from ..memory.artifacts import validate_memory_artifact
from ..memory.configuration import (
    LEARNING_CANDIDATES_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
)
from ..memory.constants import MEMORY_SCHEMA_VERSION
from ..memory.review import (
    validate_learning_report,
    validate_memory_review_approval,
    validate_memory_review_queue,
)
from ..memory.review_transaction import (
    REVIEW_OUTPUT_RELATIVE_PATHS,
    REVIEW_TRANSACTION_RELATIVE_PATH,
    validate_review_outputs,
    validate_review_transaction,
)
from .run_next_authority import read_regular
from .run_next_contract import build_run_next_action, command_argv, input_schema

__all__ = ["load_reviewed_learning_authority", "memory_review_action"]


def memory_review_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    session: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    """Request approval or execution for the canonical memory-review queue."""

    queue_path = run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH
    candidates_path = run_dir / LEARNING_CANDIDATES_RELATIVE_PATH
    candidates = validate_memory_artifact(
        read_regular(candidates_path), "memory-candidates"
    )
    queue = validate_memory_review_queue(
        read_regular(queue_path), session=session, candidates=candidates
    )
    authorities["memory-candidates"] = (candidates_path, candidates)
    authorities["memory-review-queue"] = (queue_path, queue)
    approval_path = run_dir / "learning" / "review-approval.json"
    command, argv = command_argv(
        "memory-review", "--run-dir", str(run_dir), "--approval-file", str(approval_path)
    )
    if not approval_path.is_file():
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="input-required",
            reason_code="memory-review-approval-required",
            command=command,
            argv=argv,
            paths={"approval": approval_path, "review-queue": queue_path},
            authorities=authorities,
            required_input=input_schema(
                approval_path,
                f"{MEMORY_SCHEMA_VERSION}#memory-review-approval",
                [
                    "candidates_digest", "content_digest", "decisions",
                    "evaluated_at", "expected_catalog_digest", "kind",
                    "review_queue_digest", "run_id", "schema_version",
                    "session_digest",
                ],
            ),
        )
    approval = validate_memory_review_approval(
        read_regular(approval_path),
        queue=queue,
        session=session,
        candidates=candidates,
    )
    authorities["memory-review-approval"] = (approval_path, approval)
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="memory-review-required",
        command=command,
        argv=argv,
        paths={"approval": approval_path, "review-queue": queue_path},
        authorities=authorities,
    )


def load_reviewed_learning_authority(
    *,
    run_dir: Path,
    session: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> tuple[Path, dict[str, Any]]:
    """Load one complete review transaction and its exact persisted outputs."""

    candidates_path = run_dir / LEARNING_CANDIDATES_RELATIVE_PATH
    candidates = validate_memory_artifact(
        read_regular(candidates_path), "memory-candidates"
    )
    queue_path = run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH
    queue = validate_memory_review_queue(
        read_regular(queue_path), session=session, candidates=candidates
    )
    promotion_path = run_dir / MEMORY_PROMOTION_RELATIVE_PATH
    promotion = validate_memory_artifact(
        read_regular(promotion_path),
        "memory-promotion",
        candidates=candidates,
    )
    initial_report_path = run_dir / LEARNING_REPORT_RELATIVE_PATH
    initial_report = validate_learning_report(read_regular(initial_report_path))
    transaction_path = run_dir / REVIEW_TRANSACTION_RELATIVE_PATH
    transaction_raw = expect_object(
        read_regular(transaction_path), "memory-review-transaction:$"
    )
    transaction = validate_review_transaction(
        transaction_raw,
        session=session,
        candidates=candidates,
        queue=queue,
        approval=expect_object(
            transaction_raw.get("approval"),
            "memory-review-transaction:$.approval",
        ),
        initial_promotion=promotion,
        initial_report=initial_report,
        path=transaction_path,
    )
    output_paths = {
        field: run_dir / relative_path
        for field, relative_path in REVIEW_OUTPUT_RELATIVE_PATHS.items()
    }
    _, complete = validate_review_outputs(output_paths, transaction)
    if not complete:
        fail(
            "reviewed learning completion requires every transaction output",
            str(run_dir / "learning"),
        )
    reviewed_path = output_paths["report"]
    reviewed = validate_learning_report(read_regular(reviewed_path))
    authorities.update(
        {
            "memory-candidates": (candidates_path, candidates),
            "memory-review-queue": (queue_path, queue),
            "memory-promotion": (promotion_path, promotion),
            "learning-report": (initial_report_path, initial_report),
            "memory-review-transaction": (transaction_path, transaction),
            "memory-review-promotion": (
                output_paths["promotion"],
                transaction["outputs"]["promotion"],
            ),
            "memory-review-receipt": (
                output_paths["receipt"],
                transaction["outputs"]["receipt"],
            ),
            "reviewed-learning-report": (reviewed_path, reviewed),
        }
    )
    return reviewed_path, reviewed
