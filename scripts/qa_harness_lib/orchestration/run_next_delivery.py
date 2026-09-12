"""Deterministic ticket preparation and delivery stages for ``run-next``."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import canonical_json, document_digest, fail
from ..execution.scan import build_scan_plan
from ..tickets.action_review import (
    ACTION_SELECTION_INPUT_SCHEMA_VERSION,
    selected_actions_by_tracking,
    validate_action_review,
    validate_action_selection,
)
from ..tickets.manifest import validate_manifest
from ..tickets.ticket_action import validate_ticket_action, verify_fix_source_base
from ..tickets.tracking import validate_ticket_results, validate_tracker_scan
from .run_next_authority import read_regular
from .run_next_contract import (
    build_run_next_action,
    command_argv,
    input_schema,
)

Authority = dict[str, tuple[Path, Mapping[str, Any]]]

__all__ = [
    "command_action",
    "input_action",
    "ledger_flags",
    "reduce_ticket_delivery",
    "reduce_post_ledger_delivery",
    "reduce_tracker_scan",
    "ticket_flags",
]


def command_action(
    *,
    run_id: str,
    evaluated_at: str,
    reason: str,
    subcommand: str,
    arguments: list[str],
    paths: Mapping[str, Path],
    authorities: Authority,
) -> dict[str, Any]:
    command, argv = command_argv(subcommand, *arguments)
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code=reason,
        command=command,
        argv=argv,
        paths=paths,
        authorities=authorities,
    )


def input_action(
    *,
    run_id: str,
    evaluated_at: str,
    reason: str,
    schema_id: str,
    required_fields: list[str],
    input_path: Path,
    arguments: list[str],
    paths: Mapping[str, Path],
    authorities: Authority,
    subcommand: str = "validate",
) -> dict[str, Any]:
    command, argv = command_argv(subcommand, *arguments)
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code=reason,
        command=command,
        argv=argv,
        paths={"input": input_path, **paths},
        authorities=authorities,
        required_input=input_schema(input_path, schema_id, required_fields),
    )


def ledger_flags(run_dir: Path) -> list[str]:
    flags = [
        "--plan", str(run_dir / "plan.json"),
        "--ledger", str(run_dir / "ledger.json"),
        "--handoffs-dir", str(run_dir / "handoffs"),
    ]
    triage = run_dir / "triage.json"
    if triage.is_file():
        flags.extend(["--triage", str(triage)])
    return flags


def ticket_flags(run_dir: Path, *, include_selection: bool = True) -> list[str]:
    flags = [*ledger_flags(run_dir)]
    scan = run_dir / "tickets" / "tracker-scan.json"
    if scan.is_file():
        flags.extend(["--tracker-scan", str(scan)])
    flags.extend(["--manifest", str(run_dir / "tickets" / "manifest.json")])
    if include_selection:
        flags.extend(
            [
                "--action-review", str(run_dir / "tickets" / "action-review.json"),
                "--action-selection", str(run_dir / "tickets" / "action-selection.json"),
            ]
        )
    return flags


def _scan_matches_plan(scan: dict[str, Any], scan_plan: dict[str, Any]) -> None:
    planned = scan_plan["searches"]
    observed = scan["searches"]
    if len(observed) != len(planned):
        fail(
            "tracker scan must cover every planned search exactly once",
            "tracker-scan:$.searches",
        )
    expected_rows = [
        (
            row["tracking_key"],
            row["legacy_tracking_key"],
            row["exact_title"],
        )
        for row in planned
    ]
    received_rows = [
        (
            row["tracking_key"],
            row["legacy_tracking_key"],
            row["exact_title"],
        )
        for row in observed
    ]
    if received_rows != expected_rows:
        fail(
            "tracker scan selectors differ from the canonical scan plan",
            "tracker-scan:$.searches",
        )
    # An explicit failed/unavailable scan remains a ticket-readiness blocker.
    # It must not prevent a separately authorized finding-only repair.


def reduce_tracker_scan(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Require an exact, complete tracker scan before an auto manifest."""

    scan_path = run_dir / "tickets" / "tracker-scan.json"
    if plan["contract"]["ticketing"]["mode"] != "auto" or not ledger["findings"]:
        scan = (
            validate_tracker_scan(read_regular(scan_path), plan, "tracker-scan:$")
            if scan_path.is_file()
            else None
        )
        if scan is not None:
            authorities["tracker-scan"] = (scan_path, scan)
        return None, scan

    scan_plan_path = run_dir / "tickets" / "scan-plan.json"
    expected_plan = build_scan_plan(plan, ledger)
    if not scan_plan_path.is_file():
        return command_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="tracker-scan-plan-required",
            subcommand="scan-plan",
            arguments=[*ledger_flags(run_dir), "--out", str(scan_plan_path)],
            paths={"ledger": run_dir / "ledger.json", "scan-plan": scan_plan_path},
            authorities=authorities,
        ), None
    scan_plan = read_regular(scan_plan_path)
    if canonical_json(scan_plan) != canonical_json(expected_plan):
        fail("persisted scan plan differs from current QA authority", str(scan_plan_path))
    authorities["tracker-scan-plan"] = (scan_plan_path, scan_plan)
    if not scan_path.is_file():
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="tracker-scan-results-required",
            schema_id=f"{SCHEMA_VERSION}#tracker-scan",
            required_fields=["provider_field_validation", "searches"],
            input_path=scan_path,
            arguments=[
                "--kind", "tracker-scan",
                "--input", str(scan_path),
                "--plan", str(run_dir / "plan.json"),
            ],
            paths={"scan-plan": scan_plan_path},
            authorities=authorities,
        ), None
    scan = validate_tracker_scan(read_regular(scan_path), plan, "tracker-scan:$")
    _scan_matches_plan(scan, scan_plan)
    authorities["tracker-scan"] = (scan_path, scan)
    return None, scan


