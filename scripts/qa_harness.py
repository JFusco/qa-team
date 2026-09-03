#!/usr/bin/env python3
"""Deterministic orchestration harness for browser QA runs.

Specialists write immutable handoff JSON files. The Lead validates and merges
those files, resolves triage, creates a provider-ready ticket manifest, records
ticket results sequentially, and finalizes the run. Runtime dependencies are
limited to the Python standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable
from urllib.parse import unquote, urlsplit


SCHEMA_VERSION = "browser-qa/v3"

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_VALIDATION = 3
EXIT_MERGE_CONFLICT = 4
EXIT_GATE = 5
EXIT_TICKET_CONFLICT = 6
EXIT_INTERNAL = 70

FINAL_PASS = 0
FINAL_PASS_WITH_ISSUES = 10
FINAL_FAIL = 20
FINAL_INCOMPLETE = 30

ROLES = {
    "lead": [
        "Own the run contract, matrix, triage, duplicate decisions, ticket queue, and verdict.",
        "Do not edit product code unless the user separately requests a fix.",
    ],
    "functional": [
        "Exercise success, alternate, negative, permission, transition, persistence, and boundary states in the browser.",
        "Return candidates and evidence; do not publish tickets.",
    ],
    "regression": [
        "Independently cover critical baselines, adjacent risk, shared components, and previously affected paths.",
        "Return candidates and evidence; do not publish tickets.",
    ],
    "ux-accessibility": [
        "Review usability, responsive behavior, keyboard and focus behavior, semantics, content, and interaction consistency.",
        "Return candidates and evidence; do not publish tickets.",
    ],
}

ROLE_VALUES = set(ROLES)
STATUS_VALUES = {"pass", "fail", "blocked", "needs-product-decision"}
FINAL_COVERAGE_VALUES = STATUS_VALUES | {"not-run"}
CHECKPOINT_STATUS_VALUES = FINAL_COVERAGE_VALUES
RISK_VALUES = {"critical", "high", "medium", "low"}
CONFIDENCE_VALUES = {"confirmed", "high", "medium", "low"}
REPRODUCTION_VALUES = {"deterministic", "repeatable", "intermittent", "unconfirmed"}
EVIDENCE_VALUES = {"ui", "screenshot", "video", "console", "network", "accessibility", "text"}
REQUIRED_EVIDENCE_VALUES = {"ui", "console", "network", "accessibility"}
CORE_SPECIALIST_ROLES = {"functional", "regression", "ux-accessibility"}
STANDARD_VARIANT_KEYS = {
    "browser_profile",
    "persona",
    "theme",
    "locale",
    "feature_flags",
    "test_data",
}
TICKET_MODES = {"auto", "draft", "off"}
DISCOVERY_STATUS_VALUES = {"performed", "not-required", "blocked"}
EXPECTATION_SOURCE_VALUES = {"user-instruction", "requirement", "browser-observation", "unknown"}
TRIAGE_VALUES = {
    "validated",
    "needs-product-decision",
    "duplicate",
    "not-a-defect",
    "sensitive-hold",
    "insufficient-evidence",
}
TICKET_RESULT_VALUES = {"created", "reused", "drafted", "held", "suppressed", "failed", "partial"}
RESULTS_BY_OPERATION = {
    "create": {"created", "failed", "partial"},
    "reuse": {"reused", "failed", "partial"},
    "draft": {"drafted"},
    "hold": {"held"},
    "suppress": {"suppressed"},
}
SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
CONFIDENCE_RANK = {"confirmed": 0, "high": 1, "medium": 2, "low": 3}
REPRODUCTION_RANK = {"deterministic": 0, "repeatable": 1, "intermittent": 2, "unconfirmed": 3}
SENSITIVITY_RANK = {"none": 0, "privacy": 1, "security": 2, "credential": 3, "data-loss": 4}
CLEANUP_ARTIFACT_KINDS = {
    "application-draft",
    "test-record",
    "upload",
    "cart",
    "generated-document",
    "other",
}
CLEANUP_OWNERSHIP_VALUES = {"current-run", "pre-existing", "shared", "ambiguous"}
CLEANUP_DISPOSITION_VALUES = {"discarded", "deleted", "retained", "not-touched", "blocked"}

STABLE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._:-]{0,127}$")
RFC3339_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
GITHUB_OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
GITHUB_REPO_RE = re.compile(r"^(?!\.{1,2}$)[A-Za-z0-9._-]{1,100}$")
AZURE_ORGANIZATION_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}[A-Za-z0-9])?$")
AZURE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._()'-]{0,127}$")
UNSAFE_SHELL_INTERPOLATION_RE = re.compile(r"[\x00-\x1f\x7f`$\"\\]")
SECRET_PATTERNS = (
    re.compile(r"\bAuthorization\s*:\s*\S+", re.IGNORECASE),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{12,}", re.IGNORECASE),
    re.compile(r"\b(?:cookie|set-cookie)\s*:\s*\S+", re.IGNORECASE),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\b(?:x-api-key|api-key)\s*:\s*[A-Za-z0-9._~+/=-]{8,}", re.IGNORECASE),
)


class HarnessError(Exception):
    """Expected command failure with a stable machine-readable code."""

    def __init__(
        self,
        exit_code: int,
        error_code: str,
        message: str,
        *,
        path: str | None = None,
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.exit_code = exit_code
        self.error_code = error_code
        self.message = message
        self.path = path
        self.details = details

    def diagnostic(self) -> dict[str, Any]:
        value: dict[str, Any] = {
            "ok": False,
            "error": {"code": self.error_code, "message": self.message},
        }
        if self.path is not None:
            value["error"]["path"] = self.path
        if self.details is not None:
            value["error"]["details"] = self.details
        return value


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", message)


def fail(message: str, path: str, *, details: Any = None) -> None:
    raise HarnessError(EXIT_VALIDATION, "VALIDATION_ERROR", message, path=path, details=details)


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def canonical_text(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", value).strip())


def digest(prefix: str, value: Any) -> str:
    hashed = hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()[:24]
    return f"{prefix}-v1-{hashed}"


def document_digest(value: Any) -> str:
    return f"sha256:{hashlib.sha256(canonical_json(value).encode('utf-8')).hexdigest()}"


def seal_artifact(value: dict[str, Any]) -> dict[str, Any]:
    sealed = dict(value)
    sealed.pop("content_digest", None)
    sealed["content_digest"] = document_digest(sealed)
    return sealed


def expect_digest(value: Any, path: str) -> str:
    digest_value = expect_string(value, path)
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest_value):
        fail("expected a sha256 document digest", path)
    return digest_value


def verify_artifact_seal(value: dict[str, Any], path: str) -> None:
    supplied = expect_digest(value.get("content_digest"), f"{path}.content_digest")
    unsealed = dict(value)
    unsealed.pop("content_digest", None)
    expected = document_digest(unsealed)
    if supplied != expected:
        fail(
            "content digest does not match artifact content",
            f"{path}.content_digest",
            details={"expected": expected, "received": supplied},
        )


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise HarnessError(EXIT_VALIDATION, "FILE_NOT_FOUND", f"file does not exist: {path}", path=str(path)) from exc
    except json.JSONDecodeError as exc:
        raise HarnessError(
            EXIT_VALIDATION,
            "INVALID_JSON",
            exc.msg,
            path=str(path),
            details={"line": exc.lineno, "column": exc.colno},
        ) from exc


def atomic_write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def expect_object(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        fail("expected an object", path)
    return value


def expect_list(value: Any, path: str, *, nonempty: bool = False) -> list[Any]:
    if not isinstance(value, list):
        fail("expected an array", path)
    if nonempty and not value:
        fail("array must not be empty", path)
    return value


def expect_keys(
    value: dict[str, Any], path: str, *, required: Iterable[str], optional: Iterable[str] = ()
) -> None:
    required_set = set(required)
    allowed = required_set | set(optional)
    missing = sorted(required_set - set(value))
    unknown = sorted(set(value) - allowed)
    if missing:
        fail("missing required field(s)", path, details=missing)
    if unknown:
        fail("unknown field(s)", path, details=unknown)


def expect_string(value: Any, path: str, *, nonempty: bool = True) -> str:
    if not isinstance(value, str):
        fail("expected a string", path)
    if nonempty and not value.strip():
        fail("string must not be empty", path)
    return value


def expect_bool(value: Any, path: str) -> bool:
    if not isinstance(value, bool):
        fail("expected a boolean", path)
    return value


def expect_int(value: Any, path: str, *, minimum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        fail("expected an integer", path)
    if minimum is not None and value < minimum:
        fail(f"integer must be at least {minimum}", path)
    return value


def expect_enum(value: Any, path: str, choices: set[str]) -> str:
    string = expect_string(value, path)
    if string not in choices:
        fail("unexpected value", path, details={"allowed": sorted(choices), "received": string})
    return string


def expect_stable_id(value: Any, path: str) -> str:
    string = expect_string(value, path)
    if not STABLE_ID_RE.fullmatch(string):
        fail("expected a lowercase stable identifier", path)
    return string


def expect_string_list(value: Any, path: str, *, nonempty: bool = False) -> list[str]:
    items = expect_list(value, path, nonempty=nonempty)
    result = [expect_string(item, f"{path}[{index}]") for index, item in enumerate(items)]
    if len(set(result)) != len(result):
        fail("array values must be unique", path)
    return result


def expect_shell_safe_argument(value: Any, path: str) -> str:
    """Reject strings that execute or escape when a downstream CLI uses double quotes."""

    string = expect_string(value, path)
    if UNSAFE_SHELL_INTERPOLATION_RE.search(string):
        fail(
            "value contains command-substitution, quoting, escape, or control characters; use safe plain text",
            path,
        )
    return string


def expect_id_list(value: Any, path: str, *, nonempty: bool = False) -> list[str]:
    items = expect_list(value, path, nonempty=nonempty)
    result = [expect_stable_id(item, f"{path}[{index}]") for index, item in enumerate(items)]
    if len(set(result)) != len(result):
        fail("array values must be unique", path)
    return result


def expect_url(value: Any, path: str) -> str:
    url = expect_string(value, path)
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        fail("expected an absolute http(s) URL", path)
    if parsed.username or parsed.password:
        fail("URL must not contain credentials", path)
    return url


def validate_expectation_source(value: Any, path: str, discovery_evidence_ids: set[str]) -> dict[str, str]:
    source = expect_object(value, path)
    expect_keys(source, path, required={"kind", "reference"})
    kind = expect_enum(source["kind"], f"{path}.kind", EXPECTATION_SOURCE_VALUES)
    reference = expect_string(source["reference"], f"{path}.reference")
    if kind == "browser-observation" and reference not in discovery_evidence_ids:
        fail(
            "browser-observation source must reference discovery evidence",
            f"{path}.reference",
            details={"evidence_id": reference},
        )
    return {"kind": kind, "reference": reference}


def validate_cleanup(value: Any, path: str, *, used_evidence_ids: set[str] | None = None) -> dict[str, Any]:
    cleanup = expect_object(value, path)
    expect_keys(cleanup, path, required={"status", "evidence", "artifacts"}, optional={"notes"})
    cleanup_status = expect_enum(cleanup["status"], f"{path}.status", {"completed", "not-required", "blocked", "pending"})
    cleanup_evidence = expect_list(cleanup["evidence"], f"{path}.evidence")
    evidence_ids = set() if used_evidence_ids is None else set(used_evidence_ids)
    cleanup_evidence_ids: set[str] = set()
    for evidence_index, raw_evidence in enumerate(cleanup_evidence):
        item_path = f"{path}.evidence[{evidence_index}]"
        item = validate_evidence(raw_evidence, item_path)
        evidence_id = item["evidence_id"]
        if evidence_id in evidence_ids:
            fail("duplicate evidence_id", f"{item_path}.evidence_id")
        evidence_ids.add(evidence_id)
        cleanup_evidence_ids.add(evidence_id)
    artifact_ids: set[str] = set()
    for artifact_index, raw_artifact in enumerate(expect_list(cleanup["artifacts"], f"{path}.artifacts")):
        artifact_path = f"{path}.artifacts[{artifact_index}]"
        artifact = expect_object(raw_artifact, artifact_path)
        expect_keys(
            artifact,
            artifact_path,
            required={"artifact_id", "kind", "ownership", "disposition", "evidence_ids"},
            optional={"reason", "retention_basis"},
        )
        artifact_id = expect_stable_id(artifact["artifact_id"], f"{artifact_path}.artifact_id")
        if artifact_id in artifact_ids:
            fail("duplicate cleanup artifact_id", f"{artifact_path}.artifact_id")
        artifact_ids.add(artifact_id)
        kind = expect_enum(artifact["kind"], f"{artifact_path}.kind", CLEANUP_ARTIFACT_KINDS)
        ownership = expect_enum(
            artifact["ownership"],
            f"{artifact_path}.ownership",
            CLEANUP_OWNERSHIP_VALUES,
        )
        disposition = expect_enum(
            artifact["disposition"],
            f"{artifact_path}.disposition",
            CLEANUP_DISPOSITION_VALUES,
        )
        artifact_evidence_ids = expect_id_list(
            artifact["evidence_ids"],
            f"{artifact_path}.evidence_ids",
            nonempty=disposition in {"discarded", "deleted"},
        )
        unknown_evidence = sorted(set(artifact_evidence_ids) - cleanup_evidence_ids)
        if unknown_evidence:
            fail(
                "cleanup artifact references evidence outside cleanup.evidence",
                f"{artifact_path}.evidence_ids",
                details=unknown_evidence,
            )
        if "reason" in artifact:
            expect_string(artifact["reason"], f"{artifact_path}.reason")
        if "retention_basis" in artifact:
            expect_enum(
                artifact["retention_basis"],
                f"{artifact_path}.retention_basis",
                {"user-request", "documented-investigation"},
            )
        if ownership in {"pre-existing", "shared", "ambiguous"}:
            if disposition not in {"not-touched", "blocked"}:
                fail(
                    "pre-existing, shared, or ambiguous artifacts must not be deleted or discarded",
                    f"{artifact_path}.disposition",
                )
            if not artifact.get("reason"):
                fail("protected cleanup artifact requires a reason", f"{artifact_path}.reason")
        if disposition == "retained" and (
            not artifact.get("reason") or not artifact.get("retention_basis")
        ):
            fail(
                "retained cleanup artifact requires a reason and explicit retention_basis",
                artifact_path,
            )
        if disposition == "blocked" and not artifact.get("reason"):
            fail("blocked cleanup artifact requires a reason", f"{artifact_path}.reason")
        if disposition == "blocked" and cleanup_status not in {"blocked", "pending"}:
            fail(
                "blocked cleanup artifact requires blocked or pending cleanup status",
                f"{artifact_path}.disposition",
            )
        if disposition == "not-touched" and not artifact.get("reason"):
            fail("untouched cleanup artifact requires a reason", f"{artifact_path}.reason")
        if ownership == "current-run" and kind == "application-draft":
            if disposition == "not-touched" and cleanup_status != "pending":
                fail(
                    "current-run application drafts must be discarded, deleted, explicitly retained, or pending cleanup",
                    f"{artifact_path}.disposition",
                )
            if disposition == "not-touched" and not artifact.get("reason"):
                fail("pending application draft cleanup requires a reason", f"{artifact_path}.reason")
        if cleanup_status == "completed" and disposition == "not-touched" and ownership == "current-run":
            fail(
                "completed cleanup cannot leave a current-run artifact blocked or untouched",
                f"{artifact_path}.disposition",
            )
    if cleanup_status == "completed" and not cleanup_evidence:
        fail("completed cleanup requires evidence", f"{path}.evidence")
    if cleanup_status in {"blocked", "pending", "not-required"} and not cleanup.get("notes"):
        fail(f"{cleanup_status} cleanup requires notes", f"{path}.notes")
    if cleanup_status == "not-required" and cleanup["artifacts"]:
        fail("not-required cleanup must not contain artifact inventory", f"{path}.artifacts")
    if "notes" in cleanup:
        expect_string(cleanup["notes"], f"{path}.notes")
    return cleanup


def validate_top(value: Any, kind: str, path: str, *, required: Iterable[str], optional: Iterable[str] = ()) -> dict[str, Any]:
    obj = expect_object(value, path)
    expect_keys(obj, path, required={"schema_version", "kind", "run_id", *required}, optional=optional)
    if obj["schema_version"] != SCHEMA_VERSION:
        fail(f"schema_version must be {SCHEMA_VERSION}", f"{path}.schema_version")
    if obj["kind"] != kind:
        fail(f"kind must be {kind}", f"{path}.kind")
    expect_stable_id(obj["run_id"], f"{path}.run_id")
    return obj


def validate_ticket_target(value: Any, path: str) -> dict[str, Any]:
    target = expect_object(value, path)
    expect_keys(
        target,
        path,
        required={"target_id", "provider"},
        optional={
            "owner",
            "repo",
            "organization",
            "project",
            "work_item_type",
            "visibility",
            "private_route_authorized",
            "private_route_authorization_source",
        },
    )
    expect_stable_id(target["target_id"], f"{path}.target_id")
    provider = expect_enum(target["provider"], f"{path}.provider", {"github", "azure"})
    if provider == "github":
        for field in ("owner", "repo"):
            if field not in target:
                fail(f"{field} is required for GitHub", path)
            expect_shell_safe_argument(target[field], f"{path}.{field}")
        if not GITHUB_OWNER_RE.fullmatch(target["owner"]):
            fail("invalid GitHub owner", f"{path}.owner")
        if not GITHUB_REPO_RE.fullmatch(target["repo"]):
            fail("invalid GitHub repository name", f"{path}.repo")
        forbidden = {"organization", "project", "work_item_type"} & set(target)
    else:
        for field in ("organization", "project", "work_item_type"):
            if field not in target:
                fail(f"{field} is required for Azure", path)
            field_value = expect_shell_safe_argument(target[field], f"{path}.{field}")
            if field_value != canonical_text(field_value):
                fail("Azure target values must use canonical whitespace", f"{path}.{field}")
        if not AZURE_ORGANIZATION_RE.fullmatch(target["organization"]):
            fail("invalid Azure organization", f"{path}.organization")
        for field in ("project", "work_item_type"):
            if not AZURE_NAME_RE.fullmatch(target[field]):
                fail("invalid Azure target name", f"{path}.{field}")
        forbidden = {"owner", "repo"} & set(target)
    if forbidden:
        fail("provider-incompatible target field(s)", path, details=sorted(forbidden))
    if "visibility" in target:
        expect_enum(target["visibility"], f"{path}.visibility", {"public", "private", "unknown"})
    if "private_route_authorized" in target:
        expect_bool(target["private_route_authorized"], f"{path}.private_route_authorized")
    if "private_route_authorization_source" in target:
        expect_string(target["private_route_authorization_source"], f"{path}.private_route_authorization_source")
    if target.get("private_route_authorized") is True and not target.get("private_route_authorization_source"):
        fail("private_route_authorized requires private_route_authorization_source", path)
    if target.get("private_route_authorization_source") and target.get("private_route_authorized") is not True:
        fail("private_route_authorization_source requires private_route_authorized: true", path)
    return target


def ticket_url_matches_target(url: str, external_id: str, target: dict[str, Any]) -> bool:
    """Return whether a canonical ticket URL names the exact planned destination and ID."""

    parsed = urlsplit(url)
    try:
        explicit_port = parsed.port
    except ValueError:
        return False
    if (
        parsed.scheme != "https"
        or parsed.username
        or parsed.password
        or explicit_port is not None
        or parsed.query
        or parsed.fragment
        or not parsed.path.startswith("/")
    ):
        return False
    raw_parts = parsed.path[1:].split("/")
    if not raw_parts or any(not part for part in raw_parts):
        return False
    parts = [unquote(part) for part in raw_parts]
    if any(part in {".", ".."} or "/" in part or "\\" in part for part in parts):
        return False
    expected_id = str(external_id)
    if re.fullmatch(r"[0-9]+", expected_id, flags=re.ASCII) is None:
        return False
    host = (parsed.hostname or "").casefold()
    if target["provider"] == "github":
        return (
            host == "github.com"
            and len(parts) == 4
            and parts[0].casefold() == target["owner"].casefold()
            and parts[1].casefold() == target["repo"].casefold()
            and parts[2].casefold() == "issues"
            and parts[3] == expected_id
        )
    organization = target["organization"].casefold()
    project = target["project"].casefold()
    if host == "dev.azure.com":
        return (
            len(parts) == 5
            and parts[0].casefold() == organization
            and parts[1].casefold() == project
            and parts[2].casefold() == "_workitems"
            and parts[3].casefold() == "edit"
            and parts[4] == expected_id
        )
    return (
        host == f"{organization}.visualstudio.com"
        and len(parts) == 4
        and parts[0].casefold() == project
        and parts[1].casefold() == "_workitems"
        and parts[2].casefold() == "edit"
        and parts[3] == expected_id
    )


def validate_plan(value: Any, path: str = "$") -> dict[str, Any]:
    plan = validate_top(value, "plan", path, required={"contract", "workflows", "coverage"})
    contract = expect_object(plan["contract"], f"{path}.contract")
    expect_keys(
        contract,
        f"{path}.contract",
        required={
            "objective",
            "completion_tier",
            "scope",
            "target",
            "browser_profiles",
            "personas",
            "safety",
            "discovery",
            "ticketing",
        },
        optional={"variants"},
    )
    expect_string(contract["objective"], f"{path}.contract.objective")
    expect_enum(
        contract["completion_tier"],
        f"{path}.contract.completion_tier",
        {"focused", "smoke", "targeted-regression", "adjacent-integration", "broad-workflow-regression", "exhaustive"},
    )

    scopes = expect_list(contract["scope"], f"{path}.contract.scope", nonempty=True)
    scope_ids: set[str] = set()
    critical_scope_ids: set[str] = set()
    for index, raw in enumerate(scopes):
        item_path = f"{path}.contract.scope[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"scope_id", "kind", "critical", "includes", "excludes"})
        scope_id = expect_stable_id(item["scope_id"], f"{item_path}.scope_id")
        if scope_id in scope_ids:
            fail("duplicate scope_id", f"{item_path}.scope_id")
        scope_ids.add(scope_id)
        expect_enum(item["kind"], f"{item_path}.kind", {"feature", "module", "workflow", "release"})
        if expect_bool(item["critical"], f"{item_path}.critical"):
            critical_scope_ids.add(scope_id)
        expect_string_list(item["includes"], f"{item_path}.includes", nonempty=True)
        expect_string_list(item["excludes"], f"{item_path}.excludes")

    target = expect_object(contract["target"], f"{path}.contract.target")
    expect_keys(
        target,
        f"{path}.contract.target",
        required={"base_url", "environment", "environment_class", "build_ref", "allowed_origins"},
    )
    base_url = expect_url(target["base_url"], f"{path}.contract.target.base_url")
    expect_string(target["environment"], f"{path}.contract.target.environment")
    environment_class = expect_enum(
        target["environment_class"],
        f"{path}.contract.target.environment_class",
        {"local", "development", "test", "staging", "production"},
    )
    expect_string(target["build_ref"], f"{path}.contract.target.build_ref")
    allowed_origins = expect_string_list(target["allowed_origins"], f"{path}.contract.target.allowed_origins", nonempty=True)
    for index, origin in enumerate(allowed_origins):
        parsed = urlsplit(origin)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
            fail("expected an http(s) origin without path, query, or fragment", f"{path}.contract.target.allowed_origins[{index}]")
        if parsed.username or parsed.password:
            fail("origin must not contain credentials", f"{path}.contract.target.allowed_origins[{index}]")
    parsed_base = urlsplit(base_url)
    base_origin = f"{parsed_base.scheme}://{parsed_base.netloc}"
    normalized_origins = {origin.rstrip("/") for origin in allowed_origins}
    if base_origin.rstrip("/") not in normalized_origins:
        fail("base_url origin must be present in allowed_origins", f"{path}.contract.target.allowed_origins")

    profiles = expect_list(contract["browser_profiles"], f"{path}.contract.browser_profiles", nonempty=True)
    profile_ids: set[str] = set()
    for index, raw in enumerate(profiles):
        item_path = f"{path}.contract.browser_profiles[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"profile_id", "browser", "os", "viewport"},
            optional={"version", "device_scale_factor"},
        )
        profile_id = expect_stable_id(item["profile_id"], f"{item_path}.profile_id")
        if profile_id in profile_ids:
            fail("duplicate profile_id", f"{item_path}.profile_id")
        profile_ids.add(profile_id)
        expect_string(item["browser"], f"{item_path}.browser")
        expect_string(item["os"], f"{item_path}.os")
        if "version" in item:
            expect_string(item["version"], f"{item_path}.version")
        viewport = expect_object(item["viewport"], f"{item_path}.viewport")
        expect_keys(viewport, f"{item_path}.viewport", required={"width", "height"})
        expect_int(viewport["width"], f"{item_path}.viewport.width", minimum=1)
        expect_int(viewport["height"], f"{item_path}.viewport.height", minimum=1)
        if "device_scale_factor" in item and not isinstance(item["device_scale_factor"], (int, float)):
            fail("expected a number", f"{item_path}.device_scale_factor")

    personas = expect_list(contract["personas"], f"{path}.contract.personas", nonempty=True)
    persona_ids: set[str] = set()
    for index, raw in enumerate(personas):
        item_path = f"{path}.contract.personas[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"persona_id", "test_account_ref"}, optional={"description"})
        persona_id = expect_stable_id(item["persona_id"], f"{item_path}.persona_id")
        if persona_id in persona_ids:
            fail("duplicate persona_id", f"{item_path}.persona_id")
        persona_ids.add(persona_id)
        expect_string(item["test_account_ref"], f"{item_path}.test_account_ref")
        if "description" in item:
            expect_string(item["description"], f"{item_path}.description")

    safety = expect_object(contract["safety"], f"{path}.contract.safety")
    expect_keys(
        safety,
        f"{path}.contract.safety",
        required={"mutation_policy", "test_data_namespace", "forbidden_actions", "cleanup"},
        optional={"authorization_source"},
    )
    mutation = expect_enum(
        safety["mutation_policy"],
        f"{path}.contract.safety.mutation_policy",
        {"read-only", "test-data-only", "authorized-consequential"},
    )
    expect_string(safety["test_data_namespace"], f"{path}.contract.safety.test_data_namespace")
    expect_string_list(safety["forbidden_actions"], f"{path}.contract.safety.forbidden_actions")
    expect_enum(safety["cleanup"], f"{path}.contract.safety.cleanup", {"required", "best-effort", "not-required"})
    if "authorization_source" in safety:
        expect_string(safety["authorization_source"], f"{path}.contract.safety.authorization_source")
    if mutation == "authorized-consequential" and not safety.get("authorization_source"):
        fail("authorized-consequential testing requires an explicit authorization_source", f"{path}.contract.safety")
    if environment_class == "production" and mutation != "read-only" and not safety.get("authorization_source"):
        fail("non-read-only production testing requires an explicit authorization_source", f"{path}.contract.safety")

    discovery = expect_object(contract["discovery"], f"{path}.contract.discovery")
    expect_keys(
        discovery,
        f"{path}.contract.discovery",
        required={"policy", "status", "reasons", "evidence", "unknowns", "cleanup"},
        optional={"agent_id", "observed_at", "browser_profile", "persona"},
    )
    expect_enum(discovery["policy"], f"{path}.contract.discovery.policy", {"risk-triggered"})
    discovery_status = expect_enum(
        discovery["status"], f"{path}.contract.discovery.status", DISCOVERY_STATUS_VALUES
    )
    expect_string_list(discovery["reasons"], f"{path}.contract.discovery.reasons", nonempty=True)
    expect_string_list(discovery["unknowns"], f"{path}.contract.discovery.unknowns")
    discovery_evidence = expect_list(discovery["evidence"], f"{path}.contract.discovery.evidence")
    discovery_evidence_ids: set[str] = set()
    for evidence_index, raw_evidence in enumerate(discovery_evidence):
        evidence_path = f"{path}.contract.discovery.evidence[{evidence_index}]"
        evidence = validate_evidence(raw_evidence, evidence_path)
        evidence_id = evidence["evidence_id"]
        if evidence_id in discovery_evidence_ids:
            fail("duplicate evidence_id", f"{evidence_path}.evidence_id")
        discovery_evidence_ids.add(evidence_id)
    validate_cleanup(
        discovery["cleanup"],
        f"{path}.contract.discovery.cleanup",
        used_evidence_ids=discovery_evidence_ids,
    )
    context_fields = {"agent_id", "observed_at", "browser_profile", "persona"}
    present_context = context_fields & set(discovery)
    if discovery_status == "performed":
        missing_context = sorted(context_fields - set(discovery))
        if missing_context:
            fail(
                "performed discovery requires agent and browser context",
                f"{path}.contract.discovery",
                details=missing_context,
            )
        if not discovery_evidence:
            fail("performed discovery requires evidence", f"{path}.contract.discovery.evidence")
    elif discovery_status == "not-required":
        if present_context or discovery_evidence:
            fail(
                "not-required discovery must not claim an agent context or evidence",
                f"{path}.contract.discovery",
            )
        if discovery["cleanup"]["status"] != "not-required":
            fail(
                "not-required discovery requires not-required cleanup",
                f"{path}.contract.discovery.cleanup.status",
            )
    else:
        for field in ("agent_id", "observed_at"):
            if field not in discovery:
                fail("blocked discovery requires agent_id and observed_at", f"{path}.contract.discovery.{field}")
        if not discovery_evidence:
            fail("blocked discovery requires attempted-setup evidence", f"{path}.contract.discovery.evidence")
    if "agent_id" in discovery:
        expect_stable_id(discovery["agent_id"], f"{path}.contract.discovery.agent_id")
    if "observed_at" in discovery:
        observed_at = expect_string(discovery["observed_at"], f"{path}.contract.discovery.observed_at")
        if not RFC3339_RE.fullmatch(observed_at):
            fail("expected an RFC 3339 timestamp", f"{path}.contract.discovery.observed_at")
    if "browser_profile" in discovery:
        if expect_stable_id(discovery["browser_profile"], f"{path}.contract.discovery.browser_profile") not in profile_ids:
            fail("unknown browser_profile", f"{path}.contract.discovery.browser_profile")
    if "persona" in discovery:
        if expect_stable_id(discovery["persona"], f"{path}.contract.discovery.persona") not in persona_ids:
            fail("unknown persona", f"{path}.contract.discovery.persona")

    ticketing = expect_object(contract["ticketing"], f"{path}.contract.ticketing")
    expect_keys(
        ticketing,
        f"{path}.contract.ticketing",
        required={"mode", "required_evidence", "max_new_tickets"},
        optional={"authorization_source", "target", "requested_labels", "requested_tags", "max_write_attempts"},
    )
    mode = expect_enum(ticketing["mode"], f"{path}.contract.ticketing.mode", TICKET_MODES)
    expect_int(ticketing["max_new_tickets"], f"{path}.contract.ticketing.max_new_tickets", minimum=0)
    if "max_write_attempts" in ticketing:
        attempts = expect_int(ticketing["max_write_attempts"], f"{path}.contract.ticketing.max_write_attempts", minimum=1)
        if attempts > 2:
            fail("max_write_attempts cannot exceed one initial write plus one retry", f"{path}.contract.ticketing.max_write_attempts")
    required_evidence = expect_string_list(
        ticketing["required_evidence"], f"{path}.contract.ticketing.required_evidence", nonempty=True
    )
    for index, evidence in enumerate(required_evidence):
        expect_enum(evidence, f"{path}.contract.ticketing.required_evidence[{index}]", REQUIRED_EVIDENCE_VALUES)
    if "authorization_source" in ticketing:
        expect_string(ticketing["authorization_source"], f"{path}.contract.ticketing.authorization_source")
    if "target" in ticketing:
        validate_ticket_target(ticketing["target"], f"{path}.contract.ticketing.target")
    if mode == "auto" and (not ticketing.get("authorization_source") or "target" not in ticketing):
        fail("auto ticketing requires authorization_source and an exact target", f"{path}.contract.ticketing")
    for field in ("requested_labels", "requested_tags"):
        if field in ticketing:
            values = expect_string_list(ticketing[field], f"{path}.contract.ticketing.{field}")
            for index, value in enumerate(values):
                expect_shell_safe_argument(value, f"{path}.contract.ticketing.{field}[{index}]")
    declared_variant_values: dict[str, list[str]] = {}
    if "variants" in contract:
        declared_variants = expect_object(contract["variants"], f"{path}.contract.variants")
        for dimension, raw_values in declared_variants.items():
            expect_stable_id(dimension, f"{path}.contract.variants.{dimension}")
            declared_variant_values[dimension] = expect_string_list(
                raw_values, f"{path}.contract.variants.{dimension}", nonempty=True
            )

    workflows = expect_list(plan["workflows"], f"{path}.workflows", nonempty=True)
    workflow_by_id: dict[str, dict[str, Any]] = {}
    for workflow_index, raw_workflow in enumerate(workflows):
        workflow_path = f"{path}.workflows[{workflow_index}]"
        workflow = expect_object(raw_workflow, workflow_path)
        expect_keys(
            workflow,
            workflow_path,
            required={
                "workflow_id",
                "title",
                "prerequisites",
                "entry_step_ids",
                "terminal_step_ids",
                "steps",
                "transitions",
            },
        )
        workflow_id = expect_stable_id(workflow["workflow_id"], f"{workflow_path}.workflow_id")
        if workflow_id in workflow_by_id:
            fail("duplicate workflow_id", f"{workflow_path}.workflow_id")
        workflow_by_id[workflow_id] = workflow
        expect_string(workflow["title"], f"{workflow_path}.title")

        prerequisite_ids: set[str] = set()
        for prerequisite_index, raw_prerequisite in enumerate(
            expect_list(workflow["prerequisites"], f"{workflow_path}.prerequisites")
        ):
            prerequisite_path = f"{workflow_path}.prerequisites[{prerequisite_index}]"
            prerequisite = expect_object(raw_prerequisite, prerequisite_path)
            expect_keys(prerequisite, prerequisite_path, required={"prerequisite_id", "statement", "source"})
            prerequisite_id = expect_stable_id(
                prerequisite["prerequisite_id"], f"{prerequisite_path}.prerequisite_id"
            )
            if prerequisite_id in prerequisite_ids:
                fail("duplicate prerequisite_id", f"{prerequisite_path}.prerequisite_id")
            prerequisite_ids.add(prerequisite_id)
            expect_string(prerequisite["statement"], f"{prerequisite_path}.statement")
            validate_expectation_source(
                prerequisite["source"], f"{prerequisite_path}.source", discovery_evidence_ids
            )

        steps = expect_list(workflow["steps"], f"{workflow_path}.steps", nonempty=True)
        step_by_id: dict[str, dict[str, Any]] = {}
        for step_index, raw_step in enumerate(steps):
            step_path = f"{workflow_path}.steps[{step_index}]"
            step = expect_object(raw_step, step_path)
            expect_keys(step, step_path, required={"step_id", "action", "expected_state", "source"})
            step_id = expect_stable_id(step["step_id"], f"{step_path}.step_id")
            if step_id in step_by_id:
                fail("duplicate step_id", f"{step_path}.step_id")
            step_by_id[step_id] = step
            expect_string(step["action"], f"{step_path}.action")
            expect_string(step["expected_state"], f"{step_path}.expected_state")
            validate_expectation_source(step["source"], f"{step_path}.source", discovery_evidence_ids)

        entry_step_ids = expect_id_list(
            workflow["entry_step_ids"], f"{workflow_path}.entry_step_ids", nonempty=True
        )
        terminal_step_ids = expect_id_list(
            workflow["terminal_step_ids"], f"{workflow_path}.terminal_step_ids", nonempty=True
        )
        for field, values in (("entry_step_ids", entry_step_ids), ("terminal_step_ids", terminal_step_ids)):
            unknown_steps = sorted(set(values) - set(step_by_id))
            if unknown_steps:
                fail("unknown workflow step", f"{workflow_path}.{field}", details=unknown_steps)

        transitions = expect_list(workflow["transitions"], f"{workflow_path}.transitions")
        transition_ids: set[str] = set()
        outgoing_terminal_steps: set[str] = set()
        for transition_index, raw_transition in enumerate(transitions):
            transition_path = f"{workflow_path}.transitions[{transition_index}]"
            transition = expect_object(raw_transition, transition_path)
            expect_keys(
                transition,
                transition_path,
                required={
                    "transition_id",
                    "from_step_id",
                    "to_step_id",
                    "condition",
                    "unmet_behavior",
                    "source",
                },
            )
            transition_id = expect_stable_id(transition["transition_id"], f"{transition_path}.transition_id")
            if transition_id in transition_ids:
                fail("duplicate transition_id", f"{transition_path}.transition_id")
            transition_ids.add(transition_id)
            from_step_id = expect_stable_id(transition["from_step_id"], f"{transition_path}.from_step_id")
            to_step_id = expect_stable_id(transition["to_step_id"], f"{transition_path}.to_step_id")
            for field, step_id in (("from_step_id", from_step_id), ("to_step_id", to_step_id)):
                if step_id not in step_by_id:
                    fail("unknown workflow step", f"{transition_path}.{field}", details={"step_id": step_id})
            if from_step_id in terminal_step_ids:
                outgoing_terminal_steps.add(from_step_id)
            expect_string(transition["condition"], f"{transition_path}.condition")
            expect_string(transition["unmet_behavior"], f"{transition_path}.unmet_behavior")
            validate_expectation_source(
                transition["source"], f"{transition_path}.source", discovery_evidence_ids
            )
        if outgoing_terminal_steps:
            fail(
                "terminal workflow steps cannot have outgoing transitions",
                f"{workflow_path}.transitions",
                details=sorted(outgoing_terminal_steps),
            )

    coverage = expect_list(plan["coverage"], f"{path}.coverage", nonempty=True)
    case_ids: set[str] = set()
    coverage_owners: set[str] = set()
    scopes_with_critical_rows: set[str] = set()
    for index, raw in enumerate(coverage):
        item_path = f"{path}.coverage[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "case_id",
                "scope_id",
                "workflow_id",
                "scenario_id",
                "title",
                "risk",
                "critical",
                "owner",
                "variants",
                "expected_invariants",
                "required_evidence",
                "checkpoints",
            },
            optional={"module_id"},
        )
        case_id = expect_stable_id(item["case_id"], f"{item_path}.case_id")
        if case_id in case_ids:
            fail("duplicate case_id", f"{item_path}.case_id")
        case_ids.add(case_id)
        if expect_stable_id(item["scope_id"], f"{item_path}.scope_id") not in scope_ids:
            fail("unknown scope_id", f"{item_path}.scope_id")
        workflow_id = expect_stable_id(item["workflow_id"], f"{item_path}.workflow_id")
        if workflow_id not in workflow_by_id:
            fail("unknown workflow_id", f"{item_path}.workflow_id")
        expect_stable_id(item["scenario_id"], f"{item_path}.scenario_id")
        if "module_id" in item:
            expect_stable_id(item["module_id"], f"{item_path}.module_id")
        expect_string(item["title"], f"{item_path}.title")
        risk = expect_enum(item["risk"], f"{item_path}.risk", RISK_VALUES)
        critical = expect_bool(item["critical"], f"{item_path}.critical")
        if critical != (risk == "critical"):
            fail(
                "critical flag must be true exactly when risk is critical",
                item_path,
                details={"risk": risk, "critical": critical},
            )
        if critical:
            scopes_with_critical_rows.add(item["scope_id"])
        owner = expect_enum(item["owner"], f"{item_path}.owner", ROLE_VALUES)
        coverage_owners.add(owner)
        variants = expect_object(item["variants"], f"{item_path}.variants")
        missing_variant_keys = {"browser_profile", "persona"} - set(variants)
        if missing_variant_keys:
            fail("coverage variants require browser_profile and persona", f"{item_path}.variants", details=sorted(missing_variant_keys))
        allowed_variant_keys = STANDARD_VARIANT_KEYS | set(declared_variant_values)
        unknown_variant_keys = sorted(set(variants) - allowed_variant_keys)
        if unknown_variant_keys:
            fail("unknown variant dimension", f"{item_path}.variants", details=unknown_variant_keys)
        profile = variants["browser_profile"]
        persona = variants["persona"]
        if expect_stable_id(profile, f"{item_path}.variants.browser_profile") not in profile_ids:
            fail("unknown browser_profile", f"{item_path}.variants.browser_profile")
        if expect_stable_id(persona, f"{item_path}.variants.persona") not in persona_ids:
            fail("unknown persona", f"{item_path}.variants.persona")
        for dimension, allowed_values in declared_variant_values.items():
            if dimension in variants and variants[dimension] not in allowed_values:
                fail(
                    "variant value is not declared by the contract",
                    f"{item_path}.variants.{dimension}",
                    details={"allowed": allowed_values},
                )
        expect_id_list(item["expected_invariants"], f"{item_path}.expected_invariants", nonempty=True)
        case_evidence = expect_string_list(item["required_evidence"], f"{item_path}.required_evidence", nonempty=True)
        for evidence_index, evidence in enumerate(case_evidence):
            expect_enum(evidence, f"{item_path}.required_evidence[{evidence_index}]", REQUIRED_EVIDENCE_VALUES)
        evidence_set = set(case_evidence)
        if "ui" not in evidence_set:
            fail("browser coverage cases require ui evidence", f"{item_path}.required_evidence")
        if item["critical"] and not {"ui", "console", "network"}.issubset(evidence_set):
            fail(
                "critical cases require ui, console, and network evidence",
                f"{item_path}.required_evidence",
            )
        if item["owner"] == "ux-accessibility" and "accessibility" not in evidence_set:
            fail("ux-accessibility cases require accessibility evidence", f"{item_path}.required_evidence")

        workflow = workflow_by_id[workflow_id]
        workflow_steps = {step["step_id"]: step for step in workflow["steps"]}
        workflow_transitions = {transition["transition_id"]: transition for transition in workflow["transitions"]}
        checkpoints = expect_list(item["checkpoints"], f"{item_path}.checkpoints", nonempty=True)
        checkpoint_ids: set[str] = set()
        previous_step_id: str | None = None
        for checkpoint_index, raw_checkpoint in enumerate(checkpoints):
            checkpoint_path = f"{item_path}.checkpoints[{checkpoint_index}]"
            checkpoint = expect_object(raw_checkpoint, checkpoint_path)
            expect_keys(
                checkpoint,
                checkpoint_path,
                required={"checkpoint_id", "workflow_step_id"},
                optional={"via_transition_id"},
            )
            checkpoint_id = expect_stable_id(checkpoint["checkpoint_id"], f"{checkpoint_path}.checkpoint_id")
            if checkpoint_id in checkpoint_ids:
                fail("duplicate checkpoint_id", f"{checkpoint_path}.checkpoint_id")
            checkpoint_ids.add(checkpoint_id)
            workflow_step_id = expect_stable_id(
                checkpoint["workflow_step_id"], f"{checkpoint_path}.workflow_step_id"
            )
            if workflow_step_id not in workflow_steps:
                fail("unknown workflow step", f"{checkpoint_path}.workflow_step_id")
            if checkpoint_index == 0:
                if "via_transition_id" in checkpoint:
                    fail("the first checkpoint cannot use a transition", f"{checkpoint_path}.via_transition_id")
                if workflow_step_id not in workflow["entry_step_ids"]:
                    fail("the first checkpoint must reference an entry step", f"{checkpoint_path}.workflow_step_id")
            else:
                if "via_transition_id" not in checkpoint:
                    fail("non-entry checkpoints require via_transition_id", checkpoint_path)
                transition_id = expect_stable_id(
                    checkpoint["via_transition_id"], f"{checkpoint_path}.via_transition_id"
                )
                transition = workflow_transitions.get(transition_id)
                if transition is None:
                    fail("unknown workflow transition", f"{checkpoint_path}.via_transition_id")
                if transition["from_step_id"] != previous_step_id or transition["to_step_id"] != workflow_step_id:
                    fail(
                        "checkpoint transition does not connect the preceding and current workflow steps",
                        f"{checkpoint_path}.via_transition_id",
                    )
            previous_step_id = workflow_step_id
    missing_roles = CORE_SPECIALIST_ROLES - coverage_owners
    if missing_roles:
        fail(
            "coverage must include owned rows for every core specialist role",
            f"{path}.coverage",
            details=sorted(missing_roles),
        )
    missing_critical_scopes = critical_scope_ids - scopes_with_critical_rows
    if missing_critical_scopes:
        fail(
            "each critical scope requires at least one critical coverage row",
            f"{path}.coverage",
            details=sorted(missing_critical_scopes),
        )
    if has_secret(plan):
        fail("plan contains a secret-like value; redact it before validation", path)
    return plan


def validate_evidence(value: Any, path: str) -> dict[str, Any]:
    evidence = expect_object(value, path)
    expect_keys(evidence, path, required={"evidence_id", "kind", "redaction_status"}, optional={"path", "summary"})
    expect_stable_id(evidence["evidence_id"], f"{path}.evidence_id")
    expect_enum(evidence["kind"], f"{path}.kind", EVIDENCE_VALUES)
    expect_enum(evidence["redaction_status"], f"{path}.redaction_status", {"reviewed-safe", "blocked", "not-reviewed"})
    if "path" not in evidence and "summary" not in evidence:
        fail("evidence requires path or summary", path)
    if "path" in evidence:
        artifact = expect_string(evidence["path"], f"{path}.path")
        pure = PurePosixPath(artifact)
        if pure.is_absolute() or ".." in pure.parts:
            fail("artifact path must be relative and remain inside the run directory", f"{path}.path")
    if "summary" in evidence:
        expect_string(evidence["summary"], f"{path}.summary")
    return evidence


def validate_finding_identity(value: Any, path: str) -> dict[str, str]:
    identity = expect_object(value, path)
    fields = {
        "scope_id",
        "module_id",
        "workflow_id",
        "route_pattern",
        "state_id",
        "action_id",
        "failure_code",
        "expected_invariant_id",
    }
    expect_keys(identity, path, required=fields)
    for field in fields - {"route_pattern"}:
        expect_stable_id(identity[field], f"{path}.{field}")
    route = expect_string(identity["route_pattern"], f"{path}.route_pattern")
    if not route.startswith("/") or (route != "/" and route.endswith("/")) or "//" in route:
        fail("route_pattern must be a canonical origin-free path", f"{path}.route_pattern")
    if "://" in route or "?" in route or "#" in route:
        fail("route_pattern must exclude origin, query, and fragment", f"{path}.route_pattern")
    return identity


def validate_handoff(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    handoff = validate_top(value, "handoff", path, required={"source", "executions", "findings", "cleanup"})
    if handoff["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    case_ids = {case["case_id"] for case in plan["coverage"]}
    profiles = {profile["profile_id"] for profile in plan["contract"]["browser_profiles"]}
    personas = {persona["persona_id"] for persona in plan["contract"]["personas"]}
    scope_ids = {scope["scope_id"] for scope in plan["contract"]["scope"]}
    coverage_by_id = {case["case_id"]: case for case in plan["coverage"]}

    source = expect_object(handoff["source"], f"{path}.source")
    expect_keys(source, f"{path}.source", required={"agent_id", "role"})
    expect_stable_id(source["agent_id"], f"{path}.source.agent_id")
    expect_enum(source["role"], f"{path}.source.role", ROLE_VALUES - {"lead"})

    executions = expect_list(handoff["executions"], f"{path}.executions")
    attempt_ids: set[str] = set()
    evidence_ids: set[str] = set()
    attempts_by_id: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(executions):
        item_path = f"{path}.executions[{index}]"
        execution = expect_object(raw, item_path)
        expect_keys(
            execution,
            item_path,
            required={
                "attempt_id",
                "case_id",
                "status",
                "observed_at",
                "browser_profile",
                "persona",
                "evidence",
                "checkpoint_results",
            },
            optional={"notes", "blocked_reason"},
        )
        attempt_id = expect_stable_id(execution["attempt_id"], f"{item_path}.attempt_id")
        if attempt_id in attempt_ids:
            fail("duplicate attempt_id within handoff", f"{item_path}.attempt_id")
        attempt_ids.add(attempt_id)
        execution_case_id = expect_stable_id(execution["case_id"], f"{item_path}.case_id")
        if execution_case_id not in case_ids:
            fail("unknown case_id", f"{item_path}.case_id")
        if coverage_by_id[execution_case_id]["owner"] != source["role"]:
            fail(
                "execution source role must match the planned case owner",
                f"{item_path}.case_id",
                details={"case_id": execution_case_id, "owner": coverage_by_id[execution_case_id]["owner"], "source_role": source["role"]},
            )
        status = expect_enum(execution["status"], f"{item_path}.status", STATUS_VALUES)
        observed_at = expect_string(execution["observed_at"], f"{item_path}.observed_at")
        if not RFC3339_RE.fullmatch(observed_at):
            fail("expected an RFC 3339 timestamp", f"{item_path}.observed_at")
        if expect_stable_id(execution["browser_profile"], f"{item_path}.browser_profile") not in profiles:
            fail("unknown browser_profile", f"{item_path}.browser_profile")
        if expect_stable_id(execution["persona"], f"{item_path}.persona") not in personas:
            fail("unknown persona", f"{item_path}.persona")
        planned_variants = coverage_by_id[execution_case_id]["variants"]
        if execution["browser_profile"] != planned_variants["browser_profile"]:
            fail(
                "execution browser_profile must match the planned case variant",
                f"{item_path}.browser_profile",
                details={"expected": planned_variants["browser_profile"]},
            )
        if execution["persona"] != planned_variants["persona"]:
            fail(
                "execution persona must match the planned case variant",
                f"{item_path}.persona",
                details={"expected": planned_variants["persona"]},
            )
        execution_evidence_ids: set[str] = set()
        for evidence_index, raw_evidence in enumerate(expect_list(execution["evidence"], f"{item_path}.evidence")):
            evidence = validate_evidence(raw_evidence, f"{item_path}.evidence[{evidence_index}]")
            evidence_id = evidence["evidence_id"]
            if evidence_id in evidence_ids:
                fail("duplicate evidence_id within handoff", f"{item_path}.evidence[{evidence_index}].evidence_id")
            evidence_ids.add(evidence_id)
            execution_evidence_ids.add(evidence_id)

        planned_case = coverage_by_id[execution_case_id]
        planned_checkpoints = planned_case["checkpoints"]
        checkpoint_results = expect_list(
            execution["checkpoint_results"], f"{item_path}.checkpoint_results", nonempty=True
        )
        if len(checkpoint_results) != len(planned_checkpoints):
            fail(
                "checkpoint_results must contain exactly one result per planned checkpoint",
                f"{item_path}.checkpoint_results",
                details={"expected": len(planned_checkpoints), "received": len(checkpoint_results)},
            )
        workflow = next(item for item in plan["workflows"] if item["workflow_id"] == planned_case["workflow_id"])
        workflow_steps = {item["step_id"]: item for item in workflow["steps"]}
        checkpoint_statuses: list[str] = []
        for checkpoint_index, raw_result in enumerate(checkpoint_results):
            result_path = f"{item_path}.checkpoint_results[{checkpoint_index}]"
            result = expect_object(raw_result, result_path)
            expect_keys(
                result,
                result_path,
                required={"checkpoint_id", "status", "observed", "evidence_ids"},
                optional={"reason"},
            )
            expected_checkpoint = planned_checkpoints[checkpoint_index]
            checkpoint_id = expect_stable_id(result["checkpoint_id"], f"{result_path}.checkpoint_id")
            if checkpoint_id != expected_checkpoint["checkpoint_id"]:
                fail(
                    "checkpoint_results must follow the exact planned checkpoint order",
                    f"{result_path}.checkpoint_id",
                    details={"expected": expected_checkpoint["checkpoint_id"]},
                )
            checkpoint_status = expect_enum(
                result["status"], f"{result_path}.status", CHECKPOINT_STATUS_VALUES
            )
            checkpoint_statuses.append(checkpoint_status)
            expect_string(result["observed"], f"{result_path}.observed")
            result_evidence_ids = expect_id_list(
                result["evidence_ids"],
                f"{result_path}.evidence_ids",
                nonempty=checkpoint_status != "not-run",
            )
            unknown_evidence = sorted(set(result_evidence_ids) - execution_evidence_ids)
            if unknown_evidence:
                fail(
                    "checkpoint result references evidence outside its execution",
                    f"{result_path}.evidence_ids",
                    details=unknown_evidence,
                )
            if checkpoint_status in {"blocked", "not-run"} and not result.get("reason"):
                fail(f"{checkpoint_status} checkpoint requires reason", f"{result_path}.reason")
            if "reason" in result:
                expect_string(result["reason"], f"{result_path}.reason")
            step = workflow_steps[expected_checkpoint["workflow_step_id"]]
            if step["source"]["kind"] == "unknown" and checkpoint_status in {"pass", "fail"}:
                fail(
                    "a checkpoint with an unknown expectation cannot pass or fail",
                    f"{result_path}.status",
                )
        derived_status = derive_checkpoint_disposition(checkpoint_statuses)
        if derived_status == "not-run":
            derived_status = "blocked"
        if status != derived_status:
            fail(
                "execution status is inconsistent with checkpoint results",
                f"{item_path}.status",
                details={"expected": derived_status, "received": status},
            )
        if "notes" in execution and execution["notes"] is not None:
            expect_string(execution["notes"], f"{item_path}.notes")
        if status == "blocked" and not execution.get("blocked_reason"):
            fail("blocked execution requires blocked_reason", item_path)
        if "blocked_reason" in execution and execution["blocked_reason"] is not None:
            expect_string(execution["blocked_reason"], f"{item_path}.blocked_reason")
        attempts_by_id[attempt_id] = execution

    validate_cleanup(handoff["cleanup"], f"{path}.cleanup", used_evidence_ids=evidence_ids)

    findings = expect_list(handoff["findings"], f"{path}.findings")
    candidate_ids: set[str] = set()
    referenced_attempts: set[str] = set()
    observed_finding_attempts: set[str] = set()
    for index, raw in enumerate(findings):
        item_path = f"{path}.findings[{index}]"
        finding = expect_object(raw, item_path)
        expect_keys(
            finding,
            item_path,
            required={
                "candidate_id",
                "case_ids",
                "identity",
                "title",
                "description",
                "preconditions",
                "steps",
                "actual",
                "expected",
                "attempt_ids",
                "observed_attempt_ids",
                "reproduction_mode",
                "impact",
                "severity_proposed",
                "confidence",
                "anchor",
                "affected_variants",
                "evidence_ids",
                "sensitivity",
                "acceptance_criteria",
                "cleanup",
            },
            optional={"workaround", "related", "hypothesis"},
        )
        candidate_id = expect_stable_id(finding["candidate_id"], f"{item_path}.candidate_id")
        if candidate_id in candidate_ids:
            fail("duplicate candidate_id within handoff", f"{item_path}.candidate_id")
        candidate_ids.add(candidate_id)
        finding_case_ids = expect_id_list(finding["case_ids"], f"{item_path}.case_ids", nonempty=True)
        unknown_cases = sorted(set(finding_case_ids) - case_ids)
        if unknown_cases:
            fail("unknown case_id", f"{item_path}.case_ids", details=unknown_cases)
        identity = validate_finding_identity(finding["identity"], f"{item_path}.identity")
        if identity["scope_id"] not in scope_ids:
            fail("unknown scope_id", f"{item_path}.identity.scope_id")
        for case_id in finding_case_ids:
            case = coverage_by_id[case_id]
            for identity_field, case_field in (("scope_id", "scope_id"), ("workflow_id", "workflow_id")):
                if identity[identity_field] != case[case_field]:
                    fail(
                        f"identity {identity_field} does not match referenced coverage",
                        f"{item_path}.identity.{identity_field}",
                        details={"case_id": case_id, "expected": case[case_field]},
                    )
            if case.get("module_id") and identity["module_id"] != case["module_id"]:
                fail(
                    "identity module_id does not match referenced coverage",
                    f"{item_path}.identity.module_id",
                    details={"case_id": case_id, "expected": case["module_id"]},
                )
            if identity["expected_invariant_id"] not in case["expected_invariants"]:
                fail(
                    "identity expected_invariant_id is absent from referenced coverage",
                    f"{item_path}.identity.expected_invariant_id",
                    details={"case_id": case_id},
                )
        expect_shell_safe_argument(finding["title"], f"{item_path}.title")
        expect_string_list(finding["preconditions"], f"{item_path}.preconditions")
        steps = expect_list(finding["steps"], f"{item_path}.steps", nonempty=True)
        for step_index, raw_step in enumerate(steps):
            step_path = f"{item_path}.steps[{step_index}]"
            step = expect_object(raw_step, step_path)
            expect_keys(step, step_path, required={"step", "action"})
            if expect_int(step["step"], f"{step_path}.step", minimum=1) != step_index + 1:
                fail("step numbers must be contiguous and start at 1", f"{step_path}.step")
            expect_string(step["action"], f"{step_path}.action")
        for field in ("description", "actual", "expected", "impact"):
            expect_string(finding[field], f"{item_path}.{field}")
        finding_attempts = expect_id_list(finding["attempt_ids"], f"{item_path}.attempt_ids", nonempty=True)
        observed_attempts = expect_id_list(finding["observed_attempt_ids"], f"{item_path}.observed_attempt_ids", nonempty=True)
        referenced_attempts.update(finding_attempts)
        observed_finding_attempts.update(observed_attempts)
        if set(finding_attempts) - attempt_ids:
            fail("finding references unknown attempt_id", f"{item_path}.attempt_ids", details=sorted(set(finding_attempts) - attempt_ids))
        if set(observed_attempts) - set(finding_attempts):
            fail("observed_attempt_ids must be a subset of attempt_ids", f"{item_path}.observed_attempt_ids")
        wrong_cases = sorted(
            attempt_id for attempt_id in finding_attempts if attempts_by_id[attempt_id]["case_id"] not in finding_case_ids
        )
        if wrong_cases:
            fail("finding attempts must belong to a referenced case", f"{item_path}.attempt_ids", details=wrong_cases)
        nonfailed_observations = sorted(
            attempt_id
            for attempt_id in observed_attempts
            if attempts_by_id[attempt_id]["status"] not in {"fail", "needs-product-decision"}
        )
        if nonfailed_observations:
            fail(
                "observed finding attempts must have execution status fail or needs-product-decision",
                f"{item_path}.observed_attempt_ids",
                details=nonfailed_observations,
            )
        for observed_attempt_id in observed_attempts:
            observed_execution = attempts_by_id[observed_attempt_id]
            observed_case = coverage_by_id[observed_execution["case_id"]]
            step_by_checkpoint = {
                checkpoint["checkpoint_id"]: checkpoint["workflow_step_id"]
                for checkpoint in observed_case["checkpoints"]
            }
            matching_results = [
                result
                for result in observed_execution["checkpoint_results"]
                if step_by_checkpoint[result["checkpoint_id"]] == identity["action_id"]
                and result["status"] in {"fail", "needs-product-decision"}
            ]
            if not matching_results:
                fail(
                    "finding action_id must identify a failed or product-decision workflow checkpoint",
                    f"{item_path}.identity.action_id",
                    details={"attempt_id": observed_attempt_id},
                )
        expect_enum(finding["reproduction_mode"], f"{item_path}.reproduction_mode", REPRODUCTION_VALUES)
        expect_enum(finding["severity_proposed"], f"{item_path}.severity_proposed", RISK_VALUES)
        expect_enum(finding["confidence"], f"{item_path}.confidence", CONFIDENCE_VALUES)
        anchor = expect_object(finding["anchor"], f"{item_path}.anchor")
        expect_keys(anchor, f"{item_path}.anchor", required={"kind", "reference"})
        expect_enum(anchor["kind"], f"{item_path}.anchor.kind", {"requirement", "wcag", "design-system", "heuristic", "product-convention"})
        expect_string(anchor["reference"], f"{item_path}.anchor.reference")
        variants = expect_list(finding["affected_variants"], f"{item_path}.affected_variants", nonempty=True)
        planned_variant_docs = {canonical_json(coverage_by_id[case_id]["variants"]) for case_id in finding_case_ids}
        for variant_index, variant in enumerate(variants):
            variant_path = f"{item_path}.affected_variants[{variant_index}]"
            variant_value = expect_object(variant, variant_path)
            if canonical_json(variant_value) not in planned_variant_docs:
                fail("affected variant must match a referenced coverage row", variant_path)
        finding_evidence_ids = expect_id_list(finding["evidence_ids"], f"{item_path}.evidence_ids", nonempty=True)
        if set(finding_evidence_ids) - evidence_ids:
            fail("finding references unknown evidence_id", f"{item_path}.evidence_ids", details=sorted(set(finding_evidence_ids) - evidence_ids))
        observed_evidence_ids = {
            item["evidence_id"]
            for attempt_id in observed_attempts
            for item in attempts_by_id[attempt_id]["evidence"]
        }
        if set(finding_evidence_ids) - observed_evidence_ids:
            fail(
                "finding evidence must belong to an observed failed attempt",
                f"{item_path}.evidence_ids",
                details=sorted(set(finding_evidence_ids) - observed_evidence_ids),
            )
        sensitivity = expect_object(finding["sensitivity"], f"{item_path}.sensitivity")
        expect_keys(sensitivity, f"{item_path}.sensitivity", required={"classification", "redaction_review", "public_safe"})
        expect_enum(sensitivity["classification"], f"{item_path}.sensitivity.classification", set(SENSITIVITY_RANK))
        expect_enum(sensitivity["redaction_review"], f"{item_path}.sensitivity.redaction_review", {"passed", "failed", "pending"})
        expect_bool(sensitivity["public_safe"], f"{item_path}.sensitivity.public_safe")
        criteria = expect_list(finding["acceptance_criteria"], f"{item_path}.acceptance_criteria")
        criterion_ids: set[str] = set()
        for criterion_index, raw_criterion in enumerate(criteria):
            criterion_path = f"{item_path}.acceptance_criteria[{criterion_index}]"
            criterion = expect_object(raw_criterion, criterion_path)
            expect_keys(criterion, criterion_path, required={"criterion_id", "outcome"})
            criterion_id = expect_stable_id(criterion["criterion_id"], f"{criterion_path}.criterion_id")
            if criterion_id in criterion_ids:
                fail("duplicate criterion_id", f"{criterion_path}.criterion_id")
            criterion_ids.add(criterion_id)
            expect_string(criterion["outcome"], f"{criterion_path}.outcome")
        expect_enum(finding["cleanup"], f"{item_path}.cleanup", {"completed", "not-required", "blocked", "pending"})
        for field in ("workaround", "hypothesis"):
            if field in finding and finding[field] is not None:
                expect_string(finding[field], f"{item_path}.{field}")
        if "related" in finding:
            expect_string_list(finding["related"], f"{item_path}.related")
    orphan_failures = sorted(
        attempt_id
        for attempt_id, execution in attempts_by_id.items()
        if execution["status"] == "fail" and attempt_id not in observed_finding_attempts
    )
    orphan_decisions = sorted(
        attempt_id
        for attempt_id, execution in attempts_by_id.items()
        if execution["status"] == "needs-product-decision" and attempt_id not in referenced_attempts
    )
    if orphan_failures or orphan_decisions:
        fail(
            "fail and needs-product-decision executions require a candidate finding",
            f"{path}.findings",
            details={"unreferenced_failures": orphan_failures, "unreferenced_product_decisions": orphan_decisions},
        )
    if has_secret(handoff):
        fail(
            "handoff contains a secret-like value; redact the source artifact and validate again",
            path,
        )
    return handoff


def validate_triage(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    triage = validate_top(value, "triage", path, required={"decisions"})
    if triage["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    target = plan["contract"]["ticketing"].get("target")
    target_id = target.get("target_id") if target else None
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(triage["decisions"], f"{path}.decisions")):
        item_path = f"{path}.decisions[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "finding_key",
                "disposition",
                "severity",
                "canonical_title",
                "expected_behavior_confirmed",
                "duplicate_resolution",
                "ticket_target_id",
                "lead_reviewed",
            },
            optional={"duplicate_of", "canonical_candidate_id", "notes"},
        )
        finding_key = expect_string(item["finding_key"], f"{item_path}.finding_key")
        if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", finding_key):
            fail("invalid finding_key", f"{item_path}.finding_key")
        if finding_key in seen:
            fail("duplicate triage decision", f"{item_path}.finding_key")
        seen.add(finding_key)
        disposition = expect_enum(item["disposition"], f"{item_path}.disposition", TRIAGE_VALUES)
        expect_enum(item["severity"], f"{item_path}.severity", RISK_VALUES)
        expect_shell_safe_argument(item["canonical_title"], f"{item_path}.canonical_title")
        expect_bool(item["expected_behavior_confirmed"], f"{item_path}.expected_behavior_confirmed")
        expect_enum(item["duplicate_resolution"], f"{item_path}.duplicate_resolution", {"distinct", "duplicate", "not-applicable", "unresolved"})
        expect_stable_id(item["ticket_target_id"], f"{item_path}.ticket_target_id")
        if target_id is not None and item["ticket_target_id"] != target_id:
            fail("ticket_target_id does not match the plan", f"{item_path}.ticket_target_id")
        expect_bool(item["lead_reviewed"], f"{item_path}.lead_reviewed")
        if disposition == "duplicate" and not item.get("duplicate_of"):
            fail("duplicate disposition requires duplicate_of", item_path)
        if "duplicate_of" in item:
            duplicate_of = expect_string(item["duplicate_of"], f"{item_path}.duplicate_of")
            if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", duplicate_of):
                fail("invalid duplicate_of finding key", f"{item_path}.duplicate_of")
        if "canonical_candidate_id" in item:
            expect_stable_id(item["canonical_candidate_id"], f"{item_path}.canonical_candidate_id")
        if "notes" in item and item["notes"] is not None:
            expect_string(item["notes"], f"{item_path}.notes")
    return triage


def validate_tracker_scan(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    scan = validate_top(
        value,
        "tracker-scan",
        path,
        required={"searches", "provider_field_validation"},
    )
    if scan["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    expected_provider_fields = required_provider_fields(
        plan["contract"]["ticketing"].get("target")
    )
    provider_validation = expect_object(
        scan["provider_field_validation"],
        f"{path}.provider_field_validation",
    )
    expect_keys(
        provider_validation,
        f"{path}.provider_field_validation",
        required={"status", "required_fields", "observed_fields", "evidence"},
    )
    provider_status = expect_enum(
        provider_validation["status"],
        f"{path}.provider_field_validation.status",
        {"passed", "not-required", "failed"},
    )
    declared_fields = expect_string_list(
        provider_validation["required_fields"],
        f"{path}.provider_field_validation.required_fields",
    )
    if declared_fields != expected_provider_fields:
        fail(
            "provider field validation does not match the planned target",
            f"{path}.provider_field_validation.required_fields",
            details={"expected": expected_provider_fields, "received": declared_fields},
        )
    expect_string(
        provider_validation["evidence"],
        f"{path}.provider_field_validation.evidence",
    )
    observed_fields: dict[str, dict[str, Any]] = {}
    for field_index, raw_field in enumerate(
        expect_list(
            provider_validation["observed_fields"],
            f"{path}.provider_field_validation.observed_fields",
        )
    ):
        field_path = f"{path}.provider_field_validation.observed_fields[{field_index}]"
        field = expect_object(raw_field, field_path)
        expect_keys(
            field,
            field_path,
            required={"reference_name", "data_type", "read_only"},
        )
        reference_name = expect_string(field["reference_name"], f"{field_path}.reference_name")
        if reference_name in observed_fields:
            fail("duplicate observed provider field", f"{field_path}.reference_name")
        expect_string(field["data_type"], f"{field_path}.data_type")
        expect_bool(field["read_only"], f"{field_path}.read_only")
        observed_fields[reference_name] = field
    if not expected_provider_fields:
        if provider_status != "not-required" or observed_fields:
            fail(
                "provider field validation must be not-required for this target",
                f"{path}.provider_field_validation",
            )
    elif provider_status == "not-required":
        fail(
            "provider field validation is required for this target",
            f"{path}.provider_field_validation.status",
        )
    elif provider_status == "passed":
        if set(observed_fields) != set(expected_provider_fields):
            fail(
                "passed provider field validation requires exact observed fields",
                f"{path}.provider_field_validation.observed_fields",
                details={
                    "expected": expected_provider_fields,
                    "received": sorted(observed_fields),
                },
            )
        for reference_name in expected_provider_fields:
            observed = observed_fields[reference_name]
            if observed["data_type"] != "html" or observed["read_only"]:
                fail(
                    "required provider fields must be writable HTML fields",
                    f"{path}.provider_field_validation.observed_fields",
                    details={"reference_name": reference_name},
                )
    if has_secret(provider_validation):
        fail(
            "provider field validation contains a secret-like value; retain only sanitized evidence",
            f"{path}.provider_field_validation",
        )
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(scan["searches"], f"{path}.searches")):
        item_path = f"{path}.searches[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"tracking_key", "performed", "exact_title", "metadata_validation", "matches"})
        key = expect_string(item["tracking_key"], f"{item_path}.tracking_key")
        if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", key):
            fail("invalid tracking_key", f"{item_path}.tracking_key")
        if key in seen:
            fail("duplicate tracker search", f"{item_path}.tracking_key")
        seen.add(key)
        expect_bool(item["performed"], f"{item_path}.performed")
        expect_string(item["exact_title"], f"{item_path}.exact_title")
        expect_enum(item["metadata_validation"], f"{item_path}.metadata_validation", {"passed", "not-required", "failed"})
        for match_index, raw_match in enumerate(expect_list(item["matches"], f"{item_path}.matches")):
            match_path = f"{item_path}.matches[{match_index}]"
            match = expect_object(raw_match, match_path)
            expect_keys(
                match,
                match_path,
                required={
                    "url",
                    "external_id",
                    "state",
                    "title",
                    "key_match",
                    "title_match",
                    "observed_tracking_key",
                    "key_evidence",
                },
                optional={"requested_metadata_satisfied", "observed_metadata"},
            )
            match_url = expect_url(match["url"], f"{match_path}.url")
            external_id = expect_string(match["external_id"], f"{match_path}.external_id")
            target = plan["contract"]["ticketing"].get("target")
            if target and not ticket_url_matches_target(match_url, external_id, target):
                fail("tracker match URL does not belong to the planned target", f"{match_path}.url")
            expect_enum(match["state"], f"{match_path}.state", {"open", "closed", "resolved", "unknown"})
            match_title = expect_string(match["title"], f"{match_path}.title")
            key_match = expect_bool(match["key_match"], f"{match_path}.key_match")
            title_match = expect_bool(match["title_match"], f"{match_path}.title_match")
            if title_match != (canonical_text(match_title) == canonical_text(item["exact_title"])):
                fail("title_match must equal the exact normalized title comparison", f"{match_path}.title_match")
            observed_key = match["observed_tracking_key"]
            key_evidence = match["key_evidence"]
            if key_match:
                if expect_string(observed_key, f"{match_path}.observed_tracking_key") != key:
                    fail("observed tracking key must equal the searched key", f"{match_path}.observed_tracking_key")
                expect_string(key_evidence, f"{match_path}.key_evidence")
            else:
                if observed_key is not None:
                    observed_key = expect_string(observed_key, f"{match_path}.observed_tracking_key")
                    if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", observed_key):
                        fail("invalid observed tracking key", f"{match_path}.observed_tracking_key")
                    if observed_key == key:
                        fail("key_match must be true when the observed key equals the searched key", f"{match_path}.key_match")
                if key_evidence is not None:
                    expect_string(key_evidence, f"{match_path}.key_evidence")
            if "requested_metadata_satisfied" in match:
                expect_bool(match["requested_metadata_satisfied"], f"{match_path}.requested_metadata_satisfied")
            if "observed_metadata" in match:
                metadata = expect_object(match["observed_metadata"], f"{match_path}.observed_metadata")
                expect_keys(metadata, f"{match_path}.observed_metadata", required={"labels", "tags"})
                expect_string_list(metadata["labels"], f"{match_path}.observed_metadata.labels")
                expect_string_list(metadata["tags"], f"{match_path}.observed_metadata.tags")
            if match.get("requested_metadata_satisfied") is True:
                if "observed_metadata" not in match:
                    fail(
                        "requested_metadata_satisfied requires observed_metadata",
                        f"{match_path}.observed_metadata",
                    )
                observed = match["observed_metadata"]
                requested_labels = set(plan["contract"]["ticketing"].get("requested_labels", []))
                requested_tags = set(plan["contract"]["ticketing"].get("requested_tags", []))
                if requested_labels - set(observed["labels"]) or requested_tags - set(observed["tags"]):
                    fail(
                        "observed metadata does not satisfy requested tracker metadata",
                        f"{match_path}.requested_metadata_satisfied",
                    )
    return scan


def validate_ticket_record_against_manifest(
    item: dict[str, Any],
    manifest: dict[str, Any],
    path: str,
    *,
    conflict: bool = False,
) -> None:
    entry = next(
        (candidate for candidate in manifest["entries"] if candidate["tracking_key"] == item["tracking_key"]),
        None,
    )
    exit_code = EXIT_TICKET_CONFLICT if conflict else EXIT_VALIDATION

    def reject(code: str, message: str, *, details: Any = None) -> None:
        raise HarnessError(exit_code, code, message, path=path, details=details)

    if entry is None:
        reject("UNKNOWN_TRACKING_KEY", "tracking key is not present in the manifest")
    operation = entry["operation"]
    status = item["status"]
    if status not in RESULTS_BY_OPERATION[operation]:
        reject(
            "TICKET_OPERATION_RESULT_MISMATCH",
            "ticket result is incompatible with the manifest operation",
            details={"operation": operation, "status": status},
        )
    should_be_verified = status in {"created", "reused"}
    if item["verified"] is not should_be_verified:
        reject(
            "TICKET_VERIFICATION_MISMATCH",
            "only successfully created or reused results may be verified",
            details={"status": status, "verified": item["verified"]},
        )
    if operation == "reuse" and status == "reused":
        dedupe = entry["dedupe"]
        if item.get("url") != dedupe.get("matched_url") or item.get("external_id") != dedupe.get("matched_external_id"):
            reject(
                "REUSE_RESULT_MISMATCH",
                "reused ticket URL and external ID must match the manifest dedupe result",
            )
    if status in {"created", "reused", "partial"}:
        target = manifest.get("target")
        if not target or not ticket_url_matches_target(item.get("url", ""), str(item.get("external_id", "")), target):
            reject(
                "TICKET_DESTINATION_MISMATCH",
                "ticket result URL does not match the manifest target and external ID",
                details={"url": item.get("url")},
            )
    if operation == "create" and status == "created":
        requested_labels = set(entry["requested_labels"])
        requested_tags = set(entry["requested_tags"])
        if requested_labels - set(item.get("applied_labels", [])) or requested_tags - set(item.get("applied_tags", [])):
            reject(
                "TICKET_METADATA_MISMATCH",
                "created ticket result does not verify all requested labels and tags",
            )
    target = manifest.get("target")
    field_records = item.get("verified_fields", [])
    field_evidence = item.get("field_verification_evidence")
    azure_create = bool(
        operation == "create"
        and status == "created"
        and target
        and target["provider"] == "azure"
    )
    if azure_create:
        expected_fields = entry.get("azure_fields") or {}
        observed = {
            field["reference_name"]: field["content_digest"]
            for field in field_records
        }
        expected_digests = {
            reference_name: document_digest(content)
            for reference_name, content in expected_fields.items()
        }
        if observed != expected_digests or not field_evidence:
            reject(
                "TICKET_FIELD_VERIFICATION_MISMATCH",
                "created Azure work item requires exact read-back proof for every manifest field",
                details={
                    "expected_fields": sorted(expected_digests),
                    "verified_fields": sorted(observed),
                },
            )
    elif field_records or field_evidence:
        reject(
            "TICKET_FIELD_VERIFICATION_UNEXPECTED",
            "provider field verification is allowed only for a created Azure work item",
        )


def validate_ticket_results(
    value: Any,
    run_id: str,
    path: str = "$",
    *,
    expected_manifest_digest: str | None = None,
    manifest: dict[str, Any] | None = None,
    conflict: bool = False,
) -> dict[str, Any]:
    if manifest is None:
        fail("ticket-results validation requires the exact bound manifest", path)
    results = validate_top(value, "ticket-results", path, required={"results", "manifest_digest"})
    if results["run_id"] != run_id:
        fail("run_id does not match", f"{path}.run_id")
    manifest_digest = expect_digest(results["manifest_digest"], f"{path}.manifest_digest")
    canonical_manifest_digest = document_digest(manifest)
    expected_digest = expected_manifest_digest or canonical_manifest_digest
    if manifest_digest != expected_digest or manifest_digest != canonical_manifest_digest:
        fail("ticket results are bound to a different manifest", f"{path}.manifest_digest")
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(results["results"], f"{path}.results")):
        item_path = f"{path}.results[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"tracking_key", "status", "verified"},
            optional={
                "url",
                "external_id",
                "message",
                "applied_labels",
                "applied_tags",
                "verified_fields",
                "field_verification_evidence",
            },
        )
        key = expect_string(item["tracking_key"], f"{item_path}.tracking_key")
        if key in seen:
            fail("duplicate ticket result", f"{item_path}.tracking_key")
        seen.add(key)
        expect_enum(item["status"], f"{item_path}.status", TICKET_RESULT_VALUES)
        expect_bool(item["verified"], f"{item_path}.verified")
        if item["status"] in {"created", "reused", "partial"}:
            if "url" not in item or "external_id" not in item:
                fail("created, reused, and partial results require url and external_id", item_path)
            expect_url(item["url"], f"{item_path}.url")
            expect_string(item["external_id"], f"{item_path}.external_id")
        if item["status"] == "failed" and not item.get("message"):
            fail("failed result requires message", item_path)
        if "message" in item:
            expect_string(item["message"], f"{item_path}.message")
        for field in ("applied_labels", "applied_tags"):
            if field in item:
                expect_string_list(item[field], f"{item_path}.{field}")
        seen_verified_fields: set[str] = set()
        for field_index, raw_field in enumerate(
            expect_list(item.get("verified_fields", []), f"{item_path}.verified_fields")
        ):
            field_path = f"{item_path}.verified_fields[{field_index}]"
            field = expect_object(raw_field, field_path)
            expect_keys(field, field_path, required={"reference_name", "content_digest"})
            reference_name = expect_string(field["reference_name"], f"{field_path}.reference_name")
            if reference_name in seen_verified_fields:
                fail("duplicate verified provider field", f"{field_path}.reference_name")
            seen_verified_fields.add(reference_name)
            expect_digest(field["content_digest"], f"{field_path}.content_digest")
        if "field_verification_evidence" in item:
            expect_string(item["field_verification_evidence"], f"{item_path}.field_verification_evidence")
        if has_secret(item):
            fail(
                "ticket result contains a secret-like value; retain only sanitized verification evidence",
                item_path,
            )
        validate_ticket_record_against_manifest(item, manifest, item_path, conflict=conflict)
    return results


def canonical_ticket_target(target: dict[str, Any]) -> dict[str, str]:
    if target["provider"] == "github":
        return {
            "provider": "github",
            "owner": canonical_text(target["owner"]).casefold(),
            "repo": canonical_text(target["repo"]).casefold(),
        }
    return {
        "provider": "azure",
        "organization": canonical_text(target["organization"]).casefold(),
        "project": canonical_text(target["project"]).casefold(),
        "work_item_type": canonical_text(target["work_item_type"]).casefold(),
    }


def required_provider_fields(target: dict[str, Any] | None) -> list[str]:
    if not target or target["provider"] != "azure":
        return []
    fields = ["System.Description"]
    if canonical_text(target["work_item_type"]).casefold() == "bug":
        fields.extend(
            [
                "Microsoft.VSTS.TCM.ReproSteps",
                "Microsoft.VSTS.TCM.SystemInfo",
            ]
        )
    return fields


def finding_key(identity: dict[str, Any]) -> str:
    canonical = {key: canonical_text(str(identity[key])) for key in sorted(identity)}
    return digest("qaf", canonical)


def tracking_key(target: dict[str, Any], finding: str) -> str:
    return digest("qa", {"finding_key": finding, "ticket_target": canonical_ticket_target(target)})


def evidence_dimension(kind: str) -> str:
    return "ui" if kind in {"ui", "screenshot", "video"} else kind


def unique_sorted(values: Iterable[Any]) -> list[Any]:
    table: dict[str, Any] = {}
    for value in values:
        table[canonical_json(value)] = value
    return [table[key] for key in sorted(table)]


def derive_disposition(executions: list[dict[str, Any]]) -> str:
    statuses = {item["status"] for item in executions}
    for status in ("fail", "needs-product-decision", "blocked", "pass"):
        if status in statuses:
            return status
    return "not-run"


def derive_checkpoint_disposition(statuses: Iterable[str]) -> str:
    status_set = set(statuses)
    for status in ("fail", "needs-product-decision", "blocked", "not-run", "pass"):
        if status in status_set:
            return status
    return "not-run"


def summarize_checkpoints(case: dict[str, Any], executions: list[dict[str, Any]]) -> tuple[dict[str, int], list[str]]:
    counts = {status: 0 for status in sorted(CHECKPOINT_STATUS_VALUES)}
    gaps: list[str] = []
    for checkpoint in case["checkpoints"]:
        checkpoint_id = checkpoint["checkpoint_id"]
        statuses = [
            result["status"]
            for execution in executions
            for result in execution["checkpoint_results"]
            if result["checkpoint_id"] == checkpoint_id
        ]
        disposition = derive_checkpoint_disposition(statuses)
        counts[disposition] += 1
        if disposition in {"blocked", "not-run", "needs-product-decision"}:
            gaps.append(checkpoint_id)
    return counts, gaps


def has_secret(value: Any) -> bool:
    text = canonical_json(value)
    return any(pattern.search(text) for pattern in SECRET_PATTERNS)


def load_handoffs(directory: Path, plan: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    if not directory.is_dir():
        raise HarnessError(EXIT_VALIDATION, "HANDOFF_DIRECTORY_NOT_FOUND", f"not a directory: {directory}", path=str(directory))
    paths = sorted(path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == ".json")
    if not paths:
        raise HarnessError(EXIT_VALIDATION, "NO_HANDOFFS", "handoff directory contains no JSON files", path=str(directory))
    return [(path.name, validate_handoff(read_json(path), plan, f"{path.name}:$")) for path in paths]


def build_role_packets(plan: dict[str, Any]) -> dict[str, Any]:
    packets = []
    used_roles = {case["owner"] for case in plan["coverage"]} | {
        "lead",
        "functional",
        "regression",
        "ux-accessibility",
    }
    for role in sorted(used_roles):
        owned = [case for case in plan["coverage"] if case["owner"] == role]
        assignments = plan["coverage"] if role == "lead" or (role in {"functional", "regression", "ux-accessibility"} and not owned) else owned
        assigned_workflow_ids = {case["workflow_id"] for case in assignments}
        packets.append(
            {
                "role": role,
                "responsibilities": ROLES[role],
                "contract": plan["contract"],
                "workflows": [
                    workflow
                    for workflow in plan["workflows"]
                    if workflow["workflow_id"] in assigned_workflow_ids
                ],
                "assignments": sorted(assignments, key=lambda item: item["case_id"]),
                "assignment_mode": "oversight" if role == "lead" else ("owned" if owned else "cross-cutting-review"),
                "handoff_kind": None if role == "lead" else "handoff",
            }
        )
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "role-packets",
        "run_id": plan["run_id"],
        "packets": packets,
    }


def build_scan_plan(plan: dict[str, Any], ledger: dict[str, Any]) -> dict[str, Any]:
    validate_ledger(ledger, plan, "ledger:$")
    target = plan["contract"]["ticketing"].get("target")
    if target is None:
        raise HarnessError(EXIT_GATE, "TARGET_UNRESOLVED", "scan-plan requires an exact ticket target")
    provider_fields = required_provider_fields(target)
    searches = []
    for finding in ledger["findings"]:
        key = tracking_key(target, finding["finding_key"])
        plain_title = canonical_text(finding["title"])
        title = f"[Bug] {plain_title}" if target["provider"] == "github" and not plain_title.startswith("[Bug] ") else plain_title
        searches.append(
            {
                "finding_key": finding["finding_key"],
                "tracking_key": key,
                "exact_title": title,
                "tracking_key_query": f'"Tracking key: {key}"',
                "title_query": title,
            }
        )
    searches.sort(key=lambda item: item["tracking_key"])
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "scan-plan",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "ledger_digest": document_digest(ledger),
            "target": target,
            "required_provider_fields": provider_fields,
            "searches": searches,
        }
    )
def build_template(kind: str, run_id: str) -> dict[str, Any]:
    """Return a minimal validator-shaped document for agent authoring."""

    if kind == "plan":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "plan",
            "run_id": run_id,
            "contract": {
                "objective": "Replace with the observable QA objective.",
                "completion_tier": "targeted-regression",
                "scope": [
                    {
                        "scope_id": "example-workflow",
                        "kind": "workflow",
                        "critical": True,
                        "includes": ["Replace with an in-scope surface."],
                        "excludes": [],
                    }
                ],
                "target": {
                    "base_url": "REPLACE_WITH_TARGET_URL",
                    "environment": "REPLACE_WITH_ENVIRONMENT_NAME",
                    "environment_class": "staging",
                    "build_ref": "REPLACE_WITH_BUILD_REF_OR_UNKNOWN",
                    "allowed_origins": ["REPLACE_WITH_ALLOWED_ORIGIN"],
                },
                "browser_profiles": [
                    {
                        "profile_id": "chrome-desktop",
                        "browser": "chrome",
                        "os": "macos",
                        "viewport": {"width": 1440, "height": 900},
                        "device_scale_factor": 2,
                    }
                ],
                "personas": [{"persona_id": "default-user", "test_account_ref": "replace-with-sanitized-reference"}],
                "safety": {
                    "mutation_policy": "test-data-only",
                    "test_data_namespace": "qa-example",
                    "forbidden_actions": ["real-purchase", "real-recipient-message"],
                    "cleanup": "required",
                },
                "discovery": {
                    "policy": "risk-triggered",
                    "status": "not-required",
                    "reasons": ["The example workflow is fully specified by the run request."],
                    "evidence": [],
                    "unknowns": [],
                    "cleanup": {
                        "status": "not-required",
                        "evidence": [],
                        "artifacts": [],
                        "notes": "No discovery browser session was needed.",
                    },
                },
                "ticketing": {
                    "mode": "draft",
                    "required_evidence": ["ui", "console", "network"],
                    "max_new_tickets": 10,
                    "max_write_attempts": 2,
                },
            },
            "workflows": [
                {
                    "workflow_id": "primary-path",
                    "title": "Example multi-step workflow",
                    "prerequisites": [
                        {
                            "prerequisite_id": "sanitized-account-ready",
                            "statement": "A sanitized test account is ready.",
                            "source": {
                                "kind": "user-instruction",
                                "reference": "replace-with-run-request-reference",
                            },
                        }
                    ],
                    "entry_step_ids": ["open-workflow"],
                    "terminal_step_ids": ["submit"],
                    "steps": [
                        {
                            "step_id": "open-workflow",
                            "action": "Open the planned workflow.",
                            "expected_state": "The first actionable state is visible.",
                            "source": {
                                "kind": "user-instruction",
                                "reference": "replace-with-run-request-reference",
                            },
                        },
                        {
                            "step_id": "complete-input",
                            "action": "Complete the required workflow input.",
                            "expected_state": "The workflow permits progression after valid input.",
                            "source": {
                                "kind": "requirement",
                                "reference": "replace-with-requirement-reference",
                            },
                        },
                        {
                            "step_id": "submit",
                            "action": "Submit the completed workflow.",
                            "expected_state": "The completed state is visible and persists.",
                            "source": {
                                "kind": "requirement",
                                "reference": "completion-persists",
                            },
                        },
                    ],
                    "transitions": [
                        {
                            "transition_id": "open-to-input",
                            "from_step_id": "open-workflow",
                            "to_step_id": "complete-input",
                            "condition": "The workflow is available to the selected persona.",
                            "unmet_behavior": "Access is denied with an actionable explanation.",
                            "source": {
                                "kind": "user-instruction",
                                "reference": "replace-with-run-request-reference",
                            },
                        },
                        {
                            "transition_id": "input-to-submit",
                            "from_step_id": "complete-input",
                            "to_step_id": "submit",
                            "condition": "All required input is valid.",
                            "unmet_behavior": "Progression is blocked and validation identifies the unresolved input.",
                            "source": {
                                "kind": "requirement",
                                "reference": "replace-with-requirement-reference",
                            },
                        },
                    ],
                }
            ],
            "coverage": [
                {
                    "case_id": "example-workflow.primary-path.desktop",
                    "scope_id": "example-workflow",
                    "module_id": "example-module",
                    "workflow_id": "primary-path",
                    "scenario_id": "successful-completion",
                    "title": "Primary path completes and persists",
                    "risk": "critical",
                    "critical": True,
                    "owner": "functional",
                    "variants": {"browser_profile": "chrome-desktop", "persona": "default-user"},
                    "expected_invariants": ["completion-persists"],
                    "required_evidence": ["ui", "console", "network"],
                    "checkpoints": [
                        {"checkpoint_id": "open", "workflow_step_id": "open-workflow"},
                        {
                            "checkpoint_id": "input-complete",
                            "workflow_step_id": "complete-input",
                            "via_transition_id": "open-to-input",
                        },
                        {
                            "checkpoint_id": "submitted",
                            "workflow_step_id": "submit",
                            "via_transition_id": "input-to-submit",
                        },
                    ],
                },
                {
                    "case_id": "example-workflow.regression.desktop",
                    "scope_id": "example-workflow",
                    "module_id": "example-module",
                    "workflow_id": "primary-path",
                    "scenario_id": "critical-baseline-regression",
                    "title": "Critical baseline and adjacent behavior remain intact",
                    "risk": "critical",
                    "critical": True,
                    "owner": "regression",
                    "variants": {"browser_profile": "chrome-desktop", "persona": "default-user"},
                    "expected_invariants": ["baseline-remains-intact"],
                    "required_evidence": ["ui", "console", "network"],
                    "checkpoints": [
                        {"checkpoint_id": "open", "workflow_step_id": "open-workflow"},
                        {
                            "checkpoint_id": "input-complete",
                            "workflow_step_id": "complete-input",
                            "via_transition_id": "open-to-input",
                        },
                        {
                            "checkpoint_id": "submitted",
                            "workflow_step_id": "submit",
                            "via_transition_id": "input-to-submit",
                        },
                    ],
                },
                {
                    "case_id": "example-workflow.ux-keyboard.desktop",
                    "scope_id": "example-workflow",
                    "module_id": "example-module",
                    "workflow_id": "primary-path",
                    "scenario_id": "keyboard-and-responsive-review",
                    "title": "Workflow remains usable with keyboard and at responsive boundaries",
                    "risk": "high",
                    "critical": False,
                    "owner": "ux-accessibility",
                    "variants": {"browser_profile": "chrome-desktop", "persona": "default-user"},
                    "expected_invariants": ["keyboard-workflow-usable"],
                    "required_evidence": ["ui", "console", "network", "accessibility"],
                    "checkpoints": [
                        {"checkpoint_id": "open", "workflow_step_id": "open-workflow"},
                        {
                            "checkpoint_id": "input-complete",
                            "workflow_step_id": "complete-input",
                            "via_transition_id": "open-to-input",
                        },
                        {
                            "checkpoint_id": "submitted",
                            "workflow_step_id": "submit",
                            "via_transition_id": "input-to-submit",
                        },
                    ],
                },
            ],
        }
    if kind == "handoff":
        attempt_id = "functional-example:primary-path:01"
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "handoff",
            "run_id": run_id,
            "source": {"agent_id": "functional-example", "role": "functional"},
            "executions": [
                {
                    "attempt_id": attempt_id,
                    "case_id": "example-workflow.primary-path.desktop",
                    "status": "fail",
                    "observed_at": "2026-01-01T00:00:00Z",
                    "browser_profile": "chrome-desktop",
                    "persona": "default-user",
                    "evidence": [
                        {
                            "evidence_id": "example-ui",
                            "kind": "screenshot",
                            "path": "artifacts/example-ui.png",
                            "redaction_status": "reviewed-safe",
                        },
                        {
                            "evidence_id": "example-console",
                            "kind": "console",
                            "summary": "No correlated console error was observed.",
                            "redaction_status": "reviewed-safe",
                        },
                        {
                            "evidence_id": "example-network",
                            "kind": "network",
                            "summary": "The expected request completed but the UI state did not persist.",
                            "redaction_status": "reviewed-safe",
                        },
                    ],
                    "checkpoint_results": [
                        {
                            "checkpoint_id": "open",
                            "status": "pass",
                            "observed": "The first actionable state was visible.",
                            "evidence_ids": ["example-ui"],
                        },
                        {
                            "checkpoint_id": "input-complete",
                            "status": "pass",
                            "observed": "Valid input permitted progression.",
                            "evidence_ids": ["example-ui", "example-network"],
                        },
                        {
                            "checkpoint_id": "submitted",
                            "status": "fail",
                            "observed": "The completed state disappeared after submission.",
                            "evidence_ids": ["example-ui", "example-console", "example-network"],
                        },
                    ],
                    "notes": "Replace this example with the observed browser execution.",
                }
            ],
            "findings": [
                {
                    "candidate_id": "example-persistence-failure",
                    "case_ids": ["example-workflow.primary-path.desktop"],
                    "identity": {
                        "scope_id": "example-workflow",
                        "module_id": "example-module",
                        "workflow_id": "primary-path",
                        "route_pattern": "/example",
                        "state_id": "submitted",
                        "action_id": "submit",
                        "failure_code": "completion-not-persisted",
                        "expected_invariant_id": "completion-persists",
                    },
                    "title": "Completion state does not persist",
                    "description": (
                        "Submitting the completed workflow reports success, but the resulting completed "
                        "state disappears immediately and remains absent after reload."
                    ),
                    "preconditions": ["A sanitized test account is ready."],
                    "steps": [
                        {"step": 1, "action": "Open the planned workflow."},
                        {"step": 2, "action": "Complete and submit the primary action."},
                    ],
                    "actual": "The completed state is lost after submission.",
                    "expected": "The completed state persists after submission.",
                    "attempt_ids": [attempt_id],
                    "observed_attempt_ids": [attempt_id],
                    "reproduction_mode": "deterministic",
                    "impact": "A user cannot rely on the completed state.",
                    "severity_proposed": "high",
                    "confidence": "confirmed",
                    "anchor": {"kind": "requirement", "reference": "completion-persists"},
                    "affected_variants": [
                        {"browser_profile": "chrome-desktop", "persona": "default-user"}
                    ],
                    "evidence_ids": ["example-ui", "example-console", "example-network"],
                    "sensitivity": {
                        "classification": "none",
                        "redaction_review": "passed",
                        "public_safe": True,
                    },
                    "acceptance_criteria": [
                        {
                            "criterion_id": "completion-persists-after-submit",
                            "outcome": "The completed state remains visible after submission and reload.",
                        }
                    ],
                    "cleanup": "completed",
                    "hypothesis": "Not recorded",
                }
            ],
            "cleanup": {
                "status": "completed",
                "evidence": [
                    {
                        "evidence_id": "example-cleanup",
                        "kind": "ui",
                        "summary": "Synthetic test data was removed.",
                        "redaction_status": "reviewed-safe",
                    }
                ],
                "artifacts": [
                    {
                        "artifact_id": "example-generated-draft",
                        "kind": "application-draft",
                        "ownership": "current-run",
                        "disposition": "discarded",
                        "evidence_ids": ["example-cleanup"],
                    }
                ],
                "notes": "Replace with direct cleanup evidence for this run.",
            },
        }
    if kind == "triage":
        example_identity = {
            "scope_id": "example-workflow",
            "module_id": "example-module",
            "workflow_id": "primary-path",
            "route_pattern": "/example",
            "state_id": "submitted",
            "action_id": "submit",
            "failure_code": "completion-not-persisted",
            "expected_invariant_id": "completion-persists",
        }
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "triage",
            "run_id": run_id,
            "decisions": [
                {
                    "finding_key": finding_key(example_identity),
                    "disposition": "validated",
                    "severity": "high",
                    "canonical_title": "Completion state does not persist",
                    "expected_behavior_confirmed": True,
                    "duplicate_resolution": "not-applicable",
                    "ticket_target_id": "replace-target-id",
                    "lead_reviewed": True,
                    "notes": "Replace with the Lead's evidence-backed triage rationale.",
                }
            ],
        }
    if kind == "tracker-scan":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "tracker-scan",
            "run_id": run_id,
            "provider_field_validation": {
                "status": "not-required",
                "required_fields": [],
                "observed_fields": [],
                "evidence": "Replace with target provider-field validation evidence.",
            },
            "searches": [
                {
                    "tracking_key": "qa-v1-000000000000000000000000",
                    "performed": False,
                    "exact_title": "Replace with scan-plan exact_title",
                    "metadata_validation": "not-required",
                    "matches": [
                        {
                            "url": "REPLACE_WITH_MATCH_URL_OR_REMOVE_THIS_ENTRY",
                            "external_id": "replace-external-id",
                            "state": "unknown",
                            "title": "Replace with observed tracker title",
                            "key_match": False,
                            "title_match": False,
                            "observed_tracking_key": None,
                            "key_evidence": None,
                            "requested_metadata_satisfied": False,
                            "observed_metadata": {"labels": [], "tags": []},
                        }
                    ],
                }
            ],
        }
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "ticket-results",
        "run_id": run_id,
        "manifest_digest": "REPLACE_WITH_MANIFEST_DIGEST",
        "results": [
            {
                "tracking_key": "qa-v1-000000000000000000000000",
                "status": "held",
                "verified": False,
                "message": "Replace with the exact manifest operation outcome.",
            }
        ],
    }


def merge_run(plan: dict[str, Any], handoffs: list[tuple[str, dict[str, Any]]], triage: dict[str, Any] | None) -> dict[str, Any]:
    executions: dict[str, dict[str, Any]] = {}
    evidence: dict[str, dict[str, Any]] = {}
    candidates: dict[str, tuple[str, dict[str, Any]]] = {}

    for filename, handoff in handoffs:
        source = handoff["source"]
        for raw_execution in handoff["executions"]:
            execution = dict(raw_execution)
            execution["source_agent"] = source["agent_id"]
            execution["source_role"] = source["role"]
            for raw_evidence in execution["evidence"]:
                evidence_item = dict(raw_evidence)
                previous_evidence = evidence.get(evidence_item["evidence_id"])
                if previous_evidence is not None and canonical_json(previous_evidence) != canonical_json(evidence_item):
                    raise HarnessError(
                        EXIT_MERGE_CONFLICT,
                        "EVIDENCE_ID_CONFLICT",
                        "the same evidence_id has different content",
                        details={"evidence_id": evidence_item["evidence_id"], "source": filename},
                    )
                evidence[evidence_item["evidence_id"]] = evidence_item
            execution_without_evidence = dict(execution)
            execution_without_evidence["evidence"] = sorted(execution["evidence"], key=lambda item: item["evidence_id"])
            previous = executions.get(execution["attempt_id"])
            if previous is not None and canonical_json(previous) != canonical_json(execution_without_evidence):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "ATTEMPT_ID_CONFLICT",
                    "the same attempt_id has different content",
                    details={"attempt_id": execution["attempt_id"], "source": filename},
                )
            executions[execution["attempt_id"]] = execution_without_evidence
        for raw_candidate in handoff["findings"]:
            candidate = dict(raw_candidate)
            candidate["source_agent"] = source["agent_id"]
            candidate["source_role"] = source["role"]
            candidate_key = f"{source['agent_id']}::{candidate['candidate_id']}"
            previous_candidate = candidates.get(candidate_key)
            if previous_candidate is not None and canonical_json(previous_candidate[1]) != canonical_json(candidate):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "CANDIDATE_ID_CONFLICT",
                    "the same source candidate_id has different content",
                    details={"candidate_id": candidate_key, "source": filename},
                )
            candidates[candidate_key] = (filename, candidate)

    coverage_results: list[dict[str, Any]] = []
    for case in sorted(plan["coverage"], key=lambda item: item["case_id"]):
        case_executions = sorted(
            (execution for execution in executions.values() if execution["case_id"] == case["case_id"]),
            key=lambda item: item["attempt_id"],
        )
        dimensions = {
            evidence_dimension(item["kind"])
            for execution in case_executions
            for item in execution["evidence"]
            if item["redaction_status"] == "reviewed-safe"
        }
        checkpoint_counts, checkpoint_gaps = summarize_checkpoints(case, case_executions)
        coverage_results.append(
            {
                "case": case,
                "disposition": derive_disposition(case_executions),
                "executions": case_executions,
                "evidence_dimensions": sorted(dimensions),
                "evidence_gaps": sorted(set(case["required_evidence"]) - dimensions),
                "checkpoint_counts": checkpoint_counts,
                "checkpoint_gaps": checkpoint_gaps,
            }
        )

    triage_map = {item["finding_key"]: item for item in (triage or {}).get("decisions", [])}
    grouped: dict[str, list[dict[str, Any]]] = {}
    for _, candidate in candidates.values():
        grouped.setdefault(finding_key(candidate["identity"]), []).append(candidate)

    unknown_triage = sorted(set(triage_map) - set(grouped))
    if unknown_triage:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "UNKNOWN_TRIAGE_FINDING",
            "triage references a finding not present in the handoffs",
            details=unknown_triage,
        )
    for decision_key, decision in triage_map.items():
        disposition = decision["disposition"]
        is_duplicate = disposition == "duplicate"
        if is_duplicate != (decision.get("duplicate_resolution") == "duplicate"):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "INCOHERENT_DUPLICATE_DECISION",
                "duplicate disposition and duplicate_resolution must agree",
                details={"finding_key": decision_key},
            )
        if disposition in {"duplicate", "not-a-defect"} and (
            not decision.get("lead_reviewed") or not decision.get("notes")
        ):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "UNREVIEWED_SUPPRESSION",
                "suppression requires Lead review and a nonempty rationale",
                details={"finding_key": decision_key},
            )
        if is_duplicate:
            duplicate_of = decision.get("duplicate_of")
            target_decision = triage_map.get(duplicate_of)
            if duplicate_of not in grouped or duplicate_of == decision_key:
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "INVALID_DUPLICATE_TARGET",
                    "duplicate_of must reference a different finding in this ledger",
                    details={"finding_key": decision_key, "duplicate_of": duplicate_of},
                )
            if not target_decision or target_decision.get("disposition") != "validated":
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "NONCANONICAL_DUPLICATE_TARGET",
                    "duplicate_of must reference a Lead-validated canonical finding",
                    details={"finding_key": decision_key, "duplicate_of": duplicate_of},
                )
        elif decision.get("duplicate_of"):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "INCOHERENT_DUPLICATE_DECISION",
                "duplicate_of is allowed only for duplicate disposition",
                details={"finding_key": decision_key},
            )

    merged_findings: list[dict[str, Any]] = []
    for key in sorted(grouped):
        group = sorted(grouped[key], key=lambda item: (item["source_agent"], item["candidate_id"]))
        identities = {canonical_json(item["identity"]) for item in group}
        if len(identities) != 1:
            raise HarnessError(EXIT_MERGE_CONFLICT, "FINDING_KEY_COLLISION", "finding key collision detected", details={"finding_key": key})
        criterion_by_id: dict[str, str] = {}
        for item in group:
            for criterion in item["acceptance_criteria"]:
                outcome = canonical_text(criterion["outcome"])
                previous_outcome = criterion_by_id.get(criterion["criterion_id"])
                if previous_outcome is not None and previous_outcome != outcome:
                    raise HarnessError(
                        EXIT_MERGE_CONFLICT,
                        "ACCEPTANCE_CRITERION_CONFLICT",
                        "the same criterion_id has different outcomes",
                        details={
                            "finding_key": key,
                            "criterion_id": criterion["criterion_id"],
                            "outcomes": sorted({previous_outcome, outcome}),
                        },
                    )
                criterion_by_id[criterion["criterion_id"]] = outcome
        decision = triage_map.get(key)
        qualified_candidates = {
            f"{item['source_agent']}::{item['candidate_id']}": item for item in group
        }
        selected_candidate = (decision or {}).get("canonical_candidate_id")
        if selected_candidate and selected_candidate not in qualified_candidates:
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "UNKNOWN_CANONICAL_CANDIDATE",
                "triage canonical_candidate_id is not part of the merged finding",
                details={"finding_key": key, "canonical_candidate_id": selected_candidate},
            )
        primary = qualified_candidates[selected_candidate] if selected_candidate else group[0]
        canonical_signatures = {
            canonical_json(
                {
                    "description": canonical_text(item["description"]),
                    "preconditions": item["preconditions"],
                    "steps": item["steps"],
                    "expected": canonical_text(item["expected"]),
                    "acceptance_criteria": item["acceptance_criteria"],
                }
            )
            for item in group
        }
        canonical_conflict = len(canonical_signatures) > 1 and not selected_candidate
        attempt_ids = sorted({attempt for item in group for attempt in item["attempt_ids"]})
        observed_attempt_ids = sorted({attempt for item in group for attempt in item["observed_attempt_ids"]})
        evidence_ids = sorted({evidence_id for item in group for evidence_id in item["evidence_ids"]})
        finding_evidence = [evidence[evidence_id] for evidence_id in evidence_ids]
        criteria = unique_sorted(
            {"criterion_id": criterion["criterion_id"], "outcome": canonical_text(criterion["outcome"])}
            for item in ([primary] if selected_candidate else group)
            for criterion in item["acceptance_criteria"]
        )
        classification = max(
            (item["sensitivity"]["classification"] for item in group),
            key=lambda item: SENSITIVITY_RANK[item],
        )
        all_redaction_reviewed = all(
            item["sensitivity"]["redaction_review"] == "passed" for item in group
        ) and all(item["redaction_status"] == "reviewed-safe" for item in finding_evidence)
        all_public_safe = all(item["sensitivity"]["public_safe"] for item in group)
        title = decision["canonical_title"] if decision else primary["title"]
        merged_findings.append(
            {
                "finding_key": key,
                "identity": primary["identity"],
                "title": title,
                "description": canonical_text(primary["description"]),
                "candidate_ids": sorted(f"{item['source_agent']}::{item['candidate_id']}" for item in group),
                "source_agents": sorted({item["source_agent"] for item in group}),
                "source_roles": sorted({item["source_role"] for item in group}),
                "case_ids": sorted({case_id for item in group for case_id in item["case_ids"]}),
                "primary_reproduction": {"preconditions": primary["preconditions"], "steps": primary["steps"]},
                "canonical_candidate_id": selected_candidate or f"{primary['source_agent']}::{primary['candidate_id']}",
                "canonical_conflict": canonical_conflict,
                "actual_observations": sorted({canonical_text(item["actual"]) for item in group}),
                "expected_observations": [canonical_text(primary["expected"])],
                "impact_observations": sorted({canonical_text(item["impact"]) for item in group}),
                "workarounds": sorted({canonical_text(item["workaround"]) for item in group if item.get("workaround")}),
                "hypotheses": sorted({canonical_text(item["hypothesis"]) for item in group if item.get("hypothesis")}),
                "related": sorted({related for item in group for related in item.get("related", [])}),
                "severity_proposals": sorted({item["severity_proposed"] for item in group}, key=lambda item: SEVERITY_RANK[item]),
                "confidence": max((item["confidence"] for item in group), key=lambda item: CONFIDENCE_RANK[item]),
                "reproduction_mode": max((item["reproduction_mode"] for item in group), key=lambda item: REPRODUCTION_RANK[item]),
                "occurrence": {
                    "attempts": len(attempt_ids),
                    "observed": len(observed_attempt_ids),
                    "rate": f"{len(observed_attempt_ids)}/{len(attempt_ids)}",
                    "attempt_ids": attempt_ids,
                    "observed_attempt_ids": observed_attempt_ids,
                },
                "anchors": unique_sorted(item["anchor"] for item in group),
                "affected_variants": unique_sorted(variant for item in group for variant in item["affected_variants"]),
                "evidence": sorted(finding_evidence, key=lambda item: item["evidence_id"]),
                "evidence_dimensions": sorted({evidence_dimension(item["kind"]) for item in finding_evidence}),
                "sensitivity": {
                    "classification": classification,
                    "redaction_reviewed": all_redaction_reviewed,
                    "public_safe": all_public_safe,
                    "secret_pattern_detected": has_secret(
                        {
                            "description": [item["description"] for item in group],
                            "actual": [item["actual"] for item in group],
                            "expected": [item["expected"] for item in group],
                            "evidence": finding_evidence,
                        }
                    ),
                },
                "acceptance_criteria": criteria,
                "cleanup_states": sorted({item["cleanup"] for item in group}),
                "triage": decision,
            }
        )

    similarity_groups: dict[str, list[str]] = {}
    for item in merged_findings:
        identity = dict(item["identity"])
        identity.pop("failure_code")
        signature = digest("qas", identity)
        similarity_groups.setdefault(signature, []).append(item["finding_key"])
    probable_duplicates = [
        {"group_key": signature, "finding_keys": sorted(keys)}
        for signature, keys in sorted(similarity_groups.items())
        if len(keys) > 1
    ]

    return seal_artifact({
        "schema_version": SCHEMA_VERSION,
        "kind": "ledger",
        "run_id": plan["run_id"],
        "plan_digest": document_digest(plan),
        "contract": plan["contract"],
        "coverage": coverage_results,
        "findings": merged_findings,
        "probable_duplicate_groups": probable_duplicates,
        "cleanup": [
            {
                "file": filename,
                "agent_id": handoff["source"]["agent_id"],
                "status": handoff["cleanup"]["status"],
                "evidence": sorted(handoff["cleanup"]["evidence"], key=lambda item: item["evidence_id"]),
                "artifacts": sorted(handoff["cleanup"]["artifacts"], key=lambda item: item["artifact_id"]),
                "notes": handoff["cleanup"].get("notes"),
            }
            for filename, handoff in sorted(handoffs, key=lambda item: item[0])
        ],
        "sources": [
            {"file": filename, "agent_id": handoff["source"]["agent_id"], "role": handoff["source"]["role"]}
            for filename, handoff in sorted(handoffs, key=lambda item: item[0])
        ],
    })


def validate_ledger(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    ledger = expect_object(value, path)
    expect_keys(
        ledger,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "plan_digest",
            "content_digest",
            "contract",
            "coverage",
            "findings",
            "probable_duplicate_groups",
            "cleanup",
            "sources",
        },
    )
    if ledger["schema_version"] != SCHEMA_VERSION or ledger["kind"] != "ledger":
        fail("expected a sealed ledger artifact", path)
    if ledger["run_id"] != plan["run_id"]:
        fail("ledger run_id does not match plan", f"{path}.run_id")
    expected_plan_digest = document_digest(plan)
    if expect_digest(ledger["plan_digest"], f"{path}.plan_digest") != expected_plan_digest:
        fail(
            "ledger is bound to a different plan",
            f"{path}.plan_digest",
            details={"expected": expected_plan_digest, "received": ledger["plan_digest"]},
        )
    verify_artifact_seal(ledger, path)
    if canonical_json(ledger["contract"]) != canonical_json(plan["contract"]):
        fail("ledger contract does not match plan", f"{path}.contract")

    planned = {case["case_id"]: case for case in plan["coverage"]}
    coverage_rows = expect_list(ledger["coverage"], f"{path}.coverage")
    if len(coverage_rows) != len(planned):
        fail("ledger must contain exactly one row per planned case", f"{path}.coverage")
    seen_cases: set[str] = set()
    seen_attempts: set[str] = set()
    for index, raw in enumerate(coverage_rows):
        row_path = f"{path}.coverage[{index}]"
        row = expect_object(raw, row_path)
        expect_keys(
            row,
            row_path,
            required={
                "case",
                "disposition",
                "executions",
                "evidence_dimensions",
                "evidence_gaps",
                "checkpoint_counts",
                "checkpoint_gaps",
            },
        )
        case = expect_object(row["case"], f"{row_path}.case")
        case_id = expect_string(case.get("case_id"), f"{row_path}.case.case_id")
        if case_id not in planned or canonical_json(case) != canonical_json(planned[case_id]):
            fail("ledger coverage row does not match plan", f"{row_path}.case")
        if case_id in seen_cases:
            fail("duplicate coverage row", f"{row_path}.case.case_id")
        seen_cases.add(case_id)
        disposition = expect_enum(row["disposition"], f"{row_path}.disposition", FINAL_COVERAGE_VALUES)
        executions = expect_list(row["executions"], f"{row_path}.executions")
        for execution_index, execution_raw in enumerate(executions):
            execution_path = f"{row_path}.executions[{execution_index}]"
            execution = expect_object(execution_raw, execution_path)
            attempt_id = expect_string(execution.get("attempt_id"), f"{execution_path}.attempt_id")
            if attempt_id in seen_attempts:
                fail("duplicate attempt_id in ledger", f"{execution_path}.attempt_id")
            seen_attempts.add(attempt_id)
            if execution.get("case_id") != case_id:
                fail("execution case_id does not match coverage row", f"{execution_path}.case_id")
            expect_enum(execution.get("status"), f"{execution_path}.status", STATUS_VALUES)
            if execution.get("source_role") != case["owner"]:
                fail("execution role does not match planned owner", f"{execution_path}.source_role")
            checkpoint_results = expect_list(
                execution.get("checkpoint_results"), f"{execution_path}.checkpoint_results"
            )
            if len(checkpoint_results) != len(case["checkpoints"]):
                fail(
                    "ledger execution checkpoint count does not match its planned case",
                    f"{execution_path}.checkpoint_results",
                )
            for checkpoint_index, raw_result in enumerate(checkpoint_results):
                result_path = f"{execution_path}.checkpoint_results[{checkpoint_index}]"
                result = expect_object(raw_result, result_path)
                expected_checkpoint_id = case["checkpoints"][checkpoint_index]["checkpoint_id"]
                if result.get("checkpoint_id") != expected_checkpoint_id:
                    fail("ledger checkpoint order does not match its planned case", f"{result_path}.checkpoint_id")
                expect_enum(result.get("status"), f"{result_path}.status", CHECKPOINT_STATUS_VALUES)
        if derive_disposition(executions) != disposition:
            fail("coverage disposition is inconsistent with executions", f"{row_path}.disposition")
        dimensions = expect_string_list(row["evidence_dimensions"], f"{row_path}.evidence_dimensions")
        gaps = expect_string_list(row["evidence_gaps"], f"{row_path}.evidence_gaps")
        if gaps != sorted(set(case["required_evidence"]) - set(dimensions)):
            fail("coverage evidence_gaps are not derived from the plan", f"{row_path}.evidence_gaps")
        expected_checkpoint_counts, expected_checkpoint_gaps = summarize_checkpoints(case, executions)
        checkpoint_counts = expect_object(row["checkpoint_counts"], f"{row_path}.checkpoint_counts")
        if checkpoint_counts != expected_checkpoint_counts:
            fail("checkpoint_counts are not derived from executions", f"{row_path}.checkpoint_counts")
        checkpoint_gaps = expect_id_list(row["checkpoint_gaps"], f"{row_path}.checkpoint_gaps")
        if checkpoint_gaps != expected_checkpoint_gaps:
            fail("checkpoint_gaps are not derived from executions", f"{row_path}.checkpoint_gaps")
    if seen_cases != set(planned):
        fail("ledger is missing planned coverage", f"{path}.coverage", details=sorted(set(planned) - seen_cases))

    finding_keys: set[str] = set()
    for index, raw in enumerate(expect_list(ledger["findings"], f"{path}.findings")):
        item_path = f"{path}.findings[{index}]"
        item = expect_object(raw, item_path)
        required_fields = {
            "finding_key",
            "identity",
            "title",
            "description",
            "candidate_ids",
            "source_agents",
            "source_roles",
            "case_ids",
            "primary_reproduction",
            "canonical_candidate_id",
            "canonical_conflict",
            "actual_observations",
            "expected_observations",
            "impact_observations",
            "workarounds",
            "hypotheses",
            "related",
            "severity_proposals",
            "confidence",
            "reproduction_mode",
            "occurrence",
            "anchors",
            "affected_variants",
            "evidence",
            "evidence_dimensions",
            "sensitivity",
            "acceptance_criteria",
            "cleanup_states",
            "triage",
        }
        expect_keys(item, item_path, required=required_fields)
        identity = validate_finding_identity(item["identity"], f"{item_path}.identity")
        expected_key = finding_key(identity)
        if item["finding_key"] != expected_key:
            fail("finding_key does not match finding identity", f"{item_path}.finding_key")
        if expected_key in finding_keys:
            fail("duplicate finding_key", f"{item_path}.finding_key")
        finding_keys.add(expected_key)
        case_ids = expect_id_list(item["case_ids"], f"{item_path}.case_ids", nonempty=True)
        if set(case_ids) - set(planned):
            fail("finding references unknown planned case", f"{item_path}.case_ids")
        expect_string(item["description"], f"{item_path}.description")
        expect_bool(item["canonical_conflict"], f"{item_path}.canonical_conflict")
        occurrence = expect_object(item["occurrence"], f"{item_path}.occurrence")
        expect_keys(occurrence, f"{item_path}.occurrence", required={"attempts", "observed", "rate", "attempt_ids", "observed_attempt_ids"})
        attempts = expect_id_list(occurrence["attempt_ids"], f"{item_path}.occurrence.attempt_ids")
        observed = expect_id_list(occurrence["observed_attempt_ids"], f"{item_path}.occurrence.observed_attempt_ids")
        if set(observed) - set(attempts):
            fail("observed attempts must be a subset of attempts", f"{item_path}.occurrence")
        if occurrence["attempts"] != len(attempts) or occurrence["observed"] != len(observed) or occurrence["rate"] != f"{len(observed)}/{len(attempts)}":
            fail("occurrence totals are inconsistent", f"{item_path}.occurrence")
        dimensions = sorted({evidence_dimension(item_value["kind"]) for item_value in expect_list(item["evidence"], f"{item_path}.evidence")})
        if item["evidence_dimensions"] != dimensions:
            fail("finding evidence_dimensions are inconsistent", f"{item_path}.evidence_dimensions")

    for index, raw in enumerate(expect_list(ledger["probable_duplicate_groups"], f"{path}.probable_duplicate_groups")):
        group_path = f"{path}.probable_duplicate_groups[{index}]"
        group = expect_object(raw, group_path)
        expect_keys(group, group_path, required={"group_key", "finding_keys"})
        keys = expect_string_list(group["finding_keys"], f"{group_path}.finding_keys", nonempty=True)
        if set(keys) - finding_keys:
            fail("probable duplicate group references unknown finding", f"{group_path}.finding_keys")

    for cleanup_index, raw_cleanup in enumerate(expect_list(ledger["cleanup"], f"{path}.cleanup")):
        cleanup_path = f"{path}.cleanup[{cleanup_index}]"
        cleanup = expect_object(raw_cleanup, cleanup_path)
        expect_keys(
            cleanup,
            cleanup_path,
            required={"file", "agent_id", "status", "evidence", "artifacts", "notes"},
        )
        expect_string(cleanup["file"], f"{cleanup_path}.file")
        expect_stable_id(cleanup["agent_id"], f"{cleanup_path}.agent_id")
        validate_cleanup(
            {
                "status": cleanup["status"],
                "evidence": cleanup["evidence"],
                "artifacts": cleanup["artifacts"],
                **({"notes": cleanup["notes"]} if cleanup["notes"] is not None else {}),
            },
            cleanup_path,
        )
    expect_list(ledger["sources"], f"{path}.sources")
    return ledger


def validate_canonical_ledger(
    value: Any,
    plan: dict[str, Any],
    handoffs: list[tuple[str, dict[str, Any]]],
    triage: dict[str, Any] | None,
    path: str = "$",
) -> dict[str, Any]:
    """Validate and rederive a ledger from its immutable authority inputs."""

    ledger = validate_ledger(value, plan, path)
    validated_handoffs = [
        (filename, validate_handoff(handoff, plan, f"{filename}:$"))
        for filename, handoff in handoffs
    ]
    validated_triage = validate_triage(triage, plan, "triage:$") if triage is not None else None
    expected = merge_run(plan, validated_handoffs, validated_triage)
    if canonical_json(ledger) != canonical_json(expected):
        fail(
            "ledger does not equal the canonical artifact derived from plan, handoffs, and triage",
            path,
        )
    return ledger


def gate_reasons(
    finding: dict[str, Any],
    plan: dict[str, Any],
    probable_group_members: set[str],
    search: dict[str, Any] | None,
    provider_field_validation: dict[str, Any] | None,
) -> list[str]:
    reasons: list[str] = []
    decision = finding.get("triage")
    if not decision or not decision.get("lead_reviewed") or decision.get("disposition") != "validated":
        reasons.append("G001_LEAD_NOT_VALIDATED")
    if not decision or not decision.get("expected_behavior_confirmed"):
        reasons.append("G002_EXPECTED_BEHAVIOR_UNRESOLVED")
    identity = finding["identity"]
    workflow = next(item for item in plan["workflows"] if item["workflow_id"] == identity["workflow_id"])
    action_step = next(item for item in workflow["steps"] if item["step_id"] == identity["action_id"])
    if action_step["source"]["kind"] == "unknown":
        reasons.append("G021_EXPECTATION_SOURCE_UNKNOWN")
    occurrence = finding["occurrence"]
    if (
        finding["confidence"] not in {"confirmed", "high"}
        or finding["reproduction_mode"] == "unconfirmed"
        or occurrence["observed"] < 1
    ):
        reasons.append("G003_REPRODUCTION_INSUFFICIENT")
    if not any(item["kind"] in {"ui", "screenshot", "video", "console", "network", "accessibility"} for item in finding["evidence"]):
        reasons.append("G004_DIRECT_EVIDENCE_MISSING")
    required = set(plan["contract"]["ticketing"]["required_evidence"])
    if required - set(finding["evidence_dimensions"]):
        reasons.append("G005_REQUIRED_EVIDENCE_MISSING")
    if not finding["sensitivity"]["redaction_reviewed"] or finding["sensitivity"]["secret_pattern_detected"]:
        reasons.append("G006_REDACTION_NOT_REVIEWED")
    target = plan["contract"]["ticketing"].get("target")
    classification = finding["sensitivity"]["classification"]
    private_route = bool(
        target
        and target.get("visibility") == "private"
        and target.get("private_route_authorized") is True
        and bool(target.get("private_route_authorization_source"))
    )
    if classification != "none" and not private_route:
        reasons.append("G007_SENSITIVE_PRIVATE_ROUTE_REQUIRED")
    if classification == "none" and not finding["sensitivity"]["public_safe"]:
        reasons.append("G006_REDACTION_NOT_REVIEWED")
    if not target:
        reasons.append("G008_TARGET_UNRESOLVED")
    if probable_group_members and (not decision or decision.get("duplicate_resolution") in {None, "unresolved", "not-applicable"}):
        reasons.append("G012_DUPLICATE_DECISION_MISSING")
    if not finding["acceptance_criteria"]:
        reasons.append("G013_ACCEPTANCE_CRITERIA_MISSING")
    if finding.get("canonical_conflict"):
        reasons.append("G014_CONFLICT_UNRESOLVED")
    if plan["contract"]["ticketing"]["mode"] == "auto":
        if not search or not search.get("performed"):
            reasons.append("G009_TRACKER_SEARCH_MISSING")
        else:
            metadata_requested = bool(
                plan["contract"]["ticketing"].get("requested_labels")
                or plan["contract"]["ticketing"].get("requested_tags")
            )
            if search["metadata_validation"] == "failed" or (
                metadata_requested and search["metadata_validation"] != "passed"
            ):
                reasons.append("G015_METADATA_VALIDATION_FAILED")
        if required_provider_fields(target) and (
            not provider_field_validation
            or provider_field_validation.get("status") != "passed"
        ):
            reasons.append("G022_PROVIDER_FIELD_VALIDATION_FAILED")
    return sorted(set(reasons))


def md_escape(value: Any) -> str:
    text = canonical_text(str(value))
    text = text.replace("\\", "\\\\")
    return re.sub(r"([`*_{}\[\]<>#|])", r"\\\1", text)


def md_bullets(items: Iterable[str], *, checkbox: bool = False) -> str:
    prefix = "- [ ] " if checkbox else "- "
    values = list(items)
    return "\n".join(f"{prefix}{md_escape(value)}" for value in values) if values else "- None recorded"


def md_numbered(items: Iterable[str]) -> str:
    values = list(items)
    return "\n".join(f"{index}. {md_escape(value)}" for index, value in enumerate(values, start=1)) if values else "1. None recorded"


def display_json_value(value: Any) -> str:
    if isinstance(value, str):
        return canonical_text(value)
    return canonical_json(value)


def ticket_context(plan: dict[str, Any], finding: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Resolve provider-readable environment, variant, anchor, and retest details."""

    contract = plan["contract"]
    affected_ids = sorted(finding["case_ids"])
    affected = [case for case in plan["coverage"] if case["case_id"] in affected_ids]
    profile_map = {item["profile_id"]: item for item in contract["browser_profiles"]}
    persona_map = {item["persona_id"]: item for item in contract["personas"]}
    profile_ids = sorted({case["variants"]["browser_profile"] for case in affected})
    persona_ids = sorted({case["variants"]["persona"] for case in affected})
    roles = sorted({case["owner"] for case in affected})
    profile_lines = []
    for profile_id in profile_ids:
        profile = profile_map[profile_id]
        viewport = profile["viewport"]
        profile_lines.append(
            f"{profile_id}: browser {profile['browser']}; version {profile.get('version', 'Not recorded')}; "
            f"OS {profile['os']}; viewport {viewport['width']}x{viewport['height']}; "
            f"device scale {profile.get('device_scale_factor', 'Not recorded')}"
        )
    persona_lines = []
    for persona_id in persona_ids:
        persona = persona_map[persona_id]
        description = persona.get("description", "Not recorded")
        persona_lines.append(f"{persona_id}: {description}")
    flags = sorted(
        {
            display_json_value(case["variants"]["feature_flags"])
            for case in affected
            if "feature_flags" in case["variants"]
        }
    )
    test_data = sorted(
        {
            display_json_value(case["variants"]["test_data"])
            for case in affected
            if "test_data" in case["variants"]
        }
    )
    if not test_data:
        test_data = [f"namespace {contract['safety']['test_data_namespace']}"]
    anchors = sorted(f"{item['kind']}: {item['reference']}" for item in finding["anchors"])
    hypotheses = finding["hypotheses"] or ["Not recorded"]
    cleanup = finding["cleanup_states"] or ["Not recorded"]
    adjacent_ids = sorted(
        case["case_id"]
        for case in plan["coverage"]
        if case["case_id"] not in affected_ids
        and any(
            case["scope_id"] == selected["scope_id"]
            or case["workflow_id"] == selected["workflow_id"]
            or (case.get("module_id") and case.get("module_id") == selected.get("module_id"))
            for selected in affected
        )
    )
    parsed_base = urlsplit(contract["target"]["base_url"])
    context_items = [
        f"Base origin: {parsed_base.scheme}://{parsed_base.netloc}",
        f"Environment: {contract['target']['environment']}",
        f"Build: {contract['target']['build_ref']}",
        f"Browser/profile: {'; '.join(profile_lines) if profile_lines else 'Not recorded'}",
        f"Persona: {'; '.join(persona_lines) if persona_lines else 'Not recorded'}",
        f"Role: {'; '.join(roles) if roles else 'Not recorded'}",
        f"Feature flags: {'; '.join(flags) if flags else 'Not recorded'}",
        f"Test data: {'; '.join(test_data) if test_data else 'Not recorded'}",
    ]
    note_items = [
        f"Anchors: {'; '.join(anchors) if anchors else 'Not recorded'}",
        f"Hypothesis (not confirmed): {'; '.join(hypotheses)}",
        f"Cleanup: {'; '.join(cleanup)}",
        f"Affected case IDs: {'; '.join(affected_ids) if affected_ids else 'Not recorded'}",
        f"Regression scope: {'; '.join(adjacent_ids) if adjacent_ids else 'Not recorded'}",
        "Retest guidance: rerun the affected case IDs and acceptance criteria, then inspect UI, console, and network evidence.",
    ]
    return context_items, note_items


