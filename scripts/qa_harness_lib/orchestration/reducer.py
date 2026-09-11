"""Structured blockers, deterministic next actions, and independent verdict axes."""
from __future__ import annotations

from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    digest,
    expect_digest,
    expect_bool,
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
from .browser import ELIGIBLE_ACCESS_INTERRUPTION_REASONS
from .blockers import BLOCKER_DOMAINS, validate_blockers

__all__ = [
    "derive_orchestration_verdicts",
    "derive_verdicts",
    "build_orchestration_summary",
    "reduce_next_action",
    "validate_blockers",
    "validate_orchestration_summary",
]


INCIDENT_KINDS = {
    *ELIGIBLE_ACCESS_INTERRUPTION_REASONS,
    "browser-timeout",
    "ownership-conflict",
    "session-loss",
    "tool-failure",
    "missing-after-sidecar",
    "owner-unresponsive",
    "validation-failure",
}


def _stable_or_none(value: Any, path: str) -> str | None:
    if value is None:
        return None
    return expect_stable_id(value, path)


def _string_or_none(value: Any, path: str) -> str | None:
    if value is None:
        return None
    return expect_string(value, path)


def _validate_incident(value: Any, path: str) -> dict[str, Any] | None:
    if value is None:
        return None
    incident = expect_object(value, path)
    expect_keys(
        incident,
        path,
        required={
            "kind",
            "status",
            "executor_role",
            "specialist_recovery_used",
            "worker_responsive",
            "mutation_outcome",
            "repeat_safe",
            "lead_retry_used",
        },
    )
    expect_enum(incident["kind"], f"{path}.kind", INCIDENT_KINDS)
    expect_enum(
        incident["status"],
        f"{path}.status",
        {"active", "failed", "timed-out", "interrupted", "recovered"},
    )
    expect_enum(incident["executor_role"], f"{path}.executor_role", {"specialist", "lead"})
    expect_bool(incident["specialist_recovery_used"], f"{path}.specialist_recovery_used")
    expect_bool(incident["worker_responsive"], f"{path}.worker_responsive")
    expect_enum(
        incident["mutation_outcome"],
        f"{path}.mutation_outcome",
        {"applied", "not-applied", "unknown", "not-applicable"},
    )
    expect_bool(incident["repeat_safe"], f"{path}.repeat_safe")
    expect_bool(incident["lead_retry_used"], f"{path}.lead_retry_used")
    return incident


def _validate_reducer_state(value: Any, path: str) -> dict[str, Any]:
    state = validate_top(
        value,
        "orchestration-reducer-state",
        path,
        required={
            "plan_digest",
            "orchestration_state_digest",
            "assignment_id",
            "attempt_lineage_id",
            "browser_resource_id",
            "tab_id",
            "call_id",
            "claim_id",
            "lease_generation",
            "current_actor",
            "lead_agent_id",
            "integrity",
            "incident",
            "ready_work_ids",
            "await_user",
            "blockers",
            "terminal",
            "content_digest",
        },
    )
    expect_digest(state["plan_digest"], f"{path}.plan_digest")
    expect_digest(
        state["orchestration_state_digest"], f"{path}.orchestration_state_digest"
    )
    for field in ("assignment_id", "attempt_lineage_id", "browser_resource_id", "call_id", "claim_id"):
        _stable_or_none(state[field], f"{path}.{field}")
    _string_or_none(state["tab_id"], f"{path}.tab_id")
    if state["lease_generation"] is not None:
        expect_int(state["lease_generation"], f"{path}.lease_generation", minimum=1)
    actor = expect_object(state["current_actor"], f"{path}.current_actor")
    expect_keys(actor, f"{path}.current_actor", required={"agent_id", "role"})
    expect_stable_id(actor["agent_id"], f"{path}.current_actor.agent_id")
    expect_enum(actor["role"], f"{path}.current_actor.role", {"specialist", "lead"})
    expect_stable_id(state["lead_agent_id"], f"{path}.lead_agent_id")
    integrity = expect_object(state["integrity"], f"{path}.integrity")
    expect_keys(integrity, f"{path}.integrity", required={"ownership", "fencing", "chain"})
    for field in ("ownership", "fencing", "chain"):
        expect_enum(integrity[field], f"{path}.integrity.{field}", {"valid", "violated"})
    state["incident"] = _validate_incident(state["incident"], f"{path}.incident")
    expect_id_list(state["ready_work_ids"], f"{path}.ready_work_ids")
    if state["await_user"] is not None:
        wait = expect_object(state["await_user"], f"{path}.await_user")
        expect_keys(wait, f"{path}.await_user", required={"reason_code", "question"})
        expect_stable_id(wait["reason_code"], f"{path}.await_user.reason_code")
        expect_string(wait["question"], f"{path}.await_user.question")
    state["blockers"] = validate_blockers(state["blockers"], f"{path}.blockers")
    expect_bool(state["terminal"], f"{path}.terminal")
    if state["current_actor"]["role"] != (
        state["incident"]["executor_role"] if state["incident"] is not None else state["current_actor"]["role"]
    ):
        fail("reducer incident role does not match the current actor", f"{path}.incident.executor_role")
    if state["current_actor"]["role"] == "lead" and state["current_actor"]["agent_id"] != state["lead_agent_id"]:
        fail("Lead reducer actor must be the run Lead", f"{path}.current_actor.agent_id")
    verify_artifact_seal(state, path)
    return state


