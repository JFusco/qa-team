"""Validation-only CLI command handling."""
from __future__ import annotations

from typing import Any, Callable

from ..execution.capture import validate_capture_index, validate_capture_index_files
from .authority import (
    _effective_retest_artifacts_root,
    _read_retry_retests,
    load_action_selection_authority,
    load_ledger_authority,
    load_remediation_authority,
)
from ..core import (
    EXIT_USAGE,
    HarnessError,
    SCHEMA_VERSION,
    document_digest,
    expect_object,
    expect_string,
    fail,
    read_json,
    verify_artifact_seal,
)
from ..execution.handoff import validate_handoff
from ..execution.handoff_receipts import handoff_assignment_id
from ..execution.observations import (
    validate_observation_log,
    validate_observation_triage,
)
from ..orchestration import (
    validate_orchestration_state,
    validate_orchestration_summary,
)
from ..orchestration.storage import validate_run_layout
from ..planning.intake import validate_intake
from ..execution.ledger import load_handoffs, validate_canonical_ledger
from ..planning.plan import validate_plan
from ..planning.routing import validate_agent_packet
from ..remediation.pr import (
    validate_pr_manifest,
    validate_pr_results,
)
from ..remediation.workflow import (
    load_fix_handoffs,
    validate_commit_results,
    validate_fix_handoff,
    validate_remediation_plan,
)
from ..remediation.retest import (
    load_retest_handoffs,
    validate_decision_results,
    validate_resolution_results,
    validate_retest_handoff,
)
from ..tickets.manifest import validate_manifest
from ..tickets.action_review import validate_action_review, validate_action_selection
from ..tickets.action_review import selected_actions_by_tracking
from ..tickets.ticket_action import ticket_action_digests_by_tracking
from ..tickets.screenshots import validate_screenshot_outcomes
from ..tickets.tracking import validate_ticket_results, validate_tracker_scan, validate_triage
from ..memory import validate_console_observations, validate_memory_artifact

MEMORY_ARTIFACT_KINDS = {
    "memory-query",
    "memory-results",
    "memory-selection",
    "memory-candidates",
    "memory-promotion",
    "memory-catalog",
}


def validate_generated_envelope(
    value: Any, kind: str, run_id: str, path: str = "$"
) -> dict[str, Any]:
    obj = expect_object(value, path)
    if obj.get("schema_version") != SCHEMA_VERSION:
        fail(
            f"schema_version must be {SCHEMA_VERSION}; restart unfinished browser QA from a fresh template",
            f"{path}.schema_version",
        )
    if obj.get("kind") != kind or obj.get("run_id") != run_id:
        fail(f"expected {kind} for run {run_id}", path)
    return obj


def require_arguments(args: Any, names: tuple[str, ...], kind: str) -> None:
    missing = [name for name in names if getattr(args, name) is None]
    if missing:
        options = ", ".join(f"--{name.replace('_', '-')}" for name in names)
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"{options} are required for {kind}")


