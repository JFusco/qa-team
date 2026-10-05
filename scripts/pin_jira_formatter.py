#!/usr/bin/env python3
"""Copy exact committed formatter bytes without changing the upstream checkout."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

from qa_harness_lib.tickets.formatter_pin import REPOSITORY, verify_formatter


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", required=True, type=Path)
    parser.add_argument("--commit", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.commit):
        parser.error("--commit must be an exact full Git commit")
    resolved = subprocess.check_output(
        ["git", "rev-parse", f"{args.commit}^{{commit}}"], cwd=args.upstream, text=True).strip()
    if resolved != args.commit:
        parser.error("the supplied revision is not the exact commit")
    source = subprocess.check_output(
        ["git", "show", f"{args.commit}:scripts/jira_format.py"], cwd=args.upstream)
    versions = [node.value.value for node in ast.parse(source).body
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                and any(isinstance(target, ast.Name) and target.id == "FORMAT_VERSION" for target in node.targets)]
    if versions != ["jira-ticket-v1"]:
        parser.error("unsupported formatter contract")
    directory = Path(__file__).resolve().parent / "qa_harness_lib/tickets"
    path = directory / "jira_format.py"
    if path.is_symlink():
        path.unlink()
    path.write_bytes(source)
    pin = {"repository": REPOSITORY, "commit": args.commit,
           "formatVersion": versions[0], "sha256": hashlib.sha256(source).hexdigest()}
    (directory / "jira_format.pin.json").write_text(json.dumps(pin, indent=2) + "\n", encoding="utf-8")
    verify_formatter(directory)
    print(json.dumps(pin, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
