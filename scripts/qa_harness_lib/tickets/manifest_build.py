"""Canonical ticket-manifest construction kept separate from validation."""
from __future__ import annotations

from typing import Any

from ..cms.contract import cms_legacy_finding_identity
from ..core import (
    SCHEMA_VERSION,
    SEVERITY_RANK,
    canonical_text,
    digest,
    document_digest,
    fail,
    finding_key,
    has_secret,
    required_provider_fields,
    seal_artifact,
    tracking_key,
)
from ..execution.ledger import validate_ledger
from .rendering import (
    render_azure_bug_repro_steps_html,
    render_azure_bug_system_info_html,
    render_ticket_body,
    render_ticket_html,
)
from .screenshots import resolve_screenshot_outcome, validate_screenshot_outcome

__all__ = ["build_manifest", "gate_reasons"]


def gate_reasons(
    finding: dict[str, Any],
    plan: dict[str, Any],
    probable_group_members: set[str],
    search: dict[str, Any] | None,
    provider_field_validation: dict[str, Any] | None,
) -> list[str]:
    reasons: list[str] = []
    decision = finding.get("triage")
    if not decision or not decision.get("lead_reviewed") or decision.get("disposition") != "validated":
        reasons.append("G001_LEAD_NOT_VALIDATED")
    if not decision or not decision.get("expected_behavior_confirmed"):
        reasons.append("G002_EXPECTED_BEHAVIOR_UNRESOLVED")
    identity = finding["identity"]
    workflow = next(item for item in plan["workflows"] if item["workflow_id"] == identity["workflow_id"])
    action_step = next(item for item in workflow["steps"] if item["step_id"] == identity["action_id"])
    if action_step["source"]["kind"] == "unknown":
        reasons.append("G021_EXPECTATION_SOURCE_UNKNOWN")
    occurrence = finding["occurrence"]
    if (
        finding["confidence"] not in {"confirmed", "high"}
        or finding["reproduction_mode"] == "unconfirmed"
        or occurrence["observed"] < 1
    ):
        reasons.append("G003_REPRODUCTION_INSUFFICIENT")
    if not any(item["kind"] in {"ui", "screenshot", "video", "console", "network", "accessibility"} for item in finding["evidence"]):
        reasons.append("G004_DIRECT_EVIDENCE_MISSING")
    required = set(plan["contract"]["ticketing"]["required_evidence"])
    if required - set(finding["evidence_dimensions"]):
        reasons.append("G005_REQUIRED_EVIDENCE_MISSING")
    if plan["contract"]["capture"]["screenshots"] == "required" and not any(
        item["kind"] == "screenshot"
        and item["redaction_status"] == "reviewed-safe"
        and item.get("capture")
        for item in finding["evidence"]
    ):
        reasons.append("G023_PLAYWRIGHT_SCREENSHOT_REQUIRED")
    if not finding["sensitivity"]["redaction_reviewed"] or finding["sensitivity"]["secret_pattern_detected"]:
        reasons.append("G006_REDACTION_NOT_REVIEWED")
    target = plan["contract"]["ticketing"].get("target")
    classification = finding["sensitivity"]["classification"]
    private_route = bool(
        target
        and target.get("visibility") == "private"
        and target.get("private_route_authorized") is True
        and bool(target.get("private_route_authorization_source"))
    )
    if classification != "none" and not private_route:
        reasons.append("G007_SENSITIVE_PRIVATE_ROUTE_REQUIRED")
    if classification == "none" and not finding["sensitivity"]["public_safe"]:
        reasons.append("G006_REDACTION_NOT_REVIEWED")
    if not target:
        reasons.append("G008_TARGET_UNRESOLVED")
    if probable_group_members and (not decision or decision.get("duplicate_resolution") in {None, "unresolved", "not-applicable"}):
        reasons.append("G012_DUPLICATE_DECISION_MISSING")
    if not finding["acceptance_criteria"]:
        reasons.append("G013_ACCEPTANCE_CRITERIA_MISSING")
    if finding.get("canonical_conflict"):
        reasons.append("G014_CONFLICT_UNRESOLVED")
    ticket_mode = plan["contract"]["ticketing"]["mode"]
    if ticket_mode == "auto":
        if not search or not search.get("performed"):
            reasons.append("G009_TRACKER_SEARCH_MISSING")
    if search and search.get("performed"):
        metadata_requested = bool(
            plan["contract"]["ticketing"].get("requested_labels")
            or plan["contract"]["ticketing"].get("requested_tags")
        )
        if search["metadata_validation"] == "failed" or (
            metadata_requested and search["metadata_validation"] != "passed"
        ):
            reasons.append("G015_METADATA_VALIDATION_FAILED")
        if required_provider_fields(target) and (
            not provider_field_validation
            or provider_field_validation.get("status") != "passed"
        ):
            reasons.append("G022_PROVIDER_FIELD_VALIDATION_FAILED")
    return sorted(set(reasons))


