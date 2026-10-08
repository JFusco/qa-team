"""Validation phases for the Lead-owned run contract."""
from __future__ import annotations

import os
from typing import Any
from urllib.parse import urlsplit

from ..execution.capture import validate_capture_contract
from ..cms.contract import validate_cms_contract
from ..core import (
    CHROMIUM_VERSION,
    DISCOVERY_STATUS_VALUES,
    GIT_SHA_RE,
    MODEL_REASONING_EFFORTS,
    REQUIRED_EVIDENCE_VALUES,
    RFC3339_RE,
    TICKET_MODES,
    expect_bool,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_shell_safe_argument,
    expect_stable_id,
    expect_string,
    expect_string_list,
    expect_url,
    fail,
    validate_cleanup,
    validate_evidence,
)
from .agents import validate_escalation_provenance
from .companions import validate_companion_requests
from ..tickets.targets import validate_remediation_contract, validate_ticket_target


def _validate_scopes(contract: dict[str, Any], path: str) -> tuple[set[str], set[str]]:
    scopes = expect_list(contract["scope"], f"{path}.scope", nonempty=True)
    scope_ids: set[str] = set()
    critical_scope_ids: set[str] = set()
    for index, raw_scope in enumerate(scopes):
        item_path = f"{path}.scope[{index}]"
        item = expect_object(raw_scope, item_path)
        expect_keys(
            item,
            item_path,
            required={"scope_id", "kind", "critical", "includes", "excludes"},
        )
        scope_id = expect_stable_id(item["scope_id"], f"{item_path}.scope_id")
        if scope_id in scope_ids:
            fail("duplicate scope_id", f"{item_path}.scope_id")
        scope_ids.add(scope_id)
        expect_enum(item["kind"], f"{item_path}.kind", {"feature", "module", "workflow", "release"})
        if expect_bool(item["critical"], f"{item_path}.critical"):
            critical_scope_ids.add(scope_id)
        expect_string_list(item["includes"], f"{item_path}.includes", nonempty=True)
        expect_string_list(item["excludes"], f"{item_path}.excludes")
    return scope_ids, critical_scope_ids


def _validate_target(contract: dict[str, Any], path: str) -> tuple[dict[str, Any], str, set[str]]:
    from ..archive import HISTORICAL_SCHEMA_VERSION
    target = expect_object(contract["target"], f"{path}.target")
    expect_keys(
        target,
        f"{path}.target",
        required={
            "base_url",
            "environment",
            "environment_class",
            "build_ref",
            "git_sha",
            "allowed_origins",
        } | (set() if HISTORICAL_SCHEMA_VERSION else {"deployment_identity"}),
    )
    base_url = expect_url(target["base_url"], f"{path}.target.base_url")
    expect_string(target["environment"], f"{path}.target.environment")
    environment_class = expect_enum(
        target["environment_class"],
        f"{path}.target.environment_class",
        {"local", "development", "test", "staging", "production"},
    )
    from ..deployment import validate_target_identity
    expect_string(target["build_ref"], f"{path}.target.build_ref")
    if HISTORICAL_SCHEMA_VERSION:
        git_sha = expect_string(target["git_sha"], f"{path}.target.git_sha")
        if not GIT_SHA_RE.fullmatch(git_sha):
            fail("git_sha must be a full lowercase commit SHA", f"{path}.target.git_sha")
    else:
        validate_target_identity(target, f"{path}.target")
    origins = expect_string_list(
        target["allowed_origins"], f"{path}.target.allowed_origins", nonempty=True
    )
    for index, origin in enumerate(origins):
        parsed = urlsplit(origin)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.netloc
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            fail(
                "expected an http(s) origin without path, query, or fragment",
                f"{path}.target.allowed_origins[{index}]",
            )
        if parsed.username or parsed.password:
            fail("origin must not contain credentials", f"{path}.target.allowed_origins[{index}]")
    parsed_base = urlsplit(base_url)
    base_origin = f"{parsed_base.scheme}://{parsed_base.netloc}".rstrip("/")
    normalized_origins = {origin.rstrip("/") for origin in origins}
    if base_origin not in normalized_origins:
        fail("base_url origin must be present in allowed_origins", f"{path}.target.allowed_origins")
    return target, environment_class, normalized_origins


