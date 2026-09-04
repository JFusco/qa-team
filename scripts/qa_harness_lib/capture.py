"""Playwright capture, evidence, and finding identity validation."""
from __future__ import annotations

import hashlib
import ipaddress
import json
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable
from urllib.parse import unquote, urlsplit

from .core import CAPTURE_FILENAME_RE, CAPTURE_SCHEMA_VERSION, CHROMIUM_VERSION, GIT_SHA_RE, PLAYWRIGHT_VERSION, RFC3339_RE, canonical_json, document_digest, expect_bool, expect_digest, expect_enum, expect_int, expect_keys, expect_list, expect_object, expect_stable_id, expect_string, expect_url, fail

__all__ = [
    "CaptureTargetBinding",
    "canonical_http_origin",
    "validate_capture_assertion",
    "validate_capture_contract",
    "validate_capture_index",
    "validate_capture_index_files",
    "validate_capture_locator",
    "validate_capture_step",
    "validate_evidence_capture_reference",
    "validate_finding_identity",
    "validate_manifest_capture_files",
]


@dataclass(frozen=True)
class CaptureTargetBinding:
    """Exact build and origin authority for one capture phase."""

    phase: str
    git_sha: str
    allowed_origins: frozenset[str]


def canonical_http_origin(value: str, path: str) -> str:
    """Return a deterministic http(s) origin or fail closed."""

    parsed = urlsplit(expect_url(value, path))
    try:
        port = parsed.port
    except ValueError as exc:
        fail("URL contains an invalid port", path, details=str(exc))
    host = parsed.hostname
    if not host:
        fail("URL requires a hostname", path)
    normalized_host = host.casefold()
    try:
        address = ipaddress.ip_address(normalized_host)
    except ValueError:
        rendered_host = normalized_host
    else:
        rendered_host = f"[{normalized_host}]" if address.version == 6 else normalized_host
    scheme = parsed.scheme.casefold()
    default_port = (scheme == "http" and port == 80) or (scheme == "https" and port == 443)
    port_suffix = "" if port is None or default_port else f":{port}"
    return f"{scheme}://{rendered_host}{port_suffix}"

def validate_capture_locator(value: Any, path: str) -> dict[str, Any]:
    locator = expect_object(value, path)
    expect_keys(locator, path, required={"strategy", "value"}, optional={"role", "exact"})
    strategy = expect_enum(
        locator["strategy"],
        f"{path}.strategy",
        {"css", "test-id", "role", "label", "placeholder", "text"},
    )
    expect_string(locator["value"], f"{path}.value")
    if strategy == "role":
        if "role" not in locator:
            fail("role locators require role", f"{path}.role")
        expect_string(locator["role"], f"{path}.role")
    elif "role" in locator:
        fail("role is allowed only for role locators", f"{path}.role")
    if "exact" in locator:
        expect_bool(locator["exact"], f"{path}.exact")
    return locator


def validate_capture_assertion(value: Any, path: str) -> dict[str, Any]:
    assertion = expect_object(value, path)
    assertion_type = expect_enum(
        assertion.get("type"),
        f"{path}.type",
        {"visible", "text-equals", "text-contains", "attribute-equals"},
    )
    if assertion_type == "visible":
        expect_keys(assertion, path, required={"type"})
    elif assertion_type == "attribute-equals":
        expect_keys(assertion, path, required={"type", "name", "value"})
        expect_string(assertion["name"], f"{path}.name")
        expect_string(assertion["value"], f"{path}.value")
    else:
        expect_keys(assertion, path, required={"type", "value"})
        expect_string(assertion["value"], f"{path}.value")
    return assertion


