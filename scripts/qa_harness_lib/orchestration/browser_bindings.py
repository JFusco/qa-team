"""Browser-binding attestations, revocations, and immutable receipt storage."""
from __future__ import annotations

import os
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from ..constants import QA_AGENT_ROSTER, RFC3339_RE, ROLE_VALUES, SCHEMA_VERSION
from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    has_secret,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from .browser_capabilities import (
    CAPABILITY_CACHE_SCHEMA_VERSION,
    NEGATIVE_CAPABILITY_TTL_NS,
    POSITIVE_CAPABILITY_TTL_NS,
    BrowserBindingAdapter,
    BrowserCapabilityCache,
    browser_capability_cache_key,
    validate_browser_capability_record,
)
from .resources import TAB_ID_SOURCES, validate_browser_identity

__all__ = [
    "BINDING_LEASE_SECONDS",
    "BINDING_REVOCATION_REASONS",
    "CAPABILITY_CACHE_SCHEMA_VERSION",
    "NEGATIVE_CAPABILITY_TTL_NS",
    "POSITIVE_CAPABILITY_TTL_NS",
    "BrowserBindingAdapter",
    "BrowserBindingStore",
    "BrowserCapabilityCache",
    "append_browser_binding_attestation",
    "append_browser_binding_revocation",
    "browser_capability_cache_key",
    "seal_browser_binding_attestation",
    "seal_browser_binding_revocation",
    "validate_browser_binding_attestation",
    "validate_browser_binding_records",
    "validate_browser_binding_revocation",
    "validate_browser_capability_record",
]


BINDING_LEASE_SECONDS = 300
BINDING_REVOCATION_REASONS = {
    "assignment-complete",
    "fallback",
    "identity-mismatch",
    "lease-expired",
    "run-cancelled",
    "worker-unresponsive",
}


def _validate_timestamp(value: Any, path: str) -> str:
    timestamp = expect_string(value, path)
    if not RFC3339_RE.fullmatch(timestamp):
        fail("expected an RFC 3339 timestamp", path)
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError:
        fail("expected a valid RFC 3339 timestamp", path)
    if parsed.tzinfo is None:
        fail("timestamp must include a timezone", path)
    return timestamp


