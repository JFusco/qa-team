"""Validation and artifact primitives for post-finalization learning."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from ..constants import SCHEMA_VERSION
from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    document_digest,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    read_json,
    verify_artifact_seal,
)
from ..execution.handoff import validate_handoff
from ..execution.ledger import validate_canonical_ledger, validate_ledger
from ..orchestration.storage import validate_run_layout
from ..planning.plan import validate_plan
from ..planning.routing import validate_persisted_agent_packets
from ..tickets.tracking import validate_triage
from .artifacts import (
    validate_console_observations,
    validate_memory_artifact,
)
from .configuration import LEARNING_SESSION_RELATIVE_PATH, validate_learning_session
from .console import console_authority_digest
from .constants import (
    MEMORY_IMPACT_OUTCOMES,
    MEMORY_SCHEMA_VERSION,
    MEMORY_USE_OUTCOMES,
    MEMORY_VALIDATION_OUTCOMES,
)
from .feedback import memory_delivery_bindings
from .feedback_comparison import require_derived_feedback_evaluation
from .learning_identity import project_target_agents
from .lifecycle import (
    load_plan_mapper_memory_recall,
    MEMORY_SELECTION_RELATIVE_PATH,
    PLAN_IMPACT_RELATIVE_PATH,
    PLAN_QUERY_RELATIVE_PATH,
    PLAN_RESULTS_RELATIVE_PATH,
)
from .plan_impact import build_memory_plan_impact, validate_memory_plan_impact
from .retrieval import build_plan_memory_query
from .security import timestamp_value, validate_memory_namespace, validate_timestamp

CONTRADICTION_QUARANTINE_RELATIVE_PATH = Path("learning/contradiction-quarantine.json")

__all__ = [
    "CONTRADICTION_QUARANTINE_RELATIVE_PATH",
    "load_finalization_delivery",
    "load_finalization_recall",
    "persist_finalization_artifacts",
    "resolve_finalization_authority",
    "validate_contradiction_quarantine",
    "validate_final_feedback",
]

_PLAN_RECALL_PATHS = {
    "query": PLAN_QUERY_RELATIVE_PATH,
    "results": PLAN_RESULTS_RELATIVE_PATH,
    "selection": MEMORY_SELECTION_RELATIVE_PATH,
    "impact": PLAN_IMPACT_RELATIVE_PATH,
}


def _encoded_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def _reject(
    code: str,
    message: str,
    path: str,
    *,
    exit_code: int = EXIT_VALIDATION,
    details: Any = None,
) -> None:
    raise HarnessError(exit_code, code, message, path=path, details=details)


def _artifact_path(run_dir: Path, relative_path: Path) -> Path:
    path = run_dir / relative_path
    if (
        path.is_symlink()
        or path.parent.is_symlink()
        or path.parent.parent != run_dir
    ):
        _reject(
            "LEARNING_FINALIZATION_PATH_UNSAFE",
            "post-finalization artifacts must be direct learning files",
            str(path),
        )
    return path


def read_canonical_finalization_artifact(path: Path) -> dict[str, Any]:
    if (
        path.is_symlink()
        or path.parent.is_symlink()
        or (path.exists() and not path.is_file())
    ):
        _reject(
            "LEARNING_FINALIZATION_PATH_UNSAFE",
            "post-finalization artifact path must be a regular file",
            str(path),
        )
    value = expect_object(read_json(path), str(path))
    if path.read_bytes() != _encoded_json(value):
        _reject(
            "LEARNING_FINALIZATION_ENCODING_INVALID",
            "post-finalization artifact bytes are not canonical",
            str(path),
        )
    return value


def persist_finalization_artifacts(
    run_dir: Path,
    artifacts: Sequence[tuple[Path, Mapping[str, Any]]],
) -> None:
    prepared: list[tuple[Path, dict[str, Any], bytes]] = []
    seen: set[Path] = set()
    for relative_path, raw in artifacts:
        path = _artifact_path(run_dir, relative_path)
        if path in seen:
            _reject(
                "LEARNING_FINALIZATION_PATH_DUPLICATE",
                "one transition cannot write an artifact twice",
                str(path),
            )
        seen.add(path)
        value = dict(expect_object(dict(raw), str(path)))
        encoded = _encoded_json(value)
        if path.exists() and (
            not path.is_file() or path.read_bytes() != encoded
        ):
            _reject(
                "LEARNING_FINALIZATION_ARTIFACT_CONFLICT",
                "immutable post-finalization artifact bytes differ",
                str(path),
                exit_code=EXIT_MERGE_CONFLICT,
            )
        prepared.append((path, value, encoded))
    for path, value, encoded in prepared:
        if not path.exists():
            atomic_write_json(path, value)
            if path.read_bytes() != encoded:
                _reject(
                    "LEARNING_FINALIZATION_WRITE_INVALID",
                    "post-finalization artifact bytes are not canonical",
                    str(path),
                )


def _resolved_run(run_dir: Path | str) -> tuple[Path, str]:
    raw = Path(run_dir).expanduser()
    if raw.is_symlink():
        _reject(
            "LEARNING_FINALIZATION_RUN_UNSAFE",
            "post-finalization run directory must not be a symlink",
            str(raw),
        )
    resolved = raw.resolve()
    if (
        not resolved.is_dir()
        or resolved.parent.name != "runs"
        or resolved.parent.parent.name != ".qa"
    ):
        _reject(
            "LEARNING_FINALIZATION_RUN_INVALID",
            "run directory must be canonical .qa/runs/<run-id>",
            str(raw),
        )
    run_id = expect_stable_id(resolved.name, "run_id")
    validate_run_layout(resolved.parents[2], run_id)
    return resolved, run_id


def _validated_handoffs(
    value: Sequence[Any], plan: dict[str, Any]
) -> list[tuple[str, dict[str, Any]]]:
    output: list[tuple[str, dict[str, Any]]] = []
    for index, raw in enumerate(value):
        path = f"handoffs[{index}]"
        pair = expect_list(list(raw), path) if isinstance(raw, tuple) else raw
        pair = expect_list(pair, path)
        if len(pair) != 2:
            _reject(
                "LEARNING_FINALIZATION_HANDOFF_INVALID",
                "handoffs must contain filename and artifact pairs",
                path,
            )
        filename = expect_string(pair[0], f"{path}.filename")
        output.append(
            (filename, validate_handoff(pair[1], plan, f"{filename}:$"))
        )
    if output != sorted(output, key=lambda item: item[0]) or len(
        {item[0] for item in output}
    ) != len(output):
        _reject(
            "LEARNING_FINALIZATION_HANDOFF_ORDER_INVALID",
            "handoff filenames must be unique and sorted",
            "handoffs",
        )
    return output


def _validate_final_report(
    report: Mapping[str, Any], run_id: str, persisted: Mapping[str, Any]
) -> dict[str, Any]:
    value = expect_object(dict(report), "final-report:$")
    if (
        value.get("schema_version") != SCHEMA_VERSION
        or value.get("kind") != "final-report"
        or value.get("run_id") != run_id
    ):
        _reject(
            "LEARNING_FINAL_REPORT_INVALID",
            "post-finalization requires the current sealed final report",
            "final-report:$",
        )
    verify_artifact_seal(value, "final-report:$")
    if canonical_json(value) != canonical_json(persisted):
        _reject(
            "LEARNING_FINAL_REPORT_MISMATCH",
            "supplied final report differs from the canonical run report",
            "final-report:$",
        )
    return value


def resolve_finalization_authority(
    run_dir: Path | str,
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    handoffs: Sequence[Any],
    triage: Mapping[str, Any] | None,
    final_report: Mapping[str, Any],
    console_observations: Sequence[Mapping[str, Any]],
    *,
    evaluated_at: str,
) -> dict[str, Any]:
    """Validate immutable run inputs before any catalog mutation."""

    validate_timestamp(evaluated_at, "evaluated_at")
    resolved_run, run_id = _resolved_run(run_dir)
    plan_value = validate_plan(dict(plan), "plan:$")
    if plan_value["run_id"] != run_id:
        _reject(
            "LEARNING_FINALIZATION_RUN_MISMATCH",
            "plan does not belong to the canonical run directory",
            "plan:$.run_id",
        )
    stored_session = validate_learning_session(
        read_canonical_finalization_artifact(
            resolved_run / LEARNING_SESSION_RELATIVE_PATH
        ),
        run_id=run_id,
    )
    session_value = validate_learning_session(session, run_id=run_id)
    if canonical_json(session_value) != canonical_json(stored_session):
        _reject(
            "LEARNING_FINALIZATION_SESSION_MISMATCH",
            "supplied learning session differs from the immutable run session",
            "learning-session:$",
        )
    if timestamp_value(evaluated_at) < timestamp_value(session_value["as_of"]):
        _reject(
            "LEARNING_FINALIZATION_TIME_INVALID",
            "post-finalization evaluation cannot predate the run-start snapshot",
            "evaluated_at",
        )
    if session_value["effective_mode"] != "off" and session_value[
        "memory_dir"
    ] != str((resolved_run.parents[2] / ".qa" / "memory").resolve()):
        _reject(
            "LEARNING_FINALIZATION_SESSION_MISMATCH",
            "learning session memory authority is outside its workspace",
            "learning-session:$.memory_dir",
        )
    handoff_values = _validated_handoffs(handoffs, plan_value)
    triage_value = (
        None
        if triage is None
        else validate_triage(dict(triage), plan_value, "triage:$")
    )
    ledger_value = validate_ledger(dict(ledger), plan_value, "ledger:$")
    receipts = getattr(handoffs, "validation_receipts", None)
    if receipts is not None:
        validate_canonical_ledger(
            ledger_value,
            plan_value,
            handoffs,
            triage_value,
            "ledger:$",
            validation_receipts=receipts,
            orchestration_state=getattr(handoffs, "orchestration_state", None),
        )
    persisted_report = read_canonical_finalization_artifact(
        resolved_run / "report.json"
    )
    report_value = _validate_final_report(
        final_report, run_id, persisted_report
    )
    observations = [
        validate_console_observations(dict(item), plan=plan_value)
        for item in console_observations
    ]
    return {
        "run_dir": resolved_run,
        "session": session_value,
        "plan": plan_value,
        "ledger": ledger_value,
        "handoffs": handoff_values,
        "triage": triage_value,
        "final_report": report_value,
        "console_observations": observations,
        "evaluated_at": evaluated_at,
    }


def load_finalization_recall(
    run_dir: Path,
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
) -> dict[str, dict[str, Any]]:
    """Load the complete persisted plan-recall chain without substituting recomputation."""

    plan_value = validate_plan(dict(plan), "plan:$")
    session_value = validate_learning_session(
        dict(session), run_id=plan_value["run_id"]
    )
    load_plan_mapper_memory_recall(
        run_dir, plan_value["contract"]["intake"]
    )
    # Lazy import keeps memory primitives independent from orchestration startup.
    from ..orchestration.mapper_execution import require_plan_mapper_execution_authority
    require_plan_mapper_execution_authority(run_dir, plan_value)
    present = {
        name: (run_dir / relative_path).exists()
        or (run_dir / relative_path).is_symlink()
        for name, relative_path in _PLAN_RECALL_PATHS.items()
    }
    if not all(present.values()):
        _reject(
            "LEARNING_FINALIZATION_RECALL_INCOMPLETE",
            "finalization requires the complete persisted plan recall chain",
            str(run_dir / "learning"),
            details={
                "missing": sorted(name for name, exists in present.items() if not exists),
                "present": sorted(name for name, exists in present.items() if exists),
            },
        )

    stored_plan = validate_plan(
        read_canonical_finalization_artifact(run_dir / "plan.json"),
        "canonical-plan:$",
    )
    if canonical_json(stored_plan) != canonical_json(plan_value):
        _reject(
            "LEARNING_FINALIZATION_PLAN_MISMATCH",
            "supplied plan differs from the sealed canonical run plan",
            str(run_dir / "plan.json"),
        )

    query = validate_memory_artifact(
        read_canonical_finalization_artifact(
            run_dir / PLAN_QUERY_RELATIVE_PATH
        ),
        "memory-query",
        intake=plan_value["contract"]["intake"],
        namespace=session_value["namespace"],
    )
    expected_query = build_plan_memory_query(
        plan_value,
        session_value["namespace"],
        as_of=session_value["as_of"],
    )
    if canonical_json(query) != canonical_json(expected_query):
        _reject(
            "LEARNING_FINALIZATION_QUERY_MISMATCH",
            "persisted recall query is not the deterministic query for the sealed plan",
            str(run_dir / PLAN_QUERY_RELATIVE_PATH),
        )

    results = validate_memory_artifact(
        read_canonical_finalization_artifact(
            run_dir / PLAN_RESULTS_RELATIVE_PATH
        ),
        "memory-results",
        query=query,
    )
    selection = validate_memory_artifact(
        read_canonical_finalization_artifact(
            run_dir / MEMORY_SELECTION_RELATIVE_PATH
        ),
        "memory-selection",
        plan=plan_value,
        results=results,
    )
    impact = validate_memory_plan_impact(
        read_canonical_finalization_artifact(
            run_dir / PLAN_IMPACT_RELATIVE_PATH
        ),
        session=session_value,
        plan=plan_value,
        query=query,
        results=results,
        selection=selection,
    )
    expected_impact = build_memory_plan_impact(
        session_value, plan_value, query, results, selection
    )
    if canonical_json(impact) != canonical_json(expected_impact):
        _reject(
            "LEARNING_FINALIZATION_IMPACT_MISMATCH",
            "persisted plan impact is not the deterministic recall projection",
            str(run_dir / PLAN_IMPACT_RELATIVE_PATH),
        )
    return {
        "query": query,
        "results": results,
        "selection": selection,
        "impact": impact,
    }


def load_finalization_delivery(
    run_dir: Path,
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    recall = load_finalization_recall(run_dir, session, plan)
    plan_value = validate_plan(dict(plan), "plan:$")
    index = read_canonical_finalization_artifact(run_dir / "packets" / "index.json")
    packets = {
        "packets": [
            read_canonical_finalization_artifact(
                run_dir / "packets" / entry["assignment_id"] / "packet.json"
            )
            for entry in expect_list(index.get("entries"), "packet-index:$.entries")
        ]
    }
    packet_set = validate_persisted_agent_packets(
        plan_value, index, packets, memory_selection=recall["selection"]
    )
    return recall["selection"], index, packet_set


def _fresh_evidence(
    entry: dict[str, Any], ledger: dict[str, Any], path: str
) -> None:
    attempts = {
        execution["attempt_id"]: execution
        for row in ledger["coverage"]
        if row["case"]["case_id"] == entry["case_id"]
        for execution in row["executions"]
        if execution.get("source_assignment_id", execution["source_agent"])
        == entry["assignment_id"]
    }
    attempt_ids = expect_id_list(entry["attempt_ids"], f"{path}.attempt_ids")
    checkpoint_ids = expect_id_list(
        entry["checkpoint_ids"], f"{path}.checkpoint_ids"
    )
    evidence_ids = expect_id_list(entry["evidence_ids"], f"{path}.evidence_ids")
    if any(values != sorted(values) for values in (attempt_ids, checkpoint_ids, evidence_ids)):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FEEDBACK_ORDER_INVALID",
            "feedback evidence authority must be sorted",
            path=path,
        )
    if set(attempt_ids) - set(attempts):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FEEDBACK_ATTEMPT_INVALID",
            "feedback attempt is outside its packet binding",
            path=f"{path}.attempt_ids",
        )
    selected = [attempts[item] for item in attempt_ids]
    available_checkpoints = {
        result["checkpoint_id"]
        for attempt in selected
        for result in attempt["checkpoint_results"]
    }
    available_evidence = {
        evidence["evidence_id"]
        for attempt in selected
        for evidence in attempt["evidence"]
    }
    if set(checkpoint_ids) - available_checkpoints or set(evidence_ids) - available_evidence:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FEEDBACK_EVIDENCE_INVALID",
            "feedback evidence is outside its cited current-run attempts",
            path=path,
        )


def validate_final_feedback(
    feedback: Mapping[str, Any],
    *,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    selection: dict[str, Any],
    packet_index: dict[str, Any],
    packets: dict[str, Any],
    final_report: dict[str, Any],
    console_authorities: Any = (),
) -> dict[str, Any]:
    value = expect_object(dict(feedback), "memory-feedback:$")
    expect_keys(
        value,
        "memory-feedback:$",
        required={
            "schema_version", "kind", "run_id", "namespace", "plan_digest",
            "selection_digest", "packet_index_digest",
            "validation_receipts_digest", "console_authority_digest",
            "entries", "content_digest",
        },
    )
    if value["schema_version"] != MEMORY_SCHEMA_VERSION or value["kind"] != "memory-feedback":
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FEEDBACK_INVALID",
            "post-finalization requires memory-feedback v3",
            path="memory-feedback:$",
        )
    expected_top = {
        "run_id": plan["run_id"],
        "namespace": selection["namespace"],
        "plan_digest": document_digest(plan),
        "selection_digest": selection["content_digest"],
        "packet_index_digest": packet_index["content_digest"],
        "console_authority_digest": console_authority_digest(console_authorities),
    }
    for field, expected in expected_top.items():
        if canonical_json(value[field]) != canonical_json(expected):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_FEEDBACK_MISMATCH",
                "feedback differs from persisted delivery authority",
                path=f"memory-feedback:$.{field}",
            )
    expect_digest(
        value["validation_receipts_digest"],
        "memory-feedback:$.validation_receipts_digest",
    )
    expected_bindings = {
        (item["assignment_id"], item["case_id"], item["memory_id"]): item
        for item in memory_delivery_bindings(packet_index, packets)
    }
    entries = expect_list(value["entries"], "memory-feedback:$.entries")
    seen: set[tuple[str, str, str]] = set()
    contradicted: set[str] = set()
    for index, raw in enumerate(entries):
        path = f"memory-feedback:$.entries[{index}]"
        entry = expect_object(raw, path)
        expect_keys(
            entry,
            path,
            required={
                "assignment_id", "case_id", "memory_id", "record_digest",
                "packet_digest", "effect_id", "use", "validation", "impact",
                "attempt_ids", "checkpoint_ids", "evidence_ids", "comparison",
            },
        )
        key = (
            expect_stable_id(entry["assignment_id"], f"{path}.assignment_id"),
            expect_stable_id(entry["case_id"], f"{path}.case_id"),
            expect_stable_id(entry["memory_id"], f"{path}.memory_id"),
        )
        delivered = expected_bindings.get(key)
        if delivered is None or key in seen:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_FEEDBACK_BINDING_INVALID",
                "feedback must cover each delivered binding exactly once",
                path=path,
            )
        seen.add(key)
        expect_stable_id(entry["effect_id"], f"{path}.effect_id")
        for field in ("record_digest", "packet_digest", "effect_id"):
            actual = entry[field] if field == "effect_id" else expect_digest(entry[field], f"{path}.{field}")
            if actual != delivered[field]:
                raise HarnessError(
                    EXIT_VALIDATION,
                    "LEARNING_FINALIZATION_FEEDBACK_BINDING_INVALID",
                    "feedback digest differs from delivered packet bytes",
                    path=f"{path}.{field}",
                )
        expect_enum(entry["use"], f"{path}.use", MEMORY_USE_OUTCOMES)
        validation = expect_enum(
            entry["validation"], f"{path}.validation", MEMORY_VALIDATION_OUTCOMES
        )
        expect_enum(entry["impact"], f"{path}.impact", MEMORY_IMPACT_OUTCOMES)
        _fresh_evidence(entry, ledger, path)
        require_derived_feedback_evaluation(
            entry, plan=plan, ledger=ledger, packets=packets,
            console_authorities=console_authorities, path=path,
        )
        if validation in {"confirmed", "contradicted"} and not all(
            entry[field] for field in ("attempt_ids", "checkpoint_ids", "evidence_ids")
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINALIZATION_FEEDBACK_EVIDENCE_INVALID",
                "validated feedback requires fresh attempt, checkpoint, and evidence IDs",
                path=path,
            )
        if validation == "contradicted":
            contradicted.add(entry["memory_id"])
    if seen != set(expected_bindings) or entries != sorted(
        entries,
        key=lambda item: (item["assignment_id"], item["case_id"], item["memory_id"]),
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_FINALIZATION_FEEDBACK_COVERAGE_INVALID",
            "feedback must exactly and deterministically cover delivered bindings",
            path="memory-feedback:$.entries",
        )
    learning = expect_object(final_report.get("learning"), "final-report:$.learning")
    expect_enum(
        learning.get("status"),
        "final-report:$.learning.status",
        {"complete", "partial"},
    )
    delivered = memory_delivery_bindings(packet_index, packets)
    target_agents = project_target_agents(
        packet_index, (row["assignment_id"] for row in delivered)
    )
    required_learning = {
        "selection_digest": selection["content_digest"],
        "packet_index_digest": packet_index["content_digest"],
        "validation_receipts_digest": value["validation_receipts_digest"],
        "feedback_digest": value["content_digest"],
        "namespace": selection["namespace"],
        "contradiction_count": len(contradicted),
        "contradicted_memory_ids": sorted(contradicted),
        "authority": "advisory-only",
        "satisfies_current_run_evidence": False,
        "target_case_ids": sorted({row["case_id"] for row in delivered}),
        "target_agent_ids": sorted({row["agent_id"] for row in target_agents}),
        "target_agents": target_agents,
    }
    for field, expected in required_learning.items():
        if canonical_json(learning.get(field)) != canonical_json(expected):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_FINAL_REPORT_FEEDBACK_MISMATCH",
                "final report learning summary differs from exact feedback",
                path=f"final-report:$.learning.{field}",
            )
    verify_artifact_seal(value, "memory-feedback:$")
    return value


def validate_contradiction_quarantine(
    value: Any,
    *,
    session: Mapping[str, Any] | None = None,
    feedback: Mapping[str, Any] | None = None,
    candidates: Mapping[str, Any] | None = None,
    path: str = "contradiction-quarantine:$",
) -> dict[str, Any]:
    receipt = expect_object(value, path)
    expect_keys(
        receipt,
        path,
        required={
            "schema_version", "kind", "run_id", "session_digest", "namespace",
            "feedback_digest", "evaluated_at", "catalog_before_digest",
            "catalog_after_digest", "generation_before", "generation_after",
            "status", "quarantined", "next_action", "content_digest",
        },
    )
    if receipt["schema_version"] != MEMORY_SCHEMA_VERSION or receipt["kind"] != "memory-contradiction-quarantine":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONTRADICTION_RECEIPT_INVALID",
            "contradiction quarantine receipt version or kind is invalid",
            path=path,
        )
    expect_stable_id(receipt["run_id"], f"{path}.run_id")
    validate_memory_namespace(receipt["namespace"], f"{path}.namespace")
    validate_timestamp(receipt["evaluated_at"], f"{path}.evaluated_at")
    for field in (
        "session_digest", "feedback_digest", "catalog_before_digest",
        "catalog_after_digest",
    ):
        expect_digest(receipt[field], f"{path}.{field}")
    before = expect_int(receipt["generation_before"], f"{path}.generation_before", minimum=0)
    after = expect_int(receipt["generation_after"], f"{path}.generation_after", minimum=0)
    rows = expect_list(receipt["quarantined"], f"{path}.quarantined")
    memory_ids = []
    for index, raw in enumerate(rows):
        item_path = f"{path}.quarantined[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "memory_id", "record_before_digest", "record_after_digest",
                "target_case_ids", "target_assignment_ids", "evidence_ids",
                "review_candidate_ids",
            },
        )
        memory_ids.append(expect_stable_id(item["memory_id"], f"{item_path}.memory_id"))
        for field in ("record_before_digest", "record_after_digest"):
            expect_digest(item[field], f"{item_path}.{field}")
        for field in (
            "target_case_ids", "target_assignment_ids", "evidence_ids",
            "review_candidate_ids",
        ):
            ids = expect_id_list(item[field], f"{item_path}.{field}", nonempty=True)
            if ids != sorted(ids):
                raise HarnessError(
                    EXIT_VALIDATION,
                    "MEMORY_CONTRADICTION_RECEIPT_ORDER_INVALID",
                    "contradiction receipt IDs must be sorted",
                    path=f"{item_path}.{field}",
                )
    if memory_ids != sorted(set(memory_ids)) or after != before + (1 if rows else 0):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONTRADICTION_RECEIPT_STATE_INVALID",
            "contradiction rows and generation transition are inconsistent",
            path=path,
        )
    status = expect_enum(receipt["status"], f"{path}.status", {"complete", "pending"})
    if status != ("pending" if rows else "complete") or receipt["next_action"] != (
        "memory-review" if rows else "memory-promote"
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONTRADICTION_RECEIPT_STATE_INVALID",
            "contradiction receipt status does not match its rows",
            path=path,
        )
    if bool(rows) == (receipt["catalog_before_digest"] == receipt["catalog_after_digest"]):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONTRADICTION_RECEIPT_STATE_INVALID",
            "contradiction receipt catalog digests are inconsistent",
            path=path,
        )
    if session is not None and (
        receipt["run_id"] != session["run_id"]
        or receipt["session_digest"] != session["content_digest"]
        or canonical_json(receipt["namespace"]) != canonical_json(session["namespace"])
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONTRADICTION_RECEIPT_AUTHORITY_MISMATCH",
            "contradiction receipt differs from session authority",
            path=path,
        )
    if feedback is not None and receipt["feedback_digest"] != feedback["content_digest"]:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONTRADICTION_RECEIPT_AUTHORITY_MISMATCH",
            "contradiction receipt differs from feedback authority",
            path=f"{path}.feedback_digest",
        )
    if candidates is not None:
        review_ids = {
            item["candidate_id"]
            for item in candidates["candidates"]
            if item["promotion_eligible"] and item["review_required"]
        }
        if any(
            set(item["review_candidate_ids"]) - review_ids for item in rows
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_CONTRADICTION_RECEIPT_CANDIDATE_MISMATCH",
                "contradiction receipt references absent review candidates",
                path=f"{path}.quarantined",
            )
    verify_artifact_seal(receipt, path)
    return receipt
