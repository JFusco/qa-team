"""Ticket gates, rendering, manifests, recording, and summaries."""
from __future__ import annotations

import html
import re
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable
from urllib.parse import unquote, urlsplit

from .core import EXIT_TICKET_CONFLICT, HarnessError, RISK_VALUES, SCHEMA_VERSION, SEVERITY_RANK, TICKET_RESULT_VALUES, canonical_json, canonical_text, digest, document_digest, expect_bool, expect_digest, expect_enum, expect_int, expect_keys, expect_list, expect_object, expect_stable_id, expect_string, expect_string_list, fail, finding_key, has_secret, required_provider_fields, seal_artifact, tracking_key, verify_artifact_seal
from .cms import cms_legacy_finding_identity
from .handoff import validate_ticket_results, validate_tracker_scan
from .ledger import validate_ledger

__all__ = [
    "build_manifest",
    "display_json_value",
    "gate_reasons",
    "html_list",
    "html_text",
    "md_bullets",
    "md_escape",
    "md_numbered",
    "record_ticket_result",
    "render_azure_bug_repro_steps_html",
    "render_azure_bug_system_info_html",
    "render_ticket_body",
    "render_ticket_html",
    "summarize_ticket_handoff",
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


def md_escape(value: Any) -> str:
    text = canonical_text(str(value))
    text = text.replace("\\", "\\\\")
    return re.sub(r"([`*_{}\[\]<>#|])", r"\\\1", text)


def md_bullets(items: Iterable[str], *, checkbox: bool = False) -> str:
    prefix = "- [ ] " if checkbox else "- "
    values = list(items)
    return "\n".join(f"{prefix}{md_escape(value)}" for value in values) if values else "- None recorded"


def md_numbered(items: Iterable[str]) -> str:
    values = list(items)
    return "\n".join(f"{index}. {md_escape(value)}" for index, value in enumerate(values, start=1)) if values else "1. None recorded"


def display_json_value(value: Any) -> str:
    if isinstance(value, str):
        return canonical_text(value)
    return canonical_json(value)


def ticket_context(plan: dict[str, Any], finding: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Resolve provider-readable environment, variant, anchor, and retest details."""

    contract = plan["contract"]
    affected_ids = sorted(finding["case_ids"])
    affected = [case for case in plan["coverage"] if case["case_id"] in affected_ids]
    profile_map = {item["profile_id"]: item for item in contract["browser_profiles"]}
    persona_map = {item["persona_id"]: item for item in contract["personas"]}
    profile_ids = sorted({case["variants"]["browser_profile"] for case in affected})
    persona_ids = sorted({case["variants"]["persona"] for case in affected})
    roles = sorted({case["owner"] for case in affected})
    profile_lines = []
    for profile_id in profile_ids:
        profile = profile_map[profile_id]
        viewport = profile["viewport"]
        profile_os = profile["os"]
        os_text = (
            f"{profile_os['platform']}/{profile_os['arch']}"
            if isinstance(profile_os, dict)
            else profile_os
        )
        profile_lines.append(
            f"{profile_id}: browser {profile['browser']}; version {profile.get('version', 'Not recorded')}; "
            f"OS {os_text}; viewport {viewport['width']}x{viewport['height']}; "
            f"DPR {profile.get('device_scale_factor', 'Not recorded')}; "
            f"locale {profile.get('locale', 'Not recorded')}; "
            f"timezone {profile.get('timezone_id', 'Not recorded')}; "
            f"color scheme {profile.get('color_scheme', 'Not recorded')}"
        )
    persona_lines = []
    for persona_id in persona_ids:
        persona = persona_map[persona_id]
        description = persona.get("description", "Not recorded")
        persona_lines.append(f"{persona_id}: {description}")
    flags = sorted(
        {
            display_json_value(case["variants"]["feature_flags"])
            for case in affected
            if "feature_flags" in case["variants"]
        }
    )
    test_data = sorted(
        {
            display_json_value(case["variants"]["test_data"])
            for case in affected
            if "test_data" in case["variants"]
        }
    )
    if not test_data:
        test_data = [f"namespace {contract['safety']['test_data_namespace']}"]
    anchors = sorted(f"{item['kind']}: {item['reference']}" for item in finding["anchors"])
    hypotheses = finding["hypotheses"] or ["Not recorded"]
    cleanup = finding["cleanup_states"] or ["Not recorded"]
    adjacent_ids = sorted(
        case["case_id"]
        for case in plan["coverage"]
        if case["case_id"] not in affected_ids
        and any(
            case["scope_id"] == selected["scope_id"]
            or case["workflow_id"] == selected["workflow_id"]
            or (case.get("module_id") and case.get("module_id") == selected.get("module_id"))
            for selected in affected
        )
    )
    parsed_base = urlsplit(contract["target"]["base_url"])
    context_items = [
        f"Base origin: {parsed_base.scheme}://{parsed_base.netloc}",
        f"Environment: {contract['target']['environment']}",
        f"Build: {contract['target']['build_ref']}",
        f"Browser/profile: {'; '.join(profile_lines) if profile_lines else 'Not recorded'}",
        f"Persona: {'; '.join(persona_lines) if persona_lines else 'Not recorded'}",
        f"Role: {'; '.join(roles) if roles else 'Not recorded'}",
        f"Feature flags: {'; '.join(flags) if flags else 'Not recorded'}",
        f"Test data: {'; '.join(test_data) if test_data else 'Not recorded'}",
    ]
    note_items = [
        f"Anchors: {'; '.join(anchors) if anchors else 'Not recorded'}",
        f"Hypothesis (not confirmed): {'; '.join(hypotheses)}",
        f"Cleanup: {'; '.join(cleanup)}",
        f"Affected case IDs: {'; '.join(affected_ids) if affected_ids else 'Not recorded'}",
        f"Regression scope: {'; '.join(adjacent_ids) if adjacent_ids else 'Not recorded'}",
        "Retest guidance: rerun the affected case IDs and acceptance criteria, then inspect UI, console, and network evidence.",
    ]
    return context_items, note_items


def render_ticket_body(plan: dict[str, Any], finding: dict[str, Any], key: str, provider: str) -> str:
    contract = plan["contract"]
    identity = finding["identity"]
    reproduction = finding["primary_reproduction"]
    steps = [step["action"] for step in reproduction["steps"]]
    evidence_lines = []
    for item in finding["evidence"]:
        detail = item.get("path") or item.get("summary") or "recorded"
        evidence_lines.append(f"{item['kind']}: {item['evidence_id']} — {detail}")
    criteria = [item["outcome"] for item in finding["acceptance_criteria"]]
    severity = finding.get("triage", {}).get("severity") if finding.get("triage") else finding["severity_proposals"][0]
    resolved_context, resolved_notes = ticket_context(plan, finding)
    context = "\n".join(
        [
            f"- Module: {md_escape(identity['module_id'])}",
            f"- Workflow: {md_escape(identity['workflow_id'])}",
            f"- Route/state: {md_escape(identity['route_pattern'])} / {md_escape(identity['state_id'])}",
            *(f"- {md_escape(item)}" for item in resolved_context),
        ]
    )
    details = "\n".join(
        [
            "### Preconditions",
            md_bullets(reproduction["preconditions"]),
            "",
            "### Steps to reproduce",
            md_numbered(steps),
            "",
            "### Actual behavior",
            md_bullets(finding["actual_observations"]),
        ]
    )
    notes = "\n".join(
        [
            f"- Severity: {severity}",
            f"- Confidence: {finding['confidence']}",
            f"- Occurrence: {finding['occurrence']['rate']}",
            f"- Impact: {md_escape('; '.join(finding['impact_observations']))}",
            f"- Evidence:\n{md_bullets(evidence_lines)}",
            f"- Workaround: {md_escape('; '.join(finding['workarounds'])) if finding['workarounds'] else 'None recorded'}",
            f"- Related: {md_escape('; '.join(finding['related'])) if finding['related'] else 'None recorded'}",
            *(f"- {md_escape(item)}" for item in resolved_notes),
            f"- QA run: {plan['run_id']}",
            f"- Finding key: {finding['finding_key']}",
            f"- Tracking key: {key}",
        ]
    )
    summary = (
        f"{md_escape(finding['description'])} "
        f"Impact: {md_escape('; '.join(finding['impact_observations']))}"
    )
    expected = md_bullets(finding["expected_observations"])
    if provider == "github":
        return "\n\n".join(
            [
                f"## Summary\n\n{summary}",
                f"## Context\n\n{context}",
                f"## Details\n\n{details}",
                f"## Expected Outcome\n\n{expected}\n\n**Acceptance Criteria**\n\n{md_bullets(criteria, checkbox=True)}",
                f"## Additional Notes\n\n{notes}",
            ]
        )
    return "\n\n".join(
        [
            f"## Summary\n\n{summary}",
            f"## Context\n\n{context}",
            f"## Details\n\n{details}",
            f"## Expected Outcome\n\n{expected}",
            f"## Acceptance Criteria\n\n{md_bullets(criteria, checkbox=True)}",
            f"## Additional Notes\n\n{notes}",
        ]
    )


def html_text(value: Any) -> str:
    return html.escape(canonical_text(str(value)), quote=True)


def html_list(items: Iterable[Any], *, ordered: bool = False) -> str:
    values = list(items)
    tag = "ol" if ordered else "ul"
    if not values:
        values = ["None recorded"]
    return f"<{tag}>" + "".join(f"<li>{html_text(value)}</li>" for value in values) + f"</{tag}>"


def render_ticket_html(plan: dict[str, Any], finding: dict[str, Any], key: str) -> str:
    """Render Azure Boards content as escaped HTML with real section headings."""

    contract = plan["contract"]
    identity = finding["identity"]
    reproduction = finding["primary_reproduction"]
    evidence_lines = [
        f"{item['kind']}: {item['evidence_id']} — {item.get('path') or item.get('summary') or 'recorded'}"
        for item in finding["evidence"]
    ]
    severity = finding.get("triage", {}).get("severity") if finding.get("triage") else finding["severity_proposals"][0]
    resolved_context, resolved_notes = ticket_context(plan, finding)
    summary = f"{finding['description']} Impact: {'; '.join(finding['impact_observations'])}"
    context_items = [
        f"Module: {identity['module_id']}",
        f"Workflow: {identity['workflow_id']}",
        f"Route/state: {identity['route_pattern']} / {identity['state_id']}",
        *resolved_context,
    ]
    note_items = [
        f"Severity: {severity}",
        f"Confidence: {finding['confidence']}",
        f"Occurrence: {finding['occurrence']['rate']}",
        f"Impact: {'; '.join(finding['impact_observations'])}",
        f"Workaround: {'; '.join(finding['workarounds']) if finding['workarounds'] else 'None recorded'}",
        f"Related: {'; '.join(finding['related']) if finding['related'] else 'None recorded'}",
        *resolved_notes,
        f"QA run: {plan['run_id']}",
        f"Finding key: {finding['finding_key']}",
        f"Tracking key: {key}",
    ]
    return "".join(
        [
            "<h2>Summary</h2>",
            f"<p>{html_text(summary)}</p>",
            "<h2>Context</h2>",
            html_list(context_items),
            "<h2>Details</h2>",
            "<h3>Preconditions</h3>",
            html_list(reproduction["preconditions"]),
            "<h3>Steps to reproduce</h3>",
            html_list((step["action"] for step in reproduction["steps"]), ordered=True),
            "<h3>Actual behavior</h3>",
            html_list(finding["actual_observations"]),
            "<h2>Expected Outcome</h2>",
            html_list(finding["expected_observations"]),
            "<h2>Acceptance Criteria</h2>",
            html_list((criterion["outcome"] for criterion in finding["acceptance_criteria"])),
            "<h2>Additional Notes</h2>",
            html_list(note_items),
            "<h3>Evidence</h3>",
            html_list(evidence_lines),
        ]
    )


def render_azure_bug_repro_steps_html(finding: dict[str, Any]) -> str:
    """Render the dedicated Azure Bug Repro Steps field."""

    reproduction = finding["primary_reproduction"]
    evidence_lines = [
        f"{item['kind']}: {item['evidence_id']} — {item.get('path') or item.get('summary') or 'recorded'}"
        for item in finding["evidence"]
    ]
    description = (
        f"{finding['description']} Impact: {'; '.join(finding['impact_observations'])}"
    )
    return "".join(
        [
            "<h3>Detailed finding</h3>",
            f"<p>{html_text(description)}</p>",
            "<h3>Preconditions</h3>",
            html_list(reproduction["preconditions"]),
            "<h3>Steps to reproduce</h3>",
            html_list((step["action"] for step in reproduction["steps"]), ordered=True),
            "<h3>Evidence</h3>",
            html_list(evidence_lines),
            "<h3>Acceptance criteria</h3>",
            html_list((criterion["outcome"] for criterion in finding["acceptance_criteria"])),
            "<h3>Actual behavior</h3>",
            html_list(finding["actual_observations"]),
            "<h3>Expected results</h3>",
            html_list(finding["expected_observations"]),
        ]
    )


def render_azure_bug_system_info_html(plan: dict[str, Any], finding: dict[str, Any]) -> str:
    """Render the dedicated Azure Bug System Info field."""

    resolved_context, _ = ticket_context(plan, finding)
    return "".join(
        [
            "<h3>Test environment</h3>",
            html_list(resolved_context),
        ]
    )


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
        operation = "hold"
        matched_url = None
        matched_external_id = None
        matched_observed_tracking_key = None
        matched_key_evidence = None
        if disposition in {"duplicate", "not-a-defect"} or mode == "off":
            operation = "suppress"
            reasons = [] if disposition in {"duplicate", "not-a-defect"} else ["TICKETING_OFF"]
        elif mode == "draft":
            # A missing destination is expected for a provider-neutral draft, but
            # every content, evidence, privacy, triage, and duplicate gate must
            # pass before the finalizer may offer that draft for publication.
            draft_blockers = [reason for reason in reasons if reason != "G008_TARGET_UNRESOLVED"]
            operation = "hold" if draft_blockers else "draft"
        elif not reasons:
            if legacy_key_matches:
                operation = "hold"
                reasons.append("G025_LEGACY_CMS_MATCH_REVIEW_REQUIRED")
            elif len(open_matches) == 1 and len(current_key_matches) == 1:
                operation = "reuse"
                matched_url = open_matches[0]["url"]
                matched_external_id = open_matches[0]["external_id"]
                matched_observed_tracking_key = open_matches[0]["observed_tracking_key"]
                matched_key_evidence = open_matches[0]["key_evidence"]
            elif closed_matches:
                operation = "hold"
                reasons.append("G011_CLOSED_MATCH_REVIEW_REQUIRED")
            elif len(current_key_matches) > 1:
                operation = "hold"
                reasons.append("G010_TRACKER_MATCH_AMBIGUOUS")
            elif title_only_matches:
                operation = "hold"
                reasons.append("G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED")
            elif key_matches:
                operation = "hold"
                reasons.append("G019_TRACKER_STATE_UNRESOLVED")
            else:
                operation = "create"
        elif search and legacy_key_matches:
            reasons.append("G025_LEGACY_CMS_MATCH_REVIEW_REQUIRED")
        elif search and len(current_key_matches) > 1:
            reasons.append("G010_TRACKER_MATCH_AMBIGUOUS")
        elif search and closed_matches:
            reasons.append("G011_CLOSED_MATCH_REVIEW_REQUIRED")
        elif search and title_only_matches:
            reasons.append("G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED")
        elif search and key_matches and not open_matches and not closed_matches:
            reasons.append("G019_TRACKER_STATE_UNRESOLVED")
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
    if manifest["schema_version"] != SCHEMA_VERSION or manifest["kind"] != "ticket-manifest":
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
        decision_card = entry["decision_card"]
        if decision_card is not None:
            card = expect_object(decision_card, f"{item_path}.decision_card")
            expect_keys(
                card,
                f"{item_path}.decision_card",
                required={"blocker", "question", "recommended_option", "options"},
            )
            expect_enum(
                card["blocker"],
                f"{item_path}.decision_card.blocker",
                {"capture-failed", "existing-evidence-unverified"},
            )
            expect_string(card["question"], f"{item_path}.decision_card.question")
            option_ids: set[str] = set()
            for option_index, raw_option in enumerate(
                expect_list(card["options"], f"{item_path}.decision_card.options", nonempty=True)
            ):
                option_path = f"{item_path}.decision_card.options[{option_index}]"
                option = expect_object(raw_option, option_path)
                expect_keys(option, option_path, required={"option_id", "label", "description"})
                option_id = expect_stable_id(option["option_id"], f"{option_path}.option_id")
                if option_id in option_ids:
                    fail("duplicate decision-card option", f"{option_path}.option_id")
                option_ids.add(option_id)
                expect_string(option["label"], f"{option_path}.label")
                expect_string(option["description"], f"{option_path}.description")
            if expect_stable_id(card["recommended_option"], f"{item_path}.decision_card.recommended_option") not in option_ids:
                fail("recommended decision-card option is unavailable", f"{item_path}.decision_card.recommended_option")
            if any("without-evidence" in option_id or "file" in option_id for option_id in option_ids):
                fail("decision cards must not offer filing without evidence", f"{item_path}.decision_card.options")
        finding = finding_map[finding_key_value]
        attachments = expect_list(entry["attachments"], f"{item_path}.attachments")
        seen_attachment_ids: set[str] = set()
        for attachment_index, raw_attachment in enumerate(attachments):
            attachment_path = f"{item_path}.attachments[{attachment_index}]"
            attachment = expect_object(raw_attachment, attachment_path)
            expect_keys(
                attachment,
                attachment_path,
                required={"evidence_id", "kind", "path"},
                optional={"checkpoint_id", "capture_index_digest", "sidecar_path", "sha256"},
            )
            evidence_id = expect_stable_id(attachment["evidence_id"], f"{attachment_path}.evidence_id")
            if evidence_id in seen_attachment_ids:
                fail("duplicate attachment evidence", f"{attachment_path}.evidence_id")
            seen_attachment_ids.add(evidence_id)
            attachment_kind = expect_enum(attachment["kind"], f"{attachment_path}.kind", {"screenshot", "video"})
            evidence_path = expect_string(attachment["path"], f"{attachment_path}.path")
            parsed_evidence_path = PurePosixPath(evidence_path)
            if parsed_evidence_path.is_absolute() or ".." in parsed_evidence_path.parts:
                fail("attachment path must stay inside the run directory", f"{attachment_path}.path")
            capture_fields = {"checkpoint_id", "capture_index_digest", "sidecar_path", "sha256"}
            if attachment_kind == "screenshot":
                missing_capture_fields = sorted(capture_fields - set(attachment))
                if missing_capture_fields:
                    fail("screenshot attachments require Playwright integrity metadata", attachment_path, details=missing_capture_fields)
                expect_stable_id(attachment["checkpoint_id"], f"{attachment_path}.checkpoint_id")
                expect_digest(attachment["capture_index_digest"], f"{attachment_path}.capture_index_digest")
                expect_digest(attachment["sha256"], f"{attachment_path}.sha256")
                sidecar_path = expect_string(attachment["sidecar_path"], f"{attachment_path}.sidecar_path")
                if sidecar_path != f"{evidence_path}.json":
                    fail("screenshot attachment sidecar path must equal image path plus .json", f"{attachment_path}.sidecar_path")
            elif capture_fields & set(attachment):
                fail("video attachments must not claim Playwright screenshot metadata", attachment_path)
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
        if manifest["mode"] == "off":
            if (
                entry["body_markdown"] is not None
                or entry["body_html"] is not None
                or entry["azure_fields"] is not None
            ):
                fail("ticketing off must not retain a provider-formatted body", item_path)
            body = ""
        elif provider == "github":
            body = expect_string(entry["body_markdown"], f"{item_path}.body_markdown")
            if entry["body_html"] is not None:
                fail("GitHub manifest entry must not contain body_html", f"{item_path}.body_html")
            if entry["azure_fields"] is not None:
                fail("GitHub manifest entry must not contain Azure fields", f"{item_path}.azure_fields")
            headings = re.findall(r"^## ([^\n]+)$", body, flags=re.MULTILINE)
            if headings != ["Summary", "Context", "Details", "Expected Outcome", "Additional Notes"]:
                fail("GitHub body must contain the exact five H2 sections", f"{item_path}.body_markdown")
        elif provider == "azure":
            body = expect_string(entry["body_html"], f"{item_path}.body_html")
            if entry["body_markdown"] is not None:
                fail("Azure manifest entry must not contain body_markdown", f"{item_path}.body_markdown")
            headings = re.findall(r"<h2>([^<]+)</h2>", body)
            if headings != ["Summary", "Context", "Details", "Expected Outcome", "Acceptance Criteria", "Additional Notes"]:
                fail("Azure body must contain the exact six H2 elements", f"{item_path}.body_html")
            azure_fields = expect_object(entry["azure_fields"], f"{item_path}.azure_fields")
            expected_azure_fields = {"System.Description"}
            if canonical_text(target["work_item_type"]).casefold() == "bug":
                expected_azure_fields.update(
                    {
                        "Microsoft.VSTS.TCM.ReproSteps",
                        "Microsoft.VSTS.TCM.SystemInfo",
                    }
                )
            if set(azure_fields) != expected_azure_fields:
                fail(
                    "Azure fields do not match the selected work-item type",
                    f"{item_path}.azure_fields",
                    details={"expected": sorted(expected_azure_fields), "received": sorted(azure_fields)},
                )
            if azure_fields["System.Description"] != body:
                fail("Azure System.Description must match body_html", f"{item_path}.azure_fields.System.Description")
            for field_name, field_body in azure_fields.items():
                expect_string(field_body, f"{item_path}.azure_fields.{field_name}")
            if canonical_text(target["work_item_type"]).casefold() == "bug":
                repro_headings = re.findall(
                    r"<h3>([^<]+)</h3>",
                    azure_fields["Microsoft.VSTS.TCM.ReproSteps"],
                )
                if repro_headings != [
                    "Detailed finding",
                    "Preconditions",
                    "Steps to reproduce",
                    "Evidence",
                    "Acceptance criteria",
                    "Actual behavior",
                    "Expected results",
                ]:
                    fail(
                        "Azure Bug Repro Steps field has an invalid section structure",
                        f"{item_path}.azure_fields.Microsoft.VSTS.TCM.ReproSteps",
                    )
                system_headings = re.findall(
                    r"<h3>([^<]+)</h3>",
                    azure_fields["Microsoft.VSTS.TCM.SystemInfo"],
                )
                if system_headings != ["Test environment"]:
                    fail(
                        "Azure Bug System Info field has an invalid section structure",
                        f"{item_path}.azure_fields.Microsoft.VSTS.TCM.SystemInfo",
                    )
        else:
            if manifest["mode"] == "draft":
                body = expect_string(entry["body_markdown"], f"{item_path}.body_markdown")
                if entry["body_html"] is not None:
                    fail("unresolved draft must not contain body_html", f"{item_path}.body_html")
                if entry["azure_fields"] is not None:
                    fail("unresolved draft must not contain Azure fields", f"{item_path}.azure_fields")
                headings = re.findall(r"^## ([^\n]+)$", body, flags=re.MULTILINE)
                if headings != ["Summary", "Context", "Details", "Expected Outcome", "Additional Notes"]:
                    fail("unresolved draft body must contain the exact five H2 sections", f"{item_path}.body_markdown")
            else:
                if (
                    entry["body_markdown"] is not None
                    or entry["body_html"] is not None
                    or entry["azure_fields"] is not None
                ):
                    fail("unresolved non-draft target must not contain provider body", item_path)
                body = ""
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
        retry = expect_object(entry["retry_policy"], f"{item_path}.retry_policy")
        if retry.get("idempotency_key") != expected_tracking:
            fail("retry idempotency key does not match tracking key", f"{item_path}.retry_policy.idempotency_key")
        dedupe = expect_object(entry["dedupe"], f"{item_path}.dedupe")
        expect_keys(
            dedupe,
            f"{item_path}.dedupe",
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
        if operation == "reuse" and not dedupe.get("matched_url"):
            fail("reuse entry requires a matched URL", f"{item_path}.dedupe.matched_url")
        if operation == "reuse" and not dedupe.get("matched_external_id"):
            fail("reuse entry requires a matched external ID", f"{item_path}.dedupe.matched_external_id")
        if operation == "reuse" and dedupe.get("matched_observed_tracking_key") != expected_tracking:
            fail("reuse entry requires exact observed tracking-key proof", f"{item_path}.dedupe.matched_observed_tracking_key")
        if operation == "reuse" and not dedupe.get("matched_key_evidence"):
            fail("reuse entry requires key evidence", f"{item_path}.dedupe.matched_key_evidence")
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
