"""QA run-plan contract validation."""
from __future__ import annotations

import os
from typing import Any, Callable, Iterable
from urllib.parse import unquote, urlsplit

from .core import CHROMIUM_VERSION, DISCOVERY_STATUS_VALUES, ESCALATION_MODEL, ESCALATION_REASONING_EFFORT, GIT_SHA_RE, MODEL_REASONING_EFFORTS, PUBLISH_BOUNDARY_VALUES, REQUIRED_EVIDENCE_VALUES, RFC3339_RE, RISK_VALUES, ROUTINE_MODEL, ROUTINE_REASONING_EFFORT, SPECIALIST_ROLE_VALUES, STANDARD_VARIANT_KEYS, TICKET_MODES, expect_bool, expect_enum, expect_id_list, expect_int, expect_keys, expect_list, expect_object, expect_shell_safe_argument, expect_stable_id, expect_string, expect_string_list, expect_url, fail, has_secret, validate_cleanup, validate_evidence, validate_expectation_source, validate_top
from .targets import validate_remediation_contract, validate_ticket_target
from .capture import validate_capture_contract

__all__ = [
    "validate_plan",
]


def _validate_model_capability_blocks(
    plan: dict[str, Any], path: str
) -> dict[str, dict[str, Any]]:
    blocks: dict[str, dict[str, Any]] = {}
    blocked_agent_ids: set[str] = set()
    allowed_roles = {*SPECIALIST_ROLE_VALUES, "mapper"}
    raw_blocks = expect_list(
        plan.get("model_capability_blocks", []),
        f"{path}.model_capability_blocks",
    )
    for index, raw_block in enumerate(raw_blocks):
        block_path = f"{path}.model_capability_blocks[{index}]"
        block = expect_object(raw_block, block_path)
        expect_keys(
            block,
            block_path,
            required={
                "block_id",
                "agent_id",
                "model",
                "reasoning_effort",
                "roles",
                "case_ids",
                "observed_at",
                "reason",
            },
        )
        block_id = expect_stable_id(block["block_id"], f"{block_path}.block_id")
        if block_id in blocks:
            fail("duplicate model-capability block_id", f"{block_path}.block_id")
        blocked_agent_id = expect_stable_id(block["agent_id"], f"{block_path}.agent_id")
        if blocked_agent_id in blocked_agent_ids:
            fail("a blocked Mini agent may appear in only one model-capability block", f"{block_path}.agent_id")
        blocked_agent_ids.add(blocked_agent_id)
        if (
            block["model"] != ROUTINE_MODEL
            or block["reasoning_effort"] != ROUTINE_REASONING_EFFORT
        ):
            fail(
                "model-capability blocks must come from gpt-5.4-mini with low reasoning",
                block_path,
            )
        roles = expect_string_list(block["roles"], f"{block_path}.roles", nonempty=True)
        for role_index, role in enumerate(roles):
            expect_enum(role, f"{block_path}.roles[{role_index}]", allowed_roles)
        block_case_ids = expect_id_list(block["case_ids"], f"{block_path}.case_ids")
        if "mapper" in roles:
            if set(roles) != {"mapper"} or block_case_ids:
                fail(
                    "Mapper model-capability blocks require roles ['mapper'] and no case_ids",
                    block_path,
                )
        elif not block_case_ids:
            fail(
                "specialist model-capability blocks require at least one case_id",
                f"{block_path}.case_ids",
            )
        observed_at = expect_string(block["observed_at"], f"{block_path}.observed_at")
        if not RFC3339_RE.fullmatch(observed_at):
            fail("expected an RFC 3339 timestamp", f"{block_path}.observed_at")
        expect_string(block["reason"], f"{block_path}.reason")
        blocks[block_id] = block
    return blocks