def _load_review_selection(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, dict[str, Any] | None]:
    review_path = run_dir / "tickets" / "action-review.json"
    if not review_path.is_file():
        return command_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="developer-action-review-required",
            subcommand="developer-action-review",
            arguments=[
                *ticket_flags(run_dir, include_selection=False),
                "--out", str(review_path),
            ],
            paths={"action-review": review_path, "manifest": run_dir / "tickets" / "manifest.json"},
            authorities=authorities,
        ), None, None
    review = validate_action_review(
        read_regular(review_path),
        "action-review:$",
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    authorities["action-review"] = (review_path, review)
    selection_path = run_dir / "tickets" / "action-selection.json"
    if not selection_path.is_file():
        input_path = run_dir / "tickets" / "action-selection-input.json"
        if plan["contract"]["ticketing"]["mode"] == "auto" and not input_path.is_file():
            return command_action(
                run_id=run_id, evaluated_at=evaluated_at, reason="intake-filing-selection-required",
                subcommand="action-selection",
                arguments=[*ticket_flags(run_dir, include_selection=False), "--review", str(review_path),
                           "--from-intake", "--out", str(selection_path)],
                paths={"action-review": review_path, "selection": selection_path}, authorities=authorities,
            ), review, None
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="developer-action-selection-required",
            schema_id=ACTION_SELECTION_INPUT_SCHEMA_VERSION,
            required_fields=["file", "fix", "kind", "review_id", "schema_version"],
            input_path=input_path,
            arguments=[
                *ticket_flags(run_dir, include_selection=False),
                "--review", str(review_path),
                "--input", str(input_path),
                "--out", str(selection_path),
            ],
            paths={"action-review": review_path, "selection": selection_path},
            authorities=authorities,
            subcommand="action-selection",
        ), review, None
    selection = validate_action_selection(
        read_regular(selection_path),
        review,
        "action-selection:$",
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    authorities["action-selection"] = (selection_path, selection)
    return None, review, selection


def _ticket_action_gate(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
    review: dict[str, Any],
    selection: dict[str, Any],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, str]]:
    selected = [
        row for row in selection["bindings"] if row["action"] == "FILE"
    ]
    directory = run_dir / "tickets" / "actions"
    expected_names = {f"{row['tracking_key']}.json" for row in selected}
    actual_names = {path.name for path in directory.glob("*.json")} if directory.is_dir() else set()
    unexpected = sorted(actual_names - expected_names)
    if unexpected:
        fail("ticket action directory contains unselected authority", str(directory), details=unexpected)
    digests: dict[str, str] = {}
    for row in selected:
        tracking_key = row["tracking_key"]
        path = directory / f"{tracking_key}.json"
        if not path.is_file():
            return command_action(
                run_id=run_id,
                evaluated_at=evaluated_at,
                reason="ticket-action-required",
                subcommand="ticket-action",
                arguments=[
                    *ticket_flags(run_dir),
                    "--tracking-key", tracking_key,
                    "--out", str(path),
                ],
                paths={"action-selection": run_dir / "tickets" / "action-selection.json", "ticket-action": path},
                authorities=authorities,
            ), {}
        ticket_action = validate_ticket_action(
            read_regular(path),
            plan=plan,
            ledger=ledger,
            manifest=manifest,
            review=review,
            selection=selection,
            tracking_key=tracking_key,
            scan=scan,
            path=f"ticket-action:{tracking_key}:$",
        )
        verify_fix_source_base(plan, ticket_action)
        authorities[f"ticket-action-{tracking_key}"] = (path, ticket_action)
        digests[tracking_key] = document_digest(ticket_action)
    return None, digests


