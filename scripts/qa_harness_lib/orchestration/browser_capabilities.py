"""Runtime capability probing contract and disposable monotonic cache."""
from __future__ import annotations

import os
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Protocol

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    digest,
    expect_bool,
    expect_enum,
    expect_int,
    expect_keys,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    has_secret,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from .resources import validate_browser_identity

__all__ = [
    "CAPABILITY_CACHE_SCHEMA_VERSION",
    "NEGATIVE_CAPABILITY_TTL_NS",
    "POSITIVE_CAPABILITY_TTL_NS",
    "BrowserBindingAdapter",
    "BrowserCapabilityCache",
    "browser_capability_cache_key",
    "validate_browser_capability_record",
]


CAPABILITY_CACHE_SCHEMA_VERSION = "browser-qa-runtime-capability/v1"
POSITIVE_CAPABILITY_TTL_NS = 10 * 60 * 1_000_000_000
NEGATIVE_CAPABILITY_TTL_NS = 5 * 60 * 1_000_000_000
CAPABILITY_OUTCOMES = {"supported", "unsupported", "timed-out", "error"}


class BrowserBindingAdapter(Protocol):
    """External runtime API required for resumable specialist browser ownership.

    Implementations retain opaque resume credentials themselves. Returned mappings
    are sanitized observations suitable for the browser-binding validators.
    """

    def probe(self, *, deadline_ms: int = 30_000) -> Mapping[str, Any]: ...

    def open(
        self,
        assignment: Mapping[str, Any],
        resource: Mapping[str, Any],
        *,
        deadline_ms: int = 30_000,
    ) -> Mapping[str, Any]: ...

    def resume(
        self,
        binding_id: str,
        binding_generation: int,
        *,
        deadline_ms: int = 10_000,
    ) -> Mapping[str, Any]: ...

    def revoke(
        self,
        binding_id: str,
        binding_generation: int,
        reason: str,
        *,
        deadline_ms: int = 10_000,
    ) -> Mapping[str, Any]: ...


def browser_capability_cache_key(
    *,
    runtime_instance_id: str,
    adapter_id: str,
    adapter_version: str,
    collaboration_version: str,
    browser_identity: Mapping[str, Any],
) -> str:
    """Derive a cache key that cannot survive runtime or adapter replacement."""

    identity = validate_browser_identity(dict(browser_identity), "browser_identity")
    return digest(
        "browser-capability",
        {
            "runtime_instance_id": expect_stable_id(
                runtime_instance_id, "runtime_instance_id"
            ),
            "adapter_id": expect_stable_id(adapter_id, "adapter_id"),
            "adapter_version": expect_string(adapter_version, "adapter_version"),
            "collaboration_version": expect_string(
                collaboration_version, "collaboration_version"
            ),
            "browser_identity": identity,
        },
    )


def validate_browser_capability_record(
    value: Any, path: str = "browser_capability"
) -> dict[str, Any]:
    """Validate a non-authoritative, monotonic runtime capability cache row."""

    record = expect_object(value, path)
    expect_keys(
        record,
        path,
        required={
            "schema_version",
            "kind",
            "cache_key",
            "runtime_instance_id",
            "adapter_id",
            "adapter_version",
            "collaboration_version",
            "browser_identity",
            "outcome",
            "coordinate_handoff",
            "durable_resume",
            "confirmed_revocation",
            "collaboration_channel",
            "max_concurrent_bindings",
            "reason_code",
            "observed_monotonic_ns",
            "expires_monotonic_ns",
            "content_digest",
        },
    )
    if (
        record["schema_version"] != CAPABILITY_CACHE_SCHEMA_VERSION
        or record["kind"] != "browser-runtime-capability"
    ):
        fail("browser capability cache schema or kind is invalid", path)
    cache_key = expect_stable_id(record["cache_key"], f"{path}.cache_key")
    runtime_instance_id = expect_stable_id(
        record["runtime_instance_id"], f"{path}.runtime_instance_id"
    )
    adapter_id = expect_stable_id(record["adapter_id"], f"{path}.adapter_id")
    adapter_version = expect_string(
        record["adapter_version"], f"{path}.adapter_version"
    )
    collaboration_version = expect_string(
        record["collaboration_version"], f"{path}.collaboration_version"
    )
    identity = validate_browser_identity(
        record["browser_identity"], f"{path}.browser_identity"
    )
    outcome = expect_enum(record["outcome"], f"{path}.outcome", CAPABILITY_OUTCOMES)
    flags = {
        name: expect_bool(record[name], f"{path}.{name}")
        for name in (
            "coordinate_handoff",
            "durable_resume",
            "confirmed_revocation",
            "collaboration_channel",
        )
    }
    capacity = expect_int(
        record["max_concurrent_bindings"],
        f"{path}.max_concurrent_bindings",
        minimum=0,
    )
    expect_stable_id(record["reason_code"], f"{path}.reason_code")
    observed = expect_int(
        record["observed_monotonic_ns"],
        f"{path}.observed_monotonic_ns",
        minimum=0,
    )
    expires = expect_int(
        record["expires_monotonic_ns"],
        f"{path}.expires_monotonic_ns",
        minimum=1,
    )
    expected_supported = all(flags.values()) and capacity > 0
    if (outcome == "supported") != expected_supported:
        fail(
            "supported capability requires every binding feature and positive capacity",
            f"{path}.outcome",
        )
    expected_ttl = (
        POSITIVE_CAPABILITY_TTL_NS
        if outcome == "supported"
        else NEGATIVE_CAPABILITY_TTL_NS
    )
    if expires - observed != expected_ttl:
        fail(
            "browser capability cache TTL is not canonical",
            f"{path}.expires_monotonic_ns",
        )
    expected_key = browser_capability_cache_key(
        runtime_instance_id=runtime_instance_id,
        adapter_id=adapter_id,
        adapter_version=adapter_version,
        collaboration_version=collaboration_version,
        browser_identity=identity,
    )
    if cache_key != expected_key:
        fail(
            "browser capability cache key does not match its runtime facts",
            f"{path}.cache_key",
        )
    if has_secret(record):
        fail("browser capability cache must not contain secret-like values", path)
    verify_artifact_seal(record, path)
    return record


