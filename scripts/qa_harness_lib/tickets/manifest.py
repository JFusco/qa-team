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
from .screenshots import (
    manifest_screenshot_outcomes,
    resolve_screenshot_outcome,
    validate_screenshot_outcome,
)
from .tracking import validate_ticket_results, validate_tracker_scan
from .manifest_build import build_manifest, gate_reasons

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
    *,
    screenshot_outcomes: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    manifest = expect_object(value, path)
    if screenshot_outcomes is None:
        screenshot_outcomes = manifest_screenshot_outcomes(manifest)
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
            f"schema_version must be {SCHEMA_VERSION}; restart unfinished browser QA from a fresh stable-layout run",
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
                "screenshot",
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
        validate_screenshot_outcome(
            entry["screenshot"], plan, finding, f"{item_path}.screenshot"
        )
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
    expected_manifest = build_manifest(
        plan,
        ledger,
        scan,
        screenshot_outcomes=screenshot_outcomes,
    )
    if canonical_json(manifest) != canonical_json(expected_manifest):
        fail(
            "manifest does not equal the canonical artifact derived from plan, ledger, and tracker scan",
            path,
        )
    return manifest
