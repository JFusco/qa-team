"""Stable-run and browser-orchestration CLI handlers."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from ..constants import SCHEMA_VERSION
from ..core import (
    EXIT_OK,
    EXIT_USAGE,
    HarnessError,
    atomic_write_json,
    canonical_json,
    document_digest,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from ..memory import (
    initialize_run_learning,
    load_plan_mapper_memory_recall,
    load_run_learning_session,
    recall_plan_memory,
)
from ..orchestration import (
    build_browser_bootstrap_decision,
    initialize_reference_set_layout,
    initialize_run_layout,
    OrchestrationMutation,
    OrchestrationStore,
    build_initial_orchestration_state,
    persist_browser_call_after,
    persist_browser_call_before,
    validate_run_layout,
    validate_browser_bootstrap_bindings,
)
from ..orchestration.scheduler import schedule_ready_assignments
from ..orchestration.run_next import reduce_run_next
from ..orchestration.run_next_snapshot import load_run_next_snapshot
from ..orchestration.run_next_batch import build_run_next_batch
from ..orchestration.mapper_execution import (
    load_mapper_packet_authority,
    require_mapper_execution_authority,
    validate_mapper_plan_result,
)
from ..planning.escalation import escalate_delegated_model_rejection
from ..planning.plan import validate_plan
from ..planning.compiler import compile_plan_assignments
from ..planning.routing import (
    build_agent_packet_index,
    build_agent_packets,
    validate_agent_packet,
)
from ..execution.observations import build_observation_log, validate_observation_log
from .browser_state_commands import (
    advance_claim,
    attest_browser_binding,
    bind_browser_alias,
    complete_call,
    lead_fallback,
    renew_attachment_lease,
    revoke_browser_binding,
    start_call,
)
from .authority import canonical_run_finalization_args
from .finalization_learning import rederive_persisted_final_report

Emit = Callable[[Any], None]

__all__ = [
    "agent_packets",
    "advance_claim",
    "bind_browser_alias",
    "attest_browser_binding",
    "browser_bootstrap_preflight",
    "renew_attachment_lease",
    "revoke_browser_binding",
    "complete_call",
    "init_reference_set",
    "init_run",
    "init_orchestration",
    "lead_fallback",
    "model_capability_escalate",
    "schedule_ready",
    "persist_browser_call",
    "run_next",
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


def _check_packet_inputs(run_dir: Path, plan: dict[str, Any]) -> None:
    session = load_run_learning_session(run_dir)
    if session["effective_mode"] != "off":
        load_plan_mapper_memory_recall(run_dir, plan["contract"]["intake"])
    mapper_required = next(
        row["status"]
        for row in plan["contract"]["intake"]["role_assessments"]
        if row["role"] == "mapper"
    ) == "required"
    if mapper_required:
        mapper = load_mapper_packet_authority(
            run_dir, plan["contract"]["intake"]
        )
        execution = require_mapper_execution_authority(
            run_dir, mapper["packet"], mapper["source_intake"]
        )
        validate_mapper_plan_result(plan, execution["result"])


def agent_packets(args: Any, emit: Emit) -> int:
    """Write only isolated specialist packets into a validated stable run."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    from ..memory.reuse import prepare_reuse_plan, persist_reuse_receipt
    original = read_json(args.plan)
    expanded, reuse_receipt = prepare_reuse_plan(run_dir, original)
    plan = compile_plan_assignments(expanded)
    _require_plan_run(plan, run_id)
    _check_packet_inputs(run_dir, plan)
    canonical_plan = run_dir / "plan.json"
    if canonical_plan.is_symlink():
        fail("canonical run plan must not be a symlink", str(canonical_plan))
    if canonical_plan.exists() and canonical_json(
        read_json(canonical_plan)
    ) != canonical_json(plan):
        fail("canonical run plan is immutable", str(canonical_plan))
    if not canonical_plan.exists():
        atomic_write_json(canonical_plan, plan)
    persist_reuse_receipt(run_dir, original, plan, reuse_receipt)
    memory_selection = recall_plan_memory(run_dir, plan)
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
    session, maintenance = initialize_run_learning(
        args.workspace_root,
        paths["run_dir"],
        args.run_id,
        as_of=args.as_of,
        requested_mode=args.learning_mode,
    )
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
        "learning_session": str(paths["learning"] / "session.json"),
        "learning_mode": session["effective_mode"],
        "learning_reason": session.get("reason"),
        "maintenance_digest": (
            None if maintenance is None else maintenance["content_digest"]
        ),
    })
    return EXIT_OK


