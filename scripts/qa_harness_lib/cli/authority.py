"""Canonical authority loading and retest-path resolution for the CLI."""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

from ..core import EXIT_USAGE, HarnessError, document_digest, expect_object, read_json
from ..execution.ledger import load_handoffs, validate_canonical_ledger
from ..remediation.workflow import validate_remediation_plan
from ..tickets.manifest import validate_manifest
from ..tickets.tracking import validate_ticket_results, validate_tracker_scan, validate_triage

__all__ = ["load_ledger_authority", "load_remediation_authority", "parse_verified_field_arguments"]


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
