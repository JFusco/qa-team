"""Fail-closed sanitization and shared normalization helpers."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import urlsplit

from ..core import (
    RFC3339_RE,
    canonical_text,
    canonical_json,
    expect_enum,
    expect_int,
    expect_keys,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    has_secret,
)
from .constants import (
    DEFAULT_MEMORY_LIMIT,
    DEFAULT_MEMORY_MAX_BYTES,
    DEFAULT_MEMORY_PER_KIND_LIMIT,
    ENVIRONMENT_CLASSES,
    MAX_NAMESPACE_LABEL_BYTES,
    MAX_EXCERPT_LENGTH,
    MAX_MEMORY_BYTES,
    MAX_MEMORY_LIMIT,
    MAX_MEMORY_PER_KIND_LIMIT,
    MEMORY_KINDS,
    MIN_MEMORY_MAX_BYTES,
    SELECTOR_FIELDS,
)

FINDING_KEY_RE = re.compile(r"^qaf-v1-[0-9a-f]{24}$")
MEMORY_ID_RE = re.compile(r"^qam-v1-[0-9a-f]{24}$")
CANDIDATE_ID_RE = re.compile(r"^qamc-v1-[0-9a-f]{24}$")
OBSERVATION_ID_RE = re.compile(r"^qao-v1-[0-9a-f]{24}$")
CONSOLE_SIGNATURE_RE = re.compile(r"^qaconsole-v1-[0-9a-f]{24}$")
EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z0-9.-])")
SSN_RE = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")
PHONE_RE = re.compile(r"(?<!\d)(?:\+1[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]\d{3}[ .-]\d{4}(?!\d)")
CARD_RE = re.compile(r"(?<!\d)(?:\d{4}[ -]){3}\d{1,4}(?!\d)|(?<!\d)\d{13,19}(?!\d)")
SEALED_DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
GENERATED_MEMORY_ID_RE = re.compile(
    r"^(?:qaca|qaconsole|qacontext|qaedge|qaf|qam|qamap|qamc|qame|qao|qapi|qapi-event|qavariant|qaxa)-v1-[0-9a-f]{24}$"
)
GENERATED_CALL_ID_RE = re.compile(r"^call-[1-9][0-9]*-qaxa-v1-[0-9a-f]{24}$")
ABSOLUTE_PATH_RE = re.compile(
    r"(?:^|[\s\"'(])(?:"
    r"/(?:Users|home|private|tmp|var|etc|opt|srv|root|mnt|Volumes|Applications|System|Library|usr|bin|sbin)(?:/|$)"
    r"|[A-Za-z]:[\\/]"
    r"|\\\\[^\\/]+[\\/][^\\/]+"
    r")"
)
HTML_TAG_RE = re.compile(r"<\/?[A-Za-z][^>]*>")

_FORBIDDEN_FIELDS = {
    "authorization", "authorization_header", "cookie", "cookies", "set_cookie",
    "password", "passphrase", "secret", "client_secret", "api_key", "access_token",
    "refresh_token", "id_token", "credential", "credentials", "storage_state",
    "storage_state_path", "request_headers", "response_headers", "request_body",
    "response_body", "raw_payload", "customer_data", "personal_data", "email",
    "email_address", "har", "har_path", "har_digest", "screenshot_path",
    "screenshot_digest", "video_path", "video_digest", "image_path", "image_digest",
    "pixel_diff", "pixel_diff_path", "pixel_diff_digest", "capture_index_digest",
    "sidecar_path", "sidecar_digest", "visual_baseline", "visual_baseline_digest",
}
_MEDIA_SUFFIXES = {".har", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".webm", ".mov"}

# Only successful, context-free sanitization is memoized. Retain digests, never
# input values, and derive the digest again on every call so in-place mutation
# cannot reuse an earlier result. This is process-local; it grants no artifact,
# namespace, freshness, or execution authority.
_SAFE_MEMORY_DIGESTS: set[str] = set()
_SAFE_MEMORY_CACHE_LIMIT = 1024
_SAFE_MEMORY_WALK_DIGESTS: set[str] = set()
_SAFE_MEMORY_WALK_CACHE_LIMIT = 4096


def _luhn_valid(value: str) -> bool:
    digits = [int(character) for character in value if character.isdigit()]
    if not 13 <= len(digits) <= 19 or len(set(digits)) == 1:
        return False
    total = 0
    for index, digit in enumerate(reversed(digits)):
        doubled = digit * 2 if index % 2 else digit
        total += doubled - 9 if doubled > 9 else doubled
    return total % 10 == 0


def reject_forbidden_memory_data(value: Any, path: str = "$") -> None:
    """Reject secrets, PII, raw browser data, media, and unsafe URLs recursively."""
    encoded = canonical_json(value)
    digest = "sha256:" + hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    if digest in _SAFE_MEMORY_DIGESTS:
        return
    # Validate the exact snapshot that produced the key. A caller mutating its
    # dictionary during validation must not seed a cache entry for other bytes.
    value = json.loads(encoded)
    if has_secret(value):
        fail("memory artifact contains a secret-like value", path)

    def walk(item: Any, item_path: str, item_digest: str | None = None) -> None:
        # Different sealed wrappers often contain identical validated records.
        # This cache covers only recursive field/value sanitization; the whole
        # value still passes has_secret above. Parent field names are checked
        # before visiting a child, so a safe value cannot legitimize a forbidden
        # field. The caller cannot mutate this frozen JSON snapshot.
        if item_digest is None:
            item_digest = "sha256:" + hashlib.sha256(canonical_json(item).encode("utf-8")).hexdigest()
        if item_digest in _SAFE_MEMORY_WALK_DIGESTS:
            return
        if isinstance(item, dict):
            for raw_key, child in item.items():
                key = str(raw_key)
                normalized = re.sub(r"[^a-z0-9]+", "_", key.casefold()).strip("_")
                if normalized in _FORBIDDEN_FIELDS or normalized in {"path", "artifact_path", "account", "account_id", "test_account", "customer", "customer_id"}:
                    fail("field is forbidden in durable QA memory", f"{item_path}.{key}")
                if "screenshot" in normalized or "pixel_diff" in normalized or "visual_baseline" in normalized:
                    fail("visual artifacts are forbidden in memory v3", f"{item_path}.{key}")
                if any(word in normalized for word in ("video", "image", "har")) and any(
                    word in normalized for word in ("path", "digest", "sha", "bytes", "data")
                ):
                    fail("media and HAR artifacts are forbidden in memory v3", f"{item_path}.{key}")
                walk(child, f"{item_path}.{key}")
        elif isinstance(item, list):
            for index, child in enumerate(item):
                walk(child, f"{item_path}[{index}]")
        elif isinstance(item, str):
            text = item.strip()
            lowered = text.casefold()
            # Content digests and deterministic IDs are opaque protocol values. Their
            # hex payloads can coincidentally contain a Luhn-valid run of digits and
            # must not be mistaken for retained payment-card data.
            opaque_protocol_value = bool(
                SEALED_DIGEST_RE.fullmatch(text)
                or GENERATED_MEMORY_ID_RE.fullmatch(text)
                or GENERATED_CALL_ID_RE.fullmatch(text)
            )
            if EMAIL_RE.search(text):
                fail("personal email data is forbidden in durable QA memory", item_path)
            if SSN_RE.search(text) or PHONE_RE.search(text):
                fail("personal identity data is forbidden in durable QA memory", item_path)
            if not opaque_protocol_value and any(
                _luhn_valid(match.group(0)) for match in CARD_RE.finditer(text)
            ):
                fail("payment-card data is forbidden in durable QA memory", item_path)
            if HTML_TAG_RE.search(text):
                fail("raw HTML is forbidden in durable QA memory", item_path)
            if ABSOLUTE_PATH_RE.search(text):
                fail("absolute filesystem paths are forbidden in durable QA memory", item_path)
            if lowered.startswith(("data:image/", "data:video/")):
                fail("embedded media is forbidden in memory v3", item_path)
            if PurePosixPath(lowered.split("?", 1)[0]).suffix in _MEDIA_SUFFIXES:
                fail("media and HAR paths are forbidden in memory v3", item_path)
            if lowered.startswith(("http://", "https://")):
                parsed = urlsplit(text)
                if parsed.username or parsed.password or parsed.query or parsed.fragment:
                    fail("memory URLs must exclude credentials, query, and fragment", item_path)
        if len(_SAFE_MEMORY_WALK_DIGESTS) >= _SAFE_MEMORY_WALK_CACHE_LIMIT:
            _SAFE_MEMORY_WALK_DIGESTS.clear()
        _SAFE_MEMORY_WALK_DIGESTS.add(item_digest)

    walk(value, path, digest)
    if len(_SAFE_MEMORY_DIGESTS) >= _SAFE_MEMORY_CACHE_LIMIT:
        _SAFE_MEMORY_DIGESTS.clear()
    _SAFE_MEMORY_DIGESTS.add(digest)


def validate_memory_namespace(value: Any, path: str = "$.namespace") -> dict[str, Any]:
    namespace = expect_object(value, path)
    expect_keys(namespace, path, required={"namespace_id", "application", "environment_class", "tenant"})
    expect_stable_id(namespace["namespace_id"], f"{path}.namespace_id")
    application = expect_string(namespace["application"], f"{path}.application")
    if application != canonical_text(application):
        fail("application must use canonical whitespace", f"{path}.application")
    if len(application.encode("utf-8")) > MAX_NAMESPACE_LABEL_BYTES:
        fail(
            f"application must not exceed {MAX_NAMESPACE_LABEL_BYTES} UTF-8 bytes",
            f"{path}.application",
        )
    expect_enum(namespace["environment_class"], f"{path}.environment_class", ENVIRONMENT_CLASSES)
    if namespace["tenant"] is not None:
        tenant = expect_string(namespace["tenant"], f"{path}.tenant")
        if tenant != canonical_text(tenant):
            fail("tenant must use canonical whitespace", f"{path}.tenant")
        if len(tenant.encode("utf-8")) > MAX_NAMESPACE_LABEL_BYTES:
            fail(
                f"tenant must not exceed {MAX_NAMESPACE_LABEL_BYTES} UTF-8 bytes",
                f"{path}.tenant",
            )
    reject_forbidden_memory_data(namespace, path)
    return namespace


def empty_selectors() -> dict[str, list[str]]:
    return {field: [] for field in SELECTOR_FIELDS}


def validate_route_pattern(value: Any, path: str) -> str:
    route = expect_string(value, path)
    if not route.startswith("/") or (route != "/" and route.endswith("/")) or "//" in route:
        fail("route pattern must be a canonical origin-free path", path)
    if "://" in route or "?" in route or "#" in route:
        fail("route pattern must exclude origin, query, and fragment", path)
    return route


def _normalize_selector_value(field: str, item: str, path: str) -> str:
    id_fields = {
        "case_ids", "scope_ids", "module_ids", "workflow_ids", "browser_profiles",
        "personas", "state_ids", "action_ids", "checkpoint_ids",
    }
    if field == "memory_kinds":
        return expect_enum(item, path, MEMORY_KINDS)
    if field in id_fields:
        return expect_stable_id(item, path)
    if field == "finding_keys":
        if not FINDING_KEY_RE.fullmatch(item):
            fail("invalid finding key selector", path)
        return item
    if field == "route_patterns":
        return validate_route_pattern(item, path)
    term = canonical_text(item).casefold()
    if len(term) > 160:
        fail("memory query term must not exceed 160 characters", path)
    return term


def normalize_selectors(value: Any, path: str = "$.selectors") -> dict[str, list[str]]:
    raw = expect_object(value, path)
    expect_keys(raw, path, required=set(), optional=set(SELECTOR_FIELDS))
    normalized = empty_selectors()
    for field in SELECTOR_FIELDS:
        raw_values = expect_string_list(raw.get(field, []), f"{path}.{field}")
        output = [
            _normalize_selector_value(field, item, f"{path}.{field}[{index}]")
            for index, item in enumerate(raw_values)
        ]
        normalized[field] = sorted(set(output))
    if len(normalized["terms"]) > 32:
        fail("memory selectors allow at most 32 terms", f"{path}.terms")
    reject_forbidden_memory_data(normalized, path)
    return normalized


def normalize_limits(value: Any | None, path: str = "$.limits") -> dict[str, int]:
    raw = {} if value is None else expect_object(value, path)
    expect_keys(raw, path, required=set(), optional={"total", "per_kind", "max_bytes"})
    result = {
        "total": expect_int(raw.get("total", DEFAULT_MEMORY_LIMIT), f"{path}.total", minimum=1),
        "per_kind": expect_int(raw.get("per_kind", DEFAULT_MEMORY_PER_KIND_LIMIT), f"{path}.per_kind", minimum=1),
        "max_bytes": expect_int(
            raw.get("max_bytes", DEFAULT_MEMORY_MAX_BYTES),
            f"{path}.max_bytes",
            minimum=MIN_MEMORY_MAX_BYTES,
        ),
    }
    if result["total"] > MAX_MEMORY_LIMIT:
        fail(f"total memory limit must not exceed {MAX_MEMORY_LIMIT}", f"{path}.total")
    if result["per_kind"] > MAX_MEMORY_PER_KIND_LIMIT:
        fail(
            f"per_kind memory limit must not exceed {MAX_MEMORY_PER_KIND_LIMIT}",
            f"{path}.per_kind",
        )
    if result["per_kind"] > result["total"]:
        fail("per_kind must not exceed total", f"{path}.per_kind")
    if result["max_bytes"] > MAX_MEMORY_BYTES:
        fail(f"max_bytes must not exceed {MAX_MEMORY_BYTES}", f"{path}.max_bytes")
    return result


def validate_timestamp(value: Any, path: str, *, nullable: bool = False) -> str | None:
    if value is None and nullable:
        return None
    timestamp = expect_string(value, path)
    if not RFC3339_RE.fullmatch(timestamp):
        fail("expected an RFC 3339 timestamp", path)
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError:
        fail("invalid RFC 3339 timestamp", path)
    if parsed.tzinfo is None:
        fail("memory timestamps require an explicit timezone", path)
    return timestamp


def timestamp_value(value: str | None) -> float:
    if value is None:
        return float("-inf")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).timestamp()


def expect_excerpt(value: Any, path: str) -> str:
    excerpt = expect_string(value, path)
    if len(excerpt) > MAX_EXCERPT_LENGTH:
        fail(f"retained excerpt must not exceed {MAX_EXCERPT_LENGTH} characters", path)
    reject_forbidden_memory_data(excerpt, path)
    return excerpt