def render_ticket_body(plan: dict[str, Any], finding: dict[str, Any], key: str, provider: str) -> str:
    contract = plan["contract"]
    identity = finding["identity"]
    reproduction = finding["primary_reproduction"]
    steps = [step["action"] for step in reproduction["steps"]]
    evidence_lines = []
    for item in finding["evidence"]:
        detail = item.get("path") or item.get("summary") or "recorded"
        evidence_lines.append(f"{item['kind']}: {item['evidence_id']} — {detail}")
    criteria = [item["outcome"] for item in finding["acceptance_criteria"]]
    severity = finding.get("triage", {}).get("severity") if finding.get("triage") else finding["severity_proposals"][0]
    resolved_context, resolved_notes = ticket_context(plan, finding)
    context = "\n".join(
        [
            f"- Module: {md_escape(identity['module_id'])}",
            f"- Workflow: {md_escape(identity['workflow_id'])}",
            f"- Route/state: {md_escape(identity['route_pattern'])} / {md_escape(identity['state_id'])}",
            *(f"- {md_escape(item)}" for item in resolved_context),
        ]
    )
    details = "\n".join(
        [
            "### Preconditions",
            md_bullets(reproduction["preconditions"]),
            "",
            "### Steps to reproduce",
            md_numbered(steps),
            "",
            "### Actual behavior",
            md_bullets(finding["actual_observations"]),
        ]
    )
    notes = "\n".join(
        [
            f"- Severity: {severity}",
            f"- Confidence: {finding['confidence']}",
            f"- Occurrence: {finding['occurrence']['rate']}",
            f"- Impact: {md_escape('; '.join(finding['impact_observations']))}",
            f"- Evidence:\n{md_bullets(evidence_lines)}",
            f"- Workaround: {md_escape('; '.join(finding['workarounds'])) if finding['workarounds'] else 'None recorded'}",
            f"- Related: {md_escape('; '.join(finding['related'])) if finding['related'] else 'None recorded'}",
            *(f"- {md_escape(item)}" for item in resolved_notes),
            f"- QA run: {plan['run_id']}",
            f"- Finding key: {finding['finding_key']}",
            f"- Tracking key: {key}",
        ]
    )
    summary = (
        f"{md_escape(finding['description'])} "
        f"Impact: {md_escape('; '.join(finding['impact_observations']))}"
    )
    expected = md_bullets(finding["expected_observations"])
    if provider == "github":
        return "\n\n".join(
            [
                f"## Summary\n\n{summary}",
                f"## Context\n\n{context}",
                f"## Details\n\n{details}",
                f"## Expected Outcome\n\n{expected}\n\n**Acceptance Criteria**\n\n{md_bullets(criteria, checkbox=True)}",
                f"## Additional Notes\n\n{notes}",
            ]
        )
    return "\n\n".join(
        [
            f"## Summary\n\n{summary}",
            f"## Context\n\n{context}",
            f"## Details\n\n{details}",
            f"## Expected Outcome\n\n{expected}",
            f"## Acceptance Criteria\n\n{md_bullets(criteria, checkbox=True)}",
            f"## Additional Notes\n\n{notes}",
        ]
    )


