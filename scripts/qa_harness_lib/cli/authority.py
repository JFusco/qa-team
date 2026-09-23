"""Canonical authority loading and retest-path resolution for the CLI."""
from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..core import (
    EXIT_VALIDATION,
    EXIT_USAGE,
    HarnessError,
    document_digest,
    expect_object,
    read_json,
    seal_artifact,
)
from ..execution.finalization import finalize_run
from ..execution.ledger import load_handoffs, validate_canonical_ledger
from ..memory import validate_memory_feedback
from ..memory.console import load_console_authorities
from ..memory.learning_summary import blocked_memory_learning_summary
from ..memory.lifecycle import load_run_learning_session
from ..memory.run_finalization_artifacts import load_finalization_delivery
from ..orchestration.storage import validate_run_layout
from ..orchestration.session_cleanup import assert_session_cleanup
from ..planning.plan import validate_plan
from ..remediation.pr import validate_pr_manifest, validate_pr_results
from ..remediation.retest import load_retest_handoffs
from ..remediation.workflow import (
    load_fix_handoffs,
    validate_commit_results,
    validate_remediation_plan,
)
from ..tickets.manifest import validate_manifest
from ..tickets.action_review import (
    selected_actions_by_tracking,
    validate_action_authority,
    validate_ticket_action_authorization,
)
from ..tickets.ticket_action import (
    ticket_action_digests_by_tracking,
    validate_ticket_action,
)
from ..tickets.tracking import validate_ticket_results, validate_tracker_scan, validate_triage

__all__ = [
    "canonical_run_finalization_args",
    "load_finalization_authority",
    "load_action_selection_authority",
    "load_ledger_authority",
    "load_remediation_authority",
    "load_ticket_action_authority",
    "parse_verified_field_arguments",
]


def canonical_run_finalization_args(
    run_dir: Path | str, *, evaluated_at: str
) -> argparse.Namespace:
    """Resolve the only finalization authority accepted for a stable run.

    ``run-next`` uses this projection to rederive a persisted final report from
    the same canonical files that its own ``finalize`` action names.  Optional
    files gain authority only by occupying their fixed run-local path; callers
    cannot substitute an alternate artifact after finalization.
    """

    resolved = Path(run_dir).expanduser().resolve()
    run_id = resolved.name
    validate_run_layout(resolved.parents[2], run_id)

    def optional(relative: str) -> Path | None:
        path = resolved / relative
        return path if path.is_file() and not path.is_symlink() else None

    return argparse.Namespace(
        command="finalize",
        plan=resolved / "plan.json",
        ledger=resolved / "ledger.json",
        handoffs_dir=resolved / "handoffs",
        triage=optional("triage.json"),
        manifest=resolved / "tickets" / "manifest.json",
        tracker_scan=optional("tickets/tracker-scan.json"),
        results=optional("tickets/results.json"),
        action_review=optional("tickets/action-review.json"),
        action_selection=optional("tickets/action-selection.json"),
        remediation_plan=optional("tickets/remediation-plan.json"),
        fix_handoffs_dir=(
            resolved / "fixes"
            if optional("tickets/remediation-plan.json") is not None
            and (resolved / "fixes").is_dir()
            and not (resolved / "fixes").is_symlink()
            else None
        ),
        commit_results=optional("tickets/commit-results.json"),
        pr_manifest=optional("tickets/pr-manifest.json"),
        pr_results=optional("tickets/pr-results.json"),
        retest_handoffs_dir=(
            resolved / "retests"
            if (resolved / "retests").is_dir()
            and not (resolved / "retests").is_symlink()
            else None
        ),
        artifacts_root=None,
        resolution_results=optional("tickets/resolution-results.json"),
        decision_queue=optional("tickets/decision-queue.json"),
        decision_results=optional("tickets/decision-results.json"),
        orchestration_summary=optional("orchestration/summary.json"),
        runtime_observations=optional(
            "observations/runtime-observations.json"
        ),
        observation_triage=optional("observations/triage.json"),
        learning_evaluated_at=evaluated_at,
        out=resolved / "report.json",
    )


def _runtime_observation_path(
    args: argparse.Namespace, plan: dict[str, Any]
) -> Path | None:
    """Require the canonical observation baseline for version-neutral run layouts."""

    explicit = getattr(args, "runtime_observations", None)
    plan_path = args.plan.resolve()
    run_dir = plan_path.parent
    is_stable_run = (
        run_dir.name == plan["run_id"]
        and run_dir.parent.name == "runs"
        and run_dir.parent.parent.name == ".qa"
    )
    if not is_stable_run:
        return explicit
    canonical = run_dir / "observations" / "runtime-observations.json"
    if explicit is not None and explicit.resolve() != canonical.resolve():
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "stable-run finalization requires the canonical runtime-observations path",
        )
    if not canonical.is_file():
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "stable-run finalization requires observations/runtime-observations.json",
        )
    return canonical


