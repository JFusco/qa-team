"""Receipt-bound, deterministic peer learning between planned QA waves."""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from ..core import (
    canonical_json,
    digest,
    document_digest,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    finding_key,
    seal_artifact,
    verify_artifact_seal,
)
from ..execution.handoff_receipts import (
    validate_handoff_validation_receipt,
)
from ..orchestration.contract import validate_orchestration_state
from ..planning.plan import knowledge_assignment_waves, validate_plan
from .configuration import validate_learning_session
from .constants import MEMORY_SCHEMA_VERSION, SPECIALIST_PACKET_MAX_BYTES
from .security import (
    reject_forbidden_memory_data,
    timestamp_value,
    validate_memory_namespace,
    validate_timestamp,
)
from .peer_classification import (
    prepare_peer_classification_authority,
    reduce_classified_observation_events,
    validate_peer_classification_projection,
)
from .peer_predecessors import (
    predecessor_authority_row,
    validate_predecessor_authority,
)

PEER_INSIGHT_KINDS = {
    "validated-finding",
    "blocker",
    "unexplained-console",
    "unexplained-network",
    "contradiction",
    "checkpoint-gap",
}

__all__ = [
    "PEER_INSIGHT_KINDS",
    "build_peer_insights",
    "validate_peer_insights",
]


def _active_session(
    value: Mapping[str, Any], run_id: str, path: str
) -> dict[str, Any]:
    session = validate_learning_session(dict(value), run_id=run_id, path=path)
    if session["effective_mode"] == "off" and session.get("reason") not in {
        "effective-mode-off",
        "memory-not-configured",
    }:
        fail(
            "peer learning requires a sealed run learning session",
            path,
        )
    return session


def _handoff_items(
    value: Mapping[str, dict[str, Any]]
    | Iterable[tuple[str, dict[str, Any]]],
) -> list[tuple[str, dict[str, Any]]]:
    if isinstance(value, Mapping):
        return [(str(name), handoff) for name, handoff in value.items()]
    try:
        items = list(value)
    except TypeError:
        fail("handoffs must be a mapping or filename/handoff pairs", "handoffs")
    normalized: list[tuple[str, dict[str, Any]]] = []
    for index, item in enumerate(items):
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            fail("handoffs must contain filename/handoff pairs", f"handoffs[{index}]")
        name, handoff = item
        if not isinstance(name, str):
            fail("handoff filename must be a string", f"handoffs[{index}][0]")
        normalized.append((name, expect_object(handoff, f"handoffs[{index}][1]")))
    return normalized


def _declared_handoff_assignment_id(
    handoff: dict[str, Any], path: str
) -> str:
    source = expect_object(handoff.get("source"), f"{path}.source")
    source_id = expect_stable_id(source.get("agent_id"), f"{path}.source.agent_id")
    authority = handoff.get("execution_authority")
    if authority is None:
        return source_id
    takeover = expect_object(authority, f"{path}.execution_authority")
    return expect_stable_id(
        takeover.get("assignment_id"), f"{path}.execution_authority.assignment_id"
    )


def _started_assignments(
    state: Mapping[str, Any] | None,
    plan: dict[str, Any],
    explicit: Iterable[str],
) -> tuple[dict[str, Any] | None, set[str]]:
    planned_ids = {item["agent_id"] for item in plan["agent_assignments"]}
    started = {
        expect_stable_id(item, f"started_assignment_ids[{index}]")
        for index, item in enumerate(explicit)
    }
    unknown = sorted(started - planned_ids)
    if unknown:
        fail(
            "started assignment set references an unknown assignment",
            "started_assignment_ids",
            details=unknown,
        )
    if state is None:
        return None, started
    validated = validate_orchestration_state(
        dict(state),
        "orchestration-state:$",
        expected_plan_digest=document_digest(plan),
        expected_plan=plan,
    )
    started.update(
        item["assignment_id"] for item in validated["attempt_lineages"]
    )
    return validated, started


