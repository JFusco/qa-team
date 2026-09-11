"""Execution-phase action projections for the canonical run-next reducer."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import build_agent_identity, fail
from .attachment_lease import attachment_lease_input_path
from .run_next_contract import (
    build_run_next_action,
    command_argv,
    input_schema,
)

__all__ = [
    "active_assignment_action",
    "assignment_projection",
    "claim_command",
    "lineage_required_actor",
    "handoff_validation_action",
    "required_handoff_action",
]


def assignment_projection(
    lock: Mapping[str, Any], packet: Mapping[str, Any]
) -> dict[str, Any]:
    return {
        "assignment_id": lock["assignment_id"],
        "attempt_lineage_id": lock["attempt_lineage_id"],
        "knowledge_wave": lock["knowledge_wave"],
        "packet_digest": packet["content_digest"],
        "name": packet["name"],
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
        if state["browser_bootstrap"]["browser_execution_mode"] == "lead-owned-degraded":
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
    run_dir: Path, assignment_id: str, claim_id: str, event_type: str
) -> tuple[str, list[str]]:
    return command_argv(
        "browser-claim-event",
        "--run-dir", str(run_dir),
        "--event-type", event_type,
        "--assignment-id", assignment_id,
        "--claim-id", claim_id,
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
    assignment = assignment_projection(lock, packet)
    common_paths = {
        "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json",
        "orchestration-state": run_dir / "orchestration" / "state.json",
    }
    open_calls = [
        item
        for item in state["browser_calls"]
        if item["before"]["attempt_lineage_id"] == lineage["attempt_lineage_id"]
        and "after" not in item
    ]
    if open_calls:
        before = open_calls[0]["before"]
        call_id = before["call_id"]
        execution_action = before.get("execution_action")
        if execution_action is None:
            from ..core import fail

            fail(
                "canonical run-next cannot complete an uncompiled browser call",
                "orchestration-state:$.browser_calls",
            )
        input_path = run_dir / "orchestration" / "inputs" / f"{call_id}.result.json"
        command, argv = command_argv(
            "browser-call-complete",
            "--run-dir", str(run_dir),
            "--input", str(input_path),
        )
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
                [
                    "call_id", "evidence_ids", "executor", "executor_agent_id",
                    "executor_role", "mutation_outcome", "observed", "status",
                    *(
                        ["accessibility"]
                        if execution_action["action"] == "accessibility-readiness"
                        else []
                    ),
                ],
            ),
            execution_action=execution_action,
        )
    transitions = {
        "claim-requested": ("claim-grant-required", "claim-granted"),
        "claim-granted": ("claim-accept-required", "claim-accepted"),
        "release-requested": ("release-confirm-required", "release-confirmed"),
    }
    if latest in transitions:
        reason, event_type = transitions[latest]
        command, argv = claim_command(
            run_dir, lock["assignment_id"], claim_id, event_type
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
    attempted = [
        pair["before"].get("execution_action", {}).get("action_id")
        for pair in lineage_calls
        if "lead_fallback_of_call_id" not in pair["before"]
    ]
    if any(item is None for item in attempted):
        from ..core import fail

        fail(
            "canonical run-next found an uncompiled browser call",
            "orchestration-state:$.browser_calls",
        )
    failed = bool(lineage_calls) and lineage_calls[-1].get("after", {}).get("status") != "completed"
    exhausted = len(attempted) == len(queue["actions"])
    if latest == "accessibility-verified" and exhausted:
        command, argv = claim_command(
            run_dir, lock["assignment_id"], claim_id, "release-requested"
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
            "failed browser execution blocks release before the canonical queue is exhausted",
            "orchestration-state:$.browser_calls",
        )
    if exhausted:
        from ..core import fail

        fail(
            "exhausted execution queue has not reached releasable claim state",
            "orchestration-state:$.claim_history",
        )
    next_action = queue["actions"][len(attempted)]
    if attachment_lease_status != "current":
        input_path = attachment_lease_input_path(
            run_dir, state, lock["assignment_id"]
        )
        receipt_path = run_dir / "orchestration" / "attachment-leases"
        command, argv = command_argv(
            "browser-attachment-lease",
            "--run-dir", str(run_dir),
            "--input", str(input_path),
            "--evaluated-at", evaluated_at,
        )
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="input-required",
            reason_code=(
                "browser-attachment-lease-renewal-required"
                if attachment_lease_status == "expired"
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
