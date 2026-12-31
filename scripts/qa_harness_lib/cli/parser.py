"""Command-line parsing and orchestration for the QA harness."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from ..cms.catalog import CMS_CATALOG_PATH
from ..core import (
    JsonArgumentParser,
    PR_STATUS_VALUES,
    RESULTS_BY_OPERATION,
    SOURCE_PROVIDERS,
)

__all__ = [
    "add_common_input",
    "build_parser",
]

MEMORY_ARTIFACT_KINDS = (
    "memory-query", "memory-results", "memory-selection", "memory-candidates",
    "memory-promotion", "memory-catalog", "console-observations",
)
TEMPLATE_KINDS = (
    "intake", "plan-input", "plan", "handoff", "triage", "tracker-scan", "ticket-results",
    "fix-handoff", "commit-results", "pr-results", "retest-handoff",
    "decision-results", "resolution-results",
)
VALIDATION_KINDS = (
    "intake", "plan", "capture-index", "handoff", "triage", "tracker-scan",
    "ledger", "ticket-manifest", "ticket-results", "remediation-plan",
    "fix-handoff", "pr-manifest", "commit-results", "pr-results",
    "retest-handoff", "decision-results", "resolution-results",
    "orchestration-state", "orchestration-summary", "runtime-observations",
    "observation-triage", "developer-action-review",
    "action-selection", "mapper-result", "mapper-discovery-resource",
    *MEMORY_ARTIFACT_KINDS,
)


def add_common_input(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--input", type=Path, required=True)


def add_jira_parsers(sub: Any) -> None:
    jira_target_parser = sub.add_parser("jira-target", help="resolve a Jira URL and field mapping from complete exported connector metadata")
    jira_target_parser.add_argument("--url", required=True)
    jira_target_parser.add_argument("--metadata", type=Path, required=True)
    jira_target_parser.add_argument("--target-id", default="jira-main")
    jira_target_parser.add_argument("--out", type=Path, required=True)

    jira_verify_parser = sub.add_parser("jira-verify", help="verify exported Jira read-back against the sealed ticket action")
    jira_verify_parser.add_argument("--ticket-action", type=Path, required=True)
    jira_verify_parser.add_argument("--issue", type=Path, required=True)
    jira_verify_parser.add_argument("--evidence", required=True)
    jira_verify_parser.add_argument("--attachment-bundle", type=Path)
    jira_verify_parser.add_argument("--out", type=Path, required=True)

    jira_stage_parser = sub.add_parser("jira-stage-screenshots", help="check and stage the exact screenshots in a selected Jira action")
    jira_stage_parser.add_argument("--ticket-action", type=Path, required=True)
    jira_stage_parser.add_argument("--artifacts-root", type=Path, required=True)
    jira_stage_parser.add_argument("--stage-dir", type=Path, required=True)
    jira_stage_parser.add_argument("--out", type=Path, required=True)

    upload_parser = sub.add_parser("jira-upload-screenshots", help="upload selected Jira screenshots through the authenticated REST API")
    _add_ledger_arguments(upload_parser)
    for option in ("tracker-scan", "manifest", "action-review", "action-selection", "ticket-action",
                   "attachment-bundle", "state", "out", "issue-out"):
        upload_parser.add_argument(f"--{option}", type=Path, required=True)
    for option in ("tracking-key", "issue-url", "issue-id"):
        upload_parser.add_argument(f"--{option}", required=True)
    upload_parser.add_argument("--preflight", action="store_true", help="verify authentication, destination, files, and permissions without uploading")
    upload_parser.add_argument("--api-gateway", action="store_true", help="use the resolved cloud ID for a scoped API token")


def add_github_parsers(sub: Any) -> None:
    stage = sub.add_parser("github-stage-screenshots", help="stage the selected GitHub screenshots")
    for option in ("ticket-action", "artifacts-root", "stage-dir", "out"):
        stage.add_argument(f"--{option}", type=Path, required=True)
    verify = sub.add_parser("github-verify", help="verify saved GitHub content and screenshots")
    for option in ("ticket-action", "issue", "attachment-bundle", "out"):
        verify.add_argument(f"--{option}", type=Path, required=True)
    publish = sub.add_parser("github-publish", help="publish the selected GitHub issue with exact screenshots")
    _add_ledger_arguments(publish)
    for option in ("tracker-scan", "manifest", "action-review", "action-selection", "ticket-action",
                   "attachment-bundle", "state", "out", "issue-out"):
        publish.add_argument(f"--{option}", type=Path, required=True)
    publish.add_argument("--tracking-key", required=True)
    publish.add_argument("--preflight", action="store_true")
    publish.add_argument("--use-saved-login", action="store_true", help="explicitly use gh's saved login instead of environment tokens")


def _add_mapper_discovery_parsers(sub: Any) -> None:
    discovery = sub.add_parser("execute-mapper-discovery", help="execute one sealed pre-plan discovery round")
    discovery.add_argument("--run-dir", type=Path, required=True)
    discovery.add_argument("--round", type=int, required=True)
    discovery.add_argument("--cdp-endpoint", required=True)
    discovery.add_argument("--max-actions", type=int, default=4)
    draft = sub.add_parser("apply-mapper-draft", help="apply a structured worker Mapper draft")
    draft.add_argument("--run-dir", type=Path, required=True)
    draft.add_argument("--round", type=int, required=True)
    add_common_input(draft)


def build_parser() -> argparse.ArgumentParser:
    parser = JsonArgumentParser(description=__doc__)
    sub = parser.add_subparsers(
        dest="command", required=True, parser_class=JsonArgumentParser
    )

    host_parser = sub.add_parser("execute-browser-queue", help="execute ready browser work through an exact-tab browser host")
    host_parser.add_argument("--run-dir", type=Path, required=True)
    host_parser.add_argument("--assignment-id", required=True)
    host_parser.add_argument("--cdp-endpoint", required=True)
    host_parser.add_argument("--max-actions", type=int, default=64)
    host_parser.add_argument("--browser-backend", choices=("playwright", "agent-browser"), default="playwright")

    _add_mapper_discovery_parsers(sub)

    doctor = sub.add_parser("toolchain-doctor", help="verify pinned companion skills and browser tools")
    doctor.add_argument("--static", action="store_true", help="inspect installation only; no live capability claim")

    template_parser = sub.add_parser(
        "template", help="emit a starting contract template that must be resolved and validated"
    )
    template_parser.add_argument(
        "--kind",
        required=True,
        choices=TEMPLATE_KINDS,
    )
    template_parser.add_argument("--run-id", default="qa-run-001")
    template_parser.add_argument("--out", type=Path)

    _add_orchestration_parsers(sub)

    compact = sub.add_parser("compact-handoff", help="bind or expand a Luna High specialist draft")
    compact.add_argument("--run-dir", type=Path, required=True)
    compact.add_argument("--assignment-id", required=True)
    compact.add_argument("--input", type=Path)
    validate_parser = sub.add_parser("validate", help="validate one contract artifact")
    validate_parser.add_argument(
        "--kind",
        required=True,
        choices=VALIDATION_KINDS,
    )
    add_common_input(validate_parser)
    validate_parser.add_argument("--run-dir", type=Path)
    validate_parser.add_argument("--receipt-out", type=Path)
    for option in (
        "plan",
        "ledger",
        "manifest",
        "tracker-scan",
        "handoffs-dir",
        "triage",
        "remediation-plan",
        "ticket-results",
        "fix-handoffs-dir",
        "commit-results",
        "pr-manifest",
        "pr-results",
        "retest-handoffs-dir",
        "decision-queue",
        "artifacts-root",
        "previous-intake",
        "intake",
        "memory-query",
        "memory-results",
        "memory-candidates",
        "observation-log",
        "action-review",
        "action-selection",
    ):
        validate_parser.add_argument(f"--{option}", type=Path)
    validate_parser.add_argument("--run-id")
    validate_parser.add_argument("--evaluated-at")

    packets_parser = sub.add_parser(
        "agent-packets", help="generate minimal deterministic physical-agent packets"
    )
    packets_parser.add_argument("--plan", type=Path, required=True)
    packets_parser.add_argument("--run-dir", type=Path, required=True)

    mapper_parser = sub.add_parser(
        "mapper-packet",
        help="generate a minimal mapper packet after its intake questions are resolved",
    )
    mapper_parser.add_argument("--intake", type=Path, required=True)
    mapper_parser.add_argument("--previous-intake", type=Path)
    mapper_parser.add_argument("--run-dir", type=Path, required=True)
    mapper_parser.add_argument("--out", type=Path, required=True)

    bind_parser = sub.add_parser(
        "bind-intake", help="bind a validated sealed intake revision into a plan"
    )
    bind_parser.add_argument("--intake", type=Path, required=True)
    bind_parser.add_argument("--previous-intake", type=Path)
    bind_parser.add_argument("--plan", type=Path, required=True)
    bind_parser.add_argument("--out", type=Path, required=True)

    catalog_parser = sub.add_parser(
        "cms-catalog-check",
        help="validate CMS profiles, provenance, and optional release certification",
    )
    catalog_parser.add_argument("--catalog", type=Path, default=CMS_CATALOG_PATH)
    catalog_parser.add_argument("--require-certifications", action="store_true")

    certification_parser = sub.add_parser(
        "certify-cms", help="seal a passing non-production CMS publish/restore handoff"
    )
    certification_parser.add_argument("--plan", type=Path, required=True)
    certification_parser.add_argument("--handoff", type=Path, required=True)
    certification_parser.add_argument("--catalog", type=Path, default=CMS_CATALOG_PATH)
    certification_parser.add_argument("--out", type=Path, required=True)
    certification_parser.add_argument("--register", action="store_true")

    key_parser = sub.add_parser("key", help="compute stable finding and tracking keys")
    key_parser.add_argument("--identity-file", type=Path, required=True)
    key_parser.add_argument("--ticket-target-file", type=Path)

    add_jira_parsers(sub)
    add_github_parsers(sub)

    merge_parser = sub.add_parser("merge", help="merge immutable specialist handoffs")
    merge_parser.add_argument("--plan", type=Path, required=True)
    merge_parser.add_argument("--handoffs-dir", type=Path, required=True)
    merge_parser.add_argument("--run-dir", type=Path, required=True)
    merge_parser.add_argument("--triage", type=Path)
    merge_parser.add_argument("--out", type=Path, required=True)

    scan_parser = sub.add_parser(
        "scan-plan", help="emit exact tracking keys, provider titles, and dedupe queries"
    )
    scan_parser.add_argument("--plan", type=Path, required=True)
    scan_parser.add_argument("--ledger", type=Path, required=True)
    scan_parser.add_argument("--handoffs-dir", type=Path, required=True)
    scan_parser.add_argument("--triage", type=Path)
    scan_parser.add_argument("--out", type=Path, required=True)

    manifest_parser = sub.add_parser(
        "manifest", help="apply eligibility gates and build the ticket queue"
    )
    manifest_parser.add_argument("--plan", type=Path, required=True)
    manifest_parser.add_argument("--ledger", type=Path, required=True)
    manifest_parser.add_argument("--handoffs-dir", type=Path, required=True)
    manifest_parser.add_argument("--triage", type=Path)
    manifest_parser.add_argument("--tracker-scan", type=Path)
    manifest_parser.add_argument("--out", type=Path, required=True)

    _add_action_parsers(sub)

    record_parser = sub.add_parser(
        "record-ticket", help="atomically record one ticket outcome"
    )
    record_parser.add_argument("--plan", type=Path, required=True)
    record_parser.add_argument("--ledger", type=Path, required=True)
    record_parser.add_argument("--handoffs-dir", type=Path, required=True)
    record_parser.add_argument("--triage", type=Path)
    record_parser.add_argument("--manifest", type=Path, required=True)
    record_parser.add_argument("--tracker-scan", type=Path)
    record_parser.add_argument("--ticket-action", type=Path, required=True)
    record_parser.add_argument("--results", type=Path, required=True)
    record_parser.add_argument("--tracking-key", required=True)
    record_parser.add_argument(
        "--status",
        required=True,
        choices=sorted(
            RESULTS_BY_OPERATION["create"] | RESULTS_BY_OPERATION["reuse"]
        ),
        help="record the terminal outcome of an authorized provider create or reuse",
    )
    record_parser.add_argument("--url")
    record_parser.add_argument("--external-id")
    record_parser.add_argument("--jira-issue-id")
    record_parser.add_argument("--jira-attachment-receipts", type=Path,
                               help="JSON array of verified Jira screenshot receipts")
    record_parser.add_argument("--github-attachment-receipts", type=Path)
    record_parser.add_argument("--message")
    record_parser.add_argument("--applied-label", action="append", default=[])
    record_parser.add_argument(
        "--verified-field",
        action="append",
        default=[],
        metavar="REFERENCE_NAME=SHA256",
        help="record one Jira field read-back digest",
    )
    record_parser.add_argument("--field-verification-evidence")

    record_parser.add_argument("--verified", action="store_true")
    _add_action_authority_arguments(record_parser)

    remediation_parser = sub.add_parser(
        "remediation-plan",
        help="build the content-bound fix clusters and selectable decision queue inputs",
    )
    _add_ledger_arguments(remediation_parser)
    remediation_parser.add_argument("--manifest", type=Path, required=True)
    remediation_parser.add_argument("--tracker-scan", type=Path)
    remediation_parser.add_argument("--results", type=Path)
    _add_action_authority_arguments(remediation_parser)
    remediation_parser.add_argument("--out", type=Path, required=True)

    pr_manifest_parser = sub.add_parser(
        "pr-manifest", help="build deterministic draft PR payloads"
    )
    _add_remediation_arguments(pr_manifest_parser)
    pr_manifest_parser.add_argument("--pr-results", type=Path)
    pr_manifest_parser.add_argument("--out", type=Path, required=True)

    record_pr_parser = sub.add_parser(
        "record-pr", help="atomically record one provider-verified PR outcome"
    )
    _add_remediation_arguments(record_pr_parser)
    record_pr_parser.add_argument("--pr-manifest", type=Path, required=True)
    record_pr_parser.add_argument("--results", type=Path, required=True)
    record_pr_parser.add_argument("--cluster-id", required=True)
    record_pr_parser.add_argument("--attempt", type=int, required=True)
    record_pr_parser.add_argument("--status", required=True, choices=sorted(PR_STATUS_VALUES))
    record_pr_parser.add_argument("--provider", choices=sorted(SOURCE_PROVIDERS))
    for option in (
        "url",
        "external-id",
        "base-sha",
        "head-branch",
        "commit-sha",
        "title-digest",
        "body-digest",
        "commit-message-digest",
        "patch-digest",
        "commit-verification-evidence",
        "message",
    ):
        record_pr_parser.add_argument(f"--{option}")
    record_pr_parser.add_argument("--draft", action="store_true")
    record_pr_parser.add_argument("--verified", action="store_true")

    decision_parser = sub.add_parser(
        "decision-queue", help="emit batched selectable remediation decisions"
    )
    _add_remediation_arguments(decision_parser, fixes_required=False, commits_required=False)
    decision_parser.add_argument("--pr-manifest", type=Path)
    decision_parser.add_argument("--pr-results", type=Path)
    decision_parser.add_argument("--out", type=Path, required=True)

    finalize_parser = sub.add_parser(
        "finalize", help="compute completion state and final verdict"
    )
    _add_finalization_authority_arguments(finalize_parser)
    finalize_parser.add_argument("--learning-evaluated-at")
    finalize_parser.add_argument("--out", type=Path, required=True)
    _add_performance_parsers(sub)
    _add_memory_parsers(sub)
    return parser


def _add_orchestration_parsers(sub: Any) -> None:
    init_reference_parser = sub.add_parser(
        "init-reference-set",
        help="create a stable version-neutral QA reference-set directory",
    )
    init_reference_parser.add_argument("--workspace-root", type=Path, required=True)
    init_reference_parser.add_argument("--reference-set-id", required=True)
    init_run_parser = sub.add_parser(
        "init-run", help="create a stable version-neutral QA run directory"
    )
    init_run_parser.add_argument("--workspace-root", type=Path, required=True)
    init_run_parser.add_argument("--run-id", required=True)
    init_run_parser.add_argument("--as-of", required=True)
    init_run_parser.add_argument(
        "--learning-mode", choices=("off", "read-only", "read-write")
    )
    bootstrap_parser = sub.add_parser(
        "browser-bootstrap-preflight",
        help="seal one bounded browser handoff capability and allocation decision",
    )
    bootstrap_parser.add_argument("--plan", type=Path, required=True)
    bootstrap_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(bootstrap_parser)
    orchestration_init_parser = sub.add_parser(
        "orchestration-init",
        help="initialize canonical browser resources and assignment locks from generated packets",
    )
    orchestration_init_parser.add_argument("--plan", type=Path, required=True)
    orchestration_init_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(orchestration_init_parser)
    schedule_parser = sub.add_parser(
        "orchestration-schedule-ready",
        help="atomically reserve the maximal conflict-free set of ready assignments",
    )
    schedule_parser.add_argument("--run-dir", type=Path, required=True)
    schedule_parser.add_argument("--expected-state-digest", required=True)
    claim_parser = sub.add_parser(
        "browser-claim-event",
        help="advance one explicit browser claim or release handshake transition",
    )
    claim_parser.add_argument("--run-dir", type=Path, required=True)
    claim_parser.add_argument(
        "--event-type",
        required=True,
        choices=(
            "claim-requested",
            "claim-granted",
            "claim-accepted",
            "release-requested",
            "release-confirmed",
        ),
    )
    claim_parser.add_argument("--assignment-id", required=True)
    claim_parser.add_argument("--claim-id", required=True)
    claim_parser.add_argument("--expected-lane-revision", type=int)
    claim_parser.add_argument("--expected-lane-digest")
    alias_parser = sub.add_parser(
        "browser-alias-bind",
        help="bind one executor-local CUA browser alias to a stable browser identity",
    )
    alias_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(alias_parser)
    alias_parser.add_argument("--expected-state-digest")
    binding_attest_parser = sub.add_parser(
        "browser-binding-attest",
        help="append a provider browser-binding attestation under assignment lane CAS",
    )
    binding_attest_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(binding_attest_parser)
    binding_attest_parser.add_argument("--expected-lane-revision", type=int)
    binding_attest_parser.add_argument("--expected-lane-digest")
    binding_revoke_parser = sub.add_parser(
        "browser-binding-revoke",
        help="confirm provider revocation before clearing an assignment binding",
    )
    binding_revoke_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(binding_revoke_parser)
    binding_revoke_parser.add_argument("--expected-lane-revision", type=int)
    binding_revoke_parser.add_argument("--expected-lane-digest")
    lease_parser = sub.add_parser(
        "browser-attachment-lease",
        help="seal a short-lived exact adapter-reported live-tab attachment lease",
    )
    lease_parser.add_argument("--run-dir", type=Path, required=True)
    lease_parser.add_argument("--evaluated-at", required=True)
    add_common_input(lease_parser)
    lease_parser.add_argument("--expected-lane-revision", type=int)
    lease_parser.add_argument("--expected-lane-digest")
    start_parser = sub.add_parser(
        "browser-call-start",
        help="start the next exact packet-compiled browser action",
    )
    start_parser.add_argument("--run-dir", type=Path, required=True)
    start_parser.add_argument("--action-id", required=True)
    start_parser.add_argument("--evaluated-at", required=True)
    start_parser.add_argument("--expected-lane-revision", type=int)
    start_parser.add_argument("--expected-lane-digest")
    complete_parser = sub.add_parser(
        "browser-call-complete",
        help="seal and persist one structured result immediately after browser execution",
    )
    complete_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(complete_parser)
    complete_parser.add_argument("--expected-lane-revision", type=int)
    complete_parser.add_argument("--expected-lane-digest")
    fallback_parser = sub.add_parser(
        "browser-lead-fallback",
        help="seal an ineligible specialist readiness interruption and open fenced Lead readiness",
    )
    fallback_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(fallback_parser)
    fallback_parser.add_argument("--expected-lane-revision", type=int)
    fallback_parser.add_argument("--expected-lane-digest")
    sub.add_parser("model-policy", help="show current role models and bounded escalation policy")
    retry_parser = sub.add_parser("model-retry", help="record a stopped managed attempt without granting execution authority")
    retry_parser.add_argument("--input", type=Path, required=True)
    retry_parser.add_argument("--out", type=Path, required=True)
    escalation_parser = sub.add_parser(
        "model-capability-escalate",
        help="record a delegated Luna rejection and authorized Sol retry before browser ownership",
    )
    escalation_parser.add_argument("--plan", type=Path, required=True)
    escalation_parser.add_argument("--run-dir", type=Path, required=True)
    escalation_parser.add_argument("--input", type=Path, required=True)
    escalation_parser.add_argument("--out", type=Path, required=True)
    next_parser = sub.add_parser(
        "run-next",
        help="derive one exact next action exclusively from canonical run artifacts",
    )
    next_parser.add_argument("--run-dir", type=Path, required=True)
    next_parser.add_argument("--evaluated-at", required=True)
    next_parser.add_argument("--assignment-id")
    next_parser.add_argument(
        "--advance", action="store_true",
        help="execute bounded local Lead bookkeeping until an input or execution boundary",
    )
    for phase in ("before", "after"):
        sidecar_parser = sub.add_parser(
            f"browser-call-{phase}",
            help=f"persist the immutable {phase} sidecar for one browser call",
        )
        sidecar_parser.add_argument("--run-dir", type=Path, required=True)
        sidecar_parser.add_argument("--state", type=Path, required=True)
        sidecar_parser.add_argument("--call-id", required=True)
    for command, help_text in (
        ("record-observation", "append one sanitized network anomaly to the run log"),
        ("reconcile-observations", "seal terminal Lead triage for all network anomalies"),
    ):
        observation_parser = sub.add_parser(command, help=help_text)
        observation_parser.add_argument("--run-dir", type=Path, required=True)
        add_common_input(observation_parser)


def _add_action_parsers(sub: Any) -> None:
    review_parser = sub.add_parser(
        "developer-action-review", help="render the digest-bound finding action board"
    )
    _add_ledger_arguments(review_parser)
    review_parser.add_argument("--manifest", type=Path, required=True)
    review_parser.add_argument("--tracker-scan", type=Path)
    review_parser.add_argument("--out", type=Path, required=True)
    selection_parser = sub.add_parser(
        "action-selection", help="bind one typed action choice to current run authority"
    )
    _add_ledger_arguments(selection_parser)
    selection_parser.add_argument("--manifest", type=Path, required=True)
    selection_parser.add_argument("--tracker-scan", type=Path)
    selection_parser.add_argument("--review", type=Path, required=True)
    selection_source = selection_parser.add_mutually_exclusive_group(required=True)
    selection_source.add_argument("--input", type=Path, help="typed action-selection-input/v1 choice")
    selection_source.add_argument("--from-intake", action="store_true", help="derive FILE choices from explicit auto ticketing authority")
    selection_parser.add_argument("--out", type=Path, required=True)

    ticket_action_parser = sub.add_parser(
        "ticket-action",
        help="seal one selected FILE action before provider work",
        description=(
            "Seal one selected FILE action before provider work. "
            "Selected FIX work is compiled by remediation-plan."
        ),
    )
    ticket_action_parser.add_argument("--plan", type=Path, required=True)
    ticket_action_parser.add_argument("--ledger", type=Path, required=True)
    ticket_action_parser.add_argument("--handoffs-dir", type=Path, required=True)
    ticket_action_parser.add_argument("--triage", type=Path, required=True)
    ticket_action_parser.add_argument("--tracker-scan", type=Path, required=True)
    ticket_action_parser.add_argument("--manifest", type=Path, required=True)
    ticket_action_parser.add_argument("--action-review", type=Path, required=True)
    ticket_action_parser.add_argument("--action-selection", type=Path, required=True)
    ticket_action_parser.add_argument("--tracking-key", required=True)
    ticket_action_parser.add_argument("--out", type=Path, required=True)


def _add_performance_parsers(sub: Any) -> None:
    reuse_summary_parser = sub.add_parser("workflow-reuse-summary", help="show validated procedure reuse and observed effort; never infer savings")
    reuse_summary_parser.add_argument("--run-dir", type=Path, required=True)
    record_parser = sub.add_parser(
        "telemetry-span-record",
        help="persist one immutable, non-authoritative monotonic performance span",
    )
    record_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(record_parser)
    summary_parser = sub.add_parser(
        "telemetry-summary",
        help="summarize one or more performance-span sets without changing run authority",
    )
    summary_parser.add_argument(
        "--run-dir",
        type=Path,
        action="append",
        required=True,
        help="repeat for matched benchmark runs",
    )
    benchmark_parser = sub.add_parser(
        "telemetry-benchmark",
        help="evaluate a matched before/after performance benchmark plan",
    )
    add_common_input(benchmark_parser)
    benchmark_parser.add_argument(
        "--before-run-dir", type=Path, action="append", required=True
    )
    benchmark_parser.add_argument(
        "--after-run-dir", type=Path, action="append", required=True
    )


def _add_memory_parsers(sub: Any) -> None:
    feedback_parser = sub.add_parser(
        "learning-feedback",
        help="derive feedback from delivered memory and receipt-bound run evidence",
    )
    feedback_parser.add_argument("--run-dir", type=Path, required=True)
    feedback_parser.add_argument("--plan", type=Path, required=True)
    feedback_parser.add_argument("--ledger", type=Path, required=True)

    peer_parser = sub.add_parser(
        "learning-peer-insights",
        help="seal a receipt-bound supplement for one unstarted dependent assignment",
    )
    peer_parser.add_argument("--run-dir", type=Path, required=True)
    peer_parser.add_argument("--plan", type=Path, required=True)
    peer_parser.add_argument("--target-assignment-id", required=True)
    peer_parser.add_argument("--evaluated-at", required=True)

    console_parser = sub.add_parser(
        "learning-console-annotations",
        help="annotate fresh console evidence with exact active known-console records",
    )
    console_parser.add_argument("--run-dir", type=Path, required=True)
    console_parser.add_argument("--plan", type=Path, required=True)
    console_parser.add_argument("--observations", type=Path, required=True)
    console_parser.add_argument("--evaluated-at", required=True)

    memory_enable_parser = sub.add_parser(
        "memory-enable",
        help="seal project-scoped v3 learning configuration and initialize its catalog",
    )
    memory_enable_parser.add_argument("--workspace-root", type=Path, required=True)
    memory_enable_parser.add_argument(
        "--mode",
        choices=("off", "read-only", "read-write"),
        default="read-write",
    )
    memory_enable_parser.add_argument("--namespace-id", required=True)
    memory_enable_parser.add_argument("--application", required=True)
    memory_enable_parser.add_argument(
        "--environment-class",
        required=True,
        choices=("local", "development", "test", "staging", "production"),
    )
    memory_enable_parser.add_argument("--tenant")
    memory_enable_parser.add_argument("--workflow-reuse", action="store_true", help="opt in to guarded workflow reference compilation")

    memory_doctor_parser = sub.add_parser(
        "memory-doctor",
        help="report actionable project and optional run learning-memory health",
    )
    memory_doctor_parser.add_argument("--workspace-root", type=Path, required=True)
    memory_doctor_parser.add_argument("--run-id")

    memory_review_parser = sub.add_parser(
        "memory-review",
        help="apply exact approved held candidates for one finalized run",
    )
    memory_review_parser.add_argument("--run-dir", type=Path, required=True)
    memory_review_parser.add_argument("--approval-file", type=Path, required=True)

    memory_init_parser = sub.add_parser(
        "memory-init", help="initialize an explicitly scoped cross-run memory catalog"
    )
    memory_init_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_init_parser.add_argument("--namespace-id", required=True)
    memory_init_parser.add_argument("--application", required=True)
    memory_init_parser.add_argument(
        "--environment-class",
        required=True,
        choices=("local", "development", "test", "staging", "production"),
    )
    memory_init_parser.add_argument("--tenant")

    memory_query_parser = sub.add_parser(
        "memory-query", help="seal a bounded query for relevant cross-run QA memory"
    )
    memory_query_source = memory_query_parser.add_mutually_exclusive_group(required=True)
    memory_query_source.add_argument("--intake", type=Path)
    memory_query_source.add_argument("--plan", type=Path)
    memory_query_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_query_parser.add_argument("--namespace-id", required=True)
    memory_query_parser.add_argument("--phase", choices=("mapper", "plan"))
    memory_query_parser.add_argument("--as-of", required=True)
    memory_query_parser.add_argument(
        "--selector", action="append", default=[], metavar="KEY=VALUE"
    )
    memory_query_parser.add_argument("--per-kind-limit", type=int, default=10)
    memory_query_parser.add_argument("--total-limit", type=int, default=40)
    memory_query_parser.add_argument("--max-bytes", type=int, default=65536)
    memory_query_parser.add_argument("--out", type=Path, required=True)

    memory_retrieve_parser = sub.add_parser(
        "memory-retrieve", help="retrieve a deterministic catalog snapshot"
    )
    memory_retrieve_parser.add_argument("--query", type=Path, required=True)
    memory_retrieve_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_retrieve_parser.add_argument("--out", type=Path, required=True)

    memory_bind_parser = sub.add_parser(
        "memory-bind", help="bind retrieved memory to the exact plan, cases, and roles"
    )
    memory_bind_parser.add_argument("--plan", type=Path, required=True)
    memory_bind_parser.add_argument("--results", type=Path, required=True)
    memory_bind_parser.add_argument("--out", type=Path, required=True)

    memory_candidates_parser = sub.add_parser(
        "memory-candidates", help="derive promotable memory from a canonical finalized run"
    )
    memory_candidates_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_candidates_parser.add_argument("--namespace-id", required=True)
    _add_finalization_authority_arguments(memory_candidates_parser)
    memory_candidates_parser.add_argument("--report", type=Path, required=True)
    memory_candidates_parser.add_argument("--observations-dir", type=Path)
    memory_candidates_parser.add_argument("--evaluated-at", required=True)
    memory_candidates_parser.add_argument("--out", type=Path, required=True)

    memory_promote_parser = sub.add_parser(
        "memory-promote", help="atomically promote eligible and explicitly approved memory"
    )
    memory_promote_parser.add_argument("--candidates", type=Path, required=True)
    memory_promote_parser.add_argument("--memory-dir", type=Path, required=True)
    _add_finalization_authority_arguments(memory_promote_parser)
    memory_promote_parser.add_argument("--report", type=Path, required=True)
    memory_promote_parser.add_argument("--observations-dir", type=Path)
    memory_promote_parser.add_argument("--approve", action="append", default=[])
    memory_promote_parser.add_argument(
        "--approval-file",
        type=Path,
        help="JSON mapping of exact candidate IDs to structured approval metadata",
    )
    memory_promote_parser.add_argument("--expected-catalog-digest")
    memory_promote_parser.add_argument("--evaluated-at", required=True)
    memory_promote_parser.add_argument("--out", type=Path, required=True)

    memory_inspect_parser = sub.add_parser(
        "memory-inspect", help="inspect a catalog or one exact memory record"
    )
    memory_inspect_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_inspect_parser.add_argument("--namespace-id", required=True)
    memory_inspect_parser.add_argument("--memory-id")
    memory_inspect_parser.add_argument("--out", type=Path)

    memory_forget_parser = sub.add_parser(
        "memory-forget", help="revoke one exact memory revision and leave a tombstone"
    )
    memory_forget_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_forget_parser.add_argument("--namespace-id", required=True)
    memory_forget_parser.add_argument("--memory-id", required=True)
    memory_forget_parser.add_argument("--expected-digest", required=True)
    memory_forget_parser.add_argument("--expected-catalog-digest")
    memory_forget_parser.add_argument("--out", type=Path, required=True)

    memory_prune_parser = sub.add_parser(
        "memory-prune", help="remove expired memory objects without touching run artifacts"
    )
    memory_prune_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_prune_parser.add_argument("--namespace-id", required=True)
    memory_prune_parser.add_argument("--as-of", required=True)
    memory_prune_parser.add_argument("--expected-catalog-digest")
    memory_prune_parser.add_argument("--out", type=Path, required=True)


def _add_ledger_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--handoffs-dir", type=Path, required=True)
    parser.add_argument("--triage", type=Path)


def _add_finalization_authority_arguments(parser: argparse.ArgumentParser) -> None:
    """Add every canonical input needed to reproduce a final report exactly."""

    _add_ledger_arguments(parser)
    parser.add_argument("--manifest", type=Path, required=True)
    _add_action_authority_arguments(parser)
    for option in (
        "tracker-scan",
        "results",
        "remediation-plan",
        "fix-handoffs-dir",
        "commit-results",
        "pr-manifest",
        "pr-results",
        "retest-handoffs-dir",
        "artifacts-root",
        "resolution-results",
        "decision-queue",
        "decision-results",
        "orchestration-summary",
        "runtime-observations",
        "observation-triage",
    ):
        parser.add_argument(f"--{option}", type=Path)


def _add_remediation_arguments(
    parser: argparse.ArgumentParser,
    *,
    fixes_required: bool = True,
    commits_required: bool = True,
) -> None:
    _add_ledger_arguments(parser)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--tracker-scan", type=Path)
    _add_action_authority_arguments(parser)
    parser.add_argument("--ticket-results", type=Path)
    parser.add_argument("--remediation-plan", type=Path, required=True)
    parser.add_argument("--fix-handoffs-dir", type=Path, required=fixes_required)
    parser.add_argument("--commit-results", type=Path, required=commits_required)
    parser.add_argument("--retest-handoffs-dir", type=Path)
    parser.add_argument("--artifacts-root", type=Path)


def _add_action_authority_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--action-review", type=Path)
    parser.add_argument("--action-selection", type=Path)
