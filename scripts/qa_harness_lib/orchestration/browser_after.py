"""State-specific validation for immutable browser after-sidecars."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..core import canonical_json, expect_bool, expect_enum, expect_id_list, expect_object, expect_stable_id, fail
from .resources import validate_browser_resources

__all__ = ["validate_browser_call_after"]


def validate_browser_call_after(
    value: Any,
    before: dict[str, Any],
    resources: dict[str, dict[str, Any]] | list[dict[str, Any]],
    path: str = "after",
    *,
    authorizations: dict[str, dict[str, Any]] | None = None,
    shape_validator: Callable[[Any, str], dict[str, Any]],
    accessibility_validator: Callable[..., dict[str, Any]],
    intermediate_validator: Callable[..., dict[str, Any]],
    access_interruption_reasons: set[str],
) -> dict[str, Any]:
    """Validate exact after/before binding and state-specific proof."""

    after = shape_validator(value, path)
    resource_map = (
        resources
        if isinstance(resources, dict)
        else validate_browser_resources(resources, "browser_resources")
    )
    for field in (
        "run_id",
        "call_id",
        "sequence",
        "resource_id",
        "browser_id",
        "tab_id",
        "claim_id",
        "claim_event_id",
        "lease_generation",
        "owner_agent_id",
        "executor_agent_id",
        "executor_role",
        "executor",
        "assignment_id",
        "attempt_lineage_id",
        "session_browser_id",
        "attachment_lease_digest",
        "evaluated_at",
    ):
        if after.get(field) != before.get(field):
            fail(
                "browser after-sidecar does not match its before-sidecar",
                f"{path}.{field}",
            )
    if after["before_digest"] != before["content_digest"]:
        fail(
            "after-sidecar before_digest does not match the before-sidecar",
            f"{path}.before_digest",
        )
    mutation_intent = before["mutation_intent"]
    if not mutation_intent and after["mutation_outcome"] != "not-applicable":
        fail(
            "non-mutating browser calls require mutation_outcome not-applicable",
            f"{path}.mutation_outcome",
        )
    if mutation_intent and after["mutation_outcome"] == "not-applicable":
        fail(
            "mutating browser calls require an explicit mutation outcome",
            f"{path}.mutation_outcome",
        )
    compiled = before.get("execution_action")
    if compiled is not None:
        expect_id_list(
            after["evidence_ids"],
            f"{path}.evidence_ids",
            nonempty=compiled["checkpoint_id"] != "accessibility-readiness",
        )
        if "observed" not in after:
            fail(
                "compiled browser calls require structured observed state",
                f"{path}.observed",
            )
        expected_outcome = (
            "matched"
            if canonical_json(after["observed"])
            == canonical_json(compiled["expected"])
            else "mismatched"
        )
        if after.get("expectation_outcome") != expected_outcome:
            fail(
                "browser expectation outcome is not derived from its compiled action",
                f"{path}.expectation_outcome",
            )
        expected_class = (
            "access-interruption"
            if after["status"] != "completed"
            else "terminal" if compiled["terminal"] else "ordinary"
        )
        if after["state_class"] != expected_class:
            fail(
                "browser result state class is not derived from its compiled action",
                f"{path}.state_class",
            )
        if (
            before["operation_kind"] == "accessibility-readiness"
            and after["status"] == "completed"
            and expected_outcome != "matched"
        ):
            fail(
                "completed accessibility readiness must match its compiled expectation",
                f"{path}.expectation_outcome",
            )
    elif "expectation_outcome" in after:
        fail(
            "expectation outcome requires a packet-compiled browser action",
            f"{path}.expectation_outcome",
        )
    if after["state_class"] == "access-interruption":
        expect_enum(
            after.get("interruption_reason"),
            f"{path}.interruption_reason",
            access_interruption_reasons,
        )
        expect_bool(after.get("worker_responsive"), f"{path}.worker_responsive")
    elif "interruption_reason" in after or "worker_responsive" in after:
        fail("interruption fields require state_class access-interruption", path)
    resource = resource_map[before["resource_id"]]
    if before["operation_kind"] == "accessibility-readiness":
        if after["state_class"] != "access-interruption":
            if after["status"] != "completed":
                fail(
                    "accessibility readiness must complete before ownership is established",
                    f"{path}.status",
                )
            accessibility_validator(
                after.get("accessibility"),
                resource,
                f"{path}.accessibility",
                executor_agent_id=before["owner_agent_id"],
            )
        elif "accessibility" in after:
            fail(
                "failed readiness must not claim successful accessibility proof",
                f"{path}.accessibility",
            )
    elif "accessibility" in after and before["operation_kind"] != "access-recovery":
        fail(
            "accessibility proof is allowed only for readiness or recovery calls",
            f"{path}.accessibility",
        )
    if after["state_class"] == "authorized-intermediate":
        intermediate = expect_object(
            after.get("authorized_intermediate"),
            f"{path}.authorized_intermediate",
        )
        authorization_id = expect_stable_id(
            intermediate.get("authorization_id"),
            f"{path}.authorized_intermediate.authorization_id",
        )
        authorization = (authorizations or {}).get(authorization_id)
        if authorization is None:
            fail(
                "authorized intermediate state references an unknown sealed authorization",
                f"{path}.authorized_intermediate",
            )
        intermediate_validator(
            intermediate, authorization, f"{path}.authorized_intermediate"
        )
        if before["mutation_intent"] and after["mutation_outcome"] != "not-applied":
            fail(
                "an authorized confirmation surface cannot claim the intended mutation was already applied",
                f"{path}.mutation_outcome",
            )
    elif "authorized_intermediate" in after:
        fail(
            "authorized_intermediate details require matching state_class",
            f"{path}.authorized_intermediate",
        )
    reconciles_call = before.get("reconciles_call_id")
    if before["operation_kind"] == "access-recovery":
        recovered = expect_bool(
            after.get("access_recovered"), f"{path}.access_recovered"
        )
        if recovered:
            if after["status"] != "completed":
                fail("successful access recovery requires completed status", f"{path}.status")
            accessibility_validator(
                after.get("accessibility"),
                resource,
                f"{path}.accessibility",
                executor_agent_id=before["owner_agent_id"],
            )
            expect_enum(
                after.get("reconciled_mutation_outcome"),
                f"{path}.reconciled_mutation_outcome",
                {"applied", "not-applied", "unknown"},
            )
        elif "reconciled_mutation_outcome" in after:
            fail(
                "failed access recovery cannot claim a reconciled mutation outcome",
                f"{path}.reconciled_mutation_outcome",
            )
    elif "access_recovered" in after:
        fail("access recovery fields require operation_kind access-recovery", path)
    if reconciles_call is not None and before["operation_kind"] != "access-recovery":
        if after["status"] == "completed":
            expect_enum(
                after.get("reconciled_mutation_outcome"),
                f"{path}.reconciled_mutation_outcome",
                {"applied", "not-applied", "unknown"},
            )
        elif "reconciled_mutation_outcome" in after:
            fail(
                "failed reconciliation cannot claim a mutation outcome",
                f"{path}.reconciled_mutation_outcome",
            )
    elif (
        before["operation_kind"] != "access-recovery"
        and "reconciled_mutation_outcome" in after
    ):
        fail("reconciled mutation outcome requires reconciles_call_id", path)
    return after
