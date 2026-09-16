"""Pure Jira Cloud destination, field-mapping, and read-back contracts.

Connected Jira tools supply metadata and perform writes. This module never
authenticates or calls Jira, and never treats a board as a creation project.
"""
from __future__ import annotations

import copy
import math
import re
from typing import Any
from urllib.parse import parse_qs, urlsplit

from ..core import (
    canonical_json, document_digest, expect_bool, expect_keys, expect_list,
    expect_object, expect_string, expect_string_list, fail, has_secret,
)
from .jira_content import jira_ticket_content
from .jira_format import render_ticket
from .jira_attachment_files import evidence_description
from .jira_attachments import finding_screenshots

JIRA_TARGET_FIELDS = {
    "site_url", "cloud_id", "project_id", "project_key", "issue_type_id",
    "issue_type_name", "source_url", "board_id", "field_map", "field_values",
}
# These meanings belong to the Bug issue type in every project. The IDs remain
# target metadata and must never be copied from a previously resolved project.
BUG_FIELD_ALIASES = {
    "steps_to_reproduce": {"steps to reproduce", "reproduction steps", "repro steps"},
    "actual_behavior": {"actual results", "actual behavior", "current behavior"},
    "expected_behavior": {"expected results", "expected behavior"},
    "system_information": {"system information", "system info", "environment"},
}
GENERATED_FIELDS = {"project", "issuetype", "summary", "description", "labels"}
FIELD_ID_RE = re.compile(r"(?:customfield_[0-9]+|[a-z][a-zA-Z0-9]*)\Z", re.ASCII)
PROJECT_KEY_RE = re.compile(r"[A-Z][A-Z0-9_]*\Z", re.ASCII)


def jira_site(value: Any, path: str = "jira.site_url") -> str:
    raw = expect_string(value, path)
    parsed = urlsplit(raw)
    if (parsed.scheme != "https" or parsed.username or parsed.password
            or parsed.netloc != (parsed.hostname or "") or parsed.query or parsed.fragment
            or parsed.path not in {"", "/"}
            or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.atlassian\.net", parsed.hostname or "")):
        fail("expected an HTTPS Jira Cloud site origin", path)
    return f"https://{parsed.hostname}"


def parse_jira_url(value: str) -> dict[str, str]:
    """Extract only explicit URL coordinates; metadata resolves their authority."""
    parsed = urlsplit(expect_string(value, "jira.url"))
    site = jira_site(f"{parsed.scheme}://{parsed.netloc}")
    if parsed.fragment or "%" in parsed.path or "\\" in parsed.path:
        fail("unsupported Jira destination URL", "jira.url")
    result = {"site_url": site}
    project = re.search(r"/(?:projects|browse)/([A-Z][A-Z0-9_]*)(?:/|$)", parsed.path)
    board = re.search(r"/boards/([1-9][0-9]*)(?:/|$)", parsed.path)
    if project:
        result["project_key"] = project.group(1)
    if board:
        result["board_id"] = board.group(1)
    if parsed.path == "/secure/RapidBoard.jspa":
        ids = parse_qs(parsed.query).get("rapidView", [])
        if len(ids) == 1 and re.fullmatch(r"[1-9][0-9]*", ids[0]):
            result["board_id"] = ids[0]
    if not (result.get("project_key") or result.get("board_id")):
        fail("provide a Jira project or board URL, not just the site", "jira.url")
    return result


def _numeric_id(value: Any, path: str) -> str:
    text = expect_string(value, path)
    if not re.fullmatch(r"[1-9][0-9]*", text, flags=re.ASCII):
        fail("expected a positive Jira numeric ID as a string", path)
    return text


def validate_jira_target(target: dict[str, Any], path: str) -> None:
    for key in JIRA_TARGET_FIELDS - {"source_url", "board_id"}:
        if key not in target:
            fail(f"{key} is required for Jira", path)
    if jira_site(target["site_url"]) != target["site_url"]:
        fail("Jira site_url must be canonical without a trailing slash", path)
    cloud = expect_string(target["cloud_id"], path + ".cloud_id")
    if not re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", cloud):
        fail("expected the Jira cloudId returned by accessible resources", path + ".cloud_id")
    for key in ("project_id", "issue_type_id"):
        _numeric_id(target[key], f"{path}.{key}")
    if not PROJECT_KEY_RE.fullmatch(expect_string(target["project_key"], path + ".project_key")):
        fail("invalid Jira project key", path + ".project_key")
    expect_string(target["issue_type_name"], path + ".issue_type_name")
    if "board_id" in target:
        _numeric_id(target["board_id"], path + ".board_id")
    if "source_url" in target:
        parsed = parse_jira_url(target["source_url"])
        for key, value in parsed.items():
            if target.get(key) != value:
                fail("Jira source URL contradicts the resolved target", path + ".source_url")
    mapping = expect_object(target["field_map"], path + ".field_map")
    expect_keys(mapping, path + ".field_map", required=set(), optional=BUG_FIELD_ALIASES)
    used: set[str] = set()
    for semantic, raw in mapping.items():
        item_path = f"{path}.field_map.{semantic}"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"field_id", "format"})
        field = expect_string(item["field_id"], item_path + ".field_id")
        if not FIELD_ID_RE.fullmatch(field) or field in GENERATED_FIELDS or field in used:
            fail("mapped Jira fields must be distinct native text fields", item_path)
        if item["format"] not in {"adf", "string"}:
            fail("Jira mapped content must use adf or string format", item_path)
        used.add(field)
    values = expect_object(target["field_values"], path + ".field_values")
    for field in values:
        if not FIELD_ID_RE.fullmatch(field) or field in GENERATED_FIELDS | used:
            fail("Jira field_values cannot override generated or mapped fields", path + ".field_values")
        if field in {"assignee", "reporter", "sprint", "parent", "issuelinks", "attachment"}:
            fail("planning, identity, and attachment changes are not ticket field mappings", path + ".field_values")
    if has_secret(target):
        fail("Jira target must not contain secrets", path)


