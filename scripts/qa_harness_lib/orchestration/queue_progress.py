"""Pure canonical queue progress across one fenced Lead takeover."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from ..core import fail


def is_repeat_safe_interruption(pair: Mapping[str, Any]) -> bool:
    """Only interrupted nonmutating, repeat-safe reads qualify for this retry."""

    before, after = pair["before"], pair.get("after") or {}
    return (
        before.get("operation_kind") == "read-only"
        and before.get("repeatability") == "repeat-safe"
        and before.get("mutation_intent") is False
        and after.get("state_class") == "access-interruption"
        and after.get("mutation_outcome") == "not-applicable"
    )


def terminal_interruption_not_applied(pair: Mapping[str, Any]) -> bool:
    """A closed terminal Lead tool failure may release, never replay, authority."""
    before, after = pair["before"], pair.get("after") or {}
    return (
        before.get("executor_role") == "lead"
        and before.get("mutation_intent") is True
        and before.get("execution_action", {}).get("terminal") is True
        and after.get("status") == "interrupted"
        and after.get("state_class") == "access-interruption"
        and after.get("interruption_reason") == "tool-failure"
        and after.get("mutation_outcome") == "not-applied"
    )


def readonly_lead_interruption(calls: list[dict[str, Any]], queue: Mapping[str, Any]) -> bool:
    """Release a closed read-only tool interruption, preserving failure and suffix."""
    if not calls or any(action["mutation_intent"] for action in queue["actions"]):
        return False
    before, after = calls[-1]["before"], calls[-1].get("after") or {}
    return (
        before.get("executor_role") == "lead"
        and after.get("status") in {"interrupted", "error"}
        and after.get("state_class") == "access-interruption"
        and after.get("interruption_reason") == "tool-failure"
        and after.get("mutation_outcome") == "not-applicable"
        and all((pair.get("after") or {}).get("status") == "completed" for pair in calls[:-1])
    )


@dataclass(frozen=True)
class QueueProgress:
    effective_calls: tuple[dict[str, Any], ...]
    next_action: dict[str, Any] | None
    retry_of_call_id: str | None


def project_execution_queue(
    calls: list[dict[str, Any]], queue: Mapping[str, Any], path: str = "browser_calls"
) -> QueueProgress:
    """Validate ordered calls and retain one exact result per canonical action.

    Lead readiness replaces the original readiness result. A linked read-only
    retry replaces only the interrupted action; other specialist results remain.
    """

    effective: list[dict[str, Any]] = []
    pending: dict[str, Any] | None = None
    previous: dict[str, Any] | None = None
    for pair in calls:
        before = pair["before"]
        action = before.get("execution_action")
        if action is None:
            fail("browser call requires its exact canonical execution queue", path)
        if before.get("execution_queue_digest") != queue["content_digest"]:
            fail("browser call execution queue digest is stale", path)
        fallback_id = before.get("lead_fallback_of_call_id")
        replay_id = before.get("replay_of_call_id")
        if fallback_id is not None:
            original = previous
            if (
                original is None
                or fallback_id != original["before"]["call_id"]
                or original["before"]["executor_role"] != "specialist"
                or (original.get("after") or {}).get("state_class") != "access-interruption"
                or before["executor_role"] != "lead"
                or action != queue["actions"][0]
                or replay_id is not None
                or not effective
            ):
                fail("Lead readiness must follow its exact interrupted specialist call", path)
            if original["before"]["operation_kind"] != "accessibility-readiness":
                if not is_repeat_safe_interruption(original):
                    fail("Lead retry requires a repeat-safe nonmutating interruption", path)
                pending = original
            effective[0] = pair
        elif replay_id is not None:
            if (
                pending is None
                or replay_id != pending["before"]["call_id"]
                or previous is None
                or previous["before"].get("lead_fallback_of_call_id") != replay_id
                or (previous.get("after") or {}).get("status") != "completed"
                or before["executor_role"] != "lead"
                or before["claim_id"] != previous["before"]["claim_id"]
                or action != pending["before"]["execution_action"]
            ):
                fail("Lead retry must exactly follow its completed fallback readiness", path)
            effective[-1] = pair
            pending = None
        else:
            if pending is not None or (
                effective and (effective[-1].get("after") or {}).get("status") != "completed"
            ):
                fail("unresolved browser action cannot be skipped in the canonical queue", path)
            offset = len(effective)
            if offset >= len(queue["actions"]) or action != queue["actions"][offset]:
                fail("browser calls do not match the canonical execution queue prefix", path)
            effective.append(pair)
        previous = pair
    next_action = None
    retry_id = None
    if pending is not None:
        next_action = pending["before"]["execution_action"]
        retry_id = pending["before"]["call_id"]
    elif len(effective) < len(queue["actions"]):
        next_action = queue["actions"][len(effective)]
    return QueueProgress(tuple(effective), next_action, retry_id)