class BrowserCapabilityCache:
    """Disposable runtime cache; never an orchestration or evidence authority."""

    def __init__(self, workspace_root: str | os.PathLike[str]) -> None:
        root = Path(workspace_root)
        if not root.is_absolute() or root == Path(root.anchor):
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_CAPABILITY_CACHE_ROOT_INVALID",
                "workspace_root must be an absolute, non-root path",
            )
        if root.is_symlink():
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_CAPABILITY_CACHE_UNSAFE",
                "workspace_root must not be a symlink",
            )
        self.workspace_root = root.resolve()
        self.directory = (
            self.workspace_root / ".qa" / "runtime" / "browser-capabilities"
        )

    def _path(self, cache_key: str) -> Path:
        return self.directory / f"{expect_stable_id(cache_key, 'cache_key')}.json"

    def _assert_safe(self, path: Path) -> None:
        try:
            path.relative_to(self.workspace_root)
        except ValueError as exc:
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_CAPABILITY_CACHE_UNSAFE",
                "browser capability cache path escapes its workspace",
            ) from exc
        current = path
        while current != self.workspace_root:
            if current.is_symlink():
                raise HarnessError(
                    EXIT_VALIDATION,
                    "BROWSER_CAPABILITY_CACHE_UNSAFE",
                    "browser capability cache paths must not be symlinks",
                )
            current = current.parent

    def record(
        self,
        *,
        runtime_instance_id: str,
        adapter_id: str,
        adapter_version: str,
        collaboration_version: str,
        browser_identity: Mapping[str, Any],
        outcome: str,
        coordinate_handoff: bool,
        durable_resume: bool,
        confirmed_revocation: bool,
        collaboration_channel: bool,
        max_concurrent_bindings: int,
        reason_code: str,
        observed_monotonic_ns: int | None = None,
    ) -> dict[str, Any]:
        observed = (
            time.monotonic_ns()
            if observed_monotonic_ns is None
            else expect_int(
                observed_monotonic_ns, "observed_monotonic_ns", minimum=0
            )
        )
        ttl = (
            POSITIVE_CAPABILITY_TTL_NS
            if outcome == "supported"
            else NEGATIVE_CAPABILITY_TTL_NS
        )
        cache_key = browser_capability_cache_key(
            runtime_instance_id=runtime_instance_id,
            adapter_id=adapter_id,
            adapter_version=adapter_version,
            collaboration_version=collaboration_version,
            browser_identity=browser_identity,
        )
        record = seal_artifact(
            {
                "schema_version": CAPABILITY_CACHE_SCHEMA_VERSION,
                "kind": "browser-runtime-capability",
                "cache_key": cache_key,
                "runtime_instance_id": runtime_instance_id,
                "adapter_id": adapter_id,
                "adapter_version": adapter_version,
                "collaboration_version": collaboration_version,
                "browser_identity": dict(browser_identity),
                "outcome": outcome,
                "coordinate_handoff": coordinate_handoff,
                "durable_resume": durable_resume,
                "confirmed_revocation": confirmed_revocation,
                "collaboration_channel": collaboration_channel,
                "max_concurrent_bindings": max_concurrent_bindings,
                "reason_code": reason_code,
                "observed_monotonic_ns": observed,
                "expires_monotonic_ns": observed + ttl,
            }
        )
        validated = validate_browser_capability_record(record)
        path = self._path(cache_key)
        self._assert_safe(path)
        atomic_write_json(path, validated, compact=True)
        return validated

    def lookup(
        self,
        cache_key: str,
        *,
        runtime_instance_id: str,
        now_monotonic_ns: int | None = None,
    ) -> dict[str, Any] | None:
        path = self._path(cache_key)
        self._assert_safe(path)
        if not path.is_file():
            return None
        record = validate_browser_capability_record(read_json(path), str(path))
        now = (
            time.monotonic_ns()
            if now_monotonic_ns is None
            else expect_int(now_monotonic_ns, "now_monotonic_ns", minimum=0)
        )
        if (
            record["runtime_instance_id"] != runtime_instance_id
            or now < record["observed_monotonic_ns"]
            or now >= record["expires_monotonic_ns"]
        ):
            return None
        return record

    def invalidate(self, cache_key: str) -> bool:
        path = self._path(cache_key)
        self._assert_safe(path)
        if not path.exists():
            return False
        if path.is_symlink() or not path.is_file():
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_CAPABILITY_CACHE_UNSAFE",
                "browser capability cache entry must be a regular file",
            )
        path.unlink()
        return True
