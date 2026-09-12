"""Machine-classified console and network inputs for peer-wave learning."""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from ..core import (
    document_digest,
    expect_digest,
    expect_keys,
    expect_list,
    expect_object,
    fail,
)
from ..execution.observations import (
    validate_observation_log,
    validate_observation_triage,
)
from .console import validate_console_annotations

UNRESOLVED_NETWORK_DISPOSITIONS = {
    "needs-focused-reproduction",
    "needs-product-decision",
}

__all__ = [
    "prepare_peer_classification_authority",
    "reduce_classified_observation_events",
    "validate_peer_classification_projection",
]


def validate_peer_classification_projection(
    value: Any, path: str
) -> dict[str, Any]:
    """Validate the exact classifier digests embedded in a peer artifact."""

    projection = expect_object(value, path)
    expect_keys(
        projection,
        path,
        required={
            "console",
            "runtime_observations_digest",
            "observation_triage_digest",
        },
    )
    console = expect_list(projection["console"], f"{path}.console")
    for index, raw in enumerate(console):
        row_path = f"{path}.console[{index}]"
        row = expect_object(raw, row_path)
        expect_keys(
            row,
            row_path,
            required={"source_observations_digest", "annotations_digest"},
        )
        expect_digest(
            row["source_observations_digest"],
            f"{row_path}.source_observations_digest",
        )
        expect_digest(row["annotations_digest"], f"{row_path}.annotations_digest")
    if console != sorted(
        console,
        key=lambda row: (
            row["source_observations_digest"], row["annotations_digest"]
        ),
    ):
        fail("console classifier authority must be sorted", f"{path}.console")
    if len({row["source_observations_digest"] for row in console}) != len(console):
        fail("console classifier sources must be unique", f"{path}.console")
    runtime_digest = projection["runtime_observations_digest"]
    triage_digest = projection["observation_triage_digest"]
    if (runtime_digest is None) != (triage_digest is None):
        fail(
            "network classifier digests must be present together",
            path,
        )
    if runtime_digest is not None:
        expect_digest(runtime_digest, f"{path}.runtime_observations_digest")
        expect_digest(triage_digest, f"{path}.observation_triage_digest")
    return projection


