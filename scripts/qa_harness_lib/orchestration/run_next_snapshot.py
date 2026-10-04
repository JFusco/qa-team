"""Load one verified run snapshot for all reducers in a scheduling batch.

The snapshot lives only for the current call. It is not a persisted cache or a
substitute for live lane/CAS guards when an emitted action is committed.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from ..core import document_digest, fail
from ..memory.artifacts import validate_memory_artifact
from ..memory.configuration import LEARNING_SESSION_RELATIVE_PATH
from ..memory.lifecycle import load_run_learning_session
from ..planning.plan import validate_plan
from .contract import validate_orchestration_state
from .run_next_authority import bind_persisted_bootstrap_authority, load_packets, read_regular
from .run_next_bootstrap import orchestration_start_action
from .run_next_contract import build_run_next_action, command_argv
from .run_next_preplan import reduce_preplan
from .storage import validate_run_layout


@dataclass(frozen=True)
class RunNextSnapshot:
    run_dir: Path
    evaluated_at: str
    authorities: dict[str, Any]
    preliminary_action: dict[str, Any] | None = None
    session: dict[str, Any] | None = None
    plan: dict[str, Any] | None = None
    packet_index: dict[str, Any] | None = None
    packet_set: dict[str, Any] | None = None
    packets: dict[str, Any] | None = None
    selection: dict[str, Any] | None = None
    state: dict[str, Any] | None = None
    discovery_stop: dict[str, Any] | None = None


def load_run_next_snapshot(run_dir: Path | str, *, evaluated_at: str) -> RunNextSnapshot:
    """Validate immutable inputs once, then bind the current mutable snapshot."""
    resolved = Path(run_dir).expanduser().resolve()
    run_id = resolved.name
    validate_run_layout(resolved.parents[2], run_id)
    authorities: dict[str, tuple[Path, Mapping[str, Any]]] = {}
    session_path = resolved / LEARNING_SESSION_RELATIVE_PATH
    session = load_run_learning_session(resolved)
    authorities["learning-session"] = (session_path, session)
    from .mapper_discovery import load_stop
    stop = load_stop(resolved)
    if stop is not None:
        return RunNextSnapshot(resolved, evaluated_at, authorities, discovery_stop=stop)
    preplan_action, intake = reduce_preplan(
        run_dir=resolved,
        run_id=run_id,
        evaluated_at=evaluated_at,
        session=session,
        authorities=authorities,
    )
    if preplan_action is not None:
        return RunNextSnapshot(resolved, evaluated_at, authorities, preplan_action)
    plan_path = resolved / "plan.json"
    plan = validate_plan(read_regular(plan_path), "plan:$")
    if plan["run_id"] != run_id:
        fail("canonical plan run_id differs from the run directory", "plan:$.run_id")
    if document_digest(plan["contract"]["intake"]) != document_digest(intake):
        fail("canonical plan is bound to a different intake", "plan:$.contract.intake")
    authorities["plan"] = (plan_path, plan)
    packet_authority = load_packets(resolved, plan, session, authorities)
    if packet_authority is None:
        command, argv = command_argv(
            "agent-packets", "--plan", str(plan_path), "--run-dir", str(resolved)
        )
        action = build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="command",
            reason_code="packet-generation-required",
            command=command,
            argv=argv,
            paths={"plan": plan_path, "packets": resolved / "packets"},
            authorities=authorities,
        )
        return RunNextSnapshot(resolved, evaluated_at, authorities, action)
    packet_index, packet_set, packets = packet_authority
    selection = (
        None
        if session["effective_mode"] == "off"
        else validate_memory_artifact(
            read_regular(resolved / "learning" / "selection.json"),
            "memory-selection",
            plan=plan,
        )
    )
    state_path = resolved / "orchestration" / "state.json"
    if not state_path.exists():
        action = orchestration_start_action(
            run_dir=resolved,
            run_id=run_id,
            evaluated_at=evaluated_at,
            plan=plan,
            packets=packets,
            authorities=authorities,
        )
        return RunNextSnapshot(resolved, evaluated_at, authorities, action)
    state = validate_orchestration_state(
        read_regular(state_path),
        "orchestration-state:$",
        allow_open_final=True,
        expected_plan_digest=document_digest(plan),
        expected_plan=plan,
    )
    bind_persisted_bootstrap_authority(resolved, plan, state, authorities)
    authorities["orchestration-state"] = (state_path, state)
    return RunNextSnapshot(
        resolved, evaluated_at, authorities, None, session, plan,
        packet_index, packet_set, packets, selection, state,
    )
