"""Shared remediation decision and retry-lifecycle primitives."""
from __future__ import annotations

from typing import Any, Iterable, Mapping

from ..core import EXIT_MERGE_CONFLICT, HarnessError, digest, fail

TERMINAL_DECISION_OPTIONS = frozenset(
    {
        "abandon-patch",
        "hold",
        "keep-draft",
        "keep-private-hold",
        "keep-ticket-only",
        "stop-remediation",
        "suppress-finding",
    }
)

__all__ = [
    "TERMINAL_DECISION_OPTIONS",
    "latest_fix_handoffs",
    "remediation_decision",
    "terminal_decision_cluster_ids",
    "validate_retry_lifecycle",
]


def terminal_decision_cluster_ids(
    remediation_plan: Mapping[str, Any],
    decision_queue: Mapping[str, Any],
    answers: Mapping[str, Mapping[str, Any]],
) -> set[str]:
    """Return clusters closed by an explicitly selected terminal decision."""

    finding_keys = {
        decision["finding_key"]
        for decision in decision_queue["decisions"]
        if (answers.get(decision["decision_id"]) or {}).get("selected_option")
        in TERMINAL_DECISION_OPTIONS
    }
    return {
        cluster["cluster_id"]
        for cluster in remediation_plan["clusters"]
        if finding_keys.intersection(cluster["finding_keys"])
    }


def remediation_decision(blocker: str, finding: dict[str, Any], tracking: str) -> dict[str, Any]:
    option_map = {
        "ambiguous-expected-behavior": [
            ("keep-ticket-only", "Keep ticket only", "Preserve the ticket and skip automatic code changes."),
            ("confirm-expectation", "Confirm expectation", "Supply an authoritative expected behavior and resume remediation."),
            ("suppress-finding", "Suppress finding", "Record that this should not proceed as a defect."),
        ],
        "sensitive-finding": [
            ("keep-private-hold", "Keep privately held", "Do not publish or automatically fix the sensitive finding."),
            ("select-private-route", "Select private route", "Use an explicitly approved private tracker and resume review."),
            ("stop-remediation", "Stop remediation", "Stop the remediation stage for this run."),
        ],
        "ticket-not-verified": [
            ("resolve-ticket", "Resolve ticket first", "Repair or verify ticket publication before code work starts."),
            ("keep-ticket-only", "Keep ticket only", "End automatic remediation for this finding."),
        ],
        "architectural-risk": [
            ("keep-ticket-only", "Keep ticket only", "Leave the broader architectural work for planned engineering review."),
            ("authorize-expanded-scope", "Authorize expanded scope", "Explicitly approve the broader remediation boundary."),
            ("hold", "Keep on hold", "Retain the finding without changing its current state."),
        ],
        "destructive-change": [
            ("keep-ticket-only", "Keep ticket only", "Do not automate the destructive or irreversible change."),
            ("authorize-expanded-scope", "Authorize expanded scope", "Explicitly authorize the consequential change boundary."),
            ("stop-remediation", "Stop remediation", "Stop remediation for the affected cluster."),
        ],
        "source-repository-unresolved": [
            ("choose-discovered-repository", "Choose repository", "Select one of the repositories discovered from the workspace."),
            ("keep-ticket-only", "Keep ticket only", "Skip code changes until a repository is resolved."),
        ],
        "commit-policy-blocked": [
            ("keep-draft", "Keep PR draft", "Preserve the change without claiming commit-policy compliance."),
            ("run-repository-validator", "Run repository validator", "Use the repository-defined validator after its dependency is available."),
            ("keep-ticket-only", "Keep ticket only", "Abandon the automatic patch while retaining the ticket."),
        ],
        "pr-template-ambiguous": [
            ("choose-template", "Choose template", "Select one of the repository templates discovered for this change."),
            ("use-built-in-template", "Use QA template", "Use the deterministic qa-fix-pr/v1 template."),
            ("keep-ticket-only", "Keep ticket only", "Skip pull-request delivery."),
        ],
        "verification-target-unavailable": [
            ("keep-draft", "Keep PR draft", "Retain the draft until a browser target becomes available."),
            ("choose-trusted-command", "Choose local command", "Select a trusted repository-defined local startup command."),
            ("keep-ticket-only", "Keep ticket only", "Abandon the automatic patch while retaining the ticket."),
        ],
        "fix-attempts-exhausted": [
            ("keep-draft", "Keep PR draft", "Preserve the failed verification evidence on the draft PR."),
            ("authorize-another-attempt", "Try another fix", "Explicitly authorize one additional fix attempt."),
            ("abandon-patch", "Abandon patch", "Keep the ticket and stop work on the current patch."),
        ],
        "capture-failed": [
            ("retry-capture", "Retry capture", "Retry the Playwright capture or local integrity-verification stage."),
            ("keep-blocked", "Keep blocked", "Keep the finding unfiled until qualifying screenshot evidence is available."),
        ],
        "attachment-verification-failed": [
            ("retry-attachment", "Retry attachment", "Retry the provider upload and remote digest-verification stage."),
            ("keep-blocked", "Keep blocked", "Keep the finding unfinalized without creating a replacement ticket."),
        ],
    }
    options = option_map[blocker]
    decision_id = digest(
        "decision",
        {"finding_key": finding["finding_key"], "tracking_key": tracking, "blocker": blocker},
    )
    evidence = [
        {
            "evidence_id": item["evidence_id"],
            "kind": item["kind"],
            "summary": item.get("summary") or item.get("path") or "Recorded in the QA run.",
        }
        for item in finding.get("evidence", [])
    ]
    return {
        "decision_id": decision_id,
        "finding_key": finding["finding_key"],
        "tracking_key": tracking,
        "blocker": blocker,
        "immediate": blocker == "sensitive-finding",
        "evidence": evidence,
        "rationale": f"Automatic remediation is paused by {blocker} for this finding.",
        "question": f"How should QA Team continue with {finding['title']}?",
        "recommended_option": options[0][0],
        "options": [
            {"option_id": option_id, "label": label, "description": description}
            for option_id, label, description in options
        ],
    }


