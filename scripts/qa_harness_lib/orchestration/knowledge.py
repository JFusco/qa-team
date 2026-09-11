"""Deterministic knowledge-wave claim gating and state lineage validation."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    document_digest,
    expect_bool,
    expect_digest,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    verify_artifact_seal,
)
from ..planning.plan import knowledge_assignment_waves, validate_plan


PEER_INSIGHTS_SCHEMA_VERSION = "browser-qa-memory/v3"


def validate_plan_knowledge_bindings(
    document: Mapping[str, Any],
    assignments: list[dict[str, Any]],
    expected_plan: Mapping[str, Any],
    path: str,
) -> None:
    """Match every state lock to the canonical plan-derived knowledge DAG."""

    plan = validate_plan(dict(expected_plan), f"{path}.plan_authority")
    if document["run_id"] != plan["run_id"]:
        fail("orchestration state belongs to a different canonical plan run", f"{path}.run_id")
    if document["plan_digest"] != document_digest(plan):
        fail("orchestration state is bound to a different canonical plan", f"{path}.plan_digest")
    plan_assignments = {item["agent_id"]: item for item in plan["agent_assignments"]}
    waves = knowledge_assignment_waves(plan, f"{path}.plan_authority")
    for assignment in assignments:
        assignment_id = assignment["assignment_id"]
        planned = plan_assignments.get(assignment_id)
        if planned is None:
            fail(
                "orchestration assignment is absent from the canonical plan",
                f"{path}.assignment_locks.{assignment_id}",
            )
        if plan.get("knowledge_policy") == "explicit":
            rank = {"low": 0, "medium": 1, "high": 2, "critical": 3}
            expected_priority = max(rank[case["risk"]] for case in plan["coverage"] if case["case_id"] in assignment["case_ids"])
            if assignment.get("priority") != expected_priority:
                fail("assignment priority differs from canonical case risk", f"{path}.priority")
        expected_dependencies = planned["knowledge_depends_on_assignment_ids"]
        if assignment["knowledge_depends_on_assignment_ids"] != expected_dependencies:
            fail(
                "state knowledge dependencies do not match the canonical plan",
                f"{path}.assignment_locks.{assignment_id}.knowledge_depends_on_assignment_ids",
                details={
                    "expected": expected_dependencies,
                    "received": assignment["knowledge_depends_on_assignment_ids"],
                },
            )
        if assignment["knowledge_wave"] != waves[assignment_id]:
            fail(
                "state knowledge wave does not match the canonical plan",
                f"{path}.assignment_locks.{assignment_id}.knowledge_wave",
                details={
                    "expected": waves[assignment_id],
                    "received": assignment["knowledge_wave"],
                },
            )


def _claim_requested_event(
    events: list[dict[str, Any]],
    *,
    assignment_id: str,
    claim_id: str,
    path: str,
) -> dict[str, Any]:
    matches = [
        event
        for event in events
        if event["event_type"] == "claim-requested"
        and event["assignment_id"] == assignment_id
        and event["claim_id"] == claim_id
    ]
    if len(matches) != 1:
        fail("lineage segment requires one exact claim-requested event", path)
    return matches[0]


def _completed_dependency_release_sequence(
    state: Mapping[str, Any], dependency_id: str, path: str
) -> int:
    lineage = next(
        (
            item
            for item in state["attempt_lineages"]
            if item["assignment_id"] == dependency_id
        ),
        None,
    )
    if lineage is None or lineage["segments"][-1]["status"] != "completed":
        fail(
            "knowledge dependency has not completed its fenced lineage",
            path,
            details=dependency_id,
        )
    terminal_claim_id = lineage["segments"][-1]["claim_id"]
    releases = [
        event
        for event in state["claim_history"]
        if event["event_type"] == "release-confirmed"
        and event["assignment_id"] == dependency_id
        and event["claim_id"] == terminal_claim_id
    ]
    if len(releases) != 1:
        fail(
            "knowledge dependency requires one terminal release-confirmed event",
            path,
            details=dependency_id,
        )
    return releases[0]["sequence"]


def _validate_peer_insight_row(
    value: Any,
    *,
    assignments: Mapping[str, dict[str, Any]],
    target: dict[str, Any],
    target_case_ids: set[str],
    path: str,
) -> dict[str, Any]:
    row = expect_object(value, path)
    expect_keys(
        row,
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
    for field in ("insight_id", "signal_kind", "source_event_id"):
        expect_string(row[field], f"{path}.{field}")
    source_id = expect_stable_id(
        row["source_assignment_id"], f"{path}.source_assignment_id"
    )
    source = assignments.get(source_id)
    if source is None or source_id not in target["knowledge_depends_on_assignment_ids"]:
        fail("peer insight source is not a direct knowledge dependency", path)
    if (
        expect_int(row["source_wave"], f"{path}.source_wave", minimum=0)
        != source["knowledge_wave"]
    ):
        fail("peer insight source wave does not match orchestration state", path)
    if (
        expect_stable_id(
            row["target_assignment_id"], f"{path}.target_assignment_id"
        )
        != target["assignment_id"]
    ):
        fail("peer insight targets a different assignment", path)
    target_wave = expect_int(row["target_wave"], f"{path}.target_wave", minimum=1)
    if target_wave != target["knowledge_wave"]:
        fail("peer insight target wave does not match orchestration state", path)
    if row["source_wave"] >= target_wave:
        fail("same-wave or later-wave peer insight delivery is forbidden", path)
    for field in (
        "source_case_ids",
        "target_case_ids",
        "scope_ids",
        "action_ids",
        "checkpoint_ids",
        "evidence_ids",
        "source_attempt_ids",
    ):
        identifiers = expect_id_list(row[field], f"{path}.{field}")
        if identifiers != sorted(identifiers):
            fail("peer insight identifier lists must be sorted", f"{path}.{field}")
    if not set(row["target_case_ids"]).issubset(target_case_ids):
        fail("peer insight targets a case outside the accepted projection", path)
    if row["finding_key"] is not None:
        expect_stable_id(row["finding_key"], f"{path}.finding_key")
    for field in (
        "source_packet_digest",
        "source_handoff_digest",
        "validation_receipt_digest",
        "source_event_digest",
    ):
        expect_digest(row[field], f"{path}.{field}")
    return row


def validate_peer_claim_authority(
    state: Mapping[str, Any],
    assignment: dict[str, Any],
    peer_insights: Any | None,
    *,
    accepted_peer_insights_digest: str | None,
    accepted_peer_insights_state_digest: str | None,
    path: str = "peer_insights",
) -> dict[str, str] | None:
    """Bind a fully validated peer projection to the exact pre-claim state."""

    dependencies = assignment["knowledge_depends_on_assignment_ids"]
    supplied = (
        peer_insights is not None
        or accepted_peer_insights_digest is not None
        or accepted_peer_insights_state_digest is not None
    )
    if not dependencies:
        if supplied:
            fail("peer insights are unexpected for an independent assignment", path)
        return None
    if (
        peer_insights is None
        or accepted_peer_insights_digest is None
        or accepted_peer_insights_state_digest is None
    ):
        fail(
            "knowledge-dependent claim requires peer insights, its accepted digest, and its state fence",
            path,
        )
    artifact = expect_object(peer_insights, path)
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
        artifact["schema_version"] != PEER_INSIGHTS_SCHEMA_VERSION
        or artifact["kind"] != "peer-insights"
    ):
        fail("claim requires a browser-qa-memory/v3 peer-insights artifact", path)
    verify_artifact_seal(artifact, path)
    accepted_digest = expect_digest(
        accepted_peer_insights_digest, "accepted_peer_insights_digest"
    )
    if accepted_digest != artifact["content_digest"]:
        fail("accepted peer-insights digest does not match the artifact", path)
    state_fence = expect_digest(
        accepted_peer_insights_state_digest,
        "accepted_peer_insights_state_digest",
    )
    if state_fence != state["content_digest"]:
        fail("peer-insights acceptance is stale for the current state", path)
    if artifact["run_id"] != state["run_id"]:
        fail("peer insights belong to a different run", f"{path}.run_id")
    if artifact["plan_digest"] != state["plan_digest"]:
        fail("peer insights are bound to a different plan", f"{path}.plan_digest")
    if artifact["target_assignment_id"] != assignment["assignment_id"]:
        fail("peer insights target a different assignment", f"{path}.target_assignment_id")
    source_ids = expect_id_list(
        artifact["source_assignment_ids"], f"{path}.source_assignment_ids", nonempty=True
    )
    if source_ids != dependencies:
        fail(
            "peer insights must name exactly the direct knowledge dependencies",
            f"{path}.source_assignment_ids",
        )
    if (
        expect_int(artifact["target_wave"], f"{path}.target_wave", minimum=1)
        != assignment["knowledge_wave"]
    ):
        fail("peer insights target a stale or incorrect knowledge wave", path)
    if artifact["namespace"] is not None:
        expect_object(artifact["namespace"], f"{path}.namespace")
    expect_digest(artifact["session_digest"], f"{path}.session_digest")
    expect_string(artifact["as_of"], f"{path}.as_of")
    expect_string(artifact["evaluated_at"], f"{path}.evaluated_at")
    classification = expect_object(
        artifact["classification_authority"],
        f"{path}.classification_authority",
    )
    expect_keys(
        classification,
        f"{path}.classification_authority",
        required={
            "console",
            "runtime_observations_digest",
            "observation_triage_digest",
        },
    )
    if artifact["authority"] != "advisory-only":
        fail("peer insights must remain advisory", f"{path}.authority")
    if expect_bool(
        artifact["satisfies_current_run_evidence"],
        f"{path}.satisfies_current_run_evidence",
    ):
        fail("peer insights cannot satisfy current-run evidence", path)
    assignments = {item["assignment_id"]: item for item in state["assignment_locks"]}
    target_case_ids = set(
        expect_id_list(
            artifact["target_case_ids"], f"{path}.target_case_ids", nonempty=True
        )
    )
    predecessor_rows = expect_list(
        artifact["predecessor_authority"],
        f"{path}.predecessor_authority",
        nonempty=True,
    )
    predecessor_ids: list[str] = []
    for index, raw in enumerate(predecessor_rows):
        row_path = f"{path}.predecessor_authority[{index}]"
        row = expect_object(raw, row_path)
        expect_keys(
            row,
            row_path,
            required={
                "source_assignment_id", "source_wave", "attempt_lineage_id",
                "source_packet_digest", "source_handoff_digest",
                "validation_receipt_digest", "observed_at",
            },
        )
        source_id = expect_stable_id(
            row["source_assignment_id"], f"{row_path}.source_assignment_id"
        )
        source = assignments.get(source_id)
        if source is None or source_id not in dependencies:
            fail("predecessor authority names a non-dependency", row_path)
        if expect_int(row["source_wave"], f"{row_path}.source_wave", minimum=0) != source["knowledge_wave"]:
            fail("predecessor authority source wave is stale", row_path)
        expect_stable_id(row["attempt_lineage_id"], f"{row_path}.attempt_lineage_id")
        for field in (
            "source_packet_digest", "source_handoff_digest", "validation_receipt_digest"
        ):
            expect_digest(row[field], f"{row_path}.{field}")
        expect_string(row["observed_at"], f"{row_path}.observed_at")
        predecessor_ids.append(source_id)
    if predecessor_ids != dependencies:
        fail("predecessor authority must exactly cover direct dependencies", path)
    insights = expect_list(artifact["insights"], f"{path}.insights")
    for index, row in enumerate(insights):
        _validate_peer_insight_row(
            row,
            assignments=assignments,
            target=assignment,
            target_case_ids=target_case_ids,
            path=f"{path}.insights[{index}]",
        )
    for dependency_id in dependencies:
        _completed_dependency_release_sequence(state, dependency_id, path)
    return {
        "peer_insights_digest": accepted_digest,
        "peer_insights_accepted_state_digest": state_fence,
    }


def validate_state_knowledge_bindings(
    document: Mapping[str, Any],
    assignments: list[dict[str, Any]],
    lineages: Mapping[str, dict[str, Any]],
    path: str,
) -> None:
    """Cross-check plan-derived locks, claim events, and immutable lineage bindings."""

    assignment_by_id = {item["assignment_id"]: item for item in assignments}
    events = document["claim_history"]
    peer_digests: set[str] = set()
    for lineage_id, lineage in lineages.items():
        assignment = assignment_by_id[lineage["assignment_id"]]
        lineage_path = f"{path}.attempt_lineages.{lineage_id}"
        for field in ("knowledge_wave", "knowledge_depends_on_assignment_ids"):
            if lineage[field] != assignment[field]:
                fail("lineage knowledge binding does not match its assignment lock", f"{lineage_path}.{field}")
        dependencies = assignment["knowledge_depends_on_assignment_ids"]
        peer_digest = lineage.get("peer_insights_digest")
        state_fence = lineage.get("peer_insights_accepted_state_digest")
        if dependencies:
            if peer_digest is None or state_fence is None:
                fail("knowledge-dependent lineage is missing its peer-insights binding", lineage_path)
            if peer_digest in peer_digests:
                fail("one peer-insights artifact cannot bind multiple lineages", lineage_path)
            peer_digests.add(peer_digest)
        elif peer_digest is not None or state_fence is not None:
            fail("independent lineage cannot carry peer-insights authority", lineage_path)
        requested_events = [
            _claim_requested_event(
                events,
                assignment_id=lineage["assignment_id"],
                claim_id=segment["claim_id"],
                path=lineage_path,
            )
            for segment in lineage["segments"]
        ]
        for event in requested_events:
            if event.get("peer_insights_digest") != peer_digest:
                fail("claim request does not match its lineage peer-insights digest", lineage_path)
            if event.get("peer_insights_accepted_state_digest") != state_fence:
                fail("claim request does not match its lineage state fence", lineage_path)
        if dependencies:
            target_sequence = requested_events[0]["sequence"]
            for dependency_id in dependencies:
                source = assignment_by_id[dependency_id]
                if source["knowledge_wave"] >= assignment["knowledge_wave"]:
                    fail("knowledge dependency must be in an earlier wave", lineage_path)
                release_sequence = _completed_dependency_release_sequence(
                    document, dependency_id, lineage_path
                )
                if release_sequence >= target_sequence:
                    fail("knowledge dependency completed after the target claim began", lineage_path)