def html_text(value: Any) -> str:
    return html.escape(canonical_text(str(value)), quote=True)


def html_list(items: Iterable[Any], *, ordered: bool = False) -> str:
    values = list(items)
    tag = "ol" if ordered else "ul"
    if not values:
        values = ["None recorded"]
    return f"<{tag}>" + "".join(f"<li>{html_text(value)}</li>" for value in values) + f"</{tag}>"


def render_ticket_html(plan: dict[str, Any], finding: dict[str, Any], key: str) -> str:
    """Render Azure Boards content as escaped HTML with real section headings."""

    contract = plan["contract"]
    identity = finding["identity"]
    reproduction = finding["primary_reproduction"]
    evidence_lines = [
        f"{item['kind']}: {item['evidence_id']} — {item.get('path') or item.get('summary') or 'recorded'}"
        for item in finding["evidence"]
    ]
    severity = finding.get("triage", {}).get("severity") if finding.get("triage") else finding["severity_proposals"][0]
    resolved_context, resolved_notes = ticket_context(plan, finding)
    summary = f"{finding['description']} Impact: {'; '.join(finding['impact_observations'])}"
    context_items = [
        f"Module: {identity['module_id']}",
        f"Workflow: {identity['workflow_id']}",
        f"Route/state: {identity['route_pattern']} / {identity['state_id']}",
        *resolved_context,
    ]
    note_items = [
        f"Severity: {severity}",
        f"Confidence: {finding['confidence']}",
        f"Occurrence: {finding['occurrence']['rate']}",
        f"Impact: {'; '.join(finding['impact_observations'])}",
        f"Workaround: {'; '.join(finding['workarounds']) if finding['workarounds'] else 'None recorded'}",
        f"Related: {'; '.join(finding['related']) if finding['related'] else 'None recorded'}",
        *resolved_notes,
        f"QA run: {plan['run_id']}",
        f"Finding key: {finding['finding_key']}",
        f"Tracking key: {key}",
    ]
    return "".join(
        [
            "<h2>Summary</h2>",
            f"<p>{html_text(summary)}</p>",
            "<h2>Context</h2>",
            html_list(context_items),
            "<h2>Details</h2>",
            "<h3>Preconditions</h3>",
            html_list(reproduction["preconditions"]),
            "<h3>Steps to reproduce</h3>",
            html_list((step["action"] for step in reproduction["steps"]), ordered=True),
            "<h3>Actual behavior</h3>",
            html_list(finding["actual_observations"]),
            "<h2>Expected Outcome</h2>",
            html_list(finding["expected_observations"]),
            "<h2>Acceptance Criteria</h2>",
            html_list((criterion["outcome"] for criterion in finding["acceptance_criteria"])),
            "<h2>Additional Notes</h2>",
            html_list(note_items),
            "<h3>Evidence</h3>",
            html_list(evidence_lines),
        ]
    )


