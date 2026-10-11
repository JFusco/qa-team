"""Attempt-lineage consolidation and bounded browser recovery policy."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    SCHEMA_VERSION,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    validate_action_observation,
    verify_artifact_seal,
)
from ..planning.execution import build_assignment_execution_queue
from .browser import ELIGIBLE_ACCESS_INTERRUPTION_REASONS
from .queue_progress import is_repeat_safe_interruption, project_execution_queue, readonly_lead_interruption

__all__ = [
    "derive_handoff_execution_proof",
    "validate_attempt_lineages",
    "validate_execution_proof",
    "validate_handoff_terminal_segment",
    "validate_lead_takeover_authority",
    "validate_recovery_policy",
]


SEGMENT_STATUSES = {"active", "completed", "timed-out", "interrupted", "blocked"}
CALL_STATUSES = {"completed", "error", "timed-out", "interrupted"}
EXPECTATION_OUTCOMES = {"matched", "mismatched"}


def _validate_segment(raw: Any, path: str) -> dict[str, Any]:
    segment = expect_object(raw, path)
    expect_keys(
        segment,
        path,
        required={
            "segment_id",
            "executor_agent_id",
            "role",
            "browser_resource_id",
            "claim_id",
            "lease_generation",
            "status",
        },
        optional={"termination_confirmed"},
    )
    for field in ("segment_id", "executor_agent_id", "browser_resource_id", "claim_id"):
        expect_stable_id(segment[field], f"{path}.{field}")
    expect_enum(segment["role"], f"{path}.role", {"specialist", "lead"})
    expect_int(segment["lease_generation"], f"{path}.lease_generation", minimum=1)
    expect_enum(segment["status"], f"{path}.status", SEGMENT_STATUSES)
    if "termination_confirmed" in segment:
        expect_bool(segment["termination_confirmed"], f"{path}.termination_confirmed")
    return segment


def _validate_lineage(raw: Any, path: str) -> dict[str, Any]:
    lineage = expect_object(raw, path)
    expect_keys(
        lineage,
        path,
        required={
            "attempt_lineage_id",
            "assignment_id",
            "specialist_agent_id",
            "lead_agent_id",
            "browser_resource_id",
            "knowledge_wave",
            "knowledge_depends_on_assignment_ids",
            "segments",
        },
        optional={
            "handoff_tip_id",
            "cleanup_artifact_id",
            "peer_insights_digest",
            "peer_insights_accepted_state_digest",
        },
    )
    for field in (
        "attempt_lineage_id",
        "assignment_id",
        "specialist_agent_id",
        "lead_agent_id",
        "browser_resource_id",
    ):
        expect_stable_id(lineage[field], f"{path}.{field}")
    if lineage["specialist_agent_id"] == lineage["lead_agent_id"]:
        fail("specialist and Lead must be different executors", path)
    if "handoff_tip_id" in lineage:
        expect_stable_id(lineage["handoff_tip_id"], f"{path}.handoff_tip_id")
    if "cleanup_artifact_id" in lineage:
        expect_stable_id(lineage["cleanup_artifact_id"], f"{path}.cleanup_artifact_id")
    knowledge_wave = expect_int(
        lineage["knowledge_wave"], f"{path}.knowledge_wave", minimum=0
    )
    knowledge_dependencies = expect_id_list(
        lineage["knowledge_depends_on_assignment_ids"],
        f"{path}.knowledge_depends_on_assignment_ids",
    )
    if knowledge_dependencies != sorted(knowledge_dependencies):
        fail(
            "knowledge dependencies must be sorted deterministically",
            f"{path}.knowledge_depends_on_assignment_ids",
        )
    peer_fields = {
        "peer_insights_digest",
        "peer_insights_accepted_state_digest",
    }
    present_peer_fields = peer_fields & set(lineage)
    if knowledge_dependencies:
        if knowledge_wave < 1:
            fail("knowledge-dependent lineage must be in a later wave", f"{path}.knowledge_wave")
        if present_peer_fields != peer_fields:
            fail("knowledge-dependent lineage requires an exact peer-insights binding", path)
        for field in sorted(peer_fields):
            expect_digest(lineage[field], f"{path}.{field}")
    elif present_peer_fields:
        fail("independent lineage cannot carry peer-insights authority", path)
    segments = [
        _validate_segment(raw_segment, f"{path}.segments[{index}]")
        for index, raw_segment in enumerate(expect_list(lineage["segments"], f"{path}.segments", nonempty=True))
    ]
    if len(segments) > 2:
        fail("an attempt lineage may contain only specialist and optional Lead segments", f"{path}.segments")
    first = segments[0]
    specialist_first = (
        first["role"] == "specialist"
        and first["executor_agent_id"] == lineage["specialist_agent_id"]
    )
    degraded_lead_first = (
        len(segments) == 1
        and first["role"] == "lead"
        and first["executor_agent_id"] == lineage["lead_agent_id"]
    )
    if not specialist_first and not degraded_lead_first:
        fail(
            "the first segment must be the specialist or an explicit Lead-only degraded execution",
            f"{path}.segments[0]",
        )
    if first["browser_resource_id"] != lineage["browser_resource_id"]:
        fail("lineage segments must retain one browser resource", f"{path}.segments[0].browser_resource_id")
    if len(segments) == 2:
        lead = segments[1]
        if first["status"] not in {"timed-out", "interrupted"}:
            fail("Lead takeover requires an interrupted or timed-out specialist segment", f"{path}.segments[0].status")
        if lead["role"] != "lead" or lead["executor_agent_id"] != lineage["lead_agent_id"]:
            fail("the takeover segment must belong to the Lead", f"{path}.segments[1]")
        if lead["browser_resource_id"] != lineage["browser_resource_id"]:
            fail("Lead takeover must retain the same browser resource", f"{path}.segments[1].browser_resource_id")
        if lead["lease_generation"] <= first["lease_generation"]:
            fail("Lead takeover requires a freshly fenced claim generation", f"{path}.segments[1].lease_generation")
        if lead["claim_id"] == first["claim_id"]:
            fail("Lead takeover requires a new claim handshake", f"{path}.segments[1].claim_id")
        if first.get("termination_confirmed") is not True:
            fail(
                "Lead takeover requires confirmed specialist termination",
                f"{path}.segments[0].termination_confirmed",
            )
    lineage["segments"] = segments
    return lineage


def validate_attempt_lineages(
    value: Any, path: str = "attempt_lineages"
) -> dict[str, dict[str, Any]]:
    """Enforce one assignment, handoff tip, and cleanup identity per lineage."""

    lineages: dict[str, dict[str, Any]] = {}
    assignment_ids: set[str] = set()
    segment_ids: set[str] = set()
    handoff_tips: set[str] = set()
    cleanup_ids: set[str] = set()
    # A freshly initialized orchestration state has assignment locks but no
    # attempt lineage until the assigned specialist requests its real browser
    # claim.  Once requested, every lineage still requires a non-empty segment.
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        lineage = _validate_lineage(raw, item_path)
        lineage_id = lineage["attempt_lineage_id"]
        if lineage_id in lineages:
            fail("duplicate attempt_lineage_id", f"{item_path}.attempt_lineage_id")
        if lineage["assignment_id"] in assignment_ids:
            fail("an assignment may have only one attempt lineage", f"{item_path}.assignment_id")
        assignment_ids.add(lineage["assignment_id"])
        for segment_index, segment in enumerate(lineage["segments"]):
            if segment["segment_id"] in segment_ids:
                fail("duplicate executor segment_id", f"{item_path}.segments[{segment_index}].segment_id")
            segment_ids.add(segment["segment_id"])
        handoff_tip = lineage.get("handoff_tip_id")
        if handoff_tip is not None and handoff_tip in handoff_tips:
            fail("handoff tips cannot be shared across lineages", f"{item_path}.handoff_tip_id")
        if handoff_tip is not None:
            handoff_tips.add(handoff_tip)
        cleanup_id = lineage.get("cleanup_artifact_id")
        if cleanup_id is not None and cleanup_id in cleanup_ids:
            fail("cleanup identities cannot be shared across lineages", f"{item_path}.cleanup_artifact_id")
        if cleanup_id is not None:
            cleanup_ids.add(cleanup_id)
        lineages[lineage_id] = lineage
    return lineages


def validate_handoff_terminal_segment(
    orchestration_state: dict[str, Any],
    *,
    attempt_lineage_id: str,
    assignment_id: str,
    source_agent_id: str,
    path: str = "handoff_authority",
) -> dict[str, Any]:
    """Return the exact latest completed fenced segment authorized to hand off."""

    lineages = validate_attempt_lineages(
        orchestration_state["attempt_lineages"], "orchestration_state.attempt_lineages"
    )
    lineage = lineages.get(attempt_lineage_id)
    if lineage is None:
        fail("handoff references an unknown attempt lineage", f"{path}.attempt_lineage_id")
    if lineage["assignment_id"] != assignment_id:
        fail("handoff assignment does not match its attempt lineage", f"{path}.assignment_id")
    if "handoff_tip_id" not in lineage or "cleanup_artifact_id" not in lineage:
        fail(
            "accepted handoff requires stable lineage handoff and cleanup identities",
            path,
        )
    latest = lineage["segments"][-1]
    if latest["executor_agent_id"] != source_agent_id or latest["status"] != "completed":
        fail(
            "handoff source is not the latest completed fenced lineage segment",
            path,
        )
    calls = [
        pair
        for pair in orchestration_state["browser_calls"]
        if pair["before"]["attempt_lineage_id"] == attempt_lineage_id
        and pair["before"]["assignment_id"] == assignment_id
        and pair["before"]["resource_id"] == latest["browser_resource_id"]
        and pair["before"]["owner_agent_id"] == latest["executor_agent_id"]
        and pair["before"]["claim_id"] == latest["claim_id"]
        and pair["before"]["lease_generation"] == latest["lease_generation"]
    ]
    if not calls or any(pair.get("after") is None for pair in calls):
        fail("handoff requires a closed latest browser-call segment", path)
    readiness = [
        pair
        for pair in calls
        if pair["before"]["operation_kind"] == "accessibility-readiness"
        and pair["after"]["status"] == "completed"
        and pair["after"].get("accessibility") is not None
    ]
    if len(readiness) != 1:
        fail("handoff requires exactly one successful post-claim readiness call", path)
    operational = [
        pair
        for pair in calls
        if pair["before"]["operation_kind"] != "accessibility-readiness"
    ]
    if not operational:
        fail("handoff requires a completed product operation", path)
    terminal = operational[-1]["after"]
    if terminal["state_class"] == "authorized-intermediate":
        fail("handoff cannot terminate at an authorized intermediate state", path)
    return {
        "assignment_id": lineage["assignment_id"],
        "attempt_lineage_id": attempt_lineage_id,
        "executor_agent_id": latest["executor_agent_id"],
        "executor_role": latest["role"],
        "segment_id": latest["segment_id"],
        "browser_resource_id": latest["browser_resource_id"],
        "claim_id": latest["claim_id"],
        "lease_generation": latest["lease_generation"],
        "handoff_tip_id": lineage["handoff_tip_id"],
        "cleanup_artifact_id": lineage["cleanup_artifact_id"],
        "orchestration_state_digest": orchestration_state["content_digest"],
    }


def validate_execution_proof(
    value: Any, path: str = "browser-execution-proof:$"
) -> dict[str, Any]:
    """Validate the sealed projection joining compiled actions to browser results."""

    proof = expect_object(value, path)
    expect_keys(
        proof,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "plan_digest",
            "assignment_id",
            "attempt_lineage_id",
            "executor_agent_id",
            "segment_id",
            "execution_queue_digest",
            "action_results",
            "content_digest",
        },
    )
    if (
        proof["schema_version"] != SCHEMA_VERSION
        or proof["kind"] != "browser-execution-proof"
    ):
        fail("execution proof must use the current browser QA schema", path)
    for field in (
        "run_id",
        "assignment_id",
        "attempt_lineage_id",
        "executor_agent_id",
        "segment_id",
    ):
        expect_stable_id(proof[field], f"{path}.{field}")
    for field in ("plan_digest", "execution_queue_digest", "content_digest"):
        expect_digest(proof[field], f"{path}.{field}")
    rows = expect_list(
        proof["action_results"], f"{path}.action_results", nonempty=True
    )
    action_ids: set[str] = set()
    result_ids: set[str] = set()
    for index, raw in enumerate(rows):
        item_path = f"{path}.action_results[{index}]"
        row = expect_object(raw, item_path)
        expect_keys(
            row,
            item_path,
            required={
                "sequence",
                "case_id",
                "checkpoint_id",
                "action_id",
                "action_digest",
                "result_id",
                "result_digest",
                "status",
                "expectation_outcome",
                "observed",
                "evidence_ids",
            },
        )
        if (
            expect_int(row["sequence"], f"{item_path}.sequence", minimum=1)
            != index + 1
        ):
            fail(
                "execution proof action sequence must be contiguous",
                f"{item_path}.sequence",
            )
        for field in ("case_id", "checkpoint_id", "action_id", "result_id"):
            expect_stable_id(row[field], f"{item_path}.{field}")
        for field in ("action_digest", "result_digest"):
            expect_digest(row[field], f"{item_path}.{field}")
        expect_enum(row["status"], f"{item_path}.status", CALL_STATUSES)
        expect_enum(
            row["expectation_outcome"],
            f"{item_path}.expectation_outcome",
            EXPECTATION_OUTCOMES,
        )
        validate_action_observation(row["observed"], f"{item_path}.observed")
        evidence_ids = expect_id_list(
            row["evidence_ids"], f"{item_path}.evidence_ids"
        )
        if evidence_ids != sorted(evidence_ids):
            fail(
                "execution proof evidence IDs must be sorted",
                f"{item_path}.evidence_ids",
            )
        if row["action_id"] in action_ids:
            fail(
                "execution proof action IDs must be unique",
                f"{item_path}.action_id",
            )
        if row["result_id"] in result_ids:
            fail(
                "execution proof result IDs must be unique",
                f"{item_path}.result_id",
            )
        action_ids.add(row["action_id"])
        result_ids.add(row["result_id"])
    verify_artifact_seal(proof, path)
    return proof


def derive_handoff_execution_proof(
    orchestration_state: dict[str, Any],
    plan: Mapping[str, Any],
    *,
    attempt_lineage_id: str,
    assignment_id: str,
    source_agent_id: str,
    path: str = "handoff_execution_proof",
) -> dict[str, Any]:
    """Derive exact queue/action/result authority for one released handoff tip."""

    terminal = validate_handoff_terminal_segment(
        orchestration_state,
        attempt_lineage_id=attempt_lineage_id,
        assignment_id=assignment_id,
        source_agent_id=source_agent_id,
        path=path,
    )
    lock = next(
        (
            item
            for item in orchestration_state["assignment_locks"]
            if item["assignment_id"] == assignment_id
        ),
        None,
    )
    if lock is None:
        fail("execution proof references an unknown assignment lock", path)
    queue = build_assignment_execution_queue(plan, assignment_id, lock["case_ids"])
    if lock["execution_queue_digest"] != queue["content_digest"]:
        fail("execution proof assignment queue digest is stale", path)
    calls = [
        pair
        for pair in orchestration_state["browser_calls"]
        if pair["before"]["attempt_lineage_id"] == attempt_lineage_id
        and pair["before"]["assignment_id"] == assignment_id
        and pair["before"]["resource_id"] == terminal["browser_resource_id"]
    ]
    if any("execution_action" not in pair["before"] for pair in calls):
        fail(
            "handoff execution proof requires only packet-compiled browser calls",
            path,
        )
    lineage = next(
        item for item in orchestration_state["attempt_lineages"]
        if item["attempt_lineage_id"] == attempt_lineage_id
    )
    for pair in calls:
        _segment_for_call(pair["before"], lineage, path)
    calls = list(project_execution_queue(calls, queue, path).effective_calls)
    if not readonly_lead_interruption(calls, queue) and (
        len(calls) != len(queue["actions"])
        or [pair["before"]["execution_action"] for pair in calls]
        != queue["actions"]
        or any(pair.get("after") is None for pair in calls)
    ):
        fail(
            "handoff execution proof requires the exact closed canonical queue",
            path,
            details={
                "expected_action_count": len(queue["actions"]),
                "received_action_count": len(calls),
            },
        )
    action_results = []
    for sequence, pair in enumerate(calls, start=1):
        before = pair["before"]
        after = pair["after"]
        action = before["execution_action"]
        if after.get("expectation_outcome") not in EXPECTATION_OUTCOMES:
            fail(
                "handoff execution proof requires a derived expectation outcome",
                f"{path}.action_results[{sequence - 1}]",
            )
        action_results.append(
            {
                "sequence": sequence,
                "case_id": action["case_id"],
                "checkpoint_id": action["checkpoint_id"],
                "action_id": action["action_id"],
                "action_digest": action["content_digest"],
                "result_id": after["call_id"],
                "result_digest": after["content_digest"],
                "status": after["status"],
                "expectation_outcome": after["expectation_outcome"],
                "observed": dict(after["observed"]),
                "evidence_ids": sorted(after["evidence_ids"]),
            }
        )
    proof = seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-execution-proof",
            "run_id": orchestration_state["run_id"],
            "plan_digest": document_digest(dict(plan)),
            "assignment_id": assignment_id,
            "attempt_lineage_id": attempt_lineage_id,
            "executor_agent_id": source_agent_id,
            "segment_id": terminal["segment_id"],
            "execution_queue_digest": queue["content_digest"],
            "action_results": action_results,
        }
    )
    return validate_execution_proof(proof, path)


def validate_lead_takeover_authority(
    value: Any,
    *,
    run_id: str,
    attempt_lineage_id: str,
    source_agent_id: str,
    orchestration_state: dict[str, Any] | None = None,
    path: str = "execution_authority",
) -> dict[str, Any]:
    """Bind a Lead-authored handoff to the latest fenced terminal lineage segment."""

    authority = expect_object(value, path)
    expect_keys(
        authority,
        path,
        required={
            "assignment_id",
            "attempt_lineage_id",
            "executor_agent_id",
            "executor_role",
            "segment_id",
            "browser_resource_id",
            "claim_id",
            "lease_generation",
            "handoff_tip_id",
            "cleanup_artifact_id",
            "orchestration_state_digest",
        },
    )
    for field in (
        "assignment_id",
        "attempt_lineage_id",
        "executor_agent_id",
        "segment_id",
        "browser_resource_id",
        "claim_id",
        "handoff_tip_id",
        "cleanup_artifact_id",
    ):
        expect_stable_id(authority[field], f"{path}.{field}")
    if expect_enum(authority["executor_role"], f"{path}.executor_role", {"lead"}) != "lead":
        fail("takeover handoff authority belongs only to the Lead", f"{path}.executor_role")
    expect_int(authority["lease_generation"], f"{path}.lease_generation", minimum=1)
    expect_digest(authority["orchestration_state_digest"], f"{path}.orchestration_state_digest")
    if authority["attempt_lineage_id"] != attempt_lineage_id:
        fail("takeover authority attempt lineage does not match the handoff", f"{path}.attempt_lineage_id")
    if authority["executor_agent_id"] != source_agent_id:
        fail("handoff source must name the actual Lead takeover executor", f"{path}.executor_agent_id")
    if orchestration_state is None:
        return authority
    if orchestration_state["run_id"] != run_id:
        fail("takeover orchestration run does not match the handoff", f"{path}.orchestration_state_digest")
    if authority["executor_agent_id"] != orchestration_state["lead_agent_id"]:
        fail("takeover executor is not the run Lead", f"{path}.executor_agent_id")
    expected = validate_handoff_terminal_segment(
        orchestration_state,
        attempt_lineage_id=attempt_lineage_id,
        assignment_id=authority["assignment_id"],
        source_agent_id=source_agent_id,
        path=path,
    )
    if expected["executor_role"] != "lead":
        fail("takeover handoff requires the latest fenced Lead segment", path)
    for field, expected_value in expected.items():
        # This records the origin snapshot. Unrelated lanes may advance after
        # acceptance; the fenced segment and exact execution proof stay binding.
        if field == "orchestration_state_digest":
            continue
        if authority[field] != expected_value:
            fail(f"takeover authority {field} does not match the latest lineage segment", f"{path}.{field}")
    return authority


def _segment_for_call(before: dict[str, Any], lineage: dict[str, Any], path: str) -> dict[str, Any]:
    matches = [
        segment
        for segment in lineage["segments"]
        if segment["executor_agent_id"] == before["owner_agent_id"]
        and segment["claim_id"] == before["claim_id"]
        and segment["lease_generation"] == before["lease_generation"]
        and segment["browser_resource_id"] == before["resource_id"]
    ]
    if len(matches) != 1:
        fail("browser call does not resolve to one fenced lineage segment", path)
    return matches[0]


def _requires_lead_fallback(
    pair: dict[str, Any],
    segment: dict[str, Any],
    *,
    specialist_recovery_used: bool,
) -> bool:
    if segment["role"] != "specialist" or pair["after"] is None:
        return False
    after = pair["after"]
    if pair["before"]["operation_kind"] == "access-recovery":
        return (
            not after.get("access_recovered", False)
            or after.get("reconciled_mutation_outcome") == "unknown"
        )
    if after["status"] != "completed" and after["state_class"] != "access-interruption":
        return True
    if after["state_class"] != "access-interruption":
        return False
    eligible = (
        after.get("interruption_reason") in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
        and after.get("worker_responsive") is True
    )
    return not eligible or specialist_recovery_used


def validate_recovery_policy(
    browser_calls: list[dict[str, Any]],
    lineages: dict[str, dict[str, Any]] | list[dict[str, Any]],
    path: str = "browser_calls",
    *,
    deferred_terminal_assignment_ids: set[str] | frozenset[str] | None = None,
) -> dict[str, dict[str, Any]]:
    """Enforce one same-worker access probe, then freshly claimed Lead takeover.

    The optional assignment set is reserved for aggregate state validation.  It
    permits the terminal specialist failure to exist only while another state
    machine proves that the affected assignment is still transitioning.  Direct
    callers remain fail-closed by default.
    """

    if deferred_terminal_assignment_ids is None:
        deferred_assignments: frozenset[str] = frozenset()
    elif not isinstance(deferred_terminal_assignment_ids, (set, frozenset)):
        fail(
            "deferred terminal recovery assignments must be a set",
            f"{path}.deferred_terminal_assignment_ids",
        )
    else:
        deferred_assignments = frozenset(
            expect_stable_id(
                assignment_id,
                f"{path}.deferred_terminal_assignment_ids",
            )
            for assignment_id in deferred_terminal_assignment_ids
        )

    lineage_map = (
        lineages
        if isinstance(lineages, dict)
        else validate_attempt_lineages(lineages, "attempt_lineages")
    )
    calls_by_lineage: dict[str, list[dict[str, Any]]] = {}
    for index, pair in enumerate(browser_calls):
        before = pair["before"]
        lineage = lineage_map.get(before["attempt_lineage_id"])
        if lineage is None:
            fail("browser call references an unknown attempt lineage", f"{path}[{index}].before.attempt_lineage_id")
        if before["assignment_id"] != lineage["assignment_id"]:
            fail("browser call assignment does not match its attempt lineage", f"{path}[{index}].before.assignment_id")
        _segment_for_call(before, lineage, f"{path}[{index}].before")
        calls_by_lineage.setdefault(before["attempt_lineage_id"], []).append(pair)
    summaries: dict[str, dict[str, Any]] = {}
    for lineage_id, calls in calls_by_lineage.items():
        ordered = sorted(calls, key=lambda pair: pair["before"]["sequence"])
        segments = lineage_map[lineage_id]["segments"]
        segment_positions = {
            segment["segment_id"]: index for index, segment in enumerate(segments)
        }
        last_segment_position = -1
        recovery_count = 0
        lead_retry_count = 0
        lead_fallback_observed = False
        for index, pair in enumerate(ordered):
            before = pair["before"]
            segment = _segment_for_call(before, lineage_map[lineage_id], f"{path}.{lineage_id}[{index}]")
            segment_position = segment_positions[segment["segment_id"]]
            if segment_position < last_segment_position:
                fail(
                    "browser calls cannot return to a fenced earlier executor segment",
                    f"{path}.{lineage_id}[{index}]",
                )
            last_segment_position = segment_position
            previous = ordered[index - 1] if index else None
            fallback_id = before.get("lead_fallback_of_call_id")
            if fallback_id is not None:
                prior_before = None if previous is None else previous["before"]
                prior_after = None if previous is None else previous["after"]
                if (
                    prior_before is None
                    or prior_after is None
                    or fallback_id != prior_before["call_id"]
                    or prior_after["state_class"] != "access-interruption"
                    or before["operation_kind"] != "accessibility-readiness"
                    or any(field in before for field in ("replay_of_call_id", "reconciles_call_id"))
                    or prior_before.get("execution_queue_digest")
                    != before.get("execution_queue_digest")
                ):
                    fail(
                        "Lead fallback readiness must follow the immediately preceding interrupted compiled action",
                        f"{path}.{lineage_id}[{index}].before.lead_fallback_of_call_id",
                    )
                original_readiness = next(
                    (candidate["before"].get("execution_action") for candidate in ordered[:index]
                     if candidate["before"]["operation_kind"] == "accessibility-readiness"),
                    None,
                )
                if (
                    original_readiness is None
                    or before.get("execution_action") != original_readiness
                    or (prior_before["operation_kind"] != "accessibility-readiness"
                        and not is_repeat_safe_interruption(previous))
                ):
                    fail("Lead fallback requires canonical readiness and a repeat-safe nonmutating interruption", f"{path}.{lineage_id}[{index}]")
            recovery_used_before_current = recovery_count == 1
            if before["operation_kind"] == "access-recovery":
                recovery_count += 1
                if recovery_count > 1:
                    fail("a specialist may perform only one access recovery per lineage", f"{path}.{lineage_id}[{index}]")
                if previous is None or previous["after"] is None:
                    fail("access recovery requires a preceding recorded interruption", f"{path}.{lineage_id}[{index}]")
                prior_after = previous["after"]
                eligible = (
                    prior_after["state_class"] == "access-interruption"
                    and prior_after.get("interruption_reason") in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
                    and prior_after.get("worker_responsive") is True
                )
                if not eligible or segment["role"] != "specialist":
                    fail("access recovery is allowed only for one eligible responsive specialist interruption", f"{path}.{lineage_id}[{index}]")
                prior_before = previous["before"]
                for field in ("owner_agent_id", "resource_id", "claim_id", "lease_generation"):
                    if before[field] != prior_before[field]:
                        fail("access recovery must retain the same worker, tab claim, and generation", f"{path}.{lineage_id}[{index}].before.{field}")
                if before.get("reconciles_call_id") != prior_before["call_id"]:
                    fail(
                        "access recovery must reconcile the immediately preceding interrupted call",
                        f"{path}.{lineage_id}[{index}].before.reconciles_call_id",
                    )
                if "replay_of_call_id" in before:
                    fail("access recovery cannot replay the interrupted product action", f"{path}.{lineage_id}[{index}].before.replay_of_call_id")
            if "replay_of_call_id" in before:
                lead_retry_count += 1
                if segment["role"] != "lead" or lead_retry_count > 1:
                    fail("only the Lead may perform one proven-safe action retry", f"{path}.{lineage_id}[{index}]")
            if previous is not None:
                prior_segment = _segment_for_call(
                    previous["before"], lineage_map[lineage_id], f"{path}.{lineage_id}[{index - 1}]"
                )
                prior_after = previous["after"]
                eligible_unused = (
                    prior_segment["role"] == "specialist"
                    and prior_after is not None
                    and prior_after["state_class"] == "access-interruption"
                    and prior_after.get("interruption_reason") in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
                    and prior_after.get("worker_responsive") is True
                    and recovery_count == 0
                )
                fallback_required = _requires_lead_fallback(
                    previous,
                    prior_segment,
                    specialist_recovery_used=recovery_used_before_current,
                )
                if eligible_unused and before["operation_kind"] != "access-recovery":
                    fail("eligible specialist interruption must use its one access recovery before takeover", f"{path}.{lineage_id}[{index}]")
                if fallback_required:
                    if segment["role"] != "lead" or before["operation_kind"] != "accessibility-readiness":
                        fail("failed or ineligible specialist recovery must transfer to Lead readiness", f"{path}.{lineage_id}[{index}]")
                    if before["lease_generation"] <= previous["before"]["lease_generation"]:
                        fail("Lead fallback requires a fresh fenced claim generation", f"{path}.{lineage_id}[{index}].before.lease_generation")
                    lead_fallback_observed = True
        terminal_pair = ordered[-1]
        terminal_segment = _segment_for_call(
            terminal_pair["before"],
            lineage_map[lineage_id],
            f"{path}.{lineage_id}[{len(ordered) - 1}]",
        )
        terminal_requires_fallback = _requires_lead_fallback(
            terminal_pair,
            terminal_segment,
            specialist_recovery_used=recovery_count == 1,
        )
        assignment_id = lineage_map[lineage_id]["assignment_id"]
        if (
            terminal_requires_fallback
            and assignment_id not in deferred_assignments
        ):
            fail(
                "failed, ineligible, or repeated specialist interruption requires Lead fallback",
                f"{path}.{lineage_id}[{len(ordered) - 1}]",
            )
        summaries[lineage_id] = {
            "specialist_access_recovery_used": recovery_count == 1,
            "lead_fallback_observed": lead_fallback_observed,
            "lead_safe_retry_used": lead_retry_count == 1,
        }
    return summaries