def jira_required_fields(target: dict[str, Any]) -> list[str]:
    return sorted(GENERATED_FIELDS | set(target["field_values"]) | {
        item["field_id"] for item in target["field_map"].values()
    })


def field_format(field: dict[str, Any]) -> str:
    schema = field.get("schema", {})
    if field.get("fieldId", field.get("key")) in {"description", "environment"} or str(schema.get("custom", "")).endswith(":textarea"):
        return "adf"
    return str(schema.get("type", "unknown"))


def metadata_index(fields: Any) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(expect_list(fields, "jira.fields", nonempty=True)):
        field = expect_object(raw, f"jira.fields[{index}]")
        field_id = expect_string(field.get("fieldId", field.get("key")), "jira.fieldId")
        if not FIELD_ID_RE.fullmatch(field_id) or field_id in rows:
            fail("invalid or duplicate Jira metadata field ID", "jira.fields")
        expect_string(field.get("name"), "jira.field.name")
        expect_bool(field.get("required"), "jira.field.required")
        schema = expect_object(field.get("schema"), "jira.field.schema")
        expect_string(schema.get("type"), "jira.field.schema.type")
        expect_string_list(field.get("operations"), "jira.field.operations")
        if "hasDefaultValue" in field:
            expect_bool(field["hasDefaultValue"], "jira.field.hasDefaultValue")
        if "allowedValues" in field:
            expect_list(field["allowedValues"], "jira.field.allowedValues")
        rows[field_id] = field
    return rows


def validate_field_value(value: Any, field: dict[str, Any], path: str) -> None:
    kind = field_format(field)
    if kind == "adf":
        validate_adf(value, path)
    elif kind in {"string", "date", "datetime"}:
        expect_string(value, path)
    elif kind == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            fail("Jira field requires a finite number", path)
    elif kind == "array":
        items = expect_list(value, path)
        item_type = expect_string(field["schema"].get("items"), path + ".schema.items")
        for index, item in enumerate(items):
            validate_field_value(item, {"schema": {"type": item_type}}, f"{path}[{index}]")
    elif kind in {"option", "priority", "project", "issuetype", "version", "component"}:
        obj = expect_object(value, path)
        expect_keys(obj, path, required={"id"})
        _numeric_id(obj["id"], path + ".id")
    else:
        fail("unsupported Jira create field schema; resolve its mapping", path, details=kind)
    allowed = field.get("allowedValues", [])
    if allowed:
        allowed_keys = {canonical_json({"id": str(item["id"])}) if isinstance(item, dict) and "id" in item else canonical_json(item) for item in allowed}
        for item in value if kind == "array" else [value]:
            if canonical_json(item) not in allowed_keys:
                fail("Jira field value is not one of the allowed options", path)


