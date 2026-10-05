#!/usr/bin/env python3
"""Validate qa-team and repository-owned companion skill packages."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
XML_TAG_RE = re.compile(r"</?[A-Za-z][^>]*>")
URI_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
UI_FIELDS = ("display_name", "short_description", "default_prompt")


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
        if line[0].isspace():
            raise ValueError(f"unsupported nested frontmatter line: {line}")
        if ":" not in line:
            raise ValueError(f"unsupported frontmatter line: {line}")
        key, value = line.split(":", 1)
        key = key.strip()
        if key in values:
            raise ValueError(f"duplicate frontmatter key: {key}")
        values[key] = value.strip().strip('"').strip("'")
    return values


def openai_interface(text: str) -> tuple[dict[str, str], list[str]]:
    """Read required quoted scalars from one top-level interface mapping."""
    errors: list[str] = []
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line == "interface:"]
    if len(starts) != 1:
        return {}, ["agents/openai.yaml must contain exactly one top-level interface mapping"]

    values: dict[str, str] = {}
    seen: set[str] = set()
    for line in lines[starts[0] + 1 :]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            break
        match = re.match(r"^  ([A-Za-z_][A-Za-z0-9_-]*):\s*(.*?)\s*$", line)
        if not match or match.group(1) not in UI_FIELDS:
            continue
        key, raw_value = match.groups()
        if key in seen:
            errors.append(f"agents/openai.yaml interface.{key} is duplicated")
            continue
        seen.add(key)
        if (
            len(raw_value) < 2
            or raw_value[0] not in {'"', "'"}
            or raw_value[-1] != raw_value[0]
        ):
            errors.append(f"agents/openai.yaml interface.{key} must be a quoted string")
            continue
        value = raw_value[1:-1]
        if not value:
            errors.append(f"agents/openai.yaml interface.{key} must not be empty")
            continue
        values[key] = value

    for field in UI_FIELDS:
        if field not in seen:
            errors.append(f"agents/openai.yaml interface.{field} is missing")
    short_description = values.get("short_description", "")
    if short_description and not 25 <= len(short_description) <= 64:
        errors.append("agents/openai.yaml interface.short_description must be 25-64 characters")
    return values, errors


def validate_evals(
    skill_root: Path,
    name: str,
    errors: list[str],
    *,
    required: bool,
) -> None:
    evals_path = skill_root / "evals" / "evals.json"
    if not evals_path.exists():
        if required:
            errors.append("evals/evals.json is missing")
        return

    try:
        evals = json.loads(evals_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid evals/evals.json: {exc}")
        return

    if not isinstance(evals, dict):
        errors.append("evals/evals.json must be an object containing skill_name and evals")
        return
    if set(evals) != {"skill_name", "evals"}:
        errors.append("evals/evals.json must contain exactly skill_name and evals")
    if evals.get("skill_name") != name:
        errors.append("evals/evals.json skill_name does not match frontmatter name")

    eval_rows = evals.get("evals", [])
    if not isinstance(eval_rows, list) or len(eval_rows) < 3:
        errors.append("evals/evals.json needs at least three realistic cases")
        return

    seen_ids: set[int] = set()
    required_fields = {"id", "prompt", "expected_output", "expectations"}
    allowed_fields = required_fields | {"files"}
    for index, row in enumerate(eval_rows):
        label = f"evals/evals.json evals[{index}]"
        if (
            not isinstance(row, dict)
            or not required_fields.issubset(row)
            or not set(row).issubset(allowed_fields)
        ):
            errors.append(
                f"{label} must contain {sorted(required_fields)} and only optional field 'files'"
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
        if (
            not isinstance(row["expectations"], list)
            or not row["expectations"]
            or not all(
                isinstance(value, str) and value.strip() for value in row["expectations"]
            )
        ):
            errors.append(f"{label}.expectations must be a non-empty list of statements")


def validate_package(
    skill_root: Path,
    *,
    evals_required: bool = False,
    allow_worktree_name: bool = False,
    strict_reference_authoring: bool = False,
) -> tuple[list[str], list[str]]:
    """Return structural errors and warnings for one skill package."""
    errors: list[str] = []
    warnings: list[str] = []
    skill_path = skill_root / "SKILL.md"

    try:
        skill_text = skill_path.read_text(encoding="utf-8")
        metadata = frontmatter(skill_text)
    except (OSError, ValueError) as exc:
        return [str(exc)], warnings

    name = metadata.get("name", "")
    description = metadata.get("description", "")
    if set(metadata) != {"name", "description"}:
        errors.append("frontmatter must contain exactly name and description")
    if not NAME_RE.fullmatch(name) or len(name) > 64:
        errors.append("name must be 1-64 lowercase letters, numbers, or single hyphens")
    worktree_checkout = allow_worktree_name and (skill_root / ".git").is_file()
    if skill_root.name != name and not worktree_checkout:
        errors.append(f"skill directory '{skill_root.name}' must match frontmatter name '{name}'")
    if not description or len(description) > 1024:
        errors.append("description must be 1-1024 characters")
    if "Use when" not in description and "Use for" not in description:
        warnings.append("description should state when the skill applies")
    if "TODO" in skill_text:
        errors.append("SKILL.md contains TODO text")
    if XML_TAG_RE.search(skill_text):
        errors.append("SKILL.md contains XML-like tags")

    resolved_root = skill_root.resolve()
    for raw_link in LINK_RE.findall(skill_text):
        link = raw_link.split("#", 1)[0]
        if not link or URI_SCHEME_RE.match(link) or link.startswith("#"):
            continue
        target = (skill_root / link).resolve()
        try:
            target.relative_to(resolved_root)
        except ValueError:
            errors.append(f"linked resource escapes the skill root: {raw_link}")
            continue
        if not target.exists():
            errors.append(f"missing linked resource: {raw_link}")

    if strict_reference_authoring:
        references_root = skill_root / "references"
        for markdown in sorted(references_root.rglob("*.md")) if references_root.exists() else []:
            text = markdown.read_text(encoding="utf-8")
            relative = markdown.relative_to(skill_root)
            if len(text.splitlines()) > 100 and "## Contents" not in text:
                errors.append(f"{relative} exceeds 100 lines without a Contents section")
            if "TODO" in text:
                errors.append(f"{relative} contains TODO text")
            if XML_TAG_RE.search(text):
                errors.append(f"{relative} contains XML-like tags")

    openai_path = skill_root / "agents" / "openai.yaml"
    if not openai_path.exists():
        errors.append("agents/openai.yaml is missing")
    else:
        try:
            openai_text = openai_path.read_text(encoding="utf-8")
        except OSError as exc:
            errors.append(f"invalid agents/openai.yaml: {exc}")
        else:
            interface, interface_errors = openai_interface(openai_text)
            errors.extend(interface_errors)
            default_prompt = interface.get("default_prompt", "")
            if name and f"${name}" not in default_prompt:
                errors.append("agents/openai.yaml default prompt does not reference the skill name")

    validate_evals(skill_root, name, errors, required=evals_required)
    return errors, warnings


def validate_root_requirements(root: Path, errors: list[str]) -> None:
    setup_path = root / "setup.sh"
    if not setup_path.is_file():
        errors.append("setup.sh is missing")
    elif not os.access(setup_path, os.X_OK):
        errors.append("setup.sh must be executable")

    triggers_path = root / "evals" / "trigger-evals.json"
    try:
        triggers = json.loads(triggers_path.read_text(encoding="utf-8"))
        if not isinstance(triggers, list) or not all(isinstance(item, dict) for item in triggers):
            errors.append("evals/trigger-evals.json must be a list of objects")
            return
        positives = sum(item.get("should_trigger") is True for item in triggers)
        negatives = sum(item.get("should_trigger") is False for item in triggers)
        if positives < 8 or negatives < 8:
            errors.append("trigger evals need at least eight positive and eight near-miss negative cases")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid evals/trigger-evals.json: {exc}")


def qualify(package: Path, root: Path, messages: list[str]) -> list[str]:
    if package == root:
        return messages
    prefix = package.relative_to(root)
    return [f"{prefix}: {message}" for message in messages]


def main() -> int:
    from qa_harness_lib.tickets.formatter_pin import verify_formatter

    root = Path(__file__).resolve().parent.parent
    errors, warnings = validate_package(
        root,
        evals_required=True,
        allow_worktree_name=True,
        strict_reference_authoring=True,
    )
    validate_root_requirements(root, errors)
    try:
        verify_formatter()
    except (OSError, ValueError) as exc:
        errors.append(f"invalid Jira formatter pin: {exc}")

    skills_root = root / "skills"
    if skills_root.exists():
        for package in sorted(path for path in skills_root.iterdir() if path.is_dir()):
            if package.name.startswith("."):
                continue
            if not (package / "SKILL.md").is_file():
                errors.append(f"{package.relative_to(root)}: SKILL.md is missing")
                continue
            package_errors, package_warnings = validate_package(package)
            errors.extend(qualify(package, root, package_errors))
            warnings.extend(qualify(package, root, package_warnings))

    result = {"valid": not errors, "errors": errors, "warnings": warnings}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if not errors else 3


if __name__ == "__main__":
    raise SystemExit(main())
