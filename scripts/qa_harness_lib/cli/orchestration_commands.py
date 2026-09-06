"""Stable-run and browser-orchestration CLI handlers."""
from __future__ import annotations

from typing import Any, Callable

from ..core import EXIT_OK, EXIT_USAGE, HarnessError, atomic_write_json, expect_list, read_json
from ..memory import validate_memory_artifact
from ..orchestration import (
    initialize_reference_set_layout,
    initialize_run_layout,
    persist_browser_call_after,
    persist_browser_call_before,
    reduce_next_action,
    validate_run_layout,
)
from ..planning.plan import validate_plan
from ..planning.routing import build_agent_packet_index, build_agent_packets
from ..execution.observations import build_observation_log, validate_observation_log
from ..tickets.screenshots import build_screenshot_outcomes

Emit = Callable[[Any], None]

__all__ = [
    "agent_packets",
    "init_reference_set",
    "init_run",
    "persist_browser_call",
    "run_status",
    "screenshot_outcomes",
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