def render_azure_bug_repro_steps_html(finding: dict[str, Any]) -> str:
    """Render the dedicated Azure Bug Repro Steps field."""

    reproduction = finding["primary_reproduction"]
    evidence_lines = [
        f"{item['kind']}: {item['evidence_id']} — {item.get('path') or item.get('summary') or 'recorded'}"
        for item in finding["evidence"]
    ]
    description = (
        f"{finding['description']} Impact: {'; '.join(finding['impact_observations'])}"
    )
    return "".join(
        [
            "<h3>Detailed finding</h3>",
            f"<p>{html_text(description)}</p>",
            "<h3>Preconditions</h3>",
            html_list(reproduction["preconditions"]),
            "<h3>Steps to reproduce</h3>",
            html_list((step["action"] for step in reproduction["steps"]), ordered=True),
            "<h3>Evidence</h3>",
            html_list(evidence_lines),
            "<h3>Acceptance criteria</h3>",
            html_list((criterion["outcome"] for criterion in finding["acceptance_criteria"])),
            "<h3>Actual behavior</h3>",
            html_list(finding["actual_observations"]),
            "<h3>Expected results</h3>",
            html_list(finding["expected_observations"]),
        ]
    )


def render_azure_bug_system_info_html(plan: dict[str, Any], finding: dict[str, Any]) -> str:
    """Render the dedicated Azure Bug System Info field."""

    resolved_context, _ = ticket_context(plan, finding)
    return "".join(
        [
            "<h3>Test environment</h3>",
            html_list(resolved_context),
        ]
    )