def _canonical_state_path(run_dir: Any) -> Any:
    return run_dir / "orchestration" / "state.json"


def _bootstrap_path(run_dir: Any) -> Any:
    return run_dir / "orchestration" / "browser-bootstrap.json"


def _bootstrap_observation_path(run_dir: Any) -> Any:
    return run_dir / "orchestration" / "bootstrap-observation.json"


def browser_bootstrap_preflight(args: Any, emit: Emit) -> int:
    """Seal the browser handoff capability decision before orchestration initialization."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    if _canonical_state_path(run_dir).exists():
        fail("browser bootstrap preflight must precede orchestration initialization", str(run_dir))
    setup_path = run_dir / "orchestration" / "setup.json"
    if not setup_path.is_file() or setup_path.is_symlink():
        fail(
            "browser bootstrap preflight requires the persisted orchestration setup",
            str(setup_path),
        )
    setup = expect_object(read_json(setup_path), "orchestration-setup:$")
    expect_keys(
        setup,
        "orchestration-setup:$",
        required={"lead_agent_id", "lead", "browser_resources", "assignments"},
        optional={"authorizations", "parallel_browser_execution"},
    )
    plan = validate_plan(read_json(args.plan), "plan:$")
    _require_plan_run(plan, run_id)
    observation = read_json(args.input)
    decision = build_browser_bootstrap_decision(
        run_id=run_id,
        plan_digest=document_digest(plan),
        observation=observation,
    )
    validate_browser_bootstrap_bindings(
        decision,
        expect_list(
            setup["browser_resources"],
            "orchestration-setup:$.browser_resources",
            nonempty=True,
        ),
        expect_list(
            setup["assignments"],
            "orchestration-setup:$.assignments",
            nonempty=True,
        ),
        "browser-bootstrap:$",
    )
    output = _bootstrap_path(run_dir)
    observation_output = _bootstrap_observation_path(run_dir)
    if observation_output.is_symlink():
        fail("browser bootstrap observation must not be a symlink", str(observation_output))
    if observation_output.exists() and canonical_json(
        read_json(observation_output)
    ) != canonical_json(observation):
        fail("browser bootstrap observation is immutable", str(observation_output))
    if output.exists() and canonical_json(read_json(output)) != canonical_json(decision):
        fail("browser bootstrap decision is immutable", str(output))
    atomic_write_json(observation_output, observation)
    atomic_write_json(output, decision)
    emit(
        {
            "ok": True,
            "command": "browser-bootstrap-preflight",
            "specialist_handoff_capability": decision[
                "specialist_handoff_capability"
            ],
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
    setup = read_json(args.input)
    from ..orchestration.mapper_discovery import validate_setup_identity
    validate_setup_identity(run_dir, setup)
    state = build_initial_orchestration_state(
        plan,
        setup,
        _load_packets(run_dir, plan),
        read_json(_bootstrap_path(run_dir)) if _bootstrap_path(run_dir).is_file() else None,
    )
    state = OrchestrationStore(run_dir).initialize(state)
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


def schedule_ready(args: Any, emit: Emit) -> int:
    """Reserve the maximal conflict-free ready set under one global CAS."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    selected: list[str] = []
    schedule_receipt: dict[str, Any] | None = None

    def transform(current: dict[str, Any]) -> OrchestrationMutation:
        nonlocal schedule_receipt
        updated, chosen = schedule_ready_assignments(current)
        selected[:] = chosen
        if not chosen:
            return OrchestrationMutation(state=current)
        lanes = {
            lane["assignment_id"]: lane
            for lane in updated["assignment_lanes"]
            if lane["assignment_id"] in set(chosen)
        }
        schedule_id = f"schedule-{updated['generation']}"
        schedule_receipt = seal_artifact(
            {
                "schema_version": SCHEMA_VERSION,
                "kind": "orchestration-schedule-receipt",
                "run_id": run_id,
                "schedule_id": schedule_id,
                "snapshot_digest": current["content_digest"],
                "parallel_browser_execution": current[
                    "parallel_browser_execution"
                ],
                "reservations": [
                    {
                        "assignment_id": assignment_id,
                        "dispatch_id": lanes[assignment_id]["dispatch_id"],
                        "execution_mode": lanes[assignment_id]["execution_mode"],
                        "lane_revision": lanes[assignment_id]["revision"],
                    }
                    for assignment_id in chosen
                ],
            }
        )
        return OrchestrationMutation(
            state=updated,
            sidecars=(
                (
                    run_dir
                    / "orchestration"
                    / "schedules"
                    / f"{schedule_id}.json",
                    schedule_receipt,
                ),
            ),
        )

    state, changed = OrchestrationStore(run_dir).compare_and_swap(
        transform,
        expected_state_digest=args.expected_state_digest,
    )
    if not changed or schedule_receipt is None:
        fail(
            "no assignment is ready for reservation at this snapshot",
            "orchestration-state:$.assignment_lanes",
        )
    emit(
        {
            "ok": True,
            "command": "orchestration-schedule-ready",
            "run_id": run_id,
            "schedule_id": schedule_receipt["schedule_id"],
            "reserved_assignment_ids": selected,
            "state_digest": state["content_digest"],
            "output": str(_canonical_state_path(run_dir)),
        }
    )
    return EXIT_OK