def reduce_ticket_delivery(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, dict[str, Any] | None]:
    """Drive auto ticketing to verified results before finalization."""

    if (plan["contract"]["ticketing"]["mode"] != "auto"
            and plan["contract"]["remediation"]["mode"] != "auto") or not manifest["entries"]:
        return None, None, None
    action, review, selection = _load_review_selection(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
        authorities=authorities,
    )
    if action is not None or selection is None:
        return action, review, selection
    action, action_digests = _ticket_action_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
        review=review,
        selection=selection,
        authorities=authorities,
    )
    if action is not None:
        return action, review, selection
    selected_actions = selected_actions_by_tracking(selection)
    selected_keys = {
        key for key, value in selected_actions.items() if value == "FILE"
    }
    if not selected_keys:
        return None, review, selection
    results_path = run_dir / "tickets" / "results.json"
    results = None
    if results_path.is_file():
        results = validate_ticket_results(
            read_regular(results_path),
            plan["run_id"],
            "ticket-results:$",
            expected_manifest_digest=document_digest(manifest),
            manifest=manifest,
            authorized_actions=selected_actions,
            authorized_ticket_action_digests=action_digests,
        )
    result_map = {row["tracking_key"]: row for row in (results or {}).get("results", [])}
    incomplete = selected_keys - set(result_map)
    if incomplete:
        reason = "ticket-results-recovery-required" if results is not None else "ticket-results-required"
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason=reason,
            schema_id=f"{SCHEMA_VERSION}#ticket-results",
            required_fields=["manifest_digest", "results"],
            input_path=results_path,
            arguments=[
                "--kind", "ticket-results",
                "--input", str(results_path),
                *ticket_flags(run_dir),
            ],
            paths={"ticket-actions": run_dir / "tickets" / "actions"},
            authorities=authorities,
        ), review, selection
    # A validated failed or partial row is a terminal provider outcome. The
    # provider worker has already applied the sealed retry policy, and a
    # partial outcome must never trigger a replacement issue. Continue to the
    # final handoff so the failure is reported instead of requesting an
    # impossible conflicting replacement for the same tracking key.
    authorities["ticket-results"] = (results_path, results)
    return None, review, selection


def reduce_post_ledger_delivery(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    authorities: Authority,
) -> tuple[
    dict[str, Any] | None,
    dict[str, Any] | None,
    dict[str, Any] | None,
    dict[str, Any] | None,
]:
    """Drive tracker, manifest, and ticket artifacts from one ledger."""

    action, scan = reduce_tracker_scan(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        ledger=ledger,
        authorities=authorities,
    )
    if action is not None:
        return action, None, None, None
    manifest_path = run_dir / "tickets" / "manifest.json"
    if not manifest_path.is_file():
        arguments = [*ledger_flags(run_dir)]
        if scan is not None:
            arguments.extend(
                ["--tracker-scan", str(run_dir / "tickets" / "tracker-scan.json")]
            )
        arguments.extend(["--out", str(manifest_path)])
        return command_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="manifest-generation-required",
            subcommand="manifest",
            arguments=arguments,
            paths={"ledger": run_dir / "ledger.json", "manifest": manifest_path},
            authorities=authorities,
        ), None, None, None
    manifest = validate_manifest(
        read_regular(manifest_path), plan, ledger, scan, "manifest:$"
    )
    authorities["ticket-manifest"] = (manifest_path, manifest)
    action, review, selection = reduce_ticket_delivery(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
        authorities=authorities,
    )
    return action, manifest, review, selection