def _checkpoint_action(
    coverage_by_id: Mapping[str, dict[str, Any]],
    case_id: str,
    checkpoint_id: str,
) -> str:
    checkpoint = next(
        (
            item
            for item in coverage_by_id[case_id]["checkpoints"]
            if item["checkpoint_id"] == checkpoint_id
        ),
        None,
    )
    if checkpoint is None:
        fail(
            "peer source checkpoint does not belong to its case",
            "handoff.executions.checkpoint_results.checkpoint_id",
        )
    return checkpoint["workflow_step_id"]


def _event(
    *,
    kind: str,
    source_event_id: str,
    source_case_ids: list[str],
    scope_ids: list[str],
    action_ids: list[str],
    checkpoint_ids: list[str],
    evidence_ids: list[str],
    source_attempt_ids: list[str],
    finding_key_value: str | None,
    source_value: Any,
    observed_at: str,
) -> dict[str, Any]:
    return {
        "signal_kind": kind,
        "source_event_id": source_event_id,
        "source_case_ids": sorted(set(source_case_ids)),
        "scope_ids": sorted(set(scope_ids)),
        "action_ids": sorted(set(action_ids)),
        "checkpoint_ids": sorted(set(checkpoint_ids)),
        "evidence_ids": sorted(set(evidence_ids)),
        "source_attempt_ids": sorted(set(source_attempt_ids)),
        "finding_key": finding_key_value,
        "source_event_digest": document_digest(source_value),
        "_observed_at": observed_at,
    }


