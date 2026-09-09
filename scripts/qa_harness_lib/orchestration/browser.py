"""Browser-call sidecars, authorized intermediate states, and live claim gates."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from ..core import (
    canonical_text,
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
    validate_top,
    verify_artifact_seal,
)
from .claims import validate_accessibility_snapshot
from .resources import browser_session_alias, validate_browser_resources

__all__ = [
    "ELIGIBLE_ACCESS_INTERRUPTION_REASONS",
    "assess_authorized_intermediate",
    "validate_authorizations",
    "validate_authorized_intermediate",
    "validate_browser_call_after",
    "validate_browser_call_before",
    "validate_browser_call_sidecars",
]


ELIGIBLE_ACCESS_INTERRUPTION_REASONS = {
    "screen-lock-suspected",
    "extension-interruption",
    "accessibility-tree-loss",
}
ACCESS_INTERRUPTION_REASONS = ELIGIBLE_ACCESS_INTERRUPTION_REASONS | {
    "browser-timeout",
    "ownership-conflict",
    "session-loss",
    "tool-failure",
    "missing-after-sidecar",
}
OPERATION_KINDS = {
    "accessibility-readiness",
    "read-only",
    "mutating",
    "confirmation",
    "access-recovery",
}
RECOVERY_STEP_SEQUENCES = {
    ("reactivate-existing-tab", "read-accessibility-tree"),
    ("reselect-existing-tab", "read-accessibility-tree"),
}
CALL_STATUSES = {"completed", "error", "timed-out", "interrupted"}
MUTATION_OUTCOMES = {"applied", "not-applied", "unknown", "not-applicable"}
STATE_CLASSES = {"ordinary", "terminal", "authorized-intermediate", "access-interruption"}


def _origin(value: Any, path: str) -> str:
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
        fail("expected an http(s) origin without credentials, path, query, or fragment", path)
    return origin


def _validate_authorization(value: Any, path: str) -> dict[str, Any]:
    authorization = expect_object(value, path)
    expect_keys(
        authorization,
        path,
        required={
            "run_id",
            "plan_digest",
            "authorization_source",
            "authorization_id",
            "authorized_action",
            "target",
            "consequence",
            "origin",
            "forbidden_actions",
            "content_digest",
        },
    )
    expect_stable_id(authorization["run_id"], f"{path}.run_id")
    expect_digest(authorization["plan_digest"], f"{path}.plan_digest")
    expect_string(authorization["authorization_source"], f"{path}.authorization_source")
    expect_stable_id(authorization["authorization_id"], f"{path}.authorization_id")
    expect_stable_id(authorization["authorized_action"], f"{path}.authorized_action")
    expect_string(authorization["target"], f"{path}.target")
    expect_string(authorization["consequence"], f"{path}.consequence")
    _origin(authorization["origin"], f"{path}.origin")
    forbidden = expect_id_list(authorization["forbidden_actions"], f"{path}.forbidden_actions")
    if authorization["authorized_action"] in forbidden:
        fail("authorized action cannot also be forbidden", f"{path}.authorized_action")
    verify_artifact_seal(authorization, path)
    return authorization


def validate_authorizations(
    value: Any,
    path: str = "authorizations",
    *,
    expected_run_id: str | None = None,
    expected_plan_digest: str | None = None,
) -> dict[str, dict[str, Any]]:
    """Validate sealed consequential-action authorizations by stable ID."""

    authorizations: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        authorization = _validate_authorization(raw, item_path)
        if expected_run_id is not None and authorization["run_id"] != expected_run_id:
            fail("authorization run_id does not match orchestration state", f"{item_path}.run_id")
        if (
            expected_plan_digest is not None
            and authorization["plan_digest"] != expected_plan_digest
        ):
            fail(
                "authorization plan_digest does not match orchestration state",
                f"{item_path}.plan_digest",
            )
        authorization_id = authorization["authorization_id"]
        if authorization_id in authorizations:
            fail("duplicate authorization_id", f"{item_path}.authorization_id")
        authorizations[authorization_id] = authorization
    return authorizations


def _validate_intermediate_shape(value: Any, path: str) -> dict[str, Any]:
    state = expect_object(value, path)
    expect_keys(
        state,
        path,
        required={
            "state_class",
            "surface_kind",
            "authorization_id",
            "proposed_action",
            "displayed_target",
            "displayed_consequence",
            "origin",
            "accessible",
            "operable",
            "finding_candidate",
        },
    )
    if state["state_class"] != "authorized-intermediate":
        fail("state_class must be authorized-intermediate", f"{path}.state_class")
    expect_enum(
        state["surface_kind"],
        f"{path}.surface_kind",
        {"confirmation-dialog", "modal", "pending-screen"},
    )
    expect_stable_id(state["authorization_id"], f"{path}.authorization_id")
    expect_stable_id(state["proposed_action"], f"{path}.proposed_action")
    expect_string(state["displayed_target"], f"{path}.displayed_target")
    expect_string(state["displayed_consequence"], f"{path}.displayed_consequence")
    _origin(state["origin"], f"{path}.origin")
    expect_bool(state["accessible"], f"{path}.accessible")
    expect_bool(state["operable"], f"{path}.operable")
    expect_bool(state["finding_candidate"], f"{path}.finding_candidate")
    return state


def _intermediate_mismatch_reason(
    state: dict[str, Any], sealed: dict[str, Any], path: str
) -> str:
    if state["authorization_id"] != sealed["authorization_id"]:
        return "authorization-mismatch"
    if not state["accessible"] or not state["operable"]:
        return "unsafe-or-inaccessible"
    if _origin(state["origin"], f"{path}.origin") != _origin(
        sealed["origin"], "authorization.origin"
    ):
        return "off-origin"
    if state["proposed_action"] in sealed["forbidden_actions"]:
        return "forbidden-action"
    if state["proposed_action"] != sealed["authorized_action"]:
        return "action-mismatch"
    if canonical_text(state["displayed_target"]) != canonical_text(sealed["target"]):
        return "target-mismatch"
    if canonical_text(state["displayed_consequence"]) != canonical_text(
        sealed["consequence"]
    ):
        return "consequence-mismatch"
    return "authorized-intermediate"


def assess_authorized_intermediate(
    value: Any,
    authorization: Any,
    path: str = "authorized_intermediate",
) -> dict[str, Any]:
    """Return a deterministic continue/block assessment without expanding authority."""

    state = _validate_intermediate_shape(value, path)
    sealed = _validate_authorization(authorization, "authorization")
    reason = _intermediate_mismatch_reason(state, sealed, path)
    return {
        "decision": "continue" if reason == "authorized-intermediate" else "block",
        "reason_code": reason,
        "authorization_id": state["authorization_id"],
        "finding_candidate": state["finding_candidate"],
    }


def validate_authorized_intermediate(
    value: Any,
    authorization: Any,
    path: str = "authorized_intermediate",
) -> dict[str, Any]:
    """Accept only an exact, already-authorized intermediate browser state."""

    state = _validate_intermediate_shape(value, path)
    assessment = assess_authorized_intermediate(state, authorization, path)
    if assessment["decision"] != "continue":
        fail(
            "intermediate state does not exactly match the sealed authorization",
            path,
            details=assessment,
        )
    return state


def _validate_before_shape(value: Any, path: str) -> dict[str, Any]:
    before = validate_top(
        value,
        "browser-call-before",
        path,
        required={
            "call_id",
            "sequence",
            "resource_id",
            "browser_id",
            "tab_id",
            "claim_id",
            "claim_event_id",
            "lease_generation",
            "owner_agent_id",
            "assignment_id",
            "attempt_lineage_id",
            "operation",
            "operation_kind",
            "mutation_intent",
            "timeout_ms",
            "repeatability",
            "intended_effect",
            "expected_state",
            "content_digest",
        },
        optional={
            "predecessor_digest",
            "replay_of_call_id",
            "reconciles_call_id",
            "recovery_steps",
            "authorization_id",
            "action_id",
            "session_browser_id",
        },
    )
    for field in (
        "call_id",
        "resource_id",
        "claim_id",
        "claim_event_id",
        "owner_agent_id",
        "assignment_id",
        "attempt_lineage_id",
    ):
        expect_stable_id(before[field], f"{path}.{field}")
    expect_string(before["browser_id"], f"{path}.browser_id")
    expect_string(before["tab_id"], f"{path}.tab_id")
    if "session_browser_id" in before:
        expect_string(before["session_browser_id"], f"{path}.session_browser_id")
    expect_int(before["sequence"], f"{path}.sequence", minimum=1)
    expect_int(before["lease_generation"], f"{path}.lease_generation", minimum=1)
    expect_string(before["operation"], f"{path}.operation")
    operation_kind = expect_enum(before["operation_kind"], f"{path}.operation_kind", OPERATION_KINDS)
    mutation_intent = expect_bool(before["mutation_intent"], f"{path}.mutation_intent")
    timeout_ms = expect_int(before["timeout_ms"], f"{path}.timeout_ms", minimum=1)
    if timeout_ms > 30000:
        fail("every browser call timeout_ms must be at most 30000", f"{path}.timeout_ms")
    if operation_kind == "access-recovery" and timeout_ms != 10000:
        fail("access recovery timeout_ms must be exactly 10000", f"{path}.timeout_ms")
    if operation_kind in {"accessibility-readiness", "read-only", "access-recovery"} and mutation_intent:
        fail("readiness, read-only, and recovery calls must be non-mutating", f"{path}.mutation_intent")
    if operation_kind == "mutating" and not mutation_intent:
        fail("mutating calls must declare mutation_intent", f"{path}.mutation_intent")
    if operation_kind == "confirmation" and not mutation_intent:
        fail("confirmation calls must declare mutation_intent", f"{path}.mutation_intent")
    expect_enum(
        before["repeatability"],
        f"{path}.repeatability",
        {"repeat-safe", "not-repeat-safe", "inspect-before-retry"},
    )
    expect_string(before["intended_effect"], f"{path}.intended_effect")
    expect_string(before["expected_state"], f"{path}.expected_state")
    if "replay_of_call_id" in before:
        expect_stable_id(before["replay_of_call_id"], f"{path}.replay_of_call_id")
    if "reconciles_call_id" in before:
        expect_stable_id(before["reconciles_call_id"], f"{path}.reconciles_call_id")
        if operation_kind not in {"read-only", "access-recovery"}:
            fail(
                "mutation reconciliation must be read-only or access-recovery",
                f"{path}.reconciles_call_id",
            )
    if operation_kind == "access-recovery":
        if "reconciles_call_id" not in before:
            fail(
                "access recovery must identify the interrupted call it reconciles",
                f"{path}.reconciles_call_id",
            )
        recovery_steps = tuple(
            expect_id_list(before.get("recovery_steps"), f"{path}.recovery_steps", nonempty=True)
        )
        if recovery_steps not in RECOVERY_STEP_SEQUENCES:
            fail(
                "access recovery may only reactivate or reselect the existing tab and read its accessibility tree",
                f"{path}.recovery_steps",
            )
    elif "recovery_steps" in before:
        fail("recovery_steps require operation_kind access-recovery", f"{path}.recovery_steps")
    if operation_kind == "confirmation":
        expect_stable_id(before.get("authorization_id"), f"{path}.authorization_id")
        expect_stable_id(before.get("action_id"), f"{path}.action_id")
    elif "authorization_id" in before or "action_id" in before:
        fail("authorization_id and action_id are reserved for confirmation calls", path)
    verify_artifact_seal(before, path)
    return before


def _claim_for_call(
    before: dict[str, Any],
    claim_state: dict[str, Any],
    path: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    event = claim_state["events_by_id"].get(before["claim_event_id"])
    claim = claim_state["claims"].get(before["claim_id"])
    if event is None or claim is None:
        fail("browser call references an unknown claim or claim event", path)
    for field in (
        "resource_id",
        "browser_id",
        "tab_id",
        "claim_id",
        "lease_generation",
        "owner_agent_id",
        "assignment_id",
        "attempt_lineage_id",
    ):
        if before[field] != event[field]:
            fail("browser call binding does not match its claim event", f"{path}.{field}")
    expected_event_types = (
        {"claim-accepted", "accessibility-verified"}
        if before["operation_kind"] == "access-recovery"
        else {"claim-accepted"}
        if before["operation_kind"] == "accessibility-readiness"
        else {"accessibility-verified"}
    )
    if event["event_type"] not in expected_event_types:
        fail(
            "browser call is not permitted at this claim-handshake state",
            f"{path}.claim_event_id",
            details={"required": sorted(expected_event_types), "received": event["event_type"]},
        )
    return claim, event


def validate_browser_call_before(
    value: Any,
    claim_state: dict[str, Any],
    resources: dict[str, dict[str, Any]] | list[dict[str, Any]],
    path: str = "before",
    *,
    require_current_claim: bool = True,
) -> dict[str, Any]:
    """Validate the pre-call sidecar and reject unfenced operational calls."""

    before = _validate_before_shape(value, path)
    resource_map = (
        resources
        if isinstance(resources, dict)
        else validate_browser_resources(resources, "browser_resources")
    )
    resource = resource_map.get(before["resource_id"])
    if resource is None:
        fail("browser call references an unknown browser resource", f"{path}.resource_id")
    if before["browser_id"] != resource["browser_id"] or before["tab_id"] != resource["tab_id"]:
        fail("browser call coordinates do not match the browser resource", path)
    expected_alias = browser_session_alias(resource, before["owner_agent_id"], path)
    if expected_alias is not None:
        if before.get("session_browser_id") != expected_alias:
            fail("browser call uses the wrong executor-local browser alias", f"{path}.session_browser_id")
    elif "session_browser_id" in before:
        fail("legacy browser resources cannot use a session alias", f"{path}.session_browser_id")
    claim, _ = _claim_for_call(before, claim_state, path)
    if require_current_claim:
        current = claim_state["resources"].get(before["resource_id"])
        required_states = (
            {"claim-accepted", "accessibility-verified"}
            if before["operation_kind"] == "access-recovery"
            else {"claim-accepted"}
            if before["operation_kind"] == "accessibility-readiness"
            else {"accessibility-verified"}
        )
        if (
            current is None
            or current["claim_id"] != claim["claim_id"]
            or current["lease_generation"] != claim["lease_generation"]
            or current["state"] not in required_states
        ):
            fail("browser call uses a stale, released, revoked, or not-ready claim", path)
    return before


def _validate_after_shape(value: Any, path: str) -> dict[str, Any]:
    after = validate_top(
        value,
        "browser-call-after",
        path,
        required={
            "call_id",
            "sequence",
            "resource_id",
            "browser_id",
            "tab_id",
            "claim_id",
            "claim_event_id",
            "lease_generation",
            "owner_agent_id",
            "assignment_id",
            "attempt_lineage_id",
            "before_digest",
            "status",
            "mutation_outcome",
            "state_class",
            "resulting_state",
            "evidence_ids",
            "content_digest",
        },
        optional={
            "interruption_reason",
            "worker_responsive",
            "accessibility",
            "authorized_intermediate",
            "access_recovered",
            "reconciled_mutation_outcome",
            "session_browser_id",
        },
    )
    for field in (
        "call_id",
        "resource_id",
        "claim_id",
        "claim_event_id",
        "owner_agent_id",
        "assignment_id",
        "attempt_lineage_id",
    ):
        expect_stable_id(after[field], f"{path}.{field}")
    expect_string(after["browser_id"], f"{path}.browser_id")
    expect_string(after["tab_id"], f"{path}.tab_id")
    if "session_browser_id" in after:
        expect_string(after["session_browser_id"], f"{path}.session_browser_id")
    expect_int(after["sequence"], f"{path}.sequence", minimum=1)
    expect_int(after["lease_generation"], f"{path}.lease_generation", minimum=1)
    expect_string(after["before_digest"], f"{path}.before_digest")
    expect_enum(after["status"], f"{path}.status", CALL_STATUSES)
    expect_enum(after["mutation_outcome"], f"{path}.mutation_outcome", MUTATION_OUTCOMES)
    expect_enum(after["state_class"], f"{path}.state_class", STATE_CLASSES)
    expect_string(after["resulting_state"], f"{path}.resulting_state")
    expect_id_list(after["evidence_ids"], f"{path}.evidence_ids")
    verify_artifact_seal(after, path)
    if after["status"] != "completed" and after["state_class"] != "access-interruption":
        fail(
            "failed, timed-out, or interrupted browser calls require access-interruption state",
            f"{path}.state_class",
        )
    if after["state_class"] == "authorized-intermediate" and after["status"] != "completed":
        fail("authorized intermediate states require a completed browser call", f"{path}.status")
    return after


def validate_browser_call_after(
    value: Any,
    before: dict[str, Any],
    resources: dict[str, dict[str, Any]] | list[dict[str, Any]],
    path: str = "after",
    *,
    authorizations: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate exact after/before binding and state-specific proof."""

    after = _validate_after_shape(value, path)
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
        "assignment_id",
        "attempt_lineage_id",
        "session_browser_id",
    ):
        if after.get(field) != before.get(field):
            fail("browser after-sidecar does not match its before-sidecar", f"{path}.{field}")
    if after["before_digest"] != before["content_digest"]:
        fail("after-sidecar before_digest does not match the before-sidecar", f"{path}.before_digest")
    mutation_intent = before["mutation_intent"]
    if not mutation_intent and after["mutation_outcome"] != "not-applicable":
        fail("non-mutating browser calls require mutation_outcome not-applicable", f"{path}.mutation_outcome")
    if mutation_intent and after["mutation_outcome"] == "not-applicable":
        fail("mutating browser calls require an explicit mutation outcome", f"{path}.mutation_outcome")
    if after["state_class"] == "access-interruption":
        expect_enum(
            after.get("interruption_reason"),
            f"{path}.interruption_reason",
            ACCESS_INTERRUPTION_REASONS,
        )
        expect_bool(after.get("worker_responsive"), f"{path}.worker_responsive")
    elif "interruption_reason" in after or "worker_responsive" in after:
        fail("interruption fields require state_class access-interruption", path)
    resource = resource_map[before["resource_id"]]
    if before["operation_kind"] == "accessibility-readiness":
        if after["state_class"] != "access-interruption":
            if after["status"] != "completed":
                fail("accessibility readiness must complete before ownership is established", f"{path}.status")
            validate_accessibility_snapshot(
                after.get("accessibility"),
                resource,
                f"{path}.accessibility",
                executor_agent_id=before["owner_agent_id"],
            )
        elif "accessibility" in after:
            fail("failed readiness must not claim successful accessibility proof", f"{path}.accessibility")
    elif "accessibility" in after and before["operation_kind"] != "access-recovery":
        fail("accessibility proof is allowed only for readiness or recovery calls", f"{path}.accessibility")
    if after["state_class"] == "authorized-intermediate":
        intermediate = expect_object(after.get("authorized_intermediate"), f"{path}.authorized_intermediate")
        authorization_id = expect_stable_id(
            intermediate.get("authorization_id"), f"{path}.authorized_intermediate.authorization_id"
        )
        authorization = (authorizations or {}).get(authorization_id)
        if authorization is None:
            fail("authorized intermediate state references an unknown sealed authorization", f"{path}.authorized_intermediate")
        validate_authorized_intermediate(intermediate, authorization, f"{path}.authorized_intermediate")
        if before["mutation_intent"] and after["mutation_outcome"] != "not-applied":
            fail(
                "an authorized confirmation surface cannot claim the intended mutation was already applied",
                f"{path}.mutation_outcome",
            )
    elif "authorized_intermediate" in after:
        fail("authorized_intermediate details require matching state_class", f"{path}.authorized_intermediate")
    reconciles_call = before.get("reconciles_call_id")
    if before["operation_kind"] == "access-recovery":
        recovered = expect_bool(after.get("access_recovered"), f"{path}.access_recovered")
        if recovered:
            if after["status"] != "completed":
                fail("successful access recovery requires completed status", f"{path}.status")
            validate_accessibility_snapshot(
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
            fail("failed access recovery cannot claim a reconciled mutation outcome", f"{path}.reconciled_mutation_outcome")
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
    elif before["operation_kind"] != "access-recovery" and "reconciled_mutation_outcome" in after:
        fail("reconciled mutation outcome requires reconciles_call_id", path)
    return after


def validate_browser_call_sidecars(
    value: Any,
    claim_state: dict[str, Any],
    resources: dict[str, dict[str, Any]] | list[dict[str, Any]],
    path: str = "browser_calls",
    *,
    authorizations: dict[str, dict[str, Any]] | None = None,
    allow_open_final: bool = False,
) -> list[dict[str, Any]]:
    """Validate immutable before/after pairs and per-lineage digest chains."""

    pairs: list[dict[str, Any]] = []
    call_ids: set[str] = set()
    lineage_state: dict[str, dict[str, Any]] = {}
    for index, raw_pair in enumerate(expect_list(value, path)):
        pair_path = f"{path}[{index}]"
        pair = expect_object(raw_pair, pair_path)
        expect_keys(pair, pair_path, required={"before"}, optional={"after"})
        before = validate_browser_call_before(
            pair["before"],
            claim_state,
            resources,
            f"{pair_path}.before",
            require_current_claim=False,
        )
        if before["call_id"] in call_ids:
            fail("duplicate browser call_id", f"{pair_path}.before.call_id")
        call_ids.add(before["call_id"])
        lineage = lineage_state.setdefault(
            before["attempt_lineage_id"],
            {"sequence": 0, "after_digest": None, "open": False, "calls": {}},
        )
        if lineage["open"]:
            fail("no browser call may follow a missing after-sidecar", pair_path)
        expected_sequence = lineage["sequence"] + 1
        if before["sequence"] != expected_sequence:
            fail("browser call sequence must be contiguous within its attempt lineage", f"{pair_path}.before.sequence")
        if expected_sequence == 1 and "predecessor_digest" in before:
            fail("the first browser call must not have a predecessor", f"{pair_path}.before.predecessor_digest")
        if expected_sequence > 1 and before.get("predecessor_digest") != lineage["after_digest"]:
            fail("browser call predecessor must match the prior after-sidecar", f"{pair_path}.before.predecessor_digest")
        after = None
        if "after" in pair:
            after = validate_browser_call_after(
                pair["after"],
                before,
                resources,
                f"{pair_path}.after",
                authorizations=authorizations,
            )
        elif not allow_open_final:
            fail("every browser call requires an after-sidecar", f"{pair_path}.after")
        else:
            lineage["open"] = True
        replay_id = before.get("replay_of_call_id")
        if replay_id is not None:
            original = lineage["calls"].get(replay_id)
            if original is None or original["after"] is None:
                fail("replay_of_call_id must reference a prior completed call in the lineage", f"{pair_path}.before.replay_of_call_id")
            reconciliations = [
                candidate
                for candidate in lineage["calls"].values()
                if candidate["before"].get("reconciles_call_id") == replay_id
                and candidate["after"] is not None
                and candidate["after"]["status"] == "completed"
            ]
            proven_absent = original["after"]["mutation_outcome"] == "not-applied" or any(
                candidate["after"].get("reconciled_mutation_outcome") == "not-applied"
                for candidate in reconciliations
            )
            if (
                not original["before"]["mutation_intent"]
                or original["before"]["repeatability"] != "repeat-safe"
                or not proven_absent
            ):
                fail("browser action replay requires proven absence and repeat-safe intent", f"{pair_path}.before.replay_of_call_id")
        reconciles_id = before.get("reconciles_call_id")
        if reconciles_id is not None:
            original = lineage["calls"].get(reconciles_id)
            if original is None or original["after"] is None:
                fail(
                    "reconciles_call_id must reference a prior completed sidecar pair",
                    f"{pair_path}.before.reconciles_call_id",
                )
            if not original["before"]["mutation_intent"] or original["after"]["mutation_outcome"] != "unknown":
                fail(
                    "mutation reconciliation requires a prior mutation with unknown outcome",
                    f"{pair_path}.before.reconciles_call_id",
                )
        if before["operation_kind"] == "confirmation":
            if expected_sequence == 1:
                fail("confirmation requires a preceding authorized intermediate state", pair_path)
            previous_call = next(
                item for item in pairs if item["before"]["attempt_lineage_id"] == before["attempt_lineage_id"]
                and item["before"]["sequence"] == expected_sequence - 1
            )
            previous_after = previous_call["after"]
            if previous_after is None or previous_after["state_class"] != "authorized-intermediate":
                fail("confirmation must immediately follow an authorized intermediate state", pair_path)
            intermediate = previous_after["authorized_intermediate"]
            if (
                before["authorization_id"] != intermediate["authorization_id"]
                or before["action_id"] != intermediate["proposed_action"]
            ):
                fail("confirmation call does not match the authorized intermediate action", pair_path)
        validated = {"before": before, "after": after}
        pairs.append(validated)
        lineage["calls"][before["call_id"]] = validated
        lineage["sequence"] = before["sequence"]
        lineage["after_digest"] = after["content_digest"] if after is not None else None
    return pairs
