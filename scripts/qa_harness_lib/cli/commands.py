"""Lifecycle command handlers for the QA harness CLI."""
from __future__ import annotations

import json
from typing import Any, Callable

from ..execution.capture import validate_finding_identity, validate_manifest_capture_files
from .authority import (
    _effective_retest_artifacts_root,
    _read_retry_retests,
    load_ledger_authority,
    load_remediation_authority,
    parse_verified_field_arguments,
)
from .validation import require_arguments, validate_artifact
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
    FINAL_FAIL,
    FINAL_PASS,
    FINAL_PASS_WITH_ISSUES,
    HarnessError,
    SCHEMA_VERSION,
    TICKET_RESULT_VALUES,
    atomic_write_json,
    document_digest,
    expect_list,
    expect_stable_id,
    finding_key,
    read_json,
    tracking_key,
)
from ..execution.finalization import finalize_run
from ..execution.handoff import validate_handoff
from ..planning.intake import bind_intake, build_mapper_packet, validate_intake
from ..execution.ledger import load_handoffs, merge_run, validate_canonical_ledger
from ..planning.plan import validate_plan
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
    validate_remediation_plan,
)
from ..remediation.retest import build_decision_queue, load_retest_handoffs
from ..planning.routing import build_agent_packets
from ..execution.scan import build_scan_plan
from ..tickets.targets import validate_ticket_target
from ..planning.templates import build_template
from ..tickets.manifest import build_manifest, validate_manifest
from ..tickets.summary import record_ticket_result
from ..tickets.tracking import validate_ticket_results, validate_tracker_scan, validate_triage

Emit = Callable[[Any], None]


def _template(args: Any, emit: Emit) -> int:
    expect_stable_id(args.run_id, "--run-id")
    template = build_template(args.kind, args.run_id)
    if not args.out:
        print(json.dumps(template, ensure_ascii=False, indent=2, sort_keys=True))
        return EXIT_OK
    atomic_write_json(args.out, template)
    emit({"ok": True, "command": "template", "kind": args.kind, "output": str(args.out)})
    return EXIT_OK


def _validate(args: Any, emit: Emit) -> int:
    validate_artifact(args)
    emit({"ok": True, "command": "validate", "kind": args.kind, "input": str(args.input)})
    return EXIT_OK


def _mapper_packet(args: Any, emit: Emit) -> int:
    previous = read_json(args.previous_intake) if args.previous_intake else None
    intake = validate_intake(read_json(args.intake), "intake:$", previous_intake=previous)
    packet = build_mapper_packet(intake, previous_intake=previous)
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


