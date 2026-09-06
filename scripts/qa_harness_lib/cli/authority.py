"""Canonical authority loading and retest-path resolution for the CLI."""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

from ..core import EXIT_USAGE, HarnessError, document_digest, expect_object, read_json
from ..execution.finalization import finalize_run
from ..execution.ledger import load_handoffs, validate_canonical_ledger
from ..memory import validate_memory_artifact
from ..orchestration.storage import validate_run_layout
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
    "load_finalization_authority",
    "load_action_selection_authority",
    "load_ledger_authority",
    "load_remediation_authority",
    "load_ticket_action_authority",
    "parse_verified_field_arguments",
]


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
) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any], dict[str, Any], dict[str, Any]]:
    required_paths = {
        "ledger": getattr(args, "ledger", None),
        "handoffs-dir": getattr(args, "handoffs_dir", None),
        "manifest": getattr(args, "manifest", None),
        "ticket-results": getattr(args, "ticket_results", None),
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
    ticket_results = validate_ticket_results(
        read_json(args.ticket_results), plan["run_id"], "ticket-results:$",
        expected_manifest_digest=document_digest(manifest), manifest=manifest,
        authorized_actions=selected_actions_by_tracking(action_selection),
        authorized_ticket_action_digests=ticket_action_digests_by_tracking(
            plan, ledger, manifest, action_review, action_selection, scan
        ),
    )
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


def load_finalization_authority(args: argparse.Namespace) -> dict[str, Any]:
    """Load canonical inputs and reproduce the exact final report for one run."""

    plan = validate_plan(read_json(args.plan), "plan:$")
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
            read_json(args.pr_results) if getattr(args, "pr_results", None) else None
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

    memory_selection_path = getattr(args, "memory_selection", None)
    memory_selection = (
        validate_memory_artifact(
            read_json(memory_selection_path), "memory-selection", plan=plan
        )
        if memory_selection_path
        else None
    )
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
        memory_selection=memory_selection,
        orchestration_summary=orchestration_summary,
        observation_log=observation_log,
        observation_triage=observation_triage,
        action_review=action_review,
        action_selection=action_selection,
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
        "orchestration_summary": orchestration_summary,
        "observation_log": observation_log,
        "observation_triage": observation_triage,
        "action_review": action_review,
        "action_selection": action_selection,
        "report": report,
        "exit_code": exit_code,
    }
