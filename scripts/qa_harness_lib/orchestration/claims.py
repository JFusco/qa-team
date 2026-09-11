"""Single-owner browser-tab claims with explicit fencing and access proof."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from ..core import (
    expect_bool,
    expect_digest,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    validate_top,
    verify_artifact_seal,
)
from .resources import browser_session_alias, validate_browser_resources

__all__ = ["validate_accessibility_snapshot", "validate_claim_history"]


CLAIM_EVENT_TYPES = {
    "claim-requested",
    "claim-granted",
    "claim-accepted",
    "accessibility-verified",
    "release-requested",
    "release-confirmed",
    "revoked",
}

VALID_ACCESS_SURFACES = {"document", "product-dialog", "browser-native-dialog"}
ALL_ACCESS_SURFACES = VALID_ACCESS_SURFACES | {
    "lock-screen",
    "extension-page",
    "browser-chrome",
    "unreadable",
}


def _normalized_origin(value: str, path: str) -> str:
    origin = expect_string(value, path).rstrip("/")
    parsed = urlsplit(origin)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.netloc
        or parsed.path
        or parsed.query
        or parsed.fragment
        or parsed.username
        or parsed.password
    ):
        fail("accessibility snapshot origin must be an allowed http(s) origin", path)
    return origin


def validate_accessibility_snapshot(
    value: Any,
    resource: dict[str, Any],
    path: str = "accessibility",
    *,
    executor_agent_id: str | None = None,
) -> dict[str, Any]:
    """Validate read-only proof that the exact claimed tab is accessible."""

    snapshot = expect_object(value, path)
    expect_keys(
        snapshot,
        path,
        required={
            "browser_id",
            "tab_id",
            "origin",
            "surface_kind",
            "readable",
            "attributable",
            "control_plane_only",
            "summary",
            "session_browser_id",
        }
    )
    if executor_agent_id is None:
        fail("accessibility proof requires an executor identity", path)
    expected_alias = browser_session_alias(resource, executor_agent_id, path)
    if expect_string(snapshot["session_browser_id"], f"{path}.session_browser_id") != expected_alias:
        fail("accessibility snapshot uses the wrong executor-local browser alias", f"{path}.session_browser_id")
    if expect_string(snapshot["browser_id"], f"{path}.browser_id") != resource["browser_id"]:
        fail("accessibility snapshot browser_id does not match the claim", f"{path}.browser_id")
    if expect_string(snapshot["tab_id"], f"{path}.tab_id") != resource["tab_id"]:
        fail("accessibility snapshot tab_id does not match the claim", f"{path}.tab_id")
    origin = _normalized_origin(snapshot["origin"], f"{path}.origin")
    allowed_origins = {item.rstrip("/") for item in resource["allowed_origins"]}
    if origin not in allowed_origins:
        fail("accessibility snapshot left the resource's allowed origins", f"{path}.origin")
    surface = expect_enum(snapshot["surface_kind"], f"{path}.surface_kind", ALL_ACCESS_SURFACES)
    readable = expect_bool(snapshot["readable"], f"{path}.readable")
    attributable = expect_bool(snapshot["attributable"], f"{path}.attributable")
    if not expect_bool(snapshot["control_plane_only"], f"{path}.control_plane_only"):
        fail("post-claim accessibility proof must be marked control-plane-only", f"{path}.control_plane_only")
    expect_string(snapshot["summary"], f"{path}.summary")
    if not readable or not attributable or surface not in VALID_ACCESS_SURFACES:
        fail(
            "claimed tab is not an attributable readable document or dialog",
            path,
            details={"surface_kind": surface, "readable": readable, "attributable": attributable},
        )
    return snapshot


def _validate_event_shape(raw: Any, path: str) -> dict[str, Any]:
    event = validate_top(
        raw,
        "browser-claim-event",
        path,
        required={
            "event_id",
            "sequence",
            "event_type",
            "actor_agent_id",
            "owner_agent_id",
            "assignment_id",
            "attempt_lineage_id",
            "resource_id",
            "browser_id",
            "tab_id",
            "session_browser_id",
            "claim_id",
            "lease_generation",
            "content_digest",
        },
        optional={
            "predecessor_digest",
            "accessibility",
            "readiness_call_id",
            "readiness_after_digest",
            "peer_insights_digest",
            "peer_insights_accepted_state_digest",
        },
    )
    expect_stable_id(event["event_id"], f"{path}.event_id")
    expect_int(event["sequence"], f"{path}.sequence", minimum=1)
    expect_enum(event["event_type"], f"{path}.event_type", CLAIM_EVENT_TYPES)
    for field in (
        "actor_agent_id",
        "owner_agent_id",
        "assignment_id",
        "attempt_lineage_id",
        "resource_id",
        "claim_id",
    ):
        expect_stable_id(event[field], f"{path}.{field}")
    expect_string(event["browser_id"], f"{path}.browser_id")
    expect_string(event["tab_id"], f"{path}.tab_id")
    expect_string(event["session_browser_id"], f"{path}.session_browser_id")
    expect_int(event["lease_generation"], f"{path}.lease_generation", minimum=1)
    peer_fields = {
        "peer_insights_digest",
        "peer_insights_accepted_state_digest",
    }
    present_peer_fields = peer_fields & set(event)
    if present_peer_fields:
        if event["event_type"] != "claim-requested":
            fail("peer-insights authority is allowed only on claim-requested", path)
        if present_peer_fields != peer_fields:
            fail("claim-requested peer-insights authority requires both digests", path)
        for field in sorted(peer_fields):
            expect_digest(event[field], f"{path}.{field}")
    if event["event_type"] == "accessibility-verified":
        expect_stable_id(event.get("readiness_call_id"), f"{path}.readiness_call_id")
        expect_digest(event.get("readiness_after_digest"), f"{path}.readiness_after_digest")
    elif "readiness_call_id" in event or "readiness_after_digest" in event:
        fail(
            "readiness call proof is allowed only on accessibility-verified",
            path,
        )
    verify_artifact_seal(event, path)
    return event


def _require_binding(
    event: dict[str, Any],
    current: dict[str, Any],
    path: str,
) -> None:
    for field in (
        "claim_id",
        "lease_generation",
        "owner_agent_id",
        "assignment_id",
        "attempt_lineage_id",
    ):
        if event[field] != current[field]:
            fail("claim event does not match the current fenced claim", f"{path}.{field}")


def _transition_claim(
    event: dict[str, Any],
    current: dict[str, Any] | None,
    last_generation: int,
    lead_agent_id: str,
    resource: dict[str, Any],
    path: str,
) -> dict[str, Any]:
    event_type = event["event_type"]
    actor = event["actor_agent_id"]
    owner = event["owner_agent_id"]
    if event_type == "claim-requested":
        if current is not None and current["state"] not in {"release-confirmed", "revoked"}:
            fail("a browser resource may have only one live claim", path)
        if event["lease_generation"] != last_generation + 1:
            fail("new claims must increment the resource lease generation by one", f"{path}.lease_generation")
        if actor != owner:
            fail("the requested owner must issue claim-requested", f"{path}.actor_agent_id")
        return {
            "claim_id": event["claim_id"],
            "lease_generation": event["lease_generation"],
            "owner_agent_id": owner,
            "assignment_id": event["assignment_id"],
            "attempt_lineage_id": event["attempt_lineage_id"],
            "resource_id": event["resource_id"],
            "state": event_type,
            "event_ids": [event["event_id"]],
            "accepted_event_id": None,
            "accessibility_event_id": None,
            **{
                field: event[field]
                for field in (
                    "peer_insights_digest",
                    "peer_insights_accepted_state_digest",
                )
                if field in event
            },
        }
    if current is None:
        fail("claim history must begin with claim-requested", path)
    _require_binding(event, current, path)
    transitions = {
        "claim-granted": {"claim-requested"},
        "claim-accepted": {"claim-granted"},
        "accessibility-verified": {"claim-accepted"},
        "release-requested": {"accessibility-verified"},
        "release-confirmed": {"release-requested"},
        "revoked": {"claim-granted", "claim-accepted", "accessibility-verified", "release-requested"},
    }
    if current["state"] not in transitions[event_type]:
        fail(
            "invalid browser claim handshake transition",
            f"{path}.event_type",
            details={"from": current["state"], "to": event_type},
        )
    lead_events = {"claim-granted", "release-confirmed", "revoked"}
    expected_actor = lead_agent_id if event_type in lead_events else owner
    if actor != expected_actor:
        fail("claim event was emitted by the wrong actor", f"{path}.actor_agent_id")
    updated = dict(current)
    updated["state"] = event_type
    updated["event_ids"] = [*current["event_ids"], event["event_id"]]
    if event_type == "claim-accepted":
        updated["accepted_event_id"] = event["event_id"]
    if event_type == "accessibility-verified":
        validate_accessibility_snapshot(
            event.get("accessibility"),
            resource,
            f"{path}.accessibility",
            executor_agent_id=owner,
        )
        updated["accessibility_event_id"] = event["event_id"]
    elif "accessibility" in event:
        fail("accessibility proof is allowed only on accessibility-verified", f"{path}.accessibility")
    return updated


def validate_claim_history(
    value: Any,
    resources: dict[str, dict[str, Any]] | list[dict[str, Any]],
    lead_agent_id: str,
    path: str = "claim_history",
) -> dict[str, Any]:
    """Validate the global claim chain and return historical/current claim state."""

    resource_map = (
        resources
        if isinstance(resources, dict)
        else validate_browser_resources(resources, "browser_resources")
    )
    lead_id = expect_stable_id(lead_agent_id, "lead_agent_id")
    events = [
        _validate_event_shape(raw, f"{path}[{index}]")
        for index, raw in enumerate(expect_list(value, path))
    ]
    if not events:
        return {"events": [], "events_by_id": {}, "claims": {}, "resources": {}}
    event_ids: set[str] = set()
    claims: dict[str, dict[str, Any]] = {}
    current_by_resource: dict[str, dict[str, Any]] = {}
    last_generation: dict[str, int] = {}
    previous_digest: str | None = None
    run_id = events[0]["run_id"]
    for index, event in enumerate(events):
        item_path = f"{path}[{index}]"
        if event["run_id"] != run_id:
            fail("all claim events must belong to one run", f"{item_path}.run_id")
        if event["sequence"] != index + 1:
            fail("claim event sequence must be contiguous from one", f"{item_path}.sequence")
        event_id = event["event_id"]
        if event_id in event_ids:
            fail("duplicate claim event_id", f"{item_path}.event_id")
        event_ids.add(event_id)
        if index == 0 and "predecessor_digest" in event:
            fail("the first claim event must not have a predecessor", f"{item_path}.predecessor_digest")
        if index > 0 and event.get("predecessor_digest") != previous_digest:
            fail("claim event predecessor does not match the prior event", f"{item_path}.predecessor_digest")
        resource = resource_map.get(event["resource_id"])
        if resource is None:
            fail("claim references an unknown browser resource", f"{item_path}.resource_id")
        if event["browser_id"] != resource["browser_id"] or event["tab_id"] != resource["tab_id"]:
            fail("claim browser/tab coordinates do not match the resource", item_path)
        expected_alias = browser_session_alias(resource, event["owner_agent_id"], item_path)
        if event["session_browser_id"] != expected_alias:
            fail("claim uses the wrong executor-local browser alias", f"{item_path}.session_browser_id")
        current = current_by_resource.get(event["resource_id"])
        updated = _transition_claim(
            event,
            current,
            last_generation.get(event["resource_id"], 0),
            lead_id,
            resource,
            item_path,
        )
        current_by_resource[event["resource_id"]] = updated
        last_generation[event["resource_id"]] = updated["lease_generation"]
        claims[updated["claim_id"]] = dict(updated)
        previous_digest = event["content_digest"]
    return {
        "events": events,
        "events_by_id": {event["event_id"]: event for event in events},
        "claims": claims,
        "resources": current_by_resource,
    }
