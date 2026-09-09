"""Stable-run and browser-orchestration CLI handlers."""
from __future__ import annotations

from typing import Any, Callable

from ..constants import SCHEMA_VERSION
from ..core import (
    EXIT_OK,
    EXIT_USAGE,
    HarnessError,
    atomic_write_json,
    canonical_json,
    document_digest,
    expect_list,
    fail,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from ..memory import validate_memory_artifact
from ..orchestration import (
    build_browser_bootstrap_decision,
    initialize_reference_set_layout,
    initialize_run_layout,
    advance_browser_claim,
    bind_browser_session_alias,
    build_initial_orchestration_state,
    complete_browser_call,
    persist_browser_call_after,
    persist_browser_call_before,
    reduce_next_action,
    validate_run_layout,
    start_browser_call,
    transition_to_lead_fallback,
)
from ..planning.escalation import escalate_delegated_model_rejection
from ..planning.plan import validate_plan
from ..planning.routing import (
    build_agent_packet_index,
    build_agent_packets,
    validate_agent_packet,
)
from ..execution.observations import build_observation_log, validate_observation_log
from ..tickets.screenshots import build_screenshot_outcomes

Emit = Callable[[Any], None]

__all__ = [
    "agent_packets",
    "advance_claim",
    "bind_browser_alias",
    "browser_bootstrap_preflight",
    "complete_call",
    "init_reference_set",
    "init_run",
    "init_orchestration",
    "lead_fallback",
    "model_capability_escalate",
    "persist_browser_call",
    "run_status",
    "screenshot_outcomes",
    "start_call",
    "validated_run_dir",
]


def validated_run_dir(run_dir: Any) -> tuple[Any, str]:
    resolved = run_dir.resolve()
    run_id = resolved.name
    validate_run_layout(resolved.parents[2], run_id)
    return resolved, run_id


def _require_plan_run(plan: dict[str, Any], run_id: str) -> None:
    if plan["run_id"] != run_id:
        raise HarnessError(
            EXIT_USAGE,
            "RUN_DIRECTORY_MISMATCH",
            "the plan run_id must match the canonical --run-dir",
        )


def agent_packets(args: Any, emit: Emit) -> int:
    """Write only isolated specialist packets into a validated stable run."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(args.plan), "plan:$")
    _require_plan_run(plan, run_id)
    memory_selection = (
        validate_memory_artifact(
            read_json(args.memory_selection), "memory-selection", plan=plan
        )
        if args.memory_selection
        else None
    )
    packet_set = build_agent_packets(plan, memory_selection)
    packets_dir = run_dir / "packets"
    for packet in packet_set["packets"]:
        atomic_write_json(
            packets_dir / packet["assignment_id"] / "packet.json", packet
        )
    index_path = packets_dir / "index.json"
    atomic_write_json(index_path, build_agent_packet_index(plan, packet_set))
    emit({
        "ok": True,
        "command": "agent-packets",
        "packet_index": str(index_path),
        "packets": len(packet_set["packets"]),
        "blocked_cases": packet_set["cost_proxy"]["blocked_case_count"],
    })
    return EXIT_OK


def init_reference_set(args: Any, emit: Emit) -> int:
    paths = initialize_reference_set_layout(
        args.workspace_root, args.reference_set_id
    )
    emit({
        "ok": True,
        "command": "init-reference-set",
        "reference_set_id": args.reference_set_id,
        "reference_set_dir": str(paths["reference_set_dir"]),
    })
    return EXIT_OK


def init_run(args: Any, emit: Emit) -> int:
    paths = initialize_run_layout(args.workspace_root, args.run_id)
    observation_path = paths["observations"] / "runtime-observations.json"
    expected = build_observation_log(args.run_id)
    if observation_path.exists():
        validate_observation_log(read_json(observation_path), args.run_id)
    else:
        atomic_write_json(observation_path, expected)
    emit({
        "ok": True,
        "command": "init-run",
        "run_id": args.run_id,
        "run_dir": str(paths["run_dir"]),
        "runtime_observations": str(observation_path),
    })
    return EXIT_OK


def _canonical_state_path(run_dir: Any) -> Any:
    return run_dir / "orchestration" / "state.json"


def _bootstrap_path(run_dir: Any) -> Any:
    return run_dir / "orchestration" / "browser-bootstrap.json"


def browser_bootstrap_preflight(args: Any, emit: Emit) -> int:
    """Seal the browser handoff capability decision before orchestration initialization."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    if _canonical_state_path(run_dir).exists():
        fail("browser bootstrap preflight must precede orchestration initialization", str(run_dir))
    plan = validate_plan(read_json(args.plan), "plan:$")
    _require_plan_run(plan, run_id)
    decision = build_browser_bootstrap_decision(
        run_id=run_id,
        plan_digest=document_digest(plan),
        observation=read_json(args.input),
    )
    output = _bootstrap_path(run_dir)
    if output.exists() and canonical_json(read_json(output)) != canonical_json(decision):
        fail("browser bootstrap decision is immutable", str(output))
    atomic_write_json(output, decision)
    emit(
        {
            "ok": True,
            "command": "browser-bootstrap-preflight",
            "browser_execution_mode": decision["browser_execution_mode"],
            "degraded_reasons": decision["degraded_reasons"],
            "output": str(output),
        }
    )
    return EXIT_OK


def _load_packets(run_dir: Any, plan: dict[str, Any]) -> dict[str, dict[str, Any]]:
    index_path = run_dir / "packets" / "index.json"
    index = read_json(index_path)
    verify_artifact_seal(index, "packet-index:$")
    if (
        index.get("kind") != "agent-packet-index"
        or index.get("run_id") != plan["run_id"]
        or index.get("plan_digest") != document_digest(plan)
    ):
        fail("packet index is not bound to the current plan", "packet-index:$")
    packets: dict[str, dict[str, Any]] = {}
    for entry in index["entries"]:
        assignment_id = entry["assignment_id"]
        packet = validate_agent_packet(
            read_json(run_dir / "packets" / assignment_id / "packet.json"),
            plan,
            expected_assignment_id=assignment_id,
            path=f"packet:{assignment_id}",
        )
        if packet["content_digest"] != entry["packet_digest"]:
            fail("packet index digest does not match packet bytes", f"packet:{assignment_id}")
        packets[assignment_id] = packet
    return packets


def init_orchestration(args: Any, emit: Emit) -> int:
    """Initialize canonical state before any specialist browser operation."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(args.plan), "plan:$")
    _require_plan_run(plan, run_id)
    state_path = _canonical_state_path(run_dir)
    if state_path.exists():
        fail("orchestration state is already initialized", str(state_path))
    state = build_initial_orchestration_state(
        plan,
        read_json(args.input),
        _load_packets(run_dir, plan),
        read_json(_bootstrap_path(run_dir)) if _bootstrap_path(run_dir).exists() else None,
    )
    atomic_write_json(state_path, state)
    emit(
        {
            "ok": True,
            "command": "orchestration-init",
            "run_id": run_id,
            "state_digest": state["content_digest"],
            "output": str(state_path),
        }
    )
    return EXIT_OK


def _load_state(run_dir: Any, *, allow_open_final: bool = False) -> dict[str, Any]:
    from ..orchestration import validate_orchestration_state

    return validate_orchestration_state(
        read_json(_canonical_state_path(run_dir)), allow_open_final=allow_open_final
    )


def advance_claim(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    state = advance_browser_claim(
        _load_state(run_dir),
        event_type=args.event_type,
        assignment_id=args.assignment_id,
        claim_id=args.claim_id,
    )
    state_path = _canonical_state_path(run_dir)
    atomic_write_json(state_path, state)
    emit(
        {
            "ok": True,
            "command": "browser-claim-event",
            "event_type": args.event_type,
            "claim_id": args.claim_id,
            "state_digest": state["content_digest"],
            "output": str(state_path),
        }
    )
    return EXIT_OK


def bind_browser_alias(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    state = bind_browser_session_alias(_load_state(run_dir), read_json(args.input))
    state_path = _canonical_state_path(run_dir)
    atomic_write_json(state_path, state)
    emit(
        {
            "ok": True,
            "command": "browser-alias-bind",
            "state_digest": state["content_digest"],
            "output": str(state_path),
        }
    )
    return EXIT_OK


def start_call(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    state = start_browser_call(_load_state(run_dir), read_json(args.input))
    call_id = state["browser_calls"][-1]["before"]["call_id"]
    before_path = persist_browser_call_before(run_dir, state, call_id)
    state_path = _canonical_state_path(run_dir)
    atomic_write_json(state_path, state)
    emit(
        {
            "ok": True,
            "command": "browser-call-start",
            "call_id": call_id,
            "state_digest": state["content_digest"],
            "before_sidecar": str(before_path),
            "output": str(state_path),
        }
    )
    return EXIT_OK


def complete_call(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    state = complete_browser_call(
        _load_state(run_dir, allow_open_final=True), read_json(args.input)
    )
    call_id = state["browser_calls"][-1]["before"]["call_id"]
    after_path = persist_browser_call_after(run_dir, state, call_id)
    state_path = _canonical_state_path(run_dir)
    atomic_write_json(state_path, state)
    emit(
        {
            "ok": True,
            "command": "browser-call-complete",
            "call_id": call_id,
            "state_digest": state["content_digest"],
            "after_sidecar": str(after_path),
            "output": str(state_path),
        }
    )
    return EXIT_OK


def lead_fallback(args: Any, emit: Emit) -> int:
    """Atomically seal a failed specialist readiness call and open Lead readiness."""

    run_dir, _ = validated_run_dir(args.run_dir)
    source = read_json(args.input)
    state = transition_to_lead_fallback(
        _load_state(run_dir, allow_open_final=True), source
    )
    failed_call_id = source["failed_call_id"]
    lead_call_id = source["lead_readiness_call_id"]
    after_path = persist_browser_call_after(
        run_dir, state, failed_call_id, allow_open_final=True
    )
    before_path = persist_browser_call_before(run_dir, state, lead_call_id)
    state_path = _canonical_state_path(run_dir)
    atomic_write_json(state_path, state)
    emit(
        {
            "ok": True,
            "command": "browser-lead-fallback",
            "failed_call_id": failed_call_id,
            "lead_readiness_call_id": lead_call_id,
            "state_digest": state["content_digest"],
            "specialist_after_sidecar": str(after_path),
            "lead_before_sidecar": str(before_path),
            "output": str(state_path),
        }
    )
    return EXIT_OK


def model_capability_escalate(args: Any, emit: Emit) -> int:
    """Atomically record a pre-execution Luna rejection and authorized Terra retry."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    state_path = _canonical_state_path(run_dir)
    if state_path.exists():
        fail(
            "model capability escalation must occur before orchestration initialization and browser ownership",
            str(state_path),
        )
    plan = validate_plan(read_json(args.plan), "plan:$")
    _require_plan_run(plan, run_id)
    updated, block = escalate_delegated_model_rejection(plan, read_json(args.input))
    record = seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "model-capability-transition",
            "run_id": run_id,
            "plan_before_digest": document_digest(plan),
            "plan_after_digest": document_digest(updated),
            "capability_block": block,
        }
    )
    record_path = run_dir / "orchestration" / "model-capability-blocks" / f"{block['block_id']}.json"
    if record_path.exists() and canonical_json(read_json(record_path)) != canonical_json(record):
        fail("model capability transition record is immutable", str(record_path))
    atomic_write_json(record_path, record)
    atomic_write_json(args.out, updated)
    emit(
        {
            "ok": True,
            "command": "model-capability-escalate",
            "block_id": block["block_id"],
            "blocked_agent_id": block["agent_id"],
            "terra_agent_id": next(
                item["agent_id"]
                for item in updated["agent_assignments"]
                if item.get("escalation_of") == block["block_id"]
            ),
            "transition_record": str(record_path),
            "output": str(args.out),
            "next_command": "agent-packets",
        }
    )
    return EXIT_OK


def run_status(args: Any, emit: Emit) -> int:
    action = reduce_next_action(read_json(args.input))
    if args.out is not None:
        atomic_write_json(args.out, action)
    emit(action)
    return EXIT_OK


def screenshot_outcomes(args: Any, emit: Emit) -> int:
    records = expect_list(read_json(args.input), "screenshot-outcomes-input:$")
    outcomes = build_screenshot_outcomes(args.run_id, records)
    atomic_write_json(args.out, outcomes)
    emit({
        "ok": True,
        "command": "screenshot-outcomes",
        "run_id": outcomes["run_id"],
        "outcomes": len(outcomes["outcomes"]),
        "output": str(args.out),
    })
    return EXIT_OK


def persist_browser_call(args: Any, emit: Emit) -> int:
    writer = (
        persist_browser_call_before
        if args.command == "browser-call-before"
        else persist_browser_call_after
    )
    output = writer(args.run_dir, read_json(args.state), args.call_id)
    emit({
        "ok": True,
        "command": args.command,
        "call_id": args.call_id,
        "output": str(output),
    })
    return EXIT_OK
