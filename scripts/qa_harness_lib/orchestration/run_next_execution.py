"""Execution-phase action projections for the canonical run-next reducer."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import build_agent_identity, fail
from .attachment_lease import attachment_lease_covers_call, attachment_lease_input_path
from .lanes import assignment_lane_authority_digest, is_pending_binding_recovery
from .queue_progress import project_execution_queue, readonly_lead_interruption, terminal_interruption_not_applied
from .run_next_contract import (
    build_run_next_action,
    command_argv,
    input_schema,
)

__all__ = [
    "active_assignment_action",
    "assignment_projection",
    "browser_binding_open_action",
    "browser_binding_resume_action",
    "browser_binding_revocation_action",
    "claim_command",
    "lineage_required_actor",
    "lead_fallback_action",
    "handoff_validation_action",
    "required_handoff_action",
]


_BINDING_ATTESTATION_FIELDS = [
    "assignment_id",
    "assignment_role",
    "assignment_title",
    "attestation_method",
    "attestation_sequence",
    "binding_generation",
    "binding_id",
    "browser_identity",
    "browser_resource_id",
    "evidence_ids",
    "executor_role",
    "executor_title",
    "lease_expires_at",
    "observed_at",
    "provider_attestation_digest",
    "provider_tab_id",
    "readable_probe",
    "roster_slot",
    "run_id",
    "status",
    "tab_id_source",
    "worker_ref_digest",
]

_BINDING_REVOCATION_FIELDS = [
    "assignment_id",
    "binding_generation",
    "binding_id",
    "evidence_ids",
    "observed_at",
    "provider_attestation_digest",
    "reason",
    "run_id",
    "status",
]

_LEAD_FALLBACK_FIELDS = [
    "assignment_id",
    "attachment_lease",
    "evaluated_at",
    "evidence_ids",
    "failed_call_id",
    "interruption_reason",
    "lead_claim_id",
    "lead_readiness_call_id",
    "observed",
    "status",
    "worker_responsive",
]


def assignment_projection(
    lock: Mapping[str, Any], packet: Mapping[str, Any]
) -> dict[str, Any]:
    return {
        "assignment_id": lock["assignment_id"],
        "attempt_lineage_id": lock["attempt_lineage_id"],
        "execution_wave": lock["execution_wave"],
        "knowledge_wave": lock["knowledge_wave"],
        "packet_digest": packet["content_digest"],
        "title": packet["title"],
        "roster_slot": packet["roster_slot"],
        "task_label": packet["task_label"],
        "role": packet["roles"][0],
    }


def lineage_required_actor(
    state: Mapping[str, Any],
    lock: Mapping[str, Any],
    packet: Mapping[str, Any],
) -> dict[str, Any]:
    lineage = next(
        (
            item
            for item in state["attempt_lineages"]
            if item["attempt_lineage_id"] == lock["attempt_lineage_id"]
        ),
        None,
    )
    if lineage is None:
        lane = next(
            item
            for item in state["assignment_lanes"]
            if item["assignment_id"] == lock["assignment_id"]
        )
        if lane["execution_mode"] == "lead-owned-degraded":
            return dict(state["lead"])
        return build_agent_identity(packet["agent_id"], packet["roles"][0])
    segment = lineage["segments"][-1]
    if segment["role"] == "lead":
        return dict(state["lead"])
    if segment["executor_agent_id"] != packet["agent_id"]:
        fail(
            "active specialist segment does not match its roster assignment",
            "orchestration-state:$.attempt_lineages",
        )
    return build_agent_identity(packet["agent_id"], packet["roles"][0])


def claim_command(
    run_dir: Path,
    state: Mapping[str, Any],
    assignment_id: str,
    claim_id: str,
    event_type: str,
) -> tuple[str, list[str]]:
    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    return command_argv(
        "browser-claim-event",
        "--run-dir", str(run_dir),
        "--event-type", event_type,
        "--assignment-id", assignment_id,
        "--claim-id", claim_id,
        "--expected-lane-revision", str(lane["revision"]),
        "--expected-lane-digest",
        assignment_lane_authority_digest(state, assignment_id),
    )


def _lane_guard_argv(
    state: Mapping[str, Any], assignment_id: str
) -> list[str]:
    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    return [
        "--expected-lane-revision",
        str(lane["revision"]),
        "--expected-lane-digest",
        assignment_lane_authority_digest(state, assignment_id),
    ]


def _assignment_lane(
    state: Mapping[str, Any], assignment_id: str
) -> dict[str, Any]:
    return next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )


def _binding_actor(
    state: Mapping[str, Any], packet: Mapping[str, Any], lane: Mapping[str, Any]
) -> dict[str, Any]:
    if lane["execution_mode"] == "lead-owned-degraded":
        return dict(state["lead"])
    return build_agent_identity(packet["agent_id"], packet["roles"][0])


def browser_binding_open_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    state: dict[str, Any],
    lock: dict[str, Any],
    packet: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    """Require a sanitized provider open attestation before a worker claims work."""

    lane = _assignment_lane(state, lock["assignment_id"])
    if lane["status"] not in {"reserved", "fallback-pending"}:
        fail(
            "browser binding open requires a reserved assignment lane",
            "assignment_lane.status",
        )
    if lane["binding_id"] is not None:
        fail(
            "browser binding open requires an unbound assignment lane",
            "assignment_lane.binding_id",
        )
    input_path = (
        run_dir
        / "orchestration"
        / "inputs"
        / f"{lock['assignment_id']}.browser-binding-attestation.json"
    )
    command, argv = command_argv(
        "browser-binding-attest",
        "--run-dir",
        str(run_dir),
        "--input",
        str(input_path),
        *_lane_guard_argv(state, lock["assignment_id"]),
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="browser-binding-open-required",
        command=command,
        argv=argv,
        paths={
            "input": input_path,
            "orchestration-state": run_dir / "orchestration" / "state.json",
            "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json",
        },
        authorities=authorities,
        assignment=assignment_projection(lock, packet),
        required_actor=_binding_actor(state, packet, lane),
        required_input=input_schema(
            input_path,
            f"{SCHEMA_VERSION}#browser-binding-attestation",
            _BINDING_ATTESTATION_FIELDS,
        ),
    )


def browser_binding_resume_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    state: dict[str, Any],
    lock: dict[str, Any],
    packet: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    """Require the one fenced same-binding resume while a lane is recovering."""
    lane = _assignment_lane(state, lock["assignment_id"])
    if (
        not is_pending_binding_recovery(lane)
        or lane["execution_mode"] != "specialist-owned"
        or lane["open_call_id"] is not None or None in (lane["binding_id"], lane["binding_generation"])
        or lane["recovery_attempts"] != 1
    ):
        fail("browser binding resume requires the assignment's one fenced recovery attempt", "assignment_lane")
    input_path = run_dir / "orchestration" / "inputs" / (
        f"{lock['assignment_id']}.browser-binding-resume-attestation.json"
    )
    command, argv = command_argv(
        "browser-binding-attest",
        "--run-dir",
        str(run_dir),
        "--input",
        str(input_path),
        *_lane_guard_argv(state, lock["assignment_id"]),
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="browser-binding-resume-required",
        command=command,
        argv=argv,
        paths={
            "input": input_path,
            "orchestration-state": run_dir / "orchestration" / "state.json",
            "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json",
        },
        authorities=authorities,
        assignment=assignment_projection(lock, packet),
        required_actor=build_agent_identity(packet["agent_id"], packet["roles"][0]),
        required_input=input_schema(
            input_path,
            f"{SCHEMA_VERSION}#browser-binding-attestation",
            _BINDING_ATTESTATION_FIELDS,
        ),
    )


def browser_binding_revocation_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    state: dict[str, Any],
    lock: dict[str, Any],
    packet: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    """Require provider-confirmed revocation before assignment release."""

    lane = _assignment_lane(state, lock["assignment_id"])
    if lane["status"] != "active" or lane["binding_id"] is None:
        fail(
            "browser binding revocation requires an active bound lane",
            "assignment_lane",
        )
    input_path = (
        run_dir
        / "orchestration"
        / "inputs"
        / f"{lock['assignment_id']}.browser-binding-revocation.json"
    )
    command, argv = command_argv(
        "browser-binding-revoke",
        "--run-dir",
        str(run_dir),
        "--input",
        str(input_path),
        *_lane_guard_argv(state, lock["assignment_id"]),
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="browser-binding-revocation-required",
        command=command,
        argv=argv,
        paths={
            "input": input_path,
            "orchestration-state": run_dir / "orchestration" / "state.json",
            "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json",
        },
        authorities=authorities,
        assignment=assignment_projection(lock, packet),
        required_actor=_binding_actor(state, packet, lane),
        required_input=input_schema(
            input_path,
            f"{SCHEMA_VERSION}#browser-binding-revocation",
            _BINDING_REVOCATION_FIELDS,
        ),
    )


def lead_fallback_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    state: dict[str, Any],
    lock: dict[str, Any],
    packet: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
    failed_pair: dict[str, Any],
) -> dict[str, Any]:
    """Request the Lead claim transfer after revoke and fresh Lead attachment."""

    input_path = (
        run_dir
        / "orchestration"
        / "inputs"
        / f"{lock['assignment_id']}.lead-fallback.json"
    )
    command, argv = command_argv(
        "browser-lead-fallback",
        "--run-dir",
        str(run_dir),
        "--input",
        str(input_path),
        *_lane_guard_argv(state, lock["assignment_id"]),
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="lead-fallback-required",
        command=command,
        argv=argv,
        paths={
            "input": input_path,
            "orchestration-state": run_dir / "orchestration" / "state.json",
            "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json",
        },
        authorities=authorities,
        assignment=assignment_projection(lock, packet),
        required_actor=dict(state["lead"]),
        required_input=input_schema(
            input_path,
            f"{SCHEMA_VERSION}#browser-lead-fallback",
            _LEAD_FALLBACK_FIELDS,
        ),
    )


def _open_call_result_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    state: dict[str, Any],
    lock: dict[str, Any],
    before: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
    assignment: dict[str, Any],
    required_actor: dict[str, Any],
    common_paths: dict[str, Path],
) -> dict[str, Any]:
    execution_action = before.get("execution_action")
    if execution_action is None:
        fail(
            "canonical run-next cannot complete an uncompiled browser call",
            "orchestration-state:$.browser_calls",
        )
    call_id = before["call_id"]
    input_path = run_dir / "orchestration" / "inputs" / f"{call_id}.result.json"
    command, argv = command_argv(
        "browser-call-complete",
        "--run-dir",
        str(run_dir),
        "--input",
        str(input_path),
        *_lane_guard_argv(state, lock["assignment_id"]),
    )
    fields = [
        "call_id",
        "evidence_ids",
        "executor",
        "executor_agent_id",
        "executor_role",
        "mutation_outcome",
        "observed",
        "status",
    ]
    if execution_action["action"] == "accessibility-readiness":
        fields.append("accessibility")
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="browser-call-result-required",
        command=command,
        argv=argv,
        paths={**common_paths, "input": input_path},
        authorities=authorities,
        assignment=assignment,
        required_actor=required_actor,
        required_input=input_schema(
            input_path,
            f"{SCHEMA_VERSION}#browser-call-result",
            fields,
        ),
        execution_action=execution_action,
    )


def active_assignment_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    state: dict[str, Any],
    lock: dict[str, Any],
    packet: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
    attachment_lease_status: str,
    attachment_lease: dict[str, Any] | None,
) -> dict[str, Any]:
    lineage = next(
        item
        for item in state["attempt_lineages"]
        if item["assignment_id"] == lock["assignment_id"]
    )
    segment = lineage["segments"][-1]
    required_actor = lineage_required_actor(state, lock, packet)
    claim_id = segment["claim_id"]
    events = [item for item in state["claim_history"] if item["claim_id"] == claim_id]
    latest = events[-1]["event_type"]
    lane = _assignment_lane(state, lock["assignment_id"])
    assignment = assignment_projection(lock, packet)
    common_paths = {
        "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json",
        "orchestration-state": run_dir / "orchestration" / "state.json",
    }
    if lane["status"] == "fallback-pending":
        return browser_binding_open_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            state=state,
            lock=lock,
            packet=packet,
            authorities=authorities,
        )
    if is_pending_binding_recovery(lane):
        return browser_binding_resume_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            state=state,
            lock=lock,
            packet=packet,
            authorities=authorities,
        )
    open_calls = [
        item
        for item in state["browser_calls"]
        if item["before"]["attempt_lineage_id"] == lineage["attempt_lineage_id"]
        and "after" not in item
    ]
    if open_calls:
        return _open_call_result_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            state=state,
            lock=lock,
            before=open_calls[0]["before"],
            authorities=authorities,
            assignment=assignment,
            required_actor=required_actor,
            common_paths=common_paths,
        )
    transitions = {
        "claim-requested": ("claim-grant-required", "claim-granted"),
        "claim-granted": ("claim-accept-required", "claim-accepted"),
        "release-requested": ("release-confirm-required", "release-confirmed"),
    }
    if latest == "release-requested" and lane["binding_id"] is not None:
        return browser_binding_revocation_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            state=state,
            lock=lock,
            packet=packet,
            authorities=authorities,
        )
    if latest in transitions:
        reason, event_type = transitions[latest]
        command, argv = claim_command(
            run_dir, state, lock["assignment_id"], claim_id, event_type
        )
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="command",
            reason_code=reason,
            command=command,
            argv=argv,
            paths=common_paths,
            authorities=authorities,
            assignment=assignment,
            required_actor=required_actor,
        )
    lineage_calls = [
        pair
        for pair in state["browser_calls"]
        if pair["before"]["attempt_lineage_id"] == lineage["attempt_lineage_id"]
    ]
    queue = packet["execution_queue"]
    progress = project_execution_queue(lineage_calls, queue)
    failed = bool(lineage_calls) and lineage_calls[-1].get("after", {}).get("status") != "completed"
    exhausted = progress.next_action is None
    if (
        failed
        and lane["execution_mode"] == "lead-owned-degraded"
        and segment["role"] == "specialist"
    ):
        return lead_fallback_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            state=state,
            lock=lock,
            packet=packet,
            authorities=authorities,
            failed_pair=lineage_calls[-1],
        )
    lead_interruption = (
        failed
        and lane["execution_mode"] == "lead-owned-degraded"
        and segment["role"] == "lead"
        and (
            (exhausted and terminal_interruption_not_applied(lineage_calls[-1]))
            or readonly_lead_interruption(lineage_calls, queue)
        )
    )
    # Release the exact safe interruption without replaying its sealed failure.
    if latest == "accessibility-verified" and ((exhausted and not failed) or lead_interruption):
        command, argv = claim_command(
            run_dir,
            state,
            lock["assignment_id"],
            claim_id,
            "release-requested",
        )
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="command",
            reason_code="release-request-required",
            command=command,
            argv=argv,
            paths=common_paths,
            authorities=authorities,
            assignment=assignment,
            required_actor=required_actor,
        )
    if latest not in {"claim-accepted", "accessibility-verified"}:
        from ..core import fail

        fail("active assignment has no executable canonical claim state", "claim_history")
    if failed:
        from ..core import fail

        fail(
            "failed browser execution must be resolved before release",
            "orchestration-state:$.browser_calls",
        )
    if exhausted:
        from ..core import fail

        fail(
            "exhausted execution queue has not reached releasable claim state",
            "orchestration-state:$.claim_history",
        )
    next_action = progress.next_action
    renewal_required = attachment_lease_status == "expired" or (
        attachment_lease is not None
        and not attachment_lease_covers_call(
            attachment_lease,
            evaluated_at=evaluated_at,
            timeout_ms=next_action["timeout_ms"],
        )
    )
    if attachment_lease_status != "current" or renewal_required:
        input_path = attachment_lease_input_path(
            run_dir, state, lock["assignment_id"]
        )
        receipt_path = run_dir / "orchestration" / "attachment-leases"
        command, argv = command_argv(
            "browser-attachment-lease",
            "--run-dir", str(run_dir),
            "--input", str(input_path),
            "--evaluated-at", evaluated_at,
            *_lane_guard_argv(state, lock["assignment_id"]),
        )
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="input-required",
            reason_code=(
                "browser-attachment-lease-renewal-required"
                if renewal_required
                else "browser-attachment-lease-required"
            ),
            command=command,
            argv=argv,
            paths={
                **common_paths,
                "input": input_path,
                "attachment-lease": receipt_path,
            },
            authorities=authorities,
            assignment=assignment,
            required_actor=required_actor,
            required_input=input_schema(
                input_path,
                f"{SCHEMA_VERSION}#browser-attachment-lease-observation",
                [
                    "assignment_id", "attachment_verification",
                    "attestation_scope", "expires_at", "issued_at",
                    "lease_sequence", "packet_digest", "task_label",
                ],
            ),
            execution_action=next_action,
        )
    if attachment_lease is None:
        fail("current attachment lease status has no lease authority", "attachment_leases")
    command, argv = command_argv(
        "browser-call-start",
        "--run-dir", str(run_dir),
        "--action-id", next_action["action_id"],
        "--evaluated-at", evaluated_at,
        *_lane_guard_argv(state, lock["assignment_id"]),
    )
    paths = {
        **common_paths,
        "execution-queue": common_paths["packet"],
    }
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="browser-call-start-required",
        command=command,
        argv=argv,
        paths=paths,
        authorities=authorities,
        assignment=assignment,
        required_actor=required_actor,
        execution_action=next_action,
    )


def required_handoff_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    lock: dict[str, Any],
    packet: dict[str, Any],
    state: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    input_path = run_dir / "handoffs" / f"{lock['assignment_id']}.json"
    receipt_path = (
        run_dir / "orchestration" / "handoff-validations"
        / f"{lock['attempt_lineage_id']}.specialist.json"
    )
    command, argv = command_argv(
        "validate",
        "--kind", "handoff",
        "--input", str(input_path),
        "--plan", str(run_dir / "plan.json"),
        "--run-dir", str(run_dir),
        "--receipt-out", str(receipt_path),
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="handoff-required",
        command=command,
        argv=argv,
        paths={"handoff": input_path, "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json"},
        authorities=authorities,
        assignment=assignment_projection(lock, packet),
        required_actor=lineage_required_actor(state, lock, packet),
        required_input=input_schema(
            input_path,
            f"{SCHEMA_VERSION}#handoff",
            [
                "attempt_lineage_id", "cleanup", "executions", "findings",
                "kind", "packet_digest", "run_id", "schema_version", "source",
            ],
        ),
    )


def handoff_validation_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    lock: dict[str, Any],
    packet: dict[str, Any],
    handoff_path: Path,
    handoff: dict[str, Any],
    state: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    receipt_path = (
        run_dir / "orchestration" / "handoff-validations"
        / f"{handoff['attempt_lineage_id']}.specialist.json"
    )
    command, argv = command_argv(
        "validate",
        "--kind", "handoff",
        "--input", str(handoff_path),
        "--plan", str(run_dir / "plan.json"),
        "--run-dir", str(run_dir),
        "--receipt-out", str(receipt_path),
    )
    action_authorities = {
        **authorities,
        f"handoff-{lock['assignment_id']}": (handoff_path, handoff),
    }
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="handoff-validation-required",
        command=command,
        argv=argv,
        paths={"handoff": handoff_path, "receipt": receipt_path},
        authorities=action_authorities,
        assignment=assignment_projection(lock, packet),
        required_actor=lineage_required_actor(state, lock, packet),
    )
