"""Deterministic remediation, PR, retest, and resolution stages for ``run-next``."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    canonical_json,
    document_digest,
    expect_object,
    fail,
    verify_artifact_seal,
)
from ..remediation.pr import (
    build_pr_manifest,
    validate_pr_manifest,
    validate_pr_results,
)
from ..remediation.retest import (
    build_decision_queue,
    load_retest_handoffs,
    validate_decision_results,
    validate_resolution_results,
    validate_retest_handoff,
)
from ..remediation.support import (
    TERMINAL_DECISION_OPTIONS,
    latest_fix_handoffs,
    terminal_decision_cluster_ids,
    validate_retry_lifecycle,
)
from ..remediation.workflow import (
    validate_commit_results,
    validate_fix_handoff,
    validate_remediation_plan,
)
from .run_next_authority import read_regular
from .run_next_delivery import (
    command_action,
    input_action,
    ledger_flags,
    ticket_flags,
)

Authority = dict[str, tuple[Path, Mapping[str, Any]]]
__all__ = ["reduce_remediation_delivery"]


def _remediation_authority_flags(
    run_dir: Path,
    *,
    include_fixes: bool = False,
    include_commits: bool = False,
    include_retests: bool = False,
) -> list[str]:
    flags = [
        *ticket_flags(run_dir),
        "--ticket-results", str(run_dir / "tickets" / "results.json"),
        "--remediation-plan", str(run_dir / "tickets" / "remediation-plan.json"),
    ]
    if include_fixes:
        flags.extend(["--fix-handoffs-dir", str(run_dir / "fixes")])
    if include_commits:
        flags.extend(["--commit-results", str(run_dir / "tickets" / "commit-results.json")])
    if include_retests:
        flags.extend(["--retest-handoffs-dir", str(run_dir / "retests")])
    return flags


def _load_remediation_plan(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any],
    scan: dict[str, Any] | None,
    review: dict[str, Any],
    selection: dict[str, Any],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    path = run_dir / "tickets" / "remediation-plan.json"
    if not path.is_file():
        arguments = [
            *ledger_flags(run_dir),
            "--manifest", str(run_dir / "tickets" / "manifest.json"),
        ]
        if scan is not None:
            arguments.extend(["--tracker-scan", str(run_dir / "tickets" / "tracker-scan.json")])
        arguments.extend(
            [
                "--results", str(run_dir / "tickets" / "results.json"),
                "--action-review", str(run_dir / "tickets" / "action-review.json"),
                "--action-selection", str(run_dir / "tickets" / "action-selection.json"),
                "--out", str(path),
            ]
        )
        return command_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="remediation-plan-required",
            subcommand="remediation-plan",
            arguments=arguments,
            paths={"action-selection": run_dir / "tickets" / "action-selection.json", "remediation-plan": path},
            authorities=authorities,
        ), None
    remediation = validate_remediation_plan(
        read_regular(path),
        plan,
        ledger,
        manifest,
        results,
        scan,
        "remediation-plan:$",
        action_review=review,
        action_selection=selection,
    )
    authorities["remediation-plan"] = (path, remediation)
    return None, remediation


def _load_fix_handoffs(
    run_dir: Path,
    plan: dict[str, Any],
    remediation: dict[str, Any],
    authorities: Authority,
) -> list[tuple[str, dict[str, Any]]]:
    directory = run_dir / "fixes"
    if not directory.exists():
        return []
    if directory.is_symlink() or not directory.is_dir():
        fail("fix handoff authority must be a regular directory", str(directory))
    handoffs: list[tuple[str, dict[str, Any]]] = []
    for path in sorted(directory.iterdir(), key=lambda item: item.name):
        if path.suffix != ".json":
            fail("fix handoff directory may contain only JSON artifacts", str(path))
        handoff = validate_fix_handoff(
            read_regular(path), plan, remediation, f"fix-handoff:{path.name}:$"
        )
        expected_name = f"{handoff['cluster_id']}-attempt-{handoff['attempt']:02d}.json"
        if path.name != expected_name:
            fail("fix handoff filename is not canonical", str(path), details=expected_name)
        handoffs.append((path.name, handoff))
        authorities[f"fix-{handoff['cluster_id']}-{handoff['attempt']:02d}"] = (path, handoff)
    return handoffs


def _load_prior_retests(
    run_dir: Path,
    plan: dict[str, Any],
    remediation: dict[str, Any],
) -> list[dict[str, Any]]:
    directory = run_dir / "retests"
    paths = sorted(directory.glob("*.json")) if directory.is_dir() else []
    if not paths:
        return []
    manifest_path = run_dir / "tickets" / "pr-manifest.json"
    results_path = run_dir / "tickets" / "pr-results.json"
    if not manifest_path.is_file() or not results_path.is_file():
        fail("retest history requires its bound PR manifest and results", str(directory))
    manifest = expect_object(read_regular(manifest_path), "prior-pr-manifest:$")
    verify_artifact_seal(manifest, "prior-pr-manifest:$")
    results = validate_pr_results(
        read_regular(results_path), plan, manifest, "prior-pr-results:$"
    )
    retests = []
    for path in paths:
        handoff = validate_retest_handoff(
            read_regular(path),
            plan,
            remediation,
            manifest,
            results,
            f"prior-retest:{path.name}:$",
            artifacts_root=run_dir,
        )
        expected_name = f"{handoff['cluster_id']}-attempt-{handoff['attempt']:02d}.json"
        if path.name != expected_name:
            fail("retest handoff filename is not canonical", str(path), details=expected_name)
        retests.append(handoff)
    retests.sort(key=lambda item: (item["cluster_id"], item["attempt"]))
    return retests


def _decision_gate(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    remediation: dict[str, Any],
    fixes: list[tuple[str, dict[str, Any]]],
    retests: list[dict[str, Any]],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, set[str]]:
    expected = build_decision_queue(remediation, fixes, retests)
    if not expected["decisions"]:
        return None, set()
    queue_path = run_dir / "tickets" / "decision-queue.json"
    queue = None
    if queue_path.is_file():
        queue = expect_object(read_regular(queue_path), "decision-queue:$")
        verify_artifact_seal(queue, "decision-queue:$")
    if queue is None or canonical_json(queue) != canonical_json(expected):
        arguments = _remediation_authority_flags(
            run_dir,
            include_fixes=bool(fixes),
            include_commits=bool(retests),
            include_retests=bool(retests),
        )
        if retests:
            arguments.extend(
                [
                    "--pr-manifest", str(run_dir / "tickets" / "pr-manifest.json"),
                    "--pr-results", str(run_dir / "tickets" / "pr-results.json"),
                ]
            )
        arguments.extend(["--out", str(queue_path)])
        return command_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="remediation-decision-queue-required",
            subcommand="decision-queue",
            arguments=arguments,
            paths={"decision-queue": queue_path, "remediation-plan": run_dir / "tickets" / "remediation-plan.json"},
            authorities=authorities,
        ), set()
    authorities["decision-queue"] = (queue_path, queue)
    results_path = run_dir / "tickets" / "decision-results.json"
    results_value = read_regular(results_path) if results_path.is_file() else None
    stale_results = results_value is not None and results_value.get(
        "decision_queue_digest"
    ) != document_digest(queue)
    if results_value is None or stale_results:
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason=(
                "remediation-decision-results-recovery-required"
                if stale_results
                else "remediation-decision-results-required"
            ),
            schema_id=f"{SCHEMA_VERSION}#decision-results",
            required_fields=["answers", "decision_queue_digest"],
            input_path=results_path,
            arguments=[
                "--kind", "decision-results",
                "--input", str(results_path),
                "--decision-queue", str(queue_path),
            ],
            paths={"decision-queue": queue_path},
            authorities=authorities,
        ), set()
    results = validate_decision_results(
        results_value, queue, "decision-results:$"
    )
    expected_ids = {item["decision_id"] for item in queue["decisions"]}
    answers = {item["decision_id"]: item for item in results["answers"]}
    if set(answers) != expected_ids:
        fail("decision results must answer the entire current queue", "decision-results:$.answers")
    nonterminal = sorted(
        decision_id
        for decision_id, answer in answers.items()
        if answer["selected_option"] not in TERMINAL_DECISION_OPTIONS
    )
    if nonterminal:
        fail(
            "selected remediation decisions require a newly bound run plan",
            "decision-results:$.answers",
            details=nonterminal,
        )
    authorities["decision-results"] = (results_path, results)
    return None, terminal_decision_cluster_ids(remediation, queue, answers)


def _next_fix_target(
    remediation: dict[str, Any],
    fixes: list[tuple[str, dict[str, Any]]],
    retests: list[dict[str, Any]],
    terminal_clusters: set[str],
) -> tuple[dict[str, Any], int] | None:
    latest_fixes = latest_fix_handoffs(fixes)
    latest_retests = {
        item["cluster_id"]: item
        for item in sorted(retests, key=lambda row: (row["cluster_id"], row["attempt"]))
    }
    for cluster in remediation["clusters"]:
        cluster_id = cluster["cluster_id"]
        if cluster_id in terminal_clusters:
            continue
        latest = latest_fixes.get(cluster_id)
        if latest is None:
            return cluster, 1
        if latest["status"] == "failed" and latest["attempt"] < cluster["max_fix_attempts"]:
            return cluster, latest["attempt"] + 1
        retest = latest_retests.get(cluster_id)
        if (
            latest["status"] == "fixed"
            and retest is not None
            and retest["attempt"] == latest["attempt"]
            and retest["status"] == "fail"
            and latest["attempt"] < cluster["max_fix_attempts"]
        ):
            return cluster, latest["attempt"] + 1
    return None


def _fix_input_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    cluster: dict[str, Any],
    attempt: int,
    authorities: Authority,
) -> dict[str, Any]:
    path = run_dir / "fixes" / f"{cluster['cluster_id']}-attempt-{attempt:02d}.json"
    flags = _remediation_authority_flags(run_dir)
    return input_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        reason="fix-handoff-required",
        schema_id=f"{SCHEMA_VERSION}#fix-handoff",
        required_fields=[
            "attempt", "base_sha", "blockers", "changed_files", "cluster_id",
            "commit", "patch_digest", "remediation_plan_digest", "root_cause",
            "source", "status", "tests", "worktree",
        ],
        input_path=path,
        arguments=["--kind", "fix-handoff", "--input", str(path), *flags],
        paths={"remediation-plan": run_dir / "tickets" / "remediation-plan.json"},
        authorities=authorities,
    )


def _commit_gate(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    remediation: dict[str, Any],
    fixes: list[tuple[str, dict[str, Any]]],
    retests: list[dict[str, Any]],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    path = run_dir / "tickets" / "commit-results.json"
    existing = read_regular(path) if path.is_file() else None
    expected_fix_digest = document_digest([item for _, item in sorted(fixes)])
    stale = existing is not None and (
        existing.get("remediation_plan_digest") != document_digest(remediation)
        or existing.get("fix_handoffs_digest") != expected_fix_digest
    )
    if existing is None or stale:
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason=("commit-results-recovery-required" if stale else "commit-results-required"),
            schema_id=f"{SCHEMA_VERSION}#commit-results",
            required_fields=["fix_handoffs_digest", "remediation_plan_digest", "results"],
            input_path=path,
            arguments=[
                "--kind", "commit-results", "--input", str(path),
                *_remediation_authority_flags(
                    run_dir,
                    include_fixes=True,
                    include_retests=bool(retests),
                ),
            ],
            paths={"fixes": run_dir / "fixes"},
            authorities=authorities,
        ), None
    commits = validate_commit_results(
        existing,
        plan,
        remediation,
        fixes,
        "commit-results:$",
        retest_handoffs=retests,
    )
    authorities["commit-results"] = (path, commits)
    return None, commits


def _pr_manifest_gate(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    remediation: dict[str, Any],
    fixes: list[tuple[str, dict[str, Any]]],
    commits: dict[str, Any],
    retests: list[dict[str, Any]],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    path = run_dir / "tickets" / "pr-manifest.json"
    prior_results_path = run_dir / "tickets" / "pr-results.json"
    prior_results = read_regular(prior_results_path) if prior_results_path.is_file() else None
    expected = build_pr_manifest(
        plan,
        remediation,
        fixes,
        commits,
        retest_handoffs=retests,
        pr_results=prior_results,
        artifacts_root=run_dir,
    )
    existing = read_regular(path) if path.is_file() else None
    if existing is None or canonical_json(existing) != canonical_json(expected):
        arguments = [
            *_remediation_authority_flags(
                run_dir,
                include_fixes=True,
                include_commits=True,
                include_retests=bool(retests),
            )
        ]
        if prior_results is not None:
            arguments.extend(["--pr-results", str(prior_results_path)])
        arguments.extend(["--out", str(path)])
        return command_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="pr-manifest-required",
            subcommand="pr-manifest",
            arguments=arguments,
            paths={"commit-results": run_dir / "tickets" / "commit-results.json", "pr-manifest": path},
            authorities=authorities,
        ), None
    manifest = validate_pr_manifest(
        existing,
        plan,
        remediation,
        fixes,
        commits,
        "pr-manifest:$",
        retest_handoffs=retests,
        pr_results=prior_results,
        artifacts_root=run_dir,
    )
    authorities["pr-manifest"] = (path, manifest)
    return None, manifest


def _pr_results_gate(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    manifest: dict[str, Any],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    path = run_dir / "tickets" / "pr-results.json"
    results = (
        validate_pr_results(read_regular(path), plan, manifest, "pr-results:$")
        if path.is_file()
        else None
    )
    result_map = {
        (item["cluster_id"], item["attempt"]): item
        for item in (results or {}).get("results", [])
    }
    incomplete = []
    for entry in manifest["entries"]:
        row = result_map.get((entry["cluster_id"], entry["attempt"]))
        expected_status = "created" if entry["operation"] == "create-draft" else "updated"
        if row is None or row["status"] != expected_status or row["verified"] is not True:
            incomplete.append((entry["cluster_id"], entry["attempt"]))
    if incomplete:
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason=("pr-results-recovery-required" if results is not None else "pr-results-required"),
            schema_id=f"{SCHEMA_VERSION}#pr-results",
            required_fields=["remediation_plan_digest", "results"],
            input_path=path,
            arguments=[
                "--kind", "pr-results", "--input", str(path),
                *_remediation_authority_flags(
                    run_dir,
                    include_fixes=True,
                    include_commits=True,
                    include_retests=(run_dir / "retests").is_dir(),
                ),
                "--pr-manifest", str(run_dir / "tickets" / "pr-manifest.json"),
            ],
            paths={"pr-manifest": run_dir / "tickets" / "pr-manifest.json"},
            authorities=authorities,
        ), None
    authorities["pr-results"] = (path, results)
    return None, results


def _retest_gate(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    remediation: dict[str, Any],
    fixes: list[tuple[str, dict[str, Any]]],
    pr_manifest: dict[str, Any],
    pr_results: dict[str, Any],
    terminal_clusters: set[str],
    authorities: Authority,
) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    directory = run_dir / "retests"
    retests = (
        load_retest_handoffs(
            directory,
            plan,
            remediation,
            pr_manifest,
            pr_results,
            artifacts_root=run_dir,
            fix_handoffs=fixes,
        )
        if directory.is_dir()
        else []
    )
    by_key = {(item["cluster_id"], item["attempt"]): item for item in retests}
    latest = latest_fix_handoffs(fixes)
    for cluster in remediation["clusters"]:
        cluster_id = cluster["cluster_id"]
        if cluster_id in terminal_clusters:
            continue
        fix = latest[cluster_id]
        key = (cluster_id, fix["attempt"])
        if key in by_key:
            continue
        path = directory / f"{cluster_id}-attempt-{fix['attempt']:02d}.json"
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason="retest-handoff-required",
            schema_id=f"{SCHEMA_VERSION}#retest-handoff",
            required_fields=[
                "acceptance_criteria", "adjacent_regression", "attempt", "attempt_id",
                "blockers", "cluster_id", "evidence", "observed_at", "pr_entry_digest",
                "pr_result_digest", "remediation_plan_digest", "source", "status", "target",
            ],
            input_path=path,
            arguments=[
                "--kind", "retest-handoff", "--input", str(path),
                *_remediation_authority_flags(
                    run_dir,
                    include_fixes=True,
                    include_commits=True,
                    include_retests=True,
                ),
                "--pr-manifest", str(run_dir / "tickets" / "pr-manifest.json"),
                "--pr-results", str(run_dir / "tickets" / "pr-results.json"),
                "--artifacts-root", str(run_dir),
            ],
            paths={"pr-results": run_dir / "tickets" / "pr-results.json"},
            authorities=authorities,
        ), retests
    for item in retests:
        path = directory / f"{item['cluster_id']}-attempt-{item['attempt']:02d}.json"
        authorities[f"retest-{item['cluster_id']}-{item['attempt']:02d}"] = (path, item)
    return None, retests


def _resolution_gate(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    remediation: dict[str, Any],
    pr_results: dict[str, Any],
    retests: list[dict[str, Any]],
    terminal_clusters: set[str],
    authorities: Authority,
) -> dict[str, Any] | None:
    path = run_dir / "tickets" / "resolution-results.json"
    resolution = (
        validate_resolution_results(
            read_regular(path),
            plan,
            remediation,
            pr_results,
            retests,
            "resolution-results:$",
        )
        if path.is_file()
        else None
    )
    incomplete = resolution is None or any(
        item["cluster_id"] not in terminal_clusters
        and item["status"] != "ready-for-review"
        for item in resolution["clusters"]
    )
    if incomplete:
        return input_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            reason=("resolution-results-recovery-required" if resolution is not None else "resolution-results-required"),
            schema_id=f"{SCHEMA_VERSION}#resolution-results",
            required_fields=["clusters", "pr_results_digest", "remediation_plan_digest"],
            input_path=path,
            arguments=[
                "--kind", "resolution-results", "--input", str(path),
                *_remediation_authority_flags(
                    run_dir,
                    include_fixes=True,
                    include_commits=True,
                    include_retests=True,
                ),
                "--pr-manifest", str(run_dir / "tickets" / "pr-manifest.json"),
                "--pr-results", str(run_dir / "tickets" / "pr-results.json"),
                "--artifacts-root", str(run_dir),
            ],
            paths={"pr-results": run_dir / "tickets" / "pr-results.json", "retests": run_dir / "retests"},
            authorities=authorities,
        )
    authorities["resolution-results"] = (path, resolution)
    return None


def reduce_remediation_delivery(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any] | None,
    scan: dict[str, Any] | None,
    review: dict[str, Any] | None,
    selection: dict[str, Any] | None,
    authorities: Authority,
) -> dict[str, Any] | None:
    """Drive selected automatic fixes to a verified ready-for-review state."""

    if plan["contract"]["remediation"]["mode"] != "auto":
        return None
    if selection is None or not selection["fix"]:
        return None
    if results is None or review is None:
        fail("FIX selection requires verified ticket delivery authority", "remediation:$")
    action, remediation = _load_remediation_plan(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        results=results,
        scan=scan,
        review=review,
        selection=selection,
        authorities=authorities,
    )
    if action is not None:
        return action
    fixes = _load_fix_handoffs(run_dir, plan, remediation, authorities)
    prior_retests = _load_prior_retests(run_dir, plan, remediation)
    validate_retry_lifecycle(remediation, fixes, prior_retests, "remediation-retry:$")
    action, terminal_clusters = _decision_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        remediation=remediation,
        fixes=fixes,
        retests=prior_retests,
        authorities=authorities,
    )
    if action is not None:
        return action
    target = _next_fix_target(remediation, fixes, prior_retests, terminal_clusters)
    if target is not None:
        return _fix_input_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            cluster=target[0],
            attempt=target[1],
            authorities=authorities,
        )
    active = {
        cluster["cluster_id"]
        for cluster in remediation["clusters"]
        if cluster["cluster_id"] not in terminal_clusters
    }
    latest = latest_fix_handoffs(fixes)
    if any((latest.get(cluster_id) or {}).get("status") != "fixed" for cluster_id in active):
        fail("automatic remediation is unresolved after terminal decision reduction", "remediation:$")
    if not active:
        return None
    action, commits = _commit_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        remediation=remediation,
        fixes=fixes,
        retests=prior_retests,
        authorities=authorities,
    )
    if action is not None:
        return action
    action, pr_manifest = _pr_manifest_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        remediation=remediation,
        fixes=fixes,
        commits=commits,
        retests=prior_retests,
        authorities=authorities,
    )
    if action is not None:
        return action
    action, pr_results = _pr_results_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        manifest=pr_manifest,
        authorities=authorities,
    )
    if action is not None:
        return action
    action, retests = _retest_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        remediation=remediation,
        fixes=fixes,
        pr_manifest=pr_manifest,
        pr_results=pr_results,
        terminal_clusters=terminal_clusters,
        authorities=authorities,
    )
    if action is not None:
        return action
    action, resolved_terminal_clusters = _decision_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        remediation=remediation,
        fixes=fixes,
        retests=retests,
        authorities=authorities,
    )
    if action is not None:
        return action
    terminal_clusters |= resolved_terminal_clusters
    retry = _next_fix_target(remediation, fixes, retests, terminal_clusters)
    if retry is not None:
        return _fix_input_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            cluster=retry[0],
            attempt=retry[1],
            authorities=authorities,
        )
    if any(item["status"] != "pass" for item in retests if item["cluster_id"] in active):
        fail("automatic remediation retest is unresolved", "retests:$")
    return _resolution_gate(
        run_dir=run_dir,
        run_id=run_id,
        evaluated_at=evaluated_at,
        plan=plan,
        remediation=remediation,
        pr_results=pr_results,
        retests=retests,
        terminal_clusters=terminal_clusters,
        authorities=authorities,
    )
