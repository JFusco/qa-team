"""Canonical, artifact-driven next-action reducer for one stable QA run."""
from __future__ import annotations
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from ..constants import SCHEMA_VERSION
from ..core import document_digest, expect_object, expect_stable_id, fail
from ..execution.handoff_receipts import AcceptedHandoffs
from ..execution.ledger import validate_canonical_ledger
from ..memory.artifacts import validate_memory_artifact
from ..memory.configuration import (
    LEARNING_REPORT_RELATIVE_PATH,
    LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
    LEARNING_SESSION_RELATIVE_PATH,
)
from ..memory.console import load_console_authorities
from ..memory.feedback import validate_memory_feedback
from ..memory.lifecycle import load_run_learning_session
from ..memory.review import validate_learning_report
from ..planning.plan import validate_plan
from ..tickets.tracking import validate_triage
from .contract import validate_orchestration_state
from .lanes import is_pending_binding_recovery
from .run_next_authority import (
    bind_persisted_attachment_lease_authority,
    ensure_peer,
    handoffs_by_assignment,
    bind_persisted_bootstrap_authority,
    load_network_authority,
    load_packets,
    read_regular,
    require_exact_final_report,
    validation_receipt,
)
from .run_next_bootstrap import orchestration_start_action
from .run_next_contract import (
    RUN_NEXT_ACTION_KINDS,
    build_run_next_action,
    command_argv,
    input_schema,
    validate_run_next_action,
)
from .run_next_execution import (
    active_assignment_action,
    assignment_projection,
    browser_binding_open_action,
    browser_binding_resume_action,
    claim_command,
    handoff_validation_action,
    lineage_required_actor,
    required_handoff_action,
)
from .run_next_delivery import reduce_post_ledger_delivery
from .run_next_learning import blocked_learning_action
from .run_next_preplan import reduce_preplan
from .run_next_remediation import reduce_remediation_delivery
from .run_next_review import (
    load_reviewed_learning_authority,
    memory_review_action,
)
from .scheduler import schedule_ready_assignments
from .storage import validate_run_layout
__all__ = ["RUN_NEXT_ACTION_KINDS", "reduce_run_next", "validate_run_next_action"]
def _finalization_argv(
    run_dir: Path, evaluated_at: str, session: dict[str, Any]
) -> tuple[str, list[str]]:
    values = [
        "--plan", str(run_dir / "plan.json"),
        "--ledger", str(run_dir / "ledger.json"),
        "--handoffs-dir", str(run_dir / "handoffs"),
        "--manifest", str(run_dir / "tickets" / "manifest.json"),
        "--out", str(run_dir / "report.json"),
    ]
    optional = (
        ("--triage", run_dir / "triage.json"),
        ("--tracker-scan", run_dir / "tickets" / "tracker-scan.json"),
        ("--results", run_dir / "tickets" / "results.json"),
        ("--action-review", run_dir / "tickets" / "action-review.json"),
        ("--action-selection", run_dir / "tickets" / "action-selection.json"),
        ("--remediation-plan", run_dir / "tickets" / "remediation-plan.json"),
        ("--commit-results", run_dir / "tickets" / "commit-results.json"),
        ("--pr-manifest", run_dir / "tickets" / "pr-manifest.json"),
        ("--pr-results", run_dir / "tickets" / "pr-results.json"),
        ("--resolution-results", run_dir / "tickets" / "resolution-results.json"),
        ("--decision-queue", run_dir / "tickets" / "decision-queue.json"),
        ("--decision-results", run_dir / "tickets" / "decision-results.json"),
        ("--orchestration-summary", run_dir / "orchestration" / "summary.json"),
        ("--runtime-observations", run_dir / "observations" / "runtime-observations.json"),
        ("--observation-triage", run_dir / "observations" / "triage.json"),
    )
    for flag, path in optional:
        if path.is_file():
            values.extend([flag, str(path)])
    for flag, path in (
        ("--fix-handoffs-dir", run_dir / "fixes"),
        ("--retest-handoffs-dir", run_dir / "retests"),
    ):
        if path.is_dir():
            values.extend([flag, str(path)])
    if session["effective_mode"] == "read-write":
        values.extend(["--learning-evaluated-at", evaluated_at])
    return command_argv("finalize", *values)