def _validate_browser_profiles(
    contract: dict[str, Any], capture_mode: str, path: str
) -> set[str]:
    capture_enabled = capture_mode in {"best-effort", "required"}
    profiles = expect_list(contract["browser_profiles"], f"{path}.browser_profiles", nonempty=True)
    profile_ids: set[str] = set()
    capture_fields = {
        "version",
        "device_scale_factor",
        "locale",
        "timezone_id",
        "color_scheme",
    }
    for index, raw_profile in enumerate(profiles):
        item_path = f"{path}.browser_profiles[{index}]"
        item = expect_object(raw_profile, item_path)
        expect_keys(
            item,
            item_path,
            required={"profile_id", "browser", "os", "viewport"}
            | (capture_fields if capture_enabled else set()),
            optional=(set() if capture_enabled else capture_fields) | {"screen", "os_release", "user_agent", "system_info_source"},
        )
        profile_id = expect_stable_id(item["profile_id"], f"{item_path}.profile_id")
        if profile_id in profile_ids:
            fail("duplicate profile_id", f"{item_path}.profile_id")
        profile_ids.add(profile_id)
        browser = expect_string(item["browser"], f"{item_path}.browser")
        if capture_enabled and browser != "chromium":
            fail("browser must be chromium for deterministic screenshot capture", f"{item_path}.browser")
        if "version" in item:
            version = expect_string(item["version"], f"{item_path}.version")
            if capture_enabled and version != CHROMIUM_VERSION:
                fail(f"browser version must be {CHROMIUM_VERSION}", f"{item_path}.version")
        if isinstance(item["os"], dict):
            profile_os = expect_object(item["os"], f"{item_path}.os")
            expect_keys(profile_os, f"{item_path}.os", required={"platform", "arch"})
            expect_enum(
                profile_os["platform"],
                f"{item_path}.os.platform",
                {"darwin", "linux", "win32"},
            )
            expect_string(profile_os["arch"], f"{item_path}.os.arch")
        elif capture_enabled:
            fail("screenshot capture requires exact OS platform and architecture", f"{item_path}.os")
        else:
            expect_string(item["os"], f"{item_path}.os")
        viewport = expect_object(item["viewport"], f"{item_path}.viewport")
        expect_keys(viewport, f"{item_path}.viewport", required={"width", "height"})
        expect_int(viewport["width"], f"{item_path}.viewport.width", minimum=1)
        expect_int(viewport["height"], f"{item_path}.viewport.height", minimum=1)
        if "screen" in item:
            screen = expect_object(item["screen"], f"{item_path}.screen")
            expect_keys(screen, f"{item_path}.screen", required={"width", "height"})
            for dimension in ("width", "height"):
                expect_int(screen[dimension], f"{item_path}.screen.{dimension}", minimum=1)
        for name in ("os_release", "user_agent", "system_info_source"):
            if name in item:
                expect_string(item[name], f"{item_path}.{name}")
        if "device_scale_factor" in item:
            scale = item["device_scale_factor"]
            if isinstance(scale, bool) or not isinstance(scale, (int, float)):
                fail("expected a number", f"{item_path}.device_scale_factor")
            if scale <= 0 or scale > 4:
                fail(
                    "device_scale_factor must be greater than 0 and at most 4",
                    f"{item_path}.device_scale_factor",
                )
        if "locale" in item:
            expect_string(item["locale"], f"{item_path}.locale")
        if "timezone_id" in item:
            expect_string(item["timezone_id"], f"{item_path}.timezone_id")
        if "color_scheme" in item:
            expect_enum(
                item["color_scheme"],
                f"{item_path}.color_scheme",
                {"light", "dark", "no-preference"},
            )
    return profile_ids


