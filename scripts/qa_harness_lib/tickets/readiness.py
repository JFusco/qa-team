"""Provider-independent draft readiness; delivery never controls QA results."""
from __future__ import annotations

from typing import Any

from ..core import required_provider_fields
from .action_review import build_developer_action_review
from .rendering import render_ticket_body

__all__ = ["build_finding_readiness"]


def build_finding_readiness(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None = None,
    *,
    results: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Project canonical findings into ready/needs-info/not-applicable rows.

    A ready draft is complete content, not authorization to publish. Provider
    dedupe and delivery remain the selected issue-creation skill's responsibility.
    Supplied delivery results must already have passed their authority validation.
    """
    review = build_developer_action_review(plan, ledger, manifest, scan)
    findings = {row["finding_key"]: row for row in ledger["findings"]}
    entries = {row["finding_key"]: row for row in manifest["entries"]}
    delivered = {row["tracking_key"]: row for row in (results or {}).get("results", [])}
    searches = {row["tracking_key"]: row for row in (scan or {}).get("searches", [])}
    rows = []
    for item in review["items"]:
        finding = findings[item["finding_key"]]
        entry = entries[item["finding_key"]]
        target = manifest.get("target")
        ticketing_requested = manifest["mode"] != "off"
        defect_applicable = item["classification"] not in {"expected-not-defect", "duplicate-symptom"}
        applicable = ticketing_requested and defect_applicable
        # Search, write limits, and ticket mode concern delivery, not draft quality.
        content_reasons = [reason for reason in entry["reason_codes"] if reason not in {
            "TICKETING_OFF", "G008_TARGET_UNRESOLVED", "G009_TRACKER_SEARCH_MISSING",
            "G016_NEW_TICKET_LIMIT_REACHED",
        }]
        if applicable and item["classification"] != "validated-defect":
            content_reasons.append("FINDING_NOT_VALIDATED")
        if applicable and target is not None:
            search = searches.get(item["tracking_key"], {})
            if entry.get("requested_labels") and search.get("metadata_validation") != "passed":
                content_reasons.append("G015_METADATA_VALIDATION_FAILED")
            if required_provider_fields(target) and (scan or {}).get("provider_field_validation", {}).get("status") != "passed":
                content_reasons.append("G022_PROVIDER_FIELD_VALIDATION_FAILED")
        if not applicable:
            content_reasons = ["TICKETING_NOT_REQUESTED" if not ticketing_requested else "FINDING_NOT_APPLICABLE"]
        missing = sorted(set(content_reasons + (["TICKET_DESTINATION_REQUIRED"] if applicable and target is None else [])))
        readiness = "not-applicable" if not applicable else "needs-info" if missing else "ready"
        provider = (target or {}).get("provider", "unresolved")
        draft = None
        if applicable:
            body = entry.get("body_markdown")
            if body is None:
                body = render_ticket_body(plan, finding, entry["tracking_key"], "github")
            draft = {
                "destination": target,
                "provider": provider,
                "skill": {"github": "github-issue-creator", "jira": "jira-ticket-creator"}.get(provider),
                "title": entry["title"],
                "format": "markdown",
                "body": body,
                "fields": entry.get("jira_fields"),
                **({"jira_attachments": entry["jira_attachments"]} if entry.get("jira_attachments") else {}),
                **({"github_attachments": entry["github_attachments"]} if entry.get("github_attachments") else {}),
                "metadata": {
                    "labels": entry.get("requested_labels", []),
                    "issue_type": (target or {}).get("issue_type_name"),
                },
            }
        result = delivered.get(item["tracking_key"])
        provider_status = (result or {}).get("status")
        delivery = {"status": provider_status if provider_status in {"created", "reused"} else "failed" if provider_status in {"partial", "failed"} else "not-created"}
        if provider_status is not None:
            delivery["provider_status"] = provider_status
        selected_images = entry.get("github_attachments", []) + entry.get("jira_attachments", [])
        if selected_images:
            delivery["requested_screenshots"] = [
                {key: image[key] for key in ("evidence_id", "filename", "caption", "sha256")}
                for image in selected_images
            ]
        if result:
            delivery.update({key: result[key] for key in ("url", "external_id", "jira_issue_id", "message", "jira_attachment_receipts", "github_attachment_receipts") if key in result})
        source = review.get("source_repository")
        fix_readiness = (
            "not-applicable" if not defect_applicable
            else "ready" if item["fix_readiness"] == "ready"
            else "needs-info"
        )
        rows.append({
            "finding_key": item["finding_key"],
            "tracking_key": item["tracking_key"],
            "title": item["title"],
            "ticket_readiness": readiness,
            "fix_readiness": fix_readiness,
            "reason_codes": missing,
            "ticket_draft": draft,
            "fix_source_repository": source,
            "delivery": delivery,
        })
    return rows