def _draft_match_gate(
    current_matches: list[dict[str, Any]],
    legacy_matches: list[dict[str, Any]],
    title_only_matches: list[dict[str, Any]],
    open_matches: list[dict[str, Any]],
    closed_matches: list[dict[str, Any]],
) -> str | None:
    if legacy_matches:
        return "G025_LEGACY_CMS_MATCH_REVIEW_REQUIRED"
    if len(current_matches) > 1:
        return "G010_TRACKER_MATCH_AMBIGUOUS"
    if closed_matches:
        return "G011_CLOSED_MATCH_REVIEW_REQUIRED"
    if title_only_matches:
        return "G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED"
    if current_matches and not open_matches:
        return "G019_TRACKER_STATE_UNRESOLVED"
    return None


def _draft_ticket_operation(
    reasons: list[str],
    search: dict[str, Any] | None,
    current_matches: list[dict[str, Any]],
    legacy_matches: list[dict[str, Any]],
    title_only_matches: list[dict[str, Any]],
    open_matches: list[dict[str, Any]],
    closed_matches: list[dict[str, Any]],
) -> tuple[str, list[str], dict[str, Any] | None]:
    matched = None
    if search and search.get("performed"):
        match_gate = _draft_match_gate(
            current_matches,
            legacy_matches,
            title_only_matches,
            open_matches,
            closed_matches,
        )
        if match_gate is not None:
            reasons.append(match_gate)
        if match_gate is None and len(open_matches) == 1 and len(current_matches) == 1:
            matched = open_matches[0]
    blockers = [reason for reason in reasons if reason != "G008_TARGET_UNRESOLVED"]
    return ("hold" if blockers else "draft"), reasons, matched


def _select_ticket_operation(
    disposition: str | None,
    mode: str,
    reasons: list[str],
    search: dict[str, Any] | None,
    current_matches: list[dict[str, Any]],
    legacy_matches: list[dict[str, Any]],
    title_only_matches: list[dict[str, Any]],
    open_matches: list[dict[str, Any]],
    closed_matches: list[dict[str, Any]],
) -> tuple[str, list[str], dict[str, Any] | None]:
    if disposition in {"duplicate", "not-a-defect"} or mode == "off":
        reasons = [] if disposition in {"duplicate", "not-a-defect"} else ["TICKETING_OFF"]
        return "suppress", reasons, None
    if mode == "draft":
        return _draft_ticket_operation(
            reasons, search, current_matches, legacy_matches,
            title_only_matches, open_matches, closed_matches,
        )
    if not reasons:
        if legacy_matches:
            reasons.append("G025_LEGACY_CMS_MATCH_REVIEW_REQUIRED")
            return "hold", reasons, None
        if len(open_matches) == 1 and len(current_matches) == 1:
            return "reuse", reasons, open_matches[0]
        if closed_matches:
            reasons.append("G011_CLOSED_MATCH_REVIEW_REQUIRED")
        elif len(current_matches) > 1:
            reasons.append("G010_TRACKER_MATCH_AMBIGUOUS")
        elif title_only_matches:
            reasons.append("G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED")
        elif current_matches:
            reasons.append("G019_TRACKER_STATE_UNRESOLVED")
        else:
            return "create", reasons, None
        return "hold", reasons, None
    if search and legacy_matches:
        reasons.append("G025_LEGACY_CMS_MATCH_REVIEW_REQUIRED")
    elif search and len(current_matches) > 1:
        reasons.append("G010_TRACKER_MATCH_AMBIGUOUS")
    elif search and closed_matches:
        reasons.append("G011_CLOSED_MATCH_REVIEW_REQUIRED")
    elif search and title_only_matches:
        reasons.append("G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED")
    elif search and current_matches and not open_matches and not closed_matches:
        reasons.append("G019_TRACKER_STATE_UNRESOLVED")
    return "hold", reasons, None


