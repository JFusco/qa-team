"""Deterministic annotation of fresh console evidence with known-noise memory."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..core import (
    canonical_json,
    digest,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from .artifacts import validate_console_observations, validate_memory_artifact
from .configuration import validate_learning_session
from .constants import MEMORY_SCHEMA_VERSION, SPECIALIST_PACKET_MAX_BYTES
from .security import (
    reject_forbidden_memory_data,
    timestamp_value,
    validate_memory_namespace,
    validate_timestamp,
)

CONSOLE_ANNOTATION_STATUSES = {"known-console-noise", "unexplained-console"}

__all__ = [
    "CONSOLE_ANNOTATION_STATUSES",
    "build_console_annotations",
    "console_authority_digest",
    "load_console_authorities",
    "validate_console_annotations",
]


def _active_session(
    value: Mapping[str, Any], run_id: str, path: str
) -> dict[str, Any]:
    return validate_learning_session(dict(value), run_id=run_id, path=path)


def _payload(record: dict[str, Any]) -> dict[str, Any]:
    if "aggregate_payload" in record:
        return record["aggregate_payload"]
    return max(
        record["observations"],
        key=lambda item: (
            timestamp_value(item["observed_at"]),
            item["observation_id"],
        ),
    )["payload"]


def _exact_known_noise(
    observation: dict[str, Any], record: dict[str, Any], as_of: str
) -> bool:
    if record["memory_kind"] != "known-console-noise" or record["status"] != "active":
        return False
    instant = timestamp_value(as_of)
    if timestamp_value(record["expires_at"]) <= instant:
        return False
    payload = _payload(record)
    approval = payload.get("approval")
    if approval is None:
        return False
    if not (
        timestamp_value(approval["valid_from"])
        <= instant
        < timestamp_value(approval["valid_until"])
    ):
        return False
    occurrence_range = approval["occurrence_range"]
    count = observation["occurrence_count"]
    if not (
        occurrence_range["minimum"]
        <= count
        <= occurrence_range["maximum"]
        and count <= payload["max_occurrences"]
    ):
        return False
    exact_fields = (
        "signature",
        "level",
        "message_template",
        "message_digest",
        "source",
        "top_frame",
        "route_pattern",
        "state_id",
        "correlation",
    )
    if any(payload[field] != observation[field] for field in exact_fields):
        return False
    if observation["correlation"] != "none":
        return False
    scalar_context = {
        "case_ids": observation["case_id"],
        "action_ids": observation["action_id"],
        "checkpoint_ids": observation["checkpoint_id"],
    }
    if any(value not in payload[field] for field, value in scalar_context.items()):
        return False
    context = approval["context"]
    if (
        context["route_pattern"] != observation["route_pattern"]
        or context["state_id"] != observation["state_id"]
    ):
        return False
    approved_values = {
        **scalar_context,
        "browser_profiles": observation["browser_profile"],
        "personas": observation["persona"],
    }
    if any(value not in context[field] for field, value in approved_values.items()):
        return False
    selectors = record["selectors"]
    selected_values = {
        **scalar_context,
        "route_patterns": observation["route_pattern"],
        "state_ids": observation["state_id"],
        "browser_profiles": observation["browser_profile"],
        "personas": observation["persona"],
    }
    return all(value in selectors[field] for field, value in selected_values.items())


def _candidate_records(
    selection: dict[str, Any], case_id: str
) -> list[dict[str, Any]]:
    row = next(
        item for item in selection["selections"] if item["case_id"] == case_id
    )
    return [
        match["record"]
        for match in row["memories"]
        if match["record"]["memory_kind"] == "known-console-noise"
    ]


def _annotation(
    observation: dict[str, Any], record: dict[str, Any] | None
) -> dict[str, Any]:
    row = {
        "observation_id": observation["observation_id"],
        "observation_digest": document_digest(observation),
        "case_id": observation["case_id"],
        "attempt_id": observation["attempt_id"],
        "action_id": observation["action_id"],
        "checkpoint_id": observation["checkpoint_id"],
        "evidence_ids": sorted(set(observation["evidence_ids"])),
        "signature": observation["signature"],
        "message_digest": observation["message_digest"],
        "status": (
            "known-console-noise" if record is not None else "unexplained-console"
        ),
        "memory_id": None if record is None else record["memory_id"],
        "memory_record_digest": None if record is None else record["content_digest"],
    }
    row["annotation_id"] = digest("qaca", row)
    return row


def _validate_annotation_shape(value: Any, path: str) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(
        item,
        path,
        required={
            "annotation_id",
            "observation_id",
            "observation_digest",
            "case_id",
            "attempt_id",
            "action_id",
            "checkpoint_id",
            "evidence_ids",
            "signature",
            "message_digest",
            "status",
            "memory_id",
            "memory_record_digest",
        },
    )
    for field in (
        "annotation_id",
        "observation_id",
        "case_id",
        "attempt_id",
        "action_id",
        "checkpoint_id",
    ):
        expect_stable_id(item[field], f"{path}.{field}")
    expect_digest(item["observation_digest"], f"{path}.observation_digest")
    expect_digest(item["message_digest"], f"{path}.message_digest")
    evidence_ids = expect_id_list(item["evidence_ids"], f"{path}.evidence_ids", nonempty=True)
    if evidence_ids != sorted(set(evidence_ids)):
        fail("annotation evidence IDs must be unique and sorted", f"{path}.evidence_ids")
    expect_stable_id(item["signature"], f"{path}.signature")
    status = expect_enum(
        item["status"], f"{path}.status", CONSOLE_ANNOTATION_STATUSES
    )
    if status == "known-console-noise":
        expect_stable_id(item["memory_id"], f"{path}.memory_id")
        expect_digest(item["memory_record_digest"], f"{path}.memory_record_digest")
    elif item["memory_id"] is not None or item["memory_record_digest"] is not None:
        fail("unexplained console annotations cannot claim memory", path)
    return item


def _derive_console_annotations(
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    observations: Mapping[str, Any],
    memory_selection: Mapping[str, Any] | None,
    *,
    as_of: str,
    evaluated_at: str,
) -> dict[str, Any]:
    # Local import keeps planning.intake -> memory.artifacts initialization acyclic.
    from ..planning.plan import validate_plan

    validated_plan = validate_plan(dict(plan), "plan:$")
    session = _active_session(
        learning_session, validated_plan["run_id"], "learning-session:$"
    )
    source = validate_console_observations(
        dict(observations), validated_plan, "console-observations:$"
    )
    selection = None
    if session["effective_mode"] == "off":
        if memory_selection is not None:
            fail(
                "disabled cross-run memory cannot classify console from a memory selection",
                "memory-selection:$",
            )
    else:
        if memory_selection is None:
            fail(
                "enabled console classification requires the persisted memory selection",
                "memory-selection:$",
            )
        selection = validate_memory_artifact(
            dict(memory_selection), "memory-selection", plan=validated_plan
        )
    session_namespace = session.get("namespace")
    namespaces = [("console observations", source["namespace"])]
    if selection is not None:
        namespaces.append(("memory selection", selection["namespace"]))
    if session_namespace is not None:
        for label, namespace in namespaces:
            if canonical_json(namespace) != canonical_json(session_namespace):
                fail(
                    f"{label} namespace does not match the learning session",
                    "namespace",
                )
    validate_timestamp(as_of, "as_of")
    validate_timestamp(evaluated_at, "evaluated_at")
    if as_of != session["as_of"]:
        fail(
            "console annotation as_of must equal the learning session snapshot",
            "as_of",
        )
    if selection is not None and as_of != selection["evaluated_at"]:
        fail(
            "console annotation as_of must equal the memory selection evaluation time",
            "as_of",
        )
    source_times = [item["observed_at"] for item in source["observations"]]
    if source_times and timestamp_value(evaluated_at) < max(
        timestamp_value(item) for item in source_times
    ):
        fail("console annotation evaluation predates fresh evidence", "evaluated_at")
    if timestamp_value(evaluated_at) < timestamp_value(as_of):
        fail("console annotation evaluation predates its memory snapshot", "evaluated_at")

    annotations: list[dict[str, Any]] = []
    for observation in source["observations"]:
        matches = (
            []
            if selection is None
            else [
                record
                for record in _candidate_records(selection, observation["case_id"])
                if _exact_known_noise(observation, record, as_of)
            ]
        )
        if len(matches) > 1:
            fail(
                "console observation matches multiple known-noise records",
                f"console-observations:{observation['observation_id']}",
                details=sorted(record["memory_id"] for record in matches),
            )
        annotations.append(_annotation(observation, matches[0] if matches else None))
    annotations.sort(key=lambda item: item["observation_id"])

    artifact = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "console-annotations",
            "run_id": validated_plan["run_id"],
            # An unconfigured session intentionally has no cross-run namespace
            # authority.  Same-run console classification still preserves the
            # source artifact namespace so the v3 annotation remains typed.
            "namespace": (
                source["namespace"]
                if session_namespace is None
                else session_namespace
            ),
            "session_digest": session["content_digest"],
            "plan_digest": document_digest(validated_plan),
            "source_observations_digest": source["content_digest"],
            "memory_selection_digest": (
                None if selection is None else selection["content_digest"]
            ),
            "as_of": as_of,
            "evaluated_at": evaluated_at,
            "authority": "advisory-only",
            "fresh_evidence_preserved": True,
            "suppresses_current_run_evidence": False,
            "annotations": annotations,
        }
    )
    reject_forbidden_memory_data(artifact, "console-annotations:$")
    if len(canonical_json(artifact).encode("utf-8")) > SPECIALIST_PACKET_MAX_BYTES:
        fail(
            "console annotations exceed the specialist packet byte cap",
            "console-annotations:$.annotations",
            details={"max_bytes": SPECIALIST_PACKET_MAX_BYTES},
        )
    return artifact


def build_console_annotations(
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    observations: Mapping[str, Any],
    memory_selection: Mapping[str, Any] | None,
    *,
    as_of: str,
    evaluated_at: str,
) -> dict[str, Any]:
    """Annotate each fresh console observation without suppressing its evidence."""

    return _derive_console_annotations(
        plan,
        learning_session,
        observations,
        memory_selection,
        as_of=as_of,
        evaluated_at=evaluated_at,
    )


def validate_console_annotations(
    value: Any,
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    observations: Mapping[str, Any],
    memory_selection: Mapping[str, Any] | None,
    *,
    path: str = "console-annotations:$",
) -> dict[str, Any]:
    """Validate and rederive annotations from their exact source artifacts."""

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
            "source_observations_digest",
            "memory_selection_digest",
            "as_of",
            "evaluated_at",
            "authority",
            "fresh_evidence_preserved",
            "suppresses_current_run_evidence",
            "annotations",
            "content_digest",
        },
    )
    if (
        artifact["schema_version"] != MEMORY_SCHEMA_VERSION
        or artifact["kind"] != "console-annotations"
    ):
        fail("invalid console annotation version or kind", path)
    validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    for field in (
        "session_digest",
        "plan_digest",
        "source_observations_digest",
    ):
        expect_digest(artifact[field], f"{path}.{field}")
    if artifact["memory_selection_digest"] is not None:
        expect_digest(
            artifact["memory_selection_digest"],
            f"{path}.memory_selection_digest",
        )
    validate_timestamp(artifact["as_of"], f"{path}.as_of")
    validate_timestamp(artifact["evaluated_at"], f"{path}.evaluated_at")
    if artifact["authority"] != "advisory-only":
        fail("console annotations must remain advisory", f"{path}.authority")
    if expect_bool(
        artifact["fresh_evidence_preserved"], f"{path}.fresh_evidence_preserved"
    ) is not True:
        fail("console annotations must preserve fresh evidence", path)
    if expect_bool(
        artifact["suppresses_current_run_evidence"],
        f"{path}.suppresses_current_run_evidence",
    ) is not False:
        fail("console annotations cannot suppress fresh evidence", path)
    rows = expect_list(artifact["annotations"], f"{path}.annotations")
    for index, row in enumerate(rows):
        _validate_annotation_shape(row, f"{path}.annotations[{index}]")
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    expected = _derive_console_annotations(
        plan,
        learning_session,
        observations,
        memory_selection,
        as_of=artifact["as_of"],
        evaluated_at=artifact["evaluated_at"],
    )
    if canonical_json(artifact) != canonical_json(expected):
        fail(
            "console annotations are not the deterministic authority projection",
            path,
        )
    return artifact


def console_authority_digest(
    authorities: Any,
) -> str:
    """Bind the complete validated console source/annotation pair set."""

    rows = [
        {
            "source_observations_digest": source["content_digest"],
            "console_annotations_digest": annotation["content_digest"],
        }
        for source, annotation in authorities
    ]
    return document_digest(
        sorted(
            rows,
            key=lambda item: (
                item["source_observations_digest"],
                item["console_annotations_digest"],
            ),
        )
    )


def load_console_authorities(
    run_dir: Path,
    plan: Mapping[str, Any],
    learning_session: Mapping[str, Any],
    memory_selection: Mapping[str, Any] | None,
) -> tuple[list[tuple[dict[str, Any], dict[str, Any]]], Path | None]:
    """Load exact run-local console pairs, returning the first missing source."""

    observations_dir = run_dir / "observations" / "console"
    annotation_dir = run_dir / "learning" / "console-annotations"
    for directory in (observations_dir, annotation_dir):
        if (directory.exists() or directory.is_symlink()) and (
            directory.is_symlink() or not directory.is_dir()
        ):
            fail("console authority directory must be regular", str(directory))
    observation_paths = (
        sorted(observations_dir.iterdir()) if observations_dir.is_dir() else []
    )
    annotation_paths = (
        sorted(annotation_dir.iterdir()) if annotation_dir.is_dir() else []
    )
    for path in (*observation_paths, *annotation_paths):
        if path.is_symlink() or not path.is_file() or path.suffix != ".json":
            fail("console authority must be a regular JSON file", str(path))
    observations = [
        validate_console_observations(read_json(path), dict(plan), f"{path}:$")
        for path in observation_paths
    ]
    expected_paths = [
        annotation_dir / f"{source['content_digest'].split(':', 1)[1]}.json"
        for source in observations
    ]
    unexpected = sorted(set(annotation_paths) - set(expected_paths))
    if unexpected:
        fail(
            "console annotations must exactly cover canonical observation sources",
            str(annotation_dir),
            details=[str(path) for path in unexpected],
        )
    pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for source_path, source, annotation_path in zip(
        observation_paths, observations, expected_paths, strict=True
    ):
        if not annotation_path.is_file() or annotation_path.is_symlink():
            return pairs, source_path
        annotation = validate_console_annotations(
            read_json(annotation_path),
            plan,
            learning_session,
            source,
            memory_selection,
            path=f"{annotation_path}:$",
        )
        pairs.append((source, annotation))
    return pairs, None
