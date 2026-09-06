"""Screenshot policy outcomes shared by manifests, tickets, and handoff views."""
from __future__ import annotations

import re
from typing import Any, Iterable

from ..core import (
    canonical_json,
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

SCREENSHOT_OUTCOMES_SCHEMA_VERSION = "browser-qa-screenshot-outcomes/v1"
SCREENSHOT_STATUSES = {
    "captured",
    "local-only",
    "unavailable-session",
    "capture-failed",
    "redaction-failed",
    "upload-unsupported",
    "upload-failed",
    "inline-and-attached",
    "not-requested",
}
CAPTURE_STAGE_SCREENSHOT_STATUSES = {
    "captured",
    "local-only",
    "unavailable-session",
    "capture-failed",
    "redaction-failed",
    "not-requested",
}

__all__ = [
    "SCREENSHOT_OUTCOMES_SCHEMA_VERSION",
    "SCREENSHOT_STATUSES",
    "CAPTURE_STAGE_SCREENSHOT_STATUSES",
    "build_screenshot_outcomes",
    "capture_mode",
    "manifest_screenshot_outcomes",
    "resolve_screenshot_outcome",
    "screenshot_outcome_map",
    "validate_screenshot_outcome",
    "validate_screenshot_outcomes",
]


def capture_mode(plan: dict[str, Any]) -> str:
    mode = plan["contract"]["capture"]["screenshots"]
    return "off" if mode == "not-required" else mode


def _qualifying_screenshot_ids(finding: dict[str, Any]) -> set[str]:
    return {
        item["evidence_id"]
        for item in finding.get("evidence", [])
        if item.get("kind") == "screenshot"
        and item.get("redaction_status") == "reviewed-safe"
        and item.get("capture")
        and item.get("path")
    }


def resolve_screenshot_outcome(
    plan: dict[str, Any],
    finding: dict[str, Any],
    override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Derive success/off states and require a recorded reason for failures."""

    if override is not None:
        return dict(override)
    mode = capture_mode(plan)
    screenshot_ids = sorted(_qualifying_screenshot_ids(finding))
    if mode == "off":
        return {
            "mode": "off",
            "status": "not-requested",
            "reason": "Screenshot capture was disabled for this run.",
            "evidence_ids": [],
        }
    if screenshot_ids:
        return {
            "mode": mode,
            "status": "local-only",
            "reason": "Qualifying local evidence is available; provider upload has not yet been attempted.",
            "evidence_ids": screenshot_ids,
        }
    fail(
        "screenshot-enabled findings without qualifying evidence require an explicit outcome and exact failure reason",
        f"screenshot-outcomes:{finding['finding_key']}",
    )


def validate_screenshot_outcome(
    value: Any,
    plan: dict[str, Any],
    finding: dict[str, Any],
    path: str,
) -> dict[str, Any]:
    outcome = expect_object(value, path)
    expect_keys(outcome, path, required={"mode", "status", "reason", "evidence_ids"})
    mode = expect_enum(outcome["mode"], f"{path}.mode", {"off", "best-effort", "required"})
    if mode != capture_mode(plan):
        fail("screenshot outcome mode does not match the plan", f"{path}.mode")
    status = expect_enum(
        outcome["status"], f"{path}.status", CAPTURE_STAGE_SCREENSHOT_STATUSES
    )
    expect_string(outcome["reason"], f"{path}.reason")
    evidence_ids = expect_string_list(outcome["evidence_ids"], f"{path}.evidence_ids")
    qualifying = _qualifying_screenshot_ids(finding)
    if set(evidence_ids) - qualifying:
        fail("screenshot outcome references non-qualifying evidence", f"{path}.evidence_ids")
    evidence_required = {
        "captured",
        "local-only",
    }
    if status in evidence_required and not evidence_ids:
        fail(f"{status} screenshot outcome requires local evidence", f"{path}.evidence_ids")
    if status in {"unavailable-session", "capture-failed", "redaction-failed", "not-requested"} and evidence_ids:
        fail(f"{status} screenshot outcome must not claim qualifying evidence", f"{path}.evidence_ids")
    if mode == "off" and status != "not-requested":
        fail("screenshot-off runs must use not-requested", f"{path}.status")
    if mode != "off" and status == "not-requested":
        fail("screenshot-enabled runs cannot use not-requested", f"{path}.status")
    if qualifying and status in {"unavailable-session", "capture-failed", "redaction-failed"}:
        fail("failure outcome conflicts with qualifying screenshot evidence", f"{path}.status")
    if has_secret(outcome):
        fail("screenshot outcome contains secret-like data", path)
    return outcome


def _validate_outcome_record(value: Any, path: str) -> dict[str, Any]:
    outcome = expect_object(value, path)
    expect_keys(
        outcome,
        path,
        required={"finding_key", "mode", "status", "reason", "evidence_ids"},
    )
    finding_key = expect_string(outcome["finding_key"], f"{path}.finding_key")
    if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", finding_key):
        fail("invalid finding_key", f"{path}.finding_key")
    expect_enum(outcome["mode"], f"{path}.mode", {"off", "best-effort", "required"})
    expect_enum(
        outcome["status"], f"{path}.status", CAPTURE_STAGE_SCREENSHOT_STATUSES
    )
    expect_string(outcome["reason"], f"{path}.reason")
    expect_string_list(outcome["evidence_ids"], f"{path}.evidence_ids")
    if has_secret(outcome):
        fail("screenshot outcome contains secret-like data", path)
    return outcome


def build_screenshot_outcomes(
    run_id: str, outcomes: Iterable[dict[str, Any]]
) -> dict[str, Any]:
    expect_stable_id(run_id, "$.run_id")
    records = [
        _validate_outcome_record(item, f"$.outcomes[{index}]")
        for index, item in enumerate(outcomes)
    ]
    finding_keys = [item["finding_key"] for item in records]
    if len(finding_keys) != len(set(finding_keys)):
        fail("duplicate screenshot outcome finding_key", "$.outcomes")
    return seal_artifact(
        {
            "schema_version": SCREENSHOT_OUTCOMES_SCHEMA_VERSION,
            "kind": "screenshot-outcomes",
            "run_id": run_id,
            "outcomes": sorted(records, key=lambda item: item["finding_key"]),
        }
    )


def validate_screenshot_outcomes(
    value: Any, run_id: str | None = None, path: str = "$"
) -> dict[str, Any]:
    artifact = expect_object(value, path)
    expect_keys(
        artifact,
        path,
        required={"schema_version", "kind", "run_id", "outcomes", "content_digest"},
    )
    if artifact["schema_version"] != SCREENSHOT_OUTCOMES_SCHEMA_VERSION:
        fail(f"schema_version must be {SCREENSHOT_OUTCOMES_SCHEMA_VERSION}", f"{path}.schema_version")
    if artifact["kind"] != "screenshot-outcomes":
        fail("kind must be screenshot-outcomes", f"{path}.kind")
    observed_run_id = expect_stable_id(artifact["run_id"], f"{path}.run_id")
    if run_id is not None and run_id != observed_run_id:
        fail("screenshot outcomes run_id does not match", f"{path}.run_id")
    expected = build_screenshot_outcomes(observed_run_id, expect_list(artifact["outcomes"], f"{path}.outcomes"))
    verify_artifact_seal(artifact, path)
    if canonical_json(artifact) != canonical_json(expected):
        fail("screenshot outcomes are not in canonical finding order", path)
    return artifact


def screenshot_outcome_map(artifact: dict[str, Any]) -> dict[str, dict[str, Any]]:
    validated = validate_screenshot_outcomes(artifact)
    return {
        item["finding_key"]: {
            key: item[key] for key in ("mode", "status", "reason", "evidence_ids")
        }
        for item in validated["outcomes"]
    }


def manifest_screenshot_outcomes(
    manifest: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    return {
        entry["finding_key"]: entry["screenshot"]
        for entry in manifest.get("entries", [])
        if entry.get("screenshot") is not None
    }