def _search_parts(
    finding: dict[str, Any],
    target: dict[str, Any] | None,
    key: str,
    search: dict[str, Any] | None,
) -> tuple[list[dict[str, Any]], ...]:
    if search is not None and target is not None:
        legacy_finding_key = finding_key(cms_legacy_finding_identity(finding["identity"]))
        expected_legacy_key = (
            tracking_key(target, legacy_finding_key)
            if legacy_finding_key != finding["finding_key"]
            else None
        )
        if search.get("legacy_tracking_key") != expected_legacy_key:
            fail(
                "tracker scan legacy key does not match the CMS finding identity",
                "tracker-scan:$.searches",
                details={"tracking_key": key},
            )
    matches = (search or {}).get("matches", [])
    current = [match for match in matches if match["key_match"]]
    legacy = [match for match in matches if match.get("legacy_key_match")]
    title_only = [
        match
        for match in matches
        if match["title_match"]
        and not match["key_match"]
        and not match.get("legacy_key_match")
    ]
    opened = [match for match in current if match["state"] == "open"]
    closed = [match for match in current if match["state"] in {"closed", "resolved"}]
    return current, legacy, title_only, opened, closed


def _decision_card(reasons: list[str]) -> dict[str, Any] | None:
    if "G023_PLAYWRIGHT_SCREENSHOT_REQUIRED" in reasons:
        return {
            "blocker": "capture-failed",
            "question": "How should QA continue without qualifying Playwright screenshot evidence?",
            "recommended_option": "retry-capture",
            "options": [
                {
                    "option_id": "retry-capture",
                    "label": "Retry capture",
                    "description": "Retry the failed Playwright capture or evidence verification stage.",
                },
                {
                    "option_id": "keep-blocked",
                    "label": "Keep blocked",
                    "description": "Keep the finding unfiled until qualifying evidence is available.",
                },
            ],
        }
    if "G024_REUSE_SCREENSHOT_EVIDENCE_NOT_VERIFIED" not in reasons:
        return None
    return {
        "blocker": "existing-evidence-unverified",
        "question": "How should QA continue when the exact-key ticket lacks verified screenshot evidence?",
        "recommended_option": "retry-evidence-verification",
        "options": [
            {
                "option_id": "retry-evidence-verification",
                "label": "Retry verification",
                "description": "Recheck the existing ticket for qualifying screenshot evidence without mutating it.",
            },
            {
                "option_id": "keep-blocked",
                "label": "Keep blocked",
                "description": "Keep the finding unfiled and leave the existing ticket unchanged.",
            },
        ],
    }


def _attachments(
    finding: dict[str, Any], mode: str, attachment_policy: str
) -> list[dict[str, Any]]:
    if mode == "off" or attachment_policy == "off":
        return []
    return sorted(
        [
            {
                "evidence_id": evidence["evidence_id"],
                "kind": evidence["kind"],
                "path": evidence["path"],
                **(
                    {
                        "checkpoint_id": evidence["capture"]["checkpoint_id"],
                        "capture_index_digest": evidence["capture"]["capture_index_digest"],
                        "sidecar_path": evidence["capture"]["sidecar_path"],
                        "sha256": evidence["capture"]["sha256"],
                    }
                    if evidence["kind"] == "screenshot"
                    else {}
                ),
            }
            for evidence in finding["evidence"]
            if evidence["kind"] in {"screenshot", "video"} and evidence.get("path")
        ],
        key=lambda item: item["evidence_id"],
    )


