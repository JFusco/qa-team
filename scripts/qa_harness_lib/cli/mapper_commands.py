"""CLI persistence boundary for the structured Workflow Mapper result."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from ..core import EXIT_OK, EXIT_USAGE, HarnessError, atomic_write_json, fail
from ..orchestration.mapper_execution import (
    MAPPER_RESULT_RELATIVE_PATH,
    MAPPER_VALIDATION_RELATIVE_PATH,
    build_mapper_validation_receipt,
    load_mapper_packet_authority,
    read_mapper_authority,
    require_mapper_execution_authority,
    validate_mapper_result,
)
from ..orchestration.storage import validate_run_layout
from .validation import require_arguments

Emit = Callable[[Any], None]

__all__ = ["validate_mapper_result_command"]


def _validated_run_dir(value: Path) -> Path:
    resolved = value.resolve()
    validate_run_layout(resolved.parents[2], resolved.name)
    return resolved


def validate_mapper_result_command(args: Any, emit: Emit) -> int:
    """Validate the Mapper result and persist its one canonical receipt."""

    require_arguments(args, ("run_dir", "receipt_out", "evaluated_at"), args.kind)
    run_dir = _validated_run_dir(args.run_dir)
    result_path = run_dir / MAPPER_RESULT_RELATIVE_PATH
    receipt_path = run_dir / MAPPER_VALIDATION_RELATIVE_PATH
    if args.input.resolve() != result_path.resolve():
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "--input must be the canonical Mapper result path under --run-dir",
        )
    if args.receipt_out.resolve() != receipt_path.resolve():
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "--receipt-out must be the canonical Mapper validation path under --run-dir",
        )
    intake = read_mapper_authority(run_dir / "intake.json")
    context = load_mapper_packet_authority(run_dir, intake)
    result = validate_mapper_result(
        read_mapper_authority(result_path),
        context["packet"],
        context["source_intake"],
    )
    receipt = build_mapper_validation_receipt(
        result,
        context["packet"],
        context["source_intake"],
        evaluated_at=args.evaluated_at,
    )
    if receipt_path.exists() or receipt_path.is_symlink():
        existing = require_mapper_execution_authority(
            run_dir, context["packet"], context["source_intake"]
        )["receipt"]
        if existing != receipt:
            fail("canonical Mapper validation is immutable", str(receipt_path))
        emit(existing)
        return EXIT_OK
    atomic_write_json(receipt_path, receipt)
    emit(receipt)
    return EXIT_OK
