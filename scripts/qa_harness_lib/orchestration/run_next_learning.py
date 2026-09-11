"""Terminal learning-failure projection for the canonical run reducer."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..memory.doctor import diagnose_memory
from .run_next_contract import build_run_next_action

__all__ = ["blocked_learning_action"]


def blocked_learning_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    report_path: Path,
    authorities: Mapping[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    """Settle a product-complete run with the exact current learning diagnosis."""

    diagnosis = diagnose_memory(run_dir.parents[2], run_id=run_id)
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="complete",
        reason_code="run-complete-learning-blocked",
        command=None,
        argv=[],
        paths={"report": report_path},
        authorities=authorities,
        learning_diagnosis=diagnosis,
    )