def build_manifest(plan: dict[str, Any], ledger: dict[str, Any], scan: dict[str, Any] | None) -> dict[str, Any]:
    validate_ledger(ledger, plan, "ledger:$")
    ticketing = plan["contract"]["ticketing"]
    target = ticketing.get("target")
    scan_map = {item["tracking_key"]: item for item in (scan or {}).get("searches", [])}
    provider_field_validation = (scan or {}).get("provider_field_validation")
    probable_members = {
        finding_key_value
        for group in ledger["probable_duplicate_groups"]
        for finding_key_value in group["finding_keys"]
    }
    entries: list[dict[str, Any]] = []
    for finding in ledger["findings"]:
        key = tracking_key(target, finding["finding_key"]) if target else digest(
            "qa", {"finding_key": finding["finding_key"], "ticket_target": "unresolved"}
        )
        search = scan_map.get(key)
        provider = target["provider"] if target else "unresolved"
        plain_title = canonical_text(finding["title"])
        provider_title = f"[Bug] {plain_title}" if provider == "github" and not plain_title.startswith("[Bug] ") else plain_title
        body_markdown = (
            render_ticket_body(plan, finding, key, "github")
            if provider == "github" or (provider == "unresolved" and ticketing["mode"] == "draft")
            else None
        )
        body_html = render_ticket_html(plan, finding, key) if provider == "azure" else None
        reasons = gate_reasons(
            finding,
            plan,
            probable_members & {finding["finding_key"]},
            search,
            provider_field_validation,
        )
        if has_secret(
            {
                "title": provider_title,
                "body_markdown": body_markdown,
                "body_html": body_html,
                "finding_source": finding,
                "requested_labels": ticketing.get("requested_labels", []),
                "requested_tags": ticketing.get("requested_tags", []),
                "target": target,
            }
        ):
            reasons.append("G006_REDACTION_NOT_REVIEWED")
        if search and search.get("performed") and canonical_text(search["exact_title"]) != provider_title:
            reasons.append("G018_TRACKER_TITLE_QUERY_MISMATCH")
        decision = finding.get("triage") or {}
        disposition = decision.get("disposition")
        mode = ticketing["mode"]
        all_matches = (search or {}).get("matches", [])
        key_matches = [match for match in all_matches if match["key_match"]]
        title_only_matches = [match for match in all_matches if match["title_match"] and not match["key_match"]]
        open_matches = [match for match in key_matches if match["state"] == "open"]
        closed_matches = [match for match in key_matches if match["state"] in {"closed", "resolved"}]
        metadata_requested = bool(ticketing.get("requested_labels") or ticketing.get("requested_tags"))
        if metadata_requested and len(open_matches) == 1 and len(key_matches) == 1:
            if open_matches[0].get("requested_metadata_satisfied") is not True:
                reasons.append("G020_REUSE_METADATA_NOT_VERIFIED")
        operation = "hold"
        matched_url = None
        matched_external_id = None
        matched_observed_tracking_key = None
        matched_key_evidence = None
        if disposition in {"duplicate", "not-a-defect"} or mode == "off":
            operation = "suppress"
            reasons = [] if disposition in {"duplicate", "not-a-defect"} else ["TICKETING_OFF"]
        elif mode == "draft":
            # A missing destination is expected for a provider-neutral draft, but
            # every content, evidence, privacy, triage, and duplicate gate must
            # pass before the finalizer may offer that draft for publication.
            draft_blockers = [reason for reason in reasons if reason != "G008_TARGET_UNRESOLVED"]
            operation = "hold" if draft_blockers else "draft"
        elif not reasons:
            if len(open_matches) == 1 and len(key_matches) == 1:
                operation = "reuse"
                matched_url = open_matches[0]["url"]
                matched_external_id = open_matches[0]["external_id"]
                matched_observed_tracking_key = open_matches[0]["observed_tracking_key"]
                matched_key_evidence = open_matches[0]["key_evidence"]
            elif closed_matches:
                operation = "hold"
                reasons.append("G011_CLOSED_MATCH_REVIEW_REQUIRED")
            elif len(key_matches) > 1:
                operation = "hold"
                reasons.append("G010_TRACKER_MATCH_AMBIGUOUS")
            elif title_only_matches:
                operation = "hold"
                reasons.append("G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED")
            elif key_matches:
                operation = "hold"
                reasons.append("G019_TRACKER_STATE_UNRESOLVED")
            else:
                operation = "create"
        elif search and len(key_matches) > 1:
            reasons.append("G010_TRACKER_MATCH_AMBIGUOUS")
        elif search and closed_matches:
            reasons.append("G011_CLOSED_MATCH_REVIEW_REQUIRED")
        elif search and title_only_matches:
            reasons.append("G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED")
        elif search and key_matches and not open_matches and not closed_matches:
            reasons.append("G019_TRACKER_STATE_UNRESOLVED")
        severity = decision.get("severity", finding["severity_proposals"][0])
        if mode == "off":
            body_markdown = None
            body_html = None
        azure_fields = None
        if provider == "azure" and mode != "off":
            azure_fields = {"System.Description": body_html}
            if canonical_text(target["work_item_type"]).casefold() == "bug":
                azure_fields.update(
                    {
                        "Microsoft.VSTS.TCM.ReproSteps": render_azure_bug_repro_steps_html(finding),
                        "Microsoft.VSTS.TCM.SystemInfo": render_azure_bug_system_info_html(plan, finding),
                    }
                )
        entries.append(
            {
                "finding_key": finding["finding_key"],
                "tracking_key": key,
                "operation": operation,
                "eligible": operation in {"create", "reuse"},
                "reason_codes": sorted(set(reasons)),
                "severity": severity,
                "title": provider_title,
                "body_markdown": body_markdown,
                "body_html": body_html,
                "azure_fields": azure_fields,
                "requested_labels": ticketing.get("requested_labels", []),
                "requested_tags": ticketing.get("requested_tags", []),
                "dedupe": {
                    "query": f'"Tracking key: {key}"',
                    "search_performed": bool(search and search.get("performed")),
                    "exact_key_match_count": len(key_matches),
                    "title_only_match_count": len(title_only_matches),
                    "matched_url": matched_url,
                    "matched_external_id": matched_external_id,
                    "matched_observed_tracking_key": matched_observed_tracking_key,
                    "matched_key_evidence": matched_key_evidence,
                },
                "retry_policy": {
                    "idempotency_key": key,
                    "max_write_attempts": ticketing.get("max_write_attempts", 2),
                    "retryable_outcomes": ["rate-limit", "transient-failure"],
                    "uncertain_outcome": "search-exact-tracking-key-before-retry",
                    "open_exact_key": "record-reused-do-not-create",
                    "no_exact_key_after_search": "retry-once-with-same-tracking-key",
                    "closed_title-only-or-ambiguous": "hold-do-not-retry",
                    "partial-or-verification-mismatch": "record-partial-do-not-create-replacement",
                },
            }
        )
    entries.sort(key=lambda item: (SEVERITY_RANK[item["severity"]], item["tracking_key"]))
    created_seen = 0
    for entry in entries:
        if entry["operation"] != "create":
            continue
        created_seen += 1
        if created_seen > ticketing["max_new_tickets"]:
            entry["operation"] = "hold"
            entry["eligible"] = False
            entry["reason_codes"] = sorted(set(entry["reason_codes"] + ["G016_NEW_TICKET_LIMIT_REACHED"]))
    for index, entry in enumerate(entries, start=1):
        entry["sequence"] = index
    counts = {status: sum(1 for item in entries if item["operation"] == status) for status in ("create", "reuse", "draft", "hold", "suppress")}
    return seal_artifact({
        "schema_version": SCHEMA_VERSION,
        "kind": "ticket-manifest",
        "run_id": plan["run_id"],
        "plan_digest": document_digest(plan),
        "ledger_digest": document_digest(ledger),
        "tracker_scan_digest": document_digest(scan) if scan is not None else None,
        "mode": ticketing["mode"],
        "target": target,
        "entries": entries,
        "counts": counts,
    })


