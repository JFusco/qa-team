"""Ticket gates, rendering, manifests, recording, and summaries."""
from __future__ import annotations

import re
from pathlib import Path, PurePosixPath
from typing import Any, Callable
from urllib.parse import unquote

from ..core import (
    EXIT_TICKET_CONFLICT,
    HarnessError,
    RISK_VALUES,
    SCHEMA_VERSION,
    SEVERITY_RANK,
    TICKET_RESULT_VALUES,
    canonical_json,
    canonical_text,
    digest,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    finding_key,
    has_secret,
    required_provider_fields,
    seal_artifact,
    tracking_key,
    verify_artifact_seal,
)
from ..cms.contract import cms_legacy_finding_identity
from ..execution.ledger import validate_ledger
from .rendering import (
    display_json_value,
    html_list,
    html_text,
    md_bullets,
    md_escape,
    md_numbered,
    render_azure_bug_repro_steps_html,
    render_azure_bug_system_info_html,
    render_ticket_body,
    render_ticket_html,
    ticket_context,
)
from .tracking import validate_ticket_results, validate_tracker_scan

__all__ = [
    "build_manifest",
    "display_json_value",
    "gate_reasons",
    "html_list",
    "html_text",
    "md_bullets",
    "md_escape",
    "md_numbered",
    "render_azure_bug_repro_steps_html",
    "render_azure_bug_system_info_html",
    "render_ticket_body",
    "render_ticket_html",
    "ticket_context",
    "validate_manifest",
]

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
    if plan["contract"]["ticketing"]["mode"] == "auto":
        if not search or not search.get("performed"):
            reasons.append("G009_TRACKER_SEARCH_MISSING")
        else:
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
        blockers = [reason for reason in reasons if reason != "G008_TARGET_UNRESOLVED"]
        return ("hold" if blockers else "draft"), reasons, None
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


