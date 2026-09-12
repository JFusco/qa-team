#!/usr/bin/env python3
"""Prepare screenshots and reconcile Jira attachment metadata; never performs network I/O."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
from pathlib import Path
from typing import Any

VERSION = "jira-screenshots-v1"
MAX_BYTES = 20 * 1024 * 1024


def attachment_name(evidence_id: str, sha256: str, extension: str = "png") -> str:
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", evidence_id):
        raise ValueError("Screenshot evidence_id must be a short stable identifier")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", sha256):
        raise ValueError("Screenshot requires a SHA-256 content digest")
    if extension not in {"png", "jpg", "webp"}:
        raise ValueError("Only PNG, JPEG, and WebP screenshots are supported")
    return f"qa-{evidence_id}-{sha256[7:]}.{extension}"


def screenshot_bytes(path: Path, max_bytes: int = MAX_BYTES) -> tuple[bytes, str, str]:
    if not 0 < max_bytes <= MAX_BYTES:
        raise ValueError("Screenshot size limit must be between 1 byte and 20 MiB")
    if not path.is_file() or path.stat().st_size > max_bytes:
        raise ValueError("Screenshot is missing, is not a file, or exceeds the size limit")
    with path.open("rb") as stream:
        data = stream.read(max_bytes + 1)
    if not data or len(data) > max_bytes:
        raise ValueError("Screenshot is empty or exceeds the size limit")
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        extension, mime = "png", "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        extension, mime = "jpg", "image/jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        extension, mime = "webp", "image/webp"
    else:
        raise ValueError("File is not a supported screenshot image")
    suffixes = {"png": {".png"}, "jpg": {".jpg", ".jpeg"}, "webp": {".webp"}}
    if path.suffix.lower() not in suffixes[extension]:
        raise ValueError("Screenshot extension does not match its image signature")
    return data, extension, mime


def stage_screenshots(sources: list[dict[str, Any]], out_dir: Path, *,
                      root: Path | None = None, max_bytes: int = MAX_BYTES) -> dict[str, Any]:
    """Stage only explicitly listed, reviewed images; bind exact bytes before upload."""
    prepared: list[tuple[dict[str, Any], bytes]] = []
    seen: set[str] = set()
    for source in sorted(sources, key=lambda row: row["evidence_id"]):
        if source.get("redaction_status") != "reviewed-safe":
            raise ValueError("Each screenshot must be visually reviewed and marked reviewed-safe")
        caption = source.get("caption")
        if not isinstance(caption, str) or not caption.strip():
            raise ValueError("Each screenshot needs a factual caption")
        path = Path(source["path"])
        if root is not None:
            if path.is_absolute() or ".." in path.parts:
                raise ValueError("QA screenshots must use paths inside the artifacts root")
            path = (root.resolve() / path).resolve()
            if not path.is_relative_to(root.resolve()):
                raise ValueError("QA screenshot resolves outside the artifacts root")
        elif not path.is_absolute():
            raise ValueError("Standalone screenshots require absolute source paths")
        data, extension, mime = screenshot_bytes(path, max_bytes)
        sha = "sha256:" + hashlib.sha256(data).hexdigest()
        if source.get("sha256", sha) != sha:
            raise ValueError("Screenshot bytes changed since capture/review")
        name = attachment_name(source["evidence_id"], sha, extension)
        if source.get("filename", name) != name or name in seen:
            raise ValueError("Conflicting or duplicate screenshot identity")
        seen.add(name)
        row = {"evidence_id": source["evidence_id"], "filename": name,
               "caption": caption, "sha256": sha, "size": len(data), "mime_type": mime,
               "path": str(out_dir.resolve() / name)}
        prepared.append((row, data))
    out_dir.mkdir(parents=True, exist_ok=True)
    for row, data in prepared:
        destination = Path(row["path"])
        if destination.is_symlink():
            raise ValueError("Staged screenshot cannot be a symlink")
        try:
            with destination.open("xb") as stream:
                stream.write(data)
        except FileExistsError:
            if destination.read_bytes() != data:
                raise ValueError("Staging filename already contains different bytes") from None
    return {"version": VERSION, "files": [row for row, _ in prepared]}


def verify_staged(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    if bundle.get("version") != VERSION or not isinstance(bundle.get("files"), list):
        raise ValueError("Unsupported screenshot bundle")
    seen: set[str] = set()
    for row in bundle["files"]:
        data, extension, mime = screenshot_bytes(Path(row["path"]))
        sha = "sha256:" + hashlib.sha256(data).hexdigest()
        if (row["sha256"] != sha or row["size"] != len(data) or row["mime_type"] != mime
                or row["filename"] != attachment_name(row["evidence_id"], sha, extension)
                or row["filename"] in seen):
            raise ValueError("Staged screenshot no longer matches its reviewed bundle")
        seen.add(row["filename"])
    return bundle["files"]


def reconcile(bundle: dict[str, Any], issue: dict[str, Any]) -> dict[str, Any]:
    """No match permits an initial upload; an uncertain upload always requires a new read."""
    files = verify_staged(bundle)
    attachments = issue.get("fields", {}).get("attachment")
    if not isinstance(attachments, list):
        raise ValueError("Issue read-back must explicitly include the complete attachment field")
    if not re.fullmatch(r"[1-9][0-9]*", str(issue.get("id", ""))):
        raise ValueError("Issue read-back needs a numeric Jira issue ID")
    pending, verified = [], []
    for row in files:
        matches = [item for item in attachments if item.get("filename") == row["filename"]]
        if not matches:
            pending.append(row)
            continue
        if len(matches) != 1:
            raise ValueError("Ambiguous duplicate attachment filename; hold for reconciliation")
        match = matches[0]
        if (match.get("size") != row["size"] or match.get("mimeType") != row["mime_type"]
                or not re.fullmatch(r"[1-9][0-9]*", str(match.get("id", "")))):
            raise ValueError("Attachment filename exists with conflicting metadata; do not upload again")
        verified.append({key: row[key] for key in (
            "evidence_id", "filename", "caption", "sha256", "size", "mime_type"
        )} | {"attachment_id": str(match["id"]), "issue_id": str(issue["id"]),
             "verification": "jira-metadata"})
    return {"version": VERSION, "complete": not pending, "pending": pending, "verified": verified}


def evidence_description(description: dict[str, Any], files: list[dict[str, Any]]) -> dict[str, Any]:
    """Append deterministic filename/caption bullets without changing other rich nodes."""
    result = copy.deepcopy(description)
    nodes = result.get("content", [])
    positions = [i for i, node in enumerate(nodes) if node.get("type") == "heading"
                 and node.get("attrs", {}).get("level") == 2
                 and node.get("content") == [{"type": "text", "text": "Evidence"}]]
    if len(positions) != 1:
        raise ValueError("Description needs exactly one Evidence H2 section")
    start = positions[0] + 1
    end = next((i for i in range(start, len(nodes)) if nodes[i].get("type") == "heading"
                and nodes[i].get("attrs", {}).get("level") == 2), len(nodes))
    existing = json.dumps(nodes[start:end], sort_keys=True)
    additions = []
    for row in sorted(files, key=lambda item: item["evidence_id"]):
        if row["filename"] in existing:
            continue
        additions.append({"type": "listItem", "content": [{"type": "paragraph", "content": [
            {"type": "text", "text": row["filename"], "marks": [{"type": "strong"}]},
            {"type": "text", "text": " — " + row["caption"]},
        ]}]})
    if additions:
        nodes.insert(end, {"type": "bulletList", "content": additions})
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare")
    prepare.add_argument("--sources", type=Path, required=True)
    prepare.add_argument("--stage-dir", type=Path, required=True)
    prepare.add_argument("--artifacts-root", type=Path)
    prepare.add_argument("--max-bytes", type=int, default=MAX_BYTES)
    check = sub.add_parser("reconcile")
    check.add_argument("--bundle", type=Path, required=True)
    check.add_argument("--issue", type=Path, required=True)
    enrich = sub.add_parser("description")
    enrich.add_argument("--bundle", type=Path, required=True)
    enrich.add_argument("--description", type=Path, required=True)
    for command in (prepare, check, enrich):
        command.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            result = stage_screenshots(json.loads(args.sources.read_text()), args.stage_dir,
                                       root=args.artifacts_root, max_bytes=args.max_bytes)
        else:
            bundle = json.loads(args.bundle.read_text())
            if args.command == "reconcile":
                result = reconcile(bundle, json.loads(args.issue.read_text()))
            else:
                result = evidence_description(json.loads(args.description.read_text()), verify_staged(bundle))
        args.out.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Screenshot preparation failed: {exc}\n")


if __name__ == "__main__":
    main()
