"""Derive safe, content-bound candidates from one completed canonical run."""
from __future__ import annotations

import copy
from datetime import datetime, timedelta
from itertools import combinations
from typing import Any, Mapping, Sequence

from urllib.parse import urlsplit

from ..archive import HISTORICAL_SCHEMA_VERSION
from ..core import (
    FINAL_COVERAGE_VALUES,
    canonical_json,
    canonical_text,
    digest,
    document_digest,
    expect_object,
    fail,
    has_secret,
    seal_artifact,
)
from .artifacts import validate_console_observations, validate_memory_artifact
from .constants import (
    DEFAULT_RETENTION_DAYS,
    MEMORY_SCHEMA_VERSION,
)
from .promotion_policy import (
    promotion_basis_requires_review,
    workflow_promotion_basis,
)
from .records import record_selectors
from .security import (
    reject_forbidden_memory_data,
    timestamp_value,
    validate_memory_namespace,
    validate_timestamp,
)


def _all_execution_times(ledger: Mapping[str, Any] | None, observations: Sequence[Mapping[str, Any]]) -> list[str]:
    values = [
        execution.get("observed_at")
        for row in (ledger or {}).get("coverage", [])
        for execution in row.get("executions", [])
        if execution.get("observed_at")
    ]
    values.extend(item.get("observed_at") for artifact in observations for item in artifact.get("observations", []) if item.get("observed_at"))
    return list(values)


def _validate_console_authority(
    artifacts: Sequence[dict[str, Any]], ledger: Mapping[str, Any] | None,
    namespace: Mapping[str, Any], handoffs: Sequence[Any],
) -> None:
    if artifacts and ledger is None:
        fail("console observations require canonical ledger authority", "observations:$")
    attempts = {
        execution["attempt_id"]: execution
        for row in (ledger or {}).get("coverage", [])
        for execution in row.get("executions", [])
    }
    handoff_values = [
        value[1]
        if isinstance(value, (list, tuple)) and len(value) == 2
        else value
        for value in handoffs
    ]
    handoff_digests = {document_digest(value) for value in handoff_values}
    handoff_by_attempt = {
        execution["attempt_id"]: document_digest(value)
        for value in handoff_values
        if isinstance(value, Mapping)
        for execution in value.get("executions", [])
    }
    for artifact_index, artifact in enumerate(artifacts):
        artifact_path = f"observations[{artifact_index}]"
        if canonical_json(artifact["namespace"]) != canonical_json(namespace):
            fail("console observation namespace mismatch", f"{artifact_path}.namespace")
        handoff_digest = artifact["source_artifact_digests"].get("handoff")
        if handoff_digest is not None and handoff_digest not in handoff_digests:
            fail(
                "console observation handoff digest is absent from run authority",
                f"{artifact_path}.source_artifact_digests.handoff",
            )
        for index, item in enumerate(artifact["observations"]):
            item_path = f"{artifact_path}.observations[{index}]"
            execution = attempts.get(item["attempt_id"])
            if execution is None or execution["case_id"] != item["case_id"]:
                fail(
                    "console observation attempt is absent from canonical ledger",
                    f"{item_path}.attempt_id",
                )
            if (
                handoff_digest is not None
                and handoff_by_attempt.get(item["attempt_id"]) != handoff_digest
            ):
                fail(
                    "console observation handoff does not own its attempt",
                    f"{artifact_path}.source_artifact_digests.handoff",
                )
            variant_mismatch = (
                execution["browser_profile"] != item["browser_profile"]
                or execution["persona"] != item["persona"]
            )
            if variant_mismatch:
                fail("console observation attempt variant mismatch", item_path)
            evidence = {
                evidence["evidence_id"]: evidence
                for evidence in execution.get("evidence", [])
            }
            if set(item["evidence_ids"]) - set(evidence):
                fail(
                    "console observation evidence is absent from its ledger attempt",
                    f"{item_path}.evidence_ids",
                )
            if item["observed_at"] != execution["observed_at"]:
                fail("console timestamp must equal its ledger attempt timestamp", f"{item_path}.observed_at")
            if any(
                evidence[evidence_id].get("kind") != "console"
                or evidence[evidence_id].get("redaction_status") != "reviewed-safe"
                for evidence_id in item["evidence_ids"]
            ):
                fail(
                    "console observations require reviewed-safe console evidence",
                    f"{item_path}.evidence_ids",
                )


