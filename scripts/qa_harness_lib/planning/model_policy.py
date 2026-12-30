"""Current model routing and bounded runtime-attempt contracts.

These records describe routing and evidence. The invoking runtime must obtain
current project permission and budget capacity before dispatching an attempt.
"""
from __future__ import annotations

from typing import Any

from ..archive import HISTORICAL_SCHEMA_VERSION
from ..core import (
    ESCALATION_MODEL, ESCALATION_REASONING_EFFORT, ROUTINE_MODEL,
    ROUTINE_REASONING_EFFORT, SPECIALIST_ROLE_VALUES, expect_bool, expect_enum,
    expect_int, expect_keys, expect_list, expect_object, expect_stable_id,
    expect_string, fail, has_secret, seal_artifact, verify_artifact_seal,
)

__all__ = ["build_model_policy", "model_for_role", "build_model_retry", "validate_model_runtime", "validate_source_runtime"]

POLICY_VERSION = "qa-model-policy/v1"
RETRY_REASONS = {"model-unavailable", "model-not-supported", "insufficient-results"}


def model_for_role(role: str) -> dict[str, str]:
    if role == "independent-retest":
        role = "retest"
    expect_enum(role, "model-policy.role", {*SPECIALIST_ROLE_VALUES, "mapper", "lead", "fixer", "retest", "regression-author"})
    strong = role in {"lead", "fixer", "regression-author"}
    return {
        "model": ESCALATION_MODEL if strong else ROUTINE_MODEL,
        "reasoning_effort": ESCALATION_REASONING_EFFORT if strong else ROUTINE_REASONING_EFFORT,
    }


def _routes(role: str) -> dict[str, str]:
    if role == "mapper":
        return dict.fromkeys(sorted(RETRY_REASONS), "model-retry")
    if role in SPECIALIST_ROLE_VALUES:
        return {reason: "model-retry" if reason == "insufficient-results" else "model-capability-escalate"
                for reason in sorted(RETRY_REASONS)}
    return {}


def build_model_policy() -> dict[str, Any]:
    roles = sorted({*SPECIALIST_ROLE_VALUES, "mapper", "lead", "fixer", "retest", "regression-author"})
    return {
        "schema_version": POLICY_VERSION,
        "roles": {role: model_for_role(role) for role in roles},
        "escalation": {
            "max_retries_per_assignment": 1,
            "routes": {role: _routes(role) for role in roles},
            "receiving_roles": {"retest": "independent-retest"},
            "managed_receipt_authorizes_execution": False,
            "target": model_for_role("lead"),
            "reasons": sorted(RETRY_REASONS),
            "requires_current_project_authorization": True,
            "requires_budget_capacity": True,
        },
    }


def validate_model_runtime(value: Any, path: str = "model-runtime") -> dict[str, Any]:
    """Do not convert a requested model or desktop declaration into observation."""
    record = expect_object(value, path)
    expect_keys(record, path, required={"requested", "observed", "evidence_source"})
    requested = expect_object(record["requested"], f"{path}.requested")
    expect_keys(requested, f"{path}.requested", required={"model", "reasoning_effort"})
    allowed = [model_for_role("lead"), model_for_role("mapper")]
    if requested not in allowed:
        fail("requested model and effort are outside the current policy", f"{path}.requested")
    evidence = expect_enum(record["evidence_source"], f"{path}.evidence_source", {"runtime", "declared", "unreported"})
    observed = record["observed"]
    if evidence == "unreported":
        if observed is not None:
            fail("unreported runtime values must be null", f"{path}.observed")
    else:
        observed = expect_object(observed, f"{path}.observed")
        expect_keys(observed, f"{path}.observed", required={"model", "reasoning_effort"})
        for field in ("model", "reasoning_effort"):
            if observed[field] is not None:
                expect_string(observed[field], f"{path}.observed.{field}")
    if has_secret(record):
        fail("runtime provenance contains a secret-like value", path)
    return record


def build_model_retry(value: Any) -> dict[str, Any]:
    """Bind one retry to a stopped routine attempt and an explicit scoped grant."""
    path = "model-retry"
    source = expect_object(value, path)
    expect_keys(source, path, required={
        "assignment_id", "original_executor_id", "executor_id", "role", "reason",
        "evidence", "prior_retries", "original_attempt_stopped", "authorization",
        "original_runtime", "consumed_usage",
    })
    for field in ("assignment_id", "original_executor_id", "executor_id"):
        expect_stable_id(source[field], f"{path}.{field}")
    if source["original_executor_id"] == source["executor_id"]:
        fail("retry requires a new executor identity", f"{path}.executor_id")
    if model_for_role(source["role"])["model"] != ROUTINE_MODEL:
        fail("only a routine assignment can escalate", f"{path}.role")
    runtime = validate_model_runtime(source["original_runtime"])
    if runtime["requested"] != model_for_role(source["role"]):
        fail("original attempt must request the routine role model", path)
    retries = expect_list(source["prior_retries"], f"{path}.prior_retries")
    for retry in retries:
        verify_artifact_seal(retry, f"{path}.prior_retries")
    if retries:
        fail("one model retry is the maximum per assignment", f"{path}.prior_retries")
    if not expect_bool(source["original_attempt_stopped"], f"{path}.original_attempt_stopped"):
        fail("stop the original attempt before retrying", path)
    expect_enum(source["reason"], f"{path}.reason", RETRY_REASONS)
    if _routes(source["role"]).get(source["reason"]) != "model-retry":
        fail("managed retry record is unavailable for this role and reason", path)
    evidence = expect_list(source["evidence"], f"{path}.evidence", nonempty=True)
    for index, item in enumerate(evidence):
        expect_string(item, f"{path}.evidence[{index}]")
    grant = expect_object(source["authorization"], f"{path}.authorization")
    expect_keys(grant, f"{path}.authorization", required={"source", "assignment_id", "policy_revision", "budget_available"})
    expect_enum(grant["source"], f"{path}.authorization.source", {"lead-policy", "user-instruction"})
    expect_stable_id(grant["policy_revision"], f"{path}.authorization.policy_revision")
    if grant["assignment_id"] != source["assignment_id"] or not expect_bool(grant["budget_available"], f"{path}.authorization.budget_available"):
        fail("retry requires current scoped permission and budget capacity", path)
    usage = expect_object(source["consumed_usage"], f"{path}.consumed_usage")
    expect_keys(usage, f"{path}.consumed_usage", required={"input_tokens", "output_tokens", "elapsed_ms"})
    for field in usage:
        if usage[field] is not None:
            expect_int(usage[field], f"{path}.consumed_usage.{field}", minimum=0)
    if has_secret(source):
        fail("retry evidence contains a secret-like value", path)
    return seal_artifact({
        **source, "schema_version": "qa-model-retry/v1", "policy_version": POLICY_VERSION,
        "requested": model_for_role("lead"), "attempt": 2,
    })


def validate_source_runtime(source: dict[str, Any], path: str, expected: dict[str, Any]) -> None:
    if "runtime" not in source:
        return  # Source model/effort alone are declarations, not runtime observations.
    runtime = validate_model_runtime(source["runtime"], f"{path}.runtime")
    if HISTORICAL_SCHEMA_VERSION is None and runtime["requested"] != {
        field: expected[field] for field in ("model", "reasoning_effort")
    }:
        fail("runtime request differs from the authorized executor", f"{path}.runtime.requested")
    observed = runtime["observed"]
    if observed is not None and any(observed[field] is not None and observed[field] != source[field] for field in ("model", "reasoning_effort")):
        fail("runtime observation differs from the reported source", f"{path}.runtime")
