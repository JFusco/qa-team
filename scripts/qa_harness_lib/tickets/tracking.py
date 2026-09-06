"""Lead triage, tracker-scan, and provider-result validation."""
from __future__ import annotations

import re
from typing import Any, Mapping

from ..core import (
    CAPTURE_FILENAME_RE,
    EXIT_TICKET_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    RESULTS_BY_OPERATION,
    RISK_VALUES,
    TICKET_RESULT_VALUES,
    TRIAGE_VALUES,
    canonical_text,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_shell_safe_argument,
    expect_stable_id,
    expect_string,
    expect_string_list,
    expect_url,
    fail,
    has_secret,
    required_provider_fields,
    validate_top,
)
from .targets import ticket_url_matches_target

__all__ = [
    "effective_ticket_operation",
    "validate_ticket_record_against_manifest",
    "validate_ticket_results",
    "validate_tracker_scan",
    "validate_triage",
]


def effective_ticket_operation(
    entry: dict[str, Any],
    manifest: dict[str, Any],
    authorized_action: str | None,
    path: str = "$",
    *,
    conflict: bool = False,
) -> str:
    """Resolve a selected scanned draft to create/reuse without mutating it."""

    operation = entry["operation"]
    if operation != "draft" or authorized_action not in {"FILE", "FIX"}:
        return operation
    exit_code = EXIT_TICKET_CONFLICT if conflict else EXIT_VALIDATION

    def reject(code: str, message: str) -> None:
        raise HarnessError(exit_code, code, message, path=path)

    dedupe = entry["dedupe"]
    if manifest.get("target") is None or not dedupe["search_performed"]:
        reject(
            "TICKET_SEARCH_REQUIRED",
            "selected draft filing requires an exact target and completed tracker scan",
        )
    if dedupe["exact_key_match_count"] == 0 and dedupe["title_only_match_count"] == 0:
        return "create"
    if (
        dedupe["exact_key_match_count"] == 1
        and dedupe.get("matched_url")
        and dedupe.get("matched_external_id")
    ):
        return "reuse"
    reject(
        "TICKET_DEDUPE_UNRESOLVED",
        "selected draft filing has an unresolved tracker match",
    )
    raise AssertionError("unreachable")


def validate_triage(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    triage = validate_top(value, "triage", path, required={"decisions"})
    if triage["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    target = plan["contract"]["ticketing"].get("target")
    target_id = target.get("target_id") if target else None
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(triage["decisions"], f"{path}.decisions")):
        item_path = f"{path}.decisions[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "finding_key",
                "disposition",
                "severity",
                "canonical_title",
                "expected_behavior_confirmed",
                "duplicate_resolution",
                "ticket_target_id",
                "lead_reviewed",
            },
            optional={
                "duplicate_of", "canonical_candidate_id", "notes", "root_cause_cluster",
                "root_cause_rationale", "root_cause_evidence_ids",
            },
        )
        finding_key = expect_string(item["finding_key"], f"{item_path}.finding_key")
        if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", finding_key):
            fail("invalid finding_key", f"{item_path}.finding_key")
        if finding_key in seen:
            fail("duplicate triage decision", f"{item_path}.finding_key")
        seen.add(finding_key)
        disposition = expect_enum(item["disposition"], f"{item_path}.disposition", TRIAGE_VALUES)
        expect_enum(item["severity"], f"{item_path}.severity", RISK_VALUES)
        expect_shell_safe_argument(item["canonical_title"], f"{item_path}.canonical_title")
        expect_bool(item["expected_behavior_confirmed"], f"{item_path}.expected_behavior_confirmed")
        expect_enum(item["duplicate_resolution"], f"{item_path}.duplicate_resolution", {"distinct", "duplicate", "not-applicable", "unresolved"})
        expect_stable_id(item["ticket_target_id"], f"{item_path}.ticket_target_id")
        if target_id is not None and item["ticket_target_id"] != target_id:
            fail("ticket_target_id does not match the plan", f"{item_path}.ticket_target_id")
        expect_bool(item["lead_reviewed"], f"{item_path}.lead_reviewed")
        if disposition == "duplicate" and not item.get("duplicate_of"):
            fail("duplicate disposition requires duplicate_of", item_path)
        if "duplicate_of" in item:
            duplicate_of = expect_string(item["duplicate_of"], f"{item_path}.duplicate_of")
            if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", duplicate_of):
                fail("invalid duplicate_of finding key", f"{item_path}.duplicate_of")
        if "canonical_candidate_id" in item:
            expect_stable_id(item["canonical_candidate_id"], f"{item_path}.canonical_candidate_id")
        root_cause_fields = {
            "root_cause_cluster", "root_cause_rationale", "root_cause_evidence_ids"
        } & set(item)
        if root_cause_fields and root_cause_fields != {
            "root_cause_cluster", "root_cause_rationale", "root_cause_evidence_ids"
        }:
            fail(
                "root-cause grouping requires cluster, rationale, and evidence IDs",
                item_path,
            )
        if "root_cause_cluster" in item:
            expect_stable_id(item["root_cause_cluster"], f"{item_path}.root_cause_cluster")
            expect_string(item["root_cause_rationale"], f"{item_path}.root_cause_rationale")
            expect_id_list(
                item["root_cause_evidence_ids"],
                f"{item_path}.root_cause_evidence_ids",
                nonempty=True,
            )
        if "notes" in item and item["notes"] is not None:
            expect_string(item["notes"], f"{item_path}.notes")
    return triage


