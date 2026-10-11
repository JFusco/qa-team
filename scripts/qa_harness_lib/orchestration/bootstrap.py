"""Bounded browser-allocation preflight and deterministic execution-mode policy."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any
from urllib.parse import urlsplit

from ..constants import SCHEMA_VERSION
from ..core import (
    RFC3339_RE,
    canonical_json,
    expect_bool,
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
    seal_artifact,
    validate_agent_identity,
    validate_evidence,
    validate_top,
    verify_artifact_seal,
)
from .resources import (
    TAB_ID_SOURCES,
    browser_session_alias,
    validate_browser_identity,
    validate_browser_resources,
)

__all__ = [
    "ADAPTER_ATTACHMENT_METHODS",
    "BOOTSTRAP_ATTACHMENT_METHODS",
    "LEASE_ATTACHMENT_METHODS",
    "build_browser_bootstrap_decision",
    "validate_attachment_verification",
    "validate_browser_bootstrap_authority",
    "validate_browser_bootstrap_bindings",
    "validate_browser_bootstrap_decision",
]


ADAPTER_ATTACHMENT_METHODS = {
    "get-tab",
    "create-browser-tab",
    "existing-tab-handle",
}
BOOTSTRAP_ATTACHMENT_METHODS = {"get-tab", "create-browser-tab"}
LEASE_ATTACHMENT_METHODS = set(ADAPTER_ATTACHMENT_METHODS)
ALLOCATION_OUTCOMES = {"ready", "target-navigation-timeout", "allocation-failed"}
BINDING_STATUSES = {"live", "expired", "unresumable"}
CLEANUP_STATUSES = {"not-required", "closed", "released"}


def validate_attachment_verification(
    value: Any,
    path: str,
    *,
    specialist_agent_id: str,
    allowed_methods: set[str],
    allocation_evidence_ids: list[str] | None = None,
) -> dict[str, Any]:
    attachment = expect_object(value, path)
    expect_keys(
        attachment,
        path,
        required={
            "verification_method",
            "status",
            "specialist",
            "browser_resource_id",
            "browser_id",
            "browser_identity",
            "session_browser_id",
            "provider_tab_id",
            "tab_id_source",
            "observed_at",
            "readable_probe",
            "evidence",
        },
    )
    method = expect_enum(
        attachment["verification_method"],
        f"{path}.verification_method",
        ADAPTER_ATTACHMENT_METHODS,
    )
    if method not in allowed_methods:
        fail(
            "attachment method is not permitted at this contract boundary",
            f"{path}.verification_method",
        )
    if attachment["status"] != "attached":
        fail("adapter attachment must report successful attached status", f"{path}.status")
    specialist = validate_agent_identity(
        attachment["specialist"],
        f"{path}.specialist",
        expected_agent_id=specialist_agent_id,
    )
    expect_stable_id(
        attachment["browser_resource_id"], f"{path}.browser_resource_id"
    )
    expect_string(attachment["browser_id"], f"{path}.browser_id")
    attachment["browser_identity"] = validate_browser_identity(
        attachment["browser_identity"], f"{path}.browser_identity"
    )
    expect_string(
        attachment["session_browser_id"], f"{path}.session_browser_id"
    )
    expect_string(attachment["provider_tab_id"], f"{path}.provider_tab_id")
    expect_enum(
        attachment["tab_id_source"], f"{path}.tab_id_source", TAB_ID_SOURCES
    )
    observed_at = expect_string(attachment["observed_at"], f"{path}.observed_at")
    if not RFC3339_RE.fullmatch(observed_at):
        fail("attachment observed_at must be an RFC 3339 timestamp", f"{path}.observed_at")
    try:
        if datetime.fromisoformat(observed_at.replace("Z", "+00:00")).tzinfo is None:
            raise ValueError
    except ValueError:
        fail("attachment observed_at must include a valid timezone", f"{path}.observed_at")
    probe = expect_object(attachment["readable_probe"], f"{path}.readable_probe")
    expect_keys(
        probe,
        f"{path}.readable_probe",
        required={"method", "status", "mutation"},
    )
    probe_method = (
        "dom-snapshot"
        if attachment["browser_identity"]["browser_family"] == "iab" and probe.get("method") == "dom-snapshot"
        else "accessibility-tree"
    )
    if probe != {
        "method": probe_method,
        "status": "readable",
        "mutation": "none",
    }:
        fail(
            "attachment requires a fresh read-only readable handle probe",
            f"{path}.readable_probe",
        )
    evidence = []
    for index, raw in enumerate(
        expect_list(attachment["evidence"], f"{path}.evidence", nonempty=True)
    ):
        item_path = f"{path}.evidence[{index}]"
        item = validate_evidence(raw, item_path)
        if (
            item["kind"] != "ui"
            or item["redaction_status"] != "reviewed-safe"
            or "summary" not in item
        ):
            fail(
                "tab attachment requires reviewed-safe UI evidence with a summary",
                item_path,
            )
        evidence.append(item)
    if (
        allocation_evidence_ids is not None
        and [item["evidence_id"] for item in evidence]
        != allocation_evidence_ids
    ):
        fail(
            "attachment evidence must exactly match allocation evidence_ids",
            f"{path}.evidence",
        )
    attachment["specialist"] = specialist
    attachment["evidence"] = evidence
    return attachment


def _target_url(value: Any, path: str) -> str:
    target = expect_string(value, path)
    parsed = urlsplit(target)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.netloc
        or parsed.username
        or parsed.password
    ):
        fail("browser allocation requires one direct http(s) target; about:blank is forbidden", path)
    return target


def _validate_coordination(value: Any, path: str) -> dict[str, Any]:
    coordination = expect_object(value, path)
    expect_keys(
        coordination,
        path,
        required={
            "checked_before_allocation",
            "mid_turn_coordinate_handoff",
            "same_turn_resume",
            "collaboration_channel",
            "max_concurrent_bindings",
            "evidence_ids",
        },
    )
    if expect_bool(coordination["checked_before_allocation"], f"{path}.checked_before_allocation") is not True:
        fail("delegation capability must be checked before any browser allocation", f"{path}.checked_before_allocation")
    expect_bool(coordination["mid_turn_coordinate_handoff"], f"{path}.mid_turn_coordinate_handoff")
    expect_bool(coordination["same_turn_resume"], f"{path}.same_turn_resume")
    expect_bool(coordination["collaboration_channel"], f"{path}.collaboration_channel")
    expect_int(
        coordination["max_concurrent_bindings"],
        f"{path}.max_concurrent_bindings",
        minimum=0,
    )
    expect_id_list(coordination["evidence_ids"], f"{path}.evidence_ids")
    return coordination


def _validate_allocation(value: Any, path: str) -> dict[str, Any]:
    allocation = expect_object(value, path)
    expect_keys(
        allocation,
        path,
        required={
            "specialist_agent_id",
            "browser_resource_id",
            "attempt_count",
            "target_url",
            "outcome",
            "binding_status",
            "cleanup_status",
            "evidence_ids",
        },
        optional={"attachment_verification"},
    )
    expect_stable_id(allocation["specialist_agent_id"], f"{path}.specialist_agent_id")
    expect_stable_id(allocation["browser_resource_id"], f"{path}.browser_resource_id")
    if expect_int(allocation["attempt_count"], f"{path}.attempt_count", minimum=1) != 1:
        fail("each specialist may attempt at most one browser allocation", f"{path}.attempt_count")
    _target_url(allocation["target_url"], f"{path}.target_url")
    outcome = expect_enum(allocation["outcome"], f"{path}.outcome", ALLOCATION_OUTCOMES)
    binding = expect_enum(allocation["binding_status"], f"{path}.binding_status", BINDING_STATUSES)
    cleanup = expect_enum(allocation["cleanup_status"], f"{path}.cleanup_status", CLEANUP_STATUSES)
    evidence_ids = expect_id_list(allocation["evidence_ids"], f"{path}.evidence_ids")
    usable = outcome == "ready" and binding == "live"
    if usable:
        if "attachment_verification" not in allocation:
            fail(
                "ready allocation requires exact tab attachment verification",
                f"{path}.attachment_verification",
            )
        allocation["attachment_verification"] = validate_attachment_verification(
            allocation["attachment_verification"],
            f"{path}.attachment_verification",
            specialist_agent_id=allocation["specialist_agent_id"],
            allowed_methods=BOOTSTRAP_ATTACHMENT_METHODS,
            allocation_evidence_ids=evidence_ids,
        )
    elif "attachment_verification" in allocation:
        fail(
            "only a current live ready allocation may carry attachment verification",
            f"{path}.attachment_verification",
        )
    if usable and cleanup != "not-required":
        fail("a live ready allocation must remain open for same-turn execution", f"{path}.cleanup_status")
    if not usable and cleanup not in {"closed", "released"}:
        fail("failed, timed-out, expired, or unresumable allocation requires cleanup", f"{path}.cleanup_status")
    if not usable and not evidence_ids:
        fail("allocation failure and cleanup require direct evidence", f"{path}.evidence_ids")
    return allocation


def validate_browser_bootstrap_bindings(
    decision: Mapping[str, Any],
    resources: Mapping[str, dict[str, Any]] | list[dict[str, Any]],
    assignments: list[dict[str, Any]],
    path: str = "browser_bootstrap",
) -> dict[str, Any]:
    """Bind successful attach/create proof to setup coordinates and roster authority."""

    resource_map = (
        dict(resources)
        if isinstance(resources, Mapping)
        else validate_browser_resources(resources, f"{path}.browser_resources")
    )
    assignment_map: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(assignments):
        item_path = f"{path}.assignments[{index}]"
        assignment = expect_object(raw, item_path)
        assignment_id = expect_stable_id(
            assignment.get("assignment_id"), f"{item_path}.assignment_id"
        )
        if assignment_id in assignment_map:
            fail("duplicate bootstrap assignment", f"{item_path}.assignment_id")
        role = expect_string(assignment.get("role"), f"{item_path}.role")
        identity = validate_agent_identity(
            {
                "agent_id": assignment_id,
                "title": assignment.get("title"),
                "role": role,
            },
            f"{item_path}.identity",
            expected_agent_id=assignment_id,
            expected_role=role,
        )
        assignment_map[assignment_id] = {
            "identity": identity,
            "browser_resource_id": expect_stable_id(
                assignment.get("browser_resource_id"),
                f"{item_path}.browser_resource_id",
            ),
        }

    for index, allocation in enumerate(decision["allocations"]):
        if allocation["outcome"] != "ready" or allocation["binding_status"] != "live":
            continue
        item_path = f"{path}.allocations[{index}]"
        assignment = assignment_map.get(allocation["specialist_agent_id"])
        if assignment is None:
            fail(
                "ready allocation specialist is not an orchestration assignment",
                f"{item_path}.specialist_agent_id",
            )
        resource_id = allocation["browser_resource_id"]
        if assignment["browser_resource_id"] != resource_id:
            fail(
                "ready allocation resource differs from the specialist assignment",
                f"{item_path}.browser_resource_id",
            )
        resource = resource_map.get(resource_id)
        if resource is None:
            fail(
                "ready allocation references an unknown browser resource",
                f"{item_path}.browser_resource_id",
            )
        attachment = allocation["attachment_verification"]
        expected_session_browser_id = browser_session_alias(
            resource, allocation["specialist_agent_id"], item_path
        )
        expected = {
            "specialist": assignment["identity"],
            "browser_resource_id": resource_id,
            "browser_id": resource["browser_id"],
            "browser_identity": resource["browser_identity"],
            "session_browser_id": expected_session_browser_id,
            "provider_tab_id": resource["tab_id"],
            "tab_id_source": resource["tab_id_source"],
        }
        received = {key: attachment[key] for key in expected}
        if received != expected:
            fail(
                "tab attachment verification differs from configured specialist coordinates",
                f"{item_path}.attachment_verification",
                details={"expected": expected, "received": received},
            )
    return dict(decision)


def _derive_capability(
    coordination: dict[str, Any], allocations: list[dict[str, Any]]
) -> tuple[str, list[str]]:
    capable = all(
        coordination[field]
        for field in ("mid_turn_coordinate_handoff", "same_turn_resume", "collaboration_channel")
    ) and coordination["max_concurrent_bindings"] > 0
    if not capable:
        if allocations:
            fail("specialist allocation is forbidden when live handoff capability is unavailable", "browser-bootstrap:$.allocations")
        return "unavailable", ["live-specialist-handoff-unavailable"]
    if not allocations:
        return "supported", ["specialist-allocation-not-attempted"]
    unusable = [
        allocation
        for allocation in allocations
        if allocation["outcome"] != "ready" or allocation["binding_status"] != "live"
    ]
    if unusable:
        reasons = sorted(
            {
                "specialist-allocation-failed"
                if item["outcome"] == "allocation-failed"
                else "specialist-target-navigation-timeout"
                if item["outcome"] == "target-navigation-timeout"
                else "specialist-binding-expired-or-unresumable"
                for item in unusable
            }
        )
        return "supported", reasons
    return "supported", []


def build_browser_bootstrap_decision(
    *, run_id: str, plan_digest: str, observation: Any
) -> dict[str, Any]:
    """Build a sealed pre-orchestration decision from bounded capability evidence."""

    source = expect_object(observation, "browser-bootstrap:$")
    expect_keys(source, "browser-bootstrap:$", required={"coordination", "allocations"})
    coordination = _validate_coordination(source["coordination"], "browser-bootstrap:$.coordination")
    allocations = [
        _validate_allocation(raw, f"browser-bootstrap:$.allocations[{index}]")
        for index, raw in enumerate(expect_list(source["allocations"], "browser-bootstrap:$.allocations"))
    ]
    owners = [item["specialist_agent_id"] for item in allocations]
    if len(owners) != len(set(owners)):
        fail("each specialist may have only one allocation record", "browser-bootstrap:$.allocations")
    resources = [item["browser_resource_id"] for item in allocations]
    if len(resources) != len(set(resources)):
        fail("each allocated browser resource must be unique", "browser-bootstrap:$.allocations")
    capability, degraded_reasons = _derive_capability(coordination, allocations)
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-bootstrap-decision",
            "run_id": expect_stable_id(run_id, "run_id"),
            "plan_digest": expect_digest(plan_digest, "plan_digest"),
            "coordination": coordination,
            "allocations": allocations,
            "specialist_handoff_capability": capability,
            "degraded_reasons": degraded_reasons,
        }
    )


def validate_browser_bootstrap_decision(
    value: Any,
    path: str = "browser_bootstrap",
    *,
    expected_run_id: str | None = None,
    expected_plan_digest: str | None = None,
) -> dict[str, Any]:
    """Validate and rederive a sealed bootstrap decision."""

    decision = validate_top(
        value,
        "browser-bootstrap-decision",
        path,
        required={
            "plan_digest",
            "coordination",
            "allocations",
            "specialist_handoff_capability",
            "degraded_reasons",
            "content_digest",
        },
    )
    if expected_run_id is not None and decision["run_id"] != expected_run_id:
        fail("bootstrap decision belongs to a different run", f"{path}.run_id")
    if expected_plan_digest is not None and decision["plan_digest"] != expected_plan_digest:
        fail("bootstrap decision is bound to a different plan", f"{path}.plan_digest")
    expected = build_browser_bootstrap_decision(
        run_id=decision["run_id"],
        plan_digest=decision["plan_digest"],
        observation={"coordination": decision["coordination"], "allocations": decision["allocations"]},
    )
    if (
        decision["specialist_handoff_capability"]
        != expected["specialist_handoff_capability"]
    ):
        fail(
            "bootstrap specialist capability is not canonically derived",
            f"{path}.specialist_handoff_capability",
        )
    if decision["degraded_reasons"] != expected["degraded_reasons"]:
        fail("bootstrap degraded reasons are not canonically derived", f"{path}.degraded_reasons")
    verify_artifact_seal(decision, path)
    return decision


def validate_browser_bootstrap_authority(
    decision: Any,
    observation: Any,
    resources: Mapping[str, dict[str, Any]] | list[dict[str, Any]],
    assignments: list[dict[str, Any]],
    *,
    expected_run_id: str,
    expected_plan_digest: str,
    path: str = "browser_bootstrap",
) -> dict[str, Any]:
    """Rebind a persisted decision to its observation and orchestration setup."""

    expected = build_browser_bootstrap_decision(
        run_id=expected_run_id,
        plan_digest=expected_plan_digest,
        observation=observation,
    )
    validate_browser_bootstrap_bindings(
        expected, resources, assignments, path
    )
    validated = validate_browser_bootstrap_decision(
        decision,
        path,
        expected_run_id=expected_run_id,
        expected_plan_digest=expected_plan_digest,
    )
    validate_browser_bootstrap_bindings(
        validated, resources, assignments, path
    )
    if canonical_json(validated) != canonical_json(expected):
        fail(
            "browser bootstrap decision differs from the canonical observation",
            path,
        )
    return validated