def latest_fix_handoffs(
    fix_handoffs: list[tuple[str, dict[str, Any]]],
) -> dict[str, dict[str, Any]]:
    grouped: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for filename, handoff in fix_handoffs:
        grouped.setdefault(handoff["cluster_id"], []).append((filename, handoff))
    latest: dict[str, dict[str, Any]] = {}
    for cluster_id, attempts in grouped.items():
        attempts.sort(key=lambda item: (item[1]["attempt"], item[0]))
        numbers = [item[1]["attempt"] for item in attempts]
        if numbers != list(range(1, len(numbers) + 1)):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "FIX_ATTEMPT_SEQUENCE_INVALID",
                f"fix attempts for {cluster_id} must be unique and contiguous from 1",
            )
        latest[cluster_id] = attempts[-1][1]
    return latest


def validate_retry_lifecycle(
    remediation_plan: dict[str, Any],
    fix_handoffs: list[tuple[str, dict[str, Any]]],
    retest_handoffs: Iterable[dict[str, Any]] = (),
    path: str = "$",
) -> None:
    """Require one contiguous initial fix plus, only after failure, one retry."""

    latest_fix_handoffs(fix_handoffs)
    fixes = {(item["cluster_id"], item["attempt"]): item for _, item in fix_handoffs}
    if len(fixes) != len(fix_handoffs):
        raise HarnessError(EXIT_MERGE_CONFLICT, "FIX_ATTEMPT_SEQUENCE_INVALID", "fix attempts must be unique")
    retests: dict[tuple[str, int], dict[str, Any]] = {}
    for item in retest_handoffs:
        key = (item["cluster_id"], item["attempt"])
        if key in retests:
            raise HarnessError(EXIT_MERGE_CONFLICT, "DUPLICATE_RETEST_HANDOFF", f"duplicate retest for {key[0]} attempt {key[1]}")
        retests[key] = item
        if key not in fixes or fixes[key]["status"] != "fixed":
            fail("retest requires a fixed handoff from the same attempt", path, details={"cluster_id": key[0], "attempt": key[1]})
    maximums = {item["cluster_id"]: item["max_fix_attempts"] for item in remediation_plan["clusters"]}
    for (cluster_id, attempt), item in sorted(fixes.items()):
        if attempt > maximums[cluster_id]:
            fail("fix attempt exceeds the authorized maximum", path)
        if attempt == 1:
            continue
        prior = fixes[(cluster_id, attempt - 1)]
        prior_retest = retests.get((cluster_id, attempt - 1))
        if prior["status"] != "failed" and not (
            prior["status"] == "fixed" and prior_retest and prior_retest["status"] == "fail"
        ):
            fail("retry requires the prior fix or same-attempt independent retest to fail", path, details={"cluster_id": cluster_id, "attempt": attempt})
    for (cluster_id, attempt), retest in retests.items():
        if retest["status"] == "pass" and any(key[0] == cluster_id and key[1] > attempt for key in fixes):
            fail("fix attempts cannot continue after a passing retest", path, details={"cluster_id": cluster_id, "attempt": attempt})