def _validate_tracker_match(
    raw_match: Any,
    match_index: int,
    search: dict[str, Any],
    legacy_key: str | None,
    plan: dict[str, Any],
    path: str,
) -> None:
    item = search
    item_path = path
    key = search["tracking_key"]
    match_path = f"{item_path}.matches[{match_index}]"
    match = expect_object(raw_match, match_path)
    expect_keys(
        match,
        match_path,
        required={
            "url",
            "external_id",
            "state",
            "title",
            "key_match",
            "legacy_key_match",
            "title_match",
            "observed_tracking_key",
            "key_evidence",
            "screenshot_evidence_validation",
            "screenshot_evidence",
        },
        optional={"requested_metadata_satisfied", "observed_metadata", "screenshot_evidence_notes"},
    )
    match_url = expect_url(match["url"], f"{match_path}.url")
    external_id = expect_string(match["external_id"], f"{match_path}.external_id")
    target = plan["contract"]["ticketing"].get("target")
    if target and not ticket_url_matches_target(match_url, external_id, target):
        fail("tracker match URL does not belong to the planned target", f"{match_path}.url")
    expect_enum(match["state"], f"{match_path}.state", {"open", "closed", "resolved", "unknown"})
    match_title = expect_string(match["title"], f"{match_path}.title")
    key_match = expect_bool(match["key_match"], f"{match_path}.key_match")
    legacy_key_match = expect_bool(
        match["legacy_key_match"], f"{match_path}.legacy_key_match"
    )
    if legacy_key_match and legacy_key is None:
        fail(
            "legacy_key_match requires a planned legacy tracking key",
            f"{match_path}.legacy_key_match",
        )
    if key_match and legacy_key_match:
        fail(
            "one tracker match cannot claim both current and legacy keys",
            match_path,
        )
    title_match = expect_bool(match["title_match"], f"{match_path}.title_match")
    screenshot_validation = expect_enum(
        match["screenshot_evidence_validation"],
        f"{match_path}.screenshot_evidence_validation",
        {"passed", "not-required", "failed"},
    )
    screenshot_evidence = expect_list(
        match["screenshot_evidence"],
        f"{match_path}.screenshot_evidence",
    )
    for evidence_index, raw_evidence in enumerate(screenshot_evidence):
        evidence_path = f"{match_path}.screenshot_evidence[{evidence_index}]"
        evidence = expect_object(raw_evidence, evidence_path)
        expect_keys(
            evidence,
            evidence_path,
            required={"filename", "url", "sha256", "remote_sha256", "verification_evidence"},
        )
        filename = expect_string(evidence["filename"], f"{evidence_path}.filename")
        if not CAPTURE_FILENAME_RE.fullmatch(filename):
            fail("existing screenshot filename must follow the capture convention", f"{evidence_path}.filename")
        expect_url(evidence["url"], f"{evidence_path}.url")
        local_digest = expect_digest(evidence["sha256"], f"{evidence_path}.sha256")
        remote_digest = expect_digest(evidence["remote_sha256"], f"{evidence_path}.remote_sha256")
        if local_digest != remote_digest:
            fail("existing screenshot remote digest does not match its recorded digest", evidence_path)
        expect_string(evidence["verification_evidence"], f"{evidence_path}.verification_evidence")
    if "screenshot_evidence_notes" in match:
        expect_string(match["screenshot_evidence_notes"], f"{match_path}.screenshot_evidence_notes")
    configured_capture = plan["contract"]["capture"]["screenshots"]
    capture_mode = "off" if configured_capture == "not-required" else configured_capture
    capture_required = capture_mode == "required"
    if capture_required and screenshot_validation == "not-required":
        fail(
            "existing-ticket screenshot evidence must be checked for screenshot-required runs",
            f"{match_path}.screenshot_evidence_validation",
        )
    if screenshot_validation == "passed" and not screenshot_evidence:
        fail(
            "passed screenshot evidence validation requires a digest-verified attachment",
            f"{match_path}.screenshot_evidence",
        )
    if screenshot_validation != "passed" and screenshot_evidence:
        fail(
            "only passed screenshot evidence validation may list qualifying attachments",
            f"{match_path}.screenshot_evidence",
        )
    if screenshot_validation == "failed" and not match.get("screenshot_evidence_notes"):
        fail(
            "failed screenshot evidence validation requires diagnostic notes",
            f"{match_path}.screenshot_evidence_notes",
        )
    if capture_mode == "off" and screenshot_validation != "not-required":
        fail(
            "existing-ticket screenshot evidence must be not-required for screenshot-free runs",
            f"{match_path}.screenshot_evidence_validation",
        )
    if title_match != (canonical_text(match_title) == canonical_text(item["exact_title"])):
        fail("title_match must equal the exact normalized title comparison", f"{match_path}.title_match")
    observed_key = match["observed_tracking_key"]
    key_evidence = match["key_evidence"]
    if key_match or legacy_key_match:
        expected_observed_key = key if key_match else legacy_key
        if expect_string(observed_key, f"{match_path}.observed_tracking_key") != expected_observed_key:
            fail("observed tracking key must equal the matched current or legacy key", f"{match_path}.observed_tracking_key")
        expect_string(key_evidence, f"{match_path}.key_evidence")
    else:
        if observed_key is not None:
            observed_key = expect_string(observed_key, f"{match_path}.observed_tracking_key")
            if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", observed_key):
                fail("invalid observed tracking key", f"{match_path}.observed_tracking_key")
            if observed_key in {key, legacy_key}:
                fail("the matching current or legacy key flag must be true", f"{match_path}.key_match")
        if key_evidence is not None:
            expect_string(key_evidence, f"{match_path}.key_evidence")
    if "requested_metadata_satisfied" in match:
        expect_bool(match["requested_metadata_satisfied"], f"{match_path}.requested_metadata_satisfied")
    if "observed_metadata" in match:
        metadata = expect_object(match["observed_metadata"], f"{match_path}.observed_metadata")
        expect_keys(metadata, f"{match_path}.observed_metadata", required={"labels", "tags"})
        expect_string_list(metadata["labels"], f"{match_path}.observed_metadata.labels")
        expect_string_list(metadata["tags"], f"{match_path}.observed_metadata.tags")
    if match.get("requested_metadata_satisfied") is True:
        if "observed_metadata" not in match:
            fail(
                "requested_metadata_satisfied requires observed_metadata",
                f"{match_path}.observed_metadata",
            )
        observed = match["observed_metadata"]
        requested_labels = set(plan["contract"]["ticketing"].get("requested_labels", []))
        requested_tags = set(plan["contract"]["ticketing"].get("requested_tags", []))
        if requested_labels - set(observed["labels"]) or requested_tags - set(observed["tags"]):
            fail(
                "observed metadata does not satisfy requested tracker metadata",
                f"{match_path}.requested_metadata_satisfied",
            )


