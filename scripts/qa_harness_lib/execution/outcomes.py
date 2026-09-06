"""Independent product, QA-orchestration, and completion verdict projection."""
from __future__ import annotations

from typing import Any

from ..orchestration import (
    build_orchestration_summary,
    derive_verdicts,
    validate_orchestration_summary,
)

__all__ = [
    "derive_independent_verdicts",
    "with_orchestration_blocker",
    "with_orchestration_blockers",
]


def with_orchestration_blocker(
    run_id: str,
    summary: dict[str, Any] | None,
    blocker: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """Add one deterministic finalization blocker without weakening validation."""

    return with_orchestration_blockers(
        run_id, summary, [] if blocker is None else [blocker]
    )


def with_orchestration_blockers(
    run_id: str,
    summary: dict[str, Any] | None,
    added_blockers: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Add deterministic finalization blockers without collapsing their domains."""

    if not added_blockers:
        return summary
    current = (
        validate_orchestration_summary(summary, expected_run_id=run_id)
        if summary is not None
        else {"blockers": [], "orchestration_incidents": []}
    )
    blockers = list(current["blockers"])
    seen = {item["blocker_id"] for item in blockers}
    for blocker in added_blockers:
        if blocker["blocker_id"] not in seen:
            blockers.append(blocker)
            seen.add(blocker["blocker_id"])
    return build_orchestration_summary(
        run_id,
        sorted(blockers, key=lambda item: item["blocker_id"]),
        current["orchestration_incidents"],
        last_reducer_action=current.get("last_reducer_action"),
    )


def derive_independent_verdicts(
    ledger: dict[str, Any], orchestration_summary: dict[str, Any] | None
) -> tuple[dict[str, str], dict[str, Any]]:
    """Project canonical ledger rows into the orchestration verdict reducer."""

    summary = (
        validate_orchestration_summary(
            orchestration_summary,
            expected_run_id=ledger["run_id"],
        )
        if orchestration_summary is not None
        else {"blockers": [], "orchestration_incidents": []}
    )
    verdicts = derive_verdicts(
        {
            "coverage": [
                {
                    "case_id": row["case"]["case_id"],
                    "critical": row["case"]["critical"],
                    "status": row["disposition"],
                }
                for row in ledger["coverage"]
            ],
            "findings": [
                {
                    "finding_id": item["finding_key"],
                    "validated": (item.get("triage") or {}).get("disposition")
                    == "validated",
                    "blocking": (item.get("triage") or {}).get("severity")
                    in {"critical", "high"},
                }
                for item in ledger["findings"]
            ],
            "blockers": summary["blockers"],
            "orchestration_incidents": summary["orchestration_incidents"],
        }
    )
    if verdicts["product_verdict"] == "pass" and any(
        blocker["domain"] == "product-decision"
        or blocker["code"] == "network-observation-reproduction-pending"
        for blocker in summary["blockers"]
    ):
        verdicts["product_verdict"] = "not-determined"
    return verdicts, summary