def _peer_or_claim_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    session: dict[str, Any],
    state: dict[str, Any],
    lock: dict[str, Any],
    packets: dict[str, dict[str, Any]],
    handoffs: dict[str, tuple[Path, dict[str, Any]]],
    selection: dict[str, Any] | None,
    locks: dict[str, dict[str, Any]],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    peer, missing = ensure_peer(
        run_dir=run_dir,
        plan=plan,
        session=session,
        state=state,
        lock=lock,
        handoffs=handoffs,
        evaluated_at=evaluated_at,
        selection=selection,
        authorities=authorities,
    )
    if missing is not None:
        if missing["reason"] == "observation-triage-required":
            return _observation_input_action(
                run_dir, run_id, evaluated_at, authorities
            )
        if missing["reason"] == "console-annotation-required":
            return _console_annotation_action(
                run_dir,
                run_id,
                evaluated_at,
                Path(missing["observations"]),
                authorities,
            )
        source_lock = locks[missing["assignment_id"]]
        source = handoffs.get(source_lock["assignment_id"])
        if missing["reason"] == "handoff-required":
            return required_handoff_action(
                run_dir=run_dir,
                run_id=run_id,
                evaluated_at=evaluated_at,
                lock=source_lock,
                packet=packets[source_lock["assignment_id"]],
                state=state,
                authorities=authorities,
            )
        assert source is not None
        return handoff_validation_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            lock=source_lock,
            packet=packets[source_lock["assignment_id"]],
            handoff_path=source[0],
            handoff=source[1],
            state=state,
            authorities=authorities,
        )
    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == lock["assignment_id"]
    )
    if lane["status"] in {"reserved", "fallback-pending"}:
        return browser_binding_open_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            state=state,
            lock=lock,
            packet=packets[lock["assignment_id"]],
            authorities=authorities,
        )
    if is_pending_binding_recovery(lane):
        return browser_binding_resume_action(
            run_dir=run_dir, run_id=run_id, evaluated_at=evaluated_at,
            state=state, lock=lock,
            packet=packets[lock["assignment_id"]],
            authorities=authorities,
        )
    claim_id = f"claim-{lock['assignment_id']}"
    command, argv = claim_command(
        run_dir, state, lock["assignment_id"], claim_id, "claim-requested"
    )
    paths = {
        "packet": run_dir / "packets" / lock["assignment_id"] / "packet.json",
        "orchestration-state": run_dir / "orchestration" / "state.json",
    }
    if peer is not None:
        paths["peer-insights"] = (
            run_dir / "learning" / "peer-insights" / f"{lock['assignment_id']}.json"
        )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="claim-request-required",
        command=command,
        argv=argv,
        paths=paths,
        authorities=authorities,
        assignment=assignment_projection(lock, packets[lock["assignment_id"]]),
        required_actor=lineage_required_actor(
            state, lock, packets[lock["assignment_id"]]
        ),
    )
