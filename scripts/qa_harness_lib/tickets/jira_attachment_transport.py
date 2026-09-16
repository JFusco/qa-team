#!/usr/bin/env python3
"""Upload a QA-reviewed screenshot bundle through Jira REST with reconciliation."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile
from typing import Any

try:
    from .jira_attachment_api import JiraApi, JiraApiError, issue_destination, numeric_id
    from .jira_attachment_files import reconcile, screenshot_bytes, verify_staged
except ImportError:  # Direct script execution from this directory.
    from jira_attachment_api import JiraApi, JiraApiError, issue_destination, numeric_id
    from jira_attachment_files import reconcile, screenshot_bytes, verify_staged

STATE_VERSION = "jira-api-upload-v2"
IDENTITY_FIELDS = {"project", "issuetype", "summary", "description", "labels", "attachment", "status"}


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError("Upload artifacts cannot be symlinks")
    temporary: str | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as stream:
            temporary = stream.name
            json.dump(value, stream, indent=2, sort_keys=True, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary and Path(temporary).exists():
            Path(temporary).unlink()


def binding(identity: dict[str, Any], files: list[dict[str, Any]]) -> str:
    payload = {"identity": identity}
    return "sha256:" + hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def upload_state(path: Path, fingerprint: str, files: list[dict[str, Any]]) -> dict[str, Any]:
    if path.is_symlink():
        raise ValueError("Upload state cannot be a symlink")
    selected = {row["filename"]: {key: value for key, value in row.items() if key != "path"}
                for row in files}
    if not path.exists():
        return {"version": STATE_VERSION, "binding": fingerprint, "files": selected, "attempts": {}}
    state = json.loads(path.read_text())
    if (not isinstance(state, dict) or set(state) != {"version", "binding", "files", "attempts"}
            or state["version"] != STATE_VERSION or state["binding"] != fingerprint
            or not isinstance(state["attempts"], dict) or not isinstance(state["files"], dict)):
        raise ValueError("Upload state is invalid or belongs to a different issue/bundle")
    if any(selected.get(name) != row for name, row in state["files"].items()):
        raise ValueError("A newer bundle must retain every earlier selected file unchanged")
    state["files"] = selected
    filenames = set(selected)
    if any(name not in filenames or status not in {"attempting", "submitted", "rejected", "verified"}
           for name, status in state["attempts"].items()):
        raise ValueError("Upload state contains an unknown file or outcome")
    return state


def verified_issue(client: JiraApi, identity: dict[str, Any], fields: list[str]) -> dict[str, Any]:
    issue = client.read_issue(identity["issue_id"], fields)
    actual = issue["fields"]
    if (str(issue.get("id")) != identity["issue_id"] or issue.get("key") != identity["issue_key"]
            or str(actual.get("project", {}).get("id")) != identity["project_id"]
            or str(actual.get("issuetype", {}).get("id")) != identity["issue_type_id"]):
        raise ValueError("Jira read-back differs from the authorized issue/project/type identity")
    key = identity.get("tracking_key")
    if set(identity.get("required_labels", [])) - set(actual.get("labels", [])):
        raise ValueError("Jira issue is missing required labels")
    if key and (key not in actual.get("labels", [])
                or f"Tracking key: {key}" not in json.dumps(actual.get("description"))
                or actual.get("status", {}).get("statusCategory", {}).get("key") not in {"new", "indeterminate"}):
        raise ValueError("Jira issue must retain its exact tracking marker and open state")
    return issue


def upload(client: JiraApi, identity: dict[str, Any], bundle: dict[str, Any], state_path: Path,
           *, execute: bool, fields: list[str]) -> tuple[dict[str, Any], dict[str, Any]]:
    files = verify_staged(bundle)
    if not files:
        raise ValueError("No screenshots were selected")
    state = upload_state(state_path, binding(identity, files), files)
    client.authenticate()
    issue = verified_issue(client, identity, fields)
    result = reconcile(bundle, issue)
    created: list[str] = []
    reused = [row["attachment_id"] for row in result["verified"]]
    if result["pending"]:
        limit = client.upload_limit(identity["issue_id"])
        if any(row["size"] > limit for row in result["pending"]):
            raise ValueError("A selected screenshot exceeds this Jira site's upload limit")
    held = [row["filename"] for row in result["pending"]
            if state["attempts"].get(row["filename"]) in {"attempting", "submitted", "verified"}]
    if held:
        return ({**result, "status": "partial", "message": "A prior upload is unresolved or a verified file disappeared; do not resend",
                 "held": held, "created_attachment_ids": created, "reused_attachment_ids": reused}, issue)
    if not execute:
        return ({**result, "status": "complete" if result["complete"] else "ready",
                 "created_attachment_ids": created, "reused_attachment_ids": reused}, issue)
    for row in result["pending"]:
        # Re-read before each POST, including after another file was sent.
        issue = verified_issue(client, identity, fields)
        current = reconcile(bundle, issue)
        already = next((item for item in current["verified"] if item["filename"] == row["filename"]), None)
        if already:
            state["attempts"][row["filename"]] = "verified"
            write_json(state_path, state)
            reused.append(already["attachment_id"])
            continue
        data, _, mime = screenshot_bytes(Path(row["path"]))
        if ("sha256:" + hashlib.sha256(data).hexdigest() != row["sha256"]
                or len(data) != row["size"] or mime != row["mime_type"]):
            raise ValueError("Screenshot changed immediately before its upload")
        state["attempts"][row["filename"]] = "attempting"
        write_json(state_path, state)
        error: JiraApiError | None = None
        try:
            client.upload_image(identity["issue_id"], row["filename"], row["mime_type"], data)
            state["attempts"][row["filename"]] = "submitted"
        except JiraApiError as exc:
            error = exc
            if exc.status in {400, 401, 403, 404, 413, 415, 429}:
                state["attempts"][row["filename"]] = "rejected"
        write_json(state_path, state)
        issue = verified_issue(client, identity, fields)
        current = reconcile(bundle, issue)
        saved = next((item for item in current["verified"] if item["filename"] == row["filename"]), None)
        if saved is None:
            return ({**current, "status": "partial", "message": str(error) if error else "Upload was accepted but is not verified; do not resend",
                     "created_attachment_ids": created, "reused_attachment_ids": reused}, issue)
        state["attempts"][row["filename"]] = "verified"
        write_json(state_path, state)
        created.append(saved["attachment_id"])
    issue = verified_issue(client, identity, fields)
    result = reconcile(bundle, issue)
    for row in result["verified"]:
        state["attempts"][row["filename"]] = "verified"
    write_json(state_path, state)
    return ({**result, "status": "complete" if result["complete"] else "partial",
             "created_attachment_ids": created, "reused_attachment_ids": reused}, issue)


def artifact_paths(args: argparse.Namespace, bundle: dict[str, Any]) -> None:
    inputs = {args.bundle.resolve(), *(Path(row["path"]).resolve() for row in verify_staged(bundle))}
    outputs = [args.state, args.out, args.issue_out, args.state.with_name(args.state.name + ".lock")]
    resolved = [path.resolve() for path in outputs]
    if (len(set(resolved)) != len(resolved) or inputs.intersection(resolved)
            or any(path.is_symlink() for path in outputs)):
        raise ValueError("Upload state, outputs, lock, and input files must have distinct non-symlink paths")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("preflight", "upload"))
    parser.add_argument("--issue-url", required=True)
    parser.add_argument("--issue-id", required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--issue-type-id", required=True)
    parser.add_argument("--tracking-key")
    parser.add_argument("--required-label", action="append", default=[])
    parser.add_argument("--cloud-id", help="Use the Atlassian API gateway for a scoped API token")
    parser.add_argument("--field", action="append", default=[])
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--issue-out", type=Path, required=True)
    args = parser.parse_args()
    paths_valid = False
    try:
        site, key = issue_destination(args.issue_url)
        identity = {"site": site, "issue_key": key, "issue_id": numeric_id(args.issue_id),
                    "project_id": numeric_id(args.project_id), "issue_type_id": numeric_id(args.issue_type_id),
                    "tracking_key": args.tracking_key, "cloud_id": args.cloud_id,
                    "required_labels": sorted(set(args.required_label))}
        bundle = json.loads(args.bundle.read_text())
        artifact_paths(args, bundle)
        paths_valid = True
        client = JiraApi.from_environment(site, cloud_id=args.cloud_id)
        args.state.parent.mkdir(parents=True, exist_ok=True)
        lock_path = args.state.with_name(args.state.name + ".lock")
        descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result, issue = upload(client, identity, bundle, args.state,
                                   execute=args.operation == "upload", fields=sorted(IDENTITY_FIELDS | set(args.field)))
        write_json(args.issue_out, issue)
        result.update({"issue_url": args.issue_url, "issue_id": args.issue_id, "transport": "jira-rest-api"})
        write_json(args.out, result)
        print(json.dumps({"status": result["status"], "issue": key, "created_attachment_ids": result["created_attachment_ids"],
                          "reused_attachment_ids": result["reused_attachment_ids"], "output": str(args.out)}))
        return 0 if result["status"] in {"complete", "ready"} else 1
    except (JiraApiError, ValueError, OSError, KeyError, TypeError) as exc:
        # Never include HTTP response bodies, authentication headers, or environment values.
        message = str(exc) if isinstance(exc, (JiraApiError, ValueError)) else "Local upload artifacts are invalid or unavailable"
        failure = {"status": "blocked", "complete": False, "message": message,
                   "transport": "jira-rest-api", "issue_url": args.issue_url, "issue_id": args.issue_id}
        if paths_valid:
            try:
                write_json(args.out, failure)
                write_json(args.issue_out, {"error": "No final issue read-back; reconcile before recording delivery"})
            except OSError:
                pass
        print(json.dumps(failure))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