def _validate_escalation_provenance(
    *,
    model: str,
    reasoning_effort: str,
    escalation_of: Any,
    agent_id: str,
    roles: list[str],
    case_ids: list[str],
    blocks: dict[str, dict[str, Any]],
    path: str,
) -> str | None:
    if model == ESCALATION_MODEL:
        if reasoning_effort != ESCALATION_REASONING_EFFORT:
            fail("the escalation model requires medium reasoning", f"{path}.reasoning_effort")
        if escalation_of is None:
            fail(
                "the escalation model requires escalation_of provenance",
                f"{path}.escalation_of",
            )
        block_id = expect_stable_id(escalation_of, f"{path}.escalation_of")
        block = blocks.get(block_id)
        if block is None:
            fail(
                "escalation_of must resolve to a recorded model-capability block",
                f"{path}.escalation_of",
                details={"block_id": block_id},
            )
        if block["agent_id"] == agent_id:
            fail(
                "the escalation agent must differ from the blocked Mini agent",
                f"{path}.agent_id",
            )
        if set(block["roles"]) != set(roles):
            fail(
                "model-capability block roles must match the escalated assignment",
                f"{path}.roles",
                details={"block_id": block_id, "blocked_roles": block["roles"]},
            )
        if set(block["case_ids"]) != set(case_ids):
            fail(
                "model-capability block case_ids must match the escalated assignment",
                f"{path}.case_ids",
                details={"block_id": block_id, "blocked_case_ids": block["case_ids"]},
            )
        return block_id

    if model != ROUTINE_MODEL or reasoning_effort != ROUTINE_REASONING_EFFORT:
        fail("routine browser assignments require gpt-5.4-mini with low reasoning", path)
    if escalation_of is not None:
        fail(
            "escalation_of is allowed only with the escalation model",
            f"{path}.escalation_of",
        )
    return None


