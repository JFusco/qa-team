"""Command-line parsing and orchestration for the QA harness."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from ..cms.catalog import CMS_CATALOG_PATH
from ..core import (
    JsonArgumentParser,
    PR_STATUS_VALUES,
    SOURCE_PROVIDERS,
    TICKET_RESULT_VALUES,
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
    "intake", "plan", "handoff", "triage", "tracker-scan", "ticket-results",
    "fix-handoff", "commit-results", "pr-results", "retest-handoff",
    "decision-results", "resolution-results", *MEMORY_ARTIFACT_KINDS,
)
VALIDATION_KINDS = (
    "intake", "plan", "capture-index", "handoff", "triage", "tracker-scan",
    "ledger", "ticket-manifest", "ticket-results", "remediation-plan",
    "fix-handoff", "pr-manifest", "commit-results", "pr-results",
    "retest-handoff", "decision-results", "resolution-results",
    "orchestration-state", "orchestration-summary", "runtime-observations",
    "observation-triage", "screenshot-outcomes", "developer-action-review",
    "action-selection",
    *MEMORY_ARTIFACT_KINDS,
)


def add_common_input(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--input", type=Path, required=True)


def build_parser() -> argparse.ArgumentParser:
    parser = JsonArgumentParser(description=__doc__)
    sub = parser.add_subparsers(
        dest="command", required=True, parser_class=JsonArgumentParser
    )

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

    packets_parser = sub.add_parser(
        "agent-packets", help="generate minimal deterministic physical-agent packets"
    )
    packets_parser.add_argument("--plan", type=Path, required=True)
    packets_parser.add_argument("--memory-selection", type=Path)
    packets_parser.add_argument("--run-dir", type=Path, required=True)

    mapper_parser = sub.add_parser(
        "mapper-packet",
        help="generate a minimal mapper packet after its intake questions are resolved",
    )
    mapper_parser.add_argument("--intake", type=Path, required=True)
    mapper_parser.add_argument("--previous-intake", type=Path)
    mapper_parser.add_argument("--memory-results", type=Path)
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
    manifest_parser.add_argument("--screenshot-outcomes", type=Path)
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
    finalize_parser.add_argument("--out", type=Path, required=True)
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
    alias_parser = sub.add_parser(
        "browser-alias-bind",
        help="bind one executor-local CUA browser alias to a stable browser identity",
    )
    alias_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(alias_parser)
    for command, help_text in (
        ("browser-call-start", "seal and persist one before-sidecar before browser execution"),
        ("browser-call-complete", "seal and persist one result immediately after browser execution"),
    ):
        call_parser = sub.add_parser(command, help=help_text)
        call_parser.add_argument("--run-dir", type=Path, required=True)
        add_common_input(call_parser)
    fallback_parser = sub.add_parser(
        "browser-lead-fallback",
        help="seal an ineligible specialist readiness interruption and open fenced Lead readiness",
    )
    fallback_parser.add_argument("--run-dir", type=Path, required=True)
    add_common_input(fallback_parser)
    escalation_parser = sub.add_parser(
        "model-capability-escalate",
        help="record a delegated Luna rejection and authorized Terra retry before browser ownership",
    )
    escalation_parser.add_argument("--plan", type=Path, required=True)
    escalation_parser.add_argument("--run-dir", type=Path, required=True)
    escalation_parser.add_argument("--input", type=Path, required=True)
    escalation_parser.add_argument("--out", type=Path, required=True)
    status_parser = sub.add_parser(
        "run-status", help="reduce current browser state to one deterministic next action"
    )
    add_common_input(status_parser)
    status_parser.add_argument("--out", type=Path)
    screenshot_outcomes_parser = sub.add_parser(
        "screenshot-outcomes",
        help="seal exact per-finding screenshot outcomes",
    )
    add_common_input(screenshot_outcomes_parser)
    screenshot_outcomes_parser.add_argument("--run-id", required=True)
    screenshot_outcomes_parser.add_argument("--out", type=Path, required=True)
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
        "action-selection", help="bind one QA ACTION reply to current run authority"
    )
    _add_ledger_arguments(selection_parser)
    selection_parser.add_argument("--manifest", type=Path, required=True)
    selection_parser.add_argument("--tracker-scan", type=Path)
    selection_parser.add_argument("--review", type=Path, required=True)
    reply_group = selection_parser.add_mutually_exclusive_group(required=True)
    reply_group.add_argument("--reply")
    reply_group.add_argument("--reply-file", type=Path)
    selection_parser.add_argument("--out", type=Path, required=True)

    ticket_action_parser = sub.add_parser(
        "ticket-action", help="seal one selected FILE or FIX before provider work"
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


def _add_memory_parsers(sub: Any) -> None:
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
    memory_query_parser.add_argument("--intake", type=Path, required=True)
    memory_query_parser.add_argument("--memory-dir", type=Path, required=True)
    memory_query_parser.add_argument("--namespace-id", required=True)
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
    memory_prune_parser.add_argument("--as-of")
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
        "memory-selection",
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
    parser.add_argument("--ticket-results", type=Path, required=True)
    parser.add_argument("--remediation-plan", type=Path, required=True)
    parser.add_argument("--fix-handoffs-dir", type=Path, required=fixes_required)
    parser.add_argument("--commit-results", type=Path, required=commits_required)
    parser.add_argument("--retest-handoffs-dir", type=Path)
    parser.add_argument("--artifacts-root", type=Path)


def _add_action_authority_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--action-review", type=Path)
    parser.add_argument("--action-selection", type=Path)