def validate_jira_metadata(target: dict[str, Any], fields: Any) -> dict[str, dict[str, Any]]:
    rows = metadata_index(fields)
    required = set(jira_required_fields(target))
    if required - rows.keys():
        fail("Jira create metadata omits a required payload field", "jira.fields", details=sorted(required - rows.keys()))
    for field_id, field in rows.items():
        if field["required"] and not field.get("hasDefaultValue", False) and field_id not in required:
            fail("Jira requires a value before filing", "jira.field_values", details=field_id)
        selector = (field_id == "issuetype" and any(
            str(option.get("id")) == target["issue_type_id"]
            for option in field.get("allowedValues", []) if isinstance(option, dict)
        ))
        if field_id in required and "set" not in field["operations"] and not selector:
            fail("Jira payload field is not writable on create", "jira.fields", details=field_id)
    for item in target["field_map"].values():
        if field_format(rows[item["field_id"]]) != item["format"]:
            fail("Jira mapped field format disagrees with create metadata", "jira.field_map")
    for field_id, kind in {"project": "project", "issuetype": "issuetype", "summary": "string", "description": "adf", "labels": "array"}.items():
        if field_format(rows[field_id]) != kind:
            fail("Jira generated field format disagrees with create metadata", "jira.fields", details=field_id)
    if rows["labels"]["schema"].get("items") != "string":
        fail("Jira labels must be an array of strings", "jira.fields.labels")
    for field_id, value in {"project": {"id": target["project_id"]}, "issuetype": {"id": target["issue_type_id"]}}.items():
        validate_field_value(value, rows[field_id], f"jira.fields.{field_id}")
        display_key, target_key = ("key", "project_key") if field_id == "project" else ("name", "issue_type_name")
        for option in rows[field_id].get("allowedValues", []):
            if isinstance(option, dict) and str(option.get("id")) == value["id"] and option.get(display_key, target[target_key]) != target[target_key]:
                fail("Jira selector ID and display identity disagree", f"jira.fields.{field_id}")
    for field_id, value in target["field_values"].items():
        validate_field_value(value, rows[field_id], f"jira.field_values.{field_id}")
    return rows


def resolve_jira_target(url: str, metadata: dict[str, Any], target_id: str = "jira-main") -> dict[str, Any]:
    """Resolve exported, complete connector metadata without making network calls."""
    coordinates = parse_jira_url(url)
    if metadata.get("complete") is not True:
        fail("Jira metadata must include every page of create fields", "jira.metadata.complete")
    rows = metadata_index(metadata.get("fields"))
    mapping = {}
    overrides = expect_object(metadata.get("field_map", {}), "jira.metadata.field_map")
    expect_keys(overrides, "jira.metadata.field_map", required=set(), optional=BUG_FIELD_ALIASES)
    for semantic, aliases in BUG_FIELD_ALIASES.items():
        matches = [field for field, row in rows.items() if str(row["name"]).strip().casefold() in aliases]
        selected = overrides.get(semantic)
        if selected is not None:
            if selected not in rows:
                fail("explicit Jira field mapping is absent from create metadata", "jira.metadata.field_map")
            matches = [selected]
        if len(matches) > 1:
            fail("ambiguous Jira field name; select an exact field ID", "jira.metadata.field_map", details={semantic: matches})
        if matches:
            mapping[semantic] = {"field_id": matches[0], "format": field_format(rows[matches[0]])}
    target = {
        "target_id": target_id, "provider": "jira", "source_url": url,
        **{key: metadata.get(key) for key in ("site_url", "cloud_id", "project_id", "project_key", "issue_type_id", "issue_type_name")},
        "field_map": mapping, "field_values": copy.deepcopy(metadata.get("field_values", {})),
    }
    if coordinates.get("board_id"):
        board = expect_object(metadata.get("board"), "jira.metadata.board")
        if board.get("id") != coordinates["board_id"]:
            fail("board metadata does not match the supplied link", "jira.metadata.board")
        projects = expect_string_list(board.get("project_keys"), "jira.metadata.board.project_keys")
        if not coordinates.get("project_key") and projects != [target["project_key"]]:
            fail("board destination is ambiguous; provide the chosen project URL", "jira.metadata.board")
        if projects and target["project_key"] not in projects:
            fail("chosen project is not in the board filter", "jira.metadata.board")
        target["board_id"] = coordinates["board_id"]
    validate_jira_target(target, "jira.target")
    validate_jira_metadata(target, metadata["fields"])
    return target


