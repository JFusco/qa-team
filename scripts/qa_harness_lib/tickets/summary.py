"""Ticket publication result recording and Lead handoff summary."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    EXIT_TICKET_CONFLICT,
    HarnessError,
    SCHEMA_VERSION,
    TICKET_RESULT_VALUES,
    canonical_json,
    document_digest,
)
from ..execution.ledger import validate_ledger
from .action_review import (
    ACTION_REVIEW_SCHEMA_VERSION,
    ACTION_SELECTION_INPUT_SCHEMA_VERSION,
    ACTION_SELECTION_SCHEMA_VERSION,
    build_developer_action_review,
    selected_action_for_tracking,
    validate_action_authority,
    validate_action_review,
    validate_action_selection,
    validate_selected_ticket_results,
    validate_ticket_action_authorization,
)
from .manifest import validate_manifest
from .screenshots import manifest_screenshot_outcomes
from .tracking import validate_ticket_results

__all__ = [
    "ACTION_REVIEW_SCHEMA_VERSION",
    "ACTION_SELECTION_SCHEMA_VERSION",
    "build_developer_action_review",
    "selected_action_for_tracking",
    "record_ticket_result",
    "summarize_ticket_completion",
    "summarize_ticket_handoff",
    "validate_action_review",
    "validate_action_authority",
    "validate_action_selection",
    "validate_selected_ticket_results",
    "validate_ticket_action_authorization",
]


def record_ticket_result(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
    results: dict[str, Any] | None,
    record: dict[str, Any],
    *,
    authorized_actions: Mapping[str, str] | None = None,
    authorized_ticket_action_digests: Mapping[str, str] | None = None,
) -> tuple[dict[str, Any], str]:
    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(
        manifest,
        plan,
        ledger,
        scan,
        "manifest:$",
        screenshot_outcomes=manifest_screenshot_outcomes(manifest),
    )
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
        authorized_ticket_action_digests=authorized_ticket_action_digests,
    )
    current = results or {
        "schema_version": SCHEMA_VERSION,
        "kind": "ticket-results",
        "run_id": manifest["run_id"],
        "manifest_digest": document_digest(manifest),
        "results": [],
    }
    validate_ticket_results(
        current,
        manifest["run_id"],
        expected_manifest_digest=document_digest(manifest),
        manifest=manifest,
        conflict=True,
        authorized_actions=authorized_actions,
        authorized_ticket_action_digests=authorized_ticket_action_digests,
    )
    existing = next(
        (
            item
            for item in current["results"]
            if item["tracking_key"] == record["tracking_key"]
        ),
        None,
    )
    if existing is not None:
        if canonical_json(existing) != canonical_json(record):
            raise HarnessError(
                EXIT_TICKET_CONFLICT,
                "TICKET_RESULT_CONFLICT",
                "tracking key already has a different result",
                details={
                    "tracking_key": record["tracking_key"],
                    "existing": existing,
                    "received": record,
                },
            )
        return current, "unchanged"
    current["results"].append(record)
    current["results"].sort(key=lambda item: item["tracking_key"])
    validate_ticket_results(
        current,
        manifest["run_id"],
        expected_manifest_digest=document_digest(manifest),
        manifest=manifest,
        conflict=True,
        authorized_actions=authorized_actions,
        authorized_ticket_action_digests=authorized_ticket_action_digests,
    )
    return current, "created"


def _result_screenshot(
    entry: dict[str, Any], result: dict[str, Any] | None
) -> dict[str, Any]:
    screenshot = dict(entry["screenshot"])
    screenshot_results = [
        attachment
        for attachment in (result or {}).get("attachments", [])
        if attachment["evidence_id"] in screenshot["evidence_ids"]
    ]
    failed = [item for item in screenshot_results if item["status"] != "attached"]
    if failed:
        return {
            **screenshot,
            "status": (
                "upload-unsupported"
                if all(item["status"] == "unavailable" for item in failed)
                else "upload-failed"
            ),
            "reason": "; ".join(item["reason"] for item in failed),
        }
    if screenshot_results and all(
        item["status"] == "attached" and item["verified"]
        for item in screenshot_results
    ):
        return {
            **screenshot,
            "status": "inline-and-attached",
            "reason": "Provider attachment upload and digest verification succeeded.",
        }
    return screenshot


def summarize_ticket_completion(
    manifest: dict[str, Any],
    result_map: dict[str, dict[str, Any]],
    selected_actions: Mapping[str, str] | None = None,
) -> tuple[dict[str, int], list[str]]:
    """Return deterministic ticket counts and only selected incomplete work."""

    counts = {status: 0 for status in sorted(TICKET_RESULT_VALUES)}
    incomplete: list[str] = []
    for entry in manifest["entries"]:
        key = entry["tracking_key"]
        operation = entry["operation"]
        result = result_map.get(key)
        action = (selected_actions or {}).get(key)
        selected = selected_actions is None or action in {"FILE", "FIX"}
        expected = {
            "create": {"created"},
            "reuse": {"reused"},
            "draft": {"created", "reused"} if action in {"FILE", "FIX"} else set(),
        }.get(operation, set())
        if selected and expected and result is None:
            incomplete.append(f"{key}: missing ticket result")
        elif selected and expected and (
            result["status"] not in expected or not result["verified"]
        ):
            incomplete.append(f"{key}: ticket result is not successfully verified")
        if result is not None:
            counts[result["status"]] += 1
            if selected and result["status"] in {"failed", "partial"}:
                incomplete.append(f"{key}: {result['status']}")
        if action != "deferred-by-user" and manifest["mode"] in {"auto", "draft"} and operation == "hold":
            reasons = ", ".join(entry["reason_codes"]) or "no rationale"
            incomplete.append(f"{key}: {manifest['mode']} ticket handling held ({reasons})")
    return counts, incomplete


def _summarize_finding(
    manifest: dict[str, Any],
    entry: dict[str, Any],
    result: dict[str, Any] | None,
    disposition: str,
) -> dict[str, Any]:
    item = {
        "finding_key": entry["finding_key"],
        "tracking_key": entry["tracking_key"],
        "title": entry["title"],
        "severity": entry["severity"],
        "operation": entry["operation"],
        "disposition": disposition,
        "reason_codes": entry["reason_codes"],
        "screenshot": _result_screenshot(entry, result),
    }
    if result and result.get("url"):
        item["url"] = result["url"]
        item["external_id"] = result["external_id"]
    if result and result.get("message"):
        item["message"] = result["message"]
    if result and result.get("verified_fields"):
        item["verified_fields"] = sorted(
            field["reference_name"] for field in result["verified_fields"]
        )
        item["field_verification_evidence"] = result["field_verification_evidence"]
    if disposition != "drafted":
        return item
    if entry.get("body_markdown"):
        item["ticket_preview"] = {
            "format": "markdown",
            "body": entry["body_markdown"],
            "provider": (manifest["target"] or {}).get("provider", "unresolved"),
            "exact_for_filing": manifest["target"] is not None,
        }
    elif entry.get("body_html"):
        item["ticket_preview"] = {
            "format": "html",
            "body": entry["body_html"],
            "provider": "azure",
            "exact_for_filing": True,
        }
    if entry.get("azure_fields"):
        item["ticket_preview"]["fields"] = entry["azure_fields"]
    return item


def _target_label(target: dict[str, Any] | None) -> str | None:
    if target and target["provider"] == "github":
        return f"GitHub {target['owner']}/{target['repo']}"
    if target:
        return (
            f"Azure Boards {target['organization']}/{target['project']} "
            f"({target['work_item_type']})"
        )
    return None


def _draft_next_action(
    dispositions: dict[str, int], target_label: str | None
) -> tuple[str, dict[str, Any]]:
    if dispositions["held"] or dispositions["pending"]:
        return "drafts-incomplete", {
            "kind": "resolve-draft-blockers",
            "required": True,
            "instruction": (
                "No external tickets were created, and no filing authorization is requested. "
                "Resolve every held or pending finding using its reason codes, regenerate the "
                "ticket previews, and review them before authorizing any write."
            ),
        }
    if dispositions["drafted"] and target_label:
        return "drafts-ready", {
            "kind": "authorize-auto-publishing",
            "required": True,
            "input_schema": ACTION_SELECTION_INPUT_SCHEMA_VERSION,
            "required_fields": ["file", "fix", "kind", "review_id", "schema_version"],
            "instruction": (
                "No external tickets were created. Review the exact provider-specific previews. "
                f"Provide the typed action-selection artifact for {target_label}; free-form "
                "authorization is not accepted."
            ),
        }
    if dispositions["drafted"]:
        return "target-required", {
            "kind": "select-ticket-target",
            "required": True,
            "instruction": (
                "No external tickets were created. Choose exactly one GitHub owner/repo or Azure "
                "organization/project for Bug work items. QA will then regenerate an exact "
                "provider-specific preview before requesting separate filing authorization."
            ),
        }
    return "no-tickets-needed", {
        "kind": "none",
        "required": False,
        "instruction": "No remaining finding requires a new bug ticket.",
    }


def _next_action(
    mode: str,
    findings: list[dict[str, Any]],
    dispositions: dict[str, int],
    target: dict[str, Any] | None,
    action_selection: dict[str, Any] | None,
) -> tuple[str, dict[str, Any]]:
    if not findings:
        return "no-findings", {
            "kind": "none",
            "required": False,
            "instruction": "No validated finding requires a bug ticket.",
        }
    if action_selection is not None and (
        action_selection["file"] or action_selection["fix"]
    ):
        if any(dispositions[state] for state in ("pending", "held", "failed", "partial")):
            return "selected-actions-pending", {
                "kind": "publish-selected-tickets",
                "required": False,
                "instruction": "Create or reuse the selected tickets without requesting another approval.",
            }
        return "published", {
            "kind": "track-and-retest",
            "required": False,
            "instruction": "Selected ticket work is verified and ready for its next lifecycle step.",
        }
    if action_selection is not None and dispositions["deferred-by-user"]:
        return "deferred-by-user", {
            "kind": "none",
            "required": False,
            "instruction": "No actionable findings were selected for filing or remediation.",
        }
    if mode == "draft":
        return _draft_next_action(dispositions, _target_label(target))
    if mode == "off":
        return "ticketing-off", {
            "kind": "choose-ticket-policy",
            "required": False,
            "instruction": (
                "Ticketing was off, so no drafts or external tickets were created. Start a draft "
                "or explicitly authorized auto-ticketing step with one exact tracker target if tickets are wanted."
            ),
        }
    if any(dispositions[state] for state in ("pending", "held", "failed", "partial")):
        return "publishing-incomplete", {
            "kind": "resolve-publishing-blockers",
            "required": True,
            "instruction": (
                "Ticket publishing is incomplete. Resolve each pending, held, failed, or partial "
                "finding using its reason codes before retrying or closing the run."
            ),
        }
    if dispositions["created"] or dispositions["reused"]:
        return "published", {
            "kind": "track-and-retest",
            "required": False,
            "instruction": (
                "Ticket publishing is complete. Track the linked issues and run a focused retest "
                "after fixes are available."
            ),
        }
    return "no-tickets-needed", {
        "kind": "none",
        "required": False,
        "instruction": "No remaining finding requires a new bug ticket.",
    }


def summarize_ticket_handoff(
    manifest: dict[str, Any],
    result_map: dict[str, dict[str, Any]],
    action_review: dict[str, Any] | None = None,
    action_selection: dict[str, Any] | None = None,
) -> dict[str, Any]:
    dispositions = {
        status: 0
        for status in sorted(TICKET_RESULT_VALUES | {"pending", "deferred-by-user"})
    }
    selected_actions = {
        item["tracking_key"]: item["action"]
        for item in (action_selection or {}).get("bindings", [])
    }
    findings: list[dict[str, Any]] = []
    for entry in manifest["entries"]:
        result = result_map.get(entry["tracking_key"])
        selected_action = selected_actions.get(entry["tracking_key"])
        if result is not None:
            disposition = result["status"]
        elif selected_action == "deferred-by-user":
            disposition = "deferred-by-user"
        elif selected_action in {"FILE", "FIX"}:
            disposition = "pending"
        else:
            disposition = {
                "draft": "drafted",
                "hold": "held",
                "suppress": "suppressed",
            }.get(entry["operation"], "pending")
        dispositions[disposition] += 1
        findings.append(_summarize_finding(manifest, entry, result, disposition))
    status, next_action = _next_action(
        manifest["mode"], findings, dispositions, manifest["target"], action_selection
    )
    summary = {
        "mode": manifest["mode"],
        "target": manifest["target"],
        "status": status,
        "by_disposition": dispositions,
        "findings": findings,
        "next_action": next_action,
    }
    if action_review is not None:
        validated_review = validate_action_review(
            action_review, "action-review:$"
        )
        summary["action_review"] = validated_review
        if any(
            item["ticket_readiness"] == "scan-required"
            for item in validated_review["items"]
        ):
            summary["status"] = "preparation-required"
            summary["next_action"] = {
                "kind": "continue-ticket-preparation",
                "required": False,
                "instruction": (
                    "Run the exact-target duplicate scan, rebuild the manifest and action "
                    "board, then continue automatically. Do not ask the user to select an "
                    "unready finding."
                ),
            }
        elif action_selection is None and any(
            item["available_actions"] for item in validated_review["items"]
        ):
            summary["status"] = (
                "drafts-ready" if manifest["mode"] == "draft" else "actions-ready"
            )
            summary["next_action"] = {
                "kind": "select-developer-actions",
                "required": True,
                "instruction": (
                    "Provide a typed action-selection input bound to this review ID."
                ),
                "selection_input_schema": action_review["selection_input_schema"],
                "recommended_selection": action_review["recommended_selection"],
            }
    return summary