def _check_unpublished_assignment(run_dir: Path, plan: dict[str, Any], output: Path) -> None:
    """Never supersede an assignment after materializing its consumers."""
    canonical = run_dir / "plan.json"
    intake = run_dir / "intake.json"
    packets = run_dir / "packets"
    learning = run_dir / "learning"
    orchestration = run_dir / "orchestration"
    conflicts = [
        orchestration / "state.json", orchestration / "setup.json",
        _bootstrap_path(run_dir), _bootstrap_observation_path(run_dir),
        *(learning / f"{name}.json" for name in (
            "plan-query", "plan-results", "selection", "plan-impact", "reuse-input", "reuse-receipt",
        )),
    ]
    for parent in (packets, learning, orchestration, orchestration / "model-capability-blocks"):
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            fail("unsafe run inventory", str(parent))
    if (packets.exists() and any(packets.iterdir())) or any(p.exists() or p.is_symlink() for p in conflicts):
        fail("assignment already published, preserve this run and start fresh authorized preparation", str(run_dir))
    if canonical.is_symlink() or output.is_symlink():
        fail("plan paths cannot be symlinks", str(output))
    if output.resolve() == intake:
        fail("output path is reserved for run intake", str(intake))
    if canonical.exists() and (output.resolve() != canonical or read_json(canonical) != plan):
        fail("transition must update the exact canonical assignment", str(canonical))
    if output.exists() and (not output.is_file() or read_json(output) != plan):
        fail("transition cannot overwrite an unrelated artifact", str(output))
    if run_dir in output.resolve().parents and output.resolve().parent != run_dir:
        fail("write the transitioned plan at the run root", str(output))
    from ..orchestration.run_next_authority import read_regular
    if intake.is_symlink() or (intake.exists() and read_regular(intake) != plan["contract"]["intake"]):
        fail("transition requires matching run intake", str(intake))


