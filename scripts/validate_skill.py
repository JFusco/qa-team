#!/usr/bin/env python3
"""Validate qa-team structure and authoring invariants without third-party packages."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
XML_TAG_RE = re.compile(r"</?[A-Za-z][^>]*>")


def frontmatter(skill_text: str) -> dict[str, str]:
    lines = skill_text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter is not closed") from exc
    values: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"unsupported frontmatter line: {line}")
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    errors: list[str] = []
    warnings: list[str] = []
    skill_path = root / "SKILL.md"

    try:
        skill_text = skill_path.read_text(encoding="utf-8")
        metadata = frontmatter(skill_text)
    except (OSError, ValueError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)], "warnings": []}, indent=2))
        return 3

    name = metadata.get("name", "")
    description = metadata.get("description", "")
    if not NAME_RE.fullmatch(name) or len(name) > 64:
        errors.append("name must be 1-64 lowercase letters, numbers, or single hyphens")
    if root.name != name and not (root / ".git").is_file():
        errors.append(f"skill directory '{root.name}' must match frontmatter name '{name}'")
    if not description or len(description) > 1024:
        errors.append("description must be 1-1024 characters")
    if "Use when" not in description:
        warnings.append("description should state when the skill applies")
    if "TODO" in skill_text:
        errors.append("SKILL.md contains TODO text")
    if XML_TAG_RE.search(skill_text):
        errors.append("SKILL.md contains XML-like tags")

    for raw_link in LINK_RE.findall(skill_text):
        link = raw_link.split("#", 1)[0]
        if "://" in link or link.startswith("#"):
            continue
        target = (root / link).resolve()
        if not target.exists():
            errors.append(f"missing linked resource: {raw_link}")
        try:
            target.relative_to(root.resolve())
        except ValueError:
            errors.append(f"linked resource escapes the skill root: {raw_link}")

    for markdown in sorted((root / "references").glob("*.md")):
        text = markdown.read_text(encoding="utf-8")
        lines = text.splitlines()
        if len(lines) > 100 and "## Contents" not in text:
            errors.append(f"{markdown.relative_to(root)} exceeds 100 lines without a Contents section")
        if "TODO" in text:
            errors.append(f"{markdown.relative_to(root)} contains TODO text")
        if XML_TAG_RE.search(text):
            errors.append(f"{markdown.relative_to(root)} contains XML-like tags")

    openai_path = root / "agents" / "openai.yaml"
    if not openai_path.exists():
        errors.append("agents/openai.yaml is missing")
    elif f"${name}" not in openai_path.read_text(encoding="utf-8"):
        errors.append("agents/openai.yaml default prompt does not reference the skill name")

    setup_path = root / "setup.sh"
    if not setup_path.is_file():
        errors.append("setup.sh is missing")
    elif not os.access(setup_path, os.X_OK):
        errors.append("setup.sh must be executable")

    evals_path = root / "evals" / "evals.json"
    triggers_path = root / "evals" / "trigger-evals.json"
    try:
        evals = json.loads(evals_path.read_text(encoding="utf-8"))
        if not isinstance(evals, dict) or set(evals) != {"skill_name", "evals"}:
            errors.append("evals/evals.json must contain exactly skill_name and evals")
        if evals.get("skill_name") != name:
            errors.append("evals/evals.json skill_name does not match frontmatter name")
        eval_rows = evals.get("evals", [])
        if not isinstance(eval_rows, list) or len(eval_rows) < 3:
            errors.append("evals/evals.json needs at least three realistic cases")
        else:
            seen_ids: set[int] = set()
            required = {"id", "prompt", "expected_output", "expectations"}
            allowed = required | {"files"}
            for index, row in enumerate(eval_rows):
                label = f"evals/evals.json evals[{index}]"
                if not isinstance(row, dict) or not required.issubset(row) or not set(row).issubset(allowed):
                    errors.append(
                        f"{label} must contain {sorted(required)} and only optional field 'files'"
                    )
                    continue
                eval_id = row["id"]
                if not isinstance(eval_id, int) or isinstance(eval_id, bool):
                    errors.append(f"{label}.id must be an integer")
                elif eval_id in seen_ids:
                    errors.append(f"{label}.id must be unique")
                else:
                    seen_ids.add(eval_id)
                for field in ("prompt", "expected_output"):
                    if not isinstance(row[field], str) or not row[field].strip():
                        errors.append(f"{label}.{field} must be a non-empty string")
                if "files" in row and (
                    not isinstance(row["files"], list)
                    or not all(isinstance(value, str) and value for value in row["files"])
                ):
                    errors.append(f"{label}.files must be a list of paths")
                if not isinstance(row["expectations"], list) or not row["expectations"] or not all(
                    isinstance(value, str) and value.strip() for value in row["expectations"]
                ):
                    errors.append(f"{label}.expectations must be a non-empty list of statements")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid evals/evals.json: {exc}")

    try:
        triggers = json.loads(triggers_path.read_text(encoding="utf-8"))
        positives = sum(item.get("should_trigger") is True for item in triggers)
        negatives = sum(item.get("should_trigger") is False for item in triggers)
        if positives < 8 or negatives < 8:
            errors.append("trigger evals need at least eight positive and eight near-miss negative cases")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid evals/trigger-evals.json: {exc}")

    result = {"valid": not errors, "errors": errors, "warnings": warnings}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if not errors else 3


if __name__ == "__main__":
    raise SystemExit(main())
