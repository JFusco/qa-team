"""Digest-bound developer action boards and typed selections."""
from __future__ import annotations

import hashlib
import re
from typing import Any

from ..core import (
    RISK_VALUES,
    canonical_json,
    digest,
    document_digest,
    expect_bool,
    expect_enum,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    has_secret,
    seal_artifact,
    verify_artifact_seal,
)
from ..execution.ledger import validate_ledger
from .manifest import validate_manifest
from .targets import build_action_context, validate_action_context

ACTION_REVIEW_SCHEMA_VERSION = "browser-qa-action-review/v4"
ACTION_SELECTION_SCHEMA_VERSION = "browser-qa-action-selection/v2"
ACTION_SELECTION_INPUT_SCHEMA_VERSION = "browser-qa-action-selection-input/v1"

__all__ = [
    "ACTION_REVIEW_SCHEMA_VERSION",
    "ACTION_SELECTION_SCHEMA_VERSION",
    "ACTION_SELECTION_INPUT_SCHEMA_VERSION",
    "build_action_selection_from_input",
    "build_intake_action_selection",
    "build_developer_action_review",
    "selected_action_for_tracking",
    "selected_actions_by_tracking",
    "validate_action_authority",
    "validate_action_review",
    "validate_action_selection",
    "validate_selected_ticket_results",
    "validate_ticket_action_authorization",
]


def _review_id(payload: dict[str, Any]) -> str:
    value = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()[:12]
    return f"rv-{value}"


def _source_binding(plan: dict[str, Any]) -> dict[str, Any] | None:
    source = plan["contract"]["remediation"].get("source_repository")
    if source is None:
        return None
    return {
        key: source[key]
        for key in (
            "provider",
            "path",
            "owner",
            "organization",
            "project",
            "repo",
            "base_branch",
            "base_sha",
        )
        if key in source
    }


def _classification(finding: dict[str, Any]) -> str:
    disposition = (finding.get("triage") or {}).get("disposition")
    return {
        "validated": "validated-defect",
        "needs-product-decision": "needs-product-decision",
        "duplicate": "duplicate-symptom",
        "not-a-defect": "expected-not-defect",
        "sensitive-hold": "sensitive-hold",
        "insufficient-evidence": "needs-focused-reproduction",
    }.get(disposition, "needs-focused-reproduction")


def _ticket_readiness(manifest: dict[str, Any], entry: dict[str, Any]) -> str:
    if entry["operation"] == "draft" and manifest.get("target") is None:
        return "target-required"
    if entry["operation"] == "draft" and not entry.get("dedupe", {}).get("search_performed", True):
        return "scan-required"
    if entry["operation"] == "draft" and all(
        entry.get("dedupe", {}).get(field)
        for field in ("matched_external_id", "matched_url")
    ):
        return "existing-ticket"
    return {
        "create": "ready",
        "draft": "ready",
        "reuse": "existing-ticket",
        "hold": "held",
        "suppress": "not-applicable",
    }[entry["operation"]]


def _held_recommendation(entry: dict[str, Any]) -> str:
    reasons = set(entry["reason_codes"])
    if reasons & {"G002_EXPECTED_BEHAVIOR_UNRESOLVED", "G021_EXPECTATION_SOURCE_UNKNOWN"}:
        return "DECISION"
    if reasons & {
        "G003_REPRODUCTION_INSUFFICIENT",
        "G004_DIRECT_EVIDENCE_MISSING",
        "G005_REQUIRED_EVIDENCE_MISSING",
    }:
        return "REPRO"
    return "DEFER"


def _ticket_draft(
    manifest: dict[str, Any], entry: dict[str, Any]
) -> dict[str, Any] | None:
    if entry["operation"] not in {"create", "draft", "hold"}:
        return None
    if entry.get("body_markdown") is not None:
        body_format, body = "markdown", entry["body_markdown"]
    else:
        return None
    return {
        "provider": (manifest.get("target") or {}).get("provider", "unresolved"),
        "exact_for_filing": (
            manifest.get("target") is not None and entry["operation"] != "hold"
        ),
        "title": entry["title"],
        "format": body_format,
        "body": body,
        "fields": entry.get("jira_fields"),
    }