def _validate_ledger_or_manifest(value: Any, args: Any) -> None:
    if args.kind == "ledger":
        require_arguments(args, ("plan", "handoffs_dir"), args.kind)
        plan = validate_plan(read_json(args.plan), "plan:$")
        handoffs, triage = load_ledger_authority(args, plan)
        validate_canonical_ledger(value, plan, handoffs, triage)
        return
    require_arguments(args, ("plan", "ledger", "handoffs_dir"), args.kind)
    plan = validate_plan(read_json(args.plan), "plan:$")
    handoffs, triage = load_ledger_authority(args, plan)
    ledger = validate_canonical_ledger(
        read_json(args.ledger), plan, handoffs, triage, "ledger:$"
    )
    scan = validate_tracker_scan(read_json(args.tracker_scan), plan) if args.tracker_scan else None
    if args.kind == "ticket-manifest":
        validate_manifest(value, plan, ledger, scan)
        return
    require_arguments(args, ("manifest",), args.kind)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    action_review, action_selection = load_action_selection_authority(
        args, plan, ledger, manifest, scan
    )
    if args.kind == "ticket-results":
        if action_selection is None:
            raise HarnessError(
                EXIT_USAGE, "ACTION_SELECTION_REQUIRED",
                "ticket-result validation requires developer action authority",
            )
        validate_ticket_results(
            value,
            plan["run_id"],
            expected_manifest_digest=document_digest(manifest),
            manifest=manifest,
            authorized_actions=selected_actions_by_tracking(action_selection),
            authorized_ticket_action_digests=ticket_action_digests_by_tracking(
                plan, ledger, manifest, action_review, action_selection, scan
            ),
        )
        return
    ticket_results = (
        validate_ticket_results(
            read_json(args.ticket_results),
            plan["run_id"],
            expected_manifest_digest=document_digest(manifest),
            manifest=manifest,
            authorized_actions=(
                selected_actions_by_tracking(action_selection)
                if action_selection is not None else None
            ),
            authorized_ticket_action_digests=(
                ticket_action_digests_by_tracking(
                    plan, ledger, manifest, action_review, action_selection, scan
                )
                if action_selection is not None else None
            ),
        )
        if args.ticket_results
        else None
    )
    validate_remediation_plan(
        value,
        plan,
        ledger,
        manifest,
        ticket_results,
        scan,
        action_review=action_review,
        action_selection=action_selection,
    )


