"""Command handlers for deterministic run-local learning reducers."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from ..core import (
    EXIT_OK,
    canonical_json,
    document_digest,
    expect_digest,
    expect_list,
    expect_object,
    read_json,
    atomic_write_json,
    fail,
    verify_artifact_seal,
)
from ..execution.handoff_receipts import (
    handoff_assignment_id,
    load_handoff_validation_receipts,
    validate_handoff_validation_receipt,
)
from ..execution.handoff import validate_handoff
from ..execution.ledger import load_handoffs, validate_ledger
from ..memory.configuration import (
    LEARNING_SESSION_RELATIVE_PATH,
    validate_learning_session,
)
from ..memory.console import build_console_annotations, load_console_authorities
from ..memory.feedback import build_memory_feedback
from ..memory.constants import MEMORY_SCHEMA_VERSION
from ..memory.peer import build_peer_insights, validate_peer_insights
from ..memory.run_finalization_artifacts import load_finalization_recall
from ..orchestration.contract import validate_orchestration_state
from ..orchestration.storage import validate_run_layout
from ..planning.plan import validate_plan
from ..planning.routing import validate_agent_packet, validate_persisted_agent_packets
from .peer_authority import load_peer_classification_authority

Emit = Callable[[Any], None]

__all__ = ["LEARNING_COMMANDS", "validate_handoff_peer_delivery"]


def _run_dir(value: Path) -> tuple[Path, str]:
    run_dir = value.resolve()
    run_id = run_dir.name
    validate_run_layout(run_dir.parents[2], run_id)
    return run_dir, run_id


def _plan(args: Any, run_id: str) -> dict[str, Any]:
    supplied = validate_plan(read_json(args.plan), "plan:$")
    if supplied["run_id"] != run_id:
        fail("plan run_id does not match the canonical run directory", "plan:$.run_id")
    canonical_path = Path(args.run_dir).resolve() / "plan.json"
    if canonical_path.is_symlink():
        fail("canonical run plan must not be a symlink", str(canonical_path))
    canonical = validate_plan(read_json(canonical_path), "canonical-plan:$")
    if canonical_json(supplied) != canonical_json(canonical):
        fail("supplied plan does not match the canonical run plan", "plan:$")
    return canonical


def _session(run_dir: Path, run_id: str) -> dict[str, Any]:
    path = run_dir / LEARNING_SESSION_RELATIVE_PATH
    if path.is_symlink():
        fail("canonical learning session must not be a symlink", str(path))
    return validate_learning_session(
        read_json(path), run_id=run_id
    )


def _state(run_dir: Path, plan: dict[str, Any]) -> dict[str, Any] | None:
    path = run_dir / "orchestration" / "state.json"
    if path.is_symlink():
        fail("canonical orchestration state must not be a symlink", str(path))
    if not path.is_file():
        return None
    return validate_orchestration_state(
        read_json(path),
        "orchestration-state:$",
        expected_plan_digest=document_digest(plan),
        expected_plan=plan,
    )


def _persist_immutable(path: Path, value: dict[str, Any]) -> None:
    if path.exists():
        if canonical_json(read_json(path)) != canonical_json(value):
            fail("learning artifact is immutable", str(path))
        return
    atomic_write_json(path, value)


def _selection_authority(
    run_dir: Path,
    session: dict[str, Any],
    plan: dict[str, Any],
) -> dict[str, Any]:
    return load_finalization_recall(run_dir, session, plan)["selection"]


def _peer_predecessor_authority(
    run_dir: Path,
    plan: dict[str, Any],
    state: dict[str, Any],
    dependency_ids: set[str],
) -> tuple[list[tuple[str, dict[str, Any]]], dict[str, dict[str, Any]]]:
    handoffs_dir = run_dir / "handoffs"
    if not handoffs_dir.is_dir():
        fail("peer delivery requires canonical predecessor handoffs", str(handoffs_dir))
    predecessors: dict[str, tuple[str, dict[str, Any]]] = {}
    for path in sorted(handoffs_dir.iterdir()):
        if path.suffix.lower() != ".json" or not path.is_file():
            continue
        if path.is_symlink():
            fail("canonical predecessor handoff must not be a symlink", str(path))
        candidate = validate_handoff(read_json(path), plan, f"{path.name}:$")
        assignment_id = handoff_assignment_id(candidate)
        if assignment_id not in dependency_ids:
            continue
        if assignment_id in predecessors:
            fail("duplicate canonical predecessor handoff", str(handoffs_dir))
        predecessors[assignment_id] = (
            path.name,
            validate_handoff(
                candidate,
                plan,
                f"{path.name}:$",
                orchestration_state=state,
            ),
        )
    if set(predecessors) != dependency_ids:
        fail(
            "peer delivery requires every canonical direct predecessor handoff",
            str(handoffs_dir),
            details={"missing": sorted(dependency_ids - set(predecessors))},
        )

    receipts: dict[str, dict[str, Any]] = {}
    for assignment_id in sorted(predecessors):
        filename, predecessor = predecessors[assignment_id]
        packet_path = run_dir / "packets" / assignment_id / "packet.json"
        if packet_path.is_symlink() or not packet_path.is_file():
            fail("peer predecessor packet is not canonical", str(packet_path))
        packet = validate_agent_packet(
            read_json(packet_path),
            plan,
            expected_assignment_id=assignment_id,
            path=f"packet:{assignment_id}:$",
        )
        if (
            packet["content_digest"] != predecessor["packet_digest"]
            or packet["attempt_lineage_id"] != predecessor["attempt_lineage_id"]
        ):
            fail("peer predecessor handoff does not match its packet", filename)
        lineage_id = predecessor["attempt_lineage_id"]
        receipt_path = (
            run_dir
            / "orchestration"
            / "handoff-validations"
            / f"{lineage_id}.specialist.json"
        )
        if receipt_path.is_symlink() or not receipt_path.is_file():
            fail("peer predecessor receipt is not canonical", str(receipt_path))
        receipts[lineage_id] = validate_handoff_validation_receipt(
            read_json(receipt_path),
            plan,
            predecessor,
            f"{receipt_path.name}:$",
            orchestration_state=state,
        )
    return [predecessors[item] for item in sorted(predecessors)], receipts


def validate_handoff_peer_delivery(
    run_dir: Path,
    plan: dict[str, Any],
    handoff: dict[str, Any],
) -> dict[str, Any]:
    """Prove handoff peer delivery against its accepted state lineage."""

    assignment_id = handoff_assignment_id(handoff)
    assignment = next(
        (
            item
            for item in plan["agent_assignments"]
            if item["agent_id"] == assignment_id
        ),
        None,
    )
    if assignment is None:
        fail("handoff peer target is not a planned assignment", "handoff:$.source")
    state = _state(run_dir, plan)
    if state is None:
        fail("handoff peer validation requires orchestration state", str(run_dir))
    lineage_id = handoff.get("attempt_lineage_id")
    lineages = [
        item
        for item in state["attempt_lineages"]
        if item["assignment_id"] == assignment_id
        and item["attempt_lineage_id"] == lineage_id
    ]
    if len(lineages) != 1:
        fail("handoff must bind one exact orchestration lineage", "handoff:$.attempt_lineage_id")
    lineage = lineages[0]
    dependencies = set(assignment["knowledge_depends_on_assignment_ids"])
    peer_path = (
        run_dir / "learning" / "peer-insights" / f"{assignment_id}.json"
    )
    declared_peer_digest = handoff.get("peer_insights_digest")
    if not dependencies:
        if peer_path.exists() or peer_path.is_symlink() or declared_peer_digest is not None:
            fail("independent handoff cannot carry peer insights", "handoff:$.peer_insights_digest")
        return state
    if peer_path.is_symlink() or not peer_path.is_file():
        fail("knowledge-dependent handoff requires canonical peer insights", str(peer_path))
    peer = expect_object(read_json(peer_path), "peer-insights:$")
    if (
        peer.get("schema_version") != MEMORY_SCHEMA_VERSION
        or peer.get("kind") != "peer-insights"
        or peer.get("run_id") != plan["run_id"]
        or peer.get("target_assignment_id") != assignment_id
    ):
        fail("persisted peer insights do not match this handoff", str(peer_path))
    verify_artifact_seal(peer, "peer-insights:$")
    accepted_peer_digest = lineage.get("peer_insights_digest")
    accepted_state_digest = expect_digest(
        lineage.get("peer_insights_accepted_state_digest"),
        "orchestration-state:$.attempt_lineages.peer_insights_accepted_state_digest",
    )
    if not (
        declared_peer_digest
        == peer["content_digest"]
        == accepted_peer_digest
    ):
        fail(
            "handoff peer insights do not match the accepted orchestration lineage",
            "handoff:$.peer_insights_digest",
        )
    claim_events = [
        event
        for event in state["claim_history"]
        if event["event_type"] == "claim-requested"
        and event["assignment_id"] == assignment_id
        and event["claim_id"] == lineage["segments"][0]["claim_id"]
    ]
    if len(claim_events) != 1 or any(
        claim_events[0].get(field) != expected
        for field, expected in (
            ("peer_insights_digest", accepted_peer_digest),
            ("peer_insights_accepted_state_digest", accepted_state_digest),
        )
    ):
        fail("handoff peer authority does not match its accepted state fence", "orchestration-state:$")
    predecessors, receipts = _peer_predecessor_authority(
        run_dir, plan, state, dependencies
    )
    session = _session(run_dir, plan["run_id"])
    selection = (
        None
        if session["effective_mode"] == "off"
        else _selection_authority(run_dir, session, plan)
    )
    classifiers = load_peer_classification_authority(
        run_dir, plan, session, selection
    )
    validate_peer_insights(
        peer,
        plan,
        session,
        assignment_id,
        predecessors,
        receipts,
        orchestration_state=state,
        allow_started_target=True,
        memory_selection=selection,
        **classifiers,
        path=f"{peer_path}:$",
    )
    return state


def _packet_authority(
    run_dir: Path,
    plan: dict[str, Any],
    selection: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    index = read_json(run_dir / "packets" / "index.json")
    entries = expect_list(index.get("entries"), "packet-index:$.entries")
    packets = {
        "packets": [
            read_json(run_dir / "packets" / entry["assignment_id"] / "packet.json")
            for entry in entries
        ]
    }
    validated = validate_persisted_agent_packets(
        plan, index, packets, memory_selection=selection
    )
    return index, validated


def _validated_handoffs_and_receipts(
    run_dir: Path, plan: dict[str, Any]
) -> tuple[list[tuple[str, dict[str, Any]]], dict[str, dict[str, Any]], dict[str, Any] | None]:
    orchestration_state = _state(run_dir, plan)
    handoffs = load_handoffs(run_dir / "handoffs", plan)
    receipts = load_handoff_validation_receipts(
        run_dir, plan, handoffs, orchestration_state
    )
    return handoffs, receipts, orchestration_state


def _learning_feedback(args: Any, emit: Emit) -> int:
    run_dir, run_id = _run_dir(args.run_dir)
    plan = _plan(args, run_id)
    session = _session(run_dir, run_id)
    if session["effective_mode"] == "off":
        fail("learning feedback requires an enabled learning session", str(run_dir))
    selection = _selection_authority(run_dir, session, plan)
    packet_index, packets = _packet_authority(run_dir, plan, selection)
    ledger = validate_ledger(read_json(args.ledger), plan, "ledger:$")
    _handoffs, receipts, _orchestration_state = _validated_handoffs_and_receipts(
        run_dir, plan
    )
    console_authorities, missing_console_source = load_console_authorities(
        run_dir, plan, session, selection
    )
    if missing_console_source is not None:
        fail(
            "learning feedback requires annotations for every console source",
            str(missing_console_source),
            details={"next_action": "learning-console-annotations"},
        )
    feedback = build_memory_feedback(
        plan=plan,
        memory_selection=selection,
        packet_index=packet_index,
        packets=packets,
        validation_receipts=receipts,
        ledger=ledger,
        console_authorities=console_authorities,
    )
    output = run_dir / "learning" / "feedback.json"
    _persist_immutable(output, feedback)
    emit(
        {
            "ok": True,
            "command": "learning-feedback",
            "output": str(output),
            "binding_count": len(feedback["entries"]),
            "feedback_digest": feedback["content_digest"],
        }
    )
    return EXIT_OK


def _learning_peer_insights(args: Any, emit: Emit) -> int:
    run_dir, run_id = _run_dir(args.run_dir)
    plan = _plan(args, run_id)
    session = _session(run_dir, run_id)
    selection = (
        None
        if session["effective_mode"] == "off"
        else _selection_authority(run_dir, session, plan)
    )
    assignments = {
        item["agent_id"]: item for item in plan["agent_assignments"]
    }
    target = assignments.get(args.target_assignment_id)
    if target is None:
        fail("peer target is not a planned assignment", "--target-assignment-id")
    handoffs, receipts, orchestration_state = _validated_handoffs_and_receipts(
        run_dir, plan
    )
    predecessor_ids = set(target["knowledge_depends_on_assignment_ids"])
    predecessor_handoffs = [
        row for row in handoffs if handoff_assignment_id(row[1]) in predecessor_ids
    ]
    lineage_ids = {handoff["attempt_lineage_id"] for _, handoff in predecessor_handoffs}
    predecessor_receipts = {
        lineage_id: receipt
        for lineage_id, receipt in receipts.items()
        if lineage_id in lineage_ids
    }
    classifiers = load_peer_classification_authority(
        run_dir, plan, session, selection
    )
    artifact = build_peer_insights(
        plan,
        session,
        args.target_assignment_id,
        predecessor_handoffs,
        predecessor_receipts,
        evaluated_at=args.evaluated_at,
        orchestration_state=orchestration_state,
        memory_selection=selection,
        **classifiers,
    )
    output = (
        run_dir
        / "learning"
        / "peer-insights"
        / f"{args.target_assignment_id}.json"
    )
    _persist_immutable(output, artifact)
    emit(
        {
            "ok": True,
            "command": "learning-peer-insights",
            "output": str(output),
            "target_assignment_id": args.target_assignment_id,
            "insight_count": len(artifact["insights"]),
            "peer_insights_digest": artifact["content_digest"],
        }
    )
    return EXIT_OK


def _learning_console_annotations(args: Any, emit: Emit) -> int:
    run_dir, run_id = _run_dir(args.run_dir)
    plan = _plan(args, run_id)
    session = _session(run_dir, run_id)
    selection = (
        None
        if session["effective_mode"] == "off"
        else _selection_authority(run_dir, session, plan)
    )
    supplied_path = Path(args.observations)
    if supplied_path.is_symlink():
        fail("console observations must not be a symlink", str(supplied_path))
    observation_path = supplied_path.resolve()
    expected_parent = (run_dir / "observations" / "console").resolve()
    if not observation_path.is_file() or observation_path.parent != expected_parent:
        fail(
            "console learning requires a canonical observations/console artifact",
            str(supplied_path),
        )
    observations = read_json(observation_path)
    artifact = build_console_annotations(
        plan,
        session,
        observations,
        selection,
        as_of=session["as_of"],
        evaluated_at=args.evaluated_at,
    )
    source_key = artifact["source_observations_digest"].split(":", 1)[1]
    output = run_dir / "learning" / "console-annotations" / f"{source_key}.json"
    _persist_immutable(output, artifact)
    emit(
        {
            "ok": True,
            "command": "learning-console-annotations",
            "output": str(output),
            "annotation_count": len(artifact["annotations"]),
            "annotation_digest": artifact["content_digest"],
        }
    )
    return EXIT_OK


LEARNING_COMMANDS = {
    "learning-feedback": _learning_feedback,
    "learning-peer-insights": _learning_peer_insights,
    "learning-console-annotations": _learning_console_annotations,
}