def parse_verified_field_arguments(values: list[str]) -> list[dict[str, str]]:
    """Parse repeatable REFERENCE_NAME=SHA256 read-back assertions."""

    parsed: list[dict[str, str]] = []
    seen: set[str] = set()
    for value in values:
        reference_name, separator, content_digest = value.partition("=")
        if not separator or not reference_name or not content_digest:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--verified-field must be REFERENCE_NAME=sha256:<64 lowercase hex characters>",
            )
        if reference_name in seen:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                f"duplicate --verified-field reference: {reference_name}",
            )
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", content_digest):
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--verified-field must be REFERENCE_NAME=sha256:<64 lowercase hex characters>",
            )
        seen.add(reference_name)
        parsed.append({"reference_name": reference_name, "content_digest": content_digest})
    return sorted(parsed, key=lambda item: item["reference_name"])


def load_ledger_authority(args: argparse.Namespace, plan: dict[str, Any]) -> tuple[list[tuple[str, dict[str, Any]]], dict[str, Any] | None]:
    if args.handoffs_dir is None:
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--handoffs-dir is required for canonical ledger validation")
    plan_path = args.plan.resolve()
    run_dir = plan_path.parent
    is_stable_run = (
        run_dir.name == plan["run_id"]
        and run_dir.parent.name == "runs"
        and run_dir.parent.parent.name == ".qa"
    )
    if is_stable_run:
        validate_run_layout(run_dir.parents[2], plan["run_id"])
        canonical_handoffs = (run_dir / "handoffs").resolve()
        if args.handoffs_dir.resolve() != canonical_handoffs:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "stable-run ledger validation requires the canonical handoffs directory",
            )
        handoffs = load_handoffs(canonical_handoffs, plan, run_dir=run_dir)
        # Deferred import supports recursive canonical child-report validation;
        # both modules are fully initialized before this runtime boundary runs.
        from ..orchestration.referrals import load_referral_authority
        from .finalization_learning import rederive_persisted_final_report

        stamp = getattr(args, "learning_evaluated_at", None) or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        load_referral_authority(
            run_dir, plan, handoffs, evaluated_at=stamp,
            verify_child_report=lambda child, evaluated_at: rederive_persisted_final_report(
                canonical_run_finalization_args(child, evaluated_at=evaluated_at)
            ),
        )
    else:
        handoffs = load_handoffs(args.handoffs_dir, plan)
    triage = validate_triage(read_json(args.triage), plan, "triage:$") if args.triage else None
    return handoffs, triage


