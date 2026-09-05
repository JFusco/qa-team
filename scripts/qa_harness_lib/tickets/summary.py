"""Ticket publication result recording and Lead handoff summary."""
from __future__ import annotations

from typing import Any

from ..core import (
    EXIT_TICKET_CONFLICT,
    HarnessError,
    SCHEMA_VERSION,
    TICKET_RESULT_VALUES,
    canonical_json,
    document_digest,
    expect_bool,
    expect_enum,
    expect_keys,
    expect_list,
    expect_object,
    expect_string,
    fail,
    seal_artifact,
    tracking_key,
)
from ..execution.ledger import validate_ledger
from .manifest import validate_manifest
from .tracking import validate_ticket_results

__all__ = ["record_ticket_result", "summarize_ticket_handoff"]

def record_ticket_result(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
    results: dict[str, Any] | None,
    record: dict[str, Any],
) -> tuple[dict[str, Any], str]:
    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(manifest, plan, ledger, scan, "manifest:$")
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
    )
    existing = next((item for item in current["results"] if item["tracking_key"] == record["tracking_key"]), None)
    if existing is not None:
        if canonical_json(existing) != canonical_json(record):
            raise HarnessError(
                EXIT_TICKET_CONFLICT,
                "TICKET_RESULT_CONFLICT",
                "tracking key already has a different result",
                details={"tracking_key": record["tracking_key"], "existing": existing, "received": record},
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
    )
    return current, "created"


def summarize_ticket_handoff(
    manifest: dict[str, Any],
    result_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    dispositions = {status: 0 for status in sorted(TICKET_RESULT_VALUES | {"pending"})}
    findings: list[dict[str, Any]] = []
    for entry in manifest["entries"]:
        result = result_map.get(entry["tracking_key"])
        disposition = result["status"] if result else {
            "draft": "drafted",
            "hold": "held",
            "suppress": "suppressed",
        }.get(entry["operation"], "pending")
        dispositions[disposition] += 1
        item = {
            "finding_key": entry["finding_key"],
            "tracking_key": entry["tracking_key"],
            "title": entry["title"],
            "severity": entry["severity"],
            "operation": entry["operation"],
            "disposition": disposition,
            "reason_codes": entry["reason_codes"],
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
        if disposition == "drafted":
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
        findings.append(item)

    mode = manifest["mode"]
    target = manifest["target"]
    if target and target["provider"] == "github":
        target_label = f"GitHub {target['owner']}/{target['repo']}"
    elif target:
        target_label = (
            f"Azure Boards {target['organization']}/{target['project']} "
            f"({target['work_item_type']})"
        )
    else:
        target_label = None

    if not findings:
        status = "no-findings"
        next_action = {
            "kind": "none",
            "required": False,
            "instruction": "No validated finding requires a bug ticket.",
        }
    elif mode == "draft":
        if dispositions["held"] or dispositions["pending"]:
            status = "drafts-incomplete"
            next_action = {
                "kind": "resolve-draft-blockers",
                "required": True,
                "instruction": (
                    "No external tickets were created, and no filing authorization is requested. "
                    "Resolve every held or pending finding using its reason codes, regenerate the "
                    "ticket previews, and review them before authorizing any write."
                ),
            }
        elif dispositions["drafted"] and target_label:
            status = "drafts-ready"
            draft_count = dispositions["drafted"]
            instruction = (
                f"No external tickets were created. Review the exact provider-specific previews. "
                f"If they are correct, reply: \"Create these {draft_count} "
                f"{'ticket' if draft_count == 1 else 'tickets'} in {target_label}.\""
            )
            next_action = {
                "kind": "authorize-auto-publishing",
                "required": True,
                "instruction": instruction,
            }
        elif dispositions["drafted"]:
            status = "target-required"
            next_action = {
                "kind": "select-ticket-target",
                "required": True,
                "instruction": (
                    "No external tickets were created. Choose exactly one GitHub owner/repo or Azure "
                    "organization/project for Bug work items. QA will then regenerate an exact "
                    "provider-specific preview before requesting separate filing authorization."
                ),
            }
        else:
            status = "no-tickets-needed"
            next_action = {
                "kind": "none",
                "required": False,
                "instruction": "No remaining finding requires a new bug ticket.",
            }
    elif mode == "off":
        status = "ticketing-off"
        next_action = {
            "kind": "choose-ticket-policy",
            "required": False,
            "instruction": (
                "Ticketing was off, so no drafts or external tickets were created. Start a draft "
                "or explicitly authorized auto-ticketing step with one exact tracker target if tickets are wanted."
            ),
        }
    elif any(dispositions[state] for state in ("pending", "held", "failed", "partial")):
        status = "publishing-incomplete"
        next_action = {
            "kind": "resolve-publishing-blockers",
            "required": True,
            "instruction": (
                "Ticket publishing is incomplete. Resolve each pending, held, failed, or partial "
                "finding using its reason codes before retrying or closing the run."
            ),
        }
    elif dispositions["created"] or dispositions["reused"]:
        status = "published"
        next_action = {
            "kind": "track-and-retest",
            "required": False,
            "instruction": (
                "Ticket publishing is complete. Track the linked issues and run a focused retest "
                "after fixes are available."
            ),
        }
    else:
        status = "no-tickets-needed"
        next_action = {
            "kind": "none",
            "required": False,
            "instruction": "No remaining finding requires a new bug ticket.",
        }

    return {
        "mode": mode,
        "target": target,
        "status": status,
        "by_disposition": dispositions,
        "findings": findings,
        "next_action": next_action,
    }
