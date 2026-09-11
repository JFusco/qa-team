"""Recoverable catalog transition for finalized memory contradictions."""
from __future__ import annotations

import json
from typing import Any, Mapping

from ..core import (
    EXIT_MERGE_CONFLICT,
    HarnessError,
    seal_artifact,
)
from .artifacts import validate_memory_catalog
from .constants import MEMORY_SCHEMA_VERSION
from .run_finalization_artifacts import validate_contradiction_quarantine
from .security import validate_timestamp
from .store import MemoryStore

__all__ = ["plan_contradiction_quarantine", "quarantine_contradicted_memory"]


def _contradicted_rows(
    feedback: Mapping[str, Any],
) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for entry in feedback["entries"]:
        if entry["validation"] == "contradicted":
            grouped.setdefault(entry["memory_id"], []).append(entry)
    return grouped


def _review_candidate_ids(
    candidates: Mapping[str, Any], memory_id: str
) -> list[str]:
    return sorted(
        item["candidate_id"]
        for item in candidates["candidates"]
        if item["memory_id"] == memory_id
        and item["promotion_eligible"]
        and item["review_required"]
    )


def plan_contradiction_quarantine(
    catalog_before: Mapping[str, Any],
    *,
    session: Mapping[str, Any],
    feedback: Mapping[str, Any],
    candidates: Mapping[str, Any],
    evaluated_at: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Purely derive the exact contradiction quarantine transition."""

    validate_timestamp(evaluated_at, "evaluated_at")
    before = validate_memory_catalog(
        dict(catalog_before),
        "catalog-before:$",
        namespace=session["namespace"],
    )
    grouped = _contradicted_rows(feedback)
    catalog = json.loads(json.dumps(before))
    by_id = {item["memory_id"]: item for item in catalog["records"]}
    rows = []
    for memory_id, entries in sorted(grouped.items()):
        record = by_id.get(memory_id)
        expected_digests = {item["record_digest"] for item in entries}
        if (
            record is None
            or record["status"] != "active"
            or expected_digests != {record["content_digest"]}
        ):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "MEMORY_CONTRADICTION_RECORD_CONFLICT",
                "contradicted memory is not the exact active delivered revision",
                path=memory_id,
            )
        quarantined = seal_artifact({**record, "status": "quarantined"})
        by_id[memory_id] = quarantined
        rows.append(
            {
                "memory_id": memory_id,
                "record_before_digest": record["content_digest"],
                "record_after_digest": quarantined["content_digest"],
                "target_case_ids": sorted({item["case_id"] for item in entries}),
                "target_assignment_ids": sorted(
                    {item["assignment_id"] for item in entries}
                ),
                "evidence_ids": sorted(
                    {
                        evidence
                        for item in entries
                        for evidence in item["evidence_ids"]
                    }
                ),
                "review_candidate_ids": _review_candidate_ids(
                    candidates, memory_id
                ),
            }
        )
    if rows:
        catalog["records"] = sorted(
            by_id.values(), key=lambda item: (item["memory_kind"], item["memory_id"])
        )
        catalog["generation"] += 1
        catalog.pop("content_digest", None)
        after = seal_artifact(catalog)
        validate_memory_catalog(
            after, "catalog-after:$", namespace=session["namespace"]
        )
    else:
        after = before
    receipt = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-contradiction-quarantine",
            "run_id": session["run_id"],
            "session_digest": session["content_digest"],
            "namespace": session["namespace"],
            "feedback_digest": feedback["content_digest"],
            "evaluated_at": evaluated_at,
            "catalog_before_digest": before["content_digest"],
            "catalog_after_digest": after["content_digest"],
            "generation_before": before["generation"],
            "generation_after": after["generation"],
            "status": "pending" if rows else "complete",
            "quarantined": rows,
            "next_action": "memory-review" if rows else "memory-promote",
        }
    )
    validated = validate_contradiction_quarantine(
        receipt, session=session, feedback=feedback, candidates=candidates
    )
    return validated, after


def quarantine_contradicted_memory(
    store: MemoryStore,
    *,
    session: Mapping[str, Any],
    feedback: Mapping[str, Any],
    candidates: Mapping[str, Any],
    evaluated_at: str,
    expected_catalog_digest: str,
    catalog_before: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Apply or resume one exact contradiction quarantine transition."""

    before = (
        store.load()
        if catalog_before is None
        else validate_memory_catalog(
            dict(catalog_before),
            "catalog-before:$",
            namespace=session["namespace"],
        )
    )
    if before["content_digest"] != expected_catalog_digest:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "MEMORY_CATALOG_CONFLICT",
            "catalog snapshot differs from contradiction quarantine authority",
            details={
                "expected": expected_catalog_digest,
                "actual": before["content_digest"],
            },
        )
    receipt, planned_after = plan_contradiction_quarantine(
        before,
        session=session,
        feedback=feedback,
        candidates=candidates,
        evaluated_at=evaluated_at,
    )
    current = store.load()
    if current["content_digest"] == before["content_digest"]:
        after, _ = store.compare_and_swap(
            lambda _catalog: dict(planned_after), before["content_digest"]
        )
    elif current["content_digest"] == planned_after["content_digest"]:
        after = current
    else:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "MEMORY_CATALOG_CONFLICT",
            "catalog is neither the planned before nor after quarantine snapshot",
            details={
                "before": before["content_digest"],
                "after": planned_after["content_digest"],
                "actual": current["content_digest"],
            },
        )
    if after["content_digest"] != planned_after["content_digest"]:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "MEMORY_CATALOG_CONFLICT",
            "catalog transition did not produce the planned quarantine snapshot",
        )
    return receipt