def _source_events(
    handoff: dict[str, Any],
    coverage_by_id: Mapping[str, dict[str, Any]],
    classification_authority: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Reduce a validated handoff to machine fields; prose never crosses waves."""

    executions_by_id = {
        item["attempt_id"]: item for item in handoff["executions"]
    }
    events: list[dict[str, Any]] = []
    for finding in handoff["findings"]:
        observed = [
            executions_by_id[attempt_id]
            for attempt_id in finding["observed_attempt_ids"]
        ]
        events.append(
            _event(
                kind="validated-finding",
                source_event_id=finding["candidate_id"],
                source_case_ids=finding["case_ids"],
                scope_ids=[finding["identity"]["scope_id"]],
                action_ids=[finding["identity"]["action_id"]],
                checkpoint_ids=sorted(
                    {
                        result["checkpoint_id"]
                        for execution in observed
                        for result in execution["checkpoint_results"]
                        if result["status"] in {"fail", "needs-product-decision"}
                        and _checkpoint_action(
                            coverage_by_id,
                            execution["case_id"],
                            result["checkpoint_id"],
                        )
                        == finding["identity"]["action_id"]
                    }
                ),
                evidence_ids=finding["evidence_ids"],
                source_attempt_ids=finding["attempt_ids"],
                finding_key_value=finding_key(finding["identity"]),
                source_value=finding,
                observed_at=max(
                    (item["observed_at"] for item in observed),
                    key=timestamp_value,
                ),
            )
        )

    for execution in handoff["executions"]:
        case_id = execution["case_id"]
        case = coverage_by_id[case_id]
        evidence_ids = [item["evidence_id"] for item in execution["evidence"]]
        if execution["status"] == "blocked":
            events.append(
                _event(
                    kind="blocker",
                    source_event_id=digest(
                        "qapi-event",
                        {
                            "kind": "blocker",
                            "attempt_id": execution["attempt_id"],
                        },
                    ),
                    source_case_ids=[case_id],
                    scope_ids=[case["scope_id"]],
                    action_ids=[],
                    checkpoint_ids=[],
                    evidence_ids=evidence_ids,
                    source_attempt_ids=[execution["attempt_id"]],
                    finding_key_value=None,
                    source_value=execution,
                    observed_at=execution["observed_at"],
                )
            )
        for result in execution["checkpoint_results"]:
            status = result["status"]
            if status in {"blocked", "not-run"}:
                events.append(
                    _event(
                        kind="checkpoint-gap",
                        source_event_id=digest(
                            "qapi-event",
                            {
                                "kind": "checkpoint-gap",
                                "attempt_id": execution["attempt_id"],
                                "checkpoint_id": result["checkpoint_id"],
                            },
                        ),
                        source_case_ids=[case_id],
                        scope_ids=[case["scope_id"]],
                        action_ids=[
                            _checkpoint_action(
                                coverage_by_id, case_id, result["checkpoint_id"]
                            )
                        ],
                        checkpoint_ids=[result["checkpoint_id"]],
                        evidence_ids=result["evidence_ids"],
                        source_attempt_ids=[execution["attempt_id"]],
                        finding_key_value=None,
                        source_value={
                            "execution_digest": document_digest(execution),
                            "checkpoint_result": result,
                        },
                        observed_at=execution["observed_at"],
                    )
                )
            if status in {"fail", "needs-product-decision"}:
                events.append(
                    _event(
                        kind="contradiction",
                        source_event_id=digest(
                            "qapi-event",
                            {
                                "kind": "contradiction",
                                "attempt_id": execution["attempt_id"],
                                "checkpoint_id": result["checkpoint_id"],
                            },
                        ),
                        source_case_ids=[case_id],
                        scope_ids=[case["scope_id"]],
                        action_ids=[
                            _checkpoint_action(
                                coverage_by_id, case_id, result["checkpoint_id"]
                            )
                        ],
                        checkpoint_ids=[result["checkpoint_id"]],
                        evidence_ids=result["evidence_ids"],
                        source_attempt_ids=[execution["attempt_id"]],
                        finding_key_value=None,
                        source_value={
                            "execution_digest": document_digest(execution),
                            "checkpoint_result": result,
                        },
                        observed_at=execution["observed_at"],
                    )
                )

    events.extend(
        reduce_classified_observation_events(
            handoff, coverage_by_id, classification_authority
        )
    )

    return sorted(
        events,
        key=lambda item: (
            item["signal_kind"],
            item["source_event_id"],
            item["source_event_digest"],
        ),
    )


def _validate_insight_shape(value: Any, path: str) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(
        item,
        path,
        required={
            "insight_id",
            "signal_kind",
            "source_event_id",
            "source_assignment_id",
            "source_wave",
            "target_assignment_id",
            "target_wave",
            "source_case_ids",
            "target_case_ids",
            "scope_ids",
            "action_ids",
            "checkpoint_ids",
            "evidence_ids",
            "source_attempt_ids",
            "finding_key",
            "source_packet_digest",
            "source_handoff_digest",
            "validation_receipt_digest",
            "source_event_digest",
        },
    )
    expect_stable_id(item["insight_id"], f"{path}.insight_id")
    expect_enum(item["signal_kind"], f"{path}.signal_kind", PEER_INSIGHT_KINDS)
    for field in (
        "source_event_id",
        "source_assignment_id",
        "target_assignment_id",
    ):
        expect_stable_id(item[field], f"{path}.{field}")
    for field in (
        "source_case_ids",
        "target_case_ids",
        "scope_ids",
        "action_ids",
        "checkpoint_ids",
        "evidence_ids",
        "source_attempt_ids",
    ):
        values = expect_id_list(item[field], f"{path}.{field}")
        if values != sorted(set(values)):
            fail("peer insight IDs must be unique and sorted", f"{path}.{field}")
    if item["finding_key"] is not None:
        expect_stable_id(item["finding_key"], f"{path}.finding_key")
    if not isinstance(item["source_wave"], int) or item["source_wave"] < 0:
        fail("source_wave must be a non-negative integer", f"{path}.source_wave")
    if not isinstance(item["target_wave"], int) or item["target_wave"] < 1:
        fail("target_wave must be a positive integer", f"{path}.target_wave")
    if item["source_wave"] >= item["target_wave"]:
        fail("peer insight source must precede its target wave", path)
    for field in (
        "source_packet_digest",
        "source_handoff_digest",
        "validation_receipt_digest",
        "source_event_digest",
    ):
        expect_digest(item[field], f"{path}.{field}")
    return item


def _derive_peer_insights(
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    target_assignment_id: str,
    handoffs: Mapping[str, dict[str, Any]]
    | Iterable[tuple[str, dict[str, Any]]],
    validation_receipts: Mapping[str, dict[str, Any]],
    *,
    evaluated_at: str,
    orchestration_state: Mapping[str, Any] | None,
    started_assignment_ids: Iterable[str],
    allow_started_target: bool,
    memory_selection: Mapping[str, Any] | None,
    console_authorities: Iterable[
        tuple[Mapping[str, Any], Mapping[str, Any]]
    ],
    runtime_observations: Mapping[str, Any] | None,
    observation_triage: Mapping[str, Any] | None,
) -> dict[str, Any]:
    validated_plan = validate_plan(dict(plan), "plan:$")
    session = _active_session(learning_session, validated_plan["run_id"], "learning-session:$")
    target_id = expect_stable_id(target_assignment_id, "target_assignment_id")
    assignments = {
        item["agent_id"]: item for item in validated_plan["agent_assignments"]
    }
    target = assignments.get(target_id)
    if target is None:
        fail("peer target is not a planned assignment", "target_assignment_id")
    waves = knowledge_assignment_waves(validated_plan, "plan:$")
    dependencies = target["knowledge_depends_on_assignment_ids"]
    if not dependencies:
        fail(
            "peer target must explicitly depend on predecessor knowledge",
            "target_assignment_id",
        )
    validated_state, started = _started_assignments(
        orchestration_state, validated_plan, started_assignment_ids
    )
    if target_id in started and not allow_started_target:
        fail(
            "peer insights cannot be delivered to a started assignment",
            "target_assignment_id",
        )

    items = _handoff_items(handoffs)
    by_assignment: dict[str, tuple[str, dict[str, Any]]] = {}
    for name, handoff in items:
        assignment_id = _declared_handoff_assignment_id(handoff, f"{name}:$")
        if assignment_id in by_assignment:
            fail("duplicate predecessor handoff", "handoffs", details=assignment_id)
        by_assignment[assignment_id] = (name, handoff)
    if set(by_assignment) != set(dependencies):
        fail(
            "peer delivery requires exactly the target's direct predecessor handoffs",
            "handoffs",
            details={
                "missing": sorted(set(dependencies) - set(by_assignment)),
                "unexpected": sorted(set(by_assignment) - set(dependencies)),
            },
        )

    expected_lineages = {
        expect_stable_id(
            handoff.get("attempt_lineage_id"), f"{name}:$.attempt_lineage_id"
        )
        for name, handoff in by_assignment.values()
    }
    receipts = expect_object(dict(validation_receipts), "validation_receipts")
    if set(receipts) != expected_lineages:
        fail(
            "peer delivery requires exactly one receipt per predecessor handoff",
            "validation_receipts",
            details={
                "missing": sorted(expected_lineages - set(validation_receipts)),
                "unexpected": sorted(set(receipts) - expected_lineages),
            },
        )

    coverage_by_id = {
        item["case_id"]: item for item in validated_plan["coverage"]
    }
    classification_authority = prepare_peer_classification_authority(
        validated_plan,
        session,
        memory_selection,
        console_authorities,
        runtime_observations,
        observation_triage,
    )
    target_case_ids = sorted(target["case_ids"])
    target_scopes = {
        coverage_by_id[case_id]["scope_id"] for case_id in target_case_ids
    }
    insights: list[dict[str, Any]] = []
    predecessor_authority: list[dict[str, Any]] = []
    for source_id in sorted(dependencies):
        if waves[source_id] >= waves[target_id]:
            fail("peer source must be in an earlier knowledge wave", "plan:$")
        name, handoff = by_assignment[source_id]
        receipt = receipts.get(handoff["attempt_lineage_id"])
        validated_receipt = validate_handoff_validation_receipt(
            receipt,
            validated_plan,
            handoff,
            f"receipt:{handoff['attempt_lineage_id']}:$",
            orchestration_state=validated_state,
        )
        if validated_receipt["assignment_id"] != source_id:
            fail("peer receipt belongs to a different predecessor", f"{name}:$")
        predecessor_row = predecessor_authority_row(
            assignment_id=source_id,
            source_wave=waves[source_id],
            handoff=handoff,
            receipt=validated_receipt,
        )
        if timestamp_value(predecessor_row["observed_at"]) < timestamp_value(
            session["as_of"]
        ):
            fail(
                "peer predecessor evidence predates the current learning session",
                f"{name}:$.executions",
            )
        predecessor_authority.append(predecessor_row)
        for event in _source_events(
            handoff, coverage_by_id, classification_authority
        ):
            compatible_scopes = sorted(set(event["scope_ids"]) & target_scopes)
            compatible_targets = sorted(
                case_id
                for case_id in target_case_ids
                if coverage_by_id[case_id]["scope_id"] in compatible_scopes
            )
            if not compatible_targets:
                continue
            if timestamp_value(event["_observed_at"]) < timestamp_value(
                session["as_of"]
            ):
                fail(
                    "peer source evidence predates the current learning session",
                    f"{name}:$.executions",
                )
            row = {
                key: value
                for key, value in event.items()
                if not key.startswith("_")
            }
            row.update(
                {
                    "source_assignment_id": source_id,
                    "source_wave": waves[source_id],
                    "target_assignment_id": target_id,
                    "target_wave": waves[target_id],
                    "target_case_ids": compatible_targets,
                    "scope_ids": compatible_scopes,
                    "source_packet_digest": handoff["packet_digest"],
                    "source_handoff_digest": validated_receipt["handoff_digest"],
                    "validation_receipt_digest": validated_receipt["content_digest"],
                }
            )
            row["insight_id"] = digest("qapi", row)
            insights.append(row)

    insights.sort(
        key=lambda item: (
            item["source_assignment_id"],
            item["signal_kind"],
            item["source_event_id"],
            item["insight_id"],
        )
    )
    if len({item["insight_id"] for item in insights}) != len(insights):
        fail("peer insight identities must be unique", "handoffs")
    predecessor_authority.sort(key=lambda row: row["source_assignment_id"])
    as_of = max(
        (row["observed_at"] for row in predecessor_authority),
        key=timestamp_value,
    )
    validate_timestamp(evaluated_at, "evaluated_at")
    if timestamp_value(evaluated_at) < timestamp_value(as_of):
        fail("peer evaluation cannot predate its source evidence", "evaluated_at")

    artifact = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "peer-insights",
            "run_id": validated_plan["run_id"],
            "namespace": session.get("namespace"),
            "session_digest": session["content_digest"],
            "plan_digest": document_digest(validated_plan),
            "target_assignment_id": target_id,
            "target_case_ids": target_case_ids,
            "target_wave": waves[target_id],
            "source_assignment_ids": sorted(dependencies),
            "predecessor_authority": predecessor_authority,
            "classification_authority": classification_authority["projection"],
            "as_of": as_of,
            "evaluated_at": evaluated_at,
            "authority": "advisory-only",
            "satisfies_current_run_evidence": False,
            "insights": insights,
        }
    )
    reject_forbidden_memory_data(artifact, "peer-insights:$")
    if len(canonical_json(artifact).encode("utf-8")) > SPECIALIST_PACKET_MAX_BYTES:
        fail(
            "peer insights exceed the specialist packet byte cap",
            "peer-insights:$.insights",
            details={"max_bytes": SPECIALIST_PACKET_MAX_BYTES},
        )
    return artifact


def build_peer_insights(
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    target_assignment_id: str,
    handoffs: Mapping[str, dict[str, Any]]
    | Iterable[tuple[str, dict[str, Any]]],
    validation_receipts: Mapping[str, dict[str, Any]],
    *,
    evaluated_at: str,
    orchestration_state: Mapping[str, Any] | None = None,
    started_assignment_ids: Iterable[str] = (),
    memory_selection: Mapping[str, Any] | None = None,
    console_authorities: Iterable[
        tuple[Mapping[str, Any], Mapping[str, Any]]
    ] = (),
    runtime_observations: Mapping[str, Any] | None = None,
    observation_triage: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build one sealed peer projection for an unstarted later-wave assignment."""

    return _derive_peer_insights(
        plan,
        learning_session,
        target_assignment_id,
        handoffs,
        validation_receipts,
        evaluated_at=evaluated_at,
        orchestration_state=orchestration_state,
        started_assignment_ids=started_assignment_ids,
        allow_started_target=False,
        memory_selection=memory_selection,
        console_authorities=console_authorities,
        runtime_observations=runtime_observations,
        observation_triage=observation_triage,
    )


def validate_peer_insights(
    value: Any,
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    target_assignment_id: str,
    handoffs: Mapping[str, dict[str, Any]]
    | Iterable[tuple[str, dict[str, Any]]],
    validation_receipts: Mapping[str, dict[str, Any]],
    *,
    orchestration_state: Mapping[str, Any] | None = None,
    started_assignment_ids: Iterable[str] = (),
    allow_started_target: bool = False,
    memory_selection: Mapping[str, Any] | None = None,
    console_authorities: Iterable[
        tuple[Mapping[str, Any], Mapping[str, Any]]
    ] = (),
    runtime_observations: Mapping[str, Any] | None = None,
    observation_triage: Mapping[str, Any] | None = None,
    path: str = "peer-insights:$",
) -> dict[str, Any]:
    """Validate and exactly rederive a peer projection from sealed authorities."""

    artifact = expect_object(value, path)
    expect_keys(
        artifact,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "namespace",
            "session_digest",
            "plan_digest",
            "target_assignment_id",
            "target_case_ids",
            "target_wave",
            "source_assignment_ids",
            "predecessor_authority",
            "classification_authority",
            "as_of",
            "evaluated_at",
            "authority",
            "satisfies_current_run_evidence",
            "insights",
            "content_digest",
        },
    )
    if (
        artifact["schema_version"] != MEMORY_SCHEMA_VERSION
        or artifact["kind"] != "peer-insights"
    ):
        fail("invalid peer insight version or kind", path)
    session = _active_session(
        learning_session,
        validate_plan(dict(plan), "plan:$")["run_id"],
        "learning-session:$",
    )
    if session.get("namespace") is None:
        if artifact["namespace"] is not None:
            fail("unconfigured peer authority cannot claim a namespace", f"{path}.namespace")
    else:
        validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    for field in ("session_digest", "plan_digest"):
        expect_digest(artifact[field], f"{path}.{field}")
    expect_stable_id(artifact["target_assignment_id"], f"{path}.target_assignment_id")
    expect_id_list(artifact["target_case_ids"], f"{path}.target_case_ids", nonempty=True)
    expect_id_list(
        artifact["source_assignment_ids"],
        f"{path}.source_assignment_ids",
        nonempty=True,
    )
    predecessor_rows = validate_predecessor_authority(
        artifact["predecessor_authority"], f"{path}.predecessor_authority"
    )
    if [row["source_assignment_id"] for row in predecessor_rows] != artifact[
        "source_assignment_ids"
    ]:
        fail(
            "predecessor authority must exactly cover source assignments",
            f"{path}.predecessor_authority",
        )
    validate_peer_classification_projection(
        artifact["classification_authority"],
        f"{path}.classification_authority",
    )
    validate_timestamp(artifact["as_of"], f"{path}.as_of")
    validate_timestamp(artifact["evaluated_at"], f"{path}.evaluated_at")
    if artifact["authority"] != "advisory-only":
        fail("peer insights must remain advisory", f"{path}.authority")
    if artifact["satisfies_current_run_evidence"] is not False:
        fail(
            "peer insights cannot satisfy current-run evidence",
            f"{path}.satisfies_current_run_evidence",
        )
    rows = expect_list(artifact["insights"], f"{path}.insights")
    for index, row in enumerate(rows):
        _validate_insight_shape(row, f"{path}.insights[{index}]")
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    expected = _derive_peer_insights(
        plan,
        learning_session,
        target_assignment_id,
        handoffs,
        validation_receipts,
        evaluated_at=artifact["evaluated_at"],
        orchestration_state=orchestration_state,
        started_assignment_ids=started_assignment_ids,
        allow_started_target=allow_started_target,
        memory_selection=memory_selection,
        console_authorities=console_authorities,
        runtime_observations=runtime_observations,
        observation_triage=observation_triage,
    )
    if canonical_json(artifact) != canonical_json(expected):
        fail("peer insights are not the deterministic authority projection", path)
    return artifact