def validate_capture_step(value: Any, path: str) -> dict[str, Any]:
    step = expect_object(value, path)
    kind = expect_enum(step.get("kind"), f"{path}.kind", {"action", "checkpoint"})
    if kind == "checkpoint":
        expect_keys(
            step,
            path,
            required={"kind", "checkpoint_id", "filename", "locator", "assertion", "masks"},
            optional={"mask_color"},
        )
        expect_stable_id(step["checkpoint_id"], f"{path}.checkpoint_id")
        filename = expect_string(step["filename"], f"{path}.filename")
        if not CAPTURE_FILENAME_RE.fullmatch(filename) or PurePosixPath(filename).name != filename:
            fail("checkpoint filename must be a safe NN-lowercase-slug.png basename", f"{path}.filename")
        validate_capture_locator(step["locator"], f"{path}.locator")
        validate_capture_assertion(step["assertion"], f"{path}.assertion")
        for index, mask in enumerate(expect_list(step["masks"], f"{path}.masks")):
            validate_capture_locator(mask, f"{path}.masks[{index}]")
        if "mask_color" in step and not re.fullmatch(r"#[0-9A-Fa-f]{6}", expect_string(step["mask_color"], f"{path}.mask_color")):
            fail("mask_color must be a six-digit hex color", f"{path}.mask_color")
        return step

    action = expect_enum(
        step.get("action"),
        f"{path}.action",
        {"goto", "click", "fill", "press", "select-option", "check", "uncheck", "assert"},
    )
    if action == "goto":
        expect_keys(step, path, required={"kind", "action", "url"})
        expect_string(step["url"], f"{path}.url")
    elif action in {"click", "check", "uncheck"}:
        expect_keys(step, path, required={"kind", "action", "locator"})
        validate_capture_locator(step["locator"], f"{path}.locator")
    elif action == "press":
        expect_keys(step, path, required={"kind", "action", "locator", "key"})
        validate_capture_locator(step["locator"], f"{path}.locator")
        expect_string(step["key"], f"{path}.key")
    elif action == "select-option":
        expect_keys(step, path, required={"kind", "action", "locator", "value"})
        validate_capture_locator(step["locator"], f"{path}.locator")
        expect_string(step["value"], f"{path}.value")
    elif action == "fill":
        expect_keys(step, path, required={"kind", "action", "locator"}, optional={"value", "value_env"})
        validate_capture_locator(step["locator"], f"{path}.locator")
        sources = [field for field in ("value", "value_env") if field in step]
        if len(sources) != 1:
            fail("fill requires exactly one of value or value_env", path)
        expect_string(step[sources[0]], f"{path}.{sources[0]}")
    else:
        expect_keys(step, path, required={"kind", "action", "locator", "assertion"})
        validate_capture_locator(step["locator"], f"{path}.locator")
        validate_capture_assertion(step["assertion"], f"{path}.assertion")
    return step


