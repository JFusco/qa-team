"""Exact GitHub screenshot references, staging, and saved-body receipts."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..core import document_digest, expect_keys, expect_list, expect_object, fail
from .jira_attachment_files import stage_screenshots, verify_staged
from .rendering import md_escape
from .targets import ticket_url_matches_target

MAX_IMAGE_BYTES = 10 * 1024 * 1024
ASSET_RE = re.compile(r"https://github\.com/user-attachments/assets/[0-9a-fA-F-]{36}\Z")


def marker(row: dict[str, Any]) -> str:
    return f"<!-- qa-screenshot:{row['evidence_id']}:{row['sha256']} -->"


def image_reference(row: dict[str, Any], url: str | None = None) -> str:
    return f"![{md_escape(row['caption'])}]({url or './' + row['filename']})"


def append_screenshots(body: str, rows: list[dict[str, Any]]) -> str:
    return body + "".join(f"\n\n{marker(row)}\n{image_reference(row)}" for row in rows)


def stage_action_screenshots(payload: dict[str, Any], root: Path, out_dir: Path) -> dict[str, Any]:
    rows = payload.get("github_attachments", [])
    if payload.get("provider") != "github" or not rows:
        fail("action has no selected GitHub screenshots", "github-screenshots:$")
    if len(rows) > 50:
        fail("GitHub supports at most 50 attachments per command", "github-screenshots:$")
    try:
        bundle = stage_screenshots(rows, out_dir, root=root, max_bytes=MAX_IMAGE_BYTES)
        validate_action_bundle(payload, bundle)
        return bundle
    except (OSError, ValueError) as exc:
        fail(str(exc), "github-screenshots:$")


def validate_action_bundle(payload: dict[str, Any], bundle: dict[str, Any]) -> list[dict[str, Any]]:
    expected = payload.get("github_attachments", [])
    fields = ("evidence_id", "filename", "caption", "sha256", "mime_type")
    try:
        files = verify_staged(bundle)
    except (OSError, ValueError) as exc:
        fail(str(exc), "github-screenshots:$")
    if (not expected or len(files) > 50
            or [{key: row.get(key) for key in fields} for row in files]
            != [{key: row[key] for key in fields} for row in expected]):
        fail("staged screenshots differ from the selected GitHub action", "github-screenshots:$")
    if any(row["size"] > MAX_IMAGE_BYTES or row["mime_type"] != "image/png" for row in files):
        fail("QA GitHub screenshots must be PNG images no larger than 10 MiB", "github-screenshots:$")
    return files


def saved_assets(body: str, rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    saved, missing = [], []
    for row in rows:
        token = marker(row)
        if token not in body:
            missing.append(row)
            continue
        if body.count(token) != 1:
            fail("duplicate screenshot marker in saved issue", "github-screenshots:$")
        prefix = token + "\n![" + md_escape(row["caption"]) + "]("
        match = re.search(re.escape(prefix) + r"([^\n)]+)\)", body)
        if match is not None and match[1] == "./" + row["filename"]:
            missing.append(row)
            continue
        if match is None or not ASSET_RE.fullmatch(match[1]):
            fail("screenshot marker has no verified GitHub asset reference", "github-screenshots:$")
        saved.append({**row, "asset_url": match[1]})
    if len({row["asset_url"] for row in saved}) != len(saved):
        fail("different selected screenshots resolve to the same asset", "github-screenshots:$")
    return saved, missing


def verify_issue(payload: dict[str, Any], issue: dict[str, Any], *, expected_body: str | None = None) -> None:
    if not ticket_url_matches_target(issue["url"], str(issue["number"]), payload["target"]):
        fail("GitHub issue identity does not match the selected destination", "github-verify:$")
    if issue["state"].casefold() != "open":
        fail("GitHub issue is no longer open", "github-verify:$")
    if payload["tracking_key"] not in re.findall(r"^-? ?Tracking key: (qa-v1-[0-9a-f]{24})$", issue["body"], re.M):
        fail("GitHub issue does not contain the exact tracking marker", "github-verify:$")
    labels = {row["name"] for row in issue["labels"]}
    if set(payload.get("requested_labels", [])) - labels:
        fail("GitHub issue is missing requested labels", "github-verify:$")
    if "external_id" in payload and str(issue["number"]) != payload["external_id"]:
        fail("GitHub issue differs from the selected reuse identity", "github-verify:$")
    if expected_body is not None:
        saved, missing = saved_assets(issue["body"], payload.get("github_attachments", []))
        if missing:
            fail("requested GitHub screenshots are missing; record partial", "github-verify:$")
        for row in saved:
            expected_body = expected_body.replace(image_reference(row), image_reference(row, row["asset_url"]))
        if issue["body"] != expected_body:
            fail("saved GitHub body differs beyond attachment URL substitutions", "github-verify:$")


def verify_action_screenshots(payload: dict[str, Any], bundle: dict[str, Any], issue: dict[str, Any],
                              *, expected_body: str | None = None) -> list[dict[str, Any]]:
    files = validate_action_bundle(payload, bundle)
    verify_issue(payload, issue, expected_body=expected_body)
    saved, missing = saved_assets(issue["body"], files)
    if missing:
        fail("requested GitHub screenshots are missing; record partial", "github-verify:$")
    return image_receipts(saved, issue)


def image_receipts(saved: list[dict[str, Any]], issue: dict[str, Any]) -> list[dict[str, Any]]:
    return [{key: row[key] for key in ("evidence_id", "filename", "caption", "sha256", "size", "mime_type", "asset_url")}
            | {"issue_url": issue["url"], "verification": "github-body", "body_digest": document_digest(issue["body"])}
            for row in saved]


def validate_attachment_receipts(expected: list[dict[str, Any]], value: Any, issue_url: str,
                                 *, complete: bool, path: str) -> None:
    receipts = expect_list(value, path)
    by_id = {row["evidence_id"]: row for row in expected}
    seen, assets = set(), set()
    for index, raw in enumerate(receipts):
        row = expect_object(raw, f"{path}[{index}]")
        expect_keys(row, path, required={"evidence_id", "filename", "caption", "sha256", "size", "mime_type",
                                        "asset_url", "issue_url", "verification", "body_digest"})
        source = by_id.get(row["evidence_id"])
        if source is None or row["evidence_id"] in seen:
            fail("unexpected or duplicate GitHub screenshot receipt", path)
        if any(row[key] != source[key] for key in ("filename", "caption", "sha256", "mime_type")):
            fail("GitHub receipt differs from the selected image", path)
        if (row["issue_url"] != issue_url or row["verification"] != "github-body"
                or not isinstance(row["asset_url"], str) or not ASSET_RE.fullmatch(row["asset_url"])
                or row["asset_url"] in assets or type(row["size"]) is not int
                or not 0 < row["size"] <= MAX_IMAGE_BYTES
                or not isinstance(row["body_digest"], str)
                or not re.fullmatch(r"sha256:[0-9a-f]{64}", row["body_digest"])):
            fail("invalid GitHub screenshot verification", path)
        seen.add(row["evidence_id"])
        assets.add(row["asset_url"])
    if complete and seen != set(by_id):
        fail("successful GitHub delivery requires every selected screenshot receipt", path)