def build_manifest(plan: dict[str, Any], ledger: dict[str, Any], scan: dict[str, Any] | None) -> dict[str, Any]:
    validate_ledger(ledger, plan, "ledger:$")
    ticketing = plan["contract"]["ticketing"]
    target = ticketing.get("target")
    scan_map = {item["tracking_key"]: item for item in (scan or {}).get("searches", [])}
    provider_field_validation = (scan or {}).get("provider_field_validation")
    probable_members = {
        finding_key_value
        for group in ledger["probable_duplicate_groups"]
        for finding_key_value in group["finding_keys"]
    }
    entries: list[dict[str, Any]] = []
    for finding in ledger["findings"]:
        key = tracking_key(target, finding["finding_key"]) if target else digest(
            "qa", {"finding_key": finding["finding_key"], "ticket_target": "unresolved"}
        )
        search = scan_map.get(key)
        if search is not None and target is not None:
            legacy_finding_key = finding_key(
                cms_legacy_finding_identity(finding["identity"])
            )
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
        provider = target["provider"] if target else "unresolved"
        plain_title = canonical_text(finding["title"])
        provider_title = f"[Bug] {plain_title}" if provider == "github" and not plain_title.startswith("[Bug] ") else plain_title
        body_markdown = (
            render_ticket_body(plan, finding, key, "github")
            if provider == "github" or (provider == "unresolved" and ticketing["mode"] == "draft")
            else None
        )
        body_html = render_ticket_html(plan, finding, key) if provider == "azure" else None
        reasons = gate_reasons(
            finding,
            plan,
            probable_members & {finding["finding_key"]},
            search,
            provider_field_validation,
        )
        if has_secret(
            {
                "title": provider_title,
                "body_markdown": body_markdown,
                "body_html": body_html,
                "finding_source": finding,
                "requested_labels": ticketing.get("requested_labels", []),
                "requested_tags": ticketing.get("requested_tags", []),
                "target": target,
            }
        ):
            reasons.append("G006_REDACTION_NOT_REVIEWED")
        if search and search.get("performed") and canonical_text(search["exact_title"]) != provider_title:
            reasons.append("G018_TRACKER_TITLE_QUERY_MISMATCH")
        decision = finding.get("triage") or {}
        disposition = decision.get("disposition")
        mode = ticketing["mode"]
        all_matches = (search or {}).get("matches", [])
        current_key_matches = [match for match in all_matches if match["key_match"]]
        legacy_key_matches = [match for match in all_matches if match.get("legacy_key_match")]
        key_matches = current_key_matches + legacy_key_matches
        title_only_matches = [
            match
            for match in all_matches
            if match["title_match"] and not match["key_match"] and not match.get("legacy_key_match")
        ]
        open_matches = [match for match in current_key_matches if match["state"] == "open"]
        closed_matches = [match for match in current_key_matches if match["state"] in {"closed", "resolved"}]
        metadata_requested = bool(ticketing.get("requested_labels") or ticketing.get("requested_tags"))
        if metadata_requested and len(open_matches) == 1 and len(current_key_matches) == 1 and not legacy_key_matches:
            if open_matches[0].get("requested_metadata_satisfied") is not True:
                reasons.append("G020_REUSE_METADATA_NOT_VERIFIED")
        if (
            plan["contract"]["capture"]["screenshots"] == "required"
            and len(open_matches) == 1
            and len(current_key_matches) == 1
            and not legacy_key_matches
            and open_matches[0].get("screenshot_evidence_validation") != "passed"
        ):
            reasons.append("G024_REUSE_SCREENSHOT_EVIDENCE_NOT_VERIFIED")
        operation, reasons, matched = _select_ticket_operation(
            disposition,
            mode,
            reasons,
            search,
            current_key_matches,
            legacy_key_matches,
            title_only_matches,
            open_matches,
            closed_matches,
        )
        matched_url = matched.get("url") if matched else None
        matched_external_id = matched.get("external_id") if matched else None
        matched_observed_tracking_key = matched.get("observed_tracking_key") if matched else None
        matched_key_evidence = matched.get("key_evidence") if matched else None
        severity = decision.get("severity", finding["severity_proposals"][0])
        if mode == "off":
            body_markdown = None
            body_html = None
        azure_fields = None
        if provider == "azure" and mode != "off":
            azure_fields = {"System.Description": body_html}
            if canonical_text(target["work_item_type"]).casefold() == "bug":
                azure_fields.update(
                    {
                        "Microsoft.VSTS.TCM.ReproSteps": render_azure_bug_repro_steps_html(finding),
                        "Microsoft.VSTS.TCM.SystemInfo": render_azure_bug_system_info_html(plan, finding),
                    }
                )
        attachments = []
        if mode != "off" and ticketing.get("attachment_policy", "best-effort") != "off":
            attachments = sorted(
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
        entries.append(
            {
                "finding_key": finding["finding_key"],
                "tracking_key": key,
                "operation": operation,
                "eligible": operation in {"create", "reuse"},
                "reason_codes": sorted(set(reasons)),
                "decision_card": (
                    {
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
                    if "G023_PLAYWRIGHT_SCREENSHOT_REQUIRED" in reasons
                    else (
                        {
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
                        if "G024_REUSE_SCREENSHOT_EVIDENCE_NOT_VERIFIED" in reasons
                        else None
                    )
                ),
                "severity": severity,
                "title": provider_title,
                "body_markdown": body_markdown,
                "body_html": body_html,
                "azure_fields": azure_fields,
                "attachments": attachments,
                "requested_labels": ticketing.get("requested_labels", []),
                "requested_tags": ticketing.get("requested_tags", []),
                "dedupe": {
                    "query": f'"Tracking key: {key}"',
                    "search_performed": bool(search and search.get("performed")),
                    "exact_key_match_count": len(key_matches),
                    "title_only_match_count": len(title_only_matches),
                    "matched_url": matched_url,
                    "matched_external_id": matched_external_id,
                    "matched_observed_tracking_key": matched_observed_tracking_key,
                    "matched_key_evidence": matched_key_evidence,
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
        )
    entries.sort(key=lambda item: (SEVERITY_RANK[item["severity"]], item["tracking_key"]))
    created_seen = 0
    for entry in entries:
        if entry["operation"] != "create":
            continue
        created_seen += 1
        if created_seen > ticketing["max_new_tickets"]:
            entry["operation"] = "hold"
            entry["eligible"] = False
            entry["reason_codes"] = sorted(set(entry["reason_codes"] + ["G016_NEW_TICKET_LIMIT_REACHED"]))
    for index, entry in enumerate(entries, start=1):
        entry["sequence"] = index
    counts = {status: sum(1 for item in entries if item["operation"] == status) for status in ("create", "reuse", "draft", "hold", "suppress")}
    return seal_artifact({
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
    })


def _validate_decision_card(value: Any, path: str) -> None:
    if value is None:
        return
    card = expect_object(value, path)
    expect_keys(card, path, required={"blocker", "question", "recommended_option", "options"})
    expect_enum(
        card["blocker"], path + ".blocker", {"capture-failed", "existing-evidence-unverified"}
    )
    expect_string(card["question"], path + ".question")
    option_ids: set[str] = set()
    for index, raw_option in enumerate(expect_list(card["options"], path + ".options", nonempty=True)):
        option_path = f"{path}.options[{index}]"
        option = expect_object(raw_option, option_path)
        expect_keys(option, option_path, required={"option_id", "label", "description"})
        option_id = expect_stable_id(option["option_id"], option_path + ".option_id")
        if option_id in option_ids:
            fail("duplicate decision-card option", option_path + ".option_id")
        option_ids.add(option_id)
        expect_string(option["label"], option_path + ".label")
        expect_string(option["description"], option_path + ".description")
    recommendation = expect_stable_id(card["recommended_option"], path + ".recommended_option")
    if recommendation not in option_ids:
        fail("recommended decision-card option is unavailable", path + ".recommended_option")
    if any("without-evidence" in option_id or "file" in option_id for option_id in option_ids):
        fail("decision cards must not offer filing without evidence", path + ".options")


def _validate_attachments(value: Any, path: str) -> list[dict[str, Any]]:
    attachments = expect_list(value, path)
    seen: set[str] = set()
    capture_fields = {"checkpoint_id", "capture_index_digest", "sidecar_path", "sha256"}
    for index, raw_attachment in enumerate(attachments):
        item_path = f"{path}[{index}]"
        attachment = expect_object(raw_attachment, item_path)
        expect_keys(
            attachment,
            item_path,
            required={"evidence_id", "kind", "path"},
            optional=capture_fields,
        )
        evidence_id = expect_stable_id(attachment["evidence_id"], item_path + ".evidence_id")
        if evidence_id in seen:
            fail("duplicate attachment evidence", item_path + ".evidence_id")
        seen.add(evidence_id)
        kind = expect_enum(attachment["kind"], item_path + ".kind", {"screenshot", "video"})
        evidence_path = expect_string(attachment["path"], item_path + ".path")
        parsed = PurePosixPath(evidence_path)
        if parsed.is_absolute() or ".." in parsed.parts:
            fail("attachment path must stay inside the run directory", item_path + ".path")
        if kind == "video":
            if capture_fields & set(attachment):
                fail("video attachments must not claim Playwright screenshot metadata", item_path)
            continue
        missing = sorted(capture_fields - set(attachment))
        if missing:
            fail("screenshot attachments require Playwright integrity metadata", item_path, details=missing)
        expect_stable_id(attachment["checkpoint_id"], item_path + ".checkpoint_id")
        expect_digest(attachment["capture_index_digest"], item_path + ".capture_index_digest")
        expect_digest(attachment["sha256"], item_path + ".sha256")
        sidecar_path = expect_string(attachment["sidecar_path"], item_path + ".sidecar_path")
        if sidecar_path != f"{evidence_path}.json":
            fail("screenshot attachment sidecar path must equal image path plus .json", item_path + ".sidecar_path")
    return attachments


def _validate_provider_body(
    entry: dict[str, Any], manifest: dict[str, Any], provider: str, path: str
) -> str:
    if manifest["mode"] == "off":
        if entry["body_markdown"] is not None or entry["body_html"] is not None or entry["azure_fields"] is not None:
            fail("ticketing off must not retain a provider-formatted body", path)
        return ""
    if provider in {"github", "unresolved"}:
        if provider == "unresolved" and manifest["mode"] != "draft":
            if entry["body_markdown"] is not None or entry["body_html"] is not None or entry["azure_fields"] is not None:
                fail("unresolved non-draft target must not contain provider body", path)
            return ""
        body = expect_string(entry["body_markdown"], path + ".body_markdown")
        if entry["body_html"] is not None:
            fail(("GitHub manifest entry" if provider == "github" else "unresolved draft") + " must not contain body_html", path + ".body_html")
        if entry["azure_fields"] is not None:
            fail(("GitHub manifest entry" if provider == "github" else "unresolved draft") + " must not contain Azure fields", path + ".azure_fields")
        headings = re.findall(r"^## ([^\n]+)$", body, flags=re.MULTILINE)
        expected = ["Summary", "Context", "Details", "Expected Outcome", "Additional Notes"]
        if headings != expected:
            fail(("GitHub" if provider == "github" else "unresolved draft") + " body must contain the exact five H2 sections", path + ".body_markdown")
        return body
    body = expect_string(entry["body_html"], path + ".body_html")
    if entry["body_markdown"] is not None:
        fail("Azure manifest entry must not contain body_markdown", path + ".body_markdown")
    headings = re.findall(r"<h2>([^<]+)</h2>", body)
    expected = ["Summary", "Context", "Details", "Expected Outcome", "Acceptance Criteria", "Additional Notes"]
    if headings != expected:
        fail("Azure body must contain the exact six H2 elements", path + ".body_html")
    fields = expect_object(entry["azure_fields"], path + ".azure_fields")
    expected_fields = {"System.Description"}
    if canonical_text(manifest["target"]["work_item_type"]).casefold() == "bug":
        expected_fields.update({"Microsoft.VSTS.TCM.ReproSteps", "Microsoft.VSTS.TCM.SystemInfo"})
    if set(fields) != expected_fields:
        fail("Azure fields do not match the selected work-item type", path + ".azure_fields", details={"expected": sorted(expected_fields), "received": sorted(fields)})
    if fields["System.Description"] != body:
        fail("Azure System.Description must match body_html", path + ".azure_fields.System.Description")
    for field_name, field_body in fields.items():
        expect_string(field_body, f"{path}.azure_fields.{field_name}")
    if "Microsoft.VSTS.TCM.ReproSteps" in fields:
        repro = re.findall(r"<h3>([^<]+)</h3>", fields["Microsoft.VSTS.TCM.ReproSteps"])
        if repro != ["Detailed finding", "Preconditions", "Steps to reproduce", "Evidence", "Acceptance criteria", "Actual behavior", "Expected results"]:
            fail("Azure Bug Repro Steps field has an invalid section structure", path + ".azure_fields.Microsoft.VSTS.TCM.ReproSteps")
        system = re.findall(r"<h3>([^<]+)</h3>", fields["Microsoft.VSTS.TCM.SystemInfo"])
        if system != ["Test environment"]:
            fail("Azure Bug System Info field has an invalid section structure", path + ".azure_fields.Microsoft.VSTS.TCM.SystemInfo")
    return body


def _validate_dedupe(entry: dict[str, Any], operation: str, expected: str, path: str) -> None:
    retry = expect_object(entry["retry_policy"], path + ".retry_policy")
    if retry.get("idempotency_key") != expected:
        fail("retry idempotency key does not match tracking key", path + ".retry_policy.idempotency_key")
    dedupe = expect_object(entry["dedupe"], path + ".dedupe")
    expect_keys(
        dedupe,
        path + ".dedupe",
        required={
            "query",
            "search_performed",
            "exact_key_match_count",
            "title_only_match_count",
            "matched_url",
            "matched_external_id",
            "matched_observed_tracking_key",
            "matched_key_evidence",
        },
    )
    required = {
        "matched_url": "reuse entry requires a matched URL",
        "matched_external_id": "reuse entry requires a matched external ID",
        "matched_key_evidence": "reuse entry requires key evidence",
    }
    if operation == "reuse":
        for field, message in required.items():
            if not dedupe.get(field):
                fail(message, f"{path}.dedupe.{field}")
        if dedupe.get("matched_observed_tracking_key") != expected:
            fail("reuse entry requires exact observed tracking-key proof", path + ".dedupe.matched_observed_tracking_key")


def validate_manifest(
    value: Any,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    scan: dict[str, Any] | None = None,
    path: str = "$",
) -> dict[str, Any]:
    manifest = expect_object(value, path)
    expect_keys(
        manifest,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "plan_digest",
            "ledger_digest",
            "tracker_scan_digest",
            "content_digest",
            "mode",
            "attachment_policy",
            "target",
            "entries",
            "counts",
        },
    )
    if manifest["schema_version"] != SCHEMA_VERSION:
        fail(
            f"schema_version must be {SCHEMA_VERSION}; restart unfinished browser QA from a fresh v8 template",
            f"{path}.schema_version",
        )
    if manifest["kind"] != "ticket-manifest":
        fail("expected a sealed ticket-manifest artifact", path)
    if manifest["run_id"] != plan["run_id"] or manifest["run_id"] != ledger["run_id"]:
        fail("manifest run_id does not match plan and ledger", f"{path}.run_id")
    expected_plan_digest = document_digest(plan)
    expected_ledger_digest = document_digest(ledger)
    if expect_digest(manifest["plan_digest"], f"{path}.plan_digest") != expected_plan_digest:
        fail("manifest is bound to a different plan", f"{path}.plan_digest")
    if expect_digest(manifest["ledger_digest"], f"{path}.ledger_digest") != expected_ledger_digest:
        fail("manifest is bound to a different ledger", f"{path}.ledger_digest")
    if scan is not None:
        validate_tracker_scan(scan, plan, "tracker-scan:$")
        expected_scan_digest = document_digest(scan)
        if manifest["tracker_scan_digest"] != expected_scan_digest:
            fail("manifest is bound to a different tracker scan", f"{path}.tracker_scan_digest")
    elif manifest["tracker_scan_digest"] is not None:
        expect_digest(manifest["tracker_scan_digest"], f"{path}.tracker_scan_digest")
        fail("bound tracker scan is required to validate this manifest", f"{path}.tracker_scan_digest")
    verify_artifact_seal(manifest, path)
    if manifest["mode"] != plan["contract"]["ticketing"]["mode"]:
        fail("manifest mode does not match plan", f"{path}.mode")
    if manifest["attachment_policy"] != plan["contract"]["ticketing"].get("attachment_policy", "best-effort"):
        fail("manifest attachment policy does not match plan", f"{path}.attachment_policy")
    if canonical_json(manifest["target"]) != canonical_json(plan["contract"]["ticketing"].get("target")):
        fail("manifest target does not match plan", f"{path}.target")

    finding_map = {item["finding_key"]: item for item in ledger["findings"]}
    entries = expect_list(manifest["entries"], f"{path}.entries")
    if len(entries) != len(finding_map):
        fail("manifest must contain exactly one entry per ledger finding", f"{path}.entries")
    seen_findings: set[str] = set()
    seen_tracking: set[str] = set()
    target = manifest["target"]
    provider = target["provider"] if target else "unresolved"
    expected_order: list[tuple[int, str]] = []
    for index, raw in enumerate(entries):
        item_path = f"{path}.entries[{index}]"
        entry = expect_object(raw, item_path)
        expect_keys(
            entry,
            item_path,
            required={
                "finding_key",
                "tracking_key",
                "operation",
                "eligible",
                "reason_codes",
                "decision_card",
                "severity",
                "title",
                "body_markdown",
                "body_html",
                "azure_fields",
                "attachments",
                "requested_labels",
                "requested_tags",
                "dedupe",
                "retry_policy",
                "sequence",
            },
        )
        finding_key_value = expect_string(entry["finding_key"], f"{item_path}.finding_key")
        if finding_key_value not in finding_map or finding_key_value in seen_findings:
            fail("manifest finding_key is unknown or duplicated", f"{item_path}.finding_key")
        seen_findings.add(finding_key_value)
        expected_tracking = tracking_key(target, finding_key_value) if target else digest(
            "qa", {"finding_key": finding_key_value, "ticket_target": "unresolved"}
        )
        if entry["tracking_key"] != expected_tracking or expected_tracking in seen_tracking:
            fail("manifest tracking_key is invalid or duplicated", f"{item_path}.tracking_key")
        seen_tracking.add(expected_tracking)
        operation = expect_enum(entry["operation"], f"{item_path}.operation", {"create", "reuse", "draft", "hold", "suppress"})
        eligible = expect_bool(entry["eligible"], f"{item_path}.eligible")
        if eligible != (operation in {"create", "reuse"}):
            fail("eligible is inconsistent with operation", f"{item_path}.eligible")
        reasons = expect_string_list(entry["reason_codes"], f"{item_path}.reason_codes")
        if operation in {"create", "reuse"} and reasons:
            fail("eligible entries must not have gate reasons", f"{item_path}.reason_codes")
        severity = expect_enum(entry["severity"], f"{item_path}.severity", RISK_VALUES)
        _validate_decision_card(entry["decision_card"], f"{item_path}.decision_card")
        finding = finding_map[finding_key_value]
        attachments = _validate_attachments(entry["attachments"], f"{item_path}.attachments")
        if (
            operation == "create"
            and plan["contract"]["capture"]["screenshots"] == "required"
            and not any(item["kind"] == "screenshot" for item in attachments)
        ):
            fail("new tickets require at least one Playwright screenshot attachment", f"{item_path}.attachments")
        plain_title = canonical_text(finding["title"])
        expected_title = f"[Bug] {plain_title}" if provider == "github" and not plain_title.startswith("[Bug] ") else plain_title
        if entry["title"] != expected_title:
            fail("manifest title does not match canonical provider title", f"{item_path}.title")
        body = _validate_provider_body(entry, manifest, provider, item_path)
        if operation in {"create", "reuse"} and has_secret(
            {
                "title": entry["title"],
                "body": body,
                "azure_fields": entry["azure_fields"],
                "labels": entry["requested_labels"],
                "tags": entry["requested_tags"],
            }
        ):
            fail("eligible ticket content contains a secret-like value", item_path)
        _validate_dedupe(entry, operation, expected_tracking, item_path)
        if expect_int(entry["sequence"], f"{item_path}.sequence", minimum=1) != index + 1:
            fail("manifest sequence must be contiguous", f"{item_path}.sequence")
        expected_order.append((SEVERITY_RANK[severity], expected_tracking))
    if seen_findings != set(finding_map):
        fail("manifest omits ledger findings", f"{path}.entries")
    if expected_order != sorted(expected_order):
        fail("manifest entries are not in deterministic severity/key order", f"{path}.entries")
    counts = expect_object(manifest["counts"], f"{path}.counts")
    expected_counts = {
        status: sum(1 for item in entries if item["operation"] == status)
        for status in ("create", "reuse", "draft", "hold", "suppress")
    }
    if counts != expected_counts:
        fail("manifest counts are inconsistent with entries", f"{path}.counts")
    expected_manifest = build_manifest(plan, ledger, scan)
    if canonical_json(manifest) != canonical_json(expected_manifest):
        fail(
            "manifest does not equal the canonical artifact derived from plan, ledger, and tracker scan",
            path,
        )
    return manifest
