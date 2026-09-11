"""Exact predecessor authority embedded in same-run peer projections."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    expect_digest,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
)
from .security import timestamp_value, validate_timestamp

__all__ = ["predecessor_authority_row", "validate_predecessor_authority"]


def predecessor_authority_row(
    *,
    assignment_id: str,
    source_wave: int,
    handoff: Mapping[str, Any],
    receipt: Mapping[str, Any],
) -> dict[str, Any]:
    """Project one validated handoff/receipt pair without forwarding prose."""

    observed_at = max(
        (row["observed_at"] for row in handoff["executions"]),
        key=timestamp_value,
    )
    return {
        "source_assignment_id": assignment_id,
        "source_wave": source_wave,
        "attempt_lineage_id": handoff["attempt_lineage_id"],
        "source_packet_digest": handoff["packet_digest"],
        "source_handoff_digest": receipt["handoff_digest"],
        "validation_receipt_digest": receipt["content_digest"],
        "observed_at": observed_at,
    }


def validate_predecessor_authority(
    value: Any, path: str = "predecessor-authority:$"
) -> list[dict[str, Any]]:
    """Validate a sorted, complete-looking predecessor proof projection."""

    rows = expect_list(value, path, nonempty=True)
    for index, raw in enumerate(rows):
        row_path = f"{path}[{index}]"
        row = expect_object(raw, row_path)
        expect_keys(
            row,
            row_path,
            required={
                "source_assignment_id",
                "source_wave",
                "attempt_lineage_id",
                "source_packet_digest",
                "source_handoff_digest",
                "validation_receipt_digest",
                "observed_at",
            },
        )
        expect_stable_id(row["source_assignment_id"], f"{row_path}.source_assignment_id")
        expect_int(row["source_wave"], f"{row_path}.source_wave", minimum=0)
        expect_stable_id(row["attempt_lineage_id"], f"{row_path}.attempt_lineage_id")
        for field in (
            "source_packet_digest",
            "source_handoff_digest",
            "validation_receipt_digest",
        ):
            expect_digest(row[field], f"{row_path}.{field}")
        validate_timestamp(row["observed_at"], f"{row_path}.observed_at")
    if rows != sorted(rows, key=lambda row: row["source_assignment_id"]):
        fail("predecessor authority must be sorted", path)
    source_ids = [row["source_assignment_id"] for row in rows]
    if len(source_ids) != len(set(source_ids)):
        fail("predecessor authority sources must be unique", path)
    return rows
