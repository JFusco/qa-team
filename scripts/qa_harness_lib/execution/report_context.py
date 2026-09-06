"""Final-report projection for runtime network observations."""
from __future__ import annotations

from typing import Any

from ..core import document_digest, fail
from .observations import validate_observation_log, validate_observation_triage

__all__ = [
    "append_runtime_observation_action_board",
    "summarize_runtime_observations",
]


def _reproduction_state(occurrence: dict[str, Any]) -> dict[str, Any]:
    """Keep the exact, sanitized state needed to reproduce a network symptom."""

    return {
        key: occurrence[key]
        for key in (
            "phase",
            "browser_resource_id",
            "action",
            "state",
            "route",
            "method",
            "resource_type",
            "result_class",
            "status_code",
            "observed_at",
        )
    }


def _action_item(
    index: int,
    occurrence: dict[str, Any],
    *,
    disposition: str,
    candidate_title: str,
    next_action: str,
) -> dict[str, Any]:
    recommendation = {
        "needs-focused-reproduction": "REPRO",
        "needs-product-decision": "DECISION",
        "needs-lead-triage": "TRIAGE",
    }[disposition]
    return {
        "action_id": f"N{index}",
        "occurrence_id": occurrence["occurrence_id"],
        "candidate_title": candidate_title,
        "classification": disposition,
        "severity": "not-assessed",
        "reproduction_state": _reproduction_state(occurrence),
        "impact": occurrence["ui_impact"],
        "evidence_ids": occurrence["evidence_ids"],
        "user_visible": occurrence["user_visible"],
        "unexpected": occurrence["unexpected"],
        "recovered": occurrence["recovered"],
        "screenshot": "not-bound: no finding-level screenshot outcome exists yet",
        "ticket_readiness": (
            "decision-required"
            if disposition == "needs-product-decision"
            else "reproduction-required"
            if disposition == "needs-focused-reproduction"
            else "lead-triage-required"
        ),
        "fix_readiness": "finding-not-validated",
        "recommended_action": recommendation,
        "next_action": next_action,
    }


def _untriaged_action_items(log: dict[str, Any]) -> list[dict[str, Any]]:
    items = []
    for index, occurrence in enumerate(log["occurrences"], start=1):
        result = (
            str(occurrence["status_code"])
            if occurrence["status_code"] is not None
            else occurrence["result_class"]
        )
        items.append(
            _action_item(
                index,
                occurrence,
                disposition="needs-lead-triage",
                candidate_title=(
                    f"{occurrence['method']} {occurrence['route']} returned {result} "
                    f"during {occurrence['action']}"
                ),
                next_action=(
                    "Lead must classify this occurrence as a finding, named reproduction, "
                    "product/environment/provider issue, duplicate/consequence, or explicit non-defect."
                ),
            )
        )
    return items


def _observation_blocker(
    blocker_id: str,
    domain: str,
    code: str,
    recoverability: str,
    evidence_ids: list[str],
    details: str,
) -> dict[str, Any]:
    return {
        "blocker_id": blocker_id,
        "domain": domain,
        "code": code,
        "phase": "finalization",
        "recoverability": recoverability,
        "evidence_ids": sorted(set(evidence_ids)),
        "details": details,
    }