def _timestamp_instant(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _validate_role_title(role: Any, title: Any, path: str) -> tuple[str, str]:
    role_value = expect_enum(role, f"{path}.role", ROLE_VALUES - {"mapper"})
    title_value = expect_string(title, f"{path}.title")
    if title_value != QA_AGENT_ROSTER[role_value]["title"]:
        fail("role title does not match the fixed QA roster", f"{path}.title")
    return role_value, title_value


def seal_browser_binding_attestation(value: Mapping[str, Any]) -> dict[str, Any]:
    source = dict(value)
    source["schema_version"] = SCHEMA_VERSION
    source["kind"] = "browser-binding-attestation"
    return validate_browser_binding_attestation(seal_artifact(source))


def validate_browser_binding_attestation(
    value: Any,
    path: str = "browser_binding_attestation",
    *,
    expected_run_id: str | None = None,
    expected_assignment_id: str | None = None,
) -> dict[str, Any]:
    attestation = expect_object(value, path)
    expect_keys(
        attestation,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "assignment_id",
            "assignment_role",
            "assignment_title",
            "roster_slot",
            "executor_role",
            "executor_title",
            "worker_ref_digest",
            "binding_id",
            "binding_generation",
            "attestation_sequence",
            "attestation_method",
            "status",
            "browser_resource_id",
            "browser_identity",
            "provider_tab_id",
            "tab_id_source",
            "readable_probe",
            "provider_attestation_digest",
            "evidence_ids",
            "observed_at",
            "lease_expires_at",
            "content_digest",
        },
    )
    if (
        attestation["schema_version"] != SCHEMA_VERSION
        or attestation["kind"] != "browser-binding-attestation"
    ):
        fail("browser binding attestation schema or kind is invalid", path)
    run_id = expect_stable_id(attestation["run_id"], f"{path}.run_id")
    assignment_id = expect_stable_id(
        attestation["assignment_id"], f"{path}.assignment_id"
    )
    if expected_run_id is not None and run_id != expected_run_id:
        fail("browser binding belongs to another run", f"{path}.run_id")
    if expected_assignment_id is not None and assignment_id != expected_assignment_id:
        fail("browser binding belongs to another assignment", f"{path}.assignment_id")
    assignment_role, assignment_title = _validate_role_title(
        attestation["assignment_role"],
        attestation["assignment_title"],
        f"{path}.assignment",
    )
    expect_int(attestation["roster_slot"], f"{path}.roster_slot", minimum=1)
    executor_role = expect_enum(
        attestation["executor_role"],
        f"{path}.executor_role",
        {"specialist", "lead"},
    )
    executor_title = expect_string(
        attestation["executor_title"], f"{path}.executor_title"
    )
    expected_title = (
        QA_AGENT_ROSTER["lead"]["title"]
        if executor_role == "lead"
        else assignment_title
    )
    if executor_title != expected_title:
        fail("binding executor title does not match its execution role", f"{path}.executor_title")
    expect_digest(attestation["worker_ref_digest"], f"{path}.worker_ref_digest")
    expect_stable_id(attestation["binding_id"], f"{path}.binding_id")
    expect_int(
        attestation["binding_generation"],
        f"{path}.binding_generation",
        minimum=1,
    )
    attestation_sequence = expect_int(
        attestation["attestation_sequence"],
        f"{path}.attestation_sequence",
        minimum=1,
    )
    attestation_method = expect_enum(
        attestation["attestation_method"],
        f"{path}.attestation_method",
        {"open", "resume"},
    )
    if (attestation_sequence == 1) != (attestation_method == "open"):
        fail(
            "the first binding attestation must open and later attestations must resume",
            f"{path}.attestation_method",
        )
    if attestation["status"] != "attached":
        fail("browser binding attestation must report attached", f"{path}.status")
    expect_stable_id(
        attestation["browser_resource_id"], f"{path}.browser_resource_id"
    )
    attestation["browser_identity"] = validate_browser_identity(
        attestation["browser_identity"], f"{path}.browser_identity"
    )
    expect_string(attestation["provider_tab_id"], f"{path}.provider_tab_id")
    expect_enum(
        attestation["tab_id_source"], f"{path}.tab_id_source", TAB_ID_SOURCES
    )
    probe = expect_object(attestation["readable_probe"], f"{path}.readable_probe")
    expect_keys(probe, f"{path}.readable_probe", required={"method", "status", "mutation"})
    if probe != {
        "method": "accessibility-tree",
        "status": "readable",
        "mutation": "none",
    }:
        fail("browser binding requires a fresh read-only readable probe", f"{path}.readable_probe")
    expect_digest(
        attestation["provider_attestation_digest"],
        f"{path}.provider_attestation_digest",
    )
    expect_id_list(attestation["evidence_ids"], f"{path}.evidence_ids", nonempty=True)
    observed_at = _validate_timestamp(attestation["observed_at"], f"{path}.observed_at")
    expires_at = _validate_timestamp(
        attestation["lease_expires_at"], f"{path}.lease_expires_at"
    )
    lease_seconds = (
        _timestamp_instant(expires_at) - _timestamp_instant(observed_at)
    ).total_seconds()
    if lease_seconds != BINDING_LEASE_SECONDS:
        fail(
            f"browser binding lease must be exactly {BINDING_LEASE_SECONDS} seconds",
            f"{path}.lease_expires_at",
        )
    if has_secret(attestation):
        fail("browser binding attestation must not persist secrets", path)
    verify_artifact_seal(attestation, path)
    return attestation


def seal_browser_binding_revocation(value: Mapping[str, Any]) -> dict[str, Any]:
    source = dict(value)
    source["schema_version"] = SCHEMA_VERSION
    source["kind"] = "browser-binding-revocation"
    return validate_browser_binding_revocation(seal_artifact(source))


def validate_browser_binding_revocation(
    value: Any,
    path: str = "browser_binding_revocation",
    *,
    expected_attestation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    revocation = expect_object(value, path)
    expect_keys(
        revocation,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "assignment_id",
            "binding_id",
            "binding_generation",
            "status",
            "reason",
            "provider_attestation_digest",
            "evidence_ids",
            "observed_at",
            "content_digest",
        },
    )
    if (
        revocation["schema_version"] != SCHEMA_VERSION
        or revocation["kind"] != "browser-binding-revocation"
    ):
        fail("browser binding revocation schema or kind is invalid", path)
    for field in ("run_id", "assignment_id", "binding_id"):
        expect_stable_id(revocation[field], f"{path}.{field}")
    expect_int(
        revocation["binding_generation"],
        f"{path}.binding_generation",
        minimum=1,
    )
    if revocation["status"] != "revoked":
        fail("binding transfer requires confirmed provider revocation", f"{path}.status")
    expect_enum(
        revocation["reason"], f"{path}.reason", BINDING_REVOCATION_REASONS
    )
    expect_digest(
        revocation["provider_attestation_digest"],
        f"{path}.provider_attestation_digest",
    )
    expect_id_list(revocation["evidence_ids"], f"{path}.evidence_ids", nonempty=True)
    _validate_timestamp(revocation["observed_at"], f"{path}.observed_at")
    if expected_attestation is not None:
        attestation = validate_browser_binding_attestation(dict(expected_attestation))
        for field in ("run_id", "assignment_id", "binding_id", "binding_generation"):
            if revocation[field] != attestation[field]:
                fail("binding revocation does not match its attestation", f"{path}.{field}")
    if has_secret(revocation):
        fail("browser binding revocation must not persist secrets", path)
    verify_artifact_seal(revocation, path)
    return revocation


