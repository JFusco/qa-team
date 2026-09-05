"""Command-line parsing and orchestration for the QA harness."""
from __future__ import annotations

import argparse
from pathlib import Path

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
        choices=(
            "intake",
            "plan",
            "handoff",
            "triage",
            "tracker-scan",
            "ticket-results",
            "fix-handoff",
            "commit-results",
            "pr-results",
            "retest-handoff",
            "decision-results",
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
            "intake",
            "plan",
            "capture-index",
            "handoff",
            "triage",
            "tracker-scan",
            "ledger",
            "ticket-manifest",
            "ticket-results",
            "remediation-plan",
            "fix-handoff",
            "pr-manifest",
            "commit-results",
            "pr-results",
            "retest-handoff",
            "decision-results",
            "resolution-results",
        ),
    )
    add_common_input(validate_parser)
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
    ):
        validate_parser.add_argument(f"--{option}", type=Path)
    validate_parser.add_argument("--run-id")

    packets_parser = sub.add_parser(
        "agent-packets", help="generate minimal deterministic physical-agent packets"
    )
    packets_parser.add_argument("--plan", type=Path, required=True)
    packets_parser.add_argument("--out", type=Path, required=True)

    mapper_parser = sub.add_parser(
        "mapper-packet",
        help="generate a minimal mapper packet after its intake questions are resolved",
    )
    mapper_parser.add_argument("--intake", type=Path, required=True)
    mapper_parser.add_argument("--previous-intake", type=Path)
    mapper_parser.add_argument("--out", type=Path, required=True)

    bind_parser = sub.add_parser(
        "bind-intake", help="bind a validated sealed intake revision into a v8 plan"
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

    record_parser = sub.add_parser(
        "record-ticket", help="atomically record one ticket outcome"
    )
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
    _add_ledger_arguments(remediation_parser)
    remediation_parser.add_argument("--manifest", type=Path, required=True)
    remediation_parser.add_argument("--tracker-scan", type=Path)
    remediation_parser.add_argument("--results", type=Path)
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
    _add_ledger_arguments(finalize_parser)
    finalize_parser.add_argument("--manifest", type=Path, required=True)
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
    ):
        finalize_parser.add_argument(f"--{option}", type=Path)
    finalize_parser.add_argument("--out", type=Path, required=True)
    return parser


def _add_ledger_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--handoffs-dir", type=Path, required=True)
    parser.add_argument("--triage", type=Path)


def _add_remediation_arguments(
    parser: argparse.ArgumentParser,
    *,
    fixes_required: bool = True,
    commits_required: bool = True,
) -> None:
    _add_ledger_arguments(parser)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--tracker-scan", type=Path)
    parser.add_argument("--ticket-results", type=Path, required=True)
    parser.add_argument("--remediation-plan", type=Path, required=True)
    parser.add_argument("--fix-handoffs-dir", type=Path, required=fixes_required)
    parser.add_argument("--commit-results", type=Path, required=commits_required)
    parser.add_argument("--retest-handoffs-dir", type=Path)
    parser.add_argument("--artifacts-root", type=Path)

