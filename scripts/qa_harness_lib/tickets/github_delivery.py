"""GitHub creator transport with durable create/edit reconciliation."""
from __future__ import annotations

import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
from typing import Any, Callable

from ..core import HarnessError, atomic_write_json, document_digest, fail
from .github_attachments import (
    append_screenshots, image_receipts, saved_assets, validate_action_bundle, verify_action_screenshots, verify_issue,
)
from .targets import ticket_url_matches_target


class GitHub:
    def __init__(self, *, saved_login: bool = False):
        self.environment = os.environ.copy()
        if saved_login:
            self.environment.pop("GH_TOKEN", None)
            self.environment.pop("GITHUB_TOKEN", None)

    def run(self, arguments: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["gh", *arguments], env=self.environment, cwd=cwd, capture_output=True,
                              text=True, check=False, timeout=120)

    def json(self, arguments: list[str]) -> Any:
        result = self.run(arguments)
        if result.returncode:
            fail("GitHub read failed; check repository access and authentication", "github-delivery:$")
        return json.loads(result.stdout)

    def issue(self, repo: str, url: str) -> dict[str, Any]:
        return self.json(["issue", "view", url, "--repo", repo, "--json", "number,title,body,url,labels,state"])


def publish(action: dict[str, Any], bundle: dict[str, Any], state_path: Path, *,
            client: GitHub, revalidate: Callable[[], None], preflight: bool = False) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Publish only the current selected bundle. A pending write is never blindly repeated."""
    payload = action["provider_payload"]
    if action["selected_action"] != "FILE" or payload["provider"] != "github":
        fail("GitHub publishing requires a selected GitHub FILE action", "github-delivery:$")
    files = validate_action_bundle(payload, bundle)
    repo = f"{payload['target']['owner']}/{payload['target']['repo']}"
    binding = document_digest({"target": payload["target"], "tracking_key": payload["tracking_key"]})
    state_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = state_path.with_name(state_path.name + ".lock")
    if state_path.is_symlink() or lock_path.is_symlink():
        fail("GitHub delivery state and lock must not be symlinks", "github-delivery:$")
    with lock_path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            fail("another GitHub delivery owns this state", "github-delivery:$")
        state = json.loads(state_path.read_text()) if state_path.exists() else {
            "version": "github-delivery/v1", "binding": binding, "issue_url": None, "pending": False,
        }
        if state.get("version") != "github-delivery/v1" or state.get("binding") != binding:
            fail("GitHub delivery state belongs to another destination or finding", "github-delivery:$")
        return _publish_locked(action, bundle, files, repo, state, state_path, client, revalidate, preflight)


def _publish_locked(action: dict[str, Any], bundle: dict[str, Any], files: list[dict[str, Any]], repo: str,
                    state: dict[str, Any], state_path: Path, client: GitHub,
                    revalidate: Callable[[], None], preflight: bool) -> tuple[dict[str, Any], dict[str, Any] | None]:
    payload = action["provider_payload"]
    operation = action["provider_operation"]
    result: dict[str, Any] = {"tracking_key": payload["tracking_key"], "ticket_action_digest": document_digest(action),
                              "status": "failed", "verified": False}
    issue = None
    try:
        revalidate()
        for command in ("create", "edit"):
            help_result = client.run(["issue", command, "--help"])
            if help_result.returncode or "--attach" not in help_result.stdout:
                fail("GitHub CLI with issue create/edit --attach support is required", "github-delivery:$")
        access = client.json(["repo", "view", repo, "--json", "nameWithOwner,hasIssuesEnabled,viewerPermission"])
        if (access["nameWithOwner"].casefold() != repo.casefold() or not access["hasIssuesEnabled"]
                or access["viewerPermission"] not in {"WRITE", "MAINTAIN", "ADMIN"}):
            fail("GitHub screenshots require push access and enabled issues", "github-delivery:$")
        labels = client.json(["label", "list", "--repo", repo, "--limit", "1000", "--json", "name"])
        if set(payload.get("requested_labels", [])) - {row["name"] for row in labels}:
            fail("requested GitHub label is unavailable", "github-delivery:$")
        url = state.get("issue_url") or payload.get("url")
        if not url:
            candidates = client.json(["issue", "list", "--repo", repo, "--state", "all", "--limit", "100",
                                      "--search", f'"Tracking key: {payload["tracking_key"]}" in:body',
                                      "--json", "number,title,body,url,labels,state"])
            exact = [row for row in candidates if payload["tracking_key"] in row["body"]]
            if len(exact) == 1 and state["pending"]:
                url = exact[0]["url"]
                state["issue_url"] = url
                atomic_write_json(state_path, state)
            elif exact:
                fail("GitHub match appeared after selection; refresh the tracker scan before filing", "github-delivery:$")
        if url:
            issue = client.issue(repo, url)
            result.update(url=issue["url"], external_id=str(issue["number"]), status="partial")
            verify_issue(payload, issue)
            if operation == "create" and issue["title"] != payload["title"]:
                fail("GitHub title does not match the selected title", "github-delivery:$")
            saved, missing = saved_assets(issue["body"], files)
            result["github_attachment_receipts"] = image_receipts(saved, issue)
            state["images"] = {row["evidence_id"]: row for row in result["github_attachment_receipts"]}
            atomic_write_json(state_path, state)
            if not missing:
                expected = state.get("expected_body") if state.get("pending") or operation == "create" else None
                receipts = verify_action_screenshots(payload, bundle, issue, expected_body=expected)
                state["pending"] = False
                atomic_write_json(state_path, state)
                result.update(status="created" if operation == "create" else "reused", verified=True,
                              github_attachment_receipts=receipts, applied_labels=[row["name"] for row in issue["labels"]])
                return result, issue
            if state["pending"]:
                fail("an earlier GitHub upload is still uncertain; reconcile without resending", "github-delivery:$")
            body = append_screenshots(issue["body"], missing)
        else:
            if state["pending"]:
                fail("an earlier GitHub create is still uncertain; reconcile without creating another issue", "github-delivery:$")
            missing = files
            body = payload["body_markdown"]
        if preflight:
            return {"status": "ready", "verified": False, "tracking_key": payload["tracking_key"]}, issue
        stage_dir = Path(files[0]["path"]).parent
        if any(Path(row["path"]).parent != stage_dir for row in files):
            fail("GitHub screenshots must share one staging directory", "github-delivery:$")
        body_path = stage_dir / "github-body.md"
        if body_path.is_symlink() or body_path.resolve() == state_path.resolve():
            fail("GitHub body file must be distinct from state and cannot be a symlink", "github-delivery:$")
        body_path.write_text(body, encoding="utf-8")
        argv = ["issue", "edit", issue["url"]] if issue else ["issue", "create", "--title", payload["title"]]
        argv += ["--repo", repo, "--body-file", str(body_path)]
        if not issue:
            for label in payload.get("requested_labels", []):
                argv += ["--label", label]
        for row in missing:
            argv += ["--attach", "./" + row["filename"]]
        revalidate()
        validate_action_bundle(payload, bundle)
        if issue and client.issue(repo, issue["url"]) != issue:
            fail("GitHub issue changed before the evidence edit; refresh read-back", "github-delivery:$")
        state.update(pending=True, expected_body=body, issue_url=issue["url"] if issue else None)
        atomic_write_json(state_path, state)
        completed = client.run(argv, cwd=stage_dir)
        if not issue:
            urls = re.findall(r"https://github\.com/[^\s]+/issues/[0-9]+", completed.stdout)
            if len(urls) != 1 or not ticket_url_matches_target(urls[0], urls[0].rsplit("/", 1)[-1], payload["target"]):
                fail("GitHub create outcome is uncertain; retain this state and reconcile", "github-delivery:$")
            state["issue_url"] = urls[0]
            atomic_write_json(state_path, state)
        result.update(url=state["issue_url"], external_id=state["issue_url"].rsplit("/", 1)[-1], status="partial")
        issue = client.issue(repo, state["issue_url"])
        verify_issue(payload, issue)
        saved, _ = saved_assets(issue["body"], files)
        result["github_attachment_receipts"] = image_receipts(saved, issue)
        state["images"] = {row["evidence_id"]: row for row in result["github_attachment_receipts"]}
        atomic_write_json(state_path, state)
        receipts = verify_action_screenshots(payload, bundle, issue, expected_body=body)
        if operation == "create" and issue["title"] != payload["title"]:
            fail("GitHub title does not match the selected title", "github-delivery:$")
        state["pending"] = False
        atomic_write_json(state_path, state)
        result.update(status="created" if operation == "create" else "reused", verified=True,
                      github_attachment_receipts=receipts, applied_labels=[row["name"] for row in issue["labels"]])
        return result, issue
    except (HarnessError, OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        if state.get("issue_url") and "url" not in result:
            result.update(url=state["issue_url"], external_id=state["issue_url"].rsplit("/", 1)[-1], status="partial")
        result["message"] = str(exc) if isinstance(exc, HarnessError) else f"GitHub delivery interrupted: {type(exc).__name__}; retain state and reconcile"
        return result, issue