def validate_capture_contract(value: Any, path: str) -> tuple[str, set[str]]:
    capture = expect_object(value, path)
    expect_keys(
        capture,
        path,
        required={"screenshots"},
        optional={
            "adapter",
            "playwright_version",
            "browser_engine",
            "initial_index_path",
            "retest_index_path",
            "repro_specs",
        },
    )
    mode = expect_enum(capture["screenshots"], f"{path}.screenshots", {"required", "not-required"})
    configured = {
        "adapter",
        "playwright_version",
        "browser_engine",
        "initial_index_path",
        "retest_index_path",
        "repro_specs",
    }
    if mode == "not-required":
        unexpected = sorted(configured & set(capture))
        if unexpected:
            fail("screenshot-free capture contracts must not configure an adapter", path, details=unexpected)
        return mode, set()
    missing = sorted(configured - set(capture))
    if missing:
        fail("screenshot-required capture contracts are incomplete", path, details=missing)
    if capture["adapter"] != "playwright":
        fail("Playwright is the required screenshot capture adapter", f"{path}.adapter")
    if capture["playwright_version"] != PLAYWRIGHT_VERSION:
        fail(f"playwright_version must be {PLAYWRIGHT_VERSION}", f"{path}.playwright_version")
    if capture["browser_engine"] != "chromium":
        fail("browser_engine must be chromium", f"{path}.browser_engine")
    if capture["initial_index_path"] != "capture-index.json":
        fail("initial_index_path must be capture-index.json", f"{path}.initial_index_path")
    if capture["retest_index_path"] != "retest-capture-index.json":
        fail("retest_index_path must be retest-capture-index.json", f"{path}.retest_index_path")
    spec_ids: set[str] = set()
    for index, raw_spec in enumerate(expect_list(capture["repro_specs"], f"{path}.repro_specs", nonempty=True)):
        spec_path = f"{path}.repro_specs[{index}]"
        spec = expect_object(raw_spec, spec_path)
        expect_keys(spec, spec_path, required={"spec_id", "assertion_timeout_ms", "steps"})
        spec_id = expect_stable_id(spec["spec_id"], f"{spec_path}.spec_id")
        if spec_id in spec_ids:
            fail("duplicate capture spec_id", f"{spec_path}.spec_id")
        spec_ids.add(spec_id)
        timeout = expect_int(spec["assertion_timeout_ms"], f"{spec_path}.assertion_timeout_ms", minimum=100)
        if timeout > 30000:
            fail("assertion_timeout_ms must not exceed 30000", f"{spec_path}.assertion_timeout_ms")
        steps = expect_list(spec["steps"], f"{spec_path}.steps", nonempty=True)
        if len(steps) < 2:
            fail("capture specs require a goto action and at least one checkpoint", f"{spec_path}.steps")
        checkpoint_ids: set[str] = set()
        filenames: set[str] = set()
        previous_number = -1
        for step_index, raw_step in enumerate(steps):
            step_path = f"{spec_path}.steps[{step_index}]"
            step = validate_capture_step(raw_step, step_path)
            if step["kind"] == "checkpoint":
                if step["checkpoint_id"] in checkpoint_ids:
                    fail("duplicate capture checkpoint_id", f"{step_path}.checkpoint_id")
                if step["filename"] in filenames:
                    fail("duplicate capture checkpoint filename", f"{step_path}.filename")
                number = int(step["filename"][:2])
                if number <= previous_number:
                    fail("capture checkpoint filename numbers must increase", f"{step_path}.filename")
                checkpoint_ids.add(step["checkpoint_id"])
                filenames.add(step["filename"])
                previous_number = number
        first = steps[0]
        if first.get("kind") != "action" or first.get("action") != "goto":
            fail("the first capture step must be a goto action", f"{spec_path}.steps[0]")
        if not checkpoint_ids:
            fail("capture specs require at least one checkpoint", f"{spec_path}.steps")
    return mode, spec_ids