def _expiry(observed_at: str, kind: str) -> str:
    parsed = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
    return (parsed + timedelta(days=DEFAULT_RETENTION_DAYS[kind])).isoformat().replace("+00:00", "Z")


def _latest_relevant_time(rows: Sequence[Mapping[str, Any]], case_ids: set[str]) -> str:
    values = [
        execution["observed_at"]
        for row in rows
        if row["case"]["case_id"] in case_ids
        for execution in row.get("executions", [])
    ]
    if not values:
        fail("memory candidate has no relevant execution timestamp", "ledger:$.coverage")
    return max(values, key=timestamp_value)


def _reject_future_times(values: Sequence[str], evaluated_at: str) -> None:
    ceiling = timestamp_value(evaluated_at) + 300
    if any(timestamp_value(value) > ceiling for value in values):
        fail("memory source timestamp is materially in the future", "ledger:$.coverage")


def _make_candidate(
    *, run_id: str, kind: str, subject_key: str, payload: dict[str, Any], selectors: dict[str, list[str]],
    observed_at: str, authority: dict[str, str], evidence_ids: list[str], confidence: str,
    status: str, eligible: bool, promotion_basis: str, reason: str,
) -> dict[str, Any]:
    memory_id = digest("qam", {"memory_kind": kind, "subject_key": subject_key})
    observation = seal_artifact({
        "observation_id": digest("qao", {"memory_id": memory_id, "run_id": run_id, "payload": payload}),
        "run_id": run_id, "observed_at": observed_at, "authority_digests": authority,
        "evidence_ids": sorted(set(evidence_ids)), "payload": payload,
        "payload_digest": document_digest(payload),
    })
    record = seal_artifact({
        "memory_id": memory_id, "memory_kind": kind, "subject_key": subject_key,
        "status": status, "confidence": confidence, "selectors": selectors,
        "first_observed_at": observed_at, "last_observed_at": observed_at,
        "expires_at": _expiry(observed_at, kind), "observations": [observation],
    })
    candidate = seal_artifact({
        "candidate_id": digest("qamc", {"memory_id": memory_id, "observation_id": observation["observation_id"]}),
        "memory_id": memory_id, "memory_kind": kind, "reason": reason,
        "promotion_eligible": eligible,
        "promotion_policy": "guarded-hybrid",
        "promotion_basis": promotion_basis,
        "review_required": promotion_basis_requires_review(promotion_basis),
        "record": record,
    })
    validate_memory_artifact(seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-candidates", "run_id": run_id,
        "namespace": {"namespace_id": "validation-only", "application": "validation-only", "environment_class": "test", "tenant": None},
        "evaluated_at": observed_at,
        "plan_digest": authority["plan"], "source_digest": document_digest(authority),
        "authority_digests": authority, "candidates": [candidate],
    }), "memory-candidates")
    return candidate


def _workflow_candidates(
    plan: dict[str, Any], ledger: Mapping[str, Any], authority: dict[str, str],
) -> list[dict[str, Any]]:
    output = []
    for workflow in plan.get("workflows", []):
        workflow_id = workflow["workflow_id"]
        cases = [case for case in plan.get("coverage", []) if case["workflow_id"] == workflow_id]
        promotion_basis = workflow_promotion_basis(
            plan, workflow, browser_observed=False
        )
        source_backed = promotion_basis == "source-backed-workflow"
        observed_at = _latest_relevant_time(
            ledger.get("coverage", []), {case["case_id"] for case in cases}
        )
        selectors = record_selectors(
            "workflow", workflow_ids=[workflow_id], case_ids=[case["case_id"] for case in cases],
            scope_ids=[case["scope_id"] for case in cases], module_ids=[case["module_id"] for case in cases if case.get("module_id")],
            browser_profiles=[case["variants"]["browser_profile"] for case in cases], personas=[case["variants"]["persona"] for case in cases],
        )
        output.append(_make_candidate(
            run_id=plan["run_id"], kind="workflow", subject_key=workflow_id,
            payload={"workflow": workflow}, selectors=selectors, observed_at=observed_at,
            authority=authority, evidence_ids=[], confidence="medium",
            status="active" if source_backed else "candidate", eligible=True,
            promotion_basis=promotion_basis,
            reason=(
                "workflow structure is bound to sealed intake sources"
                if source_backed
                else "workflow source authority is incomplete or unbound"
            ),
        ))
    return output


