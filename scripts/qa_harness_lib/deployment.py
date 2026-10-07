"""Deployment observations are attribution, never execution authority."""
from __future__ import annotations

from datetime import datetime
import re
from typing import Any

from .core import GIT_SHA_RE, RFC3339_RE, expect_enum, expect_keys, expect_object, expect_string, expect_url, fail

DEPLOYMENT_SCHEMA = "qa-deployment-identity/v1"


def unverified_template(url: str) -> dict[str, Any]:
    return {"schema_version": DEPLOYMENT_SCHEMA, "status": "unverified", "url": url,
            "observed_at": "REPLACE_WITH_OBSERVATION_TIME"}


def validate_deployment_identity(value: Any, path: str, *, url: str | None = None) -> dict[str, Any]:
    identity = expect_object(value, path)
    status = expect_enum(identity.get("status"), f"{path}.status", {"verified", "unverified"})
    expect_keys(identity, path, required={"schema_version", "status", "url", "observed_at"}
                | ({"identifier_type", "value", "source"} if status == "verified" else set()))
    if identity["schema_version"] != DEPLOYMENT_SCHEMA:
        fail(f"schema_version must be {DEPLOYMENT_SCHEMA}", f"{path}.schema_version")
    observed_url = expect_url(identity["url"], f"{path}.url")
    if url is not None and observed_url != url:
        fail("deployment observation URL must match the target URL", f"{path}.url")
    timestamp = expect_string(identity["observed_at"], f"{path}.observed_at")
    try:
        observed_at = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        if observed_at.tzinfo is None or not RFC3339_RE.fullmatch(timestamp):
            raise ValueError("timezone required")
    except ValueError:
        fail("expected an RFC3339 observation time with timezone", f"{path}.observed_at")
    if status == "verified":
        kind = expect_enum(identity["identifier_type"], f"{path}.identifier_type", {"git-sha", "build-id"})
        identifier = expect_string(identity["value"], f"{path}.value")
        if kind == "git-sha":
            if not GIT_SHA_RE.fullmatch(identifier) or identifier == "0" * 40:
                fail("expected an observed full lowercase commit SHA", f"{path}.value")
        elif not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,255}", identifier):
            fail("expected a bounded deployment identifier", f"{path}.value")
        expect_string(identity["source"], f"{path}.source")
    return identity


def deployment_git_sha(identity: dict[str, Any]) -> str | None:
    return identity["value"] if identity["status"] == "verified" and identity["identifier_type"] == "git-sha" else None


def validate_target_identity(target: dict[str, Any], path: str) -> None:
    identity = validate_deployment_identity(target["deployment_identity"], f"{path}.deployment_identity", url=target["base_url"])
    if target["git_sha"] != deployment_git_sha(identity):
        fail("git_sha must equal the observed Git identity, or null when unverified or a build ID", f"{path}.git_sha")