def validate_capture_index(
    value: Any,
    path: str,
    *,
    plan: dict[str, Any] | None = None,
    expected_phase: str | None = None,
    target_binding: CaptureTargetBinding | None = None,
) -> dict[str, Any]:
    index = expect_object(value, path)
    expect_keys(
        index,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "phase",
            "case_id",
            "browser_profile_id",
            "repro_spec_id",
            "status",
            "adapter",
            "playwright_version",
            "browser_engine",
            "browser_version",
            "os",
            "viewport",
            "device_scale_factor",
            "locale",
            "timezone_id",
            "color_scheme",
            "persona_id",
            "git_sha",
            "captures",
            "failure",
            "content_digest",
        },
    )
    if index["schema_version"] != CAPTURE_SCHEMA_VERSION or index["kind"] != "capture-index":
        fail(f"expected a {CAPTURE_SCHEMA_VERSION} capture-index", path)
    expect_stable_id(index["run_id"], f"{path}.run_id")
    phase = expect_enum(index["phase"], f"{path}.phase", {"initial", "retest"})
    if expected_phase is not None and phase != expected_phase:
        fail("capture index phase does not match its handoff", f"{path}.phase")
    case_id = expect_stable_id(index["case_id"], f"{path}.case_id")
    profile_id = expect_stable_id(index["browser_profile_id"], f"{path}.browser_profile_id")
    repro_spec_id = expect_stable_id(index["repro_spec_id"], f"{path}.repro_spec_id")
    status = expect_enum(index["status"], f"{path}.status", {"completed", "blocked"})
    if index["adapter"] != "playwright":
        fail("capture indexes must be produced by Playwright", f"{path}.adapter")
    if index["playwright_version"] != PLAYWRIGHT_VERSION:
        fail(f"playwright_version must be {PLAYWRIGHT_VERSION}", f"{path}.playwright_version")
    if index["browser_engine"] != "chromium":
        fail("browser_engine must be chromium", f"{path}.browser_engine")
    if index["browser_version"] != CHROMIUM_VERSION:
        fail(f"browser_version must be {CHROMIUM_VERSION}", f"{path}.browser_version")
    index_os = expect_object(index["os"], f"{path}.os")
    expect_keys(index_os, f"{path}.os", required={"platform", "arch", "release"})
    expect_enum(index_os["platform"], f"{path}.os.platform", {"darwin", "linux", "win32"})
    expect_string(index_os["arch"], f"{path}.os.arch")
    expect_string(index_os["release"], f"{path}.os.release")
    viewport = expect_object(index["viewport"], f"{path}.viewport")
    expect_keys(viewport, f"{path}.viewport", required={"width", "height"})
    expect_int(viewport["width"], f"{path}.viewport.width", minimum=1)
    expect_int(viewport["height"], f"{path}.viewport.height", minimum=1)
    if isinstance(index["device_scale_factor"], bool) or not isinstance(index["device_scale_factor"], (int, float)):
        fail("expected a number", f"{path}.device_scale_factor")
    if index["device_scale_factor"] <= 0 or index["device_scale_factor"] > 4:
        fail("device_scale_factor must be greater than 0 and at most 4", f"{path}.device_scale_factor")
    expect_string(index["locale"], f"{path}.locale")
    expect_string(index["timezone_id"], f"{path}.timezone_id")
    expect_enum(index["color_scheme"], f"{path}.color_scheme", {"light", "dark", "no-preference"})
    persona_id = expect_stable_id(index["persona_id"], f"{path}.persona_id")
    git_sha = expect_string(index["git_sha"], f"{path}.git_sha")
    if not GIT_SHA_RE.fullmatch(git_sha):
        fail("git_sha must be a full lowercase commit SHA", f"{path}.git_sha")

    resolved_binding: CaptureTargetBinding | None = None
    if phase == "initial":
        if target_binding is not None:
            fail(
                "initial capture authority is derived only from the plan target",
                f"{path}.phase",
            )
        if plan is not None:
            resolved_binding = CaptureTargetBinding(
                phase="initial",
                git_sha=plan["contract"]["target"]["git_sha"],
                allowed_origins=frozenset(
                    canonical_http_origin(
                        origin,
                        f"{path}.plan.contract.target.allowed_origins[{origin_index}]",
                    )
                    for origin_index, origin in enumerate(
                        plan["contract"]["target"]["allowed_origins"]
                    )
                ),
            )
    else:
        if target_binding is None:
            fail(
                "retest capture indexes require an explicit verified PR target binding",
                f"{path}.phase",
            )
        if not isinstance(target_binding, CaptureTargetBinding):
            fail("expected a CaptureTargetBinding", f"{path}.target_binding")
        if target_binding.phase != "retest":
            fail("capture target binding phase does not match the index", f"{path}.target_binding.phase")
        if not GIT_SHA_RE.fullmatch(target_binding.git_sha):
            fail(
                "capture target binding git_sha must be a full lowercase commit SHA",
                f"{path}.target_binding.git_sha",
            )
        if not isinstance(target_binding.allowed_origins, frozenset) or not target_binding.allowed_origins:
            fail("capture target binding requires at least one allowed origin", f"{path}.target_binding.allowed_origins")
        binding_origins = [
            expect_string(origin, f"{path}.target_binding.allowed_origins[{origin_index}]")
            for origin_index, origin in enumerate(target_binding.allowed_origins)
        ]
        normalized_binding_origins: set[str] = set()
        for origin_index, origin in enumerate(sorted(binding_origins)):
            origin_path = f"{path}.target_binding.allowed_origins[{origin_index}]"
            parsed_origin = urlsplit(expect_string(origin, origin_path))
            if parsed_origin.path not in {"", "/"} or parsed_origin.query or parsed_origin.fragment:
                fail("capture target bindings require origins without path, query, or fragment", origin_path)
            normalized_binding_origins.add(canonical_http_origin(origin, origin_path))
        resolved_binding = CaptureTargetBinding(
            phase="retest",
            git_sha=target_binding.git_sha,
            allowed_origins=frozenset(normalized_binding_origins),
        )

    captures = expect_list(index["captures"], f"{path}.captures")
    checkpoint_ids: set[str] = set()
    filenames: set[str] = set()
    successful = 0
    for capture_index, raw_capture in enumerate(captures):
        capture_path = f"{path}.captures[{capture_index}]"
        capture = expect_object(raw_capture, capture_path)
        capture_status = expect_enum(capture.get("status"), f"{capture_path}.status", {"succeeded", "failed"})
        if capture_status == "succeeded":
            expect_keys(
                capture,
                capture_path,
                required={
                    "checkpoint_id",
                    "status",
                    "filename",
                    "image_path",
                    "sidecar_path",
                    "sha256",
                    "sidecar_digest",
                    "url",
                    "local_integrity_verified",
                },
            )
            successful += 1
            expect_url(capture["url"], f"{capture_path}.url")
            if expect_bool(capture["local_integrity_verified"], f"{capture_path}.local_integrity_verified") is not True:
                fail("successful captures require local integrity verification", f"{capture_path}.local_integrity_verified")
            expect_digest(capture["sha256"], f"{capture_path}.sha256")
            expect_digest(capture["sidecar_digest"], f"{capture_path}.sidecar_digest")
            for field in ("image_path", "sidecar_path"):
                artifact_path = expect_string(capture[field], f"{capture_path}.{field}")
                pure = PurePosixPath(artifact_path)
                if pure.is_absolute() or ".." in pure.parts:
                    fail("capture artifact path must remain inside its output directory", f"{capture_path}.{field}")
            if capture["image_path"] != capture["filename"] or capture["sidecar_path"] != f"{capture['filename']}.json":
                fail("capture paths must use the deterministic checkpoint filenames", capture_path)
        else:
            expect_keys(capture, capture_path, required={"checkpoint_id", "status", "filename", "error"})
            error = expect_object(capture["error"], f"{capture_path}.error")
            expect_keys(error, f"{capture_path}.error", required={"code", "message"}, optional={"path", "details"})
            expect_string(error["code"], f"{capture_path}.error.code")
            expect_string(error["message"], f"{capture_path}.error.message")
        checkpoint_id = expect_stable_id(capture["checkpoint_id"], f"{capture_path}.checkpoint_id")
        filename = expect_string(capture["filename"], f"{capture_path}.filename")
        if not CAPTURE_FILENAME_RE.fullmatch(filename):
            fail("capture filename must be a safe NN-lowercase-slug.png basename", f"{capture_path}.filename")
        if checkpoint_id in checkpoint_ids or filename in filenames:
            fail("duplicate capture checkpoint or filename", capture_path)
        checkpoint_ids.add(checkpoint_id)
        filenames.add(filename)

    failure = index["failure"]
    if status == "completed":
        if failure is not None or successful == 0 or any(item["status"] != "succeeded" for item in captures):
            fail("completed capture indexes require at least one successful checkpoint and no failure", path)
    else:
        failure_obj = expect_object(failure, f"{path}.failure")
        expect_keys(
            failure_obj,
            f"{path}.failure",
            required={"step_index", "step_kind", "code", "message"},
            optional={"path", "details"},
        )
        expect_int(failure_obj["step_index"], f"{path}.failure.step_index", minimum=0)
        expect_enum(failure_obj["step_kind"], f"{path}.failure.step_kind", {"action", "checkpoint"})
        expect_string(failure_obj["code"], f"{path}.failure.code")
        expect_string(failure_obj["message"], f"{path}.failure.message")

    content_digest = expect_digest(index["content_digest"], f"{path}.content_digest")
    unsealed = dict(index)
    unsealed.pop("content_digest")
    if content_digest != document_digest(unsealed):
        fail("capture index content_digest does not match its content", f"{path}.content_digest")

    if plan is not None:
        if index["run_id"] != plan["run_id"]:
            fail("capture index run_id does not match plan", f"{path}.run_id")
        case_map = {item["case_id"]: item for item in plan["coverage"]}
        if case_id not in case_map:
            fail("capture index references an unknown case_id", f"{path}.case_id")
        case = case_map[case_id]
        if profile_id != case["variants"]["browser_profile"]:
            fail("capture index browser profile does not match the case", f"{path}.browser_profile_id")
        if persona_id != case["variants"]["persona"]:
            fail("capture index persona does not match the case", f"{path}.persona_id")
        if repro_spec_id != case.get("capture_spec_id"):
            fail("capture index repro spec does not match the case", f"{path}.repro_spec_id")
        profile_map = {item["profile_id"]: item for item in plan["contract"]["browser_profiles"]}
        profile = profile_map[profile_id]
        expected_runtime = {
            "browser_version": profile["version"],
            "viewport": profile["viewport"],
            "device_scale_factor": profile["device_scale_factor"],
            "locale": profile["locale"],
            "timezone_id": profile["timezone_id"],
            "color_scheme": profile["color_scheme"],
        }
        for field, expected in expected_runtime.items():
            if index[field] != expected:
                fail("capture index context differs from the pinned browser profile", f"{path}.{field}")
        if index_os["platform"] != profile["os"]["platform"] or index_os["arch"] != profile["os"]["arch"]:
            fail("capture index OS differs from the pinned browser profile", f"{path}.os")
        repro_map = {
            item["spec_id"]: item
            for item in plan["contract"]["capture"].get("repro_specs", [])
        }
        expected_checkpoints = {
            item["checkpoint_id"]: item
            for item in repro_map[repro_spec_id]["steps"]
            if item["kind"] == "checkpoint"
        }
        for capture_index, capture in enumerate(captures):
            expected_checkpoint = expected_checkpoints.get(capture["checkpoint_id"])
            if expected_checkpoint is None or expected_checkpoint["filename"] != capture["filename"]:
                fail(
                    "capture index checkpoint is not declared by the plan",
                    f"{path}.captures[{capture_index}]",
                )
        if status == "completed" and checkpoint_ids != set(expected_checkpoints):
            fail(
                "completed capture index must contain every planned checkpoint exactly once",
                f"{path}.captures",
                details={
                    "expected": sorted(expected_checkpoints),
                    "received": sorted(checkpoint_ids),
                },
            )
    if resolved_binding is not None:
        if git_sha != resolved_binding.git_sha:
            fail(
                "capture index git_sha does not match the tested target commit",
                f"{path}.git_sha",
            )
        for capture_index, capture in enumerate(captures):
            if capture["status"] != "succeeded":
                continue
            capture_url_path = f"{path}.captures[{capture_index}].url"
            observed_origin = canonical_http_origin(capture["url"], capture_url_path)
            if observed_origin not in resolved_binding.allowed_origins:
                fail(
                    "capture URL is outside the target binding's allowed origins",
                    capture_url_path,
                )
    return index


