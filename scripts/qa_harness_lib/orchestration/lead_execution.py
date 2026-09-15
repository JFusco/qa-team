"""Eligibility for serialized Lead execution using attachment leases only."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def is_unbound_lead_execution(
    state: Mapping[str, Any], lane: Mapping[str, Any]
) -> bool:
    """Exclude durable bindings and any specialist execution or takeover history."""
    assignment_id = lane["assignment_id"]
    return (
        state["parallel_browser_execution"] == "off"
        and lane["execution_mode"] == "lead-owned-degraded"
        and lane["worker_ref_digest"] is None
        and lane["binding_id"] is None
        and lane["binding_generation"] is None
        and lane["recovery_attempts"] == 0
        and not any(
            row["specialist_agent_id"] == assignment_id
            and row["binding_status"] == "live"
            for row in state["browser_bootstrap"]["allocations"]
        )
        and not any(
            row["attestations"][0]["assignment_id"] == assignment_id
            for row in state["browser_bindings"]
        )
        and all(
            len(row["segments"]) == 1
            and row["segments"][0]["role"] == "lead"
            and row["segments"][0]["executor_agent_id"] == state["lead_agent_id"]
            for row in state["attempt_lineages"]
            if row["assignment_id"] == assignment_id
        )
    )


def can_start_unbound_lead_claim(
    state: Mapping[str, Any], lane: Mapping[str, Any]
) -> bool:
    """Only a fresh reserved assignment may enter the lease-only path."""
    assignment_id = lane["assignment_id"]
    return (
        is_unbound_lead_execution(state, lane)
        and lane["status"] == "reserved"
        and lane["open_call_id"] is None
        and not any(
            row["assignment_id"] == assignment_id
            for key in ("claim_history", "attempt_lineages")
            for row in state[key]
        )
        and not any(
            row["before"]["assignment_id"] == assignment_id
            for row in state["browser_calls"]
        )
    )