def validate_adf(value: Any, path: str) -> None:
    doc = expect_object(value, path)
    if doc.get("type") != "doc" or doc.get("version") != 1:
        fail("expected an Atlassian Document Format document", path)
    nodes = expect_list(doc.get("content"), path + ".content", nonempty=True)
    pending = [(node, f"{path}.content[{index}]") for index, node in enumerate(nodes)]
    while pending:
        node, node_path = pending.pop()
        node = expect_object(node, node_path)
        kind = expect_string(node.get("type"), node_path + ".type")
        if kind == "text":
            expect_string(node.get("text"), node_path + ".text")
        if "content" in node:
            children = expect_list(node["content"], node_path + ".content")
            pending.extend((child, f"{node_path}.content[{index}]") for index, child in enumerate(children))


def render_jira_fields(plan: dict[str, Any], finding: dict[str, Any], key: str) -> dict[str, Any]:
    target = plan["contract"]["ticketing"]["target"]
    rendered = render_ticket(jira_ticket_content(plan, finding, key))
    fields = {
        "project": {"id": target["project_id"]}, "issuetype": {"id": target["issue_type_id"]},
        "summary": finding["title"], "description": rendered["description"],
        "labels": sorted(set(plan["contract"]["ticketing"].get("requested_labels", [])) | {key}),
        **copy.deepcopy(target["field_values"]),
    }
    screenshots = finding_screenshots(plan, finding)
    if screenshots:
        fields["description"] = evidence_description(fields["description"], screenshots)
    for semantic, item in target["field_map"].items():
        source = "native_fields" if item["format"] == "adf" else "native_strings"
        fields[item["field_id"]] = rendered[source][semantic]
    return fields


def jira_readback_fields(expected: dict[str, Any], issue: dict[str, Any]) -> list[dict[str, str]]:
    """Project expanded Jira identity/option objects onto the written value shape."""
    actual = expect_object(issue.get("fields"), "jira.issue.fields")
    verified = []
    for field_id, value in expected.items():
        observed = actual.get(field_id)
        if isinstance(value, dict) and set(value) == {"id"} and isinstance(observed, dict):
            observed = {"id": str(observed.get("id"))}
        if isinstance(value, list) and value and all(isinstance(item, dict) and set(item) == {"id"} for item in value):
            if isinstance(observed, list) and all(isinstance(item, dict) and "id" in item for item in observed):
                observed = sorted(({"id": str(item["id"])} for item in observed), key=canonical_json)
                value = sorted(value, key=canonical_json)
        if field_id == "labels" and isinstance(observed, list):
            observed = sorted(observed)
        if observed != value:
            fail("Jira field read-back does not match the authorized payload", f"jira.issue.fields.{field_id}")
        verified.append({"reference_name": field_id, "content_digest": document_digest(expected[field_id])})
    return sorted(verified, key=lambda row: row["reference_name"])


def jira_summary_query(project_id: str, title: str) -> str:
    """Escape the Lucene phrase, then the enclosing JQL string literal."""
    phrase = re.sub(r'([+\-&|!(){}\[\]^"~*?:\\/])', r'\\\1', title)
    return f"project = {_numeric_id(project_id, 'jira.project_id')} AND summary ~ {canonical_json(chr(34) + phrase + chr(34))}"


def jira_issue_identity(issue: dict[str, Any], target: dict[str, Any]) -> tuple[str, str, str]:
    from .targets import ticket_url_matches_target

    key = expect_string(issue.get("key"), "jira.issue.key")
    issue_id = _numeric_id(issue.get("id"), "jira.issue.id")
    url = target["site_url"] + "/browse/" + key
    if not ticket_url_matches_target(url, key, target):
        fail("Jira read-back key does not match the selected project", "jira.issue.key")
    return key, issue_id, url
