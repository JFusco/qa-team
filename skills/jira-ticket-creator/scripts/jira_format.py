#!/usr/bin/env python3
"""Render the fixed Jira ticket template from facts; no network or QA dependency.

QA Team imports this same source through tickets/jira_format.py's relative
symlink. Standalone skills can copy this directory and run the CLI directly.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import re
from typing import Any

FORMAT_VERSION = "jira-ticket-v1"
SECTIONS = (
    "Steps to Reproduce", "Current Behavior", "Expected Behavior",
    "System Information", "Acceptance Criteria", "Evidence", "Additional Notes",
)
APPLICATION_FIELDS = (
    ("base_origin", "Base origin"), ("environment", "Environment"), ("build", "Build"),
    ("module", "Module"), ("workflow", "Workflow"), ("route_state", "Route/state"),
)
PROFILE_FIELDS = (
    ("browser", "Browser"), ("version", "Browser version"), ("os", "OS / architecture"),
    ("os_release", "OS release"), ("viewport", "Viewport (CSS pixels)"),
    ("screen", "Browser-reported screen (CSS pixels; may be emulated)"),
    ("device_scale_factor", "Device pixel ratio"), ("locale", "Locale"),
    ("timezone_id", "Timezone"), ("color_scheme", "Color scheme"),
    ("user_agent", "User agent"), ("system_info_source", "Source of system information"),
)
CONTEXT_FIELDS = (
    ("personas", "Personas"), ("roles", "QA roles"),
    ("feature_flags", "Feature flags"), ("test_data", "Test data"),
)
NOTE_FIELDS = (
    ("severity", "Severity"), ("confidence", "Confidence"), ("occurrence", "Occurrence"),
    ("workarounds", "Workaround"), ("related", "Related tickets"),
    ("anchors", "Anchors"), ("hypotheses", "Hypothesis (not confirmed)"),
    ("cleanup", "Cleanup"), ("affected_case_ids", "Affected case IDs"),
    ("regression_scope", "Regression scope"), ("retest_guidance", "Retest guidance"),
)
TRACE_FIELDS = (("qa_run", "QA run"), ("finding_key", "Finding key"), ("tracking_key", "Tracking key"))
LIST_FIELDS = (
    "impact", "preconditions", "steps", "current_behavior", "expected_behavior",
    "acceptance_criteria", "evidence",
)


def _object(value: Any, keys: set[str], path: str) -> dict[str, Any]:
    if not isinstance(value, dict) or value.keys() - keys:
        raise ValueError(f"{path} must be an object with only supported template keys")
    return value


def _string(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} must be a nonempty string")
    return value


def _strings(value: Any, path: str) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{path} must be a list of strings")
    return [_string(item, f"{path}[{index}]") for index, item in enumerate(value)]


def validate_content(content: Any) -> None:
    data = _object(content, {"description", "system_information", "notes", *LIST_FIELDS}, "ticket")
    _string(data.get("description"), "description")
    for key in LIST_FIELDS:
        _strings(data.get(key, []), key)
    system = _object(data.get("system_information", {}),
                     {"profiles", *(key for key, _ in APPLICATION_FIELDS + CONTEXT_FIELDS)}, "system_information")
    for key, _ in APPLICATION_FIELDS:
        if key in system:
            _string(system[key], key)
    for key, _ in CONTEXT_FIELDS:
        _strings(system.get(key, []), key)
    profiles = system.get("profiles", [])
    if not isinstance(profiles, list):
        raise ValueError("profiles must be a list")
    ids = []
    for profile in profiles:
        _object(profile, {"profile_id", *(key for key, _ in PROFILE_FIELDS)}, "profile")
        ids.append(_string(profile.get("profile_id"), "profile_id"))
        for key, _ in PROFILE_FIELDS:
            if key in profile:
                _string(profile[key], key)
    if len(ids) != len(set(ids)):
        raise ValueError("profile IDs must be unique")
    notes = _object(data.get("notes", {}), {key for key, _ in NOTE_FIELDS + TRACE_FIELDS}, "notes")
    for key, value in notes.items():
        if key in {name for name, _ in TRACE_FIELDS} or not isinstance(value, list):
            _string(value, key)
        else:
            _strings(value, key)


def text(value: str, *, bold: bool = False) -> dict[str, Any]:
    node: dict[str, Any] = {"type": "text", "text": value}
    if bold:
        node["marks"] = [{"type": "strong"}]
    return node


def paragraph(value: str, label: str = "") -> dict[str, Any]:
    # Preserve literal Markdown/HTML and multiline facts without interpreting them.
    content = [text(label + ":", bold=True)] if label else []
    for index, line in enumerate(value.split("\n")):
        if index:
            content.append({"type": "hardBreak"})
        if line:
            content.append(text((" " if label and index == 0 else "") + line))
    return {"type": "paragraph", "content": content}


def heading(value: str, level: int = 2) -> dict[str, Any]:
    return {"type": "heading", "attrs": {"level": level}, "content": [text(value)]}


def document(nodes: list[dict[str, Any]]) -> dict[str, Any]:
    return {"type": "doc", "version": 1, "content": copy.deepcopy(nodes)}


def items(values: list[str], *, ordered: bool = False) -> dict[str, Any]:
    result: dict[str, Any] = {
        "type": "orderedList" if ordered else "bulletList",
        "content": [{"type": "listItem", "content": [paragraph(value)]}
                    for value in values or ["Not recorded"]],
    }
    if ordered:
        result["attrs"] = {"order": 1}
    return result


def labeled_items(source: dict[str, Any], fields: tuple[tuple[str, str], ...]) -> dict[str, Any]:
    content = []
    for key, label in fields:
        value = source.get(key, "Not recorded")
        if isinstance(value, list):
            value = "; ".join(value) or "Not recorded"
        content.append({"type": "listItem", "content": [paragraph(value, label)]})
    return {"type": "bulletList", "content": content}


def system_nodes(system: dict[str, Any]) -> list[dict[str, Any]]:
    nodes = [heading("Application", 3), labeled_items(system, APPLICATION_FIELDS), heading("Browser Profiles", 3)]
    profiles = sorted(system.get("profiles", []), key=lambda item: item["profile_id"])
    for profile in profiles or [{"profile_id": "Not recorded"}]:
        nodes.extend([paragraph(profile["profile_id"], "Profile"), labeled_items(profile, PROFILE_FIELDS)])
    nodes.extend([heading("Test Context", 3), labeled_items(system, CONTEXT_FIELDS)])
    return nodes


def render_ticket(content: dict[str, Any]) -> dict[str, Any]:
    """Fixed section/label order; caller facts are never reordered or invented."""
    validate_content(content)
    steps = [heading("Preconditions", 3), items(content.get("preconditions", [])),
             heading("Reproduction Steps", 3), items(content.get("steps", []), ordered=True)]
    current = [items(content.get("current_behavior", []))]
    expected = [items(content.get("expected_behavior", []))]
    system = system_nodes(content.get("system_information", {}))
    notes = content.get("notes", {})
    note_nodes = [labeled_items(notes, NOTE_FIELDS)]
    # Exact full text markers remain contiguous for duplicate search/read-back.
    for key, label in TRACE_FIELDS:
        if key in notes:
            note_nodes.append(paragraph(f"{label}: {notes[key]}"))
    # Jira already labels this field Description; begin with its content.
    introduction = [paragraph(content["description"]),
                    {"type": "paragraph", "content": [text("Impact", bold=True)]},
                    items(content.get("impact", []))]
    sections = (
        steps, current, expected, system,
        [items(content.get("acceptance_criteria", []))], [items(content.get("evidence", []))], note_nodes,
    )
    description = document(introduction + [node for title, nodes in zip(SECTIONS, sections)
                                          for node in [heading(title), *nodes]])
    native = {name: document(nodes) for name, nodes in (
        ("steps_to_reproduce", steps), ("actual_behavior", current),
        ("expected_behavior", expected), ("system_information", system),
    )}
    return {"format_version": FORMAT_VERSION, "description": description, "native_fields": native,
            "description_markdown": markdown(description),
            "native_strings": {name: plain_text(doc) for name, doc in native.items()}}


def _inline(node: dict[str, Any], *, styled: bool) -> str:
    if node["type"] == "hardBreak":
        return "  \n" if styled else "\n"
    value = node.get("text", "")
    if styled:
        value = re.sub(r"([\\`*_{}\[\]<>#|])", r"\\\1", value)
        if any(mark["type"] == "strong" for mark in node.get("marks", [])):
            value = f"**{value}**"
    return value


def _blocks(nodes: list[dict[str, Any]], *, styled: bool) -> list[str]:
    blocks = []
    for node in nodes:
        kind = node["type"]
        if kind in {"heading", "paragraph"}:
            value = "".join(_inline(child, styled=styled) for child in node.get("content", []))
            if kind == "heading" and styled:
                value = "#" * node["attrs"]["level"] + " " + value
            blocks.append(value)
        elif kind in {"bulletList", "orderedList"}:
            lines = []
            for index, item in enumerate(node["content"], 1):
                prefix = f"{index}. " if kind == "orderedList" else "- "
                value = "\n".join(_blocks(item["content"], styled=styled))
                lines.append(prefix + value.replace("\n", "\n" + " " * len(prefix)))
            blocks.append("\n".join(lines))
        else:
            raise ValueError(f"Unsupported template node: {kind}")
    return blocks


def markdown(doc: dict[str, Any]) -> str:
    return "\n\n".join(_blocks(doc["content"], styled=True))


def plain_text(doc: dict[str, Any]) -> str:
    return "\n\n".join(_blocks(doc["content"], styled=False))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    try:
        result = render_ticket(json.loads(args.input.read_text(encoding="utf-8")))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    args.out.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if args.preview:
        args.preview.write_text(result["description_markdown"] + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
