"""Canonical per-finding authority emitted immediately before provider work."""
from __future__ import annotations

import subprocess
from typing import Any

from ..core import (
    canonical_json,
    document_digest,
    expect_keys,
    expect_object,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from .action_review import (
    selected_action_for_tracking,
    validate_action_authority,
)

TICKET_ACTION_SCHEMA_VERSION = "browser-qa-ticket-action/v1"

__all__ = [
    "TICKET_ACTION_SCHEMA_VERSION",
    "build_ticket_action",
    "ticket_action_digests_by_tracking",
    "validate_ticket_action",
    "verify_fix_source_base",
]


def verify_fix_source_base(
    plan: dict[str, Any], ticket_action: dict[str, Any]
) -> None:
    """Fail closed unless the sealed FIX base ref still resolves to its SHA."""

    if ticket_action["selected_action"] != "FIX":
        return
    source = plan["contract"]["remediation"].get("source_repository")
    if source is None:
        fail("FIX authorization requires a source repository", "ticket-action:$.source")
    ref = f"refs/heads/{source['base_branch']}^{{commit}}"
    argv = [
        "git", "-C", source["path"], "rev-parse", "--verify", "--end-of-options", ref
    ]
    try:
        completed = subprocess.run(
            argv,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        fail(
            "could not resolve the selected FIX base ref",
            "ticket-action:$.source.base_branch",
            details=str(exc),
        )
    resolved = completed.stdout.strip()
    if completed.returncode != 0 or resolved != source["base_sha"]:
        fail(
            "selected FIX base ref no longer resolves to the sealed base_sha",
            "ticket-action:$.source.base_sha",
            details={
                "base_branch": source["base_branch"],
                "expected": source["base_sha"],
                "resolved": resolved or None,
            },
        )


def _effective_provider_operation(
    manifest: dict[str, Any], entry: dict[str, Any], path: str
) -> str:
    operation = entry["operation"]
    if operation in {"create", "reuse"}:
        return operation
    if operation != "draft":
        fail("held or suppressed ticket items cannot be authorized", path)
    dedupe = entry["dedupe"]
    if manifest.get("target") is None:
        fail("ticket target must be resolved before provider authorization", path)
    if dedupe["search_performed"] is not True:
        fail("tracker scan must complete before provider authorization", path)
    if dedupe["exact_key_match_count"] == dedupe["title_only_match_count"] == 0:
        return "create"
    if (
        dedupe["exact_key_match_count"] == 1
        and dedupe["title_only_match_count"] == 0
        and dedupe.get("matched_url")
        and dedupe.get("matched_external_id")
        and dedupe.get("matched_observed_tracking_key") == entry["tracking_key"]
        and dedupe.get("matched_key_evidence")
    ):
        return "reuse"
    fail("tracker match is unresolved and cannot authorize provider work", path)


def _provider_payload(
    manifest: dict[str, Any], entry: dict[str, Any], operation: str
) -> dict[str, Any]:
    shared = {
        "provider": manifest["target"]["provider"],
        "target": manifest["target"],
        "finding_key": entry["finding_key"],
        "tracking_key": entry["tracking_key"],
        "sequence": entry["sequence"],
        "title": entry["title"],
        **({"creator_skill": "jira-ticket-creator"} if manifest["target"]["provider"] == "jira" else {}),
        **({"jira_attachments": entry["jira_attachments"]} if entry.get("jira_attachments") else {}),
    }
    if operation == "reuse":
        return {
            **shared,
            **({"requested_labels": entry["requested_labels"]} if shared["provider"] == "jira" else {}),
            "external_id": entry["dedupe"]["matched_external_id"],
            "url": entry["dedupe"]["matched_url"],
            "observed_tracking_key": entry["dedupe"]["matched_observed_tracking_key"],
            "key_evidence": entry["dedupe"]["matched_key_evidence"],
        }
    return {
        **shared,
        **({"jira_fields": entry["jira_fields"]} if shared["provider"] == "jira" else {}),
        "body_markdown": entry["body_markdown"],
        "body_html": entry["body_html"],
        "azure_fields": entry["azure_fields"],
        "requested_labels": entry["requested_labels"],
        "requested_tags": entry["requested_tags"],
        "retry_policy": entry["retry_policy"],
    }


def build_ticket_action(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    review: dict[str, Any],
    selection: dict[str, Any],
    tracking_key: str,
    scan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build deterministic current-authority proof before a provider call."""

    validated_review, validated_selection = validate_action_authority(
        review,
        selection,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
        path="ticket-action:$.authority",
    )
    action = selected_action_for_tracking(
        validated_selection, tracking_key, "ticket-action:$.tracking_key"
    )
    if action != "FILE":
        fail(
            "provider work requires an explicit FILE selection",
            "ticket-action:$.selected_action",
            details=tracking_key,
        )
    entry = next(
        (item for item in manifest["entries"] if item["tracking_key"] == tracking_key),
        None,
    )
    if entry is None:
        fail(
            "tracking key is absent from the current manifest",
            "ticket-action:$.tracking_key",
        )
    binding = next(
        item
        for item in validated_selection["bindings"]
        if item["tracking_key"] == tracking_key
    )
    operation = _effective_provider_operation(
        manifest, entry, "ticket-action:$.provider_operation"
    )
    return seal_artifact(
        {
            "schema_version": TICKET_ACTION_SCHEMA_VERSION,
            "kind": "ticket-action",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "ledger_digest": document_digest(ledger),
            "manifest_digest": document_digest(manifest),
            "manifest_entry_digest": document_digest(entry),
            "action_review_digest": document_digest(validated_review),
            "action_selection_digest": document_digest(validated_selection),
            "review_id": validated_review["review_id"],
            "selection_id": validated_selection["selection_id"],
            "action_id": binding["action_id"],
            "finding_key": entry["finding_key"],
            "tracking_key": tracking_key,
            "selected_action": action,
            "provider_operation": operation,
            "provider_payload": _provider_payload(manifest, entry, operation),
        }
    )


def validate_ticket_action(
    value: Any,
    *,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    review: dict[str, Any],
    selection: dict[str, Any],
    tracking_key: str,
    scan: dict[str, Any] | None = None,
    path: str = "ticket-action:$",
) -> dict[str, Any]:
    """Rederive one preflight and reject skipped, stale, or substituted bytes."""

    artifact = expect_object(value, path)
    expect_keys(
        artifact,
        path,
        required={
            "schema_version", "kind", "run_id", "plan_digest", "ledger_digest",
            "manifest_digest", "manifest_entry_digest", "action_review_digest",
            "action_selection_digest", "review_id", "selection_id", "action_id",
            "finding_key", "tracking_key", "selected_action", "provider_operation",
            "provider_payload", "content_digest",
        },
    )
    verify_artifact_seal(artifact, path)
    expected = build_ticket_action(
        plan, ledger, manifest, review, selection, tracking_key, scan
    )
    if canonical_json(artifact) != canonical_json(expected):
        fail(
            "ticket action does not match current per-finding provider authority",
            path,
        )
    return artifact


def ticket_action_digests_by_tracking(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    review: dict[str, Any],
    selection: dict[str, Any],
    scan: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Return the only ticket-action digest valid for each selected key."""

    return {
        binding["tracking_key"]: document_digest(
            build_ticket_action(
                plan,
                ledger,
                manifest,
                review,
                selection,
                binding["tracking_key"],
                scan,
            )
        )
        for binding in selection["bindings"]
        if binding["action"] == "FILE"
    }