def _fits_observed_memory(plan, reachability):
    """Do not change v3 storage rules or strip values from proof."""
    from .effects import _assignment_for_case, _execution_queue

    actions = {}
    for checkpoint in reachability:
        for row in checkpoint["action_results"]:
            observed = row["observed"]
            if (observed["predicate"] == "text-equals" and "present" not in observed
                    and not observed["value"].strip()):
                return False
            if observed["predicate"] != "url-equals":
                continue
            value = observed["value"]
            if not value.lower().startswith(("http://", "https://")) or not ("?" in value or "#" in value):
                continue
            # Navigation and click may also project url-equals. Identify the
            # actual assertion from the same queue that produced its ID.
            case_id = checkpoint["case_id"]
            if case_id not in actions:
                queue = _execution_queue(plan, _assignment_for_case(plan, case_id), case_id)
                actions[case_id] = {
                    a["action_id"] for a in (queue or {}).get("actions", [])
                    if a["action"] == "assert-url" and a["case_id"] == case_id
                }
            if row["action_id"] not in actions[case_id]:
                continue
            try:
                url = urlsplit(value)
            except ValueError:
                fail("invalid absolute URL observation", "observed.value")
            # Credential-bearing observations still go through the memory safety check.
            if url.hostname and url.username is None and (url.query or url.fragment):
                return False
    return True


def _observed_groups(plan, ledger):
    for workflow in plan.get("workflows", []):
        workflow_id = workflow["workflow_id"]
        workflow_cases = [
            case for case in plan.get("coverage", [])
            if case["workflow_id"] == workflow_id
        ]
        variant_groups: dict[str, list[dict[str, Any]]] = {}
        for case in workflow_cases:
            variant_groups.setdefault(canonical_json(case["variants"]), []).append(case)
        for variant_key, group in sorted(variant_groups.items()):
            cases = {case["case_id"]: case for case in group}
            reachability = _checkpoint_reachability(ledger, cases)
            if not reachability:
                continue
            if HISTORICAL_SCHEMA_VERSION is None and not _fits_observed_memory(plan, reachability):
                continue
            yield workflow, variant_key, group, cases, reachability


def _observed_workflow_candidates(
    plan: dict[str, Any], ledger: Mapping[str, Any], _observed_at: str,
    authority: dict[str, str],
) -> list[dict[str, Any]]:
    output = []
    for workflow, variant_key, group, cases, reachability in _observed_groups(plan, ledger):
        workflow_id = workflow["workflow_id"]
        observed_at = _latest_relevant_time(
            ledger.get("coverage", []), set(cases)
        )
        output.append(_make_candidate(
            run_id=plan["run_id"], kind="workflow",
            subject_key=digest(
                "qavariant",
                {
                    "workflow_id": workflow_id,
                    "variants": variant_key,
                    "source": "browser-observation",
                },
            ),
            payload={
                "workflow": workflow,
                "checkpoint_reachability": reachability,
                "case_variants": [
                    {
                        "case_id": case["case_id"],
                        "variants": case["variants"],
                    }
                    for case in sorted(group, key=lambda item: item["case_id"])
                ],
            },
            selectors=record_selectors(
                "workflow", workflow_ids=[workflow_id], case_ids=list(cases),
                scope_ids=[case["scope_id"] for case in group],
                module_ids=[
                    case["module_id"] for case in group if case.get("module_id")
                ],
                browser_profiles=[
                    case["variants"]["browser_profile"] for case in group
                ],
                personas=[case["variants"]["persona"] for case in group],
                checkpoint_ids=[
                    item["checkpoint_id"] for item in reachability
                ],
                action_ids=[
                    item["workflow_step_id"] for item in reachability
                ],
            ),
            observed_at=observed_at, authority=authority,
            evidence_ids=[
                evidence
                for item in reachability
                for evidence in item["evidence_ids"]
            ],
            confidence="medium", status="candidate", eligible=True,
            promotion_basis="browser-observed-workflow",
            reason=(
                "browser-observed checkpoint reachability requires explicit review"
            ),
        ))
    return output


