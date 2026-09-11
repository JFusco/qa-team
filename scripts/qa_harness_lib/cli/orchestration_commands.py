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
    validate_peer_insights,
)
from ..memory.run_finalization_artifacts import load_finalization_recall
from ..orchestration import (
    attachment_lease_input_path,
    build_browser_bootstrap_decision,
    initialize_reference_set_layout,
    initialize_run_layout,
    advance_browser_claim,
    bind_browser_session_alias,
    build_initial_orchestration_state,
    complete_browser_call,
    persist_browser_call_after,
    persist_browser_call_before,
    renew_browser_attachment_lease,
    validate_run_layout,
    start_browser_call,
    transition_to_lead_fallback,
    validate_browser_bootstrap_authority,
    validate_browser_bootstrap_bindings,
)
from ..orchestration.run_next_authority import (
    attachment_lease_receipt_path,
    bind_persisted_attachment_lease_authority,
    read_regular,
)
from ..orchestration.run_next import reduce_run_next
from ..orchestration.mapper_execution import (
    load_mapper_packet_authority,
    require_mapper_execution_authority,
    validate_mapper_plan_result,
)
from ..planning.escalation import escalate_delegated_model_rejection
from ..planning.plan import validate_plan
from ..planning.routing import (
    build_agent_packet_index,
    build_agent_packets,
    validate_agent_packet,
)
from ..execution.observations import build_observation_log, validate_observation_log
from ..execution.handoff_receipts import (
    handoff_assignment_id,
    load_handoff_validation_receipts,
)
from ..execution.ledger import load_handoffs
from ..tickets.screenshots import build_screenshot_outcomes
from .peer_authority import load_peer_classification_authority
from .authority import canonical_run_finalization_args
from .finalization_learning import rederive_persisted_final_report

Emit = Callable[[Any], None]