def _review_item(
    index: int,
    plan: dict[str, Any],
    manifest: dict[str, Any],
    entry: dict[str, Any],
    finding: dict[str, Any],
    source: dict[str, Any] | None,
) -> dict[str, Any]:
    ticket_readiness = _ticket_readiness(manifest, entry)
    remediation_authorized = (
        plan["contract"]["remediation"].get("mode") == "auto" and source is not None
    )
    draft_ready = (
        entry["operation"] == "draft"
        and manifest.get("target") is not None
        and entry.get("dedupe", {}).get("search_performed", True)
    )
    # FILE means "ensure this finding has a verified ticket".  That includes
    # accepting an already-proven exact-key match; otherwise an auto manifest
    # with a reuse operation could never acquire the action authority required
    # to record its read-only reuse result.
    file_available = entry["operation"] in {"create", "reuse"} or draft_ready
    # FIX authorizes source work, independently of ticket publication.
    triage = finding.get("triage") or {}
    sensitivity = finding["sensitivity"]
    fix_available = (
        remediation_authorized
        and triage.get("lead_reviewed") is True
        and triage.get("disposition") == "validated"
        and triage.get("expected_behavior_confirmed") is True
        and sensitivity["classification"] == "none"
        and sensitivity.get("public_safe") is True
        and not finding.get("canonical_conflict")
    )
    actions = [
        action
        for action, available in (("FILE", file_available), ("FIX", fix_available))
        if available
    ]
    if fix_available:
        fix_readiness = "ready"
    elif plan["contract"]["remediation"].get("mode") != "auto":
        fix_readiness = "not-authorized"
    elif source is None:
        fix_readiness = "source-unresolved"
    else:
        fix_readiness = "held"
    if fix_available:
        recommended = "FIX"
    elif file_available:
        recommended = "FILE"
    elif ticket_readiness == "target-required":
        recommended = "DECISION"
    elif ticket_readiness == "scan-required":
        recommended = "PREPARE"
    elif entry["operation"] == "hold":
        recommended = _held_recommendation(entry)
    else:
        recommended = "DEFER"
    return {
        "action_id": f"Q{index}",
        "finding_key": entry["finding_key"],
        "tracking_key": entry["tracking_key"],
        "manifest_entry_digest": document_digest(entry),
        "title": entry["title"],
        "classification": _classification(finding),
        "severity": entry["severity"],
        "impact": "; ".join(finding["impact_observations"]),
        "evidence": [
            {
                "evidence_id": evidence["evidence_id"],
                "kind": evidence["kind"],
                "summary": evidence.get("summary") or evidence.get("path") or "Recorded in the QA run.",
            }
            for evidence in finding["evidence"]
        ],
        "ticket_readiness": ticket_readiness,
        "fix_readiness": fix_readiness,
        "recommended_action": recommended,
        "available_actions": actions,
        "reason_codes": entry["reason_codes"],
        "ticket_draft": _ticket_draft(manifest, entry),
        **({"jira_attachments": entry["jira_attachments"]} if entry.get("jira_attachments") else {}),
        **({"github_attachments": entry["github_attachments"]} if entry.get("github_attachments") else {}),
        "action_context": build_action_context(
            manifest.get("target"),
            entry.get("requested_labels", []),
            entry.get("dedupe", {}),
            source if fix_available else None,
            actions,
            ticket_readiness,
        ),
    }


def _recommended_selection(items: list[dict[str, Any]]) -> dict[str, list[str]]:
    return {
        action.casefold(): [
            item["action_id"]
            for item in items
            if item["recommended_action"] == action
        ]
        for action in ("FILE", "FIX")
    }