def validate_manifest(
    value: Any,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    scan: dict[str, Any] | None = None,
    path: str = "$",
) -> dict[str, Any]:
    manifest = expect_object(value, path)
    expect_keys(
        manifest,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "plan_digest",
            "ledger_digest",
            "tracker_scan_digest",
            "content_digest",
            "mode",
            "target",
            "entries",
            "counts",
        },
    )
    if manifest["schema_version"] != SCHEMA_VERSION or manifest["kind"] != "ticket-manifest":
        fail("expected a sealed ticket-manifest artifact", path)
    if manifest["run_id"] != plan["run_id"] or manifest["run_id"] != ledger["run_id"]:
        fail("manifest run_id does not match plan and ledger", f"{path}.run_id")
    expected_plan_digest = document_digest(plan)
    expected_ledger_digest = document_digest(ledger)
    if expect_digest(manifest["plan_digest"], f"{path}.plan_digest") != expected_plan_digest:
        fail("manifest is bound to a different plan", f"{path}.plan_digest")
    if expect_digest(manifest["ledger_digest"], f"{path}.ledger_digest") != expected_ledger_digest:
        fail("manifest is bound to a different ledger", f"{path}.ledger_digest")
    if scan is not None:
        validate_tracker_scan(scan, plan, "tracker-scan:$")
        expected_scan_digest = document_digest(scan)
        if manifest["tracker_scan_digest"] != expected_scan_digest:
            fail("manifest is bound to a different tracker scan", f"{path}.tracker_scan_digest")
    elif manifest["tracker_scan_digest"] is not None:
        expect_digest(manifest["tracker_scan_digest"], f"{path}.tracker_scan_digest")
        fail("bound tracker scan is required to validate this manifest", f"{path}.tracker_scan_digest")
    verify_artifact_seal(manifest, path)
    if manifest["mode"] != plan["contract"]["ticketing"]["mode"]:
        fail("manifest mode does not match plan", f"{path}.mode")
    if canonical_json(manifest["target"]) != canonical_json(plan["contract"]["ticketing"].get("target")):
        fail("manifest target does not match plan", f"{path}.target")

    finding_map = {item["finding_key"]: item for item in ledger["findings"]}
    entries = expect_list(manifest["entries"], f"{path}.entries")
    if len(entries) != len(finding_map):
        fail("manifest must contain exactly one entry per ledger finding", f"{path}.entries")
    seen_findings: set[str] = set()
    seen_tracking: set[str] = set()
    target = manifest["target"]
    provider = target["provider"] if target else "unresolved"
    expected_order: list[tuple[int, str]] = []
    for index, raw in enumerate(entries):
        item_path = f"{path}.entries[{index}]"
        entry = expect_object(raw, item_path)
        expect_keys(
            entry,
            item_path,
            required={
                "finding_key",
                "tracking_key",
                "operation",
                "eligible",
                "reason_codes",
                "severity",
                "title",
                "body_markdown",
                "body_html",
                "azure_fields",
                "requested_labels",
                "requested_tags",
                "dedupe",
                "retry_policy",
                "sequence",
            },
        )
        finding_key_value = expect_string(entry["finding_key"], f"{item_path}.finding_key")
        if finding_key_value not in finding_map or finding_key_value in seen_findings:
            fail("manifest finding_key is unknown or duplicated", f"{item_path}.finding_key")
        seen_findings.add(finding_key_value)
        expected_tracking = tracking_key(target, finding_key_value) if target else digest(
            "qa", {"finding_key": finding_key_value, "ticket_target": "unresolved"}
        )
        if entry["tracking_key"] != expected_tracking or expected_tracking in seen_tracking:
            fail("manifest tracking_key is invalid or duplicated", f"{item_path}.tracking_key")
        seen_tracking.add(expected_tracking)
        operation = expect_enum(entry["operation"], f"{item_path}.operation", {"create", "reuse", "draft", "hold", "suppress"})
        eligible = expect_bool(entry["eligible"], f"{item_path}.eligible")
        if eligible != (operation in {"create", "reuse"}):
            fail("eligible is inconsistent with operation", f"{item_path}.eligible")
        reasons = expect_string_list(entry["reason_codes"], f"{item_path}.reason_codes")
        if operation in {"create", "reuse"} and reasons:
            fail("eligible entries must not have gate reasons", f"{item_path}.reason_codes")
        severity = expect_enum(entry["severity"], f"{item_path}.severity", RISK_VALUES)
        finding = finding_map[finding_key_value]
        plain_title = canonical_text(finding["title"])
        expected_title = f"[Bug] {plain_title}" if provider == "github" and not plain_title.startswith("[Bug] ") else plain_title
        if entry["title"] != expected_title:
            fail("manifest title does not match canonical provider title", f"{item_path}.title")
        if manifest["mode"] == "off":
            if (
                entry["body_markdown"] is not None
                or entry["body_html"] is not None
                or entry["azure_fields"] is not None
            ):
                fail("ticketing off must not retain a provider-formatted body", item_path)
            body = ""
        elif provider == "github":
            body = expect_string(entry["body_markdown"], f"{item_path}.body_markdown")
            if entry["body_html"] is not None:
                fail("GitHub manifest entry must not contain body_html", f"{item_path}.body_html")
            if entry["azure_fields"] is not None:
                fail("GitHub manifest entry must not contain Azure fields", f"{item_path}.azure_fields")
            headings = re.findall(r"^## ([^\n]+)$", body, flags=re.MULTILINE)
            if headings != ["Summary", "Context", "Details", "Expected Outcome", "Additional Notes"]:
                fail("GitHub body must contain the exact five H2 sections", f"{item_path}.body_markdown")
        elif provider == "azure":
            body = expect_string(entry["body_html"], f"{item_path}.body_html")
            if entry["body_markdown"] is not None:
                fail("Azure manifest entry must not contain body_markdown", f"{item_path}.body_markdown")
            headings = re.findall(r"<h2>([^<]+)</h2>", body)
            if headings != ["Summary", "Context", "Details", "Expected Outcome", "Acceptance Criteria", "Additional Notes"]:
                fail("Azure body must contain the exact six H2 elements", f"{item_path}.body_html")
            azure_fields = expect_object(entry["azure_fields"], f"{item_path}.azure_fields")
            expected_azure_fields = {"System.Description"}
            if canonical_text(target["work_item_type"]).casefold() == "bug":
                expected_azure_fields.update(
                    {
                        "Microsoft.VSTS.TCM.ReproSteps",
                        "Microsoft.VSTS.TCM.SystemInfo",
                    }
                )
            if set(azure_fields) != expected_azure_fields:
                fail(
                    "Azure fields do not match the selected work-item type",
                    f"{item_path}.azure_fields",
                    details={"expected": sorted(expected_azure_fields), "received": sorted(azure_fields)},
                )
            if azure_fields["System.Description"] != body:
                fail("Azure System.Description must match body_html", f"{item_path}.azure_fields.System.Description")
            for field_name, field_body in azure_fields.items():
                expect_string(field_body, f"{item_path}.azure_fields.{field_name}")
            if canonical_text(target["work_item_type"]).casefold() == "bug":
                repro_headings = re.findall(
                    r"<h3>([^<]+)</h3>",
                    azure_fields["Microsoft.VSTS.TCM.ReproSteps"],
                )
                if repro_headings != [
                    "Detailed finding",
                    "Preconditions",
                    "Steps to reproduce",
                    "Evidence",
                    "Acceptance criteria",
                    "Actual behavior",
                    "Expected results",
                ]:
                    fail(
                        "Azure Bug Repro Steps field has an invalid section structure",
                        f"{item_path}.azure_fields.Microsoft.VSTS.TCM.ReproSteps",
                    )
                system_headings = re.findall(
                    r"<h3>([^<]+)</h3>",
                    azure_fields["Microsoft.VSTS.TCM.SystemInfo"],
                )
                if system_headings != ["Test environment"]:
                    fail(
                        "Azure Bug System Info field has an invalid section structure",
                        f"{item_path}.azure_fields.Microsoft.VSTS.TCM.SystemInfo",
                    )
        else:
            if manifest["mode"] == "draft":
                body = expect_string(entry["body_markdown"], f"{item_path}.body_markdown")
                if entry["body_html"] is not None:
                    fail("unresolved draft must not contain body_html", f"{item_path}.body_html")
                if entry["azure_fields"] is not None:
                    fail("unresolved draft must not contain Azure fields", f"{item_path}.azure_fields")
                headings = re.findall(r"^## ([^\n]+)$", body, flags=re.MULTILINE)
                if headings != ["Summary", "Context", "Details", "Expected Outcome", "Additional Notes"]:
                    fail("unresolved draft body must contain the exact five H2 sections", f"{item_path}.body_markdown")
            else:
                if (
                    entry["body_markdown"] is not None
                    or entry["body_html"] is not None
                    or entry["azure_fields"] is not None
                ):
                    fail("unresolved non-draft target must not contain provider body", item_path)
                body = ""
        if operation in {"create", "reuse"} and has_secret(
            {
                "title": entry["title"],
                "body": body,
                "azure_fields": entry["azure_fields"],
                "labels": entry["requested_labels"],
                "tags": entry["requested_tags"],
            }
        ):
            fail("eligible ticket content contains a secret-like value", item_path)
        retry = expect_object(entry["retry_policy"], f"{item_path}.retry_policy")
        if retry.get("idempotency_key") != expected_tracking:
            fail("retry idempotency key does not match tracking key", f"{item_path}.retry_policy.idempotency_key")
        dedupe = expect_object(entry["dedupe"], f"{item_path}.dedupe")
        expect_keys(
            dedupe,
            f"{item_path}.dedupe",
            required={
                "query",
                "search_performed",
                "exact_key_match_count",
                "title_only_match_count",
                "matched_url",
                "matched_external_id",
                "matched_observed_tracking_key",
                "matched_key_evidence",
            },
        )
        if operation == "reuse" and not dedupe.get("matched_url"):
            fail("reuse entry requires a matched URL", f"{item_path}.dedupe.matched_url")
        if operation == "reuse" and not dedupe.get("matched_external_id"):
            fail("reuse entry requires a matched external ID", f"{item_path}.dedupe.matched_external_id")
        if operation == "reuse" and dedupe.get("matched_observed_tracking_key") != expected_tracking:
            fail("reuse entry requires exact observed tracking-key proof", f"{item_path}.dedupe.matched_observed_tracking_key")
        if operation == "reuse" and not dedupe.get("matched_key_evidence"):
            fail("reuse entry requires key evidence", f"{item_path}.dedupe.matched_key_evidence")
        if expect_int(entry["sequence"], f"{item_path}.sequence", minimum=1) != index + 1:
            fail("manifest sequence must be contiguous", f"{item_path}.sequence")
        expected_order.append((SEVERITY_RANK[severity], expected_tracking))
    if seen_findings != set(finding_map):
        fail("manifest omits ledger findings", f"{path}.entries")
    if expected_order != sorted(expected_order):
        fail("manifest entries are not in deterministic severity/key order", f"{path}.entries")
    counts = expect_object(manifest["counts"], f"{path}.counts")
    expected_counts = {
        status: sum(1 for item in entries if item["operation"] == status)
        for status in ("create", "reuse", "draft", "hold", "suppress")
    }
    if counts != expected_counts:
        fail("manifest counts are inconsistent with entries", f"{path}.counts")
    expected_manifest = build_manifest(plan, ledger, scan)
    if canonical_json(manifest) != canonical_json(expected_manifest):
        fail(
            "manifest does not equal the canonical artifact derived from plan, ledger, and tracker scan",
            path,
        )
    return manifest


