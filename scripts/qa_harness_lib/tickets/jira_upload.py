"""Invoke QA Team's Jira attachment transport for an authorized screenshot action."""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
from typing import Any

from ..core import fail, read_json
from . import jira_attachment_files
from .jira_attachments import validate_action_bundle, verify_action_screenshots


def upload_action_screenshots(action: dict[str, Any], args: Any) -> dict[str, Any]:
    """Caller must validate the action against all current QA authority first."""
    payload = action["provider_payload"]
    if (action["selected_action"] != "FILE" or payload.get("provider") != "jira"
            or action["provider_operation"] not in {"create", "reuse"} or not payload.get("jira_attachments")):
        fail("API upload requires a current Jira FILE action with selected screenshots", "jira-upload:$")
    validate_action_bundle(payload, read_json(args.attachment_bundle))
    target = payload["target"]
    prefix = f"{target['site_url']}/browse/{target['project_key']}-"
    if (not args.issue_url.startswith(prefix) or not re.fullmatch(r"[1-9][0-9]*", args.issue_url[len(prefix):])
            or not re.fullmatch(r"[1-9][0-9]*", args.issue_id)):
        fail("upload issue must belong to the selected Jira destination", "jira-upload:$")
    if action["provider_operation"] == "reuse" and args.issue_url != payload["url"]:
        fail("upload issue differs from the selected reuse match", "jira-upload:$")
    script = Path(jira_attachment_files.__file__).resolve().with_name("jira_attachment_transport.py")
    command = [sys.executable, "-B", str(script), "preflight" if args.preflight else "upload",
               "--issue-url", args.issue_url, "--issue-id", args.issue_id,
               "--project-id", target["project_id"], "--issue-type-id", target["issue_type_id"],
               "--tracking-key", payload["tracking_key"], "--bundle", str(args.attachment_bundle),
               "--state", str(args.state), "--out", str(args.out), "--issue-out", str(args.issue_out)]
    if args.api_gateway:
        command.extend(["--cloud-id", target["cloud_id"]])
    for label in sorted(set(payload.get("requested_labels", []))):
        command.extend(["--required-label", label])
    for field in sorted(payload.get("jira_fields", {})):
        command.extend(["--field", field])
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode:
        # The transport persists sanitized failure and attempted-upload state. Never retry here.
        fail("Jira API upload incomplete; inspect its result/state and record partial for the known issue", "jira-upload:$")
    result = read_json(args.out)
    if result.get("complete"):
        verify_action_screenshots(payload, read_json(args.attachment_bundle), read_json(args.issue_out))
    return result
