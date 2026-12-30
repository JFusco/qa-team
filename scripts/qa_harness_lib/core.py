"""Shared constants, deterministic serialization, and validation primitives."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
import unicodedata
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from typing import Any, Iterable
from urllib.parse import urlsplit

__all__ = [
    "AZURE_NAME_RE",
    "AZURE_ORGANIZATION_RE",
    "CAPTURE_FILENAME_RE",
    "CAPTURE_SCHEMA_VERSION",
    "CHECKPOINT_STATUS_VALUES",
    "CHROMIUM_VERSION",
    "CLEANUP_ARTIFACT_KINDS",
    "CLEANUP_DISPOSITION_VALUES",
    "CLEANUP_OWNERSHIP_VALUES",
    "COMMIT_POLICY_SOURCES",
    "CONFIDENCE_RANK",
    "CONFIDENCE_VALUES",
    "DECISION_BLOCKERS",
    "DISCOVERY_STATUS_VALUES",
    "ESCALATION_MODEL",
    "ESCALATION_REASONING_EFFORT",
    "EVIDENCE_VALUES",
    "EXIT_GATE",
    "EXIT_INTERNAL",
    "EXIT_MERGE_CONFLICT",
    "EXIT_OK",
    "EXIT_TICKET_CONFLICT",
    "EXIT_USAGE",
    "EXIT_VALIDATION",
    "EXPECTATION_SOURCE_VALUES",
    "FINAL_COVERAGE_VALUES",
    "FINAL_FAIL",
    "FINAL_INCOMPLETE",
    "FINAL_PASS",
    "FINAL_PASS_WITH_ISSUES",
    "FIX_STATUS_VALUES",
    "GITHUB_OWNER_RE",
    "GITHUB_REPO_RE",
    "GIT_SHA_RE",
    "HarnessError",
    "JsonArgumentParser",
    "MODEL_REASONING_EFFORTS",
    "PLAYWRIGHT_VERSION",
    "QA_AGENT_ROSTER",
    "PR_STATUS_VALUES",
    "PR_TEMPLATE_VERSION",
    "PUBLISH_BOUNDARY_VALUES",
    "REMEDIATION_MODES",
    "REPRODUCTION_RANK",
    "REPRODUCTION_VALUES",
    "REQUIRED_EVIDENCE_VALUES",
    "RESULTS_BY_OPERATION",
    "RETEST_STATUS_VALUES",
    "RFC3339_RE",
    "RISK_VALUES",
    "ROLES",
    "ROLE_VALUES",
    "ROUTINE_MODEL",
    "ROUTINE_REASONING_EFFORT",
    "SCHEMA_VERSION",
    "SKILL_VERSION",
    "SECRET_PATTERNS",
    "SENSITIVITY_RANK",
    "SEVERITY_RANK",
    "SOURCE_PROVIDERS",
    "SPECIALIST_ROLE_VALUES",
    "STABLE_ID_RE",
    "STANDARD_VARIANT_KEYS",
    "STATUS_VALUES",
    "TICKET_MODES",
    "TICKET_RESULT_VALUES",
    "TRIAGE_VALUES",
    "UNSAFE_SHELL_INTERPOLATION_RE",
    "atomic_write_json",
    "build_agent_identity",
    "build_assignment_identity",
    "canonical_json",
    "canonical_text",
    "canonical_ticket_target",
    "derive_checkpoint_disposition",
    "derive_disposition",
    "digest",
    "document_digest",
    "evidence_dimension",
    "expect_bool",
    "expect_digest",
    "expect_enum",
    "expect_id_list",
    "expect_int",
    "expect_keys",
    "expect_list",
    "expect_object",
    "expect_shell_safe_argument",
    "expect_stable_id",
    "expect_string",
    "expect_string_list",
    "expect_url",
    "fail",
    "finding_key",
    "has_secret",
    "read_json",
    "required_provider_fields",
    "seal_artifact",
    "summarize_checkpoints",
    "tracking_key",
    "unique_sorted",
    "validate_cleanup",
    "validate_agent_identity",
    "validate_action_observation",
    "validate_assignment_identity",
    "validate_capture_binding",
    "validate_evidence",
    "validate_expectation_source",
    "validate_top",
    "verify_artifact_seal",
]

from .constants import (
    SCHEMA_VERSION,
    SKILL_VERSION,
    CAPTURE_SCHEMA_VERSION,
    PLAYWRIGHT_VERSION,
    CHROMIUM_VERSION,
    PR_TEMPLATE_VERSION,
    EXIT_OK,
    EXIT_USAGE,
    EXIT_VALIDATION,
    EXIT_MERGE_CONFLICT,
    EXIT_GATE,
    EXIT_TICKET_CONFLICT,
    EXIT_INTERNAL,
    FINAL_PASS,
    FINAL_PASS_WITH_ISSUES,
    FINAL_FAIL,
    FINAL_INCOMPLETE,
    ROLES,
    QA_AGENT_ROSTER,
    ROLE_VALUES,
    SPECIALIST_ROLE_VALUES,
    STATUS_VALUES,
    FINAL_COVERAGE_VALUES,
    CHECKPOINT_STATUS_VALUES,
    RISK_VALUES,
    CONFIDENCE_VALUES,
    REPRODUCTION_VALUES,
    EVIDENCE_VALUES,
    REQUIRED_EVIDENCE_VALUES,
    MODEL_REASONING_EFFORTS,
    ROUTINE_MODEL,
    ROUTINE_REASONING_EFFORT,
    ESCALATION_MODEL,
    ESCALATION_REASONING_EFFORT,
    PUBLISH_BOUNDARY_VALUES,
    STANDARD_VARIANT_KEYS,
    TICKET_MODES,
    DISCOVERY_STATUS_VALUES,
    EXPECTATION_SOURCE_VALUES,
    TRIAGE_VALUES,
    TICKET_RESULT_VALUES,
    RESULTS_BY_OPERATION,
    SEVERITY_RANK,
    CONFIDENCE_RANK,
    REPRODUCTION_RANK,
    SENSITIVITY_RANK,
    CLEANUP_ARTIFACT_KINDS,
    CLEANUP_OWNERSHIP_VALUES,
    CLEANUP_DISPOSITION_VALUES,
    REMEDIATION_MODES,
    SOURCE_PROVIDERS,
    COMMIT_POLICY_SOURCES,
    FIX_STATUS_VALUES,
    RETEST_STATUS_VALUES,
    PR_STATUS_VALUES,
    DECISION_BLOCKERS,
    STABLE_ID_RE,
    RFC3339_RE,
    GITHUB_OWNER_RE,
    GITHUB_REPO_RE,
    AZURE_ORGANIZATION_RE,
    AZURE_NAME_RE,
    GIT_SHA_RE,
    CAPTURE_FILENAME_RE,
    UNSAFE_SHELL_INTERPOLATION_RE,
    SECRET_PATTERNS,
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


@contextmanager
def result_file_lock(path: Path):
    """Serialize complete provider-result transactions across processes.

    Atomic replace protects readers; this lock additionally protects concurrent
    read/validate/modify/write writers. The lock inode must remain in place.
    """
    try:
        import fcntl
    except ImportError as error:
        raise HarnessError(EXIT_VALIDATION, "RESULT_LOCK_UNAVAILABLE", "provider result writes require file locking") from error
    path = path.absolute()
    from .archive import require_current_execution
    require_current_execution()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        fail("provider result path must not be a symlink", str(path))
    descriptor = os.open(path.with_name(f".{path.name}.lock"), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "a") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def atomic_write_json(path: Path, value: Any, *, compact: bool = False) -> None:
    from .archive import require_current_execution
    require_current_execution()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(
                value,
                handle,
                ensure_ascii=False,
                indent=None if compact else 2,
                sort_keys=True,
            )
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def atomic_write_text(path: Path, value: str) -> None:
    from .archive import require_current_execution
    require_current_execution()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(value)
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


def validate_action_observation(value: Any, path: str, *, stored: bool = False) -> dict[str, Any]:
    """Keep archived and stored checkpoint strings on the original contract."""
    from .archive import HISTORICAL_SCHEMA_VERSION
    observation = expect_object(value, path)
    expect_keys(observation, path, required={"predicate", "value"}, optional={"present"})
    predicate = expect_enum(
        observation["predicate"], f"{path}.predicate",
        {
            "accessible", "visible", "hidden", "enabled", "text-equals", "value-equals",
            "url-equals", "count-equals", "mutation-applied", "mutation-absent", "diagnostic-status", "session-status",
        },
    )
    observed = observation["value"]
    if "present" in observation:
        present = expect_bool(observation["present"], f"{path}.present")
        if present or predicate not in {"text-equals", "value-equals"} or observed != "":
            fail(
                "absent observations require an empty text or value result",
                f"{path}.present",
            )
    if predicate in {
        "accessible", "visible", "hidden", "enabled", "mutation-applied", "mutation-absent",
    }:
        expect_bool(observed, f"{path}.value")
    elif predicate == "diagnostic-status":
        expect_enum(observed, f"{path}.value", {"captured", "running", "complete"})
    elif predicate == "session-status":
        expect_enum(observed, f"{path}.value", {"saved", "restored", "forgotten"})
    elif predicate == "count-equals":
        expect_int(observed, f"{path}.value", minimum=0)
    elif predicate == "value-equals" or (
        predicate == "text-equals" and (observation.get("present") is False or (not stored and not HISTORICAL_SCHEMA_VERSION))
    ):
        expect_string(observed, f"{path}.value", nonempty=False)
    else:
        expect_string(observed, f"{path}.value")
    return observation


def expect_stable_id(value: Any, path: str) -> str:
    string = expect_string(value, path)
    if not STABLE_ID_RE.fullmatch(string):
        fail("expected a lowercase stable identifier", path)
    return string


def build_agent_identity(agent_id: Any, role: Any) -> dict[str, str]:
    """Project one logical harness actor from the fixed role-based roster."""
    stable_agent_id = expect_stable_id(agent_id, "agent_identity.agent_id")
    roster_role = expect_enum(role, "agent_identity.role", set(QA_AGENT_ROSTER))
    return {
        "agent_id": stable_agent_id,
        "title": QA_AGENT_ROSTER[roster_role]["title"],
        "role": roster_role,
    }


def validate_agent_identity(
    value: Any,
    path: str,
    *,
    expected_agent_id: str | None = None,
    expected_role: str | None = None,
) -> dict[str, str]:
    """Require an exact, unambiguous logical identity from the fixed roster."""
    identity = expect_object(value, path)
    expect_keys(identity, path, required={"agent_id", "title", "role"})
    agent_id = expect_stable_id(identity["agent_id"], f"{path}.agent_id")
    role = expect_enum(identity["role"], f"{path}.role", set(QA_AGENT_ROSTER))
    if expected_agent_id is not None and agent_id != expected_agent_id:
        fail("agent identity does not match its logical agent", f"{path}.agent_id")
    if expected_role is not None and role != expected_role:
        fail("agent identity does not match its logical role", f"{path}.role")
    expected = build_agent_identity(agent_id, role)
    if identity != expected:
        fail(
            "agent title must match the fixed QA roster",
            path,
            details={"expected": expected, "received": identity},
        )
    return identity


def build_assignment_identity(
    agent_id: Any, role: Any, roster_slot: Any
) -> dict[str, str | int]:
    """Project a unique task identity for one fixed-roster assignment slot."""
    identity = build_agent_identity(agent_id, role)
    slot = expect_int(roster_slot, "assignment_identity.roster_slot", minimum=1)
    base_label = QA_AGENT_ROSTER[identity["role"]]["task_label"]
    return {
        **identity,
        "roster_slot": slot,
        "task_label": base_label if slot == 1 else f"{base_label}_{slot}",
    }


def validate_assignment_identity(
    value: Any,
    path: str,
    *,
    expected_agent_id: str | None = None,
    expected_role: str | None = None,
    expected_roster_slot: int | None = None,
) -> dict[str, str | int]:
    """Require an exact fixed-roster identity and deterministic task slot label."""
    identity = expect_object(value, path)
    expect_keys(
        identity, path,
        required={"agent_id", "title", "role", "roster_slot", "task_label"},
    )
    roster_slot = expect_int(identity["roster_slot"], f"{path}.roster_slot", minimum=1)
    if expected_roster_slot is not None and roster_slot != expected_roster_slot:
        fail("assignment identity does not match its roster slot", f"{path}.roster_slot")
    expected = build_assignment_identity(identity["agent_id"], identity["role"], roster_slot)
    validate_agent_identity(
        {key: identity[key] for key in ("agent_id", "title", "role")},
        path,
        expected_agent_id=expected_agent_id,
        expected_role=expected_role,
    )
    if identity != expected:
        fail(
            "assignment task label must match its fixed QA roster slot",
            path,
            details={"expected": expected, "received": identity},
        )
    return identity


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
        fail(
            f"schema_version must be {SCHEMA_VERSION}; restart unfinished browser QA from a fresh template for the current release",
            f"{path}.schema_version",
        )
    if obj["kind"] != kind:
        fail(f"kind must be {kind}", f"{path}.kind")
    expect_stable_id(obj["run_id"], f"{path}.run_id")
    return obj


def validate_evidence(value: Any, path: str) -> dict[str, Any]:
    evidence = expect_object(value, path)
    expect_keys(
        evidence,
        path,
        required={"evidence_id", "kind", "redaction_status"},
        optional={"path", "summary", "capture"},
    )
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
    if evidence["kind"] == "screenshot":
        if "path" not in evidence or "capture" not in evidence:
            fail("screenshot evidence requires a Playwright capture binding and artifact path", path)
        binding = validate_capture_binding(evidence["capture"], f"{path}.capture")
        if binding["sidecar_path"] != f"{evidence['path']}.json":
            fail("screenshot sidecar path must equal the image path plus .json", f"{path}.capture.sidecar_path")
    elif "capture" in evidence:
        fail("Playwright capture bindings are allowed only for screenshot evidence", f"{path}.capture")
    return evidence


def validate_capture_binding(value: Any, path: str) -> dict[str, Any]:
    binding = expect_object(value, path)
    expect_keys(
        binding,
        path,
        required={"capture_index_digest", "checkpoint_id", "sha256", "sidecar_path"},
    )
    expect_digest(binding["capture_index_digest"], f"{path}.capture_index_digest")
    expect_stable_id(binding["checkpoint_id"], f"{path}.checkpoint_id")
    expect_digest(binding["sha256"], f"{path}.sha256")
    sidecar_path = expect_string(binding["sidecar_path"], f"{path}.sidecar_path")
    pure = PurePosixPath(sidecar_path)
    if pure.is_absolute() or ".." in pure.parts:
        fail("capture sidecar path must remain inside the run directory", f"{path}.sidecar_path")
    return binding


def canonical_ticket_target(target: dict[str, Any]) -> dict[str, str]:
    if target["provider"] == "jira":
        return {"provider": "jira", "cloud_id": target["cloud_id"], "project_id": target["project_id"]}
    if target["provider"] == "github":
        return {
            "provider": "github",
            "owner": canonical_text(target["owner"]).casefold(),
            "repo": canonical_text(target["repo"]).casefold(),
        }
    fail("unsupported ticket provider", "ticket-target:$.provider")


def required_provider_fields(target: dict[str, Any] | None) -> list[str]:
    if target and target["provider"] == "jira":
        from .tickets.jira import jira_required_fields

        return jira_required_fields(target)
    return []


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


# Successful secret scans are pure for these exact bytes and regex rules.
# Keep hashes only, never the scanned payload, and bound process-local storage.
_SECRET_FREE_DIGESTS: set[tuple[tuple[re.Pattern[str], ...], str]] = set()
_SECRET_FREE_CACHE_LIMIT = 2048


def has_secret(value: Any) -> bool:
    text = canonical_json(value)
    key = (SECRET_PATTERNS, hashlib.sha256(text.encode("utf-8")).hexdigest())
    if key in _SECRET_FREE_DIGESTS:
        return False
    if any(pattern.search(text) for pattern in SECRET_PATTERNS):
        return True
    if len(_SECRET_FREE_DIGESTS) >= _SECRET_FREE_CACHE_LIMIT:
        _SECRET_FREE_DIGESTS.clear()
    _SECRET_FREE_DIGESTS.add(key)
    return False