def _action(state: dict[str, Any], kind: str, reason_code: str, actor: str, **extra: Any) -> dict[str, Any]:
    payload = {
        "kind": kind,
        "reason_code": reason_code,
        "automatic": kind != "await-user",
        "actor_agent_id": actor,
        "assignment_id": state["assignment_id"],
        "attempt_lineage_id": state["attempt_lineage_id"],
        "browser_resource_id": state["browser_resource_id"],
        "tab_id": state["tab_id"],
        "call_id": state["call_id"],
        "claim_id": state["claim_id"],
        "lease_generation": state["lease_generation"],
        "orchestration_state_digest": state["orchestration_state_digest"],
        **extra,
    }
    return {"action_id": digest("qaa", {"run_id": state["run_id"], **payload}), **payload}


def reduce_next_action(
    value: Any,
    path: str = "orchestration_state",
    *,
    orchestration_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Reduce current run state to exactly one ordered, executable next action."""

    state = _validate_reducer_state(value, path)
    if orchestration_state is not None:
        from .contract import validate_orchestration_state

        validated_orchestration = validate_orchestration_state(orchestration_state)
        if state["run_id"] != validated_orchestration["run_id"]:
            fail("reducer state run does not match orchestration state", f"{path}.run_id")
        if state["plan_digest"] != validated_orchestration["plan_digest"]:
            fail("reducer state plan does not match orchestration state", f"{path}.plan_digest")
        if state["orchestration_state_digest"] != validated_orchestration["content_digest"]:
            fail(
                "reducer state is stale for the current orchestration state",
                f"{path}.orchestration_state_digest",
            )
    lead_id = state["lead_agent_id"]
    if "violated" in state["integrity"].values():
        return _action(state, "close-blocked", "orchestration-integrity-violation", lead_id)
    incident = state["incident"]
    if incident is not None:
        failed = incident["status"] in {"active", "failed", "timed-out", "interrupted"}
        eligible_recovery = (
            failed
            and incident["executor_role"] == "specialist"
            and incident["kind"] in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
            and incident["worker_responsive"]
            and not incident["specialist_recovery_used"]
        )
        if eligible_recovery:
            return _action(
                state,
                "retry-once",
                "eligible-access-recovery",
                state["current_actor"]["agent_id"],
                mode="access-recovery",
                timeout_ms=10000,
            )
        specialist_fallback = (
            failed
            and incident["executor_role"] == "specialist"
            and (
                incident["specialist_recovery_used"]
                or incident["kind"] not in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
                or not incident["worker_responsive"]
            )
        )
        if specialist_fallback:
            return _action(state, "lead-fallback", "specialist-browser-failure", lead_id)
        safe_lead_retry = (
            failed
            and incident["executor_role"] == "lead"
            and incident["mutation_outcome"] == "not-applied"
            and incident["repeat_safe"]
            and not incident["lead_retry_used"]
        )
        if safe_lead_retry:
            return _action(
                state,
                "retry-once",
                "proven-safe-lead-retry",
                lead_id,
                mode="safe-replay",
                timeout_ms=30000,
            )
        if failed and incident["executor_role"] == "lead":
            return _action(state, "close-blocked", "lead-browser-recovery-exhausted", lead_id)
    if state["ready_work_ids"]:
        return _action(
            state,
            "continue",
            "ready-work-remains",
            state["current_actor"]["agent_id"],
            work_ids=sorted(state["ready_work_ids"]),
        )
    if state["await_user"] is not None:
        return _action(
            state,
            "await-user",
            state["await_user"]["reason_code"],
            lead_id,
            question=state["await_user"]["question"],
        )
    terminal_blockers = [
        blocker for blocker in state["blockers"] if blocker["recoverability"] == "terminal"
    ]
    if terminal_blockers:
        return _action(
            state,
            "close-blocked",
            "terminal-blocker",
            lead_id,
            blocker_domains=sorted({blocker["domain"] for blocker in terminal_blockers}),
        )
    if not state["terminal"]:
        return _action(
            state,
            "continue",
            "nonterminal-state",
            state["current_actor"]["agent_id"],
        )
    return _action(state, "close-complete", "terminal-state-reached", lead_id)


def _validate_coverage(value: Any, path: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    case_ids: set[str] = set()
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        row = expect_object(raw, item_path)
        expect_keys(row, item_path, required={"case_id", "critical", "status"})
        case_id = expect_stable_id(row["case_id"], f"{item_path}.case_id")
        if case_id in case_ids:
            fail("duplicate coverage case_id", f"{item_path}.case_id")
        case_ids.add(case_id)
        expect_bool(row["critical"], f"{item_path}.critical")
        expect_enum(
            row["status"],
            f"{item_path}.status",
            {"pass", "fail", "blocked", "not-run", "needs-product-decision"},
        )
        rows.append(row)
    return rows


def _validate_findings(value: Any, path: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    finding_ids: set[str] = set()
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        finding = expect_object(raw, item_path)
        expect_keys(finding, item_path, required={"finding_id", "validated", "blocking"})
        finding_id = expect_stable_id(finding["finding_id"], f"{item_path}.finding_id")
        if finding_id in finding_ids:
            fail("duplicate finding_id", f"{item_path}.finding_id")
        finding_ids.add(finding_id)
        expect_bool(finding["validated"], f"{item_path}.validated")
        expect_bool(finding["blocking"], f"{item_path}.blocking")
        findings.append(finding)
    return findings


def _validate_incidents(value: Any, path: str) -> list[dict[str, Any]]:
    incidents: list[dict[str, Any]] = []
    incident_ids: set[str] = set()
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        incident = expect_object(raw, item_path)
        expect_keys(incident, item_path, required={"incident_id", "status"})
        incident_id = expect_stable_id(incident["incident_id"], f"{item_path}.incident_id")
        if incident_id in incident_ids:
            fail("duplicate orchestration incident_id", f"{item_path}.incident_id")
        incident_ids.add(incident_id)
        expect_enum(incident["status"], f"{item_path}.status", {"recovered", "unrecovered"})
        incidents.append(incident)
    return incidents


def derive_orchestration_verdicts(value: Any, path: str = "verdict_input") -> dict[str, str]:
    """Derive product, QA-orchestration, and completion outcomes independently."""

    source = expect_object(value, path)
    expect_keys(
        source,
        path,
        required={"coverage", "findings", "blockers", "orchestration_incidents"},
    )
    coverage = _validate_coverage(source["coverage"], f"{path}.coverage")
    findings = _validate_findings(source["findings"], f"{path}.findings")
    blockers = validate_blockers(source["blockers"], f"{path}.blockers")
    incidents = _validate_incidents(
        source["orchestration_incidents"], f"{path}.orchestration_incidents"
    )
    qa_blocked = any(blocker["domain"] == "qa-orchestration" for blocker in blockers) or any(
        incident["status"] == "unrecovered" for incident in incidents
    )
    if qa_blocked:
        qa_status = "qa-orchestration-blocked"
    elif any(incident["status"] == "recovered" for incident in incidents):
        qa_status = "recovered"
    else:
        qa_status = "complete"
    critical = [row for row in coverage if row["critical"]]
    critical_failure = any(row["status"] == "fail" for row in critical)
    noncritical_failure = any(
        row["status"] == "fail" and not row["critical"] for row in coverage
    )
    blocking_finding = any(item["validated"] and item["blocking"] for item in findings)
    product_blocked = any(blocker["domain"] == "product" for blocker in blockers)
    critical_unknown = any(
        row["status"] in {"blocked", "not-run", "needs-product-decision"} for row in critical
    )
    observed = any(row["status"] in {"pass", "fail"} for row in coverage)
    if critical_failure or blocking_finding:
        product_verdict = "fail"
    elif product_blocked:
        product_verdict = "product-blocked"
    elif critical_unknown or not observed:
        product_verdict = "not-determined"
    elif noncritical_failure or any(item["validated"] for item in findings):
        product_verdict = "pass-with-issues"
    else:
        product_verdict = "pass"
    incomplete_coverage = any(
        row["status"] in {"blocked", "not-run", "needs-product-decision"} for row in coverage
    )
    unresolved_blocker = any(
        blocker["recoverability"] in {"await-user", "terminal"} for blocker in blockers
    )
    completion_status = (
        "incomplete"
        if incomplete_coverage or unresolved_blocker or qa_status == "qa-orchestration-blocked"
        else "complete"
    )
    return {
        "product_verdict": product_verdict,
        "qa_orchestration_status": qa_status,
        "completion_status": completion_status,
    }


derive_verdicts = derive_orchestration_verdicts


def _validate_next_action(value: Any, run_id: str, path: str) -> dict[str, Any]:
    action = expect_object(value, path)
    expect_keys(
        action,
        path,
        required={
            "action_id",
            "kind",
            "reason_code",
            "automatic",
            "actor_agent_id",
            "assignment_id",
            "attempt_lineage_id",
            "browser_resource_id",
            "tab_id",
            "call_id",
            "claim_id",
            "lease_generation",
            "orchestration_state_digest",
        },
        optional={"mode", "timeout_ms", "work_ids", "question", "blocker_domains"},
    )
    expect_stable_id(action["action_id"], f"{path}.action_id")
    kind = expect_enum(
        action["kind"],
        f"{path}.kind",
        {"retry-once", "lead-fallback", "continue", "await-user", "close-blocked", "close-complete"},
    )
    expect_stable_id(action["reason_code"], f"{path}.reason_code")
    if expect_bool(action["automatic"], f"{path}.automatic") != (kind != "await-user"):
        fail("only await-user actions are non-automatic", f"{path}.automatic")
    expect_stable_id(action["actor_agent_id"], f"{path}.actor_agent_id")
    for field in ("assignment_id", "attempt_lineage_id", "browser_resource_id", "call_id", "claim_id"):
        _stable_or_none(action[field], f"{path}.{field}")
    _string_or_none(action["tab_id"], f"{path}.tab_id")
    if action["lease_generation"] is not None:
        expect_int(action["lease_generation"], f"{path}.lease_generation", minimum=1)
    expect_digest(
        action["orchestration_state_digest"],
        f"{path}.orchestration_state_digest",
    )
    if "mode" in action:
        expect_enum(action["mode"], f"{path}.mode", {"access-recovery", "safe-replay"})
    if "timeout_ms" in action:
        timeout_ms = expect_int(action["timeout_ms"], f"{path}.timeout_ms", minimum=1)
        if timeout_ms > 30000:
            fail("next-action timeout_ms must be at most 30000", f"{path}.timeout_ms")
    if "work_ids" in action:
        work_ids = expect_id_list(action["work_ids"], f"{path}.work_ids", nonempty=True)
        if work_ids != sorted(work_ids):
            fail("next-action work_ids must be sorted", f"{path}.work_ids")
    if "question" in action:
        expect_string(action["question"], f"{path}.question")
    if "blocker_domains" in action:
        domains = expect_id_list(action["blocker_domains"], f"{path}.blocker_domains", nonempty=True)
        if domains != sorted(domains) or not set(domains).issubset(BLOCKER_DOMAINS):
            fail("next-action blocker domains must be sorted known domains", f"{path}.blocker_domains")
    supplied_id = action["action_id"]
    payload = dict(action)
    payload.pop("action_id")
    expected_id = digest("qaa", {"run_id": run_id, **payload})
    if supplied_id != expected_id:
        fail("next-action ID does not match its deterministic payload", f"{path}.action_id")
    return action


def validate_orchestration_summary(
    value: Any,
    path: str = "orchestration_summary",
    *,
    expected_run_id: str | None = None,
) -> dict[str, Any]:
    """Validate the sealed finalizer-facing orchestration summary."""

    summary = validate_top(
        value,
        "orchestration-summary",
        path,
        required={"blockers", "orchestration_incidents", "content_digest"},
        optional={"last_reducer_action"},
    )
    if expected_run_id is not None and summary["run_id"] != expected_run_id:
        fail("orchestration summary run_id does not match the run", f"{path}.run_id")
    validate_blockers(summary["blockers"], f"{path}.blockers")
    _validate_incidents(summary["orchestration_incidents"], f"{path}.orchestration_incidents")
    if "last_reducer_action" in summary:
        _validate_next_action(summary["last_reducer_action"], summary["run_id"], f"{path}.last_reducer_action")
    expect_digest(summary["content_digest"], f"{path}.content_digest")
    verify_artifact_seal(summary, path)
    return summary


def build_orchestration_summary(
    run_id: str,
    blockers: list[dict[str, Any]],
    orchestration_incidents: list[dict[str, Any]],
    *,
    last_reducer_action: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build and validate the compact summary consumed during finalization."""

    expect_stable_id(run_id, "run_id")
    validate_blockers(blockers)
    _validate_incidents(orchestration_incidents, "orchestration_incidents")
    value: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "orchestration-summary",
        "run_id": run_id,
        "blockers": blockers,
        "orchestration_incidents": orchestration_incidents,
    }
    if last_reducer_action is not None:
        _validate_next_action(last_reducer_action, run_id, "last_reducer_action")
        value["last_reducer_action"] = last_reducer_action
    summary = seal_artifact(value)
    return validate_orchestration_summary(summary)