def validate_tracker_scan(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    scan = validate_top(
        value,
        "tracker-scan",
        path,
        required={"searches", "provider_field_validation"},
    )
    if scan["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    expected_provider_fields = required_provider_fields(
        plan["contract"]["ticketing"].get("target")
    )
    provider_validation = expect_object(
        scan["provider_field_validation"],
        f"{path}.provider_field_validation",
    )
    expect_keys(
        provider_validation,
        f"{path}.provider_field_validation",
        required={"status", "required_fields", "observed_fields", "evidence"},
    )
    provider_status = expect_enum(
        provider_validation["status"],
        f"{path}.provider_field_validation.status",
        {"passed", "not-required", "failed"},
    )
    declared_fields = expect_string_list(
        provider_validation["required_fields"],
        f"{path}.provider_field_validation.required_fields",
    )
    if declared_fields != expected_provider_fields:
        fail(
            "provider field validation does not match the planned target",
            f"{path}.provider_field_validation.required_fields",
            details={"expected": expected_provider_fields, "received": declared_fields},
        )
    expect_string(
        provider_validation["evidence"],
        f"{path}.provider_field_validation.evidence",
    )
    observed_fields: dict[str, dict[str, Any]] = {}
    for field_index, raw_field in enumerate(
        expect_list(
            provider_validation["observed_fields"],
            f"{path}.provider_field_validation.observed_fields",
        )
    ):
        field_path = f"{path}.provider_field_validation.observed_fields[{field_index}]"
        field = expect_object(raw_field, field_path)
        expect_keys(
            field,
            field_path,
            required={"reference_name", "data_type", "read_only"},
        )
        reference_name = expect_string(field["reference_name"], f"{field_path}.reference_name")
        if reference_name in observed_fields:
            fail("duplicate observed provider field", f"{field_path}.reference_name")
        expect_string(field["data_type"], f"{field_path}.data_type")
        expect_bool(field["read_only"], f"{field_path}.read_only")
        observed_fields[reference_name] = field
    if not expected_provider_fields:
        if provider_status != "not-required" or observed_fields:
            fail(
                "provider field validation must be not-required for this target",
                f"{path}.provider_field_validation",
            )
    elif provider_status == "not-required":
        fail(
            "provider field validation is required for this target",
            f"{path}.provider_field_validation.status",
        )
    elif provider_status == "passed":
        if set(observed_fields) != set(expected_provider_fields):
            fail(
                "passed provider field validation requires exact observed fields",
                f"{path}.provider_field_validation.observed_fields",
                details={
                    "expected": expected_provider_fields,
                    "received": sorted(observed_fields),
                },
            )
        for reference_name in expected_provider_fields:
            observed = observed_fields[reference_name]
            if observed["data_type"] != "html" or observed["read_only"]:
                fail(
                    "required provider fields must be writable HTML fields",
                    f"{path}.provider_field_validation.observed_fields",
                    details={"reference_name": reference_name},
                )
    if has_secret(provider_validation):
        fail(
            "provider field validation contains a secret-like value; retain only sanitized evidence",
            f"{path}.provider_field_validation",
        )
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(scan["searches"], f"{path}.searches")):
        item_path = f"{path}.searches[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "tracking_key",
                "legacy_tracking_key",
                "performed",
                "exact_title",
                "metadata_validation",
                "matches",
            },
        )
        key = expect_string(item["tracking_key"], f"{item_path}.tracking_key")
        if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", key):
            fail("invalid tracking_key", f"{item_path}.tracking_key")
        if key in seen:
            fail("duplicate tracker search", f"{item_path}.tracking_key")
        seen.add(key)
        legacy_key = item["legacy_tracking_key"]
        if legacy_key is not None:
            legacy_key = expect_string(legacy_key, f"{item_path}.legacy_tracking_key")
            if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", legacy_key):
                fail("invalid legacy_tracking_key", f"{item_path}.legacy_tracking_key")
            if legacy_key == key:
                fail("legacy_tracking_key must differ from the current key", f"{item_path}.legacy_tracking_key")
        expect_bool(item["performed"], f"{item_path}.performed")
        expect_string(item["exact_title"], f"{item_path}.exact_title")
        expect_enum(item["metadata_validation"], f"{item_path}.metadata_validation", {"passed", "not-required", "failed"})
        for match_index, raw_match in enumerate(expect_list(item["matches"], f"{item_path}.matches")):
            _validate_tracker_match(raw_match, match_index, item, legacy_key, plan, item_path)
    return scan