def model_capability_escalate(args: Any, emit: Emit) -> int:
    """Atomically record a pre-execution Luna rejection and authorized Sol retry."""

    run_dir, run_id = validated_run_dir(args.run_dir)
    state_path = _canonical_state_path(run_dir)
    if state_path.exists():
        fail(
            "model capability escalation must occur before orchestration initialization and browser ownership",
            str(state_path),
        )
    plan = validate_plan(read_json(args.plan), "plan:$")
    _require_plan_run(plan, run_id)
    _check_unpublished_assignment(run_dir, plan, Path(args.out))
    updated, block = escalate_delegated_model_rejection(plan, read_json(args.input))
    _check_packet_inputs(run_dir, updated)
    build_agent_packets(updated)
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
    if record_path.parent.exists():
        for previous in record_path.parent.iterdir():
            if previous == record_path:
                continue
            if previous.is_symlink() or not previous.is_file():
                fail("unsafe capability transition inventory", str(previous))
            stored = read_json(previous)
            verify_artifact_seal(stored, str(previous))
            if stored.get("capability_block") not in plan.get("model_capability_blocks", []):
                fail("plan omits a prior capability transition", str(previous))
    if record_path.is_symlink():
        fail("transition record cannot be a symlink", str(record_path))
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
            "escalation_agent_id": next(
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


def run_next(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    report_path = run_dir / "report.json"
    expected_report = None
    if report_path.is_file() and not report_path.is_symlink():
        persisted = read_json(report_path)
        if isinstance(persisted, dict) and persisted.get("kind") == "final-report":
            finalization_args = canonical_run_finalization_args(
                run_dir, evaluated_at=args.evaluated_at
            )
            expected_report = rederive_persisted_final_report(finalization_args)
    snapshot = load_run_next_snapshot(run_dir, evaluated_at=args.evaluated_at)
    if snapshot.discovery_stop is not None:
        emit(build_run_next_batch([], disposition="blocked", run_id=run_dir.name,
            evaluated_at=args.evaluated_at, snapshot_digest=snapshot.discovery_stop["content_digest"],
            discovery_stop=snapshot.discovery_stop))
        return EXIT_OK
    state = snapshot.state
    if state is not None and args.assignment_id is not None:
        assignment_id = expect_stable_id(args.assignment_id, "assignment_id")
        matches = [
            lane
            for lane in state["assignment_lanes"]
            if lane["assignment_id"] == assignment_id
        ]
        if len(matches) != 1:
            fail(
                "assignment-scoped run-next references an unknown assignment",
                "assignment_id",
                details=assignment_id,
            )
        status = matches[0]["status"]
        if status in {"pending", "blocked", "completed"}:
            disposition = (
                "wait"
                if status == "pending"
                else "blocked"
                if status == "blocked"
                else "complete"
            )
            emit(
                build_run_next_batch(
                    [],
                    disposition=disposition,
                    run_id=state["run_id"],
                    evaluated_at=args.evaluated_at,
                    snapshot_digest=state["content_digest"],
                )
            )
            return EXIT_OK

    actions: list[dict[str, Any]] = []
    if state is not None and args.assignment_id is None:
        _, replenishable = schedule_ready_assignments(state)
        if replenishable:
            actions.append(
                reduce_run_next(
                    run_dir,
                    evaluated_at=args.evaluated_at,
                    expected_final_report=expected_report,
                    snapshot=snapshot,
                    verify_child_report=lambda child, when: rederive_persisted_final_report(
                        canonical_run_finalization_args(child, evaluated_at=when)
                    ),
                )
            )
        else:
            locks = {
                lock["assignment_id"]: lock for lock in state["assignment_locks"]
            }
            dispatchable = sorted(
                (
                    lane["assignment_id"]
                    for lane in state["assignment_lanes"]
                    if lane["status"]
                    in {"reserved", "active", "fallback-pending"}
                ),
                key=lambda assignment_id: (
                    locks[assignment_id]["knowledge_wave"],
                    locks[assignment_id]["execution_wave"],
                    assignment_id,
                ),
            )
            actions.extend(
                reduce_run_next(
                    run_dir,
                    evaluated_at=args.evaluated_at,
                    expected_final_report=expected_report,
                    snapshot=snapshot,
                    verify_child_report=lambda child, when: rederive_persisted_final_report(
                        canonical_run_finalization_args(child, evaluated_at=when)
                    ),
                    assignment_id=assignment_id,
                )
                for assignment_id in dispatchable
            )
    if not actions:
        actions.append(
            reduce_run_next(
                run_dir,
                evaluated_at=args.evaluated_at,
                expected_final_report=expected_report,
                    snapshot=snapshot,
                    verify_child_report=lambda child, when: rederive_persisted_final_report(
                        canonical_run_finalization_args(child, evaluated_at=when)
                    ),
                assignment_id=args.assignment_id,
            )
        )
    emit(
        build_run_next_batch(
            actions,
            snapshot_digest=(
                None if state is None else state["content_digest"]
            ),
        )
    )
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