def _provider_payload(
    plan: dict[str, Any],
    finding: dict[str, Any],
    key: str,
    provider: str,
    mode: str,
    screenshot: dict[str, Any],
) -> tuple[str, str | None, str | None, dict[str, Any] | None]:
    plain_title = canonical_text(finding["title"])
    title = (
        f"[Bug] {plain_title}"
        if provider == "github" and not plain_title.startswith("[Bug] ")
        else plain_title
    )
    body_markdown = (
        render_ticket_body(plan, finding, key, "github", screenshot)
        if provider == "github" or (provider == "unresolved" and mode == "draft")
        else None
    )
    body_html = render_ticket_html(plan, finding, key, screenshot) if provider == "azure" else None
    azure_fields = None
    if provider == "azure" and mode != "off":
        target = plan["contract"]["ticketing"]["target"]
        azure_fields = {"System.Description": body_html}
        if canonical_text(target["work_item_type"]).casefold() == "bug":
            azure_fields.update(
                {
                    "Microsoft.VSTS.TCM.ReproSteps": render_azure_bug_repro_steps_html(finding),
                    "Microsoft.VSTS.TCM.SystemInfo": render_azure_bug_system_info_html(plan, finding),
                }
            )
    if mode == "off":
        body_markdown = None
        body_html = None
    return title, body_markdown, body_html, azure_fields


def _build_manifest_entry(
    plan: dict[str, Any],
    finding: dict[str, Any],
    target: dict[str, Any] | None,
    search: dict[str, Any] | None,
    provider_field_validation: dict[str, Any] | None,
    probable_members: set[str],
    screenshot_override: dict[str, Any] | None,
) -> dict[str, Any]:
    ticketing = plan["contract"]["ticketing"]
    mode = ticketing["mode"]
    screenshot = resolve_screenshot_outcome(plan, finding, screenshot_override)
    validate_screenshot_outcome(screenshot, plan, finding, f"screenshot-outcomes:{finding['finding_key']}")
    key = (
        tracking_key(target, finding["finding_key"])
        if target
        else digest("qa", {"finding_key": finding["finding_key"], "ticket_target": "unresolved"})
    )
    provider = target["provider"] if target else "unresolved"
    title, body_markdown, body_html, azure_fields = _provider_payload(
        plan, finding, key, provider, mode, screenshot
    )
    reasons = gate_reasons(
        finding,
        plan,
        probable_members & {finding["finding_key"]},
        search,
        provider_field_validation,
    )
    if has_secret(
        {
            "title": title,
            "body_markdown": body_markdown,
            "body_html": body_html,
            "finding_source": finding,
            "requested_labels": ticketing.get("requested_labels", []),
            "requested_tags": ticketing.get("requested_tags", []),
            "target": target,
        }
    ):
        reasons.append("G006_REDACTION_NOT_REVIEWED")
    if search and search.get("performed") and canonical_text(search["exact_title"]) != title:
        reasons.append("G018_TRACKER_TITLE_QUERY_MISMATCH")
    current, legacy, title_only, opened, closed = _search_parts(finding, target, key, search)
    metadata_requested = bool(ticketing.get("requested_labels") or ticketing.get("requested_tags"))
    if metadata_requested and len(opened) == 1 and len(current) == 1 and not legacy:
        if opened[0].get("requested_metadata_satisfied") is not True:
            reasons.append("G020_REUSE_METADATA_NOT_VERIFIED")
    if (
        plan["contract"]["capture"]["screenshots"] == "required"
        and len(opened) == 1
        and len(current) == 1
        and not legacy
        and opened[0].get("screenshot_evidence_validation") != "passed"
    ):
        reasons.append("G024_REUSE_SCREENSHOT_EVIDENCE_NOT_VERIFIED")
    operation, reasons, matched = _select_ticket_operation(
        (finding.get("triage") or {}).get("disposition"),
        mode,
        reasons,
        search,
        current,
        legacy,
        title_only,
        opened,
        closed,
    )
    severity = (finding.get("triage") or {}).get("severity", finding["severity_proposals"][0])
    return {
        "finding_key": finding["finding_key"],
        "tracking_key": key,
        "operation": operation,
        "eligible": operation in {"create", "reuse"},
        "reason_codes": sorted(set(reasons)),
        "decision_card": _decision_card(reasons),
        "screenshot": screenshot,
        "severity": severity,
        "title": title,
        "body_markdown": body_markdown,
        "body_html": body_html,
        "azure_fields": azure_fields,
        "attachments": _attachments(
            finding, mode, ticketing.get("attachment_policy", "best-effort")
        ),
        "requested_labels": ticketing.get("requested_labels", []),
        "requested_tags": ticketing.get("requested_tags", []),
        "dedupe": {
            "query": f'"Tracking key: {key}"',
            "search_performed": bool(search and search.get("performed")),
            "exact_key_match_count": len(current) + len(legacy),
            "title_only_match_count": len(title_only),
            "matched_url": matched.get("url") if matched else None,
            "matched_external_id": matched.get("external_id") if matched else None,
            "matched_observed_tracking_key": matched.get("observed_tracking_key") if matched else None,
            "matched_key_evidence": matched.get("key_evidence") if matched else None,
        },
        "retry_policy": {
            "idempotency_key": key,
            "max_write_attempts": ticketing.get("max_write_attempts", 2),
            "retryable_outcomes": ["rate-limit", "transient-failure"],
            "uncertain_outcome": "search-exact-tracking-key-before-retry",
            "open_exact_key": "record-reused-do-not-create",
            "no_exact_key_after_search": "retry-once-with-same-tracking-key",
            "closed_title-only-or-ambiguous": "hold-do-not-retry",
            "partial-or-verification-mismatch": "record-partial-do-not-create-replacement",
        },
    }