__all__ = [
    "agent_packets",
    "advance_claim",
    "bind_browser_alias",
    "browser_bootstrap_preflight",
    "renew_attachment_lease",
    "complete_call",
    "init_reference_set",
    "init_run",
    "init_orchestration",
    "lead_fallback",
    "model_capability_escalate",
    "persist_browser_call",
    "run_next",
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
    canonical_plan = run_dir / "plan.json"
    if canonical_plan.is_symlink():
        fail("canonical run plan must not be a symlink", str(canonical_plan))
    if canonical_plan.exists() and canonical_json(
        read_json(canonical_plan)
    ) != canonical_json(plan):
        fail("canonical run plan is immutable", str(canonical_plan))
    if not canonical_plan.exists():
        atomic_write_json(canonical_plan, plan)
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
        optional={"authorizations"},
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
        read_json(_bootstrap_path(run_dir)) if _bootstrap_path(run_dir).is_file() else None,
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

    plan_path = run_dir / "plan.json"
    if plan_path.is_symlink():
        fail("canonical run plan must not be a symlink", str(plan_path))
    plan = validate_plan(read_json(plan_path), "plan:$")
    state = validate_orchestration_state(
        read_json(_canonical_state_path(run_dir)),
        allow_open_final=allow_open_final,
        expected_plan=plan,
    )
    setup_path = run_dir / "orchestration" / "setup.json"
    observation_path = run_dir / "orchestration" / "bootstrap-observation.json"
    decision_path = _bootstrap_path(run_dir)
    for authority_path in (setup_path, observation_path, decision_path):
        if not authority_path.is_file() or authority_path.is_symlink():
            fail(
                "browser orchestration requires persisted bootstrap authority",
                str(authority_path),
            )
    setup = expect_object(read_json(setup_path), "orchestration-setup:$")
    authoritative = validate_browser_bootstrap_authority(
        read_json(decision_path),
        read_json(observation_path),
        expect_list(
            setup.get("browser_resources"),
            "orchestration-setup:$.browser_resources",
            nonempty=True,
        ),
        expect_list(
            setup.get("assignments"),
            "orchestration-setup:$.assignments",
            nonempty=True,
        ),
        expected_run_id=state["run_id"],
        expected_plan_digest=document_digest(plan),
        path="browser-bootstrap:$",
    )
    if canonical_json(state["browser_bootstrap"]) != canonical_json(authoritative):
        fail(
            "orchestration state bootstrap differs from persisted bootstrap authority",
            "orchestration-state:$.browser_bootstrap",
        )
    return state


def _claim_peer_authority(
    run_dir: Any,
    state: dict[str, Any],
    assignment_id: str,
) -> tuple[dict[str, Any] | None, str | None, str | None]:
    assignment = next(
        (
            item
            for item in state["assignment_locks"]
            if item["assignment_id"] == assignment_id
        ),
        None,
    )
    if assignment is None:
        fail("unknown orchestration assignment", "assignment_id", details=assignment_id)
    path = run_dir / "learning" / "peer-insights" / f"{assignment_id}.json"
    dependencies = set(assignment["knowledge_depends_on_assignment_ids"])
    if not dependencies:
        if path.exists() or path.is_symlink():
            fail("independent assignment cannot have peer insights", str(path))
        return None, None, None
    if not path.is_file() or path.is_symlink():
        fail("knowledge-dependent claim requires a canonical peer artifact", str(path))
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    if document_digest(plan) != state["plan_digest"]:
        fail("orchestration state is bound to a different plan", "plan:$")
    session = load_run_learning_session(run_dir)
    selection = (
        None
        if session["effective_mode"] == "off"
        else load_finalization_recall(run_dir, session, plan)["selection"]
    )
    classifiers = load_peer_classification_authority(
        run_dir, plan, session, selection
    )
    handoffs = load_handoffs(run_dir / "handoffs", plan)
    receipts = load_handoff_validation_receipts(run_dir, plan, handoffs, state)
    predecessor_handoffs = [
        row for row in handoffs if handoff_assignment_id(row[1]) in dependencies
    ]
    predecessor_lineages = {
        handoff["attempt_lineage_id"] for _, handoff in predecessor_handoffs
    }
    predecessor_receipts = {
        lineage_id: receipt
        for lineage_id, receipt in receipts.items()
        if lineage_id in predecessor_lineages
    }
    peer = validate_peer_insights(
        read_json(path),
        plan,
        session,
        assignment_id,
        predecessor_handoffs,
        predecessor_receipts,
        orchestration_state=state,
        memory_selection=selection,
        **classifiers,
        path=f"{path}:$",
    )
    return peer, peer["content_digest"], state["content_digest"]


def advance_claim(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    current = _load_state(run_dir)
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    peer, peer_digest, state_digest = (
        _claim_peer_authority(run_dir, current, args.assignment_id)
        if args.event_type == "claim-requested"
        else (None, None, None)
    )
    state = advance_browser_claim(
        current,
        plan=plan,
        event_type=args.event_type,
        assignment_id=args.assignment_id,
        claim_id=args.claim_id,
        peer_insights=peer,
        accepted_peer_insights_digest=peer_digest,
        accepted_peer_insights_state_digest=state_digest,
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


def _persist_attachment_lease(run_dir: Any, lease: dict[str, Any]) -> Any:
    path = attachment_lease_receipt_path(
        run_dir, lease["assignment_id"], lease["content_digest"]
    )
    if path.exists():
        if path.is_symlink() or read_regular(path) != lease:
            fail("browser attachment lease receipt is immutable", str(path))
    else:
        atomic_write_json(path, lease)
    return path


def renew_attachment_lease(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    source = expect_object(read_regular(args.input), "attachment-lease:$")
    assignment_id = expect_stable_id(
        source.get("assignment_id"), "attachment-lease:$.assignment_id"
    )
    packet = _load_packets(run_dir, plan).get(assignment_id)
    if packet is None:
        fail("attachment lease assignment has no canonical packet", "attachment-lease:$.assignment_id")
    current = _load_state(run_dir)
    expected_input = attachment_lease_input_path(
        run_dir, current, assignment_id
    )
    if args.input.resolve() != expected_input:
        fail(
            "attachment lease observation must occupy the exact append-only run-next input path",
            str(args.input),
        )
    lock = next(
        item
        for item in current["assignment_locks"]
        if item["assignment_id"] == assignment_id
    )
    if packet["content_digest"] != lock["packet_digest"]:
        fail("attachment lease packet authority differs from state", "attachment-lease:$.packet_digest")
    state = renew_browser_attachment_lease(
        current, source, evaluated_at=args.evaluated_at
    )
    lease = state["attachment_leases"][-1]
    receipt_path = _persist_attachment_lease(run_dir, lease)
    state_path = _canonical_state_path(run_dir)
    atomic_write_json(state_path, state)
    emit({
        "ok": True,
        "command": "browser-attachment-lease",
        "assignment_id": assignment_id,
        "lease_digest": lease["content_digest"],
        "expires_at": lease["expires_at"],
        "receipt": str(receipt_path),
        "state_digest": state["content_digest"],
        "output": str(state_path),
    })
    return EXIT_OK


def start_call(args: Any, emit: Emit) -> int:
    run_dir, _ = validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    packets = _load_packets(run_dir, plan)
    matches = [
        packet
        for packet in packets.values()
        if any(
            action["action_id"] == args.action_id
            for action in packet["execution_queue"]["actions"]
        )
    ]
    if len(matches) != 1:
        fail(
            "action ID must resolve to one canonical packet execution queue",
            "action_id",
            details=args.action_id,
        )
    current = _load_state(run_dir)
    lease_status, _ = bind_persisted_attachment_lease_authority(
        run_dir, current, matches[0]["assignment_id"], args.evaluated_at, {}
    )
    if lease_status != "current":
        fail(
            "browser call requires a current persisted attachment lease",
            "attachment_leases",
            details={"status": lease_status},
        )
    state = start_browser_call(
        current,
        plan,
        matches[0],
        args.action_id,
        evaluated_at=args.evaluated_at,
    )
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
    lease_path = _persist_attachment_lease(
        run_dir, state["attachment_leases"][-1]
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
            "attachment_lease_receipt": str(lease_path),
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
    action = reduce_run_next(
        run_dir,
        evaluated_at=args.evaluated_at,
        expected_final_report=expected_report,
    )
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