def _all_handoff_authority(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    state: dict[str, Any],
    locks: dict[str, dict[str, Any]],
    packets: dict[str, dict[str, Any]],
    handoffs: dict[str, tuple[Path, dict[str, Any]]],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> AcceptedHandoffs | dict[str, Any]:
    receipt_values: dict[str, dict[str, Any]] = {}
    for lock in sorted(
        locks.values(), key=lambda item: (item["knowledge_wave"], item["assignment_id"])
    ):
        source = handoffs.get(lock["assignment_id"])
        if source is None:
            return required_handoff_action(
                run_dir=run_dir,
                run_id=run_id,
                evaluated_at=evaluated_at,
                lock=lock,
                packet=packets[lock["assignment_id"]],
                state=state,
                authorities=authorities,
            )
        receipt_value = validation_receipt(run_dir, plan, state, source[1])
        if receipt_value is None:
            return handoff_validation_action(
                run_dir=run_dir,
                run_id=run_id,
                evaluated_at=evaluated_at,
                lock=lock,
                packet=packets[lock["assignment_id"]],
                handoff_path=source[0],
                handoff=source[1],
                state=state,
                authorities=authorities,
            )
        authorities[f"handoff-{lock['assignment_id']}"] = source
        authorities[f"receipt-{lock['assignment_id']}"] = receipt_value
        receipt_values[source[1]["attempt_lineage_id"]] = receipt_value[1]
    return AcceptedHandoffs(
        sorted(
            [(path.name, handoff) for path, handoff in handoffs.values()],
            key=lambda row: row[0],
        ),
        receipt_values,
        state,
    )
def _observation_input_action(
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    input_path = run_dir / "observations" / "triage-decisions.json"
    command, argv = command_argv(
        "reconcile-observations", "--run-dir", str(run_dir), "--input", str(input_path)
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="observation-triage-required",
        command=command,
        argv=argv,
        paths={"input": input_path, "observations": run_dir / "observations" / "runtime-observations.json"},
        authorities=authorities,
        required_input=input_schema(
            input_path,
            f"{SCHEMA_VERSION}#observation-triage-decisions",
            ["decision_id", "disposition", "occurrence_id"],
        ),
    )


def _console_annotation_action(
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    observations_path: Path,
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    command, argv = command_argv(
        "learning-console-annotations",
        "--run-dir", str(run_dir),
        "--plan", str(run_dir / "plan.json"),
        "--observations", str(observations_path),
        "--evaluated-at", evaluated_at,
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="console-annotation-required",
        command=command,
        argv=argv,
        paths={"observations": observations_path},
        authorities=authorities,
    )


def _feedback_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    command, argv = command_argv(
        "learning-feedback",
        "--run-dir", str(run_dir),
        "--plan", str(run_dir / "plan.json"),
        "--ledger", str(run_dir / "ledger.json"),
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="feedback-seal-required",
        command=command,
        argv=argv,
        paths={
            "feedback": run_dir / "learning" / "feedback.json",
            "packet-index": run_dir / "packets" / "index.json",
        },
        authorities=authorities,
    )


def _reduce_completed_run(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    session: dict[str, Any],
    state: dict[str, Any],
    locks: dict[str, dict[str, Any]],
    packets: dict[str, dict[str, Any]],
    packet_index: dict[str, Any],
    packet_set: dict[str, Any],
    selection: dict[str, Any] | None,
    handoffs: dict[str, tuple[Path, dict[str, Any]]],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
    expected_final_report: Mapping[str, Any] | None,
) -> dict[str, Any]:
    accepted_or_action = _all_handoff_authority(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        state=state,
        locks=locks,
        packets=packets,
        handoffs=handoffs,
        authorities=authorities,
    )
    if isinstance(accepted_or_action, dict):
        return accepted_or_action
    accepted = accepted_or_action
    plan_path = run_dir / "plan.json"
    triage_path = run_dir / "triage.json"
    triage = (
        validate_triage(read_regular(triage_path), plan, "triage:$")
        if triage_path.is_file()
        else None
    )
    runtime_observations, observation_triage = load_network_authority(run_dir, plan)
    if (
        runtime_observations is not None
        and runtime_observations["occurrences"]
        and observation_triage is None
    ):
        return _observation_input_action(
            run_dir, run_id, evaluated_at, authorities
        )
    ledger_path = run_dir / "ledger.json"
    if not ledger_path.is_file():
        command, argv = command_argv(
            "merge",
            "--plan", str(plan_path),
            "--run-dir", str(run_dir),
            "--handoffs-dir", str(run_dir / "handoffs"),
            *(["--triage", str(triage_path)] if triage is not None else []),
            "--out", str(ledger_path),
        )
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="command",
            reason_code="ledger-merge-required",
            command=command,
            argv=argv,
            paths={"handoffs": run_dir / "handoffs", "ledger": ledger_path},
            authorities=authorities,
        )
    ledger = validate_canonical_ledger(
        read_regular(ledger_path),
        plan,
        accepted,
        triage,
        "ledger:$",
        validation_receipts=accepted.validation_receipts,
        orchestration_state=state,
    )
    authorities["ledger"] = (ledger_path, ledger)
    if session["effective_mode"] != "off":
        if selection is None:
            fail("enabled learning requires canonical selection", str(run_dir))
        console_authorities, missing_console_source = load_console_authorities(
            run_dir, plan, session, selection
        )
        if missing_console_source is not None:
            return _console_annotation_action(
                run_dir,
                run_id,
                evaluated_at,
                missing_console_source,
                authorities,
            )
        feedback_path = run_dir / "learning" / "feedback.json"
        if not feedback_path.is_file():
            return _feedback_action(
                run_dir=run_dir,
                run_id=run_id,
                evaluated_at=evaluated_at,
                authorities=authorities,
            )
        feedback = validate_memory_feedback(
            read_regular(feedback_path),
            plan=plan,
            memory_selection=selection,
            packet_index=packet_index,
            packets=packet_set,
            validation_receipts=accepted.validation_receipts,
            ledger=ledger,
            console_authorities=console_authorities,
        )
        authorities["memory-feedback"] = (feedback_path, feedback)
    delivery_action, manifest, action_review, action_selection = (
        reduce_post_ledger_delivery(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            plan=plan,
            ledger=ledger,
            authorities=authorities,
        )
    )
    if delivery_action is not None:
        return delivery_action
    assert manifest is not None
    scan = (
        authorities["tracker-scan"][1]
        if "tracker-scan" in authorities
        else None
    )
    remediation_action = reduce_remediation_delivery(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        results=(
            authorities["ticket-results"][1]
            if "ticket-results" in authorities
            else None
        ),
        scan=scan,
        review=action_review,
        selection=action_selection,
        authorities=authorities,
    )
    if remediation_action is not None:
        return remediation_action
    report_path = run_dir / "report.json"
    report = expect_object(read_regular(report_path), "report:$")
    if report.get("kind") == "qa-run-report" and report.get("status") == "pending":
        command, argv = _finalization_argv(run_dir, evaluated_at, session)
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="command",
            reason_code="finalization-required",
            command=command,
            argv=argv,
            paths={"report": report_path},
            authorities=authorities,
        )
    if report.get("kind") != "final-report":
        fail("canonical report is neither pending nor finalized", str(report_path))
    report = require_exact_final_report(
        report_path, report, expected_final_report
    )
    authorities["final-report"] = (report_path, report)
    if (
        plan["contract"]["ticketing"]["mode"] == "auto"
        and report["tickets"]["next_action"]["required"]
    ):
        fail("automatic ticketing cannot terminate with unresolved work", "final-report:$.tickets")
    if (
        plan["contract"]["remediation"]["mode"] == "auto"
        and action_selection is not None
        and action_selection["fix"]
        and report["remediation"]["status"] != "complete"
    ):
        fail("automatic remediation cannot terminate with unresolved work", "final-report:$.remediation")
    reviewed_path = run_dir / LEARNING_REVIEWED_REPORT_RELATIVE_PATH
    if reviewed_path.is_file():
        reviewed_path, reviewed = load_reviewed_learning_authority(
            run_dir=run_dir,
            session=session,
            authorities=authorities,
        )
        if reviewed["next_action"] == "none":
            return build_run_next_action(
                run_id=run_id,
                evaluated_at=evaluated_at,
                action_kind="complete",
                reason_code=(
                    "run-complete"
                    if reviewed["status"] == "complete"
                    else "run-complete-learning-partial"
                ),
                command=None,
                argv=[],
                paths={"report": report_path, "learning-report": reviewed_path},
                authorities=authorities,
            )
    learning = expect_object(report.get("learning"), "report:$.learning")
    if learning.get("status") == "blocked":
        return blocked_learning_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            report_path=report_path,
            authorities=authorities,
        )
    if learning.get("next_action") == "memory-review":
        return memory_review_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            session=session,
            authorities=authorities,
        )
    learning_report_path = run_dir / LEARNING_REPORT_RELATIVE_PATH
    if learning_report_path.is_file():
        learning_report = validate_learning_report(read_regular(learning_report_path))
        authorities["learning-report"] = (learning_report_path, learning_report)
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="complete",
        reason_code="run-complete",
        command=None,
        argv=[],
        paths={"report": report_path},
        authorities=authorities,
    )


