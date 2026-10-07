"""Run completion, orchestration, cleanup, and verdict reporting."""
from __future__ import annotations
from pathlib import Path
from typing import Any

from ..core import (
    CHECKPOINT_STATUS_VALUES,
    CLEANUP_DISPOSITION_VALUES,
    FINAL_COVERAGE_VALUES,
    FINAL_FAIL,
    FINAL_INCOMPLETE,
    FINAL_PASS,
    FINAL_PASS_WITH_ISSUES,
    SCHEMA_VERSION,
    canonical_json,
    document_digest,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from ..tickets.tracking import validate_ticket_results
from .ledger import validate_ledger
from ..tickets.manifest import validate_manifest
from ..tickets.rendering import render_developer_action_board
from ..tickets.summary import build_developer_action_review, summarize_ticket_completion, summarize_ticket_handoff
from ..tickets.action_review import selected_actions_by_tracking, validate_action_authority, validate_selected_ticket_results
from ..tickets.ticket_action import ticket_action_digests_by_tracking
from ..remediation.pr import validate_pr_manifest, validate_pr_results
from ..remediation.support import TERMINAL_DECISION_OPTIONS, latest_fix_handoffs, terminal_decision_cluster_ids
from ..remediation.workflow import (
    validate_commit_results,
    validate_fix_handoff,
    validate_remediation_plan,
)
from ..remediation.retest import (
    build_decision_queue,
    validate_decision_results,
    validate_resolution_results,
    validate_retest_handoff,
)
from ..memory.feedback import finalize_memory_learning_summary, resolve_memory_learning
from .agent_summary import summarize_agents
from .result_handoff import build_result_handoff, render_result_handoff
from .referral_report import append_referral_coverage, merge_referral_outcomes, referral_gaps
from ..tickets.readiness import build_finding_readiness
from .outcomes import derive_independent_verdicts, with_orchestration_blockers
from .report_context import append_runtime_observation_action_board, summarize_runtime_observations
__all__ = [
    "finalize_run",
]
def _summarize_coverage(
    plan: dict[str, Any], ledger: dict[str, Any]
) -> tuple[dict[str, int], dict[str, int], list[str], list[str]]:
    coverage_counts = {status: 0 for status in sorted(FINAL_COVERAGE_VALUES)}
    checkpoint_counts = {status: 0 for status in sorted(CHECKPOINT_STATUS_VALUES)}
    critical_gaps: list[str] = []
    residual: list[str] = []
    for row in ledger["coverage"]:
        coverage_counts[row["disposition"]] += 1
        for status, count in row["checkpoint_counts"].items():
            checkpoint_counts[status] += count
        case_id = row["case"]["case_id"]
        if row["disposition"] in {"blocked", "not-run", "needs-product-decision"}:
            residual.append(f"{case_id}: {row['disposition']}")
            critical_gaps.append(f"{case_id}: {row['disposition']}")
        if row["evidence_gaps"]:
            residual.append(f"{case_id}: missing evidence {', '.join(row['evidence_gaps'])}")
            critical_gaps.append(f"{case_id}: missing evidence {', '.join(row['evidence_gaps'])}")
        if row["checkpoint_gaps"]:
            reason = f"{case_id}: incomplete checkpoints {', '.join(row['checkpoint_gaps'])}"
            residual.append(reason)
            critical_gaps.append(reason)
        blocked_attempts = [item["attempt_id"] for item in row["executions"] if item["status"] == "blocked"]
        if blocked_attempts and row["disposition"] != "blocked":
            residual.append(f"{case_id}: blocked attempts retained ({', '.join(sorted(blocked_attempts))})")
    return coverage_counts, checkpoint_counts, critical_gaps, residual
def _summarize_tickets_findings_cleanup(
    plan: dict[str, Any], ledger: dict[str, Any], manifest: dict[str, Any],
    result_map: dict[str, dict[str, Any]], discovery: dict[str, Any],
    residual: list[str], selected_ticket_actions: dict[str, str] | None = None,
) -> tuple[dict[str, int], list[str], list[str], list[str], list[dict[str, Any]], dict[str, int], list[str]]:
    ticket_counts, ticket_incomplete = summarize_ticket_completion(
        manifest, result_map, selected_ticket_actions
    )

    finding_incomplete: list[str] = []
    for finding in ledger["findings"]:
        decision = finding.get("triage") or {}
        if not decision.get("lead_reviewed"):
            finding_incomplete.append(f"{finding['finding_key']}: Lead triage missing or unreviewed")
        elif decision.get("disposition") in {
            "needs-product-decision",
            "sensitive-hold",
            "insufficient-evidence",
        }:
            finding_incomplete.append(
                f"{finding['finding_key']}: triage {decision['disposition']} is not terminal for completion"
            )

    cleanup_gaps = []
    discovery_cleanup = discovery["cleanup"]
    cleanup_artifacts = [
        {
            "phase": "discovery",
            "agent_id": discovery.get("agent_id", "workflow-discovery"),
            **artifact,
        }
        for artifact in discovery_cleanup["artifacts"]
    ] + [
        {"phase": "specialist", "agent_id": item["agent_id"], **artifact}
        for item in ledger.get("cleanup", [])
        for artifact in item["artifacts"]
    ]
    cleanup_by_disposition = {
        disposition: sum(
            1 for artifact in cleanup_artifacts if artifact["disposition"] == disposition
        )
        for disposition in sorted(CLEANUP_DISPOSITION_VALUES)
    }
    if not ledger.get("cleanup"):
        cleanup_gaps.append("run: no cleanup result was recorded")
    if discovery_cleanup["status"] not in {"completed", "not-required"}:
        cleanup_gaps.append(f"discovery: cleanup {discovery_cleanup['status']}")
    for item in ledger.get("cleanup", []):
        if item["status"] != "completed" and plan["contract"]["safety"]["cleanup"] == "required":
            cleanup_gaps.append(f"{item['agent_id']}: cleanup {item['status']}")
        elif item["status"] not in {"completed", "not-required"}:
            cleanup_gaps.append(f"{item['agent_id']}: cleanup {item['status']}")
    for artifact in cleanup_artifacts:
        if artifact["disposition"] == "retained":
            residual.append(
                f"{artifact['agent_id']}/{artifact['artifact_id']}: retained by "
                f"{artifact['retention_basis']} ({artifact['reason']})"
            )
    for finding in ledger["findings"]:
        if any(state in {"pending", "blocked"} for state in finding["cleanup_states"]):
            cleanup_gaps.append(f"{finding['finding_key']}: finding cleanup {', '.join(finding['cleanup_states'])}")
    cleanup_incomplete = cleanup_gaps if plan["contract"]["safety"]["cleanup"] == "required" else []
    if cleanup_gaps and plan["contract"]["safety"]["cleanup"] == "best-effort":
        residual.extend(cleanup_gaps)

    return (
        ticket_counts,
        ticket_incomplete,
        finding_incomplete,
        cleanup_gaps,
        cleanup_artifacts,
        cleanup_by_disposition,
        cleanup_incomplete,
    )

def _summarize_remediation(
    plan: dict[str, Any], ledger: dict[str, Any], manifest: dict[str, Any],
    results: dict[str, Any] | None, scan: dict[str, Any] | None,
    remediation_plan: dict[str, Any] | None,
    pr_manifest: dict[str, Any] | None, pr_results: dict[str, Any] | None,
    fix_handoffs: list[tuple[str, dict[str, Any]]] | None,
    commit_results: dict[str, Any] | None,
    retest_handoffs: list[dict[str, Any]] | None,
    retest_artifacts_root: Path | None,
    resolution_results: dict[str, Any] | None,
    decision_queue: dict[str, Any] | None,
    decision_results: dict[str, Any] | None,
    action_review: dict[str, Any] | None,
    action_selection: dict[str, Any] | None,
) -> tuple[dict[str, Any], list[str], dict[str, Any]]:
    remediation_contract = plan["contract"]["remediation"]
    remediation_incomplete: list[str] = []
    remediation_summary: dict[str, Any] = {
        "mode": remediation_contract["mode"],
        "status": "not-requested",
        "clusters": [],
        "decisions": [],
    }
    fix_selected = bool((action_selection or {}).get("fix"))
    if remediation_contract["mode"] == "auto" and not fix_selected:
        if remediation_plan is not None:
            fail(
                "a remediation plan is allowed only after at least one FIX selection",
                "remediation-plan:$",
            )
        remediation_summary["status"] = (
            "awaiting-selection" if action_selection is None else "not-requested"
        )
    if remediation_contract["mode"] == "auto" and fix_selected:
        if remediation_plan is None:
            remediation_incomplete.append("remediation: verified remediation plan is missing")
            remediation_summary["status"] = "incomplete"
        else:
            validate_remediation_plan(
                remediation_plan,
                plan,
                ledger,
                manifest,
                results,
                scan,
                "remediation-plan:$",
                action_review=action_review,
                action_selection=action_selection,
            )
            expected_queue = build_decision_queue(
                remediation_plan,
                fix_handoffs or [],
                retest_handoffs or [],
            )
            if decision_queue is not None:
                if canonical_json(decision_queue) != canonical_json(expected_queue):
                    fail("decision queue does not match the bound remediation state", "decision-queue:$")
                verify_artifact_seal(decision_queue, "decision-queue:$")
            answer_map: dict[str, dict[str, Any]] = {}
            if decision_results is not None:
                if decision_queue is None:
                    fail("decision results require the exact decision queue", "decision-results:$")
                validate_decision_results(decision_results, decision_queue, "decision-results:$")
                answer_map = {
                    item["decision_id"]: item for item in decision_results["answers"]
                }
            decisions = []
            for decision in expected_queue["decisions"]:
                answer = answer_map.get(decision["decision_id"])
                rendered = {**decision, "selected_option": (answer or {}).get("selected_option")}
                decisions.append(rendered)
                if answer is None:
                    remediation_incomplete.append(
                        f"{decision['finding_key']}: selectable decision required ({decision['blocker']})"
                    )
                elif answer["selected_option"] not in TERMINAL_DECISION_OPTIONS:
                    remediation_incomplete.append(
                        f"{decision['finding_key']}: selected action requires a newly bound remediation plan"
                    )
            remediation_summary["decisions"] = decisions
            terminal_clusters = terminal_decision_cluster_ids(
                remediation_plan, expected_queue, answer_map
            )
            cluster_map = {
                item["cluster_id"]: item
                for item in remediation_plan["clusters"]
                if item["cluster_id"] not in terminal_clusters
            }
            pr_result_map: dict[str, dict[str, Any]] = {}
            if cluster_map:
                validated_fixes = fix_handoffs or []
                if not validated_fixes:
                    remediation_incomplete.append("remediation: validated Fixer handoffs are missing")
                else:
                    for filename, handoff in validated_fixes:
                        validate_fix_handoff(
                            handoff,
                            plan,
                            remediation_plan,
                            f"fix-handoff:{filename}:$",
                        )
                    latest_fixes = latest_fix_handoffs(validated_fixes)
                    for cluster_id in cluster_map:
                        if (latest_fixes.get(cluster_id) or {}).get("status") != "fixed":
                            remediation_incomplete.append(
                                f"{cluster_id}: a validated successful Fixer handoff is missing"
                            )
                if commit_results is None:
                    remediation_incomplete.append("remediation: verified commit results are missing")
                elif validated_fixes:
                    validate_commit_results(
                        commit_results,
                        plan,
                        remediation_plan,
                        validated_fixes,
                        "commit-results:$",
                        retest_handoffs=retest_handoffs or [],
                    )
                if pr_manifest is None:
                    remediation_incomplete.append("remediation: content-bound PR manifest is missing")
                elif commit_results is None or not validated_fixes:
                    remediation_incomplete.append(
                        "remediation: PR manifest cannot be verified without Fixer and commit results"
                    )
                elif retest_handoffs and pr_results is None:
                    remediation_incomplete.append(
                        "remediation: PR manifest retry history cannot be verified without PR results"
                    )
                else:
                    validate_pr_manifest(
                        pr_manifest,
                        plan,
                        remediation_plan,
                        validated_fixes,
                        commit_results,
                        "pr-manifest:$",
                        retest_handoffs=retest_handoffs or [],
                        pr_results=pr_results,
                        artifacts_root=retest_artifacts_root,
                    )
                if pr_results is None:
                    remediation_incomplete.append("remediation: verified PR results are missing")
                elif pr_manifest is None:
                    remediation_incomplete.append(
                        "remediation: PR results cannot be verified without the PR manifest"
                    )
                else:
                    validate_pr_results(pr_results, plan, pr_manifest, "pr-results:$")
                    for item in sorted(
                        pr_results["results"],
                        key=lambda row: (row["cluster_id"], row["attempt"]),
                    ):
                        pr_result_map[item["cluster_id"]] = item
                if retest_handoffs:
                    if pr_manifest is None or pr_results is None:
                        remediation_incomplete.append(
                            "remediation: retest handoffs cannot be verified without PR artifacts"
                        )
                    else:
                        for index, handoff in enumerate(retest_handoffs):
                            validate_retest_handoff(
                                handoff,
                                plan,
                                remediation_plan,
                                pr_manifest,
                                pr_results,
                                f"retest-handoff[{index}]:$",
                                artifacts_root=retest_artifacts_root,
                            )
                else:
                    remediation_incomplete.append("remediation: independent retest handoffs are missing")
                if resolution_results is None:
                    remediation_incomplete.append("remediation: resolution results are missing")
                elif pr_results is None:
                    remediation_incomplete.append("remediation: resolution results cannot be verified without PR results")
                else:
                    validate_resolution_results(
                        resolution_results,
                        plan,
                        remediation_plan,
                        pr_results,
                        retest_handoffs or [],
                        "resolution-results:$",
                    )
            resolution_map = {
                item["cluster_id"]: item for item in (resolution_results or {}).get("clusters", [])
            }
            retest_map: dict[str, dict[str, Any]] = {}
            for item in sorted(retest_handoffs or [], key=lambda row: (row["cluster_id"], row["attempt"])):
                retest_map[item["cluster_id"]] = item
            for cluster_id, cluster in sorted(cluster_map.items()):
                pr_result = pr_result_map.get(cluster_id)
                resolution = resolution_map.get(cluster_id)
                retest = retest_map.get(cluster_id)
                status = (resolution or {}).get("status", "pending")
                if status != "ready-for-review":
                    remediation_incomplete.append(f"{cluster_id}: remediation is {status}")
                remediation_summary["clusters"].append(
                    {
                        "cluster_id": cluster_id,
                        "finding_keys": cluster["finding_keys"],
                        "tickets": cluster["tickets"],
                        "commit_sha": (pr_result or {}).get("commit_sha"),
                        "pr_url": (pr_result or {}).get("url"),
                        "retest": (retest or {}).get("status", "pending"),
                        "status": status,
                    }
                )
            remediation_summary["status"] = "complete" if not remediation_incomplete else "incomplete"
    return remediation_contract, remediation_incomplete, remediation_summary
def _derive_outcome(
    ledger: dict[str, Any], residual: list[str], critical_gaps: list[str],
    ticket_incomplete: list[str], finding_incomplete: list[str],
    cleanup_incomplete: list[str], remediation_incomplete: list[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str, list[str], str, str, int]:
    known_failure = any(row["disposition"] == "fail" and row["case"]["critical"] for row in ledger["coverage"])
    validated_findings = [item for item in ledger["findings"] if (item.get("triage") or {}).get("disposition") == "validated"]
    severe_findings = [
        item for item in validated_findings if (item.get("triage") or {}).get("severity") in {"critical", "high"}
    ]
    active_findings = [
        item
        for item in ledger["findings"]
        if (item.get("triage") or {}).get("disposition") not in {"duplicate", "not-a-defect"}
    ]
    noncritical_failures = any(
        row["disposition"] == "fail"
        and not row["case"]["critical"]
        and (
            not any(row["case"]["case_id"] in item["case_ids"] for item in ledger["findings"])
            or any(row["case"]["case_id"] in item["case_ids"] for item in active_findings)
        )
        for row in ledger["coverage"]
    )
    unresolved_findings = any(
        (item.get("triage") or {}).get("disposition")
        in {"needs-product-decision", "sensitive-hold", "insufficient-evidence"}
        for item in ledger["findings"]
    )
    known_test_outcome = "fail" if known_failure or severe_findings else (
        "pass-with-issues" if validated_findings or noncritical_failures or unresolved_findings or residual else "pass"
    )
    incomplete_reasons = sorted(
        set(critical_gaps + ticket_incomplete + finding_incomplete + cleanup_incomplete + remediation_incomplete)
    )
    completion_status = "incomplete" if incomplete_reasons else "complete"
    verdict = known_test_outcome if completion_status == "complete" else (
        "fail" if known_test_outcome == "fail" else "blocked"
    )
    if completion_status == "incomplete":
        exit_code = FINAL_INCOMPLETE
    elif verdict == "pass":
        exit_code = FINAL_PASS
    elif verdict == "pass-with-issues":
        exit_code = FINAL_PASS_WITH_ISSUES
    else:
        exit_code = FINAL_FAIL
    return (
        validated_findings,
        severe_findings,
        known_test_outcome,
        incomplete_reasons,
        completion_status,
        verdict,
        exit_code,
    )
def finalize_run(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any] | None,
    scan: dict[str, Any] | None = None,
    *,
    remediation_plan: dict[str, Any] | None = None,
    pr_manifest: dict[str, Any] | None = None,
    pr_results: dict[str, Any] | None = None,
    fix_handoffs: list[tuple[str, dict[str, Any]]] | None = None,
    commit_results: dict[str, Any] | None = None,
    retest_handoffs: list[dict[str, Any]] | None = None,
    retest_artifacts_root: Path | None = None,
    resolution_results: dict[str, Any] | None = None,
    decision_queue: dict[str, Any] | None = None,
    decision_results: dict[str, Any] | None = None,
    learning_effective_mode: str = "read-write",
    memory_selection: dict[str, Any] | None = None,
    agent_packet_index: dict[str, Any] | None = None,
    agent_packets: Any | None = None,
    handoff_validation_receipts: dict[str, dict[str, Any]] | None = None,
    memory_feedback: dict[str, Any] | None = None,
    mapper_execution_authority: dict[str, Any] | None = None,
    console_authorities: Any = (),
    orchestration_summary: dict[str, Any] | None = None,
    observation_log: dict[str, Any] | None = None,
    observation_triage: dict[str, Any] | None = None,
    action_review: dict[str, Any] | None = None,
    action_selection: dict[str, Any] | None = None,
    referral_summary: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], int]:
    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(manifest, plan, ledger, scan, "manifest:$")
    learning, persisted_packet_set = resolve_memory_learning(
        plan=plan,
        ledger=ledger,
        memory_selection=memory_selection,
        agent_packet_index=agent_packet_index,
        agent_packets=agent_packets,
        handoff_validation_receipts=handoff_validation_receipts,
        memory_feedback=memory_feedback,
        mapper_execution_authority=mapper_execution_authority,
        console_authorities=console_authorities,
    )
    bound_action_review, action_selection = validate_action_authority(
        action_review,
        action_selection,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    authorized_actions = selected_actions_by_tracking(action_selection) if action_selection is not None else None
    authorized_ticket_actions = ticket_action_digests_by_tracking(
        plan, ledger, manifest, bound_action_review, action_selection, scan
    ) if action_selection is not None else None
    if results is not None:
        validate_ticket_results(
            results, plan["run_id"], "ticket-results:$",
            expected_manifest_digest=document_digest(manifest), manifest=manifest,
            authorized_actions=authorized_actions,
            authorized_ticket_action_digests=authorized_ticket_actions,
        )
    result_map = {item["tracking_key"]: item for item in (results or {}).get("results", [])}
    action_review = bound_action_review or build_developer_action_review(
        plan, ledger, manifest, scan
    )
    if action_selection is not None:
        validate_selected_ticket_results(action_selection, results)
    coverage_counts, checkpoint_counts, critical_gaps, residual = _summarize_coverage(plan, ledger)
    (
        planned_agent_summaries, invoked_actors, invoked_roles,
        blocked_roles, skipped_roles,
        agent_packets, open_intake_questions, intake, discovery,
    ) = summarize_agents(
        plan,
        ledger,
        fix_handoffs,
        retest_handoffs,
        critical_gaps,
        residual,
        persisted_packet_set,
    )
    (
        ticket_counts, ticket_incomplete, finding_incomplete, cleanup_gaps,
        cleanup_artifacts, cleanup_by_disposition, cleanup_incomplete,
    ) = _summarize_tickets_findings_cleanup(
        plan, ledger, manifest, result_map, discovery, residual, authorized_actions
    )
    referral_incomplete, referral_cleanup = referral_gaps(referral_summary)
    critical_gaps.extend(referral_incomplete)
    cleanup_gaps.extend(referral_cleanup)
    cleanup_incomplete.extend(referral_cleanup)
    remediation_contract, remediation_incomplete, remediation_summary = _summarize_remediation(
        plan, ledger, manifest, results, scan, remediation_plan, pr_manifest, pr_results,
        fix_handoffs, commit_results, retest_handoffs, retest_artifacts_root,
        resolution_results, decision_queue, decision_results,
        bound_action_review, action_selection,
    )
    (
        validated_findings, severe_findings, known_test_outcome, incomplete_reasons,
        completion_status, verdict, exit_code,
    ) = _derive_outcome(
        ledger, residual, critical_gaps, ticket_incomplete, finding_incomplete,
        cleanup_incomplete, remediation_incomplete,
    )
    observations, observation_blockers = summarize_runtime_observations(
        plan["run_id"], ledger, observation_log, observation_triage
    )
    effective_orchestration = with_orchestration_blockers(
        plan["run_id"], orchestration_summary, observation_blockers
    )
    independent, orchestration = derive_independent_verdicts(
        ledger, effective_orchestration
    )
    if independent["completion_status"] == "incomplete":
        completion_status = "incomplete"
        verdict = "fail" if verdict == "fail" else "blocked"
        exit_code = FINAL_INCOMPLETE
        for blocker in orchestration["blockers"]:
            if blocker["recoverability"] in {"await-user", "terminal"}:
                incomplete_reasons.append(
                    f"{blocker['domain']}: {blocker['code']}"
                )
        incomplete_reasons = sorted(set(incomplete_reasons))
    independent["product_verdict"], known_test_outcome, verdict, exit_code = merge_referral_outcomes(
        independent["product_verdict"], known_test_outcome, verdict, exit_code,
        completion_status=completion_status, summary=referral_summary,
    )
    learning = finalize_memory_learning_summary(
        learning, plan=plan, ledger=ledger, completion_status=completion_status,
        effective_mode=learning_effective_mode,
    )
    board_has_actions = any(item["available_actions"] for item in action_review["items"])
    ticket_summary = summarize_ticket_handoff(manifest, result_map, action_review, action_selection)
    action_board = append_runtime_observation_action_board(
        render_developer_action_board(action_review), observations
    )
    selected_fix = action_selection is None or bool(action_selection["fix"])
    if remediation_contract["mode"] == "auto" and selected_fix and action_selection is not None:
        ticket_summary["next_action"] = {
            "kind": "continue-remediation",
            "required": False,
            "instruction": "Selected validated findings continue into authorized isolated remediation clusters.",
        }
    result_handoff = build_result_handoff(
        plan, ledger, build_finding_readiness(plan, ledger, manifest, scan, results=results)
    )
    append_referral_coverage(result_handoff, referral_summary)
    result_handoff["markdown"] = render_result_handoff(result_handoff)
    report = {
        "schema_version": SCHEMA_VERSION,
        "kind": "final-report",
        "result_handoff": result_handoff,
        "referrals": referral_summary if (referral_summary or {}).get("entries") else {"entries": [], "pending": 0, "blocked": 0},
        "run_id": plan["run_id"],
        "verdict": verdict,
        "known_test_outcome": known_test_outcome,
        "product_verdict": independent["product_verdict"],
        "qa_orchestration_status": independent["qa_orchestration_status"],
        "completion_status": completion_status,
        "coverage": {"total": len(ledger["coverage"]), "by_disposition": coverage_counts},
        "checkpoints": {
            "total": sum(len(case["checkpoints"]) for case in plan["coverage"]),
            "by_disposition": checkpoint_counts,
        },
        "findings": {
            "total": len(ledger["findings"]),
            "validated": len(validated_findings),
            "critical_or_high": len(severe_findings),
        },
        "tickets": {
            "manifest": manifest["counts"],
            "results": ticket_counts,
            **ticket_summary,
        },
        "developer_action_board": {
            "review_id": action_review["review_id"],
            "markdown": action_board,
            "network_action_items": observations["unresolved_action_items"],
            "status": "observation-action-required" if observations["unresolved_action_items"] else (
                "selected" if action_selection is not None else (
                "awaiting-selection" if board_has_actions else (
                    "preparation-required" if ticket_summary["next_action"]["kind"] in {
                        "continue-ticket-preparation", "select-ticket-target"
                    } else "no-actions"
                )
            )),
            **(
                {
                    "selection_id": action_selection["selection_id"],
                    "selection_digest": document_digest(action_selection),
                    "file": action_selection["file"],
                    "fix": action_selection["fix"],
                    "deferred_by_user": action_selection["deferred_by_user"],
                }
                if action_selection is not None
                else {}
            ),
            "selection_input_schema": action_review["selection_input_schema"],
            "recommended_selection": action_review["recommended_selection"],
        },
        "observations": observations,
        "learning": learning,
        "remediation": remediation_summary,
        "intake": {
            "status": intake["status"],
            "revision": intake["revision"],
            "complexity_signals": intake["complexity"]["signals"],
            "open_questions": open_intake_questions,
            "blocked_work": intake["blocked_work"],
        },
        "orchestration": {
            "planned_agent_count": len(plan["agent_assignments"]),
            "invoked_agent_count": sum(
                item["status"] == "invoked" for item in planned_agent_summaries
            ),
            "agents": planned_agent_summaries,
            "actors": invoked_actors,
            "invoked_actor_count": len(invoked_actors),
            "invoked_roles": sorted(invoked_roles),
            "blocked_roles": blocked_roles,
            "skipped_roles": skipped_roles,
            "cost_proxy": agent_packets["cost_proxy"],
            "status": independent["qa_orchestration_status"],
            "blockers": orchestration["blockers"],
            "incidents": orchestration["orchestration_incidents"],
            **(
                {"next_action": orchestration["last_reducer_action"]}
                if "last_reducer_action" in orchestration
                else {}
            ),
        },
        "cleanup_status": "incomplete" if cleanup_gaps else "complete",
        "cleanup": {
            "status": "incomplete" if cleanup_gaps else "complete",
            "artifacts_total": len(cleanup_artifacts),
            "by_disposition": cleanup_by_disposition,
            "artifacts": cleanup_artifacts,
        },
        "incomplete_reasons": incomplete_reasons,
        "residual_risk": sorted(set(residual)),
    }
    from ..archive import HISTORICAL_SCHEMA_VERSION
    if not HISTORICAL_SCHEMA_VERSION:
        report["deployment_identity"] = plan["contract"]["target"]["deployment_identity"]
    return seal_artifact(report), exit_code