def validate_ticket_record_against_manifest(
    item: dict[str, Any],
    manifest: dict[str, Any],
    path: str,
    *,
    conflict: bool = False,
    authorized_action: str | None = None,
) -> None:
    entry = next(
        (candidate for candidate in manifest["entries"] if candidate["tracking_key"] == item["tracking_key"]),
        None,
    )
    exit_code = EXIT_TICKET_CONFLICT if conflict else EXIT_VALIDATION

    def reject(code: str, message: str, *, details: Any = None) -> None:
        raise HarnessError(exit_code, code, message, path=path, details=details)

    if entry is None:
        reject("UNKNOWN_TRACKING_KEY", "tracking key is not present in the manifest")
    if authorized_action not in {"FILE", "FIX"}:
        reject(
            "TICKET_ACTION_NOT_AUTHORIZED",
            "ticket results require a current FILE or FIX selection",
        )
    operation = effective_ticket_operation(
        entry,
        manifest,
        authorized_action,
        path,
        conflict=conflict,
    )
    status = item["status"]
    if status not in RESULTS_BY_OPERATION[operation]:
        reject(
            "TICKET_OPERATION_RESULT_MISMATCH",
            "ticket result is incompatible with the manifest operation",
            details={"operation": operation, "status": status},
        )
    should_be_verified = status in {"created", "reused"}
    if item["verified"] is not should_be_verified:
        reject(
            "TICKET_VERIFICATION_MISMATCH",
            "only successfully created or reused results may be verified",
            details={"status": status, "verified": item["verified"]},
        )
    if operation == "reuse" and status == "reused":
        dedupe = entry["dedupe"]
        if item.get("url") != dedupe.get("matched_url") or item.get("external_id") != dedupe.get("matched_external_id"):
            reject(
                "REUSE_RESULT_MISMATCH",
                "reused ticket URL and external ID must match the manifest dedupe result",
            )
    attachment_records = item.get("attachments", [])
    if operation == "reuse" and attachment_records:
        reject(
            "REUSE_ATTACHMENT_BACKFILL_FORBIDDEN",
            "reused tickets are read-only and must not record attachment backfills",
        )
    if any(attachment["status"] == "attached" for attachment in attachment_records) and not (
        operation == "create" and status in {"created", "partial"}
    ):
        reject(
            "TICKET_ATTACHMENT_RELATION_UNAVAILABLE",
            "attached evidence requires an externally created ticket result",
        )
    if status in {"created", "reused", "partial"}:
        target = manifest.get("target")
        if not target or not ticket_url_matches_target(item.get("url", ""), str(item.get("external_id", "")), target):
            reject(
                "TICKET_DESTINATION_MISMATCH",
                "ticket result URL does not match the manifest target and external ID",
                details={"url": item.get("url")},
            )
    if operation == "create" and status in {"created", "partial"}:
        expected_attachments = {attachment["evidence_id"] for attachment in entry.get("attachments", [])}
        observed_attachments = {attachment["evidence_id"] for attachment in attachment_records}
        if expected_attachments != observed_attachments:
            reject(
                "TICKET_ATTACHMENT_RESULT_MISMATCH",
                "created or partial ticket result must record every screenshot or video attachment candidate",
                details={"expected": sorted(expected_attachments), "received": sorted(observed_attachments)},
            )
        expected_by_id = {attachment["evidence_id"]: attachment for attachment in entry.get("attachments", [])}
        for attachment in attachment_records:
            expected_attachment = expected_by_id[attachment["evidence_id"]]
            if (
                attachment["status"] == "attached"
                and (attachment.get("relation") or {}).get("ticket_external_id")
                != str(item["external_id"])
            ):
                reject(
                    "TICKET_ATTACHMENT_RELATION_MISMATCH",
                    "attached evidence must prove its relation to the exact created ticket external ID",
                    details={"evidence_id": attachment["evidence_id"]},
                )
            if expected_attachment["kind"] != "screenshot":
                continue
            expected_digest = expected_attachment["sha256"]
            if attachment.get("sha256") != expected_digest:
                reject(
                    "TICKET_ATTACHMENT_DIGEST_MISMATCH",
                    "screenshot attachment result must retain the local capture digest",
                    details={"evidence_id": attachment["evidence_id"]},
                )
            if attachment["status"] == "attached" and attachment.get("remote_sha256") != expected_digest:
                reject(
                    "TICKET_ATTACHMENT_DIGEST_MISMATCH",
                    "attached screenshot must have a downloaded remote digest matching the local capture",
                    details={"evidence_id": attachment["evidence_id"]},
                )

    if operation == "create" and status == "created":
        requested_labels = set(entry["requested_labels"])
        requested_tags = set(entry["requested_tags"])
        if requested_labels - set(item.get("applied_labels", [])) or requested_tags - set(item.get("applied_tags", [])):
            reject(
                "TICKET_METADATA_MISMATCH",
                "created ticket result does not verify all requested labels and tags",
            )
        if manifest.get("attachment_policy") == "required" and any(
            attachment["status"] != "attached" or not attachment["verified"]
            for attachment in attachment_records
        ):
            reject(
                "TICKET_ATTACHMENT_REQUIRED",
                "required ticket evidence was not attached and verified",
            )
        if manifest.get("attachment_policy") == "required" and not any(
            attachment["kind"] == "screenshot"
            for attachment in entry.get("attachments", [])
        ):
            reject(
                "TICKET_SCREENSHOT_REQUIRED",
                "a new ticket requires at least one verified Playwright screenshot attachment",
            )
    target = manifest.get("target")
    field_records = item.get("verified_fields", [])
    field_evidence = item.get("field_verification_evidence")
    azure_create = bool(
        operation == "create"
        and status == "created"
        and target
        and target["provider"] == "azure"
    )
    if azure_create:
        expected_fields = entry.get("azure_fields") or {}
        observed = {
            field["reference_name"]: field["content_digest"]
            for field in field_records
        }
        expected_digests = {
            reference_name: document_digest(content)
            for reference_name, content in expected_fields.items()
        }
        if observed != expected_digests or not field_evidence:
            reject(
                "TICKET_FIELD_VERIFICATION_MISMATCH",
                "created Azure work item requires exact read-back proof for every manifest field",
                details={
                    "expected_fields": sorted(expected_digests),
                    "verified_fields": sorted(observed),
                },
            )
    elif field_records or field_evidence:
        reject(
            "TICKET_FIELD_VERIFICATION_UNEXPECTED",
            "provider field verification is allowed only for a created Azure work item",
        )