def reduce_run_next(
    run_dir: Path | str,
    *,
    evaluated_at: str,
    expected_final_report: Mapping[str, Any] | None = None,
    assignment_id: str | None = None,
) -> dict[str, Any]:
    """Load canonical run state and reduce it to one exact machine action."""

    resolved = Path(run_dir).expanduser().resolve()
    run_id = resolved.name
    requested_assignment_id = (
        None
        if assignment_id is None
        else expect_stable_id(assignment_id, "assignment_id")
    )
    validate_run_layout(resolved.parents[2], run_id)
    authorities: dict[str, tuple[Path, Mapping[str, Any]]] = {}
    session_path = resolved / LEARNING_SESSION_RELATIVE_PATH
    session = load_run_learning_session(resolved)
    authorities["learning-session"] = (session_path, session)
    preplan_action, intake = reduce_preplan(
        run_dir=resolved,
        run_id=run_id,
        evaluated_at=evaluated_at,
        session=session,
        authorities=authorities,
    )
    if preplan_action is not None:
        if requested_assignment_id is not None:
            fail(
                "assignment-scoped run-next requires initialized orchestration",
                "assignment_id",
            )
        return preplan_action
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
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="command",
            reason_code="packet-generation-required",
            command=command,
            argv=argv,
            paths={"plan": plan_path, "packets": resolved / "packets"},
            authorities=authorities,
        )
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
        if requested_assignment_id is not None:
            fail(
                "assignment-scoped run-next requires initialized orchestration",
                "assignment_id",
            )
        return orchestration_start_action(
            run_dir=resolved,
            run_id=run_id,
            evaluated_at=evaluated_at,
            plan=plan,
            packets=packets,
            authorities=authorities,
        )
    state = validate_orchestration_state(
        read_regular(state_path),
        "orchestration-state:$",
        allow_open_final=True,
        expected_plan_digest=document_digest(plan),
        expected_plan=plan,
    )
    bind_persisted_bootstrap_authority(resolved, plan, state, authorities)
    authorities["orchestration-state"] = (state_path, state)
    locks = {item["assignment_id"]: item for item in state["assignment_locks"]}
    lanes = {
        item["assignment_id"]: item for item in state["assignment_lanes"]
    }
    if requested_assignment_id is not None and requested_assignment_id not in locks:
        fail(
            "assignment-scoped run-next references an unknown assignment",
            "assignment_id",
            details=requested_assignment_id,
        )
    if (
        requested_assignment_id is not None
        and lanes[requested_assignment_id]["status"] == "pending"
    ):
        fail(
            "assignment-scoped run-next requires a scheduler reservation",
            "assignment_id",
            details=requested_assignment_id,
        )
    if requested_assignment_id is None and schedule_ready_assignments(state)[1]:
        command, argv = command_argv(
            "orchestration-schedule-ready", "--run-dir", str(resolved),
            "--expected-state-digest", state["content_digest"],
        )
        return build_run_next_action(
            run_id=run_id, evaluated_at=evaluated_at, action_kind="command",
            reason_code="orchestration-schedule-required", command=command, argv=argv,
            paths={"orchestration-state": state_path}, authorities=authorities,
        )
    lineages = {item["assignment_id"]: item for item in state["attempt_lineages"]}
    active = sorted(
        (
            locks[assignment_id]
            for assignment_id, lineage in lineages.items()
            if lineage["segments"][-1]["status"] == "active"
        ),
        key=lambda item: (item["knowledge_wave"], item["assignment_id"]),
    )
    if requested_assignment_id is not None:
        active = [
            item for item in active
            if item["assignment_id"] == requested_assignment_id
        ]
    if active:
        lock = active[0]
        lease_status, attachment_lease = bind_persisted_attachment_lease_authority(
            resolved,
            state,
            lock["assignment_id"],
            evaluated_at,
            authorities,
        )
        return active_assignment_action(
            run_dir=resolved,
            run_id=run_id,
            evaluated_at=evaluated_at,
            state=state,
            lock=lock,
            packet=packets[lock["assignment_id"]],
            authorities=authorities,
            attachment_lease_status=lease_status,
            attachment_lease=attachment_lease,
        )
    completed = {
        assignment_id
        for assignment_id, lineage in lineages.items()
        if lineage["segments"][-1]["status"] == "completed"
    }
    unstarted = [item for key, item in locks.items() if key not in lineages]
    ready = sorted(
        (
            item
            for item in unstarted
            if set(item["depends_on_assignment_ids"]).issubset(completed)
            and set(item["knowledge_depends_on_assignment_ids"]).issubset(completed)
        ),
        key=lambda item: (item["knowledge_wave"], item["assignment_id"]),
    )
    if requested_assignment_id is not None:
        ready = [
            item for item in ready
            if item["assignment_id"] == requested_assignment_id
        ]
    handoffs = handoffs_by_assignment(resolved, plan, state)
    if ready:
        return _peer_or_claim_action(
            run_dir=resolved,
            run_id=run_id,
            evaluated_at=evaluated_at,
            plan=plan,
            session=session,
            state=state,
            lock=ready[0],
            packets=packets,
            handoffs=handoffs,
            selection=selection,
            locks=locks,
            authorities=authorities,
        )
    if unstarted:
        fail(
            "no unstarted assignment has satisfied canonical dependencies",
            "orchestration-state:$.assignment_locks",
            details=sorted(item["assignment_id"] for item in unstarted),
        )
    return _reduce_completed_run(
        run_dir=resolved,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        session=session,
        state=state,
        locks=locks,
        packets=packets,
        packet_index=packet_index,
        packet_set=packet_set,
        selection=selection,
        handoffs=handoffs,
        authorities=authorities,
        expected_final_report=expected_final_report,
    )
