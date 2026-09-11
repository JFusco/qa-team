"""Machine-derived validation authority for delivered memory feedback."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    canonical_json,
    document_digest,
    expect_digest,
    expect_enum,
    expect_keys,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from .constants import MEMORY_SCHEMA_VERSION, MEMORY_VALIDATION_OUTCOMES
from .effects import MEMORY_EFFECT_FIELDS, validate_memory_effect
from .records import validate_memory_record
from .security import timestamp_value

__all__ = [
    "derive_feedback_evaluation",
    "require_derived_feedback_evaluation",
    "validate_feedback_comparison",
]

COMPARABILITY_VALUES = {"machine-comparable", "not-machine-comparable"}
COMPARISON_TYPES = {
    "exact-known-console-annotation",
    "exact-finding-occurrence",
    "not-machine-comparable",
    "workflow-checkpoint-status",
}
REVIEW_DISPOSITIONS = {"held", "not-required"}
PRODUCT_CONFORMANCE_VALUES = {"pass", "fail", "not-evaluated"}


def _packet_record(
    packets: Any, assignment_id: str, memory_id: str
) -> dict[str, Any]:
    packet_rows = packets.get("packets") if isinstance(packets, dict) else packets
    matches = [
        record_row["record"]
        for packet in packet_rows
        if packet["assignment_id"] == assignment_id
        for record_row in packet.get("memory", {}).get("records", [])
        if record_row["memory_id"] == memory_id
    ]
    if len(matches) != 1:
        fail(
            "feedback comparison requires one exact physically delivered record",
            "memory-feedback-comparison.record",
        )
    return validate_memory_record(matches[0], "memory-feedback-comparison.record")


def _packet_binding(
    packets: Any, assignment_id: str, case_id: str, memory_id: str
) -> dict[str, Any]:
    packet_rows = packets.get("packets") if isinstance(packets, dict) else packets
    matches = [
        binding
        for packet in packet_rows
        if packet["assignment_id"] == assignment_id
        for binding in packet.get("memory", {}).get("bindings", [])
        if binding["case_id"] == case_id and binding["memory_id"] == memory_id
    ]
    if len(matches) != 1:
        fail(
            "feedback comparison requires one exact delivered memory effect",
            "memory-feedback-comparison.effect",
        )
    return validate_memory_effect(
        {field: matches[0][field] for field in MEMORY_EFFECT_FIELDS},
        "memory-feedback-comparison.effect",
    )


def _record_payload(record: Mapping[str, Any]) -> dict[str, Any]:
    if "aggregate_payload" in record:
        return record["aggregate_payload"]
    return max(
        record["observations"],
        key=lambda item: (timestamp_value(item["observed_at"]), item["observation_id"]),
    )["payload"]


def _binding_attempts(
    ledger: Mapping[str, Any], assignment_id: str, case_id: str
) -> list[dict[str, Any]]:
    return sorted(
        (
            execution
            for row in ledger["coverage"]
            if row["case"]["case_id"] == case_id
            for execution in row["executions"]
            if execution.get("source_assignment_id", execution["source_agent"])
            == assignment_id
        ),
        key=lambda item: item["attempt_id"],
    )


def _comparison(
    *,
    assignment_id: str,
    case_id: str,
    record: Mapping[str, Any],
    comparison_type: str,
    comparability: str,
    derived_validation: str,
    reason_code: str,
    review_disposition: str,
    assertion: Any,
    result: Any,
    product_conformance: str = "not-evaluated",
) -> dict[str, Any]:
    return seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-feedback-comparison",
            "assignment_id": assignment_id,
            "case_id": case_id,
            "memory_id": record["memory_id"],
            "record_digest": record["content_digest"],
            "memory_kind": record["memory_kind"],
            "comparison_type": comparison_type,
            "comparability": comparability,
            "derived_validation": derived_validation,
            "product_conformance": product_conformance,
            "reason_code": reason_code,
            "review_disposition": review_disposition,
            "assertion_digest": document_digest(assertion),
            "result_digest": document_digest(result),
        }
    )


def _evidence_by_id(attempts: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {
        evidence["evidence_id"]: evidence
        for attempt in attempts
        for evidence in attempt["evidence"]
    }


def _execution_result_authority(
    ledger: Mapping[str, Any],
    attempt: Mapping[str, Any],
    checkpoint_id: str,
) -> dict[str, Any]:
    """Project exact compiled action/result proof for one ledger checkpoint."""

    sources = [
        source
        for source in ledger.get("sources", [])
        if source["agent_id"] == attempt["source_agent"]
        and source["assignment_id"]
        == attempt.get("source_assignment_id", attempt["source_agent"])
        and source["attempt_lineage_id"]
        == attempt.get("source_attempt_lineage_id")
    ]
    if len(sources) != 1 or "execution_proof" not in sources[0]:
        fail(
            "feedback requires one exact browser execution proof",
            "memory-feedback-comparison.execution_proof",
        )
    proof = sources[0]["execution_proof"]
    rows = [
        row
        for row in proof["action_results"]
        if row["case_id"] == attempt["case_id"]
        and row["checkpoint_id"] == checkpoint_id
    ]
    if not rows:
        fail(
            "feedback checkpoint has no browser execution proof",
            "memory-feedback-comparison.execution_proof",
        )
    return {
        "execution_proof_digest": proof["content_digest"],
        "execution_action_ids": [row["action_id"] for row in rows],
        "execution_action_digests": [row["action_digest"] for row in rows],
        "browser_result_ids": [row["result_id"] for row in rows],
        "browser_result_digests": [row["result_digest"] for row in rows],
    }


def _binding_action_results(
    ledger: Mapping[str, Any], attempts: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for attempt in attempts:
        sources = [
            source
            for source in ledger.get("sources", [])
            if source["agent_id"] == attempt["source_agent"]
            and source["assignment_id"]
            == attempt.get("source_assignment_id", attempt["source_agent"])
            and source["attempt_lineage_id"]
            == attempt.get("source_attempt_lineage_id")
        ]
        if len(sources) != 1 or "execution_proof" not in sources[0]:
            fail(
                "feedback requires one exact browser execution proof",
                "memory-feedback-comparison.execution_proof",
            )
        rows.extend(
            {
                "attempt_id": attempt["attempt_id"],
                **row,
                "execution_proof_digest": sources[0]["execution_proof"][
                    "content_digest"
                ],
            }
            for row in sources[0]["execution_proof"]["action_results"]
            if row["case_id"] == attempt["case_id"]
        )
    return sorted(rows, key=lambda item: (item["attempt_id"], item["action_id"]))


def _known_console_evaluation(
    plan: Mapping[str, Any],
    record: Mapping[str, Any],
    assignment_id: str,
    case_id: str,
    ledger: Mapping[str, Any],
    attempts: list[dict[str, Any]],
    console_authorities: Any,
) -> dict[str, Any] | None:
    if record["memory_kind"] != "known-console-noise":
        return None
    from ..planning.execution import build_assignment_execution_queue

    assignment = next(
        item for item in plan["agent_assignments"]
        if item["agent_id"] == assignment_id
    )
    queue = build_assignment_execution_queue(
        plan, assignment_id, assignment["case_ids"]
    )
    attempts_by_id = {item["attempt_id"]: item for item in attempts}
    action_results = {
        (row["attempt_id"], row["action_id"], row["checkpoint_id"]): row
        for row in _binding_action_results(ledger, attempts)
    }
    matches: list[dict[str, Any]] = []
    for source, artifact in console_authorities or []:
        source_digest = source.get("content_digest")
        annotation_digest = artifact.get("content_digest")
        for annotation in artifact.get("annotations", []):
            if (
                annotation.get("status") != "known-console-noise"
                or annotation.get("memory_id") != record["memory_id"]
                or annotation.get("memory_record_digest")
                != record["content_digest"]
                or annotation.get("case_id") != case_id
                or annotation.get("attempt_id") not in attempts_by_id
            ):
                continue
            attempt = attempts_by_id[annotation["attempt_id"]]
            checkpoint = next(
                (
                    item
                    for item in attempt["checkpoint_results"]
                    if item["checkpoint_id"] == annotation["checkpoint_id"]
                    and set(annotation["evidence_ids"]).issubset(
                        item["evidence_ids"]
                    )
                ),
                None,
            )
            compiled_actions = [
                action
                for action in queue["actions"]
                if action["case_id"] == case_id
                and action["checkpoint_id"] == annotation["checkpoint_id"]
                and annotation["action_id"]
                in {action["action_id"], action.get("workflow_step_id")}
            ]
            if len(compiled_actions) != 1:
                fail(
                    "known-console annotation does not resolve to one compiled action",
                    "memory-feedback-comparison.console",
                )
            action_result = action_results.get(
                (
                    annotation["attempt_id"],
                    compiled_actions[0]["action_id"],
                    annotation["checkpoint_id"],
                )
            )
            action_proved = action_result is not None and set(
                annotation["evidence_ids"]
            ).issubset(action_result["evidence_ids"])
            matches.append(
                {
                    "annotation_id": annotation["annotation_id"],
                    "observation_id": annotation["observation_id"],
                    "attempt_id": annotation["attempt_id"],
                    "action_id": annotation["action_id"],
                    "compiled_action_id": compiled_actions[0]["action_id"],
                    "checkpoint_id": annotation["checkpoint_id"],
                    "evidence_ids": annotation["evidence_ids"],
                    "source_observations_digest": source_digest,
                    "annotations_digest": annotation_digest,
                    "checkpoint_present": checkpoint is not None,
                    "action_proved": action_proved,
                    "execution_proof_digest": (
                        None
                        if action_result is None
                        else action_result["execution_proof_digest"]
                    ),
                    "browser_result_id": (
                        None if action_result is None else action_result["result_id"]
                    ),
                    "browser_result_digest": (
                        None
                        if action_result is None
                        else action_result["result_digest"]
                    ),
                }
            )
    if not matches:
        return None
    if not all(
        item["checkpoint_present"] and item["action_proved"] for item in matches
    ):
        fail(
            "known-console feedback is outside its receipt-bound action proof",
            "memory-feedback-comparison.console",
        )
    clean = [
        {
            key: value
            for key, value in row.items()
            if key not in {"checkpoint_present", "action_proved"}
        }
        for row in sorted(matches, key=lambda item: item["annotation_id"])
    ]
    attempt_ids = sorted({item["attempt_id"] for item in clean})
    checkpoint_ids = sorted({item["checkpoint_id"] for item in clean})
    evidence_ids = sorted(
        {item for row in clean for item in row["evidence_ids"]}
    )
    return {
        "use": "applied",
        "impact": "annotation-only",
        "validation": "confirmed",
        "attempt_ids": attempt_ids,
        "checkpoint_ids": checkpoint_ids,
        "evidence_ids": evidence_ids,
        "comparison": _comparison(
            assignment_id=assignment_id,
            case_id=case_id,
            record=record,
            comparison_type="exact-known-console-annotation",
            comparability="machine-comparable",
            derived_validation="confirmed",
            reason_code="exact-known-console-annotation",
            review_disposition="not-required",
            assertion=_record_payload(record),
            result=clean,
        ),
    }


def _workflow_evaluation(
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    record: Mapping[str, Any],
    assignment_id: str,
    case_id: str,
) -> dict[str, Any]:
    cases = [item for item in plan["coverage"] if item["case_id"] == case_id]
    if len(cases) != 1:
        fail("feedback comparison case is not uniquely planned", "memory-feedback.case_id")
    case = cases[0]
    workflows = [
        item for item in plan["workflows"] if item["workflow_id"] == case["workflow_id"]
    ]
    if len(workflows) != 1:
        fail(
            "feedback comparison workflow is not uniquely planned",
            "memory-feedback.case_id",
        )
    planned_workflow = workflows[0]
    assertion = {
        "workflow": _record_payload(record)["workflow"],
        "case_checkpoints": case["checkpoints"],
    }
    attempts = _binding_attempts(ledger, assignment_id, case_id)
    exact_assertion = canonical_json(assertion["workflow"]) == canonical_json(
        planned_workflow
    )
    result_rows = [
        {
            "attempt_id": attempt["attempt_id"],
            "checkpoint_id": result["checkpoint_id"],
            "status": result["status"],
            "evidence_ids": result["evidence_ids"],
            **_execution_result_authority(
                ledger, attempt, result["checkpoint_id"]
            ),
        }
        for attempt in attempts
        for result in attempt["checkpoint_results"]
    ]
    result = {
        "checkpoint_results": result_rows,
        "evidence": [
            _evidence_by_id(attempts)[evidence_id]
            for evidence_id in sorted(
                {
                    evidence_id
                    for row in result_rows
                    for evidence_id in row["evidence_ids"]
                }
            )
        ],
    }
    expected_checkpoints = {item["checkpoint_id"] for item in case["checkpoints"]}
    observed_checkpoints = {row["checkpoint_id"] for row in result_rows}
    product_conformance = (
        "fail"
        if any(row["status"] == "fail" for row in result_rows)
        else "pass"
        if result_rows
        and observed_checkpoints == expected_checkpoints
        and all(row["status"] == "pass" for row in result_rows)
        else "not-evaluated"
    )
    if not exact_assertion:
        derived, reason, comparability = (
            "not-evaluated",
            "workflow-assertion-mismatch",
            "not-machine-comparable",
        )
    elif product_conformance == "fail":
        derived, reason, comparability = (
            "not-evaluated",
            "product-checkpoint-failed-memory-validity-unresolved",
            "machine-comparable",
        )
    elif product_conformance == "pass":
        derived, reason, comparability = (
            "confirmed",
            "workflow-checkpoints-passed",
            "machine-comparable",
        )
    else:
        derived, reason, comparability = (
            "not-evaluated",
            "workflow-results-incomplete",
            "machine-comparable",
        )
    # A product failure does not disprove its requirement-backed procedure.
    # Keep the failure evidence without quarantining a valid test workflow.
    proved = derived in {"confirmed", "contradicted"} or product_conformance == "fail"
    return {
        "validation": derived,
        "attempt_ids": [item["attempt_id"] for item in attempts] if proved else [],
        "checkpoint_ids": sorted({item["checkpoint_id"] for item in result_rows})
        if proved
        else [],
        "evidence_ids": sorted(
            {item for row in result_rows for item in row["evidence_ids"]}
        )
        if proved
        else [],
        "comparison": _comparison(
            assignment_id=assignment_id,
            case_id=case_id,
            record=record,
            comparison_type="workflow-checkpoint-status",
            comparability=comparability,
            derived_validation=derived,
            reason_code=reason,
            product_conformance=product_conformance,
            review_disposition="not-required" if proved else "held",
            assertion=assertion,
            result=result,
        ),
    }


def _finding_evaluation(
    ledger: Mapping[str, Any],
    record: Mapping[str, Any],
    assignment_id: str,
    case_id: str,
) -> dict[str, Any]:
    payload = _record_payload(record)
    attempts = _binding_attempts(ledger, assignment_id, case_id)
    attempts_by_id = {item["attempt_id"]: item for item in attempts}
    exact = [
        item
        for item in ledger["findings"]
        if item["finding_key"] == payload["finding_key"] and case_id in item["case_ids"]
    ]
    observed_attempt_ids = sorted(
        set(exact[0]["occurrence"]["observed_attempt_ids"]) & set(attempts_by_id)
    ) if len(exact) == 1 else []
    finding_evidence_ids = {
        item["evidence_id"] for item in exact[0]["evidence"]
    } if len(exact) == 1 else set()
    failed_rows = [
        {
            "attempt_id": attempt_id,
            "checkpoint_id": result["checkpoint_id"],
            "status": result["status"],
            "evidence_ids": sorted(set(result["evidence_ids"]) & finding_evidence_ids),
            **_execution_result_authority(
                ledger, attempts_by_id[attempt_id], result["checkpoint_id"]
            ),
        }
        for attempt_id in observed_attempt_ids
        for result in attempts_by_id[attempt_id]["checkpoint_results"]
        if result["status"] == "fail"
        and set(result["evidence_ids"]) & finding_evidence_ids
    ]
    evidence_ids = sorted(
        {item for row in failed_rows for item in row["evidence_ids"]}
    )
    proved = bool(observed_attempt_ids and failed_rows and evidence_ids)
    derived = "confirmed" if proved else "not-evaluated"
    reason = (
        "exact-finding-observed"
        if proved
        else "finding-proof-incomplete"
        if exact
        else "finding-absence-not-proof"
    )
    result = {
        "finding": exact[0] if len(exact) == 1 else None,
        "failed_checkpoint_results": failed_rows,
        "evidence": [
            _evidence_by_id(attempts)[evidence_id] for evidence_id in evidence_ids
        ],
    }
    return {
        "validation": derived,
        "attempt_ids": observed_attempt_ids if proved else [],
        "checkpoint_ids": sorted({item["checkpoint_id"] for item in failed_rows})
        if proved
        else [],
        "evidence_ids": evidence_ids if proved else [],
        "comparison": _comparison(
            assignment_id=assignment_id,
            case_id=case_id,
            record=record,
            comparison_type="exact-finding-occurrence",
            comparability="machine-comparable",
            derived_validation=derived,
            reason_code=reason,
            review_disposition="not-required" if proved else "held",
            assertion={
                "finding_key": payload["finding_key"],
                "identity": payload["identity"],
            },
            result=result,
        ),
    }


def _unevaluated(
    record: Mapping[str, Any], assignment_id: str, case_id: str, reason: str,
    *, review_disposition: str,
) -> dict[str, Any]:
    return {
        "validation": "not-evaluated",
        "attempt_ids": [],
        "checkpoint_ids": [],
        "evidence_ids": [],
        "comparison": _comparison(
            assignment_id=assignment_id,
            case_id=case_id,
            record=record,
            comparison_type="not-machine-comparable",
            comparability="not-machine-comparable",
            derived_validation="not-evaluated",
            reason_code=reason,
            review_disposition=review_disposition,
            assertion=_record_payload(record),
            result=[],
        ),
    }


def derive_feedback_evaluation(
    *,
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    packets: Any,
    assignment_id: str,
    case_id: str,
    memory_id: str,
    console_authorities: Any = (),
) -> dict[str, Any]:
    """Derive use, impact, validation, and proof from typed run authority."""

    record = _packet_record(packets, assignment_id, memory_id)
    effect = _packet_binding(packets, assignment_id, case_id, memory_id)
    attempts = _binding_attempts(ledger, assignment_id, case_id)
    console = _known_console_evaluation(
        plan,
        record,
        assignment_id,
        case_id,
        ledger,
        attempts,
        console_authorities,
    )
    if console is not None:
        return console
    action_results = _binding_action_results(ledger, attempts) if attempts else []
    executed_action_ids = {row["action_id"] for row in action_results}
    if not action_results:
        return {
            "use": "not-exercised",
            "impact": "none",
            **_unevaluated(
                record,
                assignment_id,
                case_id,
                "memory-not-exercised",
                review_disposition="not-required",
            ),
        }
    exact_effect_executed = (
        effect["effect_kind"] == "exact-workflow"
        and set(effect["target_action_ids"]).issubset(executed_action_ids)
    )
    # Executing a matching plan proves exercise, not a change caused by memory.
    use = "exercised" if exact_effect_executed else "delivered"
    impact = "none"
    if record["memory_kind"] == "workflow":
        evaluation = _workflow_evaluation(
            plan, ledger, record, assignment_id, case_id
        )
    elif record["memory_kind"] == "finding-history":
        evaluation = _finding_evaluation(
            ledger, record, assignment_id, case_id
        )
    else:
        evaluation = _unevaluated(
            record,
            assignment_id,
            case_id,
            f"{record['memory_kind']}-requires-lead-review",
            review_disposition="held",
        )
    return {"use": use, "impact": impact, **evaluation}


def validate_feedback_comparison(
    value: Any, path: str = "memory-feedback-comparison:$"
) -> dict[str, Any]:
    comparison = expect_object(value, path)
    expect_keys(
        comparison,
        path,
        required={
            "schema_version", "kind", "assignment_id", "case_id", "memory_id",
            "record_digest", "memory_kind", "comparison_type", "comparability",
            "derived_validation", "reason_code", "review_disposition",
            "assertion_digest", "result_digest", "content_digest",
        },
        optional={"product_conformance"},
    )
    if (
        comparison["schema_version"] != MEMORY_SCHEMA_VERSION
        or comparison["kind"] != "memory-feedback-comparison"
    ):
        fail("expected a v3 memory feedback comparison", path)
    for field in ("assignment_id", "case_id", "memory_id", "memory_kind", "reason_code"):
        expect_stable_id(comparison[field], f"{path}.{field}")
    for field in ("record_digest", "assertion_digest", "result_digest", "content_digest"):
        expect_digest(comparison[field], f"{path}.{field}")
    expect_enum(comparison["comparison_type"], f"{path}.comparison_type", COMPARISON_TYPES)
    comparability = expect_enum(
        comparison["comparability"], f"{path}.comparability", COMPARABILITY_VALUES
    )
    validation = expect_enum(
        comparison["derived_validation"],
        f"{path}.derived_validation",
        MEMORY_VALIDATION_OUTCOMES,
    )
    review = expect_enum(
        comparison["review_disposition"],
        f"{path}.review_disposition",
        REVIEW_DISPOSITIONS,
    )
    if "product_conformance" in comparison:
        expect_enum(
            comparison["product_conformance"], f"{path}.product_conformance",
            PRODUCT_CONFORMANCE_VALUES,
        )
    if comparability == "not-machine-comparable" and validation != "not-evaluated":
        fail("non-machine-comparable feedback cannot validate memory", path)
    if validation in {"confirmed", "contradicted"} and review != "not-required":
        fail("machine-derived validation cannot also be held", path)
    verify_artifact_seal(comparison, path)
    return comparison


def require_derived_feedback_evaluation(
    entry: Mapping[str, Any],
    *,
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    packets: Any,
    console_authorities: Any = (),
    path: str,
) -> dict[str, Any]:
    """Reject any authored outcome or witness that differs from the reducer."""

    expected = derive_feedback_evaluation(
        plan=plan,
        ledger=ledger,
        packets=packets,
        assignment_id=entry["assignment_id"],
        case_id=entry["case_id"],
        memory_id=entry["memory_id"],
        console_authorities=console_authorities,
    )
    comparison = validate_feedback_comparison(
        entry["comparison"], f"{path}.comparison"
    )
    for field, actual in (
        ("use", entry["use"]),
        ("impact", entry["impact"]),
        ("validation", entry["validation"]),
        ("attempt_ids", entry["attempt_ids"]),
        ("checkpoint_ids", entry["checkpoint_ids"]),
        ("evidence_ids", entry["evidence_ids"]),
        ("comparison", comparison),
    ):
        if canonical_json(actual) != canonical_json(expected[field]):
            fail(
                "memory feedback must match the machine-derived comparison",
                f"{path}.{field}",
            )
    return expected
