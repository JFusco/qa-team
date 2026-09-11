"""Sealed review decisions, receipts, and observable learning reports."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    seal_artifact,
    validate_agent_identity,
    verify_artifact_seal,
)
from .configuration import validate_learning_session
from .constants import (
    MEMORY_KINDS,
    MEMORY_RECORD_STATUSES,
    MEMORY_SCHEMA_VERSION,
    MEMORY_USE_OUTCOMES,
    MEMORY_VALIDATION_OUTCOMES,
)
from .review_decisions import (
    validate_memory_review_approval,
    validate_memory_review_queue,
)
from .security import (
    CANDIDATE_ID_RE,
    MEMORY_ID_RE,
    reject_forbidden_memory_data,
    timestamp_value,
    validate_timestamp,
)

__all__ = [
    "build_learning_report",
    "build_memory_review_receipt",
    "validate_learning_report",
    "validate_memory_review_approval",
    "validate_memory_review_queue",
    "validate_memory_review_receipt",
]

def _candidate_index(candidates: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    from .artifacts import validate_memory_artifact

    artifact = validate_memory_artifact(dict(candidates), "memory-candidates")
    return {item["candidate_id"]: item for item in artifact["candidates"]}

_PROMOTION_OUTCOMES = (
    "activated",
    "updated-active",
    "aggregated-pending",
    "quarantined",
    "held",
    "noop",
)
def build_memory_review_receipt(
    *,
    session: Mapping[str, Any],
    queue: Mapping[str, Any],
    approval: Mapping[str, Any],
    candidates: Mapping[str, Any],
    promotion: Mapping[str, Any],
) -> dict[str, Any]:
    session_value = validate_learning_session(session)
    queue_value = validate_memory_review_queue(
        queue, session=session_value, candidates=candidates
    )
    approval_value = validate_memory_review_approval(
        approval,
        queue=queue_value,
        session=session_value,
        candidates=candidates,
    )
    from .artifacts import validate_memory_artifact

    promotion_value = validate_memory_artifact(
        dict(promotion), "memory-promotion"
    )
    decision_partitions = {
        decision: [
            item["candidate_id"]
            for item in approval_value["decisions"]
            if item["decision"] == decision
        ]
        for decision in ("approve", "reject", "hold")
    }
    approved = decision_partitions["approve"]
    candidate_rows = _candidate_index(candidates)
    filtered_value = {
        key: item
        for key, item in dict(candidates).items()
        if key != "content_digest"
    }
    filtered_value["candidates"] = [candidate_rows[item] for item in approved]
    filtered_candidates = seal_artifact(filtered_value)
    if promotion_value["candidates_digest"] != filtered_candidates["content_digest"]:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_PROMOTION_MISMATCH",
            "promotion is not bound to exactly the approved candidate subset",
            path="promotion:$.candidates_digest",
        )
    outcomes = {
        name: sorted(
            item["candidate_id"] for item in promotion_value.get(name, [])
        )
        for name in _PROMOTION_OUTCOMES
    }
    outcome_ids = {candidate_id for rows in outcomes.values() for candidate_id in rows}
    if outcome_ids != set(approved):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_PROMOTION_MISMATCH",
            "promotion outcomes must cover exactly the approved candidates",
            path="promotion:$",
        )
    if (
        promotion_value["run_id"] != queue_value["run_id"]
        or promotion_value["evaluated_at"] != approval_value["evaluated_at"]
        or promotion_value["catalog_before_digest"]
        != approval_value["expected_catalog_digest"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_PROMOTION_MISMATCH",
            "promotion receipt does not match review authority or catalog CAS",
            path="promotion:$",
        )
    terminal_held = sorted(
        set(decision_partitions["hold"])
        | set(outcomes["held"])
        | set(outcomes["quarantined"])
    )
    receipt = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-review-receipt",
            "run_id": queue_value["run_id"],
            "session_digest": session_value["content_digest"],
            "review_queue_digest": queue_value["content_digest"],
            "approval_digest": approval_value["content_digest"],
            "candidates_digest": queue_value["candidates_digest"],
            "promotion_digest": promotion_value["content_digest"],
            "catalog_before_digest": promotion_value["catalog_before_digest"],
            "catalog_after_digest": promotion_value["catalog_after_digest"],
            "evaluated_at": approval_value["evaluated_at"],
            "decisions": decision_partitions,
            "outcomes": outcomes,
            "terminal_held": terminal_held,
            "status": "held" if terminal_held else "complete",
            "next_action": "none",
        }
    )
    return validate_memory_review_receipt(receipt)
def validate_memory_review_receipt(
    value: Any, path: str = "memory-review-receipt:$"
) -> dict[str, Any]:
    receipt = expect_object(value, path)
    expect_keys(
        receipt,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "session_digest",
            "review_queue_digest",
            "approval_digest",
            "candidates_digest",
            "promotion_digest",
            "catalog_before_digest",
            "catalog_after_digest",
            "evaluated_at",
            "decisions",
            "outcomes",
            "terminal_held",
            "status",
            "next_action",
            "content_digest",
        },
    )
    if receipt["schema_version"] != MEMORY_SCHEMA_VERSION or receipt["kind"] != "memory-review-receipt":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_RECEIPT_INVALID",
            "review receipt version or kind is invalid",
            path=path,
        )
    expect_stable_id(receipt["run_id"], f"{path}.run_id")
    for field in (
        "session_digest",
        "review_queue_digest",
        "approval_digest",
        "candidates_digest",
        "promotion_digest",
        "catalog_before_digest",
        "catalog_after_digest",
    ):
        expect_digest(receipt[field], f"{path}.{field}")
    validate_timestamp(receipt["evaluated_at"], f"{path}.evaluated_at")
    decisions = expect_object(receipt["decisions"], f"{path}.decisions")
    expect_keys(
        decisions,
        f"{path}.decisions",
        required={"approve", "reject", "hold"},
    )
    decision_ids: list[str] = []
    for name in ("approve", "reject", "hold"):
        rows = expect_list(decisions[name], f"{path}.decisions.{name}")
        if rows != sorted(set(rows)) or any(
            not CANDIDATE_ID_RE.fullmatch(
                expect_string(candidate_id, f"{path}.decisions.{name}")
            )
            for candidate_id in rows
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_RECEIPT_INVALID",
                "review decision IDs must be valid, unique, and sorted",
                path=f"{path}.decisions.{name}",
            )
        decision_ids.extend(rows)
    terminal_held = expect_list(
        receipt["terminal_held"], f"{path}.terminal_held"
    )
    if (
        len(decision_ids) != len(set(decision_ids))
        or terminal_held != sorted(set(terminal_held))
        or any(
            not CANDIDATE_ID_RE.fullmatch(
                expect_string(candidate_id, f"{path}.terminal_held")
            )
            for candidate_id in terminal_held
        )
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_RECEIPT_INVALID",
            "review receipt candidate decisions must form unique sorted partitions",
            path=path,
        )
    outcomes = expect_object(receipt["outcomes"], f"{path}.outcomes")
    expect_keys(outcomes, f"{path}.outcomes", required=set(_PROMOTION_OUTCOMES))
    seen: list[str] = []
    for name in _PROMOTION_OUTCOMES:
        rows = expect_list(outcomes[name], f"{path}.outcomes.{name}")
        if rows != sorted(set(rows)):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_RECEIPT_INVALID",
                "review outcome IDs must be unique and sorted",
                path=f"{path}.outcomes.{name}",
            )
        seen.extend(rows)
    if len(seen) != len(set(seen)) or set(seen) != set(decisions["approve"]):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_RECEIPT_INVALID",
            "promotion outcomes must partition approved review decisions",
            path=f"{path}.outcomes",
        )
    expected_terminal_held = sorted(
        set(decisions["hold"])
        | set(outcomes["held"])
        | set(outcomes["quarantined"])
    )
    if terminal_held != expected_terminal_held:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_RECEIPT_INVALID",
            "terminal held decisions must match explicit and promotion holds",
            path=f"{path}.terminal_held",
        )
    expected_status = "held" if terminal_held else "complete"
    if receipt["status"] != expected_status or receipt["next_action"] != "none":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_RECEIPT_INVALID",
            "an exhaustive review receipt must be terminal",
            path=path,
        )
    verify_artifact_seal(receipt, path)
    reject_forbidden_memory_data(receipt, path)
    return receipt
def _catalog_health(catalog: Mapping[str, Any], evaluated_at: str) -> dict[str, Any]:
    from .artifacts import validate_memory_catalog

    value = validate_memory_catalog(dict(catalog), "catalog:$")
    cutoff = timestamp_value(evaluated_at)
    records = value["records"]
    expired = sum(timestamp_value(record["expires_at"]) <= cutoff for record in records)
    return {
        "catalog_digest": value["content_digest"],
        "generation": value["generation"],
        "record_count": len(records),
        "tombstone_count": len(value["tombstones"]),
        "by_kind": {
            kind: sum(record["memory_kind"] == kind for record in records)
            for kind in sorted(MEMORY_KINDS)
        },
        "by_status": {
            status: sum(record["status"] == status for record in records)
            for status in sorted(MEMORY_RECORD_STATUSES)
        },
        "expiry_review": {
            "evaluated_count": len(records),
            "expired_count": expired,
            "current_count": len(records) - expired,
        },
    }
def build_learning_report(
    *,
    session: Mapping[str, Any],
    candidates: Mapping[str, Any],
    queue: Mapping[str, Any],
    promotion: Mapping[str, Any],
    catalog: Mapping[str, Any],
    review_receipt: Mapping[str, Any] | None = None,
    trace: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    session_value = validate_learning_session(session)
    queue_value = validate_memory_review_queue(
        queue, session=session_value, candidates=candidates
    )
    from .artifacts import validate_memory_artifact

    promotion_value = validate_memory_artifact(dict(promotion), "memory-promotion")
    receipt_value = (
        None
        if review_receipt is None
        else validate_memory_review_receipt(review_receipt)
    )
    if receipt_value is None and (
        promotion_value["run_id"] != queue_value["run_id"]
        or promotion_value["candidates_digest"] != queue_value["candidates_digest"]
        or promotion_value["catalog_after_digest"] != queue_value["catalog_digest"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_REPORT_AUTHORITY_MISMATCH",
            "initial promotion does not match learning report authority",
            path="memory-promotion:$",
        )
    if receipt_value is not None and (
        receipt_value["run_id"] != queue_value["run_id"]
        or receipt_value["session_digest"] != session_value["content_digest"]
        or receipt_value["review_queue_digest"] != queue_value["content_digest"]
        or receipt_value["candidates_digest"] != queue_value["candidates_digest"]
        or receipt_value["promotion_digest"] != promotion_value["content_digest"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_REPORT_AUTHORITY_MISMATCH",
            "review receipt does not match learning report authority",
            path="memory-review-receipt:$",
        )
    catalog_health = _catalog_health(catalog, promotion_value["evaluated_at"])
    expected_catalog_digest = (
        promotion_value["catalog_after_digest"]
        if receipt_value is None
        else receipt_value["catalog_after_digest"]
    )
    if catalog_health["catalog_digest"] != expected_catalog_digest:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_REPORT_CATALOG_MISMATCH",
            "catalog changed outside the report promotion authority",
            path="catalog:$.content_digest",
        )
    report = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "learning-report",
            "run_id": queue_value["run_id"],
            "session_digest": session_value["content_digest"],
            "candidates_digest": queue_value["candidates_digest"],
            "review_queue_digest": queue_value["content_digest"],
            "review_receipt_digest": (
                None if receipt_value is None else receipt_value["content_digest"]
            ),
            "promotion_digest": promotion_value["content_digest"],
            "evaluated_at": promotion_value["evaluated_at"],
            "status": (
                ("partial" if queue_value["held"] else "complete")
                if receipt_value is None
                else (
                    "partial"
                    if receipt_value["status"] == "held"
                    else "complete"
                )
            ),
            "next_action": (
                queue_value["next_action"]
                if receipt_value is None
                else receipt_value["next_action"]
            ),
            "catalog_health": catalog_health,
            "trace": trace or [],
        }
    )
    return validate_learning_report(report, catalog=catalog)


def validate_learning_report(
    value: Any,
    *,
    catalog: Mapping[str, Any] | None = None,
    path: str = "learning-report:$",
) -> dict[str, Any]:
    report = expect_object(value, path)
    expect_keys(
        report,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "session_digest",
            "candidates_digest",
            "review_queue_digest",
            "review_receipt_digest",
            "promotion_digest",
            "evaluated_at",
            "status",
            "next_action",
            "catalog_health",
            "trace",
            "content_digest",
        },
    )
    if report["schema_version"] != MEMORY_SCHEMA_VERSION or report["kind"] != "learning-report":
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_REPORT_INVALID",
            "learning report version or kind is invalid",
            path=path,
        )
    expect_stable_id(report["run_id"], f"{path}.run_id")
    for field in (
        "session_digest",
        "candidates_digest",
        "review_queue_digest",
        "review_receipt_digest",
        "promotion_digest",
    ):
        if field == "review_receipt_digest" and report[field] is None:
            continue
        expect_digest(report[field], f"{path}.{field}")
    validate_timestamp(report["evaluated_at"], f"{path}.evaluated_at")
    status = expect_enum(report["status"], f"{path}.status", {"complete", "partial"})
    expected_next = (
        "memory-review"
        if status == "partial" and report["review_receipt_digest"] is None
        else "none"
    )
    if report["next_action"] != expected_next:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_REPORT_STATE_INVALID",
            "learning report next_action does not match status",
            path=f"{path}.next_action",
        )
    health = expect_object(report["catalog_health"], f"{path}.catalog_health")
    expect_keys(
        health,
        f"{path}.catalog_health",
        required={
            "catalog_digest",
            "generation",
            "record_count",
            "tombstone_count",
            "by_kind",
            "by_status",
            "expiry_review",
        },
    )
    expect_digest(health["catalog_digest"], f"{path}.catalog_health.catalog_digest")
    for field in ("generation", "record_count", "tombstone_count"):
        expect_int(health[field], f"{path}.catalog_health.{field}", minimum=0)
    by_kind = expect_object(health["by_kind"], f"{path}.catalog_health.by_kind")
    expect_keys(by_kind, f"{path}.catalog_health.by_kind", required=set(MEMORY_KINDS))
    by_status = expect_object(health["by_status"], f"{path}.catalog_health.by_status")
    expect_keys(
        by_status,
        f"{path}.catalog_health.by_status",
        required=set(MEMORY_RECORD_STATUSES),
    )
    for key, count in (*by_kind.items(), *by_status.items()):
        expect_int(count, f"{path}.catalog_health.counts.{key}", minimum=0)
    expiry = expect_object(
        health["expiry_review"], f"{path}.catalog_health.expiry_review"
    )
    expect_keys(
        expiry,
        f"{path}.catalog_health.expiry_review",
        required={"evaluated_count", "expired_count", "current_count"},
    )
    for field in ("evaluated_count", "expired_count", "current_count"):
        expect_int(expiry[field], f"{path}.catalog_health.expiry_review.{field}", minimum=0)
    if (
        sum(by_kind.values()) != health["record_count"]
        or sum(by_status.values()) != health["record_count"]
        or expiry["evaluated_count"] != health["record_count"]
        or expiry["expired_count"] + expiry["current_count"] != health["record_count"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_REPORT_CATALOG_COUNTS_INVALID",
            "catalog health counts are inconsistent",
            path=f"{path}.catalog_health",
        )
    rows = expect_list(report["trace"], f"{path}.trace")
    trace_keys: list[tuple[str, str, str, str, str]] = []
    for index, raw in enumerate(rows):
        item_path = f"{path}.trace[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "source_run_id",
                "memory_id",
                "target_case_id",
                "target_assignment_id",
                "target_agent_id",
                "target_agent_name",
                "target_agent_title",
                "target_agent_role",
                "use",
                "validation",
                "evidence_ids",
            },
        )
        source_run_id = expect_stable_id(item["source_run_id"], f"{item_path}.source_run_id")
        memory_id = expect_string(item["memory_id"], f"{item_path}.memory_id")
        if not MEMORY_ID_RE.fullmatch(memory_id):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_REPORT_TRACE_INVALID",
                "trace memory_id is invalid",
                path=f"{item_path}.memory_id",
            )
        target_case_id = item["target_case_id"]
        if target_case_id is not None:
            target_case_id = expect_stable_id(
                target_case_id, f"{item_path}.target_case_id"
            )
        target_assignment_id = expect_stable_id(
            item["target_assignment_id"], f"{item_path}.target_assignment_id"
        )
        target_agent_id = expect_stable_id(item["target_agent_id"], f"{item_path}.target_agent_id")
        if target_assignment_id != target_agent_id:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_REPORT_TRACE_IDENTITY_INVALID",
                "trace assignment and agent IDs must identify the same packet",
                path=item_path,
            )
        identity = validate_agent_identity(
            {
                "agent_id": target_agent_id,
                "name": item["target_agent_name"],
                "title": item["target_agent_title"],
                "role": item["target_agent_role"],
            },
            f"{item_path}.target_agent",
            expected_agent_id=target_agent_id,
        )
        if target_case_id is None and identity["role"] not in {"lead", "mapper"}:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_REPORT_TRACE_IDENTITY_INVALID",
                "case-free trace rows are reserved for Mapper or Lead delivery",
                path=item_path,
            )
        if target_case_id is not None and identity["role"] in {"lead", "mapper"}:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_REPORT_TRACE_IDENTITY_INVALID",
                "Mapper and Lead trace rows cannot claim specialist case delivery",
                path=item_path,
            )
        expect_enum(item["use"], f"{item_path}.use", MEMORY_USE_OUTCOMES)
        expect_enum(
            item["validation"],
            f"{item_path}.validation",
            MEMORY_VALIDATION_OUTCOMES,
        )
        evidence_ids = expect_id_list(item["evidence_ids"], f"{item_path}.evidence_ids")
        if evidence_ids != sorted(evidence_ids):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_REPORT_TRACE_INVALID",
                "trace evidence IDs must be sorted",
                path=f"{item_path}.evidence_ids",
            )
        trace_keys.append(
            (
                source_run_id,
                memory_id,
                target_case_id or "",
                target_assignment_id,
                target_agent_id,
            )
        )
    if trace_keys != sorted(set(trace_keys)):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_REPORT_TRACE_INVALID",
            "trace rows must be unique and sorted",
            path=f"{path}.trace",
        )
    if catalog is not None:
        expected_health = _catalog_health(catalog, report["evaluated_at"])
        if canonical_json(health) != canonical_json(expected_health):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_REPORT_CATALOG_MISMATCH",
                "catalog health does not match the authoritative catalog",
                path=f"{path}.catalog_health",
            )
    verify_artifact_seal(report, path)
    reject_forbidden_memory_data(report, path)
    return report
