"""Lifecycle command handlers for the QA harness CLI."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable
from datetime import datetime, timezone

from ..execution.capture import validate_finding_identity
from .authority import (
    _effective_retest_artifacts_root,
    _read_retry_retests,
    canonical_run_finalization_args,
    load_action_selection_authority,
    load_ledger_authority,
    load_remediation_authority,
    load_ticket_action_authority,
    parse_verified_field_arguments,
)
from .validation import require_arguments, validate_artifact
from .orchestration_commands import (
    agent_packets,
    advance_claim,
    attest_browser_binding,
    bind_browser_alias,
    browser_bootstrap_preflight,
    complete_call,
    init_reference_set,
    init_run,
    init_orchestration,
    lead_fallback,
    model_capability_escalate,
    persist_browser_call,
    renew_attachment_lease,
    revoke_browser_binding,
    run_next,
    schedule_ready,
    start_call,
    validated_run_dir,
)
from ..cms.certification import (
    build_cms_certificate,
    cms_release_certification_report,
    register_cms_certificate,
)
from ..cms.catalog import load_cms_catalog
from ..core import (
    EXIT_GATE,
    EXIT_OK,
    EXIT_USAGE,
    HarnessError,
    SCHEMA_VERSION,
    atomic_write_json,
    document_digest,
    expect_list,
    expect_stable_id,
    fail,
    finding_key,
    read_json,
    tracking_key,
)
from ..execution.handoff import validate_handoff
from ..execution.handoff_receipts import build_handoff_validation_receipt
from ..orchestration.host_executor import execute_browser_queue
from ..orchestration.mapper_discovery_executor import execute_mapper_discovery
from .mapper_discovery_commands import apply_mapper_draft, validate_discovery_resource_command
from ..orchestration.state_store import OrchestrationStore
from ..execution.observations import (
    append_network_observation,
    build_observation_log,
    reconcile_observations,
    validate_network_occurrence,
    validate_observation_log,
)
from ..planning.intake import bind_intake, build_mapper_packet, validate_intake
from ..execution.ledger import load_handoffs, merge_run, validate_canonical_ledger
from ..planning.plan import validate_plan
from ..planning.model_policy import build_model_policy, build_model_retry
from ..remediation.pr import (
    build_pr_manifest,
    record_pr_result,
    validate_pr_manifest,
    validate_pr_results,
)
from ..remediation.workflow import (
    build_remediation_plan,
    load_fix_handoffs,
    validate_commit_results,
)
from ..remediation.retest import build_decision_queue, load_retest_handoffs
from ..execution.scan import build_scan_plan
from ..tickets.targets import validate_ticket_target
from ..planning.templates import build_template
from ..tickets.manifest import build_manifest, validate_manifest
from ..tickets.action_review import (
    build_action_selection_from_input,
    build_developer_action_review,
    validate_action_review,
    validate_action_selection,
)
from ..core import result_file_lock
from ..tickets.ticket_action import build_ticket_action, verify_fix_source_base
from ..tickets.summary import record_ticket_result
from ..tickets.tracking import validate_ticket_results, validate_tracker_scan, validate_triage
from .compact_handoff import compact_handoff
from .memory_commands import MEMORY_COMMANDS
from .performance_commands import PERFORMANCE_COMMANDS
from .mapper_commands import validate_mapper_result_command
from .learning_commands import LEARNING_COMMANDS, validate_handoff_peer_delivery
from .finalization_learning import finalize_command, rederive_persisted_final_report
from ..memory import recall_mapper_memory

Emit = Callable[[Any], None]

def model_retry(args: Any, emit: Callable) -> int:
    receipt = build_model_retry(read_json(args.input))
    output = Path(args.out)
    if output.exists() and read_json(output) != receipt:
        fail("model retry receipt is immutable", str(output))
    atomic_write_json(output, receipt)
    emit({"ok": True, "output": str(output), "attempt": receipt["attempt"]})
    return EXIT_OK


def _template(args: Any, emit: Emit) -> int:
    expect_stable_id(args.run_id, "--run-id")
    template = build_template(args.kind, args.run_id)
    if not args.out:
        print(json.dumps(template, ensure_ascii=False, indent=2, sort_keys=True))
        return EXIT_OK
    atomic_write_json(args.out, template)
    emit({"ok": True, "command": "template", "kind": args.kind, "output": str(args.out)})
    return EXIT_OK


def _record_observation(args: Any, emit: Emit) -> int:
    run_dir, run_id = validated_run_dir(args.run_dir)
    occurrence = validate_network_occurrence(read_json(args.input), "occurrence:$")
    log_path = run_dir / "observations" / "runtime-observations.json"
    # Atomic replacement alone cannot protect a read/modify/write operation.
    # Share the run's interprocess mutation lock so parallel specialist results
    # and exact retries cannot overwrite an already accepted observation.
    with OrchestrationStore(run_dir).lock(required=True):
        current = (
            validate_observation_log(read_json(log_path), run_id)
            if log_path.exists()
            else build_observation_log(run_id)
        )
        updated = append_network_observation(current, occurrence)
        atomic_write_json(log_path, updated)
    emit(
        {
            "ok": True,
            "command": "record-observation",
            "occurrence_id": occurrence["occurrence_id"],
            "total": len(updated["occurrences"]),
            "output": str(log_path),
        }
    )
    return EXIT_OK


def _reconcile_observations(args: Any, emit: Emit) -> int:
    run_dir, run_id = validated_run_dir(args.run_dir)
    log_path = run_dir / "observations" / "runtime-observations.json"
    log = validate_observation_log(read_json(log_path), run_id)
    decisions = expect_list(read_json(args.input), "decisions:$")
    triage = reconcile_observations(log, decisions)
    output = run_dir / "observations" / "triage.json"
    atomic_write_json(output, triage)
    emit(
        {
            "ok": True,
            "command": "reconcile-observations",
            "decisions": len(triage["decisions"]),
            "output": str(output),
        }
    )
    return EXIT_OK


def _validate(args: Any, emit: Emit) -> int:
    validated_run_id = None
    if args.kind == "mapper-discovery-resource":
        require_arguments(args, ("run_dir", "receipt_out"), args.kind)
        return validate_discovery_resource_command(args, emit)
    if args.kind == "mapper-result":
        return validate_mapper_result_command(args, emit)
    if args.kind == "handoff":
        require_arguments(args, ("plan", "run_dir", "receipt_out"), args.kind)
        stable_run_dir, validated_run_id = validated_run_dir(args.run_dir)
        args.run_dir = stable_run_dir
    validated = validate_artifact(args)
    if args.kind == "handoff":
        handoff = validated
        supplied_plan = validate_plan(read_json(args.plan), "plan:$")
        if supplied_plan["run_id"] != validated_run_id:
            raise HarnessError(
                EXIT_USAGE,
                "RUN_DIRECTORY_MISMATCH",
                "the plan run_id must match the canonical --run-dir",
            )
        canonical_plan_path = args.run_dir / "plan.json"
        if canonical_plan_path.is_symlink():
            fail("canonical run plan must not be a symlink", str(canonical_plan_path))
        plan = validate_plan(read_json(canonical_plan_path), "canonical-plan:$")
        if document_digest(supplied_plan) != document_digest(plan):
            fail("supplied plan does not match the canonical run plan", "plan:$")
        orchestration_state = validate_handoff_peer_delivery(
            args.run_dir, plan, handoff
        )
        receipt = build_handoff_validation_receipt(
            plan, handoff, orchestration_state=orchestration_state
        )
        expected_receipt_path = (
            args.run_dir
            / "orchestration"
            / "handoff-validations"
            / f"{handoff['attempt_lineage_id']}.specialist.json"
        )
        if args.receipt_out.resolve() != expected_receipt_path.resolve():
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--receipt-out must be the canonical specialist receipt path under --run-dir",
                details={
                    "expected": expected_receipt_path.as_posix(),
                    "received": args.receipt_out.as_posix(),
                },
            )
        # Persist authority in the canonical encoding required by run-next.
        # Stdout remains a compact JSON-line transport representation.
        atomic_write_json(args.receipt_out, receipt)
        emit(receipt)
        return EXIT_OK
    emit({"ok": True, "command": "validate", "kind": args.kind, "input": str(args.input)})
    return EXIT_OK


def _mapper_packet(args: Any, emit: Emit) -> int:
    run_dir, run_id = validated_run_dir(args.run_dir)
    previous = read_json(args.previous_intake) if args.previous_intake else None
    intake = validate_intake(read_json(args.intake), "intake:$", previous_intake=previous)
    if intake["run_id"] != run_id:
        raise HarnessError(
            EXIT_USAGE,
            "RUN_DIRECTORY_MISMATCH",
            "the intake run_id must match the canonical --run-dir",
        )
    memory_results = recall_mapper_memory(run_dir, intake)
    packet = build_mapper_packet(
        intake, previous_intake=previous, memory_results=memory_results
    )
    atomic_write_json(args.out, packet)
    emit(
        {
            "ok": True,
            "command": "mapper-packet",
            "output": str(args.out),
            "agent_id": packet["agent_id"],
            "context_bytes": packet["context_bytes"],
        }
    )
    return EXIT_OK


def _bind_intake(args: Any, emit: Emit) -> int:
    previous = read_json(args.previous_intake) if args.previous_intake else None
    intake = validate_intake(read_json(args.intake), "intake:$", previous_intake=previous)
    plan = bind_intake(read_json(args.plan), intake, previous_intake=previous)
    atomic_write_json(args.out, plan)
    emit(
        {
            "ok": True,
            "command": "bind-intake",
            "output": str(args.out),
            "intake_digest": intake["content_digest"],
        }
    )
    return EXIT_OK


def _cms_catalog_check(args: Any, emit: Emit) -> int:
    report = cms_release_certification_report(load_cms_catalog(args.catalog))
    if args.require_certifications and report["enforcement_enabled"] and not report["certifications_complete"]:
        raise HarnessError(
            EXIT_GATE,
            "CMS_CERTIFICATION_INCOMPLETE",
            "live CMS certification is missing for one or more adapters",
            details=report,
        )
    emit({"ok": True, "command": "cms-catalog-check", **report})
    return EXIT_OK


def _certify_cms(args: Any, emit: Emit) -> int:
    catalog = load_cms_catalog(args.catalog)
    plan = validate_plan(read_json(args.plan), "plan:$")
    handoff = validate_handoff(read_json(args.handoff), plan, "handoff:$")
    certificate = build_cms_certificate(plan, handoff, catalog)
    atomic_write_json(args.out, certificate)
    if args.register:
        atomic_write_json(args.catalog, register_cms_certificate(catalog, certificate))
    emit(
        {
            "ok": True,
            "command": "certify-cms",
            "adapter_id": certificate["adapter_id"],
            "certificate_digest": certificate["content_digest"],
            "output": str(args.out),
            "registered": args.register,
        }
    )
    return EXIT_OK


def _key(args: Any, emit: Emit) -> int:
    identity = validate_finding_identity(read_json(args.identity_file), "identity:$")
    key_value = finding_key(identity)
    result = {"ok": True, "command": "key", "finding_key": key_value}
    if args.ticket_target_file:
        target = validate_ticket_target(read_json(args.ticket_target_file), "target:$")
        result["tracking_key"] = tracking_key(target, key_value)
    emit(result)
    return EXIT_OK


def _merge(args: Any, emit: Emit) -> int:
    run_dir, run_id = validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(args.plan), "plan:$")
    if plan["run_id"] != run_id:
        raise HarnessError(
            EXIT_USAGE,
            "RUN_DIRECTORY_MISMATCH",
            "the plan run_id must match the canonical --run-dir",
        )
    handoffs = load_handoffs(args.handoffs_dir, plan, run_dir=run_dir)
    from ..orchestration.referrals import load_referral_authority

    load_referral_authority(
        run_dir, plan, handoffs,
        evaluated_at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        verify_child_report=lambda child, stamp: rederive_persisted_final_report(
            canonical_run_finalization_args(child, evaluated_at=stamp)
        ),
    )
    triage = validate_triage(read_json(args.triage), plan, "triage:$") if args.triage else None
    ledger = merge_run(plan, handoffs, triage, handoffs.validation_receipts)
    atomic_write_json(args.out, ledger)
    emit(
        {
            "ok": True,
            "command": "merge",
            "output": str(args.out),
            "coverage": len(ledger["coverage"]),
            "findings": len(ledger["findings"]),
        }
    )
    return EXIT_OK


def _ledger_context(args: Any) -> tuple[dict[str, Any], list[Any], Any, dict[str, Any], Any]:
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
    return plan, handoffs, triage, ledger, scan


def _scan_plan(args: Any, emit: Emit) -> int:
    plan, _, _, ledger, _ = _ledger_context(args)
    scan_plan = build_scan_plan(plan, ledger)
    atomic_write_json(args.out, scan_plan)
    emit(
        {
            "ok": True,
            "command": "scan-plan",
            "output": str(args.out),
            "searches": len(scan_plan["searches"]),
        }
    )
    return EXIT_OK


def _manifest(args: Any, emit: Emit) -> int:
    plan, handoffs, _, ledger, scan = _ledger_context(args)
    manifest = build_manifest(plan, ledger, scan)
    atomic_write_json(args.out, manifest)
    emit({"ok": True, "command": "manifest", "output": str(args.out), "counts": manifest["counts"]})
    return EXIT_OK


def _developer_action_review(args: Any, emit: Emit) -> int:
    plan, _, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(
        read_json(args.manifest), plan, ledger, scan, "manifest:$"
    )
    review = build_developer_action_review(plan, ledger, manifest, scan)
    atomic_write_json(args.out, review)
    emit(
        {
            "ok": True,
            "command": "developer-action-review",
            "review_id": review["review_id"],
            "recommended_selection": review["recommended_selection"],
            "output": str(args.out),
        }
    )
    return EXIT_OK


def _action_selection(args: Any, emit: Emit) -> int:
    plan, _, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(
        read_json(args.manifest), plan, ledger, scan, "manifest:$"
    )
    review = validate_action_review(
        read_json(args.review),
        "action-review:$",
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    if args.from_intake:
        from ..tickets.action_review import build_intake_action_selection

        selection = build_intake_action_selection(plan, ledger, manifest, review, scan)
    else:
        selection = build_action_selection_from_input(review, read_json(args.input))
    validate_action_selection(
        selection,
        review,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    atomic_write_json(args.out, selection)
    emit(
        {
            "ok": True,
            "command": "action-selection",
            "selection_id": selection["selection_id"],
            "file": selection["file"],
            "fix": selection["fix"],
            "deferred_by_user": selection["deferred_by_user"],
            "output": str(args.out),
        }
    )
    return EXIT_OK


def _ticket_action(args: Any, emit: Emit) -> int:
    plan, handoffs, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    authorization = build_ticket_action(
        plan, ledger, manifest, read_json(args.action_review),
        read_json(args.action_selection), args.tracking_key, scan,
    )
    verify_fix_source_base(plan, authorization)
    atomic_write_json(args.out, authorization)
    emit(authorization)
    return EXIT_OK


def _ticket_record(args: Any, ticket_action: dict[str, Any]) -> dict[str, Any]:
    record: dict[str, Any] = {
        "tracking_key": args.tracking_key,
        "status": args.status,
        "verified": args.verified,
        "ticket_action_digest": document_digest(ticket_action),
    }
    for field in ("url", "external_id", "message", "jira_issue_id"):
        value = getattr(args, field, None)
        if value is not None:
            record[field] = value
    if args.applied_label:
        record["applied_labels"] = sorted(set(args.applied_label))
    if args.verified_field:
        record["verified_fields"] = parse_verified_field_arguments(args.verified_field)
    if args.field_verification_evidence is not None:
        record["field_verification_evidence"] = args.field_verification_evidence
    if getattr(args, "github_attachment_receipts", None) is not None:
        record["github_attachment_receipts"] = read_json(args.github_attachment_receipts)
    if getattr(args, "jira_attachment_receipts", None) is not None:
        record["jira_attachment_receipts"] = read_json(args.jira_attachment_receipts)
    return record


def _record_ticket(args: Any, emit: Emit) -> int:
    with result_file_lock(args.results):
        return _record_ticket_locked(args, emit)


def _record_ticket_locked(args: Any, emit: Emit) -> int:
    plan, handoffs, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    selected_action, authorized_actions, authorized_ticket_actions, ticket_action = load_ticket_action_authority(
        args, plan, ledger, manifest, scan, args.tracking_key
    )
    record = _ticket_record(args, ticket_action)
    candidate = {
        "schema_version": SCHEMA_VERSION,
        "kind": "ticket-results",
        "run_id": manifest["run_id"],
        "manifest_digest": document_digest(manifest),
        "results": [record],
    }
    validate_ticket_results(
        candidate,
        manifest["run_id"],
        "record:$",
        expected_manifest_digest=document_digest(manifest),
        manifest=manifest,
        conflict=True,
        authorized_actions=authorized_actions,
        authorized_ticket_action_digests=authorized_ticket_actions,
    )
    current = read_json(args.results) if args.results.exists() else None
    updated, operation = record_ticket_result(
        plan, ledger, manifest, scan, current, record,
        authorized_actions=authorized_actions,
        authorized_ticket_action_digests=authorized_ticket_actions,
    )
    atomic_write_json(args.results, updated)
    result: dict[str, Any] = {
        "ok": True,
        "command": "record-ticket",
        "operation": operation,
        "output": str(args.results),
        "tracking_key": args.tracking_key,
    }
    result["selected_action"] = selected_action
    emit(result)
    return EXIT_OK


def _remediation_plan(args: Any, emit: Emit) -> int:
    plan, _, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    action_review, action_selection = load_action_selection_authority(
        args, plan, ledger, manifest, scan
    )
    if action_selection is None:
        raise HarnessError(
            EXIT_USAGE, "ACTION_SELECTION_REQUIRED",
            "remediation requires a current developer action review and selection",
        )
    # Deprecated --results is accepted but has no remediation authority.
    results = None
    if action_selection["fix"]:
        verify_fix_source_base(plan, {"selected_action": "FIX"})
    remediation = build_remediation_plan(
        plan,
        ledger,
        manifest,
        results,
        scan,
        action_review=action_review,
        action_selection=action_selection,
    )
    atomic_write_json(args.out, remediation)
    emit(
        {
            "ok": True,
            "command": "remediation-plan",
            "output": str(args.out),
            "clusters": len(remediation["clusters"]),
            "decisions": len(remediation["decisions"]),
        }
    )
    return EXIT_OK


def _remediation_context(args: Any) -> tuple[dict[str, Any], dict[str, Any], list[Any], list[Any]]:
    plan = validate_plan(read_json(args.plan), "plan:$")
    _, _, _, _, remediation = load_remediation_authority(args, plan)
    fix_handoffs = load_fix_handoffs(args.fix_handoffs_dir, plan, remediation)
    retry_retests = _read_retry_retests(args.retest_handoffs_dir)
    return plan, remediation, fix_handoffs, retry_retests


def _pr_manifest(args: Any, emit: Emit) -> int:
    plan, remediation, fix_handoffs, retries = _remediation_context(args)
    commits = validate_commit_results(
        read_json(args.commit_results),
        plan,
        remediation,
        fix_handoffs,
        "commit-results:$",
        retest_handoffs=retries,
    )
    prior = read_json(args.pr_results) if args.pr_results else None
    manifest = build_pr_manifest(
        plan,
        remediation,
        fix_handoffs,
        commits,
        retest_handoffs=retries,
        pr_results=prior,
        artifacts_root=_effective_retest_artifacts_root(args),
    )
    atomic_write_json(args.out, manifest)
    emit({"ok": True, "command": "pr-manifest", "output": str(args.out), "entries": len(manifest["entries"])})
    return EXIT_OK


def _record_pr(args: Any, emit: Emit) -> int:
    with result_file_lock(args.results):
        return _record_pr_locked(args, emit)


def _record_pr_locked(args: Any, emit: Emit) -> int:
    plan, remediation, fix_handoffs, retries = _remediation_context(args)
    commits = validate_commit_results(
        read_json(args.commit_results),
        plan,
        remediation,
        fix_handoffs,
        "commit-results:$",
        retest_handoffs=retries,
    )
    current = read_json(args.results) if args.results.exists() else None
    manifest = validate_pr_manifest(
        read_json(args.pr_manifest),
        plan,
        remediation,
        fix_handoffs,
        commits,
        "pr-manifest:$",
        retest_handoffs=retries,
        pr_results=current,
        artifacts_root=_effective_retest_artifacts_root(args),
    )
    record = {
        "cluster_id": args.cluster_id,
        "attempt": args.attempt,
        "status": args.status,
        "verified": args.verified,
    }
    for field in (
        "provider",
        "url",
        "external_id",
        "base_sha",
        "head_branch",
        "commit_sha",
        "title_digest",
        "body_digest",
        "commit_message_digest",
        "patch_digest",
        "commit_verification_evidence",
        "message",
    ):
        value = getattr(args, field)
        if value is not None:
            record[field] = value
    if args.status in {"created", "updated", "partial"} or args.draft:
        record["draft"] = args.draft
    updated, operation = record_pr_result(manifest, current, record, plan)
    atomic_write_json(args.results, updated)
    emit(
        {
            "ok": True,
            "command": "record-pr",
            "operation": operation,
            "output": str(args.results),
            "cluster_id": args.cluster_id,
        }
    )
    return EXIT_OK


def _decision_queue(args: Any, emit: Emit) -> int:
    plan = validate_plan(read_json(args.plan), "plan:$")
    _, _, _, _, remediation = load_remediation_authority(args, plan)
    fix_handoffs = (
        load_fix_handoffs(args.fix_handoffs_dir, plan, remediation)
        if args.fix_handoffs_dir
        else []
    )
    retests: list[dict[str, Any]] = []
    if args.retest_handoffs_dir:
        if not (args.commit_results and args.pr_manifest and args.pr_results and fix_handoffs):
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "retest decisions require fix handoffs, commit results, PR manifest, and PR results",
            )
        retries = _read_retry_retests(args.retest_handoffs_dir)
        raw_pr_results = read_json(args.pr_results)
        commits = validate_commit_results(
            read_json(args.commit_results),
            plan,
            remediation,
            fix_handoffs,
            "commit-results:$",
            retest_handoffs=retries,
        )
        manifest = validate_pr_manifest(
            read_json(args.pr_manifest),
            plan,
            remediation,
            fix_handoffs,
            commits,
            "pr-manifest:$",
            retest_handoffs=retries,
            pr_results=raw_pr_results,
            artifacts_root=_effective_retest_artifacts_root(args),
        )
        pr_results = validate_pr_results(raw_pr_results, plan, manifest, "pr-results:$")
        retests = load_retest_handoffs(
            args.retest_handoffs_dir,
            plan,
            remediation,
            manifest,
            pr_results,
            artifacts_root=_effective_retest_artifacts_root(args),
            fix_handoffs=fix_handoffs,
        )
    queue = build_decision_queue(remediation, fix_handoffs, retests)
    atomic_write_json(args.out, queue)
    emit({"ok": True, "command": "decision-queue", "output": str(args.out), "decisions": len(queue["decisions"])})
    return EXIT_OK


def _execute_browser_queue(args: Any, emit: Emit) -> int:
    from ..orchestration.run_next_contract import HARNESS_PATH
    from .parser import build_parser

    def invoke(action: dict[str, Any]) -> list[dict[str, Any]]:
        if action["command"] != "python3" or action["argv"][0] != HARNESS_PATH:
            fail("host accepts only emitted harness commands", "action")
        output: list[dict[str, Any]] = []
        dispatch(build_parser().parse_args(action["argv"][1:]), output.append)
        return output

    return execute_browser_queue(args, emit, invoke=invoke, complete=complete_call)


def _jira_target(args: Any, emit: Emit) -> int:
    from ..tickets.jira import resolve_jira_target

    target = resolve_jira_target(args.url, read_json(args.metadata), args.target_id)
    validate_ticket_target(target, "jira-target:$")
    atomic_write_json(args.out, target)
    emit(target)
    return EXIT_OK


def _jira_verify(args: Any, emit: Emit) -> int:
    from ..core import expect_object, expect_string, verify_artifact_seal
    from ..tickets.jira import jira_issue_identity, jira_readback_fields
    from ..tickets.ticket_action import TICKET_ACTION_SCHEMA_VERSION
    from ..tickets.jira_attachments import verify_action_screenshots

    action = read_json(args.ticket_action)
    verify_artifact_seal(action, "ticket-action:$")
    payload = expect_object(action.get("provider_payload"), "ticket-action:$.provider_payload")
    if (action.get("schema_version") != TICKET_ACTION_SCHEMA_VERSION or action.get("kind") != "ticket-action"
            or action.get("selected_action") != "FILE" or payload.get("provider") != "jira"
            or action.get("provider_operation") not in {"create", "reuse"}):
        fail("jira-verify requires a sealed Jira FILE action", "ticket-action:$")
    issue = read_json(args.issue)
    target = payload["target"]
    validate_ticket_target(target, "ticket-action:$.provider_payload.target")
    key, issue_id, url = jira_issue_identity(issue, target)
    result = {
        "tracking_key": payload["tracking_key"], "ticket_action_digest": document_digest(action),
        "status": "created" if action["provider_operation"] == "create" else "reused",
        "verified": True, "url": url, "external_id": key, "jira_issue_id": issue_id,
    }
    if action["provider_operation"] == "create":
        result.update({
            "applied_labels": issue["fields"].get("labels", []),
            "verified_fields": jira_readback_fields(expect_object(payload.get("jira_fields"), "ticket-action:$.provider_payload.jira_fields"), issue),
            "field_verification_evidence": expect_string(args.evidence, "jira.evidence"),
        })
    else:
        from ..core import canonical_json

        if (key != payload["external_id"] or url != payload["url"]
                or payload["tracking_key"] not in issue["fields"].get("labels", [])
                or set(payload.get("requested_labels", [])) - set(issue["fields"].get("labels", []))
                or f"Tracking key: {payload['tracking_key']}" not in canonical_json(issue["fields"].get("description"))
                or issue["fields"].get("status", {}).get("statusCategory", {}).get("key") not in {"new", "indeterminate"}):
            fail("reused Jira issue identity, tracking key, or open state differs", "jira-verify:$")
    if payload.get("jira_attachments"):
        if not getattr(args, "attachment_bundle", None):
            fail("Jira screenshots require --attachment-bundle; record partial until verified", "jira-verify:$")
        result["jira_attachment_receipts"] = verify_action_screenshots(payload, read_json(args.attachment_bundle), issue)
    atomic_write_json(args.out, result)
    emit(result)
    return EXIT_OK


def _jira_stage_screenshots(args: Any, emit: Emit) -> int:
    from ..core import verify_artifact_seal
    from ..tickets.jira_attachments import stage_action_screenshots
    from ..tickets.ticket_action import TICKET_ACTION_SCHEMA_VERSION

    action = read_json(args.ticket_action)
    verify_artifact_seal(action, "ticket-action:$")
    if (action.get("schema_version") != TICKET_ACTION_SCHEMA_VERSION or action.get("kind") != "ticket-action"
            or action.get("selected_action") != "FILE" or action.get("provider_operation") not in {"create", "reuse"}):
        fail("staging requires a sealed Jira FILE action", "ticket-action:$")
    bundle = stage_action_screenshots(action["provider_payload"], args.artifacts_root, args.stage_dir)
    atomic_write_json(args.out, bundle)
    emit({"ok": True, "output": str(args.out), "screenshots": len(bundle["files"])})
    return EXIT_OK


def _jira_upload_screenshots(args: Any, emit: Emit) -> int:
    from ..tickets.jira_upload import upload_action_screenshots

    plan, _, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    _, _, _, action = load_ticket_action_authority(args, plan, ledger, manifest, scan, args.tracking_key)
    result = upload_action_screenshots(action, args)
    emit({"ok": True, "command": args.command, "status": result["status"],
          "output": str(args.out), "issue_output": str(args.issue_out), "transport": "jira-rest-api"})
    return EXIT_OK


def _github_action_file(args: Any) -> dict[str, Any]:
    from ..core import verify_artifact_seal
    from ..tickets.ticket_action import TICKET_ACTION_SCHEMA_VERSION

    action = read_json(args.ticket_action)
    verify_artifact_seal(action, "ticket-action:$")
    if (action.get("schema_version") != TICKET_ACTION_SCHEMA_VERSION or action.get("kind") != "ticket-action"
            or action.get("selected_action") != "FILE" or action.get("provider_operation") not in {"create", "reuse"}
            or action.get("provider_payload", {}).get("provider") != "github"):
        fail("command requires a sealed GitHub FILE action", "ticket-action:$")
    validate_ticket_target(action["provider_payload"]["target"], "ticket-action:$.target")
    return action


def _github_stage_screenshots(args: Any, emit: Emit) -> int:
    from ..tickets.github_attachments import stage_action_screenshots

    action = _github_action_file(args)
    bundle = stage_action_screenshots(action["provider_payload"], args.artifacts_root, args.stage_dir)
    atomic_write_json(args.out, bundle)
    emit({"ok": True, "output": str(args.out), "screenshots": len(bundle["files"])})
    return EXIT_OK


def _github_verify(args: Any, emit: Emit) -> int:
    from ..tickets.github_attachments import verify_action_screenshots

    action = _github_action_file(args)
    payload, issue = action["provider_payload"], read_json(args.issue)
    receipts = verify_action_screenshots(payload, read_json(args.attachment_bundle), issue,
                                        expected_body=payload.get("body_markdown"))
    if action["provider_operation"] == "create" and issue["title"] != payload["title"]:
        fail("GitHub title differs from the selected title", "github-verify:$")
    result = {"tracking_key": payload["tracking_key"], "ticket_action_digest": document_digest(action),
              "status": "created" if action["provider_operation"] == "create" else "reused",
              "verified": True, "url": issue["url"], "external_id": str(issue["number"]),
              "applied_labels": [row["name"] for row in issue["labels"]], "github_attachment_receipts": receipts}
    atomic_write_json(args.out, result)
    emit(result)
    return EXIT_OK


def _github_publish(args: Any, emit: Emit) -> int:
    from ..tickets.github_delivery import GitHub, publish

    def current_action() -> dict[str, Any]:
        plan, _, _, ledger, scan = _ledger_context(args)
        manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
        return load_ticket_action_authority(args, plan, ledger, manifest, scan, args.tracking_key)[3]

    action = current_action()
    def revalidate() -> None:
        if document_digest(current_action()) != document_digest(action):
            fail("GitHub authority changed before publishing", "github-publish:$")

    bundle = read_json(args.attachment_bundle)
    inputs = {value.resolve() for name, value in vars(args).items()
              if isinstance(value, Path) and name not in {"state", "out", "issue_out"}}
    inputs |= {args.attachment_bundle.resolve(), args.ticket_action.resolve(),
              *(Path(row["path"]).resolve() for row in bundle.get("files", []))}
    outputs = [args.state, args.out, args.issue_out, args.state.with_name(args.state.name + ".lock")]
    if (len({path.resolve() for path in outputs}) != len(outputs)
            or inputs & {path.resolve() for path in outputs} or any(path.is_symlink() for path in outputs)):
        fail("GitHub state and outputs must be distinct from inputs and cannot be symlinks", "github-publish:$")
    result, issue = publish(action, bundle, args.state, client=GitHub(saved_login=args.use_saved_login),
                            revalidate=revalidate, preflight=args.preflight)
    atomic_write_json(args.out, result)
    if issue is not None:
        atomic_write_json(args.issue_out, issue)
    emit(result)
    return EXIT_OK if result["status"] in {"ready", "created", "reused"} else EXIT_GATE


def _toolchain_doctor(args: Any, emit: Emit) -> int:
    import subprocess

    script = Path(__file__).resolve().parents[2] / "toolchain_doctor.mjs"
    argv = ["node", str(script), "--json"] + (["--static"] if args.static else [])
    result = subprocess.run(argv, capture_output=True, text=True, check=False, timeout=120)
    try:
        emit(json.loads(result.stdout))
    except ValueError:
        emit({"ok": False, "status": "blocked", "reason": "toolchain-doctor-unavailable"})
    return result.returncode


COMMANDS = {
    "execute-mapper-discovery": execute_mapper_discovery,
    "apply-mapper-draft": apply_mapper_draft,
    "toolchain-doctor": _toolchain_doctor,
    "github-stage-screenshots": _github_stage_screenshots,
    "github-verify": _github_verify,
    "github-publish": _github_publish,
    "jira-target": _jira_target,
    "jira-verify": _jira_verify,
    "jira-stage-screenshots": _jira_stage_screenshots,
    "jira-upload-screenshots": _jira_upload_screenshots,
    "execute-browser-queue": _execute_browser_queue,
    "template": _template,
    "init-reference-set": init_reference_set,
    "init-run": init_run,
    "orchestration-init": init_orchestration,
    "orchestration-schedule-ready": schedule_ready,
    "browser-bootstrap-preflight": browser_bootstrap_preflight,
    "browser-claim-event": advance_claim,
    "browser-binding-attest": attest_browser_binding,
    "browser-binding-revoke": revoke_browser_binding,
    "browser-alias-bind": bind_browser_alias,
    "browser-attachment-lease": renew_attachment_lease,
    "browser-call-start": start_call,
    "browser-call-complete": complete_call,
    "browser-lead-fallback": lead_fallback,
    "model-retry": model_retry,
    "model-policy": lambda args, emit: (emit(build_model_policy()), EXIT_OK)[1],
    "model-capability-escalate": model_capability_escalate,
    "run-next": run_next,
    "browser-call-before": persist_browser_call,
    "browser-call-after": persist_browser_call,
    "record-observation": _record_observation,
    "reconcile-observations": _reconcile_observations,
    "compact-handoff": compact_handoff,
    "validate": _validate,
    "mapper-packet": _mapper_packet,
    "bind-intake": _bind_intake,
    "agent-packets": agent_packets,
    "cms-catalog-check": _cms_catalog_check,
    "certify-cms": _certify_cms,
    "key": _key,
    "merge": _merge,
    "scan-plan": _scan_plan,
    "manifest": _manifest,
    "developer-action-review": _developer_action_review,
    "action-selection": _action_selection,
    "ticket-action": _ticket_action,
    "record-ticket": _record_ticket,
    "remediation-plan": _remediation_plan,
    "pr-manifest": _pr_manifest,
    "record-pr": _record_pr,
    "decision-queue": _decision_queue,
    "finalize": finalize_command,
    **PERFORMANCE_COMMANDS,
    **LEARNING_COMMANDS,
    **MEMORY_COMMANDS,
}


def dispatch(args: Any, emit: Emit) -> int:
    from ..archive import require_current_execution
    if args.command != "validate" or args.receipt_out is not None:
        require_current_execution()
    try:
        handler = COMMANDS[args.command]
    except KeyError:  # pragma: no cover - argparse owns the command boundary
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"unsupported command: {args.command}")
    return handler(args, emit)