def _agent_packets(args: Any, emit: Emit) -> int:
    packets = build_agent_packets(validate_plan(read_json(args.plan), "plan:$"))
    atomic_write_json(args.out, packets)
    emit(
        {
            "ok": True,
            "command": "agent-packets",
            "output": str(args.out),
            "packets": len(packets["packets"]),
            "blocked_cases": packets["cost_proxy"]["blocked_case_count"],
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
    plan = validate_plan(read_json(args.plan), "plan:$")
    handoffs = load_handoffs(args.handoffs_dir, plan)
    triage = validate_triage(read_json(args.triage), plan, "triage:$") if args.triage else None
    ledger = merge_run(plan, handoffs, triage)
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
    validate_manifest_capture_files(manifest, handoffs, args.handoffs_dir.parent, plan=plan)
    atomic_write_json(args.out, manifest)
    emit({"ok": True, "command": "manifest", "output": str(args.out), "counts": manifest["counts"]})
    return EXIT_OK


def _ticket_record(args: Any) -> dict[str, Any]:
    record: dict[str, Any] = {
        "tracking_key": args.tracking_key,
        "status": args.status,
        "verified": args.verified,
    }
    for field in ("url", "external_id", "message"):
        value = getattr(args, field, None)
        if value is not None:
            record[field] = value
    if args.applied_label:
        record["applied_labels"] = sorted(set(args.applied_label))
    if args.applied_tag:
        record["applied_tags"] = sorted(set(args.applied_tag))
    if args.verified_field:
        record["verified_fields"] = parse_verified_field_arguments(args.verified_field)
    if args.field_verification_evidence is not None:
        record["field_verification_evidence"] = args.field_verification_evidence
    if args.attachments_file is not None:
        record["attachments"] = expect_list(read_json(args.attachments_file), "attachments-file:$")
    return record


def _record_ticket(args: Any, emit: Emit) -> int:
    plan, handoffs, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    validate_manifest_capture_files(manifest, handoffs, args.handoffs_dir.parent, plan=plan)
    record = _ticket_record(args)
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
    )
    current = read_json(args.results) if args.results.exists() else None
    updated, operation = record_ticket_result(plan, ledger, manifest, scan, current, record)
    atomic_write_json(args.results, updated)
    result: dict[str, Any] = {
        "ok": True,
        "command": "record-ticket",
        "operation": operation,
        "output": str(args.results),
        "tracking_key": args.tracking_key,
    }
    if args.status == "partial":
        result["decision_card"] = {
            "blocker": "attachment-verification-failed",
            "question": "How should QA continue after screenshot attachment verification failed?",
            "recommended_option": "retry-attachment",
            "options": [
                {
                    "option_id": "retry-attachment",
                    "label": "Retry attachment",
                    "description": "Retry the provider upload and remote digest-verification stage.",
                },
                {
                    "option_id": "keep-blocked",
                    "label": "Keep blocked",
                    "description": "Keep the finding unfinalized without creating a replacement ticket.",
                },
            ],
        }
    emit(result)
    return EXIT_OK


def _remediation_plan(args: Any, emit: Emit) -> int:
    plan, _, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    results = (
        validate_ticket_results(
            read_json(args.results),
            plan["run_id"],
            "ticket-results:$",
            expected_manifest_digest=document_digest(manifest),
            manifest=manifest,
        )
        if args.results
        else None
    )
    remediation = build_remediation_plan(plan, ledger, manifest, results, scan)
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


def _finalize(args: Any, emit: Emit) -> int:
    plan, _, _, ledger, scan = _ledger_context(args)
    manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
    results = (
        validate_ticket_results(
            read_json(args.results),
            plan["run_id"],
            "ticket-results:$",
            expected_manifest_digest=document_digest(manifest),
            manifest=manifest,
        )
        if args.results
        else None
    )
    remediation = (
        validate_remediation_plan(
            read_json(args.remediation_plan),
            plan,
            ledger,
            manifest,
            results,
            scan,
            "remediation-plan:$",
        )
        if args.remediation_plan
        else None
    )
    fix_handoffs: list[Any] = []
    if args.fix_handoffs_dir:
        if remediation is None:
            raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--fix-handoffs-dir requires --remediation-plan")
        fix_handoffs = load_fix_handoffs(args.fix_handoffs_dir, plan, remediation)
    pr_manifest = pr_results = commit_results = None
    retries = _read_retry_retests(args.retest_handoffs_dir)
    if args.pr_manifest:
        if remediation is None or not fix_handoffs:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--pr-manifest requires --remediation-plan and --fix-handoffs-dir",
            )
        require_arguments(args, ("commit_results",), "pr-manifest")
        commit_results = validate_commit_results(
            read_json(args.commit_results),
            plan,
            remediation,
            fix_handoffs,
            "commit-results:$",
            retest_handoffs=retries,
        )
        raw_results = read_json(args.pr_results) if args.pr_results else None
        pr_manifest = validate_pr_manifest(
            read_json(args.pr_manifest),
            plan,
            remediation,
            fix_handoffs,
            commit_results,
            "pr-manifest:$",
            retest_handoffs=retries,
            pr_results=raw_results,
            artifacts_root=_effective_retest_artifacts_root(args),
        )
    if args.pr_results:
        if pr_manifest is None:
            raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--pr-results requires --pr-manifest")
        pr_results = validate_pr_results(read_json(args.pr_results), plan, pr_manifest, "pr-results:$")
    retests: list[dict[str, Any]] = []
    if args.retest_handoffs_dir:
        if remediation is None or pr_manifest is None or pr_results is None:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--retest-handoffs-dir requires remediation plan, PR manifest, and PR results",
            )
        retests = load_retest_handoffs(
            args.retest_handoffs_dir,
            plan,
            remediation,
            pr_manifest,
            pr_results,
            artifacts_root=_effective_retest_artifacts_root(args),
            fix_handoffs=fix_handoffs,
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
        resolution_results=read_json(args.resolution_results) if args.resolution_results else None,
        decision_queue=read_json(args.decision_queue) if args.decision_queue else None,
        decision_results=read_json(args.decision_results) if args.decision_results else None,
    )
    atomic_write_json(args.out, report)
    emit(
        {
            "ok": exit_code in {FINAL_PASS, FINAL_PASS_WITH_ISSUES, FINAL_FAIL},
            "command": "finalize",
            "output": str(args.out),
            "verdict": report["verdict"],
            "completion_status": report["completion_status"],
            "exit_code": exit_code,
        }
    )
    return exit_code


COMMANDS = {
    "template": _template,
    "validate": _validate,
    "mapper-packet": _mapper_packet,
    "bind-intake": _bind_intake,
    "agent-packets": _agent_packets,
    "cms-catalog-check": _cms_catalog_check,
    "certify-cms": _certify_cms,
    "key": _key,
    "merge": _merge,
    "scan-plan": _scan_plan,
    "manifest": _manifest,
    "record-ticket": _record_ticket,
    "remediation-plan": _remediation_plan,
    "pr-manifest": _pr_manifest,
    "record-pr": _record_pr,
    "decision-queue": _decision_queue,
    "finalize": _finalize,
}


def dispatch(args: Any, emit: Emit) -> int:
    try:
        handler = COMMANDS[args.command]
    except KeyError:  # pragma: no cover - argparse owns the command boundary
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"unsupported command: {args.command}")
    return handler(args, emit)