def record_ticket_result(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    scan: dict[str, Any] | None,
    results: dict[str, Any] | None,
    record: dict[str, Any],
) -> tuple[dict[str, Any], str]:
    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(manifest, plan, ledger, scan, "manifest:$")
    candidate = {
        "schema_version": SCHEMA_VERSION,
        "kind": "ticket-results",
        "run_id": manifest["run_id"],
        "manifest_digest": document_digest(manifest),
        "results": [record],
    }
    validate_ticket_results(
        candidate,
        manifest["run_id"],
        "record:$",
        expected_manifest_digest=document_digest(manifest),
        manifest=manifest,
        conflict=True,
    )
    current = results or {
        "schema_version": SCHEMA_VERSION,
        "kind": "ticket-results",
        "run_id": manifest["run_id"],
        "manifest_digest": document_digest(manifest),
        "results": [],
    }
    validate_ticket_results(
        current,
        manifest["run_id"],
        expected_manifest_digest=document_digest(manifest),
        manifest=manifest,
        conflict=True,
    )
    existing = next((item for item in current["results"] if item["tracking_key"] == record["tracking_key"]), None)
    if existing is not None:
        if canonical_json(existing) != canonical_json(record):
            raise HarnessError(
                EXIT_TICKET_CONFLICT,
                "TICKET_RESULT_CONFLICT",
                "tracking key already has a different result",
                details={"tracking_key": record["tracking_key"], "existing": existing, "received": record},
            )
        return current, "unchanged"
    current["results"].append(record)
    current["results"].sort(key=lambda item: item["tracking_key"])
    validate_ticket_results(
        current,
        manifest["run_id"],
        expected_manifest_digest=document_digest(manifest),
        manifest=manifest,
        conflict=True,
    )
    return current, "created"


