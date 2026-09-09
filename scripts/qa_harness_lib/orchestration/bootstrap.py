"""Bounded browser-allocation preflight and deterministic execution-mode policy."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from ..constants import SCHEMA_VERSION
from ..core import (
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
    validate_top,
    verify_artifact_seal,
)

__all__ = ["build_browser_bootstrap_decision", "validate_browser_bootstrap_decision"]


ALLOCATION_OUTCOMES = {"ready", "target-navigation-timeout", "allocation-failed"}
BINDING_STATUSES = {"live", "expired", "unresumable"}
CLEANUP_STATUSES = {"not-required", "closed", "released"}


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
            "evidence_ids",
        },
    )
    if expect_bool(coordination["checked_before_allocation"], f"{path}.checked_before_allocation") is not True:
        fail("delegation capability must be checked before any browser allocation", f"{path}.checked_before_allocation")
    expect_bool(coordination["mid_turn_coordinate_handoff"], f"{path}.mid_turn_coordinate_handoff")
    expect_bool(coordination["same_turn_resume"], f"{path}.same_turn_resume")
    expect_bool(coordination["collaboration_channel"], f"{path}.collaboration_channel")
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
    if usable and cleanup != "not-required":
        fail("a live ready allocation must remain open for same-turn execution", f"{path}.cleanup_status")
    if not usable and cleanup not in {"closed", "released"}:
        fail("failed, timed-out, expired, or unresumable allocation requires cleanup", f"{path}.cleanup_status")
    if not usable and not evidence_ids:
        fail("allocation failure and cleanup require direct evidence", f"{path}.evidence_ids")
    return allocation


def _derive_mode(coordination: dict[str, Any], allocations: list[dict[str, Any]]) -> tuple[str, list[str]]:
    capable = all(
        coordination[field]
        for field in ("mid_turn_coordinate_handoff", "same_turn_resume", "collaboration_channel")
    )
    if not capable:
        if allocations:
            fail("specialist allocation is forbidden when live handoff capability is unavailable", "browser-bootstrap:$.allocations")
        return "lead-owned-degraded", ["live-specialist-handoff-unavailable"]
    if not allocations:
        return "lead-owned-degraded", ["specialist-allocation-not-attempted"]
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
        return "lead-owned-degraded", reasons
    return "specialist-owned", []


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
    mode, degraded_reasons = _derive_mode(coordination, allocations)
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-bootstrap-decision",
            "run_id": expect_stable_id(run_id, "run_id"),
            "plan_digest": expect_digest(plan_digest, "plan_digest"),
            "coordination": coordination,
            "allocations": allocations,
            "browser_execution_mode": mode,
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
            "browser_execution_mode",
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
    if decision["browser_execution_mode"] != expected["browser_execution_mode"]:
        fail("bootstrap execution mode is not canonically derived", f"{path}.browser_execution_mode")
    if decision["degraded_reasons"] != expected["degraded_reasons"]:
        fail("bootstrap degraded reasons are not canonically derived", f"{path}.degraded_reasons")
    verify_artifact_seal(decision, path)
    return decision
