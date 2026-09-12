"""Bind opt-in Jira screenshots to reviewed QA evidence and delivery receipts."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..core import expect_keys, expect_list, expect_object, fail
from .jira_attachment_files import attachment_name, reconcile, stage_screenshots, verify_staged


def finding_screenshots(plan: dict[str, Any], finding: dict[str, Any], provider: str = "jira") -> list[dict[str, Any]]:
    ticketing = plan["contract"]["ticketing"]
    if (ticketing.get(f"{provider}_screenshots", "off") != "finding-evidence"
            or ticketing.get("target", {}).get("provider") != provider or ticketing["mode"] == "off"):
        return []
    return [{"evidence_id": row["evidence_id"], "path": row["path"],
             "sha256": row["capture"]["sha256"], "capture": row["capture"],
             "filename": attachment_name(row["evidence_id"], row["capture"]["sha256"]),
             "mime_type": "image/png", "redaction_status": row["redaction_status"],
             "caption": row.get("summary") or "See QA run evidence"}
            for row in sorted(finding["evidence"], key=lambda item: item["evidence_id"])
            if row["kind"] == "screenshot"]


def stage_action_screenshots(payload: dict[str, Any], root: Path, out_dir: Path) -> dict[str, Any]:
    rows = payload.get("jira_attachments", [])
    if payload.get("provider") != "jira" or not rows:
        fail("action has no selected Jira screenshots", "jira-attachments:$")
    try:
        return stage_screenshots(rows, out_dir, root=root)
    except (ValueError, OSError) as exc:
        fail(str(exc), "jira-attachments:$")


def validate_action_bundle(payload: dict[str, Any], bundle: dict[str, Any]) -> None:
    expected = payload.get("jira_attachments", [])
    files = bundle.get("files", [])
    projection = ("evidence_id", "filename", "caption", "sha256", "mime_type")
    if ([{key: row[key] for key in projection} for row in expected]
            != [{key: row.get(key) for key in projection} for row in files]):
        fail("staged screenshot bundle differs from the selected action", "jira-attachments:$")
    try:
        verify_staged(bundle)
    except (ValueError, OSError) as exc:
        fail(str(exc), "jira-attachments:$")


def verify_action_screenshots(payload: dict[str, Any], bundle: dict[str, Any],
                              issue: dict[str, Any]) -> list[dict[str, Any]]:
    validate_action_bundle(payload, bundle)
    try:
        result = reconcile(bundle, issue)
    except (ValueError, OSError) as exc:
        fail(str(exc), "jira-attachments:$")
    if not result["complete"]:
        fail("requested screenshots are missing from Jira; record partial", "jira-attachments:$")
    return result["verified"]


def validate_attachment_receipts(expected: list[dict[str, Any]], value: Any,
                                 issue_id: str, *, complete: bool, path: str) -> None:
    receipts = expect_list(value, path)
    by_id = {row["evidence_id"]: row for row in expected}
    seen: set[str] = set()
    attachment_ids: set[str] = set()
    for index, raw in enumerate(receipts):
        item_path = f"{path}[{index}]"
        row = expect_object(raw, item_path)
        expect_keys(row, item_path, required={"evidence_id", "filename", "caption", "sha256",
                    "size", "mime_type", "attachment_id", "issue_id", "verification"})
        source = by_id.get(row["evidence_id"])
        if source is None or row["evidence_id"] in seen:
            fail("unexpected or duplicate screenshot receipt", item_path)
        if any(row[key] != source[key] for key in ("filename", "caption", "sha256", "mime_type")):
            fail("attachment receipt differs from the reviewed screenshot", item_path)
        if (row["issue_id"] != issue_id or row["verification"] != "jira-metadata"
                or not isinstance(row["attachment_id"], str)
                or not re.fullmatch(r"[1-9][0-9]*", row["attachment_id"])
                or row["attachment_id"] in attachment_ids
                or type(row["size"]) is not int or not 0 < row["size"] <= 20 * 1024 * 1024):
            fail("invalid Jira attachment metadata verification", item_path)
        seen.add(row["evidence_id"])
        attachment_ids.add(row["attachment_id"])
    if complete and seen != set(by_id):
        fail("successful Jira delivery requires every selected screenshot receipt", path)