def validate_capture_index_files(
    index: dict[str, Any],
    artifacts_root: Path,
    path: str = "capture-index:$",
    *,
    plan: dict[str, Any] | None = None,
) -> None:
    root = artifacts_root.resolve()
    if not root.is_dir():
        fail("capture artifacts root is not a directory", str(artifacts_root))
    for capture_index, capture in enumerate(index["captures"]):
        if capture["status"] != "succeeded":
            continue
        capture_path = f"{path}.captures[{capture_index}]"
        image_path = (root / capture["image_path"]).resolve()
        sidecar_path = (root / capture["sidecar_path"]).resolve()
        for resolved, field in ((image_path, "image_path"), (sidecar_path, "sidecar_path")):
            if root not in resolved.parents:
                fail("capture artifact escaped its root", f"{capture_path}.{field}")
            if not resolved.is_file():
                fail("capture artifact is missing", f"{capture_path}.{field}")
        image_bytes = image_path.read_bytes()
        if not image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            fail("capture image is not a PNG", f"{capture_path}.image_path")
        image_digest = f"sha256:{hashlib.sha256(image_bytes).hexdigest()}"
        if image_digest != capture["sha256"]:
            fail("capture image SHA-256 does not match the index", f"{capture_path}.sha256")
        sidecar_bytes = sidecar_path.read_bytes()
        sidecar_digest = f"sha256:{hashlib.sha256(sidecar_bytes).hexdigest()}"
        if sidecar_digest != capture["sidecar_digest"]:
            fail("capture sidecar SHA-256 does not match the index", f"{capture_path}.sidecar_digest")
        try:
            sidecar = json.loads(sidecar_bytes)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            fail("capture sidecar is not valid JSON", f"{capture_path}.sidecar_path", details=str(exc))
        sidecar_obj = expect_object(sidecar, f"{capture_path}.sidecar")
        expect_keys(
            sidecar_obj,
            f"{capture_path}.sidecar",
            required={
                "schema_version",
                "kind",
                "run_id",
                "phase",
                "case_id",
                "browser_profile_id",
                "repro_spec_id",
                "checkpoint_id",
                "filename",
                "url",
                "adapter",
                "playwright_version",
                "browser_engine",
                "browser_version",
                "os",
                "viewport",
                "device_scale_factor",
                "locale",
                "timezone_id",
                "color_scheme",
                "persona_id",
                "captured_at",
                "git_sha",
                "assertion",
                "animations_disabled",
                "mask_count",
                "sha256",
                "local_integrity_verified",
            },
        )
        expected_sidecar_values = {
            "schema_version": CAPTURE_SCHEMA_VERSION,
            "kind": "capture-metadata",
            "run_id": index["run_id"],
            "phase": index["phase"],
            "case_id": index["case_id"],
            "browser_profile_id": index["browser_profile_id"],
            "repro_spec_id": index["repro_spec_id"],
            "checkpoint_id": capture["checkpoint_id"],
            "filename": capture["filename"],
            "url": capture["url"],
            "adapter": "playwright",
            "playwright_version": index["playwright_version"],
            "browser_engine": index["browser_engine"],
            "browser_version": index["browser_version"],
            "os": index["os"],
            "viewport": index["viewport"],
            "device_scale_factor": index["device_scale_factor"],
            "locale": index["locale"],
            "timezone_id": index["timezone_id"],
            "color_scheme": index["color_scheme"],
            "persona_id": index["persona_id"],
            "git_sha": index["git_sha"],
            "sha256": capture["sha256"],
            "animations_disabled": True,
            "local_integrity_verified": True,
        }
        for field, expected in expected_sidecar_values.items():
            if sidecar_obj[field] != expected:
                fail("capture sidecar metadata does not match its index", f"{capture_path}.sidecar.{field}")
        captured_at = expect_string(sidecar_obj["captured_at"], f"{capture_path}.sidecar.captured_at")
        if not RFC3339_RE.fullmatch(captured_at):
            fail("capture sidecar timestamp must be RFC 3339", f"{capture_path}.sidecar.captured_at")
        validate_capture_assertion(sidecar_obj["assertion"], f"{capture_path}.sidecar.assertion")
        expect_int(sidecar_obj["mask_count"], f"{capture_path}.sidecar.mask_count", minimum=0)
        if plan is not None:
            repro_spec = next(
                item
                for item in plan["contract"]["capture"]["repro_specs"]
                if item["spec_id"] == index["repro_spec_id"]
            )
            checkpoint = next(
                item
                for item in repro_spec["steps"]
                if item["kind"] == "checkpoint"
                and item["checkpoint_id"] == capture["checkpoint_id"]
            )
            if sidecar_obj["assertion"] != checkpoint["assertion"]:
                fail("capture sidecar assertion does not match the plan", f"{capture_path}.sidecar.assertion")
            if sidecar_obj["mask_count"] != len(checkpoint["masks"]):
                fail("capture sidecar mask count does not match the plan", f"{capture_path}.sidecar.mask_count")