def validate_browser_binding_records(
    value: Any, path: str = "browser_bindings"
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    active_assignments: set[str] = set()
    last_generation_by_assignment: dict[str, int] = {}
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        record = expect_object(raw, item_path)
        expect_keys(record, item_path, required={"attestations"}, optional={"revocation"})
        attestations = [
            validate_browser_binding_attestation(
                candidate, f"{item_path}.attestations[{attestation_index}]"
            )
            for attestation_index, candidate in enumerate(
                expect_list(record["attestations"], f"{item_path}.attestations", nonempty=True)
            )
        ]
        attestation = attestations[0]
        key = (attestation["binding_id"], attestation["binding_generation"])
        if key in seen:
            fail("duplicate browser binding generation", item_path)
        seen.add(key)
        assignment_id = attestation["assignment_id"]
        expected_generation = last_generation_by_assignment.get(assignment_id, 0) + 1
        if attestation["binding_generation"] != expected_generation:
            fail(
                "binding generations must be contiguous per assignment",
                f"{item_path}.attestations[0].binding_generation",
            )
        last_generation_by_assignment[assignment_id] = expected_generation
        previous_observed_at: str | None = None
        for attestation_index, candidate in enumerate(attestations, start=1):
            if candidate["attestation_sequence"] != attestation_index:
                fail(
                    "binding attestation sequence must be contiguous",
                    f"{item_path}.attestations[{attestation_index - 1}].attestation_sequence",
                )
            for field in (
                "run_id",
                "assignment_id",
                "binding_id",
                "binding_generation",
                "browser_resource_id",
                "browser_identity",
                "provider_tab_id",
                "tab_id_source",
                "assignment_role",
                "assignment_title",
                "roster_slot",
                "executor_role",
                "executor_title",
                "worker_ref_digest",
            ):
                if candidate[field] != attestation[field]:
                    fail(
                        "resume attestation changed its durable binding coordinates",
                        f"{item_path}.attestations[{attestation_index - 1}].{field}",
                    )
            if (
                previous_observed_at is not None
                and _timestamp_instant(candidate["observed_at"])
                < _timestamp_instant(previous_observed_at)
            ):
                fail(
                    "resume attestations cannot move backward in time",
                    f"{item_path}.attestations[{attestation_index - 1}].observed_at",
                )
            previous_observed_at = candidate["observed_at"]
        latest = attestations[-1]
        validated = {"attestations": attestations}
        if "revocation" in record:
            validated["revocation"] = validate_browser_binding_revocation(
                record["revocation"],
                f"{item_path}.revocation",
                expected_attestation=latest,
            )
            if _timestamp_instant(validated["revocation"]["observed_at"]) < _timestamp_instant(
                latest["observed_at"]
            ):
                fail(
                    "binding revocation cannot precede its latest attestation",
                    f"{item_path}.revocation.observed_at",
                )
        else:
            if assignment_id in active_assignments:
                fail("an assignment may have only one active browser binding", item_path)
            active_assignments.add(assignment_id)
        records.append(validated)
    return records


def append_browser_binding_attestation(
    value: Any, attestation_value: Any
) -> list[dict[str, Any]]:
    """Append one exact open/resume attestation to durable binding history."""

    records = validate_browser_binding_records(value)
    attestation = validate_browser_binding_attestation(attestation_value)
    assignment_id = attestation["assignment_id"]
    if attestation["attestation_sequence"] == 1:
        generations = [
            record["attestations"][0]["binding_generation"]
            for record in records
            if record["attestations"][0]["assignment_id"] == assignment_id
        ]
        expected_generation = max(generations, default=0) + 1
        if attestation["binding_generation"] != expected_generation:
            fail(
                "new browser binding must use the next assignment generation",
                "browser_binding_attestation.binding_generation",
                details={
                    "expected": expected_generation,
                    "received": attestation["binding_generation"],
                },
            )
        return validate_browser_binding_records(
            [*records, {"attestations": [attestation]}]
        )

    matches = [
        index
        for index, record in enumerate(records)
        if "revocation" not in record
        and record["attestations"][0]["assignment_id"] == assignment_id
        and record["attestations"][0]["binding_id"] == attestation["binding_id"]
        and record["attestations"][0]["binding_generation"]
        == attestation["binding_generation"]
    ]
    if len(matches) != 1:
        fail(
            "resume attestation must extend one exact active browser binding",
            "browser_binding_attestation",
        )
    index = matches[0]
    latest = records[index]["attestations"][-1]
    if attestation["attestation_sequence"] != latest["attestation_sequence"] + 1:
        fail(
            "resume attestation must use the next contiguous sequence",
            "browser_binding_attestation.attestation_sequence",
        )
    updated = [dict(record) for record in records]
    updated[index] = {
        **updated[index],
        "attestations": [*updated[index]["attestations"], attestation],
    }
    return validate_browser_binding_records(updated)


def append_browser_binding_revocation(
    value: Any, revocation_value: Any
) -> list[dict[str, Any]]:
    """Close one exact active binding with a confirmed provider revocation."""

    records = validate_browser_binding_records(value)
    revocation = validate_browser_binding_revocation(revocation_value)
    matches = [
        index
        for index, record in enumerate(records)
        if "revocation" not in record
        and record["attestations"][0]["assignment_id"]
        == revocation["assignment_id"]
        and record["attestations"][0]["binding_id"] == revocation["binding_id"]
        and record["attestations"][0]["binding_generation"]
        == revocation["binding_generation"]
    ]
    if len(matches) != 1:
        fail(
            "revocation must close one exact active browser binding",
            "browser_binding_revocation",
        )
    index = matches[0]
    latest = records[index]["attestations"][-1]
    validated = validate_browser_binding_revocation(
        revocation, expected_attestation=latest
    )
    updated = [dict(record) for record in records]
    updated[index] = {**updated[index], "revocation": validated}
    return validate_browser_binding_records(updated)


class BrowserBindingStore:
    """Immutable, non-secret materialization of provider binding receipts."""

    def __init__(self, run_dir: str | os.PathLike[str]) -> None:
        root = Path(run_dir)
        if not root.is_absolute() or root == Path(root.anchor):
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_BINDING_RUN_DIR_INVALID",
                "run_dir must be an absolute, non-root path",
            )
        if root.is_symlink():
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_BINDING_STORAGE_UNSAFE",
                "run directory must not be a symlink",
            )
        self.run_dir = root.resolve()
        self.attestation_root = self.run_dir / "orchestration" / "browser-bindings"
        self.revocation_root = (
            self.run_dir / "orchestration" / "browser-binding-revocations"
        )

    def _assert_safe(self, path: Path) -> None:
        try:
            path.relative_to(self.run_dir)
        except ValueError as exc:
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_BINDING_STORAGE_UNSAFE",
                "browser binding path escapes its run",
            ) from exc
        current = path
        while current != self.run_dir:
            if current.is_symlink():
                raise HarnessError(
                    EXIT_VALIDATION,
                    "BROWSER_BINDING_STORAGE_UNSAFE",
                    "browser binding paths must not be symlinks",
                )
            current = current.parent

    @staticmethod
    def _write_immutable(path: Path, value: dict[str, Any]) -> None:
        if path.exists() or path.is_symlink():
            if path.is_symlink() or canonical_json(read_json(path)) != canonical_json(value):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "BROWSER_BINDING_IMMUTABLE_CONFLICT",
                    f"immutable browser binding receipt differs: {path}",
                )
            return
        atomic_write_json(path, value)

    def attestation_path(self, value: Any) -> Path:
        attestation = validate_browser_binding_attestation(value)
        path = (
            self.attestation_root
            / attestation["assignment_id"]
            / (
                f"{attestation['binding_generation']:06d}-"
                f"{attestation['attestation_sequence']:06d}-"
                f"{attestation['binding_id']}.json"
            )
        )
        self._assert_safe(path)
        return path

    def revocation_path(self, value: Any) -> Path:
        revocation = validate_browser_binding_revocation(value)
        path = (
            self.revocation_root
            / revocation["assignment_id"]
            / f"{revocation['binding_generation']:06d}-{revocation['binding_id']}.json"
        )
        self._assert_safe(path)
        return path

    def persist_attestation(self, value: Any) -> Path:
        attestation = validate_browser_binding_attestation(value)
        path = self.attestation_path(attestation)
        self._write_immutable(path, attestation)
        return path

    def persist_revocation(self, value: Any) -> Path:
        revocation = validate_browser_binding_revocation(value)
        path = self.revocation_path(revocation)
        self._write_immutable(path, revocation)
        return path