def validate_ticket_results(
    value: Any,
    run_id: str,
    path: str = "$",
    *,
    expected_manifest_digest: str | None = None,
    manifest: dict[str, Any] | None = None,
    conflict: bool = False,
    authorized_actions: Mapping[str, str] | None = None,
    authorized_ticket_action_digests: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    if manifest is None:
        fail("ticket-results validation requires the exact bound manifest", path)
    results = validate_top(value, "ticket-results", path, required={"results", "manifest_digest"})
    if results["run_id"] != run_id:
        fail("run_id does not match", f"{path}.run_id")
    manifest_digest = expect_digest(results["manifest_digest"], f"{path}.manifest_digest")
    canonical_manifest_digest = document_digest(manifest)
    expected_digest = expected_manifest_digest or canonical_manifest_digest
    if manifest_digest != expected_digest or manifest_digest != canonical_manifest_digest:
        fail("ticket results are bound to a different manifest", f"{path}.manifest_digest")
    result_rows = expect_list(results["results"], f"{path}.results")
    if result_rows and authorized_actions is None:
        fail(
            "ticket results require a current developer action selection",
            f"{path}.results",
        )
    if result_rows and authorized_ticket_action_digests is None:
        fail(
            "ticket results require canonical per-finding ticket-action authority",
            f"{path}.results",
        )
    seen: set[str] = set()
    for index, raw in enumerate(result_rows):
        item_path = f"{path}.results[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"tracking_key", "status", "verified", "ticket_action_digest"},
            optional={
                "url",
                "external_id",
                "message",
                "applied_labels",
                "applied_tags",
                "verified_fields",
                "field_verification_evidence",
                "attachments",
            },
        )
        key = expect_string(item["tracking_key"], f"{item_path}.tracking_key")
        if key in seen:
            fail("duplicate ticket result", f"{item_path}.tracking_key")
        seen.add(key)
        ticket_action_digest = expect_digest(
            item["ticket_action_digest"], f"{item_path}.ticket_action_digest"
        )
        expect_enum(item["status"], f"{item_path}.status", TICKET_RESULT_VALUES)
        expect_bool(item["verified"], f"{item_path}.verified")
        if item["status"] in {"created", "reused", "partial"}:
            if "url" not in item or "external_id" not in item:
                fail("created, reused, and partial results require url and external_id", item_path)
            expect_url(item["url"], f"{item_path}.url")
            expect_string(item["external_id"], f"{item_path}.external_id")
        if item["status"] == "failed" and not item.get("message"):
            fail("failed result requires message", item_path)
        if "message" in item:
            expect_string(item["message"], f"{item_path}.message")
        for field in ("applied_labels", "applied_tags"):
            if field in item:
                expect_string_list(item[field], f"{item_path}.{field}")
        seen_verified_fields: set[str] = set()
        for field_index, raw_field in enumerate(
            expect_list(item.get("verified_fields", []), f"{item_path}.verified_fields")
        ):
            field_path = f"{item_path}.verified_fields[{field_index}]"
            field = expect_object(raw_field, field_path)
            expect_keys(field, field_path, required={"reference_name", "content_digest"})
            reference_name = expect_string(field["reference_name"], f"{field_path}.reference_name")
            if reference_name in seen_verified_fields:
                fail("duplicate verified provider field", f"{field_path}.reference_name")
            seen_verified_fields.add(reference_name)
            expect_digest(field["content_digest"], f"{field_path}.content_digest")
        if "field_verification_evidence" in item:
            expect_string(item["field_verification_evidence"], f"{item_path}.field_verification_evidence")
        seen_attachments: set[str] = set()
        for attachment_index, raw_attachment in enumerate(
            expect_list(item.get("attachments", []), f"{item_path}.attachments")
        ):
            attachment_path = f"{item_path}.attachments[{attachment_index}]"
            attachment = expect_object(raw_attachment, attachment_path)
            expect_keys(
                attachment,
                attachment_path,
                required={"evidence_id", "status", "verified"},
                optional={"url", "reason", "sha256", "remote_sha256", "relation"},
            )
            evidence_id = expect_stable_id(attachment["evidence_id"], f"{attachment_path}.evidence_id")
            if evidence_id in seen_attachments:
                fail("duplicate ticket attachment result", f"{attachment_path}.evidence_id")
            seen_attachments.add(evidence_id)
            attachment_status = expect_enum(
                attachment["status"], f"{attachment_path}.status", {"attached", "unavailable", "failed"}
            )
            attachment_verified = expect_bool(attachment["verified"], f"{attachment_path}.verified")
            if "sha256" in attachment:
                expect_digest(attachment["sha256"], f"{attachment_path}.sha256")
            if "remote_sha256" in attachment:
                expect_digest(attachment["remote_sha256"], f"{attachment_path}.remote_sha256")
            if attachment_verified != (attachment_status == "attached"):
                fail("only attached evidence may be verified", f"{attachment_path}.verified")
            if attachment_status == "attached":
                if "url" not in attachment:
                    fail("attached evidence requires a provider URL", attachment_path)
                expect_url(attachment["url"], f"{attachment_path}.url")
                if "relation" not in attachment:
                    fail("attached evidence requires provider relation proof", f"{attachment_path}.relation")
                relation = expect_object(attachment["relation"], f"{attachment_path}.relation")
                expect_keys(
                    relation,
                    f"{attachment_path}.relation",
                    required={"ticket_external_id", "verification_evidence"},
                )
                expect_string(
                    relation["ticket_external_id"],
                    f"{attachment_path}.relation.ticket_external_id",
                )
                expect_string(
                    relation["verification_evidence"],
                    f"{attachment_path}.relation.verification_evidence",
                )
                if "reason" in attachment:
                    fail("attached evidence must not include a failure reason", f"{attachment_path}.reason")
            else:
                if not attachment.get("reason"):
                    fail("unavailable or failed evidence requires a reason", f"{attachment_path}.reason")
                expect_string(attachment["reason"], f"{attachment_path}.reason")
                if "url" in attachment:
                    fail("unattached evidence must not claim a provider URL", f"{attachment_path}.url")
                if "remote_sha256" in attachment:
                    fail("unattached evidence must not claim a remote digest", f"{attachment_path}.remote_sha256")
                if "relation" in attachment:
                    fail("unattached evidence must not claim provider relation proof", f"{attachment_path}.relation")
        if has_secret(item):
            fail(
                "ticket result contains a secret-like value; retain only sanitized verification evidence",
                item_path,
            )
        validate_ticket_record_against_manifest(
            item,
            manifest,
            item_path,
            conflict=conflict,
            authorized_action=(authorized_actions or {}).get(key),
        )
        if ticket_action_digest != (authorized_ticket_action_digests or {}).get(key):
            fail(
                "ticket result is not bound to the current per-finding ticket action",
                f"{item_path}.ticket_action_digest",
            )
    return results