def _validate_personas(contract: dict[str, Any], capture_mode: str, path: str) -> set[str]:
    capture_enabled = capture_mode in {"best-effort", "required"}
    personas = expect_list(contract["personas"], f"{path}.personas", nonempty=True)
    persona_ids: set[str] = set()
    for index, raw_persona in enumerate(personas):
        item_path = f"{path}.personas[{index}]"
        item = expect_object(raw_persona, item_path)
        expect_keys(
            item,
            item_path,
            required={"persona_id", "test_account_ref"}
            | ({"storage_state_path"} if capture_enabled else set()),
            optional={"description"}
            | ({"storage_state_path"} if not capture_enabled else set()),
        )
        persona_id = expect_stable_id(item["persona_id"], f"{item_path}.persona_id")
        if persona_id in persona_ids:
            fail("duplicate persona_id", f"{item_path}.persona_id")
        persona_ids.add(persona_id)
        expect_string(item["test_account_ref"], f"{item_path}.test_account_ref")
        if "storage_state_path" in item:
            storage_path = expect_string(item["storage_state_path"], f"{item_path}.storage_state_path")
            if not os.path.isabs(storage_path):
                fail("storage_state_path must be absolute", f"{item_path}.storage_state_path")
        if "description" in item:
            expect_string(item["description"], f"{item_path}.description")
    return persona_ids


def _validate_safety(
    contract: dict[str, Any], environment_class: str, path: str
) -> dict[str, Any]:
    safety = expect_object(contract["safety"], f"{path}.safety")
    expect_keys(
        safety,
        f"{path}.safety",
        required={"mutation_policy", "test_data_namespace", "forbidden_actions", "cleanup"},
        optional={"authorization_source"},
    )
    mutation = expect_enum(
        safety["mutation_policy"],
        f"{path}.safety.mutation_policy",
        {"read-only", "test-data-only", "authorized-consequential"},
    )
    expect_string(safety["test_data_namespace"], f"{path}.safety.test_data_namespace")
    expect_string_list(safety["forbidden_actions"], f"{path}.safety.forbidden_actions")
    expect_enum(safety["cleanup"], f"{path}.safety.cleanup", {"required", "best-effort", "not-required"})
    if "authorization_source" in safety:
        expect_string(safety["authorization_source"], f"{path}.safety.authorization_source")
    if mutation == "authorized-consequential" and not safety.get("authorization_source"):
        fail("authorized-consequential testing requires an explicit authorization_source", f"{path}.safety")
    if environment_class == "production" and mutation != "read-only" and not safety.get("authorization_source"):
        fail("non-read-only production testing requires an explicit authorization_source", f"{path}.safety")
    return safety