def validate_manifest_capture_files(
    manifest: dict[str, Any],
    handoffs: list[tuple[str, dict[str, Any]]],
    run_root: Path,
    path: str = "manifest:$",
    *,
    plan: dict[str, Any] | None = None,
) -> None:
    """Re-read every manifest-selected PNG and sidecar before a provider write."""

    root = run_root.resolve()
    if not root.is_dir():
        fail("QA run artifact root is not a directory", str(run_root))
    capture_indexes: dict[str, dict[str, Any]] = {}
    for filename, handoff in handoffs:
        for capture_index, raw_index in enumerate(handoff.get("capture_indexes", [])):
            index_path = f"{filename}:$.capture_indexes[{capture_index}]"
            index = validate_capture_index(raw_index, index_path)
            digest_value = index["content_digest"]
            existing = capture_indexes.get(digest_value)
            if existing is not None and canonical_json(existing) != canonical_json(index):
                fail("capture index digest is associated with different content", index_path)
            capture_indexes[digest_value] = index

    validated_indexes: set[tuple[str, str]] = set()
    for entry_index, entry in enumerate(manifest["entries"]):
        for attachment_index, attachment in enumerate(entry.get("attachments", [])):
            if attachment.get("kind") != "screenshot":
                continue
            attachment_path = f"{path}.entries[{entry_index}].attachments[{attachment_index}]"
            index_digest = attachment.get("capture_index_digest")
            capture_index = capture_indexes.get(index_digest)
            if capture_index is None:
                fail(
                    "manifest screenshot references an unavailable capture index",
                    f"{attachment_path}.capture_index_digest",
                )
            image_relative = PurePosixPath(
                expect_string(attachment.get("path"), f"{attachment_path}.path")
            )
            sidecar_relative = PurePosixPath(
                expect_string(attachment.get("sidecar_path"), f"{attachment_path}.sidecar_path")
            )
            if image_relative.is_absolute() or sidecar_relative.is_absolute():
                fail("manifest screenshot artifacts must use relative paths", attachment_path)
            if ".." in image_relative.parts or ".." in sidecar_relative.parts:
                fail("manifest screenshot artifacts must remain inside the QA run directory", attachment_path)
            if image_relative.parent != sidecar_relative.parent:
                fail("screenshot and sidecar must share one capture output directory", attachment_path)
            matching = [
                item
                for item in capture_index["captures"]
                if item["status"] == "succeeded"
                and item["checkpoint_id"] == attachment.get("checkpoint_id")
            ]
            if len(matching) != 1:
                fail("manifest screenshot does not reference one successful checkpoint", attachment_path)
            capture = matching[0]
            if image_relative.name != capture["image_path"] or sidecar_relative.name != capture["sidecar_path"]:
                fail("manifest screenshot paths do not match the capture index", attachment_path)
            output_root = (root / Path(*image_relative.parent.parts)).resolve()
            if output_root != root and root not in output_root.parents:
                fail("manifest screenshot output directory escaped the QA run root", attachment_path)
            validation_key = (index_digest, str(output_root))
            if validation_key not in validated_indexes:
                validate_capture_index_files(
                    capture_index,
                    output_root,
                    f"{attachment_path}.capture_index",
                    plan=plan,
                )
                validated_indexes.add(validation_key)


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
    expect_keys(identity, path, required=fields, optional={"cms_adapter_id"})
    for field in fields - {"route_pattern"}:
        expect_stable_id(identity[field], f"{path}.{field}")
    route = expect_string(identity["route_pattern"], f"{path}.route_pattern")
    if not route.startswith("/") or (route != "/" and route.endswith("/")) or "//" in route:
        fail("route_pattern must be a canonical origin-free path", f"{path}.route_pattern")
    if "://" in route or "?" in route or "#" in route:
        fail("route_pattern must exclude origin, query, and fragment", f"{path}.route_pattern")
    if "cms_adapter_id" in identity:
        expect_stable_id(identity["cms_adapter_id"], f"{path}.cms_adapter_id")
    return identity