def prepare_peer_classification_authority(
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    memory_selection: Mapping[str, Any] | None,
    console_authorities: Iterable[
        tuple[Mapping[str, Any], Mapping[str, Any]]
    ],
    runtime_observations: Mapping[str, Any] | None,
    observation_triage: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Validate classifiers and return their exact, deterministic authority."""

    console_pairs = list(console_authorities)
    validated_console: list[tuple[dict[str, Any], dict[str, Any]]] = []
    source_digests: set[str] = set()
    for index, pair in enumerate(console_pairs):
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            fail(
                "console authorities must contain observation/annotation pairs",
                f"console_authorities[{index}]",
            )
        observations, annotations = pair
        validated = validate_console_annotations(
            annotations,
            plan,
            learning_session,
            observations,
            memory_selection,
            path=f"console-authorities[{index}].annotations:$",
        )
        source_digest = validated["source_observations_digest"]
        if source_digest in source_digests:
            fail(
                "console observation authority is duplicated",
                f"console_authorities[{index}]",
            )
        source_digests.add(source_digest)
        validated_console.append((dict(observations), validated))
    validated_console.sort(
        key=lambda pair: (
            pair[1]["source_observations_digest"],
            pair[1]["content_digest"],
        )
    )

    if (runtime_observations is None) != (observation_triage is None):
        fail(
            "network peer classification requires observations and terminal triage together",
            "network_authority",
        )
    network: tuple[dict[str, Any], dict[str, Any]] | None = None
    if runtime_observations is not None and observation_triage is not None:
        observations = validate_observation_log(
            runtime_observations,
            run_id=plan["run_id"],
            path="runtime-observations:$",
        )
        triage = validate_observation_triage(
            observation_triage,
            observations,
            path="observation-triage:$",
        )
        network = (observations, triage)

    return {
        "console": validated_console,
        "network": network,
        "projection": {
            "console": [
                {
                    "source_observations_digest": annotations[
                        "source_observations_digest"
                    ],
                    "annotations_digest": annotations["content_digest"],
                }
                for _observations, annotations in validated_console
            ],
            "runtime_observations_digest": (
                None if network is None else network[0]["content_digest"]
            ),
            "observation_triage_digest": (
                None if network is None else network[1]["content_digest"]
            ),
        },
    }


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
            "classified peer source checkpoint does not belong to its case",
            "classification.checkpoint_id",
        )
    return checkpoint["workflow_step_id"]


def _execution_evidence(
    handoff: Mapping[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    executions = {row["attempt_id"]: row for row in handoff["executions"]}
    evidence: dict[str, list[dict[str, Any]]] = {}
    for execution in handoff["executions"]:
        for item in execution["evidence"]:
            evidence.setdefault(item["evidence_id"], []).append(
                {"execution": execution, "evidence": item}
            )
    return executions, evidence


def _classified_event(
    *,
    kind: str,
    source_event_id: str,
    execution: Mapping[str, Any],
    evidence_ids: list[str],
    source_value: Any,
    observed_at: str,
    coverage_by_id: Mapping[str, dict[str, Any]],
) -> dict[str, Any]:
    case_id = execution["case_id"]
    checkpoint_ids = sorted(
        {
            result["checkpoint_id"]
            for result in execution["checkpoint_results"]
            if set(result["evidence_ids"]) & set(evidence_ids)
        }
    )
    return {
        "signal_kind": kind,
        "source_event_id": source_event_id,
        "source_case_ids": [case_id],
        "scope_ids": [coverage_by_id[case_id]["scope_id"]],
        "action_ids": sorted(
            {
                _checkpoint_action(coverage_by_id, case_id, checkpoint_id)
                for checkpoint_id in checkpoint_ids
            }
        ),
        "checkpoint_ids": checkpoint_ids,
        "evidence_ids": sorted(set(evidence_ids)),
        "source_attempt_ids": [execution["attempt_id"]],
        "finding_key": None,
        "source_event_digest": document_digest(source_value),
        "_observed_at": observed_at,
    }


def _console_events(
    handoff: Mapping[str, Any],
    coverage_by_id: Mapping[str, dict[str, Any]],
    console_authorities: Iterable[
        tuple[Mapping[str, Any], Mapping[str, Any]]
    ],
) -> list[dict[str, Any]]:
    executions, evidence = _execution_evidence(handoff)
    events: list[dict[str, Any]] = []
    for observations, annotation_artifact in console_authorities:
        observations_by_id = {
            row["observation_id"]: row for row in observations["observations"]
        }
        for annotation in annotation_artifact["annotations"]:
            observation = observations_by_id[annotation["observation_id"]]
            execution = executions.get(observation["attempt_id"])
            if execution is None:
                continue
            if execution["case_id"] != observation["case_id"]:
                fail(
                    "console classification case differs from its handoff attempt",
                    "console-classification.case_id",
                )
            for evidence_id in annotation["evidence_ids"]:
                matches = evidence.get(evidence_id, [])
                if len(matches) != 1 or matches[0]["execution"] is not execution:
                    fail(
                        "console classification evidence is not unique to its handoff attempt",
                        "console-classification.evidence_ids",
                    )
                if matches[0]["evidence"]["kind"] != "console":
                    fail(
                        "console classification must bind console evidence",
                        "console-classification.evidence_ids",
                    )
            if annotation["status"] != "unexplained-console":
                continue
            events.append(
                _classified_event(
                    kind="unexplained-console",
                    source_event_id=annotation["annotation_id"],
                    execution=execution,
                    evidence_ids=annotation["evidence_ids"],
                    source_value={
                        "observation_digest": document_digest(observation),
                        "annotation": annotation,
                    },
                    observed_at=observation["observed_at"],
                    coverage_by_id=coverage_by_id,
                )
            )
    return events


def _network_events(
    handoff: Mapping[str, Any],
    coverage_by_id: Mapping[str, dict[str, Any]],
    network: tuple[Mapping[str, Any], Mapping[str, Any]] | None,
) -> list[dict[str, Any]]:
    if network is None:
        return []
    _executions, evidence = _execution_evidence(handoff)
    observations, triage = network
    decisions = {row["occurrence_id"]: row for row in triage["decisions"]}
    events: list[dict[str, Any]] = []
    for occurrence in observations["occurrences"]:
        matching_executions = {
            matches[0]["execution"]["attempt_id"]: matches[0]["execution"]
            for evidence_id in occurrence["evidence_ids"]
            if (matches := evidence.get(evidence_id, []))
            and len(matches) == 1
            and matches[0]["evidence"]["kind"] == "network"
        }
        overlaps = set(occurrence["evidence_ids"]) & set(evidence)
        if not overlaps:
            continue
        if overlaps != set(occurrence["evidence_ids"]) or len(matching_executions) != 1:
            fail(
                "network classification must bind one handoff attempt's network evidence",
                "network-classification.evidence_ids",
            )
        execution = next(iter(matching_executions.values()))
        decision = decisions[occurrence["occurrence_id"]]
        if decision["disposition"] not in UNRESOLVED_NETWORK_DISPOSITIONS:
            continue
        events.append(
            _classified_event(
                kind="unexplained-network",
                source_event_id=decision["decision_id"],
                execution=execution,
                evidence_ids=occurrence["evidence_ids"],
                source_value={
                    "occurrence_digest": document_digest(occurrence),
                    "decision_digest": document_digest(decision),
                    "disposition": decision["disposition"],
                },
                observed_at=occurrence["observed_at"],
                coverage_by_id=coverage_by_id,
            )
        )
    return events


def reduce_classified_observation_events(
    handoff: Mapping[str, Any],
    coverage_by_id: Mapping[str, dict[str, Any]],
    authority: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Emit only machine-classified unresolved observations from a handoff."""

    rows = [
        *_console_events(handoff, coverage_by_id, authority["console"]),
        *_network_events(handoff, coverage_by_id, authority["network"]),
    ]
    return sorted(
        rows,
        key=lambda item: (
            item["signal_kind"],
            item["source_event_id"],
            item["source_event_digest"],
        ),
    )