def summarize_ticket_handoff(
    manifest: dict[str, Any],
    result_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    dispositions = {status: 0 for status in sorted(TICKET_RESULT_VALUES | {"pending"})}
    findings: list[dict[str, Any]] = []
    for entry in manifest["entries"]:
        result = result_map.get(entry["tracking_key"])
        disposition = result["status"] if result else {
            "draft": "drafted",
            "hold": "held",
            "suppress": "suppressed",
        }.get(entry["operation"], "pending")
        dispositions[disposition] += 1
        item = {
            "finding_key": entry["finding_key"],
            "tracking_key": entry["tracking_key"],
            "title": entry["title"],
            "severity": entry["severity"],
            "operation": entry["operation"],
            "disposition": disposition,
            "reason_codes": entry["reason_codes"],
        }
        if result and result.get("url"):
            item["url"] = result["url"]
            item["external_id"] = result["external_id"]
        if result and result.get("message"):
            item["message"] = result["message"]
        if result and result.get("verified_fields"):
            item["verified_fields"] = sorted(
                field["reference_name"] for field in result["verified_fields"]
            )
            item["field_verification_evidence"] = result["field_verification_evidence"]
        if disposition == "drafted":
            if entry.get("body_markdown"):
                item["ticket_preview"] = {
                    "format": "markdown",
                    "body": entry["body_markdown"],
                    "provider": (manifest["target"] or {}).get("provider", "unresolved"),
                    "exact_for_filing": manifest["target"] is not None,
                }
            elif entry.get("body_html"):
                item["ticket_preview"] = {
                    "format": "html",
                    "body": entry["body_html"],
                    "provider": "azure",
                    "exact_for_filing": True,
                }
            if entry.get("azure_fields"):
                item["ticket_preview"]["fields"] = entry["azure_fields"]
        findings.append(item)

    mode = manifest["mode"]
    target = manifest["target"]
    if target and target["provider"] == "github":
        target_label = f"GitHub {target['owner']}/{target['repo']}"
    elif target:
        target_label = (
            f"Azure Boards {target['organization']}/{target['project']} "
            f"({target['work_item_type']})"
        )
    else:
        target_label = None

    if not findings:
        status = "no-findings"
        next_action = {
            "kind": "none",
            "required": False,
            "instruction": "No validated finding requires a bug ticket.",
        }
    elif mode == "draft":
        if dispositions["held"] or dispositions["pending"]:
            status = "drafts-incomplete"
            next_action = {
                "kind": "resolve-draft-blockers",
                "required": True,
                "instruction": (
                    "No external tickets were created, and no filing authorization is requested. "
                    "Resolve every held or pending finding using its reason codes, regenerate the "
                    "ticket previews, and review them before authorizing any write."
                ),
            }
        elif dispositions["drafted"] and target_label:
            status = "drafts-ready"
            draft_count = dispositions["drafted"]
            instruction = (
                f"No external tickets were created. Review the exact provider-specific previews. "
                f"If they are correct, reply: \"Create these {draft_count} "
                f"{'ticket' if draft_count == 1 else 'tickets'} in {target_label}.\""
            )
            next_action = {
                "kind": "authorize-auto-publishing",
                "required": True,
                "instruction": instruction,
            }
        elif dispositions["drafted"]:
            status = "target-required"
            next_action = {
                "kind": "select-ticket-target",
                "required": True,
                "instruction": (
                    "No external tickets were created. Choose exactly one GitHub owner/repo or Azure "
                    "organization/project for Bug work items. QA will then regenerate an exact "
                    "provider-specific preview before requesting separate filing authorization."
                ),
            }
        else:
            status = "no-tickets-needed"
            next_action = {
                "kind": "none",
                "required": False,
                "instruction": "No remaining finding requires a new bug ticket.",
            }
    elif mode == "off":
        status = "ticketing-off"
        next_action = {
            "kind": "choose-ticket-policy",
            "required": False,
            "instruction": (
                "Ticketing was off, so no drafts or external tickets were created. Start a draft "
                "or explicitly authorized auto-ticketing step with one exact tracker target if tickets are wanted."
            ),
        }
    elif any(dispositions[state] for state in ("pending", "held", "failed", "partial")):
        status = "publishing-incomplete"
        next_action = {
            "kind": "resolve-publishing-blockers",
            "required": True,
            "instruction": (
                "Ticket publishing is incomplete. Resolve each pending, held, failed, or partial "
                "finding using its reason codes before retrying or closing the run."
            ),
        }
    elif dispositions["created"] or dispositions["reused"]:
        status = "published"
        next_action = {
            "kind": "track-and-retest",
            "required": False,
            "instruction": (
                "Ticket publishing is complete. Track the linked issues and run a focused retest "
                "after fixes are available."
            ),
        }
    else:
        status = "no-tickets-needed"
        next_action = {
            "kind": "none",
            "required": False,
            "instruction": "No remaining finding requires a new bug ticket.",
        }

    return {
        "mode": mode,
        "target": target,
        "status": status,
        "by_disposition": dispositions,
        "findings": findings,
        "next_action": next_action,
    }


def finalize_run(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any] | None,
    scan: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], int]:
    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(manifest, plan, ledger, scan, "manifest:$")
    if results is not None:
        validate_ticket_results(
            results,
            plan["run_id"],
            "ticket-results:$",
            expected_manifest_digest=document_digest(manifest),
            manifest=manifest,
        )
    result_map = {item["tracking_key"]: item for item in (results or {}).get("results", [])}
    coverage_counts = {status: 0 for status in sorted(FINAL_COVERAGE_VALUES)}
    checkpoint_counts = {status: 0 for status in sorted(CHECKPOINT_STATUS_VALUES)}
    critical_gaps: list[str] = []
    residual: list[str] = []
    for row in ledger["coverage"]:
        coverage_counts[row["disposition"]] += 1
        for status, count in row["checkpoint_counts"].items():
            checkpoint_counts[status] += count
        case_id = row["case"]["case_id"]
        if row["disposition"] in {"blocked", "not-run", "needs-product-decision"}:
            residual.append(f"{case_id}: {row['disposition']}")
            critical_gaps.append(f"{case_id}: {row['disposition']}")
        if row["evidence_gaps"]:
            residual.append(f"{case_id}: missing evidence {', '.join(row['evidence_gaps'])}")
            critical_gaps.append(f"{case_id}: missing evidence {', '.join(row['evidence_gaps'])}")
        if row["checkpoint_gaps"]:
            reason = f"{case_id}: incomplete checkpoints {', '.join(row['checkpoint_gaps'])}"
            residual.append(reason)
            critical_gaps.append(reason)
        blocked_attempts = [item["attempt_id"] for item in row["executions"] if item["status"] == "blocked"]
        if blocked_attempts and row["disposition"] != "blocked":
            residual.append(f"{case_id}: blocked attempts retained ({', '.join(sorted(blocked_attempts))})")

    executed_roles = {
        execution["source_role"]
        for row in ledger["coverage"]
        for execution in row["executions"]
    }
    for role in sorted(CORE_SPECIALIST_ROLES - executed_roles):
        reason = f"role {role}: no owned execution was completed"
        critical_gaps.append(reason)
        residual.append(reason)
    observed_executions = [
        execution
        for row in ledger["coverage"]
        for execution in row["executions"]
        if execution["status"] in {"pass", "fail", "needs-product-decision"}
    ]
    if not observed_executions:
        reason = "run: no browser execution reached an observable pass, fail, or product-decision outcome"
        critical_gaps.append(reason)
        residual.append(reason)
    if not any("ui" in row["evidence_dimensions"] for row in ledger["coverage"]):
        reason = "run: no reviewed browser UI evidence was recorded"
        critical_gaps.append(reason)
        residual.append(reason)
    discovery = plan["contract"]["discovery"]
    if discovery["status"] == "blocked":
        reason = f"discovery: blocked ({'; '.join(discovery['reasons'])})"
        critical_gaps.append(reason)
        residual.append(reason)
    if discovery["cleanup"]["status"] in {"blocked", "pending"}:
        reason = f"discovery: cleanup {discovery['cleanup']['status']}"
        residual.append(reason)
        if plan["contract"]["safety"]["cleanup"] == "required":
            critical_gaps.append(reason)

    ticket_counts = {status: 0 for status in sorted(TICKET_RESULT_VALUES)}
    ticket_incomplete: list[str] = []
    for entry in manifest["entries"]:
        operation = entry["operation"]
        result = result_map.get(entry["tracking_key"])
        if operation in {"create", "reuse"}:
            if not result:
                ticket_incomplete.append(f"{entry['tracking_key']}: missing ticket result")
            elif result["status"] != {"create": "created", "reuse": "reused"}[operation] or not result["verified"]:
                ticket_incomplete.append(f"{entry['tracking_key']}: ticket result is not successfully verified")
        if result:
            ticket_counts[result["status"]] += 1
            if result["status"] in {"failed", "partial"}:
                ticket_incomplete.append(f"{entry['tracking_key']}: {result['status']}")
        if manifest["mode"] in {"auto", "draft"} and operation == "hold":
            ticket_incomplete.append(
                f"{entry['tracking_key']}: {manifest['mode']} ticket handling held "
                f"({', '.join(entry['reason_codes']) or 'no rationale'})"
            )

    finding_incomplete: list[str] = []
    for finding in ledger["findings"]:
        decision = finding.get("triage") or {}
        if not decision.get("lead_reviewed"):
            finding_incomplete.append(f"{finding['finding_key']}: Lead triage missing or unreviewed")
        elif decision.get("disposition") in {
            "needs-product-decision",
            "sensitive-hold",
            "insufficient-evidence",
        }:
            finding_incomplete.append(
                f"{finding['finding_key']}: triage {decision['disposition']} is not terminal for completion"
            )

    cleanup_gaps = []
    discovery_cleanup = discovery["cleanup"]
    cleanup_artifacts = [
        {
            "phase": "discovery",
            "agent_id": discovery.get("agent_id", "workflow-discovery"),
            **artifact,
        }
        for artifact in discovery_cleanup["artifacts"]
    ] + [
        {"phase": "specialist", "agent_id": item["agent_id"], **artifact}
        for item in ledger.get("cleanup", [])
        for artifact in item["artifacts"]
    ]
    cleanup_by_disposition = {
        disposition: sum(
            1 for artifact in cleanup_artifacts if artifact["disposition"] == disposition
        )
        for disposition in sorted(CLEANUP_DISPOSITION_VALUES)
    }
    if not ledger.get("cleanup"):
        cleanup_gaps.append("run: no cleanup result was recorded")
    if discovery_cleanup["status"] not in {"completed", "not-required"}:
        cleanup_gaps.append(f"discovery: cleanup {discovery_cleanup['status']}")
    for item in ledger.get("cleanup", []):
        if item["status"] != "completed" and plan["contract"]["safety"]["cleanup"] == "required":
            cleanup_gaps.append(f"{item['agent_id']}: cleanup {item['status']}")
        elif item["status"] not in {"completed", "not-required"}:
            cleanup_gaps.append(f"{item['agent_id']}: cleanup {item['status']}")
    for artifact in cleanup_artifacts:
        if artifact["disposition"] == "retained":
            residual.append(
                f"{artifact['agent_id']}/{artifact['artifact_id']}: retained by "
                f"{artifact['retention_basis']} ({artifact['reason']})"
            )
    for finding in ledger["findings"]:
        if any(state in {"pending", "blocked"} for state in finding["cleanup_states"]):
            cleanup_gaps.append(f"{finding['finding_key']}: finding cleanup {', '.join(finding['cleanup_states'])}")
    cleanup_incomplete = cleanup_gaps if plan["contract"]["safety"]["cleanup"] == "required" else []
    if cleanup_gaps and plan["contract"]["safety"]["cleanup"] == "best-effort":
        residual.extend(cleanup_gaps)

    known_failure = any(row["disposition"] == "fail" and row["case"]["critical"] for row in ledger["coverage"])
    validated_findings = [item for item in ledger["findings"] if (item.get("triage") or {}).get("disposition") == "validated"]
    severe_findings = [
        item for item in validated_findings if (item.get("triage") or {}).get("severity") in {"critical", "high"}
    ]
    active_findings = [
        item
        for item in ledger["findings"]
        if (item.get("triage") or {}).get("disposition") not in {"duplicate", "not-a-defect"}
    ]
    noncritical_failures = any(
        row["disposition"] == "fail"
        and not row["case"]["critical"]
        and (
            not any(row["case"]["case_id"] in item["case_ids"] for item in ledger["findings"])
            or any(row["case"]["case_id"] in item["case_ids"] for item in active_findings)
        )
        for row in ledger["coverage"]
    )
    unresolved_findings = any(
        (item.get("triage") or {}).get("disposition")
        in {"needs-product-decision", "sensitive-hold", "insufficient-evidence"}
        for item in ledger["findings"]
    )
    known_test_outcome = "fail" if known_failure or severe_findings else (
        "pass-with-issues" if validated_findings or noncritical_failures or unresolved_findings or residual else "pass"
    )
    incomplete_reasons = sorted(
        set(critical_gaps + ticket_incomplete + finding_incomplete + cleanup_incomplete)
    )
    completion_status = "incomplete" if incomplete_reasons else "complete"
    verdict = known_test_outcome if completion_status == "complete" else (
        "fail" if known_test_outcome == "fail" else "blocked"
    )
    if completion_status == "incomplete":
        exit_code = FINAL_INCOMPLETE
    elif verdict == "pass":
        exit_code = FINAL_PASS
    elif verdict == "pass-with-issues":
        exit_code = FINAL_PASS_WITH_ISSUES
    else:
        exit_code = FINAL_FAIL
    report = {
        "schema_version": SCHEMA_VERSION,
        "kind": "final-report",
        "run_id": plan["run_id"],
        "verdict": verdict,
        "known_test_outcome": known_test_outcome,
        "completion_status": completion_status,
        "coverage": {"total": len(ledger["coverage"]), "by_disposition": coverage_counts},
        "checkpoints": {
            "total": sum(len(case["checkpoints"]) for case in plan["coverage"]),
            "by_disposition": checkpoint_counts,
        },
        "findings": {
            "total": len(ledger["findings"]),
            "validated": len(validated_findings),
            "critical_or_high": len(severe_findings),
        },
        "tickets": {
            "manifest": manifest["counts"],
            "results": ticket_counts,
            **summarize_ticket_handoff(manifest, result_map),
        },
        "cleanup_status": "incomplete" if cleanup_gaps else "complete",
        "cleanup": {
            "status": "incomplete" if cleanup_gaps else "complete",
            "artifacts_total": len(cleanup_artifacts),
            "by_disposition": cleanup_by_disposition,
            "artifacts": cleanup_artifacts,
        },
        "incomplete_reasons": incomplete_reasons,
        "residual_risk": sorted(set(residual)),
    }
    return report, exit_code


def validate_generated_envelope(value: Any, kind: str, run_id: str, path: str = "$") -> dict[str, Any]:
    obj = expect_object(value, path)
    if obj.get("schema_version") != SCHEMA_VERSION or obj.get("kind") != kind or obj.get("run_id") != run_id:
        fail(f"expected {kind} for run {run_id}", path)
    return obj


def add_common_input(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--input", type=Path, required=True)


def parse_verified_field_arguments(values: list[str]) -> list[dict[str, str]]:
    """Parse repeatable REFERENCE_NAME=SHA256 read-back assertions."""

    parsed: list[dict[str, str]] = []
    seen: set[str] = set()
    for value in values:
        reference_name, separator, content_digest = value.partition("=")
        if not separator or not reference_name or not content_digest:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--verified-field must be REFERENCE_NAME=sha256:<64 lowercase hex characters>",
            )
        if reference_name in seen:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                f"duplicate --verified-field reference: {reference_name}",
            )
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", content_digest):
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--verified-field must be REFERENCE_NAME=sha256:<64 lowercase hex characters>",
            )
        seen.add(reference_name)
        parsed.append({"reference_name": reference_name, "content_digest": content_digest})
    return sorted(parsed, key=lambda item: item["reference_name"])


def build_parser() -> argparse.ArgumentParser:
    parser = JsonArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True, parser_class=JsonArgumentParser)

    template_parser = sub.add_parser("template", help="emit a starting contract template that must be resolved and validated")
    template_parser.add_argument(
        "--kind",
        required=True,
        choices=("plan", "handoff", "triage", "tracker-scan", "ticket-results"),
    )
    template_parser.add_argument("--run-id", default="qa-run-001")
    template_parser.add_argument("--out", type=Path)

    validate_parser = sub.add_parser("validate", help="validate one contract artifact")
    validate_parser.add_argument(
        "--kind",
        required=True,
        choices=("plan", "handoff", "triage", "tracker-scan", "ledger", "ticket-manifest", "ticket-results"),
    )
    add_common_input(validate_parser)
    validate_parser.add_argument("--plan", type=Path)
    validate_parser.add_argument("--ledger", type=Path)
    validate_parser.add_argument("--manifest", type=Path)
    validate_parser.add_argument("--tracker-scan", type=Path)
    validate_parser.add_argument("--handoffs-dir", type=Path)
    validate_parser.add_argument("--triage", type=Path)
    validate_parser.add_argument("--run-id")

    packets_parser = sub.add_parser("role-packets", help="generate deterministic role assignment packets")
    packets_parser.add_argument("--plan", type=Path, required=True)
    packets_parser.add_argument("--out", type=Path, required=True)

    key_parser = sub.add_parser("key", help="compute stable finding and tracking keys")
    key_parser.add_argument("--identity-file", type=Path, required=True)
    key_parser.add_argument("--ticket-target-file", type=Path)

    merge_parser = sub.add_parser("merge", help="merge immutable specialist handoffs")
    merge_parser.add_argument("--plan", type=Path, required=True)
    merge_parser.add_argument("--handoffs-dir", type=Path, required=True)
    merge_parser.add_argument("--triage", type=Path)
    merge_parser.add_argument("--out", type=Path, required=True)

    scan_plan_parser = sub.add_parser("scan-plan", help="emit exact tracking keys, provider titles, and dedupe queries")
    scan_plan_parser.add_argument("--plan", type=Path, required=True)
    scan_plan_parser.add_argument("--ledger", type=Path, required=True)
    scan_plan_parser.add_argument("--handoffs-dir", type=Path, required=True)
    scan_plan_parser.add_argument("--triage", type=Path)
    scan_plan_parser.add_argument("--out", type=Path, required=True)

    manifest_parser = sub.add_parser("manifest", help="apply eligibility gates and build the ticket queue")
    manifest_parser.add_argument("--plan", type=Path, required=True)
    manifest_parser.add_argument("--ledger", type=Path, required=True)
    manifest_parser.add_argument("--handoffs-dir", type=Path, required=True)
    manifest_parser.add_argument("--triage", type=Path)
    manifest_parser.add_argument("--tracker-scan", type=Path)
    manifest_parser.add_argument("--out", type=Path, required=True)

    record_parser = sub.add_parser("record-ticket", help="atomically record one ticket outcome")
    record_parser.add_argument("--plan", type=Path, required=True)
    record_parser.add_argument("--ledger", type=Path, required=True)
    record_parser.add_argument("--handoffs-dir", type=Path, required=True)
    record_parser.add_argument("--triage", type=Path)
    record_parser.add_argument("--manifest", type=Path, required=True)
    record_parser.add_argument("--tracker-scan", type=Path)
    record_parser.add_argument("--results", type=Path, required=True)
    record_parser.add_argument("--tracking-key", required=True)
    record_parser.add_argument("--status", required=True, choices=sorted(TICKET_RESULT_VALUES))
    record_parser.add_argument("--url")
    record_parser.add_argument("--external-id")
    record_parser.add_argument("--message")
    record_parser.add_argument("--applied-label", action="append", default=[])
    record_parser.add_argument("--applied-tag", action="append", default=[])
    record_parser.add_argument(
        "--verified-field",
        action="append",
        default=[],
        metavar="REFERENCE_NAME=SHA256",
        help="record one Azure field read-back digest",
    )
    record_parser.add_argument("--field-verification-evidence")
    record_parser.add_argument("--verified", action="store_true")

    finalize_parser = sub.add_parser("finalize", help="compute completion state and final verdict")
    finalize_parser.add_argument("--plan", type=Path, required=True)
    finalize_parser.add_argument("--ledger", type=Path, required=True)
    finalize_parser.add_argument("--handoffs-dir", type=Path, required=True)
    finalize_parser.add_argument("--triage", type=Path)
    finalize_parser.add_argument("--manifest", type=Path, required=True)
    finalize_parser.add_argument("--tracker-scan", type=Path)
    finalize_parser.add_argument("--results", type=Path)
    finalize_parser.add_argument("--out", type=Path, required=True)
    return parser


def print_json(value: Any, *, stream: Any = sys.stdout) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True), file=stream)


def load_ledger_authority(args: argparse.Namespace, plan: dict[str, Any]) -> tuple[list[tuple[str, dict[str, Any]]], dict[str, Any] | None]:
    if args.handoffs_dir is None:
        raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--handoffs-dir is required for canonical ledger validation")
    handoffs = load_handoffs(args.handoffs_dir, plan)
    triage = validate_triage(read_json(args.triage), plan, "triage:$") if args.triage else None
    return handoffs, triage


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        if args.command == "template":
            expect_stable_id(args.run_id, "--run-id")
            template = build_template(args.kind, args.run_id)
            if args.out:
                atomic_write_json(args.out, template)
                print_json({"ok": True, "command": "template", "kind": args.kind, "output": str(args.out)})
            else:
                print(json.dumps(template, ensure_ascii=False, indent=2, sort_keys=True))
            return EXIT_OK

        if args.command == "validate":
            value = read_json(args.input)
            if args.kind == "plan":
                validate_plan(value)
            elif args.kind in {"handoff", "triage", "tracker-scan"}:
                if args.plan is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"--plan is required for {args.kind}")
                plan = validate_plan(read_json(args.plan), "plan:$")
                validator: Callable[..., Any] = {
                    "handoff": validate_handoff,
                    "triage": validate_triage,
                    "tracker-scan": validate_tracker_scan,
                }[args.kind]
                validator(value, plan)
            elif args.kind == "ledger":
                if args.plan is None or args.handoffs_dir is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--plan and --handoffs-dir are required for ledger")
                plan = validate_plan(read_json(args.plan), "plan:$")
                handoffs, triage = load_ledger_authority(args, plan)
                validate_canonical_ledger(value, plan, handoffs, triage)
            elif args.kind == "ticket-manifest":
                if args.plan is None or args.ledger is None or args.handoffs_dir is None:
                    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", "--plan, --ledger, and --handoffs-dir are required for ticket-manifest")
                plan = validate_plan(read_json(args.plan), "plan:$")
                handoffs, triage = load_ledger_authority(args, plan)
                ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
                scan = validate_tracker_scan(read_json(args.tracker_scan), plan) if args.tracker_scan else None
                validate_manifest(value, plan, ledger, scan)
            else:
                if args.plan is None or args.ledger is None or args.manifest is None or args.handoffs_dir is None:
                    raise HarnessError(
                        EXIT_USAGE,
                        "USAGE_ERROR",
                        "--plan, --ledger, --manifest, and --handoffs-dir are required for ticket-results",
                    )
                plan = validate_plan(read_json(args.plan), "plan:$")
                handoffs, triage = load_ledger_authority(args, plan)
                ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
                scan = validate_tracker_scan(read_json(args.tracker_scan), plan) if args.tracker_scan else None
                manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
                validate_ticket_results(
                    value,
                    plan["run_id"],
                    expected_manifest_digest=document_digest(manifest),
                    manifest=manifest,
                )
            print_json({"ok": True, "command": "validate", "kind": args.kind, "input": str(args.input)})
            return EXIT_OK

        if args.command == "role-packets":
            plan = validate_plan(read_json(args.plan), "plan:$")
            packets = build_role_packets(plan)
            atomic_write_json(args.out, packets)
            print_json({"ok": True, "command": "role-packets", "output": str(args.out), "packets": len(packets["packets"])})
            return EXIT_OK

        if args.command == "key":
            identity = validate_finding_identity(read_json(args.identity_file), "identity:$")
            key_value = finding_key(identity)
            result = {"ok": True, "command": "key", "finding_key": key_value}
            if args.ticket_target_file:
                target = validate_ticket_target(read_json(args.ticket_target_file), "target:$")
                result["tracking_key"] = tracking_key(target, key_value)
            print_json(result)
            return EXIT_OK

        if args.command == "merge":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs = load_handoffs(args.handoffs_dir, plan)
            triage = validate_triage(read_json(args.triage), plan, "triage:$") if args.triage else None
            ledger = merge_run(plan, handoffs, triage)
            atomic_write_json(args.out, ledger)
            print_json(
                {
                    "ok": True,
                    "command": "merge",
                    "output": str(args.out),
                    "coverage": len(ledger["coverage"]),
                    "findings": len(ledger["findings"]),
                }
            )
            return EXIT_OK

        if args.command == "scan-plan":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs, triage = load_ledger_authority(args, plan)
            ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
            scan_plan = build_scan_plan(plan, ledger)
            atomic_write_json(args.out, scan_plan)
            print_json(
                {
                    "ok": True,
                    "command": "scan-plan",
                    "output": str(args.out),
                    "searches": len(scan_plan["searches"]),
                }
            )
            return EXIT_OK

        if args.command == "manifest":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs, triage = load_ledger_authority(args, plan)
            ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
            scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
            manifest = build_manifest(plan, ledger, scan)
            atomic_write_json(args.out, manifest)
            print_json({"ok": True, "command": "manifest", "output": str(args.out), "counts": manifest["counts"]})
            return EXIT_OK

        if args.command == "record-ticket":
            plan = validate_plan(read_json(args.plan), "plan:$")
            handoffs, triage = load_ledger_authority(args, plan)
            ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
            scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
            manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
            record: dict[str, Any] = {
                "tracking_key": args.tracking_key,
                "status": args.status,
                "verified": args.verified,
            }
            for field in ("url", "external_id", "message"):
                value = getattr(args, field.replace("-", "_"), None)
                if value is not None:
                    record[field] = value
            if args.applied_label:
                record["applied_labels"] = sorted(set(args.applied_label))
            if args.applied_tag:
                record["applied_tags"] = sorted(set(args.applied_tag))
            if args.verified_field:
                record["verified_fields"] = parse_verified_field_arguments(args.verified_field)
            if args.field_verification_evidence is not None:
                record["field_verification_evidence"] = args.field_verification_evidence
            candidate_results = {
                "schema_version": SCHEMA_VERSION,
                "kind": "ticket-results",
                "run_id": manifest["run_id"],
                "manifest_digest": document_digest(manifest),
                "results": [record],
            }
            validate_ticket_results(
                candidate_results,
                manifest["run_id"],
                "record:$",
                expected_manifest_digest=document_digest(manifest),
                manifest=manifest,
                conflict=True,
            )
            current = read_json(args.results) if args.results.exists() else None
            updated, operation = record_ticket_result(plan, ledger, manifest, scan, current, record)
            atomic_write_json(args.results, updated)
            print_json(
                {
                    "ok": True,
                    "command": "record-ticket",
                    "operation": operation,
                    "output": str(args.results),
                    "tracking_key": args.tracking_key,
                }
            )
            return EXIT_OK

        plan = validate_plan(read_json(args.plan), "plan:$")
        handoffs, triage = load_ledger_authority(args, plan)
        ledger = validate_canonical_ledger(read_json(args.ledger), plan, handoffs, triage, "ledger:$")
        scan = validate_tracker_scan(read_json(args.tracker_scan), plan, "tracker-scan:$") if args.tracker_scan else None
        manifest = validate_manifest(read_json(args.manifest), plan, ledger, scan, "manifest:$")
        results = (
            validate_ticket_results(
                read_json(args.results),
                plan["run_id"],
                "ticket-results:$",
                expected_manifest_digest=document_digest(manifest),
                manifest=manifest,
            )
            if args.results
            else None
        )
        report, exit_code = finalize_run(plan, ledger, manifest, results, scan)
        atomic_write_json(args.out, report)
        print_json(
            {
                "ok": exit_code in {FINAL_PASS, FINAL_PASS_WITH_ISSUES, FINAL_FAIL},
                "command": "finalize",
                "output": str(args.out),
                "verdict": report["verdict"],
                "completion_status": report["completion_status"],
                "exit_code": exit_code,
            }
        )
        return exit_code
    except HarnessError as exc:
        print_json(exc.diagnostic(), stream=sys.stderr)
        return exc.exit_code
    except OSError as exc:
        error = HarnessError(EXIT_INTERNAL, "IO_ERROR", str(exc))
        print_json(error.diagnostic(), stream=sys.stderr)
        return error.exit_code
    except Exception as exc:  # pragma: no cover - defensive CLI boundary
        error = HarnessError(EXIT_INTERNAL, "INTERNAL_ERROR", f"{type(exc).__name__}: {exc}")
        print_json(error.diagnostic(), stream=sys.stderr)
        return error.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
