"""Validate the standalone formatter's vendored source and provenance."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

REPOSITORY = "https://github.com/JFusco/jira-ticket-creator"


def verify_formatter(root: Path | None = None) -> dict:
    directory = root or Path(__file__).resolve().parent
    source = directory / "jira_format.py"
    pin = json.loads((directory / "jira_format.pin.json").read_text(encoding="utf-8"))
    if (not isinstance(pin, dict) or set(pin) != {"repository", "commit", "formatVersion", "sha256"}
            or pin.get("repository") != REPOSITORY
            or not re.fullmatch(r"[0-9a-f]{40}", str(pin.get("commit", "")))
            or pin.get("formatVersion") != "jira-ticket-v1"
            or not re.fullmatch(r"[0-9a-f]{64}", str(pin.get("sha256", "")))
            or source.is_symlink()
            or hashlib.sha256(source.read_bytes()).hexdigest() != pin["sha256"]):
        raise ValueError("Jira formatter differs from its committed standalone pin")
    return pin