def validate_evidence_capture_reference(
    evidence: dict[str, Any],
    capture_indexes: dict[str, dict[str, Any]],
    allowed_index_digests: set[str],
    path: str,
) -> tuple[str, str] | None:
    if evidence["kind"] != "screenshot":
        return None
    binding = evidence["capture"]
    index_digest = binding["capture_index_digest"]
    if index_digest not in allowed_index_digests or index_digest not in capture_indexes:
        fail("screenshot evidence references an unbound capture index", f"{path}.capture.capture_index_digest")
    capture_index = capture_indexes[index_digest]
    matches = [
        item
        for item in capture_index["captures"]
        if item["checkpoint_id"] == binding["checkpoint_id"] and item["status"] == "succeeded"
    ]
    if len(matches) != 1:
        fail("screenshot evidence must reference one successful Playwright checkpoint", f"{path}.capture.checkpoint_id")
    capture = matches[0]
    if binding["sha256"] != capture["sha256"]:
        fail("screenshot digest does not match the capture index", f"{path}.capture.sha256")
    if PurePosixPath(evidence["path"]).name != capture["filename"]:
        fail("screenshot filename does not match the capture checkpoint", f"{path}.path")
    if PurePosixPath(binding["sidecar_path"]).name != capture["sidecar_path"]:
        fail("screenshot sidecar filename does not match the capture checkpoint", f"{path}.capture.sidecar_path")
    return index_digest, capture["checkpoint_id"]
