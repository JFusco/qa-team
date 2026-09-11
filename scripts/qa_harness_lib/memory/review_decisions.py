"""Exhaustive, digest-bound Lead decisions for guarded memory review."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    canonical_text,
    expect_digest,
    expect_enum,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    verify_artifact_seal,
)
from .artifacts import validate_memory_artifact
from .configuration import validate_learning_session
from .constants import MEMORY_KINDS, MEMORY_SCHEMA_VERSION
from .security import (
    CANDIDATE_ID_RE,
    MEMORY_ID_RE,
    expect_excerpt,
    reject_forbidden_memory_data,
    validate_memory_namespace,
    validate_timestamp,
)

__all__ = [
    "validate_memory_review_approval",
    "validate_memory_review_queue",
]


def _candidate_index(
    candidates: Mapping[str, Any],
) -> dict[str, dict[str, Any]]:
    artifact = validate_memory_artifact(dict(candidates), "memory-candidates")
    return {item["candidate_id"]: item for item in artifact["candidates"]}


def validate_memory_review_queue(
    value: Any,
    *,
    session: Mapping[str, Any] | None = None,
    candidates: Mapping[str, Any] | None = None,
    path: str = "memory-review-queue:$",
) -> dict[str, Any]:
    queue = expect_object(value, path)
    expect_keys(
        queue,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "session_digest",
            "namespace",
            "candidates_digest",
            "catalog_digest",
            "status",
            "held",
            "next_action",
            "content_digest",
        },
    )
    if queue["schema_version"] != MEMORY_SCHEMA_VERSION:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_SCHEMA_INCOMPATIBLE",
            "review queue schema does not match the installed harness",
            path=f"{path}.schema_version",
        )
    if queue["kind"] != "memory-review-queue":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_QUEUE_KIND_INVALID",
            "kind must be memory-review-queue",
            path=f"{path}.kind",
        )
    run_id = expect_stable_id(queue["run_id"], f"{path}.run_id")
    for field in ("session_digest", "candidates_digest", "catalog_digest"):
        expect_digest(queue[field], f"{path}.{field}")
    namespace = validate_memory_namespace(queue["namespace"], f"{path}.namespace")
    status = expect_enum(queue["status"], f"{path}.status", {"pending", "complete"})
    held = expect_list(queue["held"], f"{path}.held")
    held_ids: list[str] = []
    for index, raw in enumerate(held):
        item_path = f"{path}.held[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "candidate_id",
                "candidate_digest",
                "memory_id",
                "memory_kind",
                "trigger",
                "reason",
            },
        )
        candidate_id = expect_string(item["candidate_id"], f"{item_path}.candidate_id")
        if not CANDIDATE_ID_RE.fullmatch(candidate_id):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_CANDIDATE_INVALID",
                "invalid review candidate ID",
                path=f"{item_path}.candidate_id",
            )
        if not MEMORY_ID_RE.fullmatch(
            expect_string(item["memory_id"], f"{item_path}.memory_id")
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_CANDIDATE_INVALID",
                "invalid review memory ID",
                path=f"{item_path}.memory_id",
            )
        expect_digest(item["candidate_digest"], f"{item_path}.candidate_digest")
        expect_enum(item["memory_kind"], f"{item_path}.memory_kind", MEMORY_KINDS)
        trigger = expect_enum(
            item["trigger"],
            f"{item_path}.trigger",
            {"review-required", "quarantined"},
        )
        expect_excerpt(item["reason"], f"{item_path}.reason")
        held_ids.append(candidate_id)
    if held_ids != sorted(set(held_ids)):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_QUEUE_ORDER_INVALID",
            "held review candidates must be unique and sorted",
            path=f"{path}.held",
        )
    expected_status = "pending" if held else "complete"
    expected_next = "memory-review" if held else "none"
    if status != expected_status or queue["next_action"] != expected_next:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_QUEUE_STATE_INVALID",
            "review queue status and next_action must reflect held candidates",
            path=path,
        )
    if session is not None:
        session_value = validate_learning_session(session, run_id=run_id)
        if (
            queue["session_digest"] != session_value["content_digest"]
            or canonical_json(namespace) != canonical_json(session_value["namespace"])
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_SESSION_MISMATCH",
                "review queue is not bound to the learning session",
                path=path,
            )
    if candidates is not None:
        candidate_rows = _candidate_index(candidates)
        candidate_value = dict(candidates)
        if queue["candidates_digest"] != candidate_value.get("content_digest"):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_CANDIDATES_MISMATCH",
                "review queue is not bound to the candidate artifact",
                path=f"{path}.candidates_digest",
            )
        if candidate_value.get("run_id") != run_id or canonical_json(
            candidate_value.get("namespace")
        ) != canonical_json(namespace):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_CANDIDATES_MISMATCH",
                "review queue and candidate authority differ",
                path=path,
            )
        for index, item in enumerate(held):
            candidate = candidate_rows.get(item["candidate_id"])
            if (
                candidate is None
                or candidate["content_digest"] != item["candidate_digest"]
                or candidate["memory_id"] != item["memory_id"]
                or candidate["memory_kind"] != item["memory_kind"]
                or not candidate["promotion_eligible"]
                or (
                    item["trigger"] == "review-required"
                    and not candidate["review_required"]
                )
            ):
                raise HarnessError(
                    EXIT_VALIDATION,
                    "MEMORY_REVIEW_CANDIDATES_MISMATCH",
                    "held row does not match an eligible review candidate",
                    path=f"{path}.held[{index}]",
                )
    verify_artifact_seal(queue, path)
    reject_forbidden_memory_data(queue, path)
    return queue


def _validate_decision_details(
    details: Any,
    *,
    queue_row: Mapping[str, Any] | None,
    decision: str,
    path: str,
) -> dict[str, Any]:
    value = expect_object(details, path)
    console_approval = bool(
        queue_row is not None
        and queue_row["memory_kind"] == "known-console-noise"
        and decision == "approve"
    )
    console_fields = {"valid_from", "valid_until", "occurrence_range", "context"}
    expect_keys(
        value,
        path,
        required={"owner", "rationale"} | (console_fields if console_approval else set()),
        optional=set() if console_approval else console_fields,
    )
    owner = expect_string(value["owner"], f"{path}.owner")
    rationale = expect_string(value["rationale"], f"{path}.rationale")
    if owner != canonical_text(owner) or rationale != canonical_text(rationale):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_APPROVAL_INVALID",
            "review owner and rationale must use canonical text",
            path=path,
        )
    if not console_approval and set(value) != {"owner", "rationale"}:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_APPROVAL_INVALID",
            "non-console decisions cannot carry console approval authority",
            path=path,
        )
    return value


def _validate_decisions(
    value: Any,
    *,
    queue: Mapping[str, Any],
    path: str,
) -> list[dict[str, Any]]:
    decisions = expect_list(value, path)
    queue_rows = {item["candidate_id"]: item for item in queue["held"]}
    decision_ids: list[str] = []
    for index, raw in enumerate(decisions):
        item_path = f"{path}[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"candidate_id", "candidate_digest", "decision", "details"},
        )
        candidate_id = expect_string(item["candidate_id"], f"{item_path}.candidate_id")
        if not CANDIDATE_ID_RE.fullmatch(candidate_id):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_APPROVAL_INVALID",
                "invalid review candidate ID",
                path=f"{item_path}.candidate_id",
            )
        candidate_digest = expect_digest(
            item["candidate_digest"], f"{item_path}.candidate_digest"
        )
        decision = expect_enum(
            item["decision"], f"{item_path}.decision", {"approve", "reject", "hold"}
        )
        queue_row = queue_rows.get(candidate_id)
        if queue_row is not None and candidate_digest != queue_row["candidate_digest"]:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_APPROVAL_BINDING_MISMATCH",
                "review decision is bound to a different candidate revision",
                path=f"{item_path}.candidate_digest",
                details={
                    "expected": queue_row["candidate_digest"],
                    "received": candidate_digest,
                },
            )
        _validate_decision_details(
            item["details"],
            queue_row=queue_row,
            decision=decision,
            path=f"{item_path}.details",
        )
        decision_ids.append(candidate_id)
    expected_ids = [item["candidate_id"] for item in queue["held"]]
    if decision_ids != expected_ids:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_DECISIONS_INCOMPLETE",
            "review decisions must cover every queued candidate exactly once in queue order",
            path=path,
            details={
                "expected": expected_ids,
                "received": decision_ids,
                "missing": sorted(set(expected_ids) - set(decision_ids)),
                "unknown": sorted(set(decision_ids) - set(expected_ids)),
            },
        )
    return decisions


def validate_memory_review_approval(
    value: Any,
    *,
    queue: Mapping[str, Any],
    session: Mapping[str, Any],
    candidates: Mapping[str, Any],
    path: str = "memory-review-approval:$",
) -> dict[str, Any]:
    approval = expect_object(value, path)
    expect_keys(
        approval,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "session_digest",
            "review_queue_digest",
            "candidates_digest",
            "expected_catalog_digest",
            "evaluated_at",
            "decisions",
            "content_digest",
        },
    )
    if approval["schema_version"] != MEMORY_SCHEMA_VERSION:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_SCHEMA_INCOMPATIBLE",
            "review approval schema does not match the installed harness",
            path=f"{path}.schema_version",
        )
    if approval["kind"] != "memory-review-approval":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_APPROVAL_KIND_INVALID",
            "kind must be memory-review-approval",
            path=f"{path}.kind",
        )
    run_id = expect_stable_id(approval["run_id"], f"{path}.run_id")
    for field in (
        "session_digest",
        "review_queue_digest",
        "candidates_digest",
        "expected_catalog_digest",
    ):
        expect_digest(approval[field], f"{path}.{field}")
    validate_timestamp(approval["evaluated_at"], f"{path}.evaluated_at")
    session_value = validate_learning_session(session, run_id=run_id)
    queue_value = validate_memory_review_queue(
        queue, session=session_value, candidates=candidates
    )
    _validate_decisions(
        approval["decisions"], queue=queue_value, path=f"{path}.decisions"
    )
    expected_bindings = {
        "run_id": queue_value["run_id"],
        "session_digest": session_value["content_digest"],
        "review_queue_digest": queue_value["content_digest"],
        "candidates_digest": queue_value["candidates_digest"],
        "expected_catalog_digest": queue_value["catalog_digest"],
    }
    for field, expected in expected_bindings.items():
        if approval[field] != expected:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_APPROVAL_BINDING_MISMATCH",
                "review approval does not match pending run authority",
                path=f"{path}.{field}",
                details={"expected": expected, "received": approval[field]},
            )
    verify_artifact_seal(approval, path)
    reject_forbidden_memory_data(approval, path)
    return approval
