"""Deterministic post-finalization reducer for run-local QA learning."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    digest,
    document_digest,
    expect_keys,
    expect_object,
    seal_artifact,
    verify_artifact_seal,
)
from .artifacts import validate_memory_artifact
from .candidates import derive_memory_candidates
from .configuration import (
    LEARNING_CANDIDATES_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    build_memory_review_queue,
)
from .contradiction_transition import (
    plan_contradiction_quarantine,
    quarantine_contradicted_memory,
)
from .console import load_console_authorities
from .learning_identity import build_persisted_learning_trace
from .operations import plan_memory_promotion, promote_memory
from .review import (
    build_learning_report,
    validate_memory_review_queue,
)
from .run_finalization_artifacts import (
    CONTRADICTION_QUARANTINE_RELATIVE_PATH,
    load_finalization_delivery,
    persist_finalization_artifacts,
    read_canonical_finalization_artifact,
    resolve_finalization_authority,
    validate_contradiction_quarantine,
    validate_final_feedback,
)
from .store import MemoryStore

_OUTPUT_PATHS = (
    LEARNING_CANDIDATES_RELATIVE_PATH,
    CONTRADICTION_QUARANTINE_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
)
FINALIZATION_TRANSACTION_RELATIVE_PATH = Path("learning/finalization-transaction.json")
_OUTPUT_FIELDS = {
    "candidates": LEARNING_CANDIDATES_RELATIVE_PATH,
    "contradiction_quarantine": CONTRADICTION_QUARANTINE_RELATIVE_PATH,
    "promotion": MEMORY_PROMOTION_RELATIVE_PATH,
    "review_queue": MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    "learning_report": LEARNING_REPORT_RELATIVE_PATH,
}

__all__ = ["FINALIZATION_TRANSACTION_RELATIVE_PATH", "finalize_run_learning", "project_final_report_learning", "validate_finalization_transaction"]


def _contradicted_ids(feedback: Mapping[str, Any]) -> set[str]:
    return {
        item["memory_id"]
        for item in feedback["entries"]
        if item["validation"] == "contradicted"
    }


def _guard_contradicted_candidates(
    candidates: Mapping[str, Any],
    catalog: Mapping[str, Any],
    feedback: Mapping[str, Any],
) -> dict[str, Any]:
    """Force every contradicted record through explicit Lead review."""

    value = validate_memory_artifact(dict(candidates), "memory-candidates")
    catalog_records = {item["memory_id"]: item for item in catalog["records"]}
    contradictions = _contradicted_ids(feedback)
    rows: list[dict[str, Any]] = []
    covered: set[str] = set()
    for raw in value["candidates"]:
        candidate = raw
        if candidate["memory_id"] in contradictions:
            candidate = seal_artifact(
                {
                    **candidate,
                    "promotion_basis": "contradicted-delivery",
                    "review_required": True,
                    "reason": "finalized feedback contradiction requires Lead review",
                }
            )
            if candidate["promotion_eligible"]:
                covered.add(candidate["memory_id"])
        rows.append(candidate)
    for memory_id in sorted(contradictions - covered):
        record = catalog_records.get(memory_id)
        if record is None:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_CONTRADICTION_RECORD_MISSING",
                "contradicted delivered memory is absent from the catalog",
                path=memory_id,
            )
        rows.append(
            seal_artifact(
                {
                    "candidate_id": digest(
                        "qamc",
                        {
                            "memory_id": memory_id,
                            "feedback_digest": feedback["content_digest"],
                            "decision": "contradiction-review",
                        },
                    ),
                    "memory_id": memory_id,
                    "memory_kind": record["memory_kind"],
                    "reason": "finalized feedback contradiction requires Lead review",
                    "promotion_eligible": True,
                    "promotion_policy": "guarded-hybrid",
                    "promotion_basis": "contradicted-delivery",
                    "review_required": True,
                    "record": record,
                }
            )
        )
    unsealed = {key: item for key, item in value.items() if key != "content_digest"}
    unsealed["candidates"] = sorted(rows, key=lambda item: item["candidate_id"])
    return validate_memory_artifact(seal_artifact(unsealed), "memory-candidates")


def _output_state(run_dir: Path) -> tuple[bool, bool]:
    existing = [
        (run_dir / path).exists() or (run_dir / path).is_symlink()
        for path in _OUTPUT_PATHS
    ]
    return any(existing), all(existing)


def _transaction_authority(
    authority: Mapping[str, Any],
    selection: Mapping[str, Any],
    packet_index: Mapping[str, Any],
    feedback: Mapping[str, Any],
    mapper_validation: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return {
        "session": authority["session"]["content_digest"],
        "plan": document_digest(authority["plan"]),
        "ledger": document_digest(authority["ledger"]),
        "handoffs": document_digest(authority["handoffs"]),
        "triage": document_digest(authority["triage"]),
        "final_report": document_digest(authority["final_report"]),
        "console_observations": document_digest(authority["console_observations"]),
        "selection": selection["content_digest"],
        "packet_index": packet_index["content_digest"],
        "feedback": feedback["content_digest"],
        "mapper_validation": (
            None
            if mapper_validation is None
            else mapper_validation["content_digest"]
        ),
    }


def _plan_guarded_transition(
    authority: Mapping[str, Any],
    feedback: dict[str, Any],
    catalog_before: Mapping[str, Any],
) -> dict[str, Any]:
    derived = derive_memory_candidates(
        authority["plan"],
        authority["session"]["namespace"],
        authority["ledger"],
        authority["handoffs"],
        authority["triage"],
        authority["final_report"],
        authority["console_observations"],
        evaluated_at=authority["evaluated_at"],
    )
    candidates = _guard_contradicted_candidates(derived, catalog_before, feedback)
    quarantine, catalog_after_quarantine = plan_contradiction_quarantine(
        catalog_before,
        session=authority["session"],
        feedback=feedback,
        candidates=candidates,
        evaluated_at=authority["evaluated_at"],
    )
    promotion, catalog_after_promotion = plan_memory_promotion(
        candidates,
        catalog_after_quarantine,
        None,
        evaluated_at=authority["evaluated_at"],
        source_plan=authority["plan"],
    )
    queue = build_memory_review_queue(authority["session"], candidates, promotion)
    queue = validate_memory_review_queue(
        queue, session=authority["session"], candidates=candidates
    )
    _require_quarantine_review(quarantine, queue)
    return {
        "candidates": candidates,
        "contradiction_quarantine": quarantine,
        "promotion": promotion,
        "review_queue": queue,
        "catalog_after_promotion": catalog_after_promotion,
    }


def _build_transaction(
    authority: Mapping[str, Any],
    selection: dict[str, Any],
    packet_index: dict[str, Any],
    feedback: dict[str, Any],
    catalog_before: Mapping[str, Any],
) -> dict[str, Any]:
    transition = _plan_guarded_transition(authority, feedback, catalog_before)
    candidates = transition["candidates"]
    quarantine = transition["contradiction_quarantine"]
    promotion = transition["promotion"]
    queue = transition["review_queue"]
    catalog_after_promotion = transition["catalog_after_promotion"]
    _require_final_report_review_state(
        authority["final_report"], candidates=candidates, queue=queue,
        feedback=feedback,
    )
    trace, mapper_validation = build_persisted_learning_trace(
        authority["run_dir"], authority["plan"], selection, packet_index,
        feedback,
    )
    report = build_learning_report(
        session=authority["session"],
        candidates=candidates,
        queue=queue,
        promotion=promotion,
        catalog=catalog_after_promotion,
        trace=trace,
    )
    return seal_artifact(
        {
            "schema_version": candidates["schema_version"],
            "kind": "learning-finalization-transaction",
            "run_id": authority["session"]["run_id"],
            "evaluated_at": authority["evaluated_at"],
            "authority_digests": _transaction_authority(
                authority, selection, packet_index, feedback, mapper_validation
            ),
            "catalog_before": dict(catalog_before),
            "catalog_after_quarantine_digest": quarantine[
                "catalog_after_digest"
            ],
            "catalog_after_promotion_digest": promotion["catalog_after_digest"],
            "outputs": {
                "candidates": candidates,
                "contradiction_quarantine": quarantine,
                "promotion": promotion,
                "review_queue": queue,
                "learning_report": report,
            },
        }
    )


def validate_finalization_transaction(
    value: Any,
    authority: Mapping[str, Any],
    selection: dict[str, Any],
    packet_index: dict[str, Any],
    feedback: dict[str, Any],
) -> dict[str, Any]:
    transaction = expect_object(value, "learning-finalization-transaction:$")
    expect_keys(
        transaction,
        "learning-finalization-transaction:$",
        required={
            "schema_version",
            "kind",
            "run_id",
            "evaluated_at",
            "authority_digests",
            "catalog_before",
            "catalog_after_quarantine_digest",
            "catalog_after_promotion_digest",
            "outputs",
            "content_digest",
        },
    )
    verify_artifact_seal(transaction, "learning-finalization-transaction:$")
    expected = _build_transaction(
        authority,
        selection,
        packet_index,
        feedback,
        expect_object(
            transaction["catalog_before"],
            "learning-finalization-transaction:$.catalog_before",
        ),
    )
    if canonical_json(transaction) != canonical_json(expected):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_TRANSACTION_CONFLICT",
            "recovery transaction differs from exact finalization authority",
            path=str(authority["run_dir"] / FINALIZATION_TRANSACTION_RELATIVE_PATH),
        )
    return transaction


def _validate_transaction_outputs(
    run_dir: Path, transaction: Mapping[str, Any]
) -> tuple[bool, bool]:
    any_outputs, all_outputs = _output_state(run_dir)
    outputs = transaction["outputs"]
    for field, relative_path in _OUTPUT_FIELDS.items():
        path = run_dir / relative_path
        if not path.exists() and not path.is_symlink():
            continue
        stored = read_canonical_finalization_artifact(path)
        if canonical_json(stored) != canonical_json(outputs[field]):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_ARTIFACT_CONFLICT",
                "partial output differs from the recovery transaction",
                path=str(path),
            )
    return any_outputs, all_outputs


def _persist_transaction_outputs(
    run_dir: Path, transaction: Mapping[str, Any]
) -> None:
    persist_finalization_artifacts(
        run_dir,
        [
            (relative_path, transaction["outputs"][field])
            for field, relative_path in _OUTPUT_FIELDS.items()
        ],
    )


def _candidate_authority(
    candidates: Mapping[str, Any], authority: Mapping[str, Any]
) -> dict[str, Any]:
    value = validate_memory_artifact(
        dict(candidates), "memory-candidates", plan=authority["plan"]
    )
    expected = {
        "run_id": authority["session"]["run_id"],
        "evaluated_at": authority["evaluated_at"],
        "namespace": authority["session"]["namespace"],
        "report": document_digest(authority["final_report"]),
    }
    actual = {
        "run_id": value["run_id"],
        "evaluated_at": value["evaluated_at"],
        "namespace": value["namespace"],
        "report": value["authority_digests"].get("report"),
    }
    if canonical_json(actual) != canonical_json(expected):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_CANDIDATE_AUTHORITY_MISMATCH",
            "memory candidates differ from exact finalization authority",
            path="memory-candidates:$",
        )
    return value


def _require_quarantine_review(
    receipt: Mapping[str, Any], queue: Mapping[str, Any]
) -> None:
    queued = {item["candidate_id"] for item in queue["held"]}
    required = {
        candidate_id
        for row in receipt["quarantined"]
        for candidate_id in row["review_candidate_ids"]
    }
    if not required <= queued:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONTRADICTION_REVIEW_MISSING",
            "quarantined contradictions must remain in the Lead review queue",
            path="memory-review-queue:$.held",
        )


def _require_final_report_review_state(
    final_report: Mapping[str, Any], *, candidates: Mapping[str, Any],
    queue: Mapping[str, Any], feedback: Mapping[str, Any]
) -> None:
    """Require the pre-sealed report to predict the guarded reducer outcome."""

    learning = final_report["learning"]
    expected = _projected_learning_fields(
        candidates, queue, _contradicted_ids(feedback)
    )
    actual = {field: learning.get(field) for field in expected}
    if canonical_json(actual) != canonical_json(expected):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINAL_REPORT_REVIEW_STATE_MISMATCH",
            "final report does not predict the guarded review transition",
            path="final-report:$.learning",
            details={"expected": expected, "received": actual},
        )


def _projected_learning_fields(
    candidates: Mapping[str, Any], queue: Mapping[str, Any],
    contradicted_memory_ids: set[str]
) -> dict[str, Any]:
    candidate_rows = {
        item["candidate_id"]: item for item in candidates["candidates"]
    }
    reasons: set[str] = set()
    for item in queue["held"]:
        candidate = candidate_rows[item["candidate_id"]]
        if item["trigger"] == "quarantined":
            reasons.add("promotion-quarantined")
        if not candidate["review_required"]:
            continue
        if candidate["memory_id"] in contradicted_memory_ids:
            reasons.add("contradicted-delivery")
        elif candidate["memory_kind"] == "known-console-noise":
            reasons.add("known-console-rule")
        elif candidate["memory_kind"] == "workflow":
            reasons.add("observational-workflow")
        else:
            reasons.add("guarded-candidate")
    review_required = bool(queue["held"])
    return {
        "status": "partial" if review_required else "complete",
        "reason_code": (
            "guarded-review-pending"
            if review_required
            else "delivery-feedback-validated"
        ),
        "next_action": "memory-review" if review_required else "none",
        "review_reason_codes": sorted(reasons),
    }


def _with_projected_learning(
    final_report: Mapping[str, Any],
    candidates: Mapping[str, Any],
    queue: Mapping[str, Any],
    feedback: Mapping[str, Any],
) -> dict[str, Any]:
    report = dict(expect_object(final_report, "final-report:$"))
    verify_artifact_seal(report, "final-report:$")
    learning = dict(expect_object(report["learning"], "final-report:$.learning"))
    learning.update(
        _projected_learning_fields(candidates, queue, _contradicted_ids(feedback))
    )
    report["learning"] = learning
    report.pop("content_digest", None)
    return seal_artifact(report)


def project_final_report_learning(
    *,
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    handoffs: Sequence[Any],
    triage: Mapping[str, Any] | None,
    final_report: Mapping[str, Any],
    feedback: Mapping[str, Any],
    console_observations: Sequence[Mapping[str, Any]],
    catalog_before: Mapping[str, Any],
    evaluated_at: str,
) -> dict[str, Any]:
    """Project the exact guarded outcome and prove report-digest stability."""

    authority = {
        "session": dict(session),
        "plan": dict(plan),
        "ledger": dict(ledger),
        "handoffs": list(handoffs),
        "triage": None if triage is None else dict(triage),
        "final_report": dict(final_report),
        "console_observations": [dict(item) for item in console_observations],
        "evaluated_at": evaluated_at,
    }
    first = _plan_guarded_transition(authority, dict(feedback), catalog_before)
    projected = _with_projected_learning(
        authority["final_report"], first["candidates"], first["review_queue"],
        feedback,
    )
    final_authority = {**authority, "final_report": projected}
    final = _plan_guarded_transition(final_authority, dict(feedback), catalog_before)
    stable = _with_projected_learning(
        projected, final["candidates"], final["review_queue"], feedback
    )
    if canonical_json(stable) != canonical_json(projected):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINAL_REPORT_PROJECTION_UNSTABLE",
            "guarded learning state changed after binding the final report digest",
            path="final-report:$.learning",
        )
    _require_final_report_review_state(
        projected, candidates=final["candidates"], queue=final["review_queue"],
        feedback=feedback,
    )
    return projected


def _load_completed_outputs(
    authority: Mapping[str, Any],
    selection: dict[str, Any],
    packet_index: dict[str, Any],
    feedback: dict[str, Any],
) -> dict[str, Any]:
    run_dir = authority["run_dir"]
    candidates = _candidate_authority(
        read_canonical_finalization_artifact(
            run_dir / LEARNING_CANDIDATES_RELATIVE_PATH
        ),
        authority,
    )
    quarantine = validate_contradiction_quarantine(
        read_canonical_finalization_artifact(
            run_dir / CONTRADICTION_QUARANTINE_RELATIVE_PATH
        ),
        session=authority["session"],
        feedback=feedback,
        candidates=candidates,
    )
    promotion = validate_memory_artifact(
        read_canonical_finalization_artifact(
            run_dir / MEMORY_PROMOTION_RELATIVE_PATH
        ),
        "memory-promotion",
        candidates=candidates,
    )
    if (
        promotion["evaluated_at"] != authority["evaluated_at"]
        or promotion["catalog_before_digest"] != quarantine["catalog_after_digest"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_PROMOTION_MISMATCH",
            "promotion does not continue the contradiction quarantine transition",
            path="memory-promotion:$",
        )
    queue = validate_memory_review_queue(
        read_canonical_finalization_artifact(
            run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH
        ),
        session=authority["session"],
        candidates=candidates,
    )
    if queue["catalog_digest"] != promotion["catalog_after_digest"]:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_QUEUE_MISMATCH",
            "review queue does not bind the post-promotion catalog",
            path="memory-review-queue:$.catalog_digest",
        )
    _require_quarantine_review(quarantine, queue)
    _require_final_report_review_state(
        authority["final_report"], candidates=candidates, queue=queue,
        feedback=feedback,
    )
    trace, _ = build_persisted_learning_trace(
        authority["run_dir"], authority["plan"], selection, packet_index,
        feedback,
    )
    catalog = MemoryStore(
        authority["session"]["memory_dir"], authority["session"]["namespace"]
    ).load()
    expected = build_learning_report(
        session=authority["session"],
        candidates=candidates,
        queue=queue,
        promotion=promotion,
        catalog=catalog,
        trace=trace,
    )
    stored = read_canonical_finalization_artifact(
        run_dir / LEARNING_REPORT_RELATIVE_PATH
    )
    if canonical_json(stored) != canonical_json(expected):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_REPORT_MISMATCH",
            "learning report does not match exact persisted reducer authority",
            path="learning-report:$",
        )
    return stored


def finalize_run_learning(
    run_dir: Path | str,
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    handoffs: Sequence[Any],
    triage: Mapping[str, Any] | None,
    final_report: Mapping[str, Any],
    feedback: Mapping[str, Any],
    console_observations: Sequence[Mapping[str, Any]],
    *,
    evaluated_at: str,
) -> dict[str, Any] | None:
    """Reduce a complete run into durable guarded-hybrid learning state."""

    authority = resolve_finalization_authority(
        run_dir,
        session,
        plan,
        ledger,
        handoffs,
        triage,
        final_report,
        console_observations,
        evaluated_at=evaluated_at,
    )
    if (
        authority["session"]["effective_mode"] != "read-write"
        or authority["final_report"]["completion_status"] != "complete"
    ):
        return None
    selection, packet_index, packets = load_finalization_delivery(
        authority["run_dir"], authority["session"], authority["plan"])
    if canonical_json(selection["namespace"]) != canonical_json(
        authority["session"]["namespace"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_SELECTION_NAMESPACE_MISMATCH",
            "persisted memory selection differs from session namespace authority",
            path="memory-selection:$.namespace",
        )
    console_authorities, missing_console_source = load_console_authorities(
        authority["run_dir"], authority["plan"], authority["session"], selection
    )
    if missing_console_source is not None:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_CONSOLE_ANNOTATIONS_REQUIRED",
            "post-finalization feedback requires every console annotation",
            path=str(missing_console_source),
        )
    feedback_value = validate_final_feedback(
        feedback,
        plan=authority["plan"],
        ledger=authority["ledger"],
        selection=selection,
        packet_index=packet_index,
        packets=packets,
        final_report=authority["final_report"],
        console_authorities=console_authorities,
    )
    store = MemoryStore(
        authority["session"]["memory_dir"], authority["session"]["namespace"]
    )
    transaction_path = authority["run_dir"] / FINALIZATION_TRANSACTION_RELATIVE_PATH
    any_outputs, _ = _output_state(authority["run_dir"])
    if transaction_path.exists() or transaction_path.is_symlink():
        transaction = validate_finalization_transaction(
            read_canonical_finalization_artifact(transaction_path),
            authority,
            selection,
            packet_index,
            feedback_value,
        )
    else:
        if any_outputs:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_PARTIAL_STATE",
                "post-finalization outputs without a recovery transaction are unsafe",
                path=str(authority["run_dir"] / "learning"),
            )
        transaction = _build_transaction(
            authority,
            selection,
            packet_index,
            feedback_value,
            store.load(),
        )
        persist_finalization_artifacts(
            authority["run_dir"],
            [(FINALIZATION_TRANSACTION_RELATIVE_PATH, transaction)],
        )

    _, complete = _validate_transaction_outputs(
        authority["run_dir"], transaction
    )
    if complete:
        return _load_completed_outputs(
            authority, selection, packet_index, feedback_value
        )

    candidates = transaction["outputs"]["candidates"]
    catalog_before = transaction["catalog_before"]
    quarantine, catalog_after_quarantine = plan_contradiction_quarantine(
        catalog_before,
        session=authority["session"],
        feedback=feedback_value,
        candidates=candidates,
        evaluated_at=authority["evaluated_at"],
    )
    promotion, catalog_after_promotion = plan_memory_promotion(
        candidates,
        catalog_after_quarantine,
        None,
        evaluated_at=authority["evaluated_at"],
        source_plan=authority["plan"],
    )
    current = store.load()
    allowed_digests = {
        catalog_before["content_digest"],
        catalog_after_quarantine["content_digest"],
        catalog_after_promotion["content_digest"],
    }
    if current["content_digest"] not in allowed_digests:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_RECOVERY_CONFLICT",
            "catalog left the exact before/intermediate/after recovery lineage",
            path=str(transaction_path),
            details={
                "allowed": sorted(allowed_digests),
                "actual": current["content_digest"],
            },
        )
    if (
        current["content_digest"] == catalog_before["content_digest"]
        and catalog_before["content_digest"]
        != catalog_after_quarantine["content_digest"]
    ):
        recovered_quarantine = quarantine_contradicted_memory(
            store,
            session=authority["session"],
            feedback=feedback_value,
            candidates=candidates,
            evaluated_at=authority["evaluated_at"],
            expected_catalog_digest=catalog_before["content_digest"],
            catalog_before=catalog_before,
        )
        if canonical_json(recovered_quarantine) != canonical_json(quarantine):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_RECOVERY_CONFLICT",
                "quarantine recovery differs from the sealed transaction",
                path=str(transaction_path),
            )
    recovered_promotion = promote_memory(
        candidates,
        authority["session"]["memory_dir"],
        None,
        expected_catalog_digest=catalog_after_quarantine["content_digest"],
        evaluated_at=authority["evaluated_at"],
        catalog_before=catalog_after_quarantine,
        source_plan=authority["plan"],
    )
    if canonical_json(recovered_promotion) != canonical_json(promotion):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_RECOVERY_CONFLICT",
            "promotion recovery differs from the sealed transaction",
            path=str(transaction_path),
        )
    _persist_transaction_outputs(authority["run_dir"], transaction)
    return transaction["outputs"]["learning_report"]