def _load_action_authority(
    args: Any,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    require_arguments(args, ("plan", "ledger", "handoffs_dir", "manifest"), args.kind)
    plan = validate_plan(read_json(args.plan), "plan:$")
    handoffs, triage = load_ledger_authority(args, plan)
    ledger = validate_canonical_ledger(
        read_json(args.ledger), plan, handoffs, triage, "ledger:$"
    )
    scan = (
        validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$")
        if args.tracker_scan
        else None
    )
    manifest = validate_manifest(
        read_json(args.manifest), plan, ledger, scan, "manifest:$"
    )
    return plan, ledger, manifest, scan


def _validate_remediation_artifact(value: Any, args: Any) -> None:
    require_arguments(args, ("plan", "remediation_plan"), args.kind)
    plan = validate_plan(read_json(args.plan), "plan:$")
    _, _, _, _, remediation_plan = load_remediation_authority(args, plan)
    if args.kind == "fix-handoff":
        validate_fix_handoff(value, plan, remediation_plan)
        return
    require_arguments(args, ("fix_handoffs_dir",), args.kind)
    fix_handoffs = load_fix_handoffs(args.fix_handoffs_dir, plan, remediation_plan)
    retry_retests = _read_retry_retests(args.retest_handoffs_dir)
    artifacts_root = _effective_retest_artifacts_root(args)
    if args.kind == "commit-results":
        commit_results = validate_commit_results(
            value,
            plan,
            remediation_plan,
            fix_handoffs,
            retest_handoffs=retry_retests,
        )
        if retry_retests:
            require_arguments(args, ("pr_manifest", "pr_results"), args.kind)
            validate_pr_manifest(
                read_json(args.pr_manifest),
                plan,
                remediation_plan,
                fix_handoffs,
                commit_results,
                "pr-manifest:$",
                retest_handoffs=retry_retests,
                pr_results=read_json(args.pr_results),
                artifacts_root=artifacts_root,
            )
        return
    require_arguments(args, ("commit_results",), args.kind)
    commit_results = validate_commit_results(
        read_json(args.commit_results),
        plan,
        remediation_plan,
        fix_handoffs,
        "commit-results:$",
        retest_handoffs=retry_retests,
    )
    prior_pr_results = (
        value if args.kind == "pr-results" else read_json(args.pr_results) if args.pr_results else None
    )
    if args.kind == "pr-manifest":
        validate_pr_manifest(
            value,
            plan,
            remediation_plan,
            fix_handoffs,
            commit_results,
            retest_handoffs=retry_retests,
            pr_results=prior_pr_results,
            artifacts_root=artifacts_root,
        )
        return
    require_arguments(args, ("pr_manifest",), args.kind)
    pr_manifest = validate_pr_manifest(
        read_json(args.pr_manifest),
        plan,
        remediation_plan,
        fix_handoffs,
        commit_results,
        "pr-manifest:$",
        retest_handoffs=retry_retests,
        pr_results=prior_pr_results,
        artifacts_root=artifacts_root,
    )
    if args.kind == "pr-results":
        validate_pr_results(value, plan, pr_manifest)
        return
    require_arguments(args, ("pr_results",), args.kind)
    pr_results = validate_pr_results(read_json(args.pr_results), plan, pr_manifest, "pr-results:$")
    if args.kind == "retest-handoff":
        validate_retest_handoff(
            value,
            plan,
            remediation_plan,
            pr_manifest,
            pr_results,
            artifacts_root=artifacts_root,
        )
        return
    require_arguments(args, ("retest_handoffs_dir",), args.kind)
    retests = load_retest_handoffs(
        args.retest_handoffs_dir,
        plan,
        remediation_plan,
        pr_manifest,
        pr_results,
        artifacts_root=artifacts_root,
        fix_handoffs=fix_handoffs,
    )
    validate_resolution_results(value, plan, remediation_plan, pr_results, retests)


def validate_artifact(args: Any) -> Any:
    if args.receipt_out is not None and args.kind != "handoff":
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "--receipt-out is valid only with --kind handoff",
        )
    if args.run_dir is not None and args.kind not in {
        "handoff",
        "orchestration-state",
    }:
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "--run-dir is valid only with --kind handoff or orchestration-state",
        )
    if args.previous_intake is not None and args.kind != "intake":
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "--previous-intake is valid only with --kind intake",
        )
    value = read_json(args.input)
    if args.kind == "runtime-observations":
        validate_observation_log(value, args.run_id)
        return value
    if args.kind == "observation-triage":
        require_arguments(args, ("observation_log",), args.kind)
        observation_log = validate_observation_log(read_json(args.observation_log))
        validate_observation_triage(value, observation_log)
        return value
    if args.kind == "screenshot-outcomes":
        validate_screenshot_outcomes(value, args.run_id)
        return value
    if args.kind == "developer-action-review":
        plan, ledger, manifest, scan = _load_action_authority(args)
        validate_action_review(
            value,
            plan=plan,
            ledger=ledger,
            manifest=manifest,
            scan=scan,
        )
        return value
    if args.kind == "action-selection":
        require_arguments(args, ("action_review",), args.kind)
        plan, ledger, manifest, scan = _load_action_authority(args)
        review = validate_action_review(
            read_json(args.action_review),
            "action-review:$",
            plan=plan,
            ledger=ledger,
            manifest=manifest,
            scan=scan,
        )
        validate_action_selection(
            value,
            review,
            plan=plan,
            ledger=ledger,
            manifest=manifest,
            scan=scan,
        )
        return value
    if args.kind == "orchestration-state":
        require_arguments(args, ("plan", "run_dir"), args.kind)
        supplied_plan = validate_plan(read_json(args.plan), "plan:$")
        run_dir = args.run_dir.resolve()
        validate_run_layout(run_dir.parents[2], run_dir.name)
        canonical_plan_path = run_dir / "plan.json"
        if canonical_plan_path.is_symlink():
            fail("canonical run plan must not be a symlink", str(canonical_plan_path))
        plan = validate_plan(read_json(canonical_plan_path), "canonical-plan:$")
        if document_digest(supplied_plan) != document_digest(plan):
            fail("supplied plan does not match the canonical run plan", "plan:$")
        validate_orchestration_state(
            value,
            allow_open_final=True,
            expected_plan_digest=document_digest(plan),
            expected_plan=plan,
        )
        return value
    if args.kind == "orchestration-summary":
        validate_orchestration_summary(value, expected_run_id=args.run_id)
        return value
    if args.kind == "console-observations":
        require_arguments(args, ("plan",), args.kind)
        plan = validate_plan(read_json(args.plan), "plan:$")
        validate_console_observations(value, plan=plan)
        return value
    if args.kind in MEMORY_ARTIFACT_KINDS:
        context: dict[str, Any] = {}
        if args.kind == "memory-results":
            require_arguments(args, ("memory_query",), args.kind)
            context["query"] = validate_memory_artifact(
                read_json(args.memory_query), "memory-query"
            )
        elif args.kind == "memory-selection":
            require_arguments(args, ("plan", "memory_results"), args.kind)
            context["plan"] = validate_plan(read_json(args.plan), "plan:$")
            context["results"] = validate_memory_artifact(
                read_json(args.memory_results), "memory-results"
            )
        elif args.kind == "memory-candidates" and args.plan:
            context["plan"] = validate_plan(read_json(args.plan), "plan:$")
        elif args.kind == "memory-promotion" and args.memory_candidates:
            context["candidates"] = validate_memory_artifact(
                read_json(args.memory_candidates), "memory-candidates"
            )
        validate_memory_artifact(value, args.kind, **context)
        return value
    if args.kind == "intake":
        previous = read_json(args.previous_intake) if args.previous_intake else None
        validate_intake(value, previous_intake=previous)
        return value
    if args.kind == "plan":
        validate_plan(value)
        return value
    if args.kind == "capture-index":
        require_arguments(args, ("plan", "artifacts_root"), args.kind)
        plan = validate_plan(read_json(args.plan), "plan:$")
        capture_index = validate_capture_index(value, "capture-index:$", plan=plan)
        validate_capture_index_files(capture_index, args.artifacts_root, plan=plan)
        return value
    if args.kind in {"handoff", "triage", "tracker-scan"}:
        require_arguments(args, ("plan",), args.kind)
        plan = validate_plan(read_json(args.plan), "plan:$")
        validator: Callable[..., Any] = {
            "handoff": validate_handoff,
            "triage": validate_triage,
            "tracker-scan": validate_tracker_scan,
        }[args.kind]
        validated = validator(value, plan)
        if args.kind == "handoff":
            require_arguments(args, ("run_dir", "receipt_out"), args.kind)
            assignment_id = handoff_assignment_id(validated)
            packet = validate_agent_packet(
                read_json(args.run_dir / "packets" / assignment_id / "packet.json"),
                plan,
                expected_assignment_id=assignment_id,
                path=f"packet:{assignment_id}:$",
            )
            if packet["content_digest"] != validated["packet_digest"]:
                fail(
                    "handoff packet_digest does not match its physical assignment packet",
                    "handoff:$.packet_digest",
                )
            if packet["attempt_lineage_id"] != validated["attempt_lineage_id"]:
                fail(
                    "handoff attempt lineage does not match its physical assignment packet",
                    "handoff:$.attempt_lineage_id",
                )
        return validated
    if args.kind in {"ledger", "ticket-manifest", "ticket-results", "remediation-plan"}:
        _validate_ledger_or_manifest(value, args)
        return value
    if args.kind in {
        "fix-handoff",
        "commit-results",
        "pr-manifest",
        "pr-results",
        "retest-handoff",
        "resolution-results",
    }:
        _validate_remediation_artifact(value, args)
        return value
    if args.kind == "decision-results":
        require_arguments(args, ("decision_queue",), args.kind)
        raw_queue = expect_object(read_json(args.decision_queue), "decision-queue:$")
        run_id = expect_string(raw_queue.get("run_id"), "decision-queue:$.run_id")
        queue = validate_generated_envelope(
            raw_queue, "decision-queue", run_id, "decision-queue:$"
        )
        verify_artifact_seal(queue, "decision-queue:$")
        validate_decision_results(value, queue)
        return value
    raise HarnessError(  # pragma: no cover - argparse owns the choice boundary
        EXIT_USAGE, "USAGE_ERROR", f"unsupported validation kind: {args.kind}"
    )