def _checkpoint_reachability(
    ledger: Mapping[str, Any], cases: Mapping[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    reachability = []
    for row in ledger.get("coverage", []):
        case = cases.get(row["case"]["case_id"])
        if case is None:
            continue
        checkpoints = {
            item["checkpoint_id"]: item for item in case["checkpoints"]
        }
        for execution in row.get("executions", []):
            for result in execution.get("checkpoint_results", []):
                checkpoint = checkpoints[result["checkpoint_id"]]
                reachability.append({
                    "case_id": case["case_id"],
                    "attempt_id": execution["attempt_id"],
                    "checkpoint_id": result["checkpoint_id"],
                    "workflow_step_id": checkpoint["workflow_step_id"],
                    "status": result["status"],
                    "action_results": copy.deepcopy(result["action_results"]),
                    "evidence_ids": sorted(result["evidence_ids"]),
                    "source": {
                        "kind": "browser-observation",
                        "reference": execution["attempt_id"],
                    },
                })
    return sorted(
        reachability,
        key=lambda item: (
            item["case_id"], item["attempt_id"], item["checkpoint_id"]
        ),
    )


def has_browser_observed_workflow_candidate(
    plan: Mapping[str, Any], ledger: Mapping[str, Any]
) -> bool:
    """Use the candidate reducer's exact reachability predicate."""

    if HISTORICAL_SCHEMA_VERSION is None:
        return next(_observed_groups(plan, ledger), None) is not None
    # The frozen v16 summary used aggregate reachability before projection.
    cases = {
        case["case_id"]: case
        for case in plan.get("coverage", [])
        if case.get("workflow_id")
    }
    return bool(_checkpoint_reachability(ledger, cases))


def _finding_candidates(plan: dict[str, Any], ledger: Mapping[str, Any], observed_at: str, authority: dict[str, str]) -> list[dict[str, Any]]:
    output = []
    cases = {case["case_id"]: case for case in plan.get("coverage", [])}
    for finding in ledger.get("findings", []):
        triage = finding.get("triage") or {}
        eligible = _finding_is_promotable(finding)
        identity = finding["identity"]
        payload = {
            "finding_key": finding["finding_key"], "identity": identity,
            "title": canonical_text(finding["title"])[:240],
            "triage": {
                "disposition": triage.get("disposition", "insufficient-evidence"),
                "severity": triage.get("severity", finding.get("severity_proposals", ["low"])[0]),
                "expected_behavior_confirmed": bool(triage.get("expected_behavior_confirmed")),
                "lead_reviewed": bool(triage.get("lead_reviewed")),
            },
            "occurrence": {key: finding["occurrence"][key] for key in ("attempts", "observed", "rate")},
            "case_ids": sorted(finding["case_ids"]),
        }
        selected_cases = [cases[case_id] for case_id in finding["case_ids"] if case_id in cases]
        finding_time = _latest_relevant_time(
            ledger.get("coverage", []), set(finding["case_ids"])
        )
        output.append(_make_candidate(
            run_id=plan["run_id"], kind="finding-history", subject_key=finding["finding_key"], payload=payload,
            selectors=record_selectors("finding-history", finding_keys=[finding["finding_key"]], case_ids=finding["case_ids"],
                scope_ids=[case["scope_id"] for case in selected_cases], module_ids=[identity["module_id"]], workflow_ids=[identity["workflow_id"]], route_patterns=[identity["route_pattern"]]),
            observed_at=finding_time, authority=authority,
            evidence_ids=[item["evidence_id"] for item in finding.get("evidence", []) if item.get("evidence_id")],
            confidence=finding.get("confidence", "medium"), status="active" if eligible else "quarantined",
            eligible=eligible, promotion_basis="source-backed-fact", reason="Lead-reviewed validated defect history" if eligible else "finding did not pass finality and sensitivity gates",
        ))
    return output


def _flake_candidates(plan: dict[str, Any], ledger: Mapping[str, Any], observed_at: str, authority: dict[str, str]) -> list[dict[str, Any]]:
    output = []
    for row in ledger.get("coverage", []):
        executions = row.get("executions", [])
        if not executions:
            continue
        counts = {status: 0 for status in FINAL_COVERAGE_VALUES}
        for execution in executions:
            status = execution.get("status")
            if status in counts:
                counts[status] += 1
        case = row["case"]
        case_time = max(
            (execution["observed_at"] for execution in executions), key=timestamp_value
        )
        payload = {
            "case_id": case["case_id"], "outcome_counts": counts, "attempts": len(executions),
            "observed_failures": counts["fail"], "checkpoint_gaps": sorted(row.get("checkpoint_gaps", [])),
            "run_ids": [plan["run_id"]],
            "case_variants": [
                {"case_id": case["case_id"], "variants": case["variants"]}
            ],
        }
        output.append(_make_candidate(
            run_id=plan["run_id"], kind="flaky-path",
            subject_key=digest(
                "qavariant", {"case_id": case["case_id"], "variants": case["variants"]}
            ), payload=payload,
            selectors=record_selectors("flaky-path", case_ids=[case["case_id"]], scope_ids=[case["scope_id"]],
                module_ids=[case["module_id"]] if case.get("module_id") else [], workflow_ids=[case["workflow_id"]],
                browser_profiles=[case["variants"]["browser_profile"]], personas=[case["variants"]["persona"]]),
            observed_at=case_time, authority=authority, evidence_ids=[], confidence="medium",
            status="candidate", eligible=True, promotion_basis="safe-aggregate", reason="finalized per-case outcome aggregate",
        ))
    return output


def _edge_candidates(plan: dict[str, Any], ledger: Mapping[str, Any], observed_at: str, authority: dict[str, str]) -> list[dict[str, Any]]:
    cases = {case["case_id"]: case for case in plan.get("coverage", [])}
    grouped: dict[tuple[str, str], list[Mapping[str, Any]]] = {}
    for finding in ledger.get("findings", []):
        if not _finding_is_promotable(finding):
            continue
        for left, right in combinations(sorted(set(finding.get("case_ids", []))), 2):
            grouped.setdefault((left, right), []).append(finding)
    output = []
    for (left, right), findings in sorted(grouped.items()):
        case_variants = [
            {"case_id": case_id, "variants": cases[case_id]["variants"]}
            for case_id in (left, right)
        ]
        finding_keys = sorted({finding["finding_key"] for finding in findings})
        payload = {
            "left_case_id": left, "right_case_id": right,
            "basis": "shared-root-cause", "finding_keys": finding_keys,
            "support_count": len(finding_keys),
            "joint_failure_run_ids": [plan["run_id"]],
            "case_variants": case_variants,
        }
        output.append(_make_candidate(
            run_id=plan["run_id"], kind="regression-edge",
            subject_key=digest(
                "qaedge", {"basis": "shared-root-cause", "cases": case_variants}
            ),
            payload=payload,
            selectors=record_selectors(
                "regression-edge", case_ids=[left, right],
                finding_keys=finding_keys,
            ),
            observed_at=_latest_relevant_time(
                ledger.get("coverage", []), {left, right}
            ),
            authority=authority,
            evidence_ids=sorted({
                item["evidence_id"]
                for finding in findings
                for item in finding.get("evidence", [])
                if item.get("evidence_id")
            }),
            confidence="high", status="active", eligible=True, promotion_basis="safe-aggregate",
            reason="two cases share Lead-validated root-cause evidence",
        ))
    return output


def _finding_is_promotable(finding: Mapping[str, Any]) -> bool:
    triage = finding.get("triage") or {}
    sensitivity = finding.get("sensitivity") or {}
    return (
        triage.get("disposition") == "validated"
        and triage.get("lead_reviewed") is True
        and triage.get("expected_behavior_confirmed") is True
        and sensitivity.get("redaction_reviewed") is True
        and sensitivity.get("public_safe") is True
        and not sensitivity.get("secret_pattern_detected", False)
    )


def _statistical_edge_candidates(
    plan: dict[str, Any], ledger: Mapping[str, Any], observed_at: str,
    authority: dict[str, str],
) -> list[dict[str, Any]]:
    failing = sorted(
        row["case"]["case_id"] for row in ledger.get("coverage", [])
        if row.get("disposition") == "fail"
    )
    output = []
    cases = {case["case_id"]: case for case in plan.get("coverage", [])}
    for left, right in combinations(failing, 2):
        edge_time = _latest_relevant_time(ledger.get("coverage", []), {left, right})
        payload = {
            "left_case_id": left, "right_case_id": right, "basis": "statistical",
            "finding_keys": [], "support_count": 1,
            "joint_failure_run_ids": [plan["run_id"]],
            "case_variants": [
                {"case_id": case_id, "variants": cases[case_id]["variants"]}
                for case_id in (left, right)
            ],
        }
        output.append(_make_candidate(
            run_id=plan["run_id"], kind="regression-edge",
            subject_key=digest(
                "qaedge", {"basis": "statistical", "cases": payload["case_variants"]}
            ), payload=payload,
            selectors=record_selectors("regression-edge", case_ids=[left, right]),
            observed_at=edge_time, authority=authority, evidence_ids=[],
            confidence="medium", status="candidate", eligible=True, promotion_basis="safe-aggregate",
            reason="joint failure metric; activation requires three distinct finalized runs",
        ))
    return output


def _console_candidates(
    plan: dict[str, Any], ledger: Mapping[str, Any] | None,
    observations: Sequence[Mapping[str, Any]], authority: dict[str, str],
) -> list[dict[str, Any]]:
    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for artifact in observations:
        for item in artifact.get("observations", []):
            if item["classification"] == "expected-noise" and item["correlation"] == "none":
                context_key = (
                    item["signature"], item["case_id"], item["route_pattern"],
                    item["state_id"], item["action_id"], item["checkpoint_id"],
                    item["browser_profile"], item["persona"],
                )
                grouped.setdefault(context_key, []).append(item)
    dispositions = {
        row["case"]["case_id"]: row["disposition"]
        for row in (ledger or {}).get("coverage", [])
    }
    output = []
    for context_key, group in sorted(grouped.items()):
        signature = context_key[0]
        latest = max(group, key=lambda item: timestamp_value(item["observed_at"]))
        clean = all(dispositions.get(item["case_id"]) == "pass" for item in group)
        payload = {
            "signature": signature, "level": latest["level"], "message_template": latest["message_template"],
            "message_digest": latest["message_digest"], "source": latest["source"], "top_frame": latest["top_frame"],
            "route_pattern": latest["route_pattern"], "state_id": latest["state_id"],
            "max_occurrences": max(item["occurrence_count"] for item in group),
            "case_ids": sorted({item["case_id"] for item in group}), "action_ids": sorted({item["action_id"] for item in group}),
            "checkpoint_ids": sorted({item["checkpoint_id"] for item in group}), "correlation": "none",
            "clean_run_ids": [plan["run_id"]] if clean else [], "approval": None,
        }
        output.append(_make_candidate(
            run_id=plan["run_id"], kind="known-console-noise",
            subject_key=digest("qacontext", context_key), payload=payload,
            selectors=record_selectors("known-console-noise", case_ids=payload["case_ids"], route_patterns=[payload["route_pattern"]],
                browser_profiles=sorted({item["browser_profile"] for item in group}), personas=sorted({item["persona"] for item in group}),
                state_ids=[payload["state_id"]], action_ids=payload["action_ids"], checkpoint_ids=payload["checkpoint_ids"]),
            observed_at=latest["observed_at"], authority=authority,
            evidence_ids=sorted({evidence for item in group for evidence in item["evidence_ids"]}), confidence="medium",
            status="candidate", eligible=True, promotion_basis="known-console-rule", reason="safe console-pattern metric; activation requires three clean runs and approval metadata",
        ))
    return output


def derive_memory_candidates(
    plan: Mapping[str, Any], namespace: Mapping[str, Any], ledger: Mapping[str, Any] | None = None,
    handoffs: Any = None, triage: Mapping[str, Any] | None = None, report: Mapping[str, Any] | None = None,
    observations: Sequence[Mapping[str, Any]] = (),
    *,
    evaluated_at: str | None = None,
) -> dict[str, Any]:
    """Derive deterministic, sanitized candidates from one completed run."""
    plan_value = dict(expect_object(plan, "plan:$"))
    if report is None or report.get("completion_status") != "complete" or report.get("run_id") != plan_value.get("run_id"):
        fail("memory candidates require a matching completed final report", "report:$")
    for name, value in (("plan", plan_value), ("ledger", ledger), ("handoffs", handoffs), ("triage", triage), ("report", report)):
        if value is not None and has_secret(value):
            fail(f"{name} contains secret-like data", f"{name}:$")
    checked_observations = [
        validate_console_observations(dict(value), plan=plan_value)
        for value in observations
    ]
    descriptor = validate_memory_namespace(dict(namespace), "namespace:$")
    target_environment = (
        plan_value.get("contract", {}).get("target", {})
        .get("environment_class")
    )
    if (
        target_environment is None
        or descriptor["environment_class"] != target_environment
    ):
        fail(
            "memory namespace environment_class does not match the plan target",
            "namespace:$.environment_class",
        )
    handoff_values = handoffs if isinstance(handoffs, (list, tuple)) else []
    _validate_console_authority(
        checked_observations, ledger, descriptor, handoff_values
    )
    times = _all_execution_times(ledger, checked_observations)
    if not times:
        fail("completed memory sources have no observation timestamp", "ledger:$.coverage")
    observed_at = max(times, key=timestamp_value)
    decision_time = evaluated_at or observed_at
    validate_timestamp(decision_time, "evaluated_at")
    _reject_future_times(times, decision_time)
    authority = {"plan": document_digest(plan_value)}
    for name, value in (("ledger", ledger), ("handoffs", handoffs), ("triage", triage), ("report", report)):
        if value is not None:
            authority[name] = document_digest(value)
    if checked_observations:
        authority["console_observations"] = document_digest(checked_observations)
    candidates = _workflow_candidates(plan_value, ledger or {}, authority)
    if ledger is not None:
        candidates += _observed_workflow_candidates(plan_value, ledger, observed_at, authority)
        candidates += _finding_candidates(plan_value, ledger, observed_at, authority)
        candidates += _flake_candidates(plan_value, ledger, observed_at, authority)
        candidates += _edge_candidates(plan_value, ledger, observed_at, authority)
        candidates += _statistical_edge_candidates(plan_value, ledger, observed_at, authority)
    candidates += _console_candidates(plan_value, ledger, checked_observations, authority)
    candidates.sort(key=lambda item: item["candidate_id"])
    artifact = seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-candidates", "run_id": plan_value["run_id"],
        "namespace": descriptor,
        "evaluated_at": decision_time,
        "plan_digest": authority["plan"], "source_digest": document_digest(authority),
        "authority_digests": authority, "candidates": candidates,
    })
    reject_forbidden_memory_data(artifact)
    return validate_memory_artifact(artifact, "memory-candidates", plan=plan_value)