def build_developer_action_review(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a digest-bound board whose typed selections cannot drift."""

    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(manifest, plan, ledger, scan, "manifest:$")
    finding_map = {item["finding_key"]: item for item in ledger["findings"]}
    source = _source_binding(plan)
    items = [
        _review_item(index, plan, manifest, entry, finding_map[entry["finding_key"]], source)
        for index, entry in enumerate(manifest["entries"], start=1)
    ]
    base = {
        "schema_version": ACTION_REVIEW_SCHEMA_VERSION,
        "kind": "developer-action-review",
        "run_id": plan["run_id"],
        "manifest_digest": document_digest(manifest),
        "ticket_target": manifest["target"],
        "source_repository": source,
        "items": items,
        "selection_input_schema": ACTION_SELECTION_INPUT_SCHEMA_VERSION,
        "recommended_selection": _recommended_selection(items),
    }
    review_id = _review_id(base)
    return seal_artifact({**base, "review_id": review_id})


def _validate_review_evidence(value: Any, path: str) -> None:
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        evidence = expect_object(raw, item_path)
        expect_keys(evidence, item_path, required={"evidence_id", "kind", "summary"})
        expect_stable_id(evidence["evidence_id"], f"{item_path}.evidence_id")
        expect_string(evidence["kind"], f"{item_path}.kind")
        expect_string(evidence["summary"], f"{item_path}.summary")


def _validate_review_draft(value: Any, file_available: bool, path: str) -> None:
    if value is None:
        if file_available:
            fail("FILE requires a complete ticket draft", path)
        return
    draft = expect_object(value, path)
    expect_keys(
        draft,
        path,
        required={"provider", "exact_for_filing", "title", "format", "body", "fields"},
    )
    provider = expect_enum(
        draft["provider"], f"{path}.provider", {"github", "jira", "unresolved"}
    )
    expect_bool(draft["exact_for_filing"], f"{path}.exact_for_filing")
    expect_string(draft["title"], f"{path}.title")
    body_format = expect_enum(
        draft["format"], f"{path}.format", {"markdown"}
    )
    expect_string(draft["body"], f"{path}.body")
    fields = draft["fields"]
    if provider == "jira":
        from .jira import validate_adf

        if body_format != "markdown":
            fail("Jira review requires a Markdown preview and exact Jira fields", path)
        jira_fields = expect_object(fields, path + ".fields")
        validate_adf(jira_fields.get("description"), path + ".fields.description")
        if jira_fields.get("summary") != draft["title"]:
            fail("Jira summary must match the reviewed title", path)
        return
    if provider in {"github", "unresolved"}:
        if body_format != "markdown" or fields is not None:
            fail(
                "GitHub and unresolved ticket drafts require Markdown with no provider fields",
                path,
            )
        return


def _validate_review_item(value: Any, index: int, path: str) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(
        item,
        path,
        required={
            "action_id", "finding_key", "tracking_key", "manifest_entry_digest", "title",
            "classification", "severity", "impact", "evidence",
            "ticket_readiness", "fix_readiness", "recommended_action", "available_actions",
            "reason_codes", "ticket_draft", "action_context",
        },
        optional={"jira_attachments", "github_attachments"},
    )
    if item["action_id"] != f"Q{index}":
        fail("action IDs must be unique and contiguous from Q1", f"{path}.action_id")
    if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", expect_string(item["finding_key"], f"{path}.finding_key")):
        fail("invalid finding_key", f"{path}.finding_key")
    expect_string(item["tracking_key"], f"{path}.tracking_key")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", expect_string(item["manifest_entry_digest"], f"{path}.manifest_entry_digest")):
        fail("manifest_entry_digest must be a SHA-256 digest", f"{path}.manifest_entry_digest")
    expect_string(item["title"], f"{path}.title")
    expect_enum(item["classification"], f"{path}.classification", {
        "validated-defect", "needs-product-decision", "duplicate-symptom",
        "expected-not-defect", "sensitive-hold", "needs-focused-reproduction",
    })
    expect_enum(item["severity"], f"{path}.severity", RISK_VALUES)
    expect_string(item["impact"], f"{path}.impact")
    _validate_review_evidence(item["evidence"], f"{path}.evidence")
    expect_enum(item["ticket_readiness"], f"{path}.ticket_readiness", {
        "ready", "existing-ticket", "held", "not-applicable", "target-required",
        "scan-required",
    })
    expect_enum(item["fix_readiness"], f"{path}.fix_readiness", {
        "ready", "ticket-first", "not-authorized", "source-unresolved", "held",
    })
    recommended = expect_enum(item["recommended_action"], f"{path}.recommended_action", {
        "FILE", "FIX", "REPRO", "DECISION", "PREPARE", "DEFER",
    })
    actions = expect_string_list(item["available_actions"], f"{path}.available_actions")
    if actions != [action for action in ("FILE", "FIX") if action in actions]:
        fail("available_actions must be ordered FILE then FIX", f"{path}.available_actions")
    if "FILE" in actions and item["ticket_readiness"] not in {
        "ready",
        "existing-ticket",
    }:
        fail("FILE requires ticket readiness", f"{path}.available_actions")
    if "FIX" in actions and item["fix_readiness"] not in {"ready", "ticket-first"}:
        fail("FIX requires fix readiness", f"{path}.available_actions")
    if recommended in {"FILE", "FIX"} and recommended not in actions:
        fail("recommended action is unavailable", f"{path}.recommended_action")
    validate_action_context(
        item["action_context"],
        actions,
        item["ticket_readiness"],
        f"{path}.action_context",
    )
    expect_string_list(item["reason_codes"], f"{path}.reason_codes")
    _validate_review_draft(
        item["ticket_draft"],
        "FILE" in actions and item["ticket_readiness"] == "ready",
        f"{path}.ticket_draft",
    )
    if has_secret(item):
        fail("developer action item contains secret-like data", path)
    return item


def validate_action_review(
    value: Any,
    path: str = "$",
    *,
    plan: dict[str, Any] | None = None,
    ledger: dict[str, Any] | None = None,
    manifest: dict[str, Any] | None = None,
    scan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    review = expect_object(value, path)
    expect_keys(review, path, required={
        "schema_version", "kind", "run_id", "manifest_digest", "ticket_target",
        "source_repository", "items", "review_id", "selection_input_schema",
        "recommended_selection", "content_digest",
    })
    if review["schema_version"] != ACTION_REVIEW_SCHEMA_VERSION:
        fail(f"schema_version must be {ACTION_REVIEW_SCHEMA_VERSION}", f"{path}.schema_version")
    if review["kind"] != "developer-action-review":
        fail("kind must be developer-action-review", f"{path}.kind")
    if has_secret(
        {
            "ticket_target": review["ticket_target"],
            "source_repository": review["source_repository"],
        }
    ):
        fail("action review authority bindings contain secret-like data", path)
    expect_stable_id(review["run_id"], f"{path}.run_id")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", expect_string(review["manifest_digest"], f"{path}.manifest_digest")):
        fail("manifest_digest must be a SHA-256 digest", f"{path}.manifest_digest")
    items = [
        _validate_review_item(raw, index, f"{path}.items[{index - 1}]")
        for index, raw in enumerate(expect_list(review["items"], f"{path}.items"), start=1)
    ]
    if review["selection_input_schema"] != ACTION_SELECTION_INPUT_SCHEMA_VERSION:
        fail("selection input schema is not current", f"{path}.selection_input_schema")
    recommended = expect_object(
        review["recommended_selection"], f"{path}.recommended_selection"
    )
    expect_keys(recommended, f"{path}.recommended_selection", required={"file", "fix"})
    expect_string_list(recommended["file"], f"{path}.recommended_selection.file")
    expect_string_list(recommended["fix"], f"{path}.recommended_selection.fix")
    if recommended != _recommended_selection(items):
        fail("recommended selection does not match the action board", f"{path}.recommended_selection")
    review_id = expect_string(review["review_id"], f"{path}.review_id")
    if not re.fullmatch(r"rv-[0-9a-f]{12}", review_id):
        fail("invalid review_id", f"{path}.review_id")
    base = {key: review[key] for key in (
        "schema_version", "kind", "run_id", "manifest_digest", "ticket_target",
        "source_repository", "items", "selection_input_schema", "recommended_selection",
    )}
    if review_id != _review_id(base):
        fail("review_id does not match the reviewed payload", f"{path}.review_id")
    verify_artifact_seal(review, path)
    authority = (plan, ledger, manifest)
    if any(item is not None for item in authority):
        if any(item is None for item in authority):
            fail("authority validation requires plan, ledger, and manifest", path)
        expected = build_developer_action_review(plan, ledger, manifest, scan)
        if canonical_json(review) != canonical_json(expected):
            fail("action review does not match its canonical authority inputs", path)
    return review


def _selection_from_ids(
    review: dict[str, Any], file_ids: list[str], fix_ids: list[str],
    authorization: dict[str, str] | None = None,
) -> dict[str, Any]:
    selected = set(file_ids) | set(fix_ids)
    deferred_by_user = [
        item["action_id"]
        for item in review["items"]
        if item["action_id"] not in selected and item["available_actions"]
    ]
    bindings = []
    for item in review["items"]:
        action_id = item["action_id"]
        action = (
            "FILE"
            if action_id in file_ids
            else "FIX"
            if action_id in fix_ids
            else "deferred-by-user"
            if item["available_actions"]
            else "non-actionable"
        )
        bindings.append({
            "action_id": action_id,
            "action": action,
            "finding_key": item["finding_key"],
            "tracking_key": item["tracking_key"],
            "manifest_entry_digest": item["manifest_entry_digest"],
        })
    payload = {
        "schema_version": ACTION_SELECTION_SCHEMA_VERSION,
        "kind": "action-selection",
        "authorization": authorization or {"source": "selection-input"},
        "run_id": review["run_id"],
        "review_id": review["review_id"],
        "review_digest": document_digest(review),
        "manifest_digest": review["manifest_digest"],
        "ticket_target_digest": document_digest(review["ticket_target"]),
        "source_repository_digest": document_digest(review["source_repository"]),
        "file": file_ids,
        "fix": fix_ids,
        "deferred_by_user": deferred_by_user,
        "bindings": bindings,
    }
    payload["selection_id"] = digest("selection", payload)
    return seal_artifact(payload)


def build_action_selection_from_input(
    review: dict[str, Any], value: Any, path: str = "selection-input:$"
) -> dict[str, Any]:
    """Build one selection from an exact typed choice artifact."""

    validated_review = validate_action_review(review, "review:$")
    choice = expect_object(value, path)
    expect_keys(
        choice,
        path,
        required={"schema_version", "kind", "review_id", "file", "fix"},
    )
    if choice["schema_version"] != ACTION_SELECTION_INPUT_SCHEMA_VERSION:
        fail(
            f"schema_version must be {ACTION_SELECTION_INPUT_SCHEMA_VERSION}",
            f"{path}.schema_version",
        )
    if choice["kind"] != "action-selection-input":
        fail("kind must be action-selection-input", f"{path}.kind")
    if choice["review_id"] != validated_review["review_id"]:
        fail("action selection input references a stale review", f"{path}.review_id")
    file_ids = expect_string_list(choice["file"], f"{path}.file")
    fix_ids = expect_string_list(choice["fix"], f"{path}.fix")
    if set(file_ids) & set(fix_ids):
        fail("FILE and FIX selections must be disjoint", path)
    item_map = {item["action_id"]: item for item in validated_review["items"]}
    review_order = list(item_map)
    for action, ids in (("FILE", file_ids), ("FIX", fix_ids)):
        if ids != [action_id for action_id in review_order if action_id in ids]:
            fail(
                f"{action} selections must follow action-board order",
                f"{path}.{action.casefold()}",
            )
        if len(ids) != len(set(ids)):
            fail(f"{action} selections must be unique", f"{path}.{action.casefold()}")
        for action_id in ids:
            item = item_map.get(action_id)
            if item is None:
                fail("action selection input references an unknown item", path, details=action_id)
            if action not in item["available_actions"]:
                fail(
                    f"{action} is unavailable for {action_id}",
                    path,
                    details=item["reason_codes"],
                )
    return _selection_from_ids(validated_review, file_ids, fix_ids)


def build_intake_action_selection(
    plan: dict[str, Any], ledger: dict[str, Any], manifest: dict[str, Any],
    review: dict[str, Any], scan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Project an explicit run-wide filing grant onto the current validated findings."""
    review = validate_action_review(review, plan=plan, ledger=ledger, manifest=manifest, scan=scan)
    ticketing = plan["contract"]["ticketing"]
    if (ticketing["mode"] != "auto" or not ticketing.get("authorization_source")
            or not ticketing.get("target")):
        fail("intake filing requires auto mode, an exact target, and explicit authorization", "selection:$.authorization")
    file_ids = [item["action_id"] for item in review["items"]
                if "FILE" in item["available_actions"] and item["classification"] == "validated-defect"]
    return _selection_from_ids(review, file_ids, [], {
        "source": "intake", "plan_digest": document_digest(plan),
        "reference": ticketing["authorization_source"],
    })


def validate_action_selection(
    value: Any,
    review: dict[str, Any],
    path: str = "$",
    *,
    plan: dict[str, Any] | None = None,
    ledger: dict[str, Any] | None = None,
    manifest: dict[str, Any] | None = None,
    scan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    review = validate_action_review(
        review,
        "review:$",
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    selection = expect_object(value, path)
    expect_keys(selection, path, required={
        "schema_version", "kind", "run_id", "review_id", "review_digest",
        "manifest_digest", "ticket_target_digest", "source_repository_digest",
        "file", "fix", "deferred_by_user", "bindings", "selection_id", "content_digest", "authorization",
    })
    if selection["schema_version"] != ACTION_SELECTION_SCHEMA_VERSION:
        fail(f"schema_version must be {ACTION_SELECTION_SCHEMA_VERSION}", f"{path}.schema_version")
    if selection["kind"] != "action-selection":
        fail("kind must be action-selection", f"{path}.kind")
    if selection["run_id"] != review["run_id"] or selection["review_id"] != review["review_id"]:
        fail("action selection is bound to a different review", path)
    if selection["review_digest"] != document_digest(review) or selection["manifest_digest"] != review["manifest_digest"]:
        fail("action selection digest binding is stale", path)
    if selection["ticket_target_digest"] != document_digest(review["ticket_target"]):
        fail("action selection ticket target binding is stale", f"{path}.ticket_target_digest")
    if selection["source_repository_digest"] != document_digest(review["source_repository"]):
        fail("action selection source repository binding is stale", f"{path}.source_repository_digest")
    file_ids = expect_string_list(selection["file"], f"{path}.file")
    fix_ids = expect_string_list(selection["fix"], f"{path}.fix")
    if set(file_ids) & set(fix_ids):
        fail("FILE and FIX selections must be disjoint", path)
    item_map = {item["action_id"]: item for item in review["items"]}
    review_order = list(item_map)
    for action, ids in (("FILE", file_ids), ("FIX", fix_ids)):
        if ids != [action_id for action_id in review_order if action_id in ids]:
            fail(f"{action} selections must follow action-board order", f"{path}.{action.casefold()}")
        for action_id in ids:
            if action_id not in item_map:
                fail("action selection references an unknown item", path, details=action_id)
            if action not in item_map[action_id]["available_actions"]:
                fail(f"{action} is unavailable for {action_id}", path)
    authorization = expect_object(selection["authorization"], path + ".authorization")
    if authorization.get("source") == "intake":
        if plan is None or ledger is None or manifest is None:
            fail("intake selection verification requires current plan, ledger, and manifest", path)
        expected = build_intake_action_selection(plan, ledger, manifest, review, scan)
    else:
        expected = _selection_from_ids(review, file_ids, fix_ids)
    verify_artifact_seal(selection, path)
    if canonical_json(selection) != canonical_json(expected):
        fail("action selection is not the canonical selection for this review", path)
    return selection


def validate_action_authority(
    review: dict[str, Any] | None,
    selection: dict[str, Any] | None,
    *,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None = None,
    path: str = "action-authority:$",
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Validate an optional review/selection pair against current write authority."""

    if (review is None) != (selection is None):
        fail("action review and action selection must be supplied together", path)
    if review is None:
        return None, None
    validated_review = validate_action_review(
        review,
        f"{path}.review",
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    validated_selection = validate_action_selection(
        selection,
        validated_review,
        f"{path}.selection",
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
    )
    return validated_review, validated_selection


def selected_action_for_tracking(
    selection: dict[str, Any], tracking_key: str, path: str = "selection:$"
) -> str:
    """Resolve one canonical provider/remediation action from a validated selection."""

    binding = next(
        (item for item in selection["bindings"] if item["tracking_key"] == tracking_key),
        None,
    )
    if binding is None:
        fail("action selection has no binding for the tracking key", path, details=tracking_key)
    return binding["action"]


def selected_actions_by_tracking(selection: dict[str, Any]) -> dict[str, str]:
    """Project one validated selection into its tracking-key action map."""

    return {
        item["tracking_key"]: item["action"]
        for item in selection["bindings"]
    }


def validate_selected_ticket_results(
    selection: dict[str, Any],
    results: dict[str, Any] | None,
    path: str = "ticket-results:$",
) -> None:
    """Reject provider-result evidence for findings the user did not select."""

    if results is None:
        return
    selected = {
        item["tracking_key"]
        for item in selection["bindings"]
        if item["action"] == "FILE"
    }
    unauthorized = sorted(
        item["tracking_key"]
        for item in results["results"]
        if item["tracking_key"] not in selected
    )
    if unauthorized:
        fail(
            "ticket results include findings not selected for FILE",
            path,
            details=unauthorized,
        )


def validate_ticket_action_authorization(
    review: dict[str, Any],
    selection: dict[str, Any],
    tracking_key: str,
    *,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None = None,
    path: str = "ticket-action:$",
) -> str:
    """Reject provider filing unless FILE is selected under current authority."""

    _, validated_selection = validate_action_authority(
        review,
        selection,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
        path=path,
    )
    action = selected_action_for_tracking(validated_selection, tracking_key, path)
    if action != "FILE":
        fail("provider filing is not authorized for this finding", path, details=tracking_key)
    return action