def _sequence_entries(entries: list[dict[str, Any]], max_new_tickets: int) -> None:
    created_seen = 0
    for entry in entries:
        dedupe = entry["dedupe"]
        selected_draft_would_create = (
            entry["operation"] == "draft"
            and dedupe["search_performed"]
            and dedupe["exact_key_match_count"] == 0
            and dedupe["title_only_match_count"] == 0
        )
        if entry["operation"] == "create" or selected_draft_would_create:
            created_seen += 1
            if created_seen > max_new_tickets:
                entry["operation"] = "hold"
                entry["eligible"] = False
                entry["reason_codes"] = sorted(
                    set(entry["reason_codes"] + ["G016_NEW_TICKET_LIMIT_REACHED"])
                )
    for index, entry in enumerate(entries, start=1):
        entry["sequence"] = index


def build_manifest(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    scan: dict[str, Any] | None,
    *,
    screenshot_outcomes: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    validate_ledger(ledger, plan, "ledger:$")
    ticketing = plan["contract"]["ticketing"]
    target = ticketing.get("target")
    scan_map = {item["tracking_key"]: item for item in (scan or {}).get("searches", [])}
    probable_members = {
        value
        for group in ledger["probable_duplicate_groups"]
        for value in group["finding_keys"]
    }
    known_findings = {finding["finding_key"] for finding in ledger["findings"]}
    unknown_outcomes = sorted(set(screenshot_outcomes or {}) - known_findings)
    if unknown_outcomes:
        fail(
            "screenshot outcomes reference unknown findings",
            "screenshot-outcomes:$",
            details=unknown_outcomes,
        )
    entries = [
        _build_manifest_entry(
            plan,
            finding,
            target,
            scan_map.get(
                tracking_key(target, finding["finding_key"])
                if target
                else digest("qa", {"finding_key": finding["finding_key"], "ticket_target": "unresolved"})
            ),
            (scan or {}).get("provider_field_validation"),
            probable_members,
            (screenshot_outcomes or {}).get(finding["finding_key"]),
        )
        for finding in ledger["findings"]
    ]
    entries.sort(key=lambda item: (SEVERITY_RANK[item["severity"]], item["tracking_key"]))
    _sequence_entries(entries, ticketing["max_new_tickets"])
    counts = {
        status: sum(1 for item in entries if item["operation"] == status)
        for status in ("create", "reuse", "draft", "hold", "suppress")
    }
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "ticket-manifest",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "ledger_digest": document_digest(ledger),
            "tracker_scan_digest": document_digest(scan) if scan is not None else None,
            "mode": ticketing["mode"],
            "attachment_policy": ticketing.get("attachment_policy", "best-effort"),
            "target": target,
            "entries": entries,
            "counts": counts,
        }
    )
