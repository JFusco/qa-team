"""Provider-safe Markdown and HTML ticket rendering."""
from __future__ import annotations

import html
import re
from typing import Any, Iterable
from urllib.parse import urlsplit

from ..core import canonical_json, canonical_text
from .screenshots import resolve_screenshot_outcome

__all__ = [
    "display_json_value",
    "html_list",
    "html_text",
    "md_bullets",
    "md_escape",
    "md_numbered",
    "render_azure_bug_repro_steps_html",
    "render_azure_bug_system_info_html",
    "render_developer_action_board",
    "render_ticket_body",
    "render_ticket_html",
    "resolve_screenshot_outcome",
    "ticket_context",
]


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


def render_ticket_body(
    plan: dict[str, Any],
    finding: dict[str, Any],
    key: str,
    provider: str,
    screenshot: dict[str, Any] | None = None,
) -> str:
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
    screenshot_state = resolve_screenshot_outcome(plan, finding, screenshot)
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
    screenshot_notes = "\n".join(
        [
            "### Screenshot evidence",
            f"- Status: {md_escape(screenshot_state['status'])}",
            f"- Reason: {md_escape(screenshot_state['reason'])}",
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
                f"## Additional Notes\n\n{screenshot_notes}\n\n{notes}",
            ]
        )
    return "\n\n".join(
        [
            f"## Summary\n\n{summary}",
            f"## Context\n\n{context}",
            f"## Details\n\n{details}",
            f"## Expected Outcome\n\n{expected}",
            f"## Acceptance Criteria\n\n{md_bullets(criteria, checkbox=True)}",
            f"## Additional Notes\n\n{screenshot_notes}\n\n{notes}",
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


def render_ticket_html(
    plan: dict[str, Any],
    finding: dict[str, Any],
    key: str,
    screenshot: dict[str, Any] | None = None,
) -> str:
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
    screenshot_state = resolve_screenshot_outcome(plan, finding, screenshot)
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
            "<h3>Screenshot evidence</h3>",
            html_list(
                [
                    f"Status: {screenshot_state['status']}",
                    f"Reason: {screenshot_state['reason']}",
                ]
            ),
            "<h3>Evidence</h3>",
            html_list(evidence_lines),
        ]
    )


def _table_cell(value: Any) -> str:
    return canonical_text(str(value)).replace("|", "\\|")


def _ticket_destination(target: dict[str, Any]) -> str:
    if target["provider"] == "github":
        identity = f"{target['owner']}/{target['repo']}"
        return f"GitHub {identity} (target {target['target_id']})"
    identity = f"{target['organization']}/{target['project']}"
    return (
        f"Azure Boards {identity} "
        f"({target['work_item_type']}; target {target['target_id']})"
    )


def _fix_source(source: dict[str, Any]) -> str:
    if source["provider"] == "github":
        identity = f"GitHub {source['owner']}/{source['repo']}"
    else:
        identity = (
            f"Azure Repos {source['organization']}/{source['project']}/"
            f"{source['repo']}"
        )
    return (
        f"{identity}; path={source['path']}; "
        f"base={source['base_branch']}@{source['base_sha']}"
    )


def _ticket_context_lines(context: dict[str, Any]) -> list[str]:
    lines = [
        f"Destination: {_ticket_destination(context['ticket_target'])}",
        f"Requested labels: {canonical_json(context['requested_labels'])}",
        f"Requested tags: {canonical_json(context['requested_tags'])}",
    ]
    existing = context["existing_ticket"]
    if existing is not None:
        lines.append(
            f"Existing ticket: {existing['external_id']} — {existing['url']}"
        )
    return lines


def render_developer_action_board(
    review: dict[str, Any], *, include_reply: bool = True
) -> str:
    """Render the deterministic action board and its exact ticket drafts."""

    lines = [
        f"Review ID: `{review['review_id']}`",
        "",
        "| ID | Finding | Classification | Severity | Impact | Evidence | Screenshot | Ticket readiness | Fix readiness | Recommended action |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in review["items"]:
        evidence = ", ".join(
            f"{entry['kind']}:{entry['evidence_id']}" for entry in item["evidence"]
        ) or "None recorded"
        context = item["action_context"]
        ticket_readiness = item["ticket_readiness"]
        fix_readiness = item["fix_readiness"]
        if context is not None:
            ticket_readiness = "<br>".join(
                [ticket_readiness, *_ticket_context_lines(context)]
            )
            if context["fix_source_repository"] is not None:
                fix_readiness = "<br>".join(
                    [fix_readiness, f"FIX source: {_fix_source(context['fix_source_repository'])}"]
                )
        lines.append(
            "| "
            + " | ".join(
                _table_cell(value)
                for value in (
                    item["action_id"],
                    item["title"],
                    item["classification"],
                    item["severity"],
                    item["impact"],
                    evidence,
                    f"{item['screenshot']['status']}: {item['screenshot']['reason']}",
                    ticket_readiness,
                    fix_readiness,
                    item["recommended_action"],
                )
            )
            + " |"
        )
    for item in review["items"]:
        draft = item["ticket_draft"]
        if draft is None:
            continue
        context = item["action_context"]
        lines.extend(
            [
                "",
                f"### {item['action_id']} — {item['title']}",
                "",
                *(
                    [f"- {line}" for line in _ticket_context_lines(context)]
                    if context is not None
                    else []
                ),
                *(
                    [f"- FIX source: {_fix_source(context['fix_source_repository'])}"]
                    if context is not None
                    and context["fix_source_repository"] is not None
                    else []
                ),
                "",
                f"Provider: `{draft['provider']}`",
                "",
                f"Ticket title: `{draft['title']}`",
                "",
                draft["body"],
            ]
        )
        if draft["fields"] is not None:
            lines.extend(
                [
                    "",
                    "Provider fields:",
                    "",
                    "```json",
                    canonical_json(draft["fields"]),
                    "```",
                ]
            )
        lines.extend(
            [
                "",
                "Attachments:",
                "",
                "```json",
                canonical_json(draft["attachments"]),
                "```",
            ]
        )
    if include_reply:
        lines.extend(["", f"Reply with: `{review['reply_syntax']}`"])
    return "\n".join(lines)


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