def validate_plan(value: Any, path: str = "$") -> dict[str, Any]:
    plan = validate_top(
        value,
        "plan",
        path,
        required={"contract", "workflows", "coverage", "agent_assignments"},
        optional={"model_capability_blocks"},
    )
    model_capability_blocks = _validate_model_capability_blocks(plan, path)
    referenced_capability_blocks: list[str] = []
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
            "capture",
            "safety",
            "discovery",
            "ticketing",
            "remediation",
        },
        optional={"variants", "cms_authoring"},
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
        required={"base_url", "environment", "environment_class", "build_ref", "git_sha", "allowed_origins"},
    )
    base_url = expect_url(target["base_url"], f"{path}.contract.target.base_url")
    expect_string(target["environment"], f"{path}.contract.target.environment")
    environment_class = expect_enum(
        target["environment_class"],
        f"{path}.contract.target.environment_class",
        {"local", "development", "test", "staging", "production"},
    )
    expect_string(target["build_ref"], f"{path}.contract.target.build_ref")
    git_sha = expect_string(target["git_sha"], f"{path}.contract.target.git_sha")
    if not GIT_SHA_RE.fullmatch(git_sha):
        fail("git_sha must be a full lowercase commit SHA", f"{path}.contract.target.git_sha")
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

    capture_mode, capture_spec_ids = validate_capture_contract(
        contract["capture"], f"{path}.contract.capture"
    )

    profiles = expect_list(contract["browser_profiles"], f"{path}.contract.browser_profiles", nonempty=True)
    profile_ids: set[str] = set()
    for index, raw in enumerate(profiles):
        item_path = f"{path}.contract.browser_profiles[{index}]"
        item = expect_object(raw, item_path)
        base_profile_fields = {"profile_id", "browser", "os", "viewport"}
        capture_profile_fields = {
            "version",
            "device_scale_factor",
            "locale",
            "timezone_id",
            "color_scheme",
        }
        expect_keys(
            item,
            item_path,
            required=base_profile_fields | (capture_profile_fields if capture_mode == "required" else set()),
            optional=set() if capture_mode == "required" else capture_profile_fields,
        )
        profile_id = expect_stable_id(item["profile_id"], f"{item_path}.profile_id")
        if profile_id in profile_ids:
            fail("duplicate profile_id", f"{item_path}.profile_id")
        profile_ids.add(profile_id)
        browser_name = expect_string(item["browser"], f"{item_path}.browser")
        if capture_mode == "required" and browser_name != "chromium":
            fail("browser must be chromium for deterministic screenshot capture", f"{item_path}.browser")
        if "version" in item:
            version = expect_string(item["version"], f"{item_path}.version")
            if capture_mode == "required" and version != CHROMIUM_VERSION:
                fail(f"browser version must be {CHROMIUM_VERSION}", f"{item_path}.version")
        if isinstance(item["os"], dict):
            profile_os = expect_object(item["os"], f"{item_path}.os")
            expect_keys(profile_os, f"{item_path}.os", required={"platform", "arch"})
            expect_enum(profile_os["platform"], f"{item_path}.os.platform", {"darwin", "linux", "win32"})
            expect_string(profile_os["arch"], f"{item_path}.os.arch")
        elif capture_mode == "required":
            fail("screenshot capture requires exact OS platform and architecture", f"{item_path}.os")
        else:
            expect_string(item["os"], f"{item_path}.os")
        viewport = expect_object(item["viewport"], f"{item_path}.viewport")
        expect_keys(viewport, f"{item_path}.viewport", required={"width", "height"})
        expect_int(viewport["width"], f"{item_path}.viewport.width", minimum=1)
        expect_int(viewport["height"], f"{item_path}.viewport.height", minimum=1)
        if "device_scale_factor" in item:
            if isinstance(item["device_scale_factor"], bool) or not isinstance(item["device_scale_factor"], (int, float)):
                fail("expected a number", f"{item_path}.device_scale_factor")
            if item["device_scale_factor"] <= 0 or item["device_scale_factor"] > 4:
                fail("device_scale_factor must be greater than 0 and at most 4", f"{item_path}.device_scale_factor")
        if "locale" in item:
            expect_string(item["locale"], f"{item_path}.locale")
        if "timezone_id" in item:
            expect_string(item["timezone_id"], f"{item_path}.timezone_id")
        if "color_scheme" in item:
            expect_enum(item["color_scheme"], f"{item_path}.color_scheme", {"light", "dark", "no-preference"})

    personas = expect_list(contract["personas"], f"{path}.contract.personas", nonempty=True)
    persona_ids: set[str] = set()
    for index, raw in enumerate(personas):
        item_path = f"{path}.contract.personas[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"persona_id", "test_account_ref"}
            | ({"storage_state_path"} if capture_mode == "required" else set()),
            optional={"description"}
            | ({"storage_state_path"} if capture_mode == "not-required" else set()),
        )
        persona_id = expect_stable_id(item["persona_id"], f"{item_path}.persona_id")
        if persona_id in persona_ids:
            fail("duplicate persona_id", f"{item_path}.persona_id")
        persona_ids.add(persona_id)
        expect_string(item["test_account_ref"], f"{item_path}.test_account_ref")
        if "storage_state_path" in item:
            storage_state_path = expect_string(item["storage_state_path"], f"{item_path}.storage_state_path")
            if not os.path.isabs(storage_state_path):
                fail("storage_state_path must be absolute", f"{item_path}.storage_state_path")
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

    cms_authoring = contract.get("cms_authoring")
    if cms_authoring is not None:
        cms_path = f"{path}.contract.cms_authoring"
        cms_authoring = expect_object(cms_authoring, cms_path)
        expect_keys(
            cms_authoring,
            cms_path,
            required={
                "cms_base_url",
                "author_persona_id",
                "allowed_content_refs",
                "publish_boundary",
                "restore_required",
            },
        )
        cms_base_url = expect_url(cms_authoring["cms_base_url"], f"{cms_path}.cms_base_url")
        parsed_cms = urlsplit(cms_base_url)
        cms_origin = f"{parsed_cms.scheme}://{parsed_cms.netloc}".rstrip("/")
        if cms_origin not in normalized_origins:
            fail("cms_base_url origin must be present in allowed_origins", f"{cms_path}.cms_base_url")
        author_persona_id = expect_stable_id(
            cms_authoring["author_persona_id"], f"{cms_path}.author_persona_id"
        )
        if author_persona_id not in persona_ids:
            fail("unknown author persona", f"{cms_path}.author_persona_id")
        expect_string_list(
            cms_authoring["allowed_content_refs"],
            f"{cms_path}.allowed_content_refs",
            nonempty=True,
        )
        publish_boundary = expect_enum(
            cms_authoring["publish_boundary"],
            f"{cms_path}.publish_boundary",
            PUBLISH_BOUNDARY_VALUES,
        )
        restore_required = expect_bool(
            cms_authoring["restore_required"], f"{cms_path}.restore_required"
        )
        if publish_boundary == "authorized-publish":
            if mutation != "authorized-consequential" or not safety.get("authorization_source"):
                fail(
                    "authorized CMS publication requires consequential mutation authorization",
                    cms_path,
                )
            if environment_class == "production":
                fail("CMS publication coverage is restricted to non-production targets", cms_path)
            if safety["cleanup"] != "required" or not restore_required:
                fail(
                    "authorized CMS publication requires restoration and required cleanup",
                    cms_path,
                )

    discovery = expect_object(contract["discovery"], f"{path}.contract.discovery")
    expect_keys(
        discovery,
        f"{path}.contract.discovery",
        required={"policy", "status", "reasons", "evidence", "unknowns", "cleanup"},
        optional={
            "agent_id",
            "model",
            "reasoning_effort",
            "escalation_of",
            "observed_at",
            "browser_profile",
            "persona",
        },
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
    context_fields = {
        "agent_id",
        "model",
        "reasoning_effort",
        "observed_at",
        "browser_profile",
        "persona",
    }
    present_context = (context_fields | {"escalation_of"}) & set(discovery)
    if discovery_status == "performed":
        missing_context = sorted(context_fields - set(discovery))
        if missing_context:
            fail(
                "performed discovery requires model-bound agent and browser context",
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
        for field in ("agent_id", "model", "reasoning_effort", "observed_at"):
            if field not in discovery:
                fail(
                    "blocked discovery requires model-bound agent context and observed_at",
                    f"{path}.contract.discovery.{field}",
                )
        if not discovery_evidence:
            fail("blocked discovery requires attempted-setup evidence", f"{path}.contract.discovery.evidence")
    if "agent_id" in discovery:
        expect_stable_id(discovery["agent_id"], f"{path}.contract.discovery.agent_id")
    if "model" in discovery:
        model = expect_enum(
            discovery["model"],
            f"{path}.contract.discovery.model",
            set(MODEL_REASONING_EFFORTS),
        )
        effort = expect_enum(
            discovery.get("reasoning_effort"),
            f"{path}.contract.discovery.reasoning_effort",
            set().union(*MODEL_REASONING_EFFORTS.values()),
        )
        if effort not in MODEL_REASONING_EFFORTS[model]:
            fail(
                "reasoning_effort is not allowed for the selected model",
                f"{path}.contract.discovery.reasoning_effort",
            )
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
    if discovery_status != "not-required":
        discovery_block_id = _validate_escalation_provenance(
            model=discovery["model"],
            reasoning_effort=discovery["reasoning_effort"],
            escalation_of=discovery.get("escalation_of"),
            agent_id=discovery["agent_id"],
            roles=["mapper"],
            case_ids=[],
            blocks=model_capability_blocks,
            path=f"{path}.contract.discovery",
        )
        if discovery_block_id is not None:
            referenced_capability_blocks.append(discovery_block_id)

    ticketing = expect_object(contract["ticketing"], f"{path}.contract.ticketing")
    expect_keys(
        ticketing,
        f"{path}.contract.ticketing",
        required={"mode", "required_evidence", "max_new_tickets"},
        optional={
            "authorization_source", "target", "requested_labels", "requested_tags",
            "max_write_attempts", "attachment_policy",
        },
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
    if "attachment_policy" in ticketing:
        expect_enum(
            ticketing["attachment_policy"],
            f"{path}.contract.ticketing.attachment_policy",
            {"best-effort", "required", "off"},
        )
    if capture_mode == "required" and ticketing.get("attachment_policy") != "required":
        fail(
            "screenshot-required runs require attachment_policy: required",
            f"{path}.contract.ticketing.attachment_policy",
        )
    if "target" in ticketing:
        validate_ticket_target(ticketing["target"], f"{path}.contract.ticketing.target")
    if mode == "auto" and (not ticketing.get("authorization_source") or "target" not in ticketing):
        fail("auto ticketing requires authorization_source and an exact target", f"{path}.contract.ticketing")
    if mode == "auto" and capture_mode != "required":
        fail("automatic ticketing requires the Playwright screenshot contract", f"{path}.contract.capture.screenshots")
    for field in ("requested_labels", "requested_tags"):
        if field in ticketing:
            values = expect_string_list(ticketing[field], f"{path}.contract.ticketing.{field}")
            for index, value in enumerate(values):
                expect_shell_safe_argument(value, f"{path}.contract.ticketing.{field}[{index}]")
    validate_remediation_contract(contract["remediation"], ticketing, f"{path}.contract.remediation")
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
    coverage_by_id: dict[str, dict[str, Any]] = {}
    independence_by_case: dict[str, list[str]] = {}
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
            optional={
                "module_id",
                "capture_spec_id",
                "independent_from_case_ids",
                "cms_publication_required",
            },
        )
        case_id = expect_stable_id(item["case_id"], f"{item_path}.case_id")
        if case_id in case_ids:
            fail("duplicate case_id", f"{item_path}.case_id")
        case_ids.add(case_id)
        coverage_by_id[case_id] = item
        independence_by_case[case_id] = expect_id_list(
            item.get("independent_from_case_ids", []),
            f"{item_path}.independent_from_case_ids",
        )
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
        owner = expect_enum(item["owner"], f"{item_path}.owner", SPECIALIST_ROLE_VALUES)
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
        if "accessibility" in evidence_set and item["owner"] != "ux-accessibility":
            fail(
                "accessibility human checks must be owned by ux-accessibility",
                f"{item_path}.owner",
            )
        if item["owner"] == "cms-authoring":
            if cms_authoring is None:
                fail("cms-authoring coverage requires contract.cms_authoring", item_path)
            if persona != cms_authoring["author_persona_id"]:
                fail(
                    "cms-authoring coverage must use the declared author persona",
                    f"{item_path}.variants.persona",
                )
        publication_required = expect_bool(
            item.get("cms_publication_required", False),
            f"{item_path}.cms_publication_required",
        )
        if publication_required and item["owner"] != "cms-authoring":
            fail(
                "cms_publication_required is allowed only for cms-authoring coverage",
                f"{item_path}.cms_publication_required",
            )
        if capture_mode == "required":
            capture_spec_id = expect_stable_id(item.get("capture_spec_id"), f"{item_path}.capture_spec_id")
            if capture_spec_id not in capture_spec_ids:
                fail("unknown capture_spec_id", f"{item_path}.capture_spec_id")
        elif "capture_spec_id" in item:
            fail("screenshot-free coverage must not reference a capture spec", f"{item_path}.capture_spec_id")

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

    if cms_authoring is not None and "cms-authoring" not in coverage_owners:
        fail(
            "contract.cms_authoring must be omitted when no CMS coverage is planned",
            f"{path}.contract.cms_authoring",
        )
    regression_tiers = {
        "targeted-regression",
        "adjacent-integration",
        "broad-workflow-regression",
        "exhaustive",
    }
    if contract["completion_tier"] in regression_tiers and "regression" not in coverage_owners:
        fail(
            "the selected regression completion tier requires regression coverage",
            f"{path}.coverage",
        )
    for case_id, independent_ids in independence_by_case.items():
        if case_id in independent_ids:
            fail("a case cannot require independence from itself", f"{path}.coverage")
        unknown_independent = sorted(set(independent_ids) - case_ids)
        if unknown_independent:
            fail(
                "independent_from_case_ids references unknown coverage",
                f"{path}.coverage",
                details={"case_id": case_id, "unknown": unknown_independent},
            )

    for block_id, block in model_capability_blocks.items():
        unknown_block_cases = sorted(set(block["case_ids"]) - case_ids)
        if unknown_block_cases:
            fail(
                "model-capability block references unknown coverage cases",
                f"{path}.model_capability_blocks",
                details={"block_id": block_id, "unknown": unknown_block_cases},
            )
        if block["roles"] != ["mapper"]:
            blocked_case_owners = {
                coverage_by_id[case_id]["owner"] for case_id in block["case_ids"]
            }
            if set(block["roles"]) != blocked_case_owners:
                fail(
                    "model-capability block roles must match its case owners",
                    f"{path}.model_capability_blocks",
                    details={
                        "block_id": block_id,
                        "expected": sorted(blocked_case_owners),
                        "received": sorted(block["roles"]),
                    },
                )

    assignments = expect_list(
        plan["agent_assignments"], f"{path}.agent_assignments", nonempty=True
    )
    assigned_case_ids: set[str] = set()
    agent_ids: set[str] = set()
    for index, raw_assignment in enumerate(assignments):
        assignment_path = f"{path}.agent_assignments[{index}]"
        assignment = expect_object(raw_assignment, assignment_path)
        expect_keys(
            assignment,
            assignment_path,
            required={"agent_id", "model", "reasoning_effort", "roles", "case_ids"},
            optional={"escalation_of"},
        )
        agent_id = expect_stable_id(assignment["agent_id"], f"{assignment_path}.agent_id")
        if agent_id in agent_ids:
            fail("duplicate agent_id", f"{assignment_path}.agent_id")
        agent_ids.add(agent_id)
        model = expect_enum(
            assignment["model"], f"{assignment_path}.model", set(MODEL_REASONING_EFFORTS)
        )
        reasoning_effort = expect_enum(
            assignment["reasoning_effort"],
            f"{assignment_path}.reasoning_effort",
            set().union(*MODEL_REASONING_EFFORTS.values()),
        )
        if reasoning_effort not in MODEL_REASONING_EFFORTS[model]:
            fail(
                "reasoning_effort is not allowed for the selected model",
                f"{assignment_path}.reasoning_effort",
            )
        escalation_of = assignment.get("escalation_of")
        roles = expect_string_list(assignment["roles"], f"{assignment_path}.roles", nonempty=True)
        for role_index, role in enumerate(roles):
            expect_enum(role, f"{assignment_path}.roles[{role_index}]", SPECIALIST_ROLE_VALUES)
        assignment_case_ids = expect_id_list(
            assignment["case_ids"], f"{assignment_path}.case_ids", nonempty=True
        )
        unknown_cases = sorted(set(assignment_case_ids) - case_ids)
        if unknown_cases:
            fail("agent assignment references unknown cases", assignment_path, details=unknown_cases)
        duplicate_cases = sorted(set(assignment_case_ids) & assigned_case_ids)
        if duplicate_cases:
            fail("coverage cases must be assigned exactly once", assignment_path, details=duplicate_cases)
        assigned_case_ids.update(assignment_case_ids)
        owned_roles = {coverage_by_id[case_id]["owner"] for case_id in assignment_case_ids}
        if set(roles) != owned_roles:
            fail(
                "agent assignment roles must exactly match its case owners",
                f"{assignment_path}.roles",
                details={"expected": sorted(owned_roles), "received": sorted(roles)},
            )
        assignment_block_id = _validate_escalation_provenance(
            model=model,
            reasoning_effort=reasoning_effort,
            escalation_of=escalation_of,
            agent_id=agent_id,
            roles=roles,
            case_ids=assignment_case_ids,
            blocks=model_capability_blocks,
            path=assignment_path,
        )
        if assignment_block_id is not None:
            referenced_capability_blocks.append(assignment_block_id)
        variant_contexts = [
            {
                "case_id": case_id,
                "variants": coverage_by_id[case_id]["variants"],
            }
            for case_id in sorted(assignment_case_ids)
        ]
        if any(
            item["variants"] != variant_contexts[0]["variants"]
            for item in variant_contexts[1:]
        ):
            fail(
                "coalesced cases must share the complete variants object",
                f"{assignment_path}.case_ids",
                details=variant_contexts,
            )
        for case_id in assignment_case_ids:
            conflicting = sorted(set(independence_by_case[case_id]) & set(assignment_case_ids))
            if conflicting:
                fail(
                    "independent coverage cases cannot share an agent",
                    f"{assignment_path}.case_ids",
                    details={"case_id": case_id, "conflicts": conflicting},
                )
    missing_assignments = sorted(case_ids - assigned_case_ids)
    if missing_assignments:
        fail(
            "every coverage case must be assigned exactly once",
            f"{path}.agent_assignments",
            details=missing_assignments,
        )
    reused_capability_blocks = sorted(
        block_id
        for block_id in set(referenced_capability_blocks)
        if referenced_capability_blocks.count(block_id) > 1
    )
    if reused_capability_blocks:
        fail(
            "a model-capability block may authorize only one escalation",
            f"{path}.model_capability_blocks",
            details=reused_capability_blocks,
        )
    orphaned_capability_blocks = sorted(
        set(model_capability_blocks) - set(referenced_capability_blocks)
    )
    if orphaned_capability_blocks:
        fail(
            "every model-capability block must authorize exactly one escalation",
            f"{path}.model_capability_blocks",
            details=orphaned_capability_blocks,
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
