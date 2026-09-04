"""Command-line parsing and orchestration for the QA harness."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable

from .core import EXIT_GATE, EXIT_INTERNAL, EXIT_OK, EXIT_USAGE, FINAL_FAIL, FINAL_PASS, FINAL_PASS_WITH_ISSUES, HarnessError, JsonArgumentParser, PR_STATUS_VALUES, SCHEMA_VERSION, SOURCE_PROVIDERS, TICKET_RESULT_VALUES, atomic_write_json, document_digest, expect_list, expect_object, expect_stable_id, expect_string, fail, finding_key, read_json, tracking_key, verify_artifact_seal
from .cms import CMS_CATALOG_PATH, build_cms_certificate, cms_release_certification_report, load_cms_catalog, register_cms_certificate
from .targets import validate_ticket_target
from .capture import validate_capture_index, validate_capture_index_files, validate_finding_identity, validate_manifest_capture_files
from .plan import validate_plan
from .handoff import validate_handoff, validate_ticket_results, validate_tracker_scan, validate_triage
from .templates import build_template
from .routing import build_agent_packets
from .ledger import load_handoffs, merge_run, validate_canonical_ledger
from .scan import build_scan_plan
from .ticketing import build_manifest, record_ticket_result, validate_manifest
from .finalization import finalize_run
from .remediation import build_decision_queue, build_pr_manifest, build_remediation_plan, load_fix_handoffs, load_retest_handoffs, record_pr_result, validate_commit_results, validate_decision_results, validate_fix_handoff, validate_pr_manifest, validate_pr_results, validate_remediation_plan, validate_resolution_results, validate_retest_handoff

__all__ = [
    "add_common_input",
    "build_parser",
    "load_ledger_authority",
    "load_remediation_authority",
    "main",
    "parse_verified_field_arguments",
    "print_json",
    "validate_generated_envelope",
]

def validate_generated_envelope(value: Any, kind: str, run_id: str, path: str = "$") -> dict[str, Any]:
    obj = expect_object(value, path)
    if obj.get("schema_version") != SCHEMA_VERSION or obj.get("kind") != kind or obj.get("run_id") != run_id:
        fail(f"expected {kind} for run {run_id}", path)
    return obj


def add_common_input(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--input", type=Path, required=True)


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


def build_parser() -> argparse.ArgumentParser:
    parser = JsonArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True, parser_class=JsonArgumentParser)

    template_parser = sub.add_parser("template", help="emit a starting contract template that must be resolved and validated")
    template_parser.add_argument(
        "--kind",
        required=True,
        choices=(
            "plan", "handoff", "triage", "tracker-scan", "ticket-results",
            "fix-handoff", "commit-results", "pr-results", "retest-handoff", "decision-results",
            "resolution-results",
        ),
    )
    template_parser.add_argument("--run-id", default="qa-run-001")
    template_parser.add_argument("--out", type=Path)

    validate_parser = sub.add_parser("validate", help="validate one contract artifact")
    validate_parser.add_argument(
        "--kind",
        required=True,
        choices=(
            "plan", "capture-index", "handoff", "triage", "tracker-scan", "ledger", "ticket-manifest",
            "ticket-results", "remediation-plan", "fix-handoff", "pr-manifest",
            "commit-results", "pr-results", "retest-handoff", "decision-results", "resolution-results",
        ),
    )
    add_common_input(validate_parser)
    validate_parser.add_argument("--plan", type=Path)
    validate_parser.add_argument("--ledger", type=Path)
    validate_parser.add_argument("--manifest", type=Path)
    validate_parser.add_argument("--tracker-scan", type=Path)
    validate_parser.add_argument("--handoffs-dir", type=Path)
    validate_parser.add_argument("--triage", type=Path)
    validate_parser.add_argument("--remediation-plan", type=Path)
    validate_parser.add_argument("--ticket-results", type=Path)
    validate_parser.add_argument("--fix-handoffs-dir", type=Path)
    validate_parser.add_argument("--commit-results", type=Path)
    validate_parser.add_argument("--pr-manifest", type=Path)
    validate_parser.add_argument("--pr-results", type=Path)
    validate_parser.add_argument("--retest-handoffs-dir", type=Path)
    validate_parser.add_argument("--decision-queue", type=Path)
    validate_parser.add_argument("--artifacts-root", type=Path)
    validate_parser.add_argument("--run-id")

    packets_parser = sub.add_parser("agent-packets", help="generate minimal deterministic physical-agent packets")
    packets_parser.add_argument("--plan", type=Path, required=True)
    packets_parser.add_argument("--out", type=Path, required=True)

    catalog_parser = sub.add_parser("cms-catalog-check", help="validate CMS profiles, provenance, and optional release certification")
    catalog_parser.add_argument("--catalog", type=Path, default=CMS_CATALOG_PATH)
    catalog_parser.add_argument("--require-certifications", action="store_true")

    certification_parser = sub.add_parser("certify-cms", help="seal a passing non-production CMS publish/restore handoff")
    certification_parser.add_argument("--plan", type=Path, required=True)
    certification_parser.add_argument("--handoff", type=Path, required=True)
    certification_parser.add_argument("--catalog", type=Path, default=CMS_CATALOG_PATH)
    certification_parser.add_argument("--out", type=Path, required=True)
    certification_parser.add_argument("--register", action="store_true")

    key_parser = sub.add_parser("key", help="compute stable finding and tracking keys")
    key_parser.add_argument("--identity-file", type=Path, required=True)
    key_parser.add_argument("--ticket-target-file", type=Path)

    merge_parser = sub.add_parser("merge", help="merge immutable specialist handoffs")
    merge_parser.add_argument("--plan", type=Path, required=True)
    merge_parser.add_argument("--handoffs-dir", type=Path, required=True)
    merge_parser.add_argument("--triage", type=Path)
    merge_parser.add_argument("--out", type=Path, required=True)

    scan_plan_parser = sub.add_parser("scan-plan", help="emit exact tracking keys, provider titles, and dedupe queries")
    scan_plan_parser.add_argument("--plan", type=Path, required=True)
    scan_plan_parser.add_argument("--ledger", type=Path, required=True)
    scan_plan_parser.add_argument("--handoffs-dir", type=Path, required=True)
    scan_plan_parser.add_argument("--triage", type=Path)
    scan_plan_parser.add_argument("--out", type=Path, required=True)

    manifest_parser = sub.add_parser("manifest", help="apply eligibility gates and build the ticket queue")
    manifest_parser.add_argument("--plan", type=Path, required=True)
    manifest_parser.add_argument("--ledger", type=Path, required=True)
    manifest_parser.add_argument("--handoffs-dir", type=Path, required=True)
    manifest_parser.add_argument("--triage", type=Path)
    manifest_parser.add_argument("--tracker-scan", type=Path)
    manifest_parser.add_argument("--out", type=Path, required=True)

    record_parser = sub.add_parser("record-ticket", help="atomically record one ticket outcome")
    record_parser.add_argument("--plan", type=Path, required=True)
    record_parser.add_argument("--ledger", type=Path, required=True)
    record_parser.add_argument("--handoffs-dir", type=Path, required=True)
    record_parser.add_argument("--triage", type=Path)
    record_parser.add_argument("--manifest", type=Path, required=True)
    record_parser.add_argument("--tracker-scan", type=Path)
    record_parser.add_argument("--results", type=Path, required=True)
    record_parser.add_argument("--tracking-key", required=True)
    record_parser.add_argument("--status", required=True, choices=sorted(TICKET_RESULT_VALUES))
    record_parser.add_argument("--url")
    record_parser.add_argument("--external-id")
    record_parser.add_argument("--message")
    record_parser.add_argument("--applied-label", action="append", default=[])
    record_parser.add_argument("--applied-tag", action="append", default=[])
    record_parser.add_argument(
        "--verified-field",
        action="append",
        default=[],
        metavar="REFERENCE_NAME=SHA256",
        help="record one Azure field read-back digest",
    )
    record_parser.add_argument("--field-verification-evidence")
    record_parser.add_argument(
        "--attachments-file",
        type=Path,
        help="JSON array recording each manifest screenshot/video as attached, unavailable, or failed",
    )
    record_parser.add_argument("--verified", action="store_true")

    remediation_parser = sub.add_parser(
        "remediation-plan",
        help="build the content-bound fix clusters and selectable decision queue inputs",
    )
    remediation_parser.add_argument("--plan", type=Path, required=True)
    remediation_parser.add_argument("--ledger", type=Path, required=True)
    remediation_parser.add_argument("--handoffs-dir", type=Path, required=True)
    remediation_parser.add_argument("--triage", type=Path)
    remediation_parser.add_argument("--manifest", type=Path, required=True)
    remediation_parser.add_argument("--tracker-scan", type=Path)
    remediation_parser.add_argument("--results", type=Path)
    remediation_parser.add_argument("--out", type=Path, required=True)

    pr_manifest_parser = sub.add_parser("pr-manifest", help="build deterministic draft PR payloads")
    pr_manifest_parser.add_argument("--plan", type=Path, required=True)
    pr_manifest_parser.add_argument("--ledger", type=Path, required=True)
    pr_manifest_parser.add_argument("--handoffs-dir", type=Path, required=True)
    pr_manifest_parser.add_argument("--triage", type=Path)
    pr_manifest_parser.add_argument("--manifest", type=Path, required=True)
    pr_manifest_parser.add_argument("--tracker-scan", type=Path)
    pr_manifest_parser.add_argument("--ticket-results", type=Path, required=True)
    pr_manifest_parser.add_argument("--remediation-plan", type=Path, required=True)
    pr_manifest_parser.add_argument("--fix-handoffs-dir", type=Path, required=True)
    pr_manifest_parser.add_argument("--commit-results", type=Path, required=True)
    pr_manifest_parser.add_argument("--pr-results", type=Path)
    pr_manifest_parser.add_argument("--retest-handoffs-dir", type=Path)
    pr_manifest_parser.add_argument("--artifacts-root", type=Path)
    pr_manifest_parser.add_argument("--out", type=Path, required=True)

    record_pr_parser = sub.add_parser("record-pr", help="atomically record one provider-verified PR outcome")
    record_pr_parser.add_argument("--plan", type=Path, required=True)
    record_pr_parser.add_argument("--ledger", type=Path, required=True)
    record_pr_parser.add_argument("--handoffs-dir", type=Path, required=True)
    record_pr_parser.add_argument("--triage", type=Path)
    record_pr_parser.add_argument("--manifest", type=Path, required=True)
    record_pr_parser.add_argument("--tracker-scan", type=Path)
    record_pr_parser.add_argument("--ticket-results", type=Path, required=True)
    record_pr_parser.add_argument("--remediation-plan", type=Path, required=True)
    record_pr_parser.add_argument("--fix-handoffs-dir", type=Path, required=True)
    record_pr_parser.add_argument("--commit-results", type=Path, required=True)
    record_pr_parser.add_argument("--pr-manifest", type=Path, required=True)
    record_pr_parser.add_argument("--retest-handoffs-dir", type=Path)
    record_pr_parser.add_argument("--artifacts-root", type=Path)
    record_pr_parser.add_argument("--results", type=Path, required=True)
    record_pr_parser.add_argument("--cluster-id", required=True)
    record_pr_parser.add_argument("--attempt", type=int, required=True)
    record_pr_parser.add_argument("--status", required=True, choices=sorted(PR_STATUS_VALUES))
    record_pr_parser.add_argument("--provider", choices=sorted(SOURCE_PROVIDERS))
    record_pr_parser.add_argument("--url")
    record_pr_parser.add_argument("--external-id")
    record_pr_parser.add_argument("--base-sha")
    record_pr_parser.add_argument("--head-branch")
    record_pr_parser.add_argument("--commit-sha")
    record_pr_parser.add_argument("--title-digest")
    record_pr_parser.add_argument("--body-digest")
    record_pr_parser.add_argument("--commit-message-digest")
    record_pr_parser.add_argument("--patch-digest")
    record_pr_parser.add_argument("--commit-verification-evidence")
    record_pr_parser.add_argument("--message")
    record_pr_parser.add_argument("--draft", action="store_true")
    record_pr_parser.add_argument("--verified", action="store_true")

    decision_parser = sub.add_parser("decision-queue", help="emit batched selectable remediation decisions")
    decision_parser.add_argument("--plan", type=Path, required=True)
    decision_parser.add_argument("--ledger", type=Path, required=True)
    decision_parser.add_argument("--handoffs-dir", type=Path, required=True)
    decision_parser.add_argument("--triage", type=Path)
    decision_parser.add_argument("--manifest", type=Path, required=True)
    decision_parser.add_argument("--tracker-scan", type=Path)
    decision_parser.add_argument("--ticket-results", type=Path, required=True)
    decision_parser.add_argument("--remediation-plan", type=Path, required=True)
    decision_parser.add_argument("--fix-handoffs-dir", type=Path)
    decision_parser.add_argument("--commit-results", type=Path)
    decision_parser.add_argument("--pr-manifest", type=Path)
    decision_parser.add_argument("--pr-results", type=Path)
    decision_parser.add_argument("--retest-handoffs-dir", type=Path)
    decision_parser.add_argument("--artifacts-root", type=Path)
    decision_parser.add_argument("--out", type=Path, required=True)

    finalize_parser = sub.add_parser("finalize", help="compute completion state and final verdict")
    finalize_parser.add_argument("--plan", type=Path, required=True)
    finalize_parser.add_argument("--ledger", type=Path, required=True)
    finalize_parser.add_argument("--handoffs-dir", type=Path, required=True)
    finalize_parser.add_argument("--triage", type=Path)
    finalize_parser.add_argument("--manifest", type=Path, required=True)
    finalize_parser.add_argument("--tracker-scan", type=Path)
    finalize_parser.add_argument("--results", type=Path)
    finalize_parser.add_argument("--remediation-plan", type=Path)
    finalize_parser.add_argument("--fix-handoffs-dir", type=Path)
    finalize_parser.add_argument("--commit-results", type=Path)
    finalize_parser.add_argument("--pr-manifest", type=Path)
    finalize_parser.add_argument("--pr-results", type=Path)
    finalize_parser.add_argument("--retest-handoffs-dir", type=Path)
    finalize_parser.add_argument("--artifacts-root", type=Path)
    finalize_parser.add_argument("--resolution-results", type=Path)
    finalize_parser.add_argument("--decision-queue", type=Path)
    finalize_parser.add_argument("--decision-results", type=Path)
    finalize_parser.add_argument("--out", type=Path, required=True)
    return parser


def print_json(value: Any, *, stream: Any = sys.stdout) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True), file=stream)


def load_ledger_authority(args: argparse.Namespace, plan: dict[str, Any]) -> tuple[list[tuple[str, dict[str, Any]]], dict[str, Any] | None]:
    if args.handoffs_dir is None:
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--handoffs-dir is required for canonical ledger validation")
    handoffs = load_handoffs(args.handoffs_dir, plan)
    triage = validate_triage(read_json(args.triage), plan, "triage:$") if args.triage else None
    return handoffs, triage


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
    ticket_results = validate_ticket_results(
        read_json(args.ticket_results),
        plan["run_id"],
        "ticket-results:$",
        expected_manifest_digest=document_digest(manifest),
        manifest=manifest,
    )
    remediation_plan = validate_remediation_plan(
        read_json(args.remediation_plan),
        plan,
        ledger,
        manifest,
        ticket_results,
        scan,
        "remediation-plan:$",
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


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        retest_artifacts_root = _effective_retest_artifacts_root(args)
        if args.command == "template":
            expect_stable_id(args.run_id, "--run-id")
            template = build_template(args.kind, args.run_id)
            if args.out:
                atomic_write_json(args.out, template)
                print_json({"ok": True, "command": "template", "kind": args.kind, "output": str(args.out)})
            else:
                print(json.dumps(template, ensure_ascii=False, indent=2, sort_keys=True))
            return EXIT_OK

        if args.command == "validate":
            value = read_json(args.input)
            if args.kind == "plan":
                validate_plan(value)
            elif args.kind == "capture-index":
                if args.plan is None or args.artifacts_root is None:
                    raise HarnessError(
                        EXIT_USAGE,
                        "USAGE_ERROR",
                        "--plan and --artifacts-root are required for capture-index",
                    )
                plan = validate_plan(read_json(args.plan), "plan:$")
                capture_index = validate_capture_index(value, "capture-index:$", plan=plan)
                validate_capture_index_files(capture_index, args.artifacts_root, plan=plan)
            elif args.kind in {"handoff", "triage", "tracker-scan"}:
                if args.plan is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"--plan is required for {args.kind}")
                plan = validate_plan(read_json(args.plan), "plan:$")
                validator: Callable[..., Any] = {
                    "handoff": validate_handoff,
                    "triage": validate_triage,
                    "tracker-scan": validate_tracker_scan,
                }[args.kind]
                validator(value, plan)
            elif args.kind == "ledger":
                if args.plan is None or args.handoffs_dir is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--plan and --handoffs-dir are required for ledger")
                plan = validate_plan(read_json(args.plan), "plan:$")
                handoffs, triage = load_ledger_authority(args, plan)
                validate_canonical_ledger(value, plan, handoffs, triage)
            elif args.kind == "ticket-manifest":
                if args.plan is None or args.ledger is None or args.handoffs_dir is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--plan, --ledger, and --handoffs-dir are required for ticket-manifest")
                plan = validate_plan(read_json(args.plan), "plan:$")
                handoffs, triage = load_ledger_authority(args, plan)
                ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
                scan = validate_tracker_scan(read_json(args.tracker_scan), plan) if args.tracker_scan else None
                validate_manifest(value, plan, ledger, scan)
            elif args.kind in {"ticket-results", "remediation-plan"}:
                if args.plan is None or args.ledger is None or args.manifest is None or args.handoffs_dir is None:
                    raise HarnessError(
                        EXIT_USAGE,
                        "USAGE_ERROR",
                        f"--plan, --ledger, --manifest, and --handoffs-dir are required for {args.kind}",
                    )
                plan = validate_plan(read_json(args.plan), "plan:$")
                handoffs, triage = load_ledger_authority(args, plan)
                ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
                scan = validate_tracker_scan(read_json(args.tracker_scan), plan) if args.tracker_scan else None
                manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
                ticket_results = (
                    validate_ticket_results(
                        read_json(args.ticket_results),
                        plan["run_id"],
                        expected_manifest_digest=document_digest(manifest),
                        manifest=manifest,
                    )
                    if args.kind == "remediation-plan" and args.ticket_results
                    else None
                )
                if args.kind == "ticket-results":
                    validate_ticket_results(
                        value,
                        plan["run_id"],
                        expected_manifest_digest=document_digest(manifest),
                        manifest=manifest,
                    )
                else:
                    validate_remediation_plan(value, plan, ledger, manifest, ticket_results, scan)
            elif args.kind in {"fix-handoff", "commit-results", "pr-manifest", "pr-results", "retest-handoff", "resolution-results"}:
                if args.plan is None or args.remediation_plan is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"--plan and --remediation-plan are required for {args.kind}")
                plan = validate_plan(read_json(args.plan), "plan:$")
                _, _, _, _, remediation_plan = load_remediation_authority(args, plan)
                if args.kind == "fix-handoff":
                    validate_fix_handoff(value, plan, remediation_plan)
                else:
                    if args.fix_handoffs_dir is None:
                        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"--fix-handoffs-dir is required for {args.kind}")
                    fix_handoffs = load_fix_handoffs(args.fix_handoffs_dir, plan, remediation_plan)
                    retry_retests = _read_retry_retests(args.retest_handoffs_dir)
                    if args.kind == "commit-results":
                        commit_results = validate_commit_results(
                            value,
                            plan,
                            remediation_plan,
                            fix_handoffs,
                            retest_handoffs=retry_retests,
                        )
                        if retry_retests:
                            if args.pr_manifest is None or args.pr_results is None:
                                raise HarnessError(
                                    EXIT_USAGE,
                                    "USAGE_ERROR",
                                    "retest-authorized commit retries require --pr-manifest and --pr-results",
                                )
                            validate_pr_manifest(
                                read_json(args.pr_manifest),
                                plan,
                                remediation_plan,
                                fix_handoffs,
                                commit_results,
                                "pr-manifest:$",
                                retest_handoffs=retry_retests,
                                pr_results=read_json(args.pr_results),
                                artifacts_root=retest_artifacts_root,
                            )
                    else:
                        if args.commit_results is None:
                            raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"--commit-results is required for {args.kind}")
                        commit_results = validate_commit_results(
                            read_json(args.commit_results), plan, remediation_plan, fix_handoffs, "commit-results:$",
                            retest_handoffs=retry_retests,
                        )
                        retry_pr_results = value if args.kind == "pr-results" else (read_json(args.pr_results) if args.pr_results else None)
                        if args.kind == "pr-manifest":
                            validate_pr_manifest(
                                value, plan, remediation_plan, fix_handoffs, commit_results,
                                retest_handoffs=retry_retests, pr_results=retry_pr_results,
                                artifacts_root=retest_artifacts_root,
                            )
                            print_json({"ok": True, "command": "validate", "kind": args.kind, "input": str(args.input)})
                            return EXIT_OK
                        if args.pr_manifest is None:
                            raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"--pr-manifest is required for {args.kind}")
                        pr_manifest = validate_pr_manifest(
                            read_json(args.pr_manifest), plan, remediation_plan, fix_handoffs, commit_results, "pr-manifest:$",
                            retest_handoffs=retry_retests, pr_results=retry_pr_results,
                            artifacts_root=retest_artifacts_root,
                        )
                        if args.kind == "pr-results":
                            validate_pr_results(value, plan, pr_manifest)
                        else:
                            if args.pr_results is None:
                                raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"--pr-results is required for {args.kind}")
                            pr_results = validate_pr_results(
                                read_json(args.pr_results), plan, pr_manifest, "pr-results:$"
                            )
                            if args.kind == "retest-handoff":
                                validate_retest_handoff(
                                    value,
                                    plan,
                                    remediation_plan,
                                    pr_manifest,
                                    pr_results,
                                    artifacts_root=retest_artifacts_root,
                                )
                            else:
                                if args.retest_handoffs_dir is None:
                                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--retest-handoffs-dir is required for resolution-results")
                                retests = load_retest_handoffs(
                                    args.retest_handoffs_dir,
                                    plan,
                                    remediation_plan,
                                    pr_manifest,
                                    pr_results,
                                    artifacts_root=retest_artifacts_root,
                                    fix_handoffs=fix_handoffs,
                                )
                                validate_resolution_results(value, plan, remediation_plan, pr_results, retests)
            elif args.kind == "decision-results":
                if args.decision_queue is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--decision-queue is required for decision-results")
                raw_queue = expect_object(read_json(args.decision_queue), "decision-queue:$")
                queue_run_id = expect_string(raw_queue.get("run_id"), "decision-queue:$.run_id")
                queue = validate_generated_envelope(raw_queue, "decision-queue", queue_run_id, "decision-queue:$")
                verify_artifact_seal(queue, "decision-queue:$")
                validate_decision_results(value, queue)
            else:  # pragma: no cover - argparse owns the choice boundary
                raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"unsupported validation kind: {args.kind}")
            print_json({"ok": True, "command": "validate", "kind": args.kind, "input": str(args.input)})
            return EXIT_OK

        if args.command == "agent-packets":
            plan = validate_plan(read_json(args.plan), "plan:$")
            packets = build_agent_packets(plan)
            atomic_write_json(args.out, packets)
            print_json({"ok": True, "command": "agent-packets", "output": str(args.out), "packets": len(packets["packets"])})
            return EXIT_OK

        if args.command == "cms-catalog-check":
            catalog = load_cms_catalog(args.catalog)
            report = cms_release_certification_report(catalog)
            if (
                args.require_certifications
                and report["enforcement_enabled"]
                and not report["certifications_complete"]
            ):
                raise HarnessError(
                    EXIT_GATE,
                    "CMS_CERTIFICATION_INCOMPLETE",
                    "live CMS certification is missing for one or more adapters",
                    details=report,
                )
            print_json({"ok": True, "command": "cms-catalog-check", **report})
            return EXIT_OK

        if args.command == "certify-cms":
            catalog = load_cms_catalog(args.catalog)
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoff = validate_handoff(read_json(args.handoff), plan, "handoff:$")
            certificate = build_cms_certificate(plan, handoff, catalog)
            atomic_write_json(args.out, certificate)
            if args.register:
                atomic_write_json(args.catalog, register_cms_certificate(catalog, certificate))
            print_json(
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

        if args.command == "key":
            identity = validate_finding_identity(read_json(args.identity_file), "identity:$")
            key_value = finding_key(identity)
            result = {"ok": True, "command": "key", "finding_key": key_value}
            if args.ticket_target_file:
                target = validate_ticket_target(read_json(args.ticket_target_file), "target:$")
                result["tracking_key"] = tracking_key(target, key_value)
            print_json(result)
            return EXIT_OK

        if args.command == "merge":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs = load_handoffs(args.handoffs_dir, plan)
            triage = validate_triage(read_json(args.triage), plan, "triage:$") if args.triage else None
            ledger = merge_run(plan, handoffs, triage)
            atomic_write_json(args.out, ledger)
            print_json(
                {
                    "ok": True,
                    "command": "merge",
                    "output": str(args.out),
                    "coverage": len(ledger["coverage"]),
                    "findings": len(ledger["findings"]),
                }
            )
            return EXIT_OK

        if args.command == "scan-plan":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs, triage = load_ledger_authority(args, plan)
            ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
            scan_plan = build_scan_plan(plan, ledger)
            atomic_write_json(args.out, scan_plan)
            print_json(
                {
                    "ok": True,
                    "command": "scan-plan",
                    "output": str(args.out),
                    "searches": len(scan_plan["searches"]),
                }
            )
            return EXIT_OK

        if args.command == "manifest":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs, triage = load_ledger_authority(args, plan)
            ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
            scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
            manifest = build_manifest(plan, ledger, scan)
            validate_manifest_capture_files(
                manifest,
                handoffs,
                args.handoffs_dir.parent,
                plan=plan,
            )
            atomic_write_json(args.out, manifest)
            print_json({"ok": True, "command": "manifest", "output": str(args.out), "counts": manifest["counts"]})
            return EXIT_OK

        if args.command == "record-ticket":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs, triage = load_ledger_authority(args, plan)
            ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
            scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
            manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
            validate_manifest_capture_files(
                manifest,
                handoffs,
                args.handoffs_dir.parent,
                plan=plan,
            )
            record: dict[str, Any] = {
                "tracking_key": args.tracking_key,
                "status": args.status,
                "verified": args.verified,
            }
            for field in ("url", "external_id", "message"):
                value = getattr(args, field.replace("-", "_"), None)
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
                record["attachments"] = expect_list(
                    read_json(args.attachments_file),
                    "attachments-file:$",
                )
            candidate_results = {
                "schema_version": SCHEMA_VERSION,
                "kind": "ticket-results",
                "run_id": manifest["run_id"],
                "manifest_digest": document_digest(manifest),
                "results": [record],
            }
            validate_ticket_results(
                candidate_results,
                manifest["run_id"],
                "record:$",
                expected_manifest_digest=document_digest(manifest),
                manifest=manifest,
                conflict=True,
            )
            current = read_json(args.results) if args.results.exists() else None
            updated, operation = record_ticket_result(plan, ledger, manifest, scan, current, record)
            atomic_write_json(args.results, updated)
            command_result = {
                "ok": True,
                "command": "record-ticket",
                "operation": operation,
                "output": str(args.results),
                "tracking_key": args.tracking_key,
            }
            if args.status == "partial":
                command_result["decision_card"] = {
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
            print_json(command_result)
            return EXIT_OK

        if args.command == "remediation-plan":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs, triage = load_ledger_authority(args, plan)
            ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
            scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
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
            remediation_plan = build_remediation_plan(plan, ledger, manifest, results, scan)
            atomic_write_json(args.out, remediation_plan)
            print_json(
                {
                    "ok": True,
                    "command": "remediation-plan",
                    "output": str(args.out),
                    "clusters": len(remediation_plan["clusters"]),
                    "decisions": len(remediation_plan["decisions"]),
                }
            )
            return EXIT_OK

        if args.command == "pr-manifest":
            plan = validate_plan(read_json(args.plan), "plan:$")
            _, _, _, _, remediation_plan = load_remediation_authority(args, plan)
            fix_handoffs = load_fix_handoffs(args.fix_handoffs_dir, plan, remediation_plan)
            retry_retests = _read_retry_retests(args.retest_handoffs_dir)
            commit_results = validate_commit_results(
                read_json(args.commit_results), plan, remediation_plan, fix_handoffs, "commit-results:$",
                retest_handoffs=retry_retests,
            )
            prior_pr_results = read_json(args.pr_results) if args.pr_results else None
            manifest = build_pr_manifest(
                plan, remediation_plan, fix_handoffs, commit_results,
                retest_handoffs=retry_retests, pr_results=prior_pr_results,
                artifacts_root=retest_artifacts_root,
            )
            atomic_write_json(args.out, manifest)
            print_json(
                {"ok": True, "command": "pr-manifest", "output": str(args.out), "entries": len(manifest["entries"])}
            )
            return EXIT_OK

        if args.command == "record-pr":
            plan = validate_plan(read_json(args.plan), "plan:$")
            _, _, _, _, remediation_plan = load_remediation_authority(args, plan)
            fix_handoffs = load_fix_handoffs(args.fix_handoffs_dir, plan, remediation_plan)
            retry_retests = _read_retry_retests(args.retest_handoffs_dir)
            commit_results = validate_commit_results(
                read_json(args.commit_results), plan, remediation_plan, fix_handoffs, "commit-results:$",
                retest_handoffs=retry_retests,
            )
            current = read_json(args.results) if args.results.exists() else None
            pr_manifest = validate_pr_manifest(
                read_json(args.pr_manifest), plan, remediation_plan, fix_handoffs, commit_results, "pr-manifest:$",
                retest_handoffs=retry_retests, pr_results=current,
                artifacts_root=retest_artifacts_root,
            )
            record = {
                "cluster_id": args.cluster_id,
                "attempt": args.attempt,
                "status": args.status,
                "verified": args.verified,
            }
            for field in (
                "provider", "url", "external_id", "base_sha", "head_branch", "commit_sha",
                "title_digest", "body_digest", "commit_message_digest", "patch_digest",
                "commit_verification_evidence", "message",
            ):
                value = getattr(args, field)
                if value is not None:
                    record[field] = value
            if args.status in {"created", "updated", "partial"} or args.draft:
                record["draft"] = args.draft
            updated, operation = record_pr_result(pr_manifest, current, record, plan)
            atomic_write_json(args.results, updated)
            print_json(
                {
                    "ok": True,
                    "command": "record-pr",
                    "operation": operation,
                    "output": str(args.results),
                    "cluster_id": args.cluster_id,
                }
            )
            return EXIT_OK

        if args.command == "decision-queue":
            plan = validate_plan(read_json(args.plan), "plan:$")
            _, _, _, _, remediation_plan = load_remediation_authority(args, plan)
            fix_handoffs = (
                load_fix_handoffs(args.fix_handoffs_dir, plan, remediation_plan)
                if args.fix_handoffs_dir
                else []
            )
            retest_handoffs: list[dict[str, Any]] = []
            if args.retest_handoffs_dir:
                if not (args.commit_results and args.pr_manifest and args.pr_results and fix_handoffs):
                    raise HarnessError(
                        EXIT_USAGE,
                        "USAGE_ERROR",
                        "retest decisions require fix handoffs, commit results, PR manifest, and PR results",
                    )
                retry_retests = _read_retry_retests(args.retest_handoffs_dir)
                raw_pr_results = read_json(args.pr_results)
                commit_results = validate_commit_results(
                    read_json(args.commit_results), plan, remediation_plan, fix_handoffs, "commit-results:$",
                    retest_handoffs=retry_retests,
                )
                pr_manifest = validate_pr_manifest(
                    read_json(args.pr_manifest),
                    plan,
                    remediation_plan,
                    fix_handoffs,
                    commit_results,
                    "pr-manifest:$",
                    retest_handoffs=retry_retests,
                    pr_results=raw_pr_results,
                    artifacts_root=retest_artifacts_root,
                )
                pr_results = validate_pr_results(
                    raw_pr_results, plan, pr_manifest, "pr-results:$"
                )
                retest_handoffs = load_retest_handoffs(
                    args.retest_handoffs_dir, plan, remediation_plan, pr_manifest, pr_results,
                    artifacts_root=retest_artifacts_root,
                    fix_handoffs=fix_handoffs,
                )
            queue = build_decision_queue(remediation_plan, fix_handoffs, retest_handoffs)
            atomic_write_json(args.out, queue)
            print_json(
                {"ok": True, "command": "decision-queue", "output": str(args.out), "decisions": len(queue["decisions"])}
            )
            return EXIT_OK

        plan = validate_plan(read_json(args.plan), "plan:$")
        handoffs, triage = load_ledger_authority(args, plan)
        ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
        scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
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
        remediation_plan = (
            validate_remediation_plan(
                read_json(args.remediation_plan), plan, ledger, manifest, results, scan, "remediation-plan:$"
            )
            if args.remediation_plan
            else None
        )
        pr_manifest = None
        pr_results = None
        commit_results = None
        fix_handoffs: list[tuple[str, dict[str, Any]]] = []
        retest_handoffs: list[dict[str, Any]] = []
        if args.fix_handoffs_dir:
            if remediation_plan is None:
                raise HarnessError(
                    EXIT_USAGE,
                    "USAGE_ERROR",
                    "--fix-handoffs-dir requires --remediation-plan",
                )
            fix_handoffs = load_fix_handoffs(
                args.fix_handoffs_dir, plan, remediation_plan
            )
        if args.pr_manifest:
            if remediation_plan is None or args.fix_handoffs_dir is None:
                raise HarnessError(
                    EXIT_USAGE,
                    "USAGE_ERROR",
                    "--pr-manifest requires --remediation-plan and --fix-handoffs-dir",
                )
            if args.commit_results is None:
                raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--pr-manifest requires --commit-results")
            retry_retests = _read_retry_retests(args.retest_handoffs_dir)
            raw_pr_results = read_json(args.pr_results) if args.pr_results else None
            commit_results = validate_commit_results(
                read_json(args.commit_results), plan, remediation_plan, fix_handoffs, "commit-results:$",
                retest_handoffs=retry_retests,
            )
            pr_manifest = validate_pr_manifest(
                read_json(args.pr_manifest), plan, remediation_plan, fix_handoffs, commit_results, "pr-manifest:$",
                retest_handoffs=retry_retests, pr_results=raw_pr_results,
                artifacts_root=retest_artifacts_root,
            )
        if args.pr_results:
            if pr_manifest is None:
                raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--pr-results requires --pr-manifest")
            pr_results = validate_pr_results(read_json(args.pr_results), plan, pr_manifest, "pr-results:$")
        if args.retest_handoffs_dir:
            if remediation_plan is None or pr_manifest is None or pr_results is None:
                raise HarnessError(
                    EXIT_USAGE,
                    "USAGE_ERROR",
                    "--retest-handoffs-dir requires remediation plan, PR manifest, and PR results",
                )
            retest_handoffs = load_retest_handoffs(
                args.retest_handoffs_dir, plan, remediation_plan, pr_manifest, pr_results,
                artifacts_root=retest_artifacts_root,
                fix_handoffs=fix_handoffs,
            )
        resolution_results = read_json(args.resolution_results) if args.resolution_results else None
        decision_queue = read_json(args.decision_queue) if args.decision_queue else None
        decision_results = read_json(args.decision_results) if args.decision_results else None
        report, exit_code = finalize_run(
            plan,
            ledger,
            manifest,
            results,
            scan,
            remediation_plan=remediation_plan,
            pr_manifest=pr_manifest,
            pr_results=pr_results,
            fix_handoffs=fix_handoffs,
            commit_results=commit_results,
            retest_handoffs=retest_handoffs,
            retest_artifacts_root=retest_artifacts_root,
            resolution_results=resolution_results,
            decision_queue=decision_queue,
            decision_results=decision_results,
        )
        atomic_write_json(args.out, report)
        print_json(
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
    except HarnessError as exc:
        print_json(exc.diagnostic(), stream=sys.stderr)
        return exc.exit_code
    except OSError as exc:
        error = HarnessError(EXIT_INTERNAL, "IO_ERROR", str(exc))
        print_json(error.diagnostic(), stream=sys.stderr)
        return error.exit_code
    except Exception as exc:  # pragma: no cover - defensive CLI boundary
        error = HarnessError(EXIT_INTERNAL, "INTERNAL_ERROR", f"{type(exc).__name__}: {exc}")
        print_json(error.diagnostic(), stream=sys.stderr)
        return error.exit_code