def _validate_discovery(
    contract: dict[str, Any],
    profile_ids: set[str],
    persona_ids: set[str],
    blocks: dict[str, dict[str, Any]],
    path: str,
) -> tuple[dict[str, Any], set[str], str | None]:
    discovery = expect_object(contract["discovery"], f"{path}.discovery")
    context_fields = {
        "agent_id",
        "model",
        "reasoning_effort",
        "observed_at",
        "browser_profile",
        "persona",
    }
    expect_keys(
        discovery,
        f"{path}.discovery",
        required={"policy", "status", "reasons", "evidence", "unknowns", "cleanup"},
        optional=context_fields | {"escalation_of"},
    )
    expect_enum(discovery["policy"], f"{path}.discovery.policy", {"risk-triggered"})
    status = expect_enum(discovery["status"], f"{path}.discovery.status", DISCOVERY_STATUS_VALUES)
    expect_string_list(discovery["reasons"], f"{path}.discovery.reasons", nonempty=True)
    expect_string_list(discovery["unknowns"], f"{path}.discovery.unknowns")
    evidence_ids: set[str] = set()
    evidence_rows = expect_list(discovery["evidence"], f"{path}.discovery.evidence")
    for index, raw_evidence in enumerate(evidence_rows):
        evidence_path = f"{path}.discovery.evidence[{index}]"
        evidence = validate_evidence(raw_evidence, evidence_path)
        if evidence["evidence_id"] in evidence_ids:
            fail("duplicate evidence_id", f"{evidence_path}.evidence_id")
        evidence_ids.add(evidence["evidence_id"])
    validate_cleanup(
        discovery["cleanup"],
        f"{path}.discovery.cleanup",
        used_evidence_ids=evidence_ids,
    )
    present_context = (context_fields | {"escalation_of"}) & set(discovery)
    if status == "performed":
        missing = sorted(context_fields - set(discovery))
        if missing:
            fail(
                "performed discovery requires model-bound agent and browser context",
                f"{path}.discovery",
                details=missing,
            )
        if not evidence_rows:
            fail("performed discovery requires evidence", f"{path}.discovery.evidence")
    elif status in {"not-required", "intake-blocked"}:
        if present_context or evidence_rows:
            fail(
                f"{status} discovery must not claim an agent context or evidence",
                f"{path}.discovery",
            )
        if discovery["cleanup"]["status"] != "not-required":
            fail(
                f"{status} discovery requires not-required cleanup",
                f"{path}.discovery.cleanup.status",
            )
    else:
        for field in ("agent_id", "model", "reasoning_effort", "observed_at"):
            if field not in discovery:
                fail(
                    "blocked discovery requires model-bound agent context and observed_at",
                    f"{path}.discovery.{field}",
                )
        if not evidence_rows:
            fail("blocked discovery requires attempted-setup evidence", f"{path}.discovery.evidence")
    if "agent_id" in discovery:
        expect_stable_id(discovery["agent_id"], f"{path}.discovery.agent_id")
    if "model" in discovery:
        model = expect_enum(discovery["model"], f"{path}.discovery.model", set(MODEL_REASONING_EFFORTS))
        effort = expect_enum(
            discovery.get("reasoning_effort"),
            f"{path}.discovery.reasoning_effort",
            set().union(*MODEL_REASONING_EFFORTS.values()),
        )
        if effort not in MODEL_REASONING_EFFORTS[model]:
            fail(
                "reasoning_effort is not allowed for the selected model",
                f"{path}.discovery.reasoning_effort",
            )
    if "observed_at" in discovery:
        observed_at = expect_string(discovery["observed_at"], f"{path}.discovery.observed_at")
        if not RFC3339_RE.fullmatch(observed_at):
            fail("expected an RFC 3339 timestamp", f"{path}.discovery.observed_at")
    if "browser_profile" in discovery:
        profile = expect_stable_id(discovery["browser_profile"], f"{path}.discovery.browser_profile")
        if profile not in profile_ids:
            fail("unknown browser_profile", f"{path}.discovery.browser_profile")
    if "persona" in discovery:
        persona = expect_stable_id(discovery["persona"], f"{path}.discovery.persona")
        if persona not in persona_ids:
            fail("unknown persona", f"{path}.discovery.persona")
    if status in {"not-required", "intake-blocked"}:
        return discovery, evidence_ids, None
    block_id = validate_escalation_provenance(
        model=discovery["model"],
        reasoning_effort=discovery["reasoning_effort"],
        escalation_of=discovery.get("escalation_of"),
        agent_id=discovery["agent_id"],
        roles=["mapper"],
        case_ids=[],
        blocks=blocks,
        path=f"{path}.discovery",
    )
    return discovery, evidence_ids, block_id


def _validate_ticketing(contract: dict[str, Any], path: str) -> dict[str, Any]:
    ticketing = expect_object(contract["ticketing"], f"{path}.ticketing")
    expect_keys(
        ticketing,
        f"{path}.ticketing",
        required={"mode", "required_evidence", "max_new_tickets"},
        optional={
            "authorization_source",
            "target",
            "requested_labels",
            "max_write_attempts",
            "jira_screenshots",
            "github_screenshots",
        },
    )
    mode = expect_enum(ticketing["mode"], f"{path}.ticketing.mode", TICKET_MODES)
    target = validate_ticket_target(ticketing["target"], f"{path}.ticketing.target") if "target" in ticketing else {}
    for provider in ("github", "jira"):
        field = f"{provider}_screenshots"
        if field in ticketing:
            expect_enum(ticketing[field], f"{path}.ticketing.{field}", {"off", "finding-evidence"})
            if target.get("provider") != provider:
                fail(f"{field} requires a resolved {provider} target", f"{path}.ticketing.{field}")
    expect_int(ticketing["max_new_tickets"], f"{path}.ticketing.max_new_tickets", minimum=0)
    if "max_write_attempts" in ticketing:
        attempts = expect_int(ticketing["max_write_attempts"], f"{path}.ticketing.max_write_attempts", minimum=1)
        if attempts > 2:
            fail(
                "max_write_attempts cannot exceed one initial write plus one retry",
                f"{path}.ticketing.max_write_attempts",
            )
    evidence = expect_string_list(
        ticketing["required_evidence"], f"{path}.ticketing.required_evidence", nonempty=True
    )
    for index, value in enumerate(evidence):
        expect_enum(value, f"{path}.ticketing.required_evidence[{index}]", REQUIRED_EVIDENCE_VALUES)
    if "authorization_source" in ticketing:
        expect_string(ticketing["authorization_source"], f"{path}.ticketing.authorization_source")
    if mode == "auto" and (not ticketing.get("authorization_source") or "target" not in ticketing):
        fail("auto ticketing requires authorization_source and an exact target", f"{path}.ticketing")
    for field in ("requested_labels",):
        if field in ticketing:
            values = expect_string_list(ticketing[field], f"{path}.ticketing.{field}")
            for index, value in enumerate(values):
                expect_shell_safe_argument(value, f"{path}.ticketing.{field}[{index}]")
                if field == "requested_labels" and ticketing.get("target", {}).get("provider") == "jira" and any(char.isspace() for char in value):
                    fail("Jira labels cannot contain whitespace", f"{path}.ticketing.{field}[{index}]")
    validate_remediation_contract(contract["remediation"], ticketing, f"{path}.remediation")
    return ticketing