def load_action_selection_authority(
    args: argparse.Namespace,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Load and validate an optional action pair against current authority."""

    review_path = getattr(args, "action_review", None)
    selection_path = getattr(args, "action_selection", None)
    review = read_json(review_path) if review_path is not None else None
    selection = read_json(selection_path) if selection_path is not None else None
    return validate_action_authority(
        review,
        selection,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
        path="action-authority:$",
    )


def load_ticket_action_authority(
    args: argparse.Namespace,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
    tracking_key: str,
) -> tuple[str, dict[str, str], dict[str, str], dict[str, Any]]:
    """Resolve required current-authority approval for one provider write."""

    review, selection = load_action_selection_authority(
        args, plan, ledger, manifest, scan
    )
    if selection is None:
        raise HarnessError(
            EXIT_USAGE,
            "ACTION_SELECTION_REQUIRED",
            "provider writes require a current developer action review and selection",
        )
    action = validate_ticket_action_authorization(
        review,
        selection,
        tracking_key,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    ticket_action = validate_ticket_action(
        read_json(args.ticket_action),
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        review=review,
        selection=selection,
        tracking_key=tracking_key,
        scan=scan,
    )
    ticket_action_digests = ticket_action_digests_by_tracking(
        plan, ledger, manifest, review, selection, scan
    )
    return (
        action,
        selected_actions_by_tracking(selection),
        ticket_action_digests,
        ticket_action,
    )


def load_remediation_authority(
    args: argparse.Namespace,
    plan: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any], dict[str, Any] | None, dict[str, Any]]:
    required_paths = {
        "ledger": getattr(args, "ledger", None),
        "handoffs-dir": getattr(args, "handoffs_dir", None),
        "manifest": getattr(args, "manifest", None),
        "remediation-plan": getattr(args, "remediation_plan", None),
    }
    missing = [f"--{name}" for name, value in required_paths.items() if value is None]
    if missing:
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            f"canonical remediation validation requires {', '.join(missing)}",
        )
    handoffs, triage = load_ledger_authority(args, plan)
    ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
    scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    action_review, action_selection = load_action_selection_authority(
        args, plan, ledger, manifest, scan
    )
    if action_selection is None:
        raise HarnessError(
            EXIT_USAGE,
            "ACTION_SELECTION_REQUIRED",
            "remediation requires a current developer action review and selection",
        )
    # Deprecated --ticket-results is accepted but never gates repair validation.
    ticket_results = None
    remediation_plan = validate_remediation_plan(
        read_json(args.remediation_plan),
        plan,
        ledger,
        manifest,
        ticket_results,
        scan,
        "remediation-plan:$",
        action_review=action_review,
        action_selection=action_selection,
    )
    return ledger, scan, manifest, ticket_results, remediation_plan


def _read_retry_retests(directory: Path | None) -> list[dict[str, Any]]:
    if directory is None:
        return []
    if not directory.is_dir():
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"not a retest handoff directory: {directory}")
    return [expect_object(read_json(path), f"{path.name}:$") for path in sorted(directory.glob("*.json"))]


def _effective_retest_artifacts_root(args: argparse.Namespace) -> Path | None:
    explicit = getattr(args, "artifacts_root", None)
    directory = getattr(args, "retest_handoffs_dir", None)
    return explicit if explicit is not None else (directory.parent if directory is not None else None)


def _stable_run_dir(args: argparse.Namespace, plan: dict[str, Any]) -> Path | None:
    plan_path = args.plan.resolve()
    run_dir = plan_path.parent
    if (
        run_dir.name == plan["run_id"]
        and run_dir.parent.name == "runs"
        and run_dir.parent.parent.name == ".qa"
    ):
        return run_dir
    return None


def _load_run_learning_authority(
    args: argparse.Namespace,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    handoffs: list[tuple[str, dict[str, Any]]],
) -> dict[str, Any]:
    """Load only persisted run-local learning bytes for stable v12 finalization."""

    run_dir = _stable_run_dir(args, plan)
    if run_dir is None:
        return {
            "session": None,
            "selection": None,
            "packet_index": None,
            "packets": None,
            "receipts": None,
            "feedback": None,
            "mapper_execution": None,
            "console_authorities": [],
        }
    session = load_run_learning_session(run_dir)
    if session["effective_mode"] == "off":
        return {
            "session": session,
            "selection": None,
            "packet_index": None,
            "packets": None,
            "receipts": None,
            "feedback": None,
            "mapper_execution": None,
            "console_authorities": [],
        }
    selection, index, packets = load_finalization_delivery(
        run_dir, session, plan
    )
    from ..orchestration.mapper_execution import (
        require_plan_mapper_execution_authority,
    )

    mapper_execution = require_plan_mapper_execution_authority(run_dir, plan)
    receipts = getattr(handoffs, "validation_receipts", None)
    console_authorities, missing_console_source = load_console_authorities(
        run_dir, plan, session, selection
    )
    if missing_console_source is not None:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_CONSOLE_ANNOTATIONS_REQUIRED",
            "memory feedback requires annotations for every console source",
            path=str(missing_console_source),
        )
    feedback = validate_memory_feedback(
        read_json(run_dir / "learning" / "feedback.json"),
        plan=plan,
        memory_selection=selection,
        packet_index=index,
        packets=packets,
        validation_receipts=receipts,
        ledger=ledger,
        console_authorities=console_authorities,
    )
    return {
        "session": session,
        "selection": selection,
        "packet_index": index,
        "packets": packets,
        "receipts": receipts,
        "feedback": feedback,
        "mapper_execution": mapper_execution,
        "console_authorities": console_authorities,
    }


def _load_finalization_remediation(
    args: argparse.Namespace,
    *,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any] | None,
    scan: dict[str, Any] | None,
    action_review: dict[str, Any] | None,
    action_selection: dict[str, Any] | None,
) -> dict[str, Any]:
    """Load the optional fix/PR/retest chain as one bounded authority unit."""

    remediation_path = getattr(args, "remediation_plan", None)
    remediation = (
        validate_remediation_plan(
            read_json(remediation_path),
            plan,
            ledger,
            manifest,
            results,
            scan,
            "remediation-plan:$",
            action_review=action_review,
            action_selection=action_selection,
        )
        if remediation_path
        else None
    )
    fix_handoffs: list[Any] = []
    fixes_path = getattr(args, "fix_handoffs_dir", None)
    if fixes_path:
        if remediation is None:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--fix-handoffs-dir requires --remediation-plan",
            )
        fix_handoffs = load_fix_handoffs(fixes_path, plan, remediation)

    pr_manifest = pr_results = commit_results = None
    retest_path = getattr(args, "retest_handoffs_dir", None)
    retries = _read_retry_retests(retest_path)
    pr_manifest_path = getattr(args, "pr_manifest", None)
    if pr_manifest_path:
        if remediation is None or not fix_handoffs:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--pr-manifest requires --remediation-plan and --fix-handoffs-dir",
            )
        commit_path = getattr(args, "commit_results", None)
        if commit_path is None:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "pr-manifest requires --commit-results",
            )
        commit_results = validate_commit_results(
            read_json(commit_path),
            plan,
            remediation,
            fix_handoffs,
            "commit-results:$",
            retest_handoffs=retries,
        )
        raw_pr_results = (
            read_json(args.pr_results)
            if getattr(args, "pr_results", None)
            else None
        )
        pr_manifest = validate_pr_manifest(
            read_json(pr_manifest_path),
            plan,
            remediation,
            fix_handoffs,
            commit_results,
            "pr-manifest:$",
            retest_handoffs=retries,
            pr_results=raw_pr_results,
            artifacts_root=_effective_retest_artifacts_root(args),
        )
    if getattr(args, "pr_results", None):
        if pr_manifest is None:
            raise HarnessError(
                EXIT_USAGE, "USAGE_ERROR", "--pr-results requires --pr-manifest"
            )
        pr_results = validate_pr_results(
            read_json(args.pr_results), plan, pr_manifest, "pr-results:$"
        )

    retests: list[dict[str, Any]] = []
    if retest_path:
        if remediation is None or pr_manifest is None or pr_results is None:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--retest-handoffs-dir requires remediation plan, PR manifest, and PR results",
            )
        retests = load_retest_handoffs(
            retest_path,
            plan,
            remediation,
            pr_manifest,
            pr_results,
            artifacts_root=_effective_retest_artifacts_root(args),
            fix_handoffs=fix_handoffs,
        )
    return {
        "remediation": remediation,
        "fix_handoffs": fix_handoffs,
        "commit_results": commit_results,
        "pr_manifest": pr_manifest,
        "pr_results": pr_results,
        "retests": retests,
    }


def load_finalization_authority(args: argparse.Namespace) -> dict[str, Any]:
    """Load canonical inputs and reproduce the exact final report for one run."""

    plan = validate_plan(read_json(args.plan), "plan:$")
    stable_run_dir = _stable_run_dir(args, plan)
    if stable_run_dir is not None:
        assert_session_cleanup(stable_run_dir)
    handoffs, triage = load_ledger_authority(args, plan)
    ledger = validate_canonical_ledger(
        read_json(args.ledger), plan, handoffs, triage, "ledger:$"
    )
    scan_path = getattr(args, "tracker_scan", None)
    scan = (
        validate_tracker_scan(read_json(scan_path), plan, "tracker-scan:$")
        if scan_path
        else None
    )
    manifest_path = getattr(args, "manifest", None)
    if manifest_path is None:
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "canonical finalization validation requires --manifest",
        )
    manifest = validate_manifest(
        read_json(manifest_path), plan, ledger, scan, "manifest:$"
    )
    action_review, action_selection = load_action_selection_authority(
        args, plan, ledger, manifest, scan
    )
    ticket_action_digests = (
        ticket_action_digests_by_tracking(
            plan, ledger, manifest, action_review, action_selection, scan
        )
        if action_selection is not None else None
    )
    results_path = getattr(args, "results", None)
    results = (
        validate_ticket_results(
            read_json(results_path), plan["run_id"], "ticket-results:$",
            expected_manifest_digest=document_digest(manifest), manifest=manifest,
            authorized_actions=(
                selected_actions_by_tracking(action_selection)
                if action_selection is not None else None
            ),
            authorized_ticket_action_digests=ticket_action_digests,
        )
        if results_path else None
    )
    remediation_authority = _load_finalization_remediation(
        args,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        results=results,
        scan=scan,
        action_review=action_review,
        action_selection=action_selection,
    )
    remediation = remediation_authority["remediation"]
    fix_handoffs = remediation_authority["fix_handoffs"]
    commit_results = remediation_authority["commit_results"]
    pr_manifest = remediation_authority["pr_manifest"]
    pr_results = remediation_authority["pr_results"]
    retests = remediation_authority["retests"]

    learning_failure: HarnessError | None = None
    try:
        learning_authority = _load_run_learning_authority(
            args, plan, ledger, handoffs
        )
    except HarnessError as error:
        stable_run_dir = _stable_run_dir(args, plan)
        if stable_run_dir is None:
            raise
        learning_failure = error
        try:
            failed_session = load_run_learning_session(stable_run_dir)
        except HarnessError:
            failed_session = None
        learning_authority = {
            "session": failed_session,
            "selection": None,
            "packet_index": None,
            "packets": None,
            "receipts": None,
            "feedback": None,
            "mapper_execution": None,
            "console_authorities": [],
        }
    memory_selection = learning_authority["selection"]
    session = learning_authority["session"]
    orchestration_summary = (
        read_json(args.orchestration_summary)
        if getattr(args, "orchestration_summary", None)
        else None
    )
    observation_path = _runtime_observation_path(args, plan)
    observation_log = read_json(observation_path) if observation_path else None
    observation_triage = (
        read_json(args.observation_triage)
        if getattr(args, "observation_triage", None)
        else None
    )
    resolution_results = (
        read_json(args.resolution_results)
        if getattr(args, "resolution_results", None)
        else None
    )
    decision_queue = (
        read_json(args.decision_queue)
        if getattr(args, "decision_queue", None)
        else None
    )
    decision_results = (
        read_json(args.decision_results)
        if getattr(args, "decision_results", None)
        else None
    )
    report, exit_code = finalize_run(
        plan,
        ledger,
        manifest,
        results,
        scan,
        remediation_plan=remediation,
        pr_manifest=pr_manifest,
        pr_results=pr_results,
        fix_handoffs=fix_handoffs,
        commit_results=commit_results,
        retest_handoffs=retests,
        retest_artifacts_root=_effective_retest_artifacts_root(args),
        resolution_results=resolution_results,
        decision_queue=decision_queue,
        decision_results=decision_results,
        learning_effective_mode=(
            session["effective_mode"] if session is not None else "off"
        ),
        memory_selection=memory_selection,
        agent_packet_index=learning_authority["packet_index"],
        agent_packets=learning_authority["packets"],
        handoff_validation_receipts=learning_authority["receipts"],
        memory_feedback=learning_authority["feedback"],
        mapper_execution_authority=learning_authority["mapper_execution"],
        console_authorities=learning_authority["console_authorities"],
        orchestration_summary=orchestration_summary,
        observation_log=observation_log,
        observation_triage=observation_triage,
        action_review=action_review,
        action_selection=action_selection,
        referral_summary=getattr(handoffs, "referral_summary", None),
    )
    if learning_failure is not None:
        report["learning"] = blocked_memory_learning_summary(learning_failure)
        report = seal_artifact(
            {key: value for key, value in report.items() if key != "content_digest"}
        )
    if session is not None:
        report["learning"] = {
            **report["learning"],
            "session_digest": session["content_digest"],
            "configured_mode": session["configured_mode"],
            "effective_mode": session["effective_mode"],
            "as_of": session["as_of"],
        }
        if session["effective_mode"] == "off":
            report["learning"].update(
                {
                    "reason_code": session["reason"],
                    "next_action": (
                        "memory-enable"
                        if session["reason"] == "memory-not-configured"
                        else "none"
                    ),
                }
            )
        report = seal_artifact(
            {key: value for key, value in report.items() if key != "content_digest"}
        )
    return {
        "plan": plan,
        "handoffs": handoffs,
        "triage": triage,
        "ledger": ledger,
        "scan": scan,
        "manifest": manifest,
        "results": results,
        "remediation": remediation,
        "fix_handoffs": fix_handoffs,
        "commit_results": commit_results,
        "pr_manifest": pr_manifest,
        "pr_results": pr_results,
        "retests": retests,
        "resolution_results": resolution_results,
        "decision_queue": decision_queue,
        "decision_results": decision_results,
        "memory_selection": memory_selection,
        "learning_session": session,
        "agent_packet_index": learning_authority["packet_index"],
        "agent_packets": learning_authority["packets"],
        "handoff_validation_receipts": learning_authority["receipts"],
        "memory_feedback": learning_authority["feedback"],
        "mapper_execution_authority": learning_authority["mapper_execution"],
        "console_authorities": learning_authority["console_authorities"],
        "learning_failure": learning_failure,
        "orchestration_summary": orchestration_summary,
        "observation_log": observation_log,
        "observation_triage": observation_triage,
        "action_review": action_review,
        "action_selection": action_selection,
        "report": report,
        "exit_code": exit_code,
    }