def append_runtime_observation_action_board(
    board: str, summary: dict[str, Any]
) -> str:
    """Place unresolved network work beside, but outside, FILE/FIX authority."""

    items = summary["unresolved_action_items"]
    if not items:
        return board
    lines = [
        board,
        "",
        "## Network action items — not yet FILE/FIX eligible",
        "",
        "These named runtime anomalies require the stated action before ticket selection.",
        "",
        "| ID | Finding | Classification | Severity | Impact | Evidence | Screenshot | Ticket readiness | Fix readiness | Recommended action |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in items:
        state = item["reproduction_state"]
        reproduction = (
            f"{state['action']} in {state['state']}; {state['method']} "
            f"{state['route']} => {state['status_code'] or state['result_class']}; "
            f"recovered={str(item['recovered']).lower()}"
        )
        values = (
            item["action_id"],
            item["candidate_title"],
            item["classification"],
            item["severity"],
            f"{item['impact']} Reproduction state: {reproduction}",
            ", ".join(f"network:{value}" for value in item["evidence_ids"]),
            item["screenshot"],
            item["ticket_readiness"],
            item["fix_readiness"],
            f"{item['recommended_action']}: {item['next_action']}",
        )
        lines.append(
            "| "
            + " | ".join(
                str(value).replace("|", "\\|").replace("\n", "<br>")
                for value in values
            )
            + " |"
        )
    return "\n".join(lines)


def _validate_defect_finding_binding(
    decision: dict[str, Any],
    occurrence: dict[str, Any],
    finding: dict[str, Any],
) -> None:
    """Require occurrence evidence plus exact finding identity/reproduction proof."""

    binding = decision["finding_binding"]
    if binding["finding_identity_digest"] != document_digest(finding["identity"]):
        fail(
            "validated runtime observation is bound to a different finding identity",
            "observation-triage:$.decisions",
        )
    if binding["finding_reproduction_digest"] != document_digest(
        finding["primary_reproduction"]
    ):
        fail(
            "validated runtime observation is bound to different reproduction steps",
            "observation-triage:$.decisions",
        )
    occurrence_evidence = set(occurrence["evidence_ids"])
    finding_evidence = {
        item["evidence_id"]: item for item in finding["evidence"]
    }
    if not occurrence_evidence.issubset(finding_evidence):
        fail(
            "validated runtime observation evidence is absent from the target finding",
            "observation-triage:$.decisions",
        )
    if not any(
        finding_evidence[evidence_id]["kind"] == "network"
        for evidence_id in occurrence_evidence
    ):
        fail(
            "validated runtime observation requires shared network evidence in the target finding",
            "observation-triage:$.decisions",
        )


def summarize_runtime_observations(
    run_id: str,
    ledger: dict[str, Any],
    observation_log: dict[str, Any] | None,
    observation_triage: dict[str, Any] | None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Validate anomaly disposition and return report rows plus blockers."""

    if observation_log is None:
        if observation_triage is not None:
            fail(
                "observation triage requires its exact runtime observation log",
                "observation-triage:$",
            )
        return {
            "status": "not-recorded",
            "total": 0,
            "counts": {},
            "decisions": [],
            "unresolved_action_items": [],
            "next_actions": [],
        }, []
    log = validate_observation_log(observation_log, run_id, "runtime-observations:$")
    if not log["occurrences"] and observation_triage is None:
        return {
            "status": "complete",
            "total": 0,
            "counts": {},
            "decisions": [],
            "unresolved_action_items": [],
            "next_actions": [],
        }, []
    if observation_triage is None:
        evidence_ids = sorted(
            {
                evidence_id
                for occurrence in log["occurrences"]
                for evidence_id in occurrence["evidence_ids"]
            }
        )
        unresolved = _untriaged_action_items(log)
        return {
            "status": "unreconciled",
            "total": len(log["occurrences"]),
            "counts": {},
            "decisions": [],
            "unresolved_action_items": unresolved,
            "next_actions": [item["next_action"] for item in unresolved],
        }, [
            _observation_blocker(
                "runtime-observations-unreconciled",
                "qa-orchestration",
                "network-observation-triage-missing",
                "terminal",
                evidence_ids,
                "One or more runtime network anomalies lack terminal Lead triage.",
            )
        ]
    triage = validate_observation_triage(
        observation_triage, log, "observation-triage:$"
    )
    finding_map = {item["finding_key"]: item for item in ledger["findings"]}
    occurrence_map = {
        item["occurrence_id"]: item for item in log["occurrences"]
    }
    for decision in triage["decisions"]:
        if decision["disposition"] != "validated-defect":
            continue
        finding = finding_map.get(decision["finding_key"])
        if finding is None:
            fail(
                "validated runtime observation is absent from the canonical finding ledger",
                "observation-triage:$.decisions",
            )
        _validate_defect_finding_binding(
            decision,
            occurrence_map[decision["occurrence_id"]],
            finding,
        )
    report_decisions = []
    unresolved = []
    for decision in triage["decisions"]:
        occurrence = occurrence_map[decision["occurrence_id"]]
        row = {
            **decision,
            "reproduction_state": _reproduction_state(occurrence),
            "impact": occurrence["ui_impact"],
            "user_visible": occurrence["user_visible"],
            "unexpected": occurrence["unexpected"],
            "recovered": occurrence["recovered"],
            "occurrence_evidence_ids": occurrence["evidence_ids"],
        }
        report_decisions.append(row)
        if decision["disposition"] in {
            "needs-focused-reproduction",
            "needs-product-decision",
        }:
            unresolved.append(
                _action_item(
                    len(unresolved) + 1,
                    occurrence,
                    disposition=decision["disposition"],
                    candidate_title=decision["candidate_title"],
                    next_action=decision["next_action"],
                )
            )
    blockers = []
    for disposition, domain, code, recoverability, details in (
        (
            "needs-focused-reproduction",
            "qa-orchestration",
            "network-observation-reproduction-pending",
            "terminal",
            "One or more named network anomalies still require focused reproduction.",
        ),
        (
            "needs-product-decision",
            "product-decision",
            "network-observation-product-decision-pending",
            "await-user",
            "One or more named network anomalies require a product decision.",
        ),
    ):
        matching = [item for item in unresolved if item["classification"] == disposition]
        if matching:
            blockers.append(
                _observation_blocker(
                    code,
                    domain,
                    code,
                    recoverability,
                    [value for item in matching for value in item["evidence_ids"]],
                    details,
                )
            )
    return {
        "status": "action-required" if unresolved else "complete",
        "total": len(log["occurrences"]),
        "counts": triage["counts"],
        "decisions": report_decisions,
        "unresolved_action_items": unresolved,
        "next_actions": [item["next_action"] for item in unresolved],
    }, blockers