def _validate_variants(contract: dict[str, Any], path: str) -> dict[str, list[str]]:
    values: dict[str, list[str]] = {}
    if "variants" not in contract:
        return values
    for dimension, raw_values in expect_object(contract["variants"], f"{path}.variants").items():
        expect_stable_id(dimension, f"{path}.variants.{dimension}")
        values[dimension] = expect_string_list(
            raw_values, f"{path}.variants.{dimension}", nonempty=True
        )
    return values


def validate_contract(
    plan: dict[str, Any], blocks: dict[str, dict[str, Any]], path: str
) -> dict[str, Any]:
    contract_path = f"{path}.contract"
    contract = expect_object(plan["contract"], contract_path)
    expect_keys(
        contract,
        contract_path,
        required={
            "objective",
            "intake",
            "completion_tier",
            "scope",
            "target",
            "browser_profiles",
            "personas",
            "capture",
            "safety",
            "discovery",
            "ticketing",
            "remediation",
        },
        optional={"variants", "cms_authoring", "browser_backend", "companion_requests"},
    )
    validate_companion_requests(contract, {row["case_id"] for row in plan["coverage"]})
    expect_string(contract["objective"], f"{contract_path}.objective")
    expect_enum(
        contract["completion_tier"],
        f"{contract_path}.completion_tier",
        {
            "focused",
            "smoke",
            "targeted-regression",
            "adjacent-integration",
            "broad-workflow-regression",
            "exhaustive",
        },
    )
    scope_ids, critical_scope_ids = _validate_scopes(contract, contract_path)
    target, environment_class, allowed_origins = _validate_target(contract, contract_path)
    capture_mode, capture_spec_ids = validate_capture_contract(
        contract["capture"], f"{contract_path}.capture"
    )
    profile_ids = _validate_browser_profiles(contract, capture_mode, contract_path)
    persona_ids = _validate_personas(contract, capture_mode, contract_path)
    safety = _validate_safety(contract, environment_class, contract_path)
    cms = None
    if "cms_authoring" in contract:
        cms = validate_cms_contract(
            contract["cms_authoring"],
            allowed_origins=allowed_origins,
            persona_ids=persona_ids,
            safety=safety,
            environment_class=environment_class,
            path=f"{contract_path}.cms_authoring",
        )
    discovery, evidence_ids, discovery_block = _validate_discovery(
        contract, profile_ids, persona_ids, blocks, contract_path
    )
    ticketing = _validate_ticketing(contract, contract_path)
    return {
        "contract": contract,
        "scope_ids": scope_ids,
        "critical_scope_ids": critical_scope_ids,
        "target": target,
        "capture_mode": capture_mode,
        "capture_spec_ids": capture_spec_ids,
        "profile_ids": profile_ids,
        "persona_ids": persona_ids,
        "safety": safety,
        "cms": cms,
        "discovery": discovery,
        "discovery_evidence_ids": evidence_ids,
        "ticketing": ticketing,
        "declared_variant_values": _validate_variants(contract, contract_path),
        "referenced_blocks": [discovery_block] if discovery_block else [],
    }
