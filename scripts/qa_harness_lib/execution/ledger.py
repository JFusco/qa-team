"""Immutable handoff loading, canonical merge, and ledger validation."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from ..core import (
    CONFIDENCE_RANK,
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    FINAL_COVERAGE_VALUES,
    HarnessError,
    REPRODUCTION_RANK,
    SCHEMA_VERSION,
    SENSITIVITY_RANK,
    SEVERITY_RANK,
    STATUS_VALUES,
    canonical_json,
    canonical_text,
    derive_disposition,
    digest,
    document_digest,
    evidence_dimension,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    finding_key,
    has_secret,
    read_json,
    seal_artifact,
    summarize_checkpoints,
    unique_sorted,
    validate_cleanup,
    verify_artifact_seal,
)
from .capture import validate_finding_identity
from .ledger_checkpoints import validate_execution_checkpoints
from .ledger_sources import validate_ledger_sources
from .ledger_referrals import merge_referral_candidates
from .handoff import validate_handoff
from .handoff_receipts import (
    AcceptedHandoffs,
    handoff_assignment_id,
    load_handoff_validation_receipts,
    validated_handoff_tips,
)
from ..orchestration.contract import validate_orchestration_state
from ..orchestration.lineage import validate_handoff_terminal_segment
from ..planning.plan import validate_plan
from ..tickets.tracking import validate_triage

__all__ = [
    "load_handoffs",
    "load_handoff_validation_receipts",
    "merge_run",
    "validate_canonical_ledger",
    "validate_ledger",
]


def load_handoffs(
    directory: Path,
    plan: dict[str, Any],
    *,
    run_dir: Path | None = None,
) -> list[tuple[str, dict[str, Any]]]:
    if run_dir is not None:
        canonical_plan_path = run_dir / "plan.json"
        if canonical_plan_path.is_symlink():
            fail("canonical run plan must not be a symlink", str(canonical_plan_path))
        canonical_plan = validate_plan(
            read_json(canonical_plan_path), "canonical-plan:$"
        )
        if document_digest(plan) != document_digest(canonical_plan):
            fail("supplied plan does not match the canonical run plan", "plan:$")
        plan = canonical_plan
    if not directory.is_dir():
        raise HarnessError(EXIT_VALIDATION, "HANDOFF_DIRECTORY_NOT_FOUND", f"not a directory: {directory}", path=str(directory))
    paths = sorted(path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == ".json")
    if not paths:
        raise HarnessError(EXIT_VALIDATION, "NO_HANDOFFS", "handoff directory contains no JSON files", path=str(directory))
    handoffs = [
        (path.name, validate_handoff(read_json(path), plan, f"{path.name}:$"))
        for path in paths
    ]
    authority_root = run_dir or directory.parent
    orchestration_state = None
    state_path = authority_root / "orchestration" / "state.json"
    if state_path.is_file():
        orchestration_state = validate_orchestration_state(
            read_json(state_path),
            "orchestration-state:$",
            expected_plan=plan,
        )
        handoffs = [
            (
                filename,
                validate_handoff(
                    handoff,
                    plan,
                    f"{filename}:$",
                    orchestration_state=orchestration_state,
                ),
            )
            for filename, handoff in handoffs
        ]
    elif run_dir is not None:
        fail(
            "canonical handoff acceptance requires orchestration/state.json",
            str(state_path),
        )
    elif any("execution_authority" in handoff for _, handoff in handoffs):
        fail("Lead takeover handoff requires orchestration/state.json", str(state_path))
    receipts = load_handoff_validation_receipts(
        authority_root, plan, handoffs, orchestration_state
    )
    return AcceptedHandoffs(handoffs, receipts, orchestration_state)
def _merge_handoff_content(
    plan: dict[str, Any], handoffs: list[tuple[str, dict[str, Any]]]
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], dict[str, tuple[str, dict[str, Any]]]]:
    executions: dict[str, dict[str, Any]] = {}
    evidence: dict[str, dict[str, Any]] = {}
    candidates: dict[str, tuple[str, dict[str, Any]]] = {}
    coverage_owner_by_id = {case["case_id"]: case["owner"] for case in plan["coverage"]}

    for filename, handoff in handoffs:
        source = handoff["source"]
        assignment_id = handoff_assignment_id(handoff)
        for raw_execution in handoff["executions"]:
            execution = dict(raw_execution)
            execution["source_agent"] = source["agent_id"]
            execution["source_assignment_id"] = assignment_id
            execution["source_attempt_lineage_id"] = handoff["attempt_lineage_id"]
            execution["source_model"] = source["model"]
            execution["source_reasoning_effort"] = source["reasoning_effort"]
            execution["source_role"] = coverage_owner_by_id[execution["case_id"]]
            for raw_evidence in execution["evidence"]:
                evidence_item = dict(raw_evidence)
                previous_evidence = evidence.get(evidence_item["evidence_id"])
                if previous_evidence is not None and canonical_json(previous_evidence) != canonical_json(evidence_item):
                    raise HarnessError(
                        EXIT_MERGE_CONFLICT,
                        "EVIDENCE_ID_CONFLICT",
                        "the same evidence_id has different content",
                        details={"evidence_id": evidence_item["evidence_id"], "source": filename},
                    )
                evidence[evidence_item["evidence_id"]] = evidence_item
            execution_without_evidence = dict(execution)
            execution_without_evidence["evidence"] = sorted(execution["evidence"], key=lambda item: item["evidence_id"])
            previous = executions.get(execution["attempt_id"])
            if previous is not None and canonical_json(previous) != canonical_json(execution_without_evidence):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "ATTEMPT_ID_CONFLICT",
                    "the same attempt_id has different content",
                    details={"attempt_id": execution["attempt_id"], "source": filename},
                )
            executions[execution["attempt_id"]] = execution_without_evidence
        for raw_candidate in handoff["findings"]:
            candidate = dict(raw_candidate)
            candidate["source_agent"] = source["agent_id"]
            candidate["source_model"] = source["model"]
            candidate["source_reasoning_effort"] = source["reasoning_effort"]
            candidate["source_roles"] = sorted(
                {coverage_owner_by_id[case_id] for case_id in candidate["case_ids"]}
            )
            candidate_key = f"{source['agent_id']}::{candidate['candidate_id']}"
            previous_candidate = candidates.get(candidate_key)
            if previous_candidate is not None and canonical_json(previous_candidate[1]) != canonical_json(candidate):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "CANDIDATE_ID_CONFLICT",
                    "the same source candidate_id has different content",
                    details={"candidate_id": candidate_key, "source": filename},
                )
            candidates[candidate_key] = (filename, candidate)

    return executions, evidence, candidates


def _merge_coverage(
    plan: dict[str, Any], executions: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    coverage_results: list[dict[str, Any]] = []
    for case in sorted(plan["coverage"], key=lambda item: item["case_id"]):
        case_executions = sorted(
            (execution for execution in executions.values() if execution["case_id"] == case["case_id"]),
            key=lambda item: item["attempt_id"],
        )
        dimensions = {
            evidence_dimension(item["kind"])
            for execution in case_executions
            for item in execution["evidence"]
            if item["redaction_status"] == "reviewed-safe"
        }
        checkpoint_counts, checkpoint_gaps = summarize_checkpoints(case, case_executions)
        coverage_results.append(
            {
                "case": case,
                "disposition": derive_disposition(case_executions),
                "executions": case_executions,
                "evidence_dimensions": sorted(dimensions),
                "evidence_gaps": sorted(set(case["required_evidence"]) - dimensions),
                "checkpoint_counts": checkpoint_counts,
                "checkpoint_gaps": checkpoint_gaps,
            }
        )

    return coverage_results


def _validate_triage(
    candidates: dict[str, tuple[str, dict[str, Any]]], triage: dict[str, Any] | None
) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    triage_map = {item["finding_key"]: item for item in (triage or {}).get("decisions", [])}
    grouped: dict[str, list[dict[str, Any]]] = {}
    for _, candidate in candidates.values():
        grouped.setdefault(finding_key(candidate["identity"]), []).append(candidate)

    unknown_triage = sorted(set(triage_map) - set(grouped))
    if unknown_triage:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "UNKNOWN_TRIAGE_FINDING",
            "triage references a finding not present in the handoffs",
            details=unknown_triage,
        )
    for decision_key, decision in triage_map.items():
        disposition = decision["disposition"]
        is_duplicate = disposition == "duplicate"
        if is_duplicate != (decision.get("duplicate_resolution") == "duplicate"):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "INCOHERENT_DUPLICATE_DECISION",
                "duplicate disposition and duplicate_resolution must agree",
                details={"finding_key": decision_key},
            )
        if disposition in {"duplicate", "not-a-defect"} and (
            not decision.get("lead_reviewed") or not decision.get("notes")
        ):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "UNREVIEWED_SUPPRESSION",
                "suppression requires Lead review and a nonempty rationale",
                details={"finding_key": decision_key},
            )
        if is_duplicate:
            duplicate_of = decision.get("duplicate_of")
            target_decision = triage_map.get(duplicate_of)
            if duplicate_of not in grouped or duplicate_of == decision_key:
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "INVALID_DUPLICATE_TARGET",
                    "duplicate_of must reference a different finding in this ledger",
                    details={"finding_key": decision_key, "duplicate_of": duplicate_of},
                )
            if not target_decision or target_decision.get("disposition") != "validated":
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "NONCANONICAL_DUPLICATE_TARGET",
                    "duplicate_of must reference a Lead-validated canonical finding",
                    details={"finding_key": decision_key, "duplicate_of": duplicate_of},
                )
        elif decision.get("duplicate_of"):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "INCOHERENT_DUPLICATE_DECISION",
                "duplicate_of is allowed only for duplicate disposition",
                details={"finding_key": decision_key},
            )

    return triage_map, grouped


def _merge_findings(
    grouped: dict[str, list[dict[str, Any]]], triage_map: dict[str, dict[str, Any]],
    evidence: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    merged_findings: list[dict[str, Any]] = []
    for key in sorted(grouped):
        group = sorted(grouped[key], key=lambda item: (item["source_agent"], item["candidate_id"]))
        identities = {canonical_json(item["identity"]) for item in group}
        if len(identities) != 1:
            raise HarnessError(EXIT_MERGE_CONFLICT, "FINDING_KEY_COLLISION", "finding key collision detected", details={"finding_key": key})
        criterion_by_id: dict[str, str] = {}
        for item in group:
            for criterion in item["acceptance_criteria"]:
                outcome = canonical_text(criterion["outcome"])
                previous_outcome = criterion_by_id.get(criterion["criterion_id"])
                if previous_outcome is not None and previous_outcome != outcome:
                    raise HarnessError(
                        EXIT_MERGE_CONFLICT,
                        "ACCEPTANCE_CRITERION_CONFLICT",
                        "the same criterion_id has different outcomes",
                        details={
                            "finding_key": key,
                            "criterion_id": criterion["criterion_id"],
                            "outcomes": sorted({previous_outcome, outcome}),
                        },
                    )
                criterion_by_id[criterion["criterion_id"]] = outcome
        decision = triage_map.get(key)
        qualified_candidates = {
            f"{item['source_agent']}::{item['candidate_id']}": item for item in group
        }
        selected_candidate = (decision or {}).get("canonical_candidate_id")
        if selected_candidate and selected_candidate not in qualified_candidates:
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "UNKNOWN_CANONICAL_CANDIDATE",
                "triage canonical_candidate_id is not part of the merged finding",
                details={"finding_key": key, "canonical_candidate_id": selected_candidate},
            )
        primary = qualified_candidates[selected_candidate] if selected_candidate else group[0]
        canonical_signatures = {
            canonical_json(
                {
                    "description": canonical_text(item["description"]),
                    "preconditions": item["preconditions"],
                    "steps": item["steps"],
                    "expected": canonical_text(item["expected"]),
                    "acceptance_criteria": item["acceptance_criteria"],
                }
            )
            for item in group
        }
        canonical_conflict = len(canonical_signatures) > 1 and not selected_candidate
        attempt_ids = sorted({attempt for item in group for attempt in item["attempt_ids"]})
        observed_attempt_ids = sorted({attempt for item in group for attempt in item["observed_attempt_ids"]})
        evidence_ids = sorted({evidence_id for item in group for evidence_id in item["evidence_ids"]})
        finding_evidence = [evidence[evidence_id] for evidence_id in evidence_ids]
        criteria = unique_sorted(
            {"criterion_id": criterion["criterion_id"], "outcome": canonical_text(criterion["outcome"])}
            for item in ([primary] if selected_candidate else group)
            for criterion in item["acceptance_criteria"]
        )
        classification = max(
            (item["sensitivity"]["classification"] for item in group),
            key=lambda item: SENSITIVITY_RANK[item],
        )
        all_redaction_reviewed = all(
            item["sensitivity"]["redaction_review"] == "passed" for item in group
        ) and all(item["redaction_status"] == "reviewed-safe" for item in finding_evidence)
        all_public_safe = all(item["sensitivity"]["public_safe"] for item in group)
        title = decision["canonical_title"] if decision else primary["title"]
        merged_findings.append(
            {
                "finding_key": key,
                "identity": primary["identity"],
                "title": title,
                "description": canonical_text(primary["description"]),
                "candidate_ids": sorted(f"{item['source_agent']}::{item['candidate_id']}" for item in group),
                "source_agents": sorted({item["source_agent"] for item in group}),
                "source_roles": sorted({role for item in group for role in item["source_roles"]}),
                "source_models": sorted({item["source_model"] for item in group}),
                "source_reasoning_efforts": sorted(
                    {item["source_reasoning_effort"] for item in group}
                ),
                "case_ids": sorted({case_id for item in group for case_id in item["case_ids"]}),
                "primary_reproduction": {"preconditions": primary["preconditions"], "steps": primary["steps"]},
                "canonical_candidate_id": selected_candidate or f"{primary['source_agent']}::{primary['candidate_id']}",
                "canonical_conflict": canonical_conflict,
                "actual_observations": sorted({canonical_text(item["actual"]) for item in group}),
                "expected_observations": [canonical_text(primary["expected"])],
                "impact_observations": sorted({canonical_text(item["impact"]) for item in group}),
                "workarounds": sorted({canonical_text(item["workaround"]) for item in group if item.get("workaround")}),
                "hypotheses": sorted({canonical_text(item["hypothesis"]) for item in group if item.get("hypothesis")}),
                "related": sorted({related for item in group for related in item.get("related", [])}),
                "severity_proposals": sorted({item["severity_proposed"] for item in group}, key=lambda item: SEVERITY_RANK[item]),
                "confidence": max((item["confidence"] for item in group), key=lambda item: CONFIDENCE_RANK[item]),
                "reproduction_mode": max((item["reproduction_mode"] for item in group), key=lambda item: REPRODUCTION_RANK[item]),
                "occurrence": {
                    "attempts": len(attempt_ids),
                    "observed": len(observed_attempt_ids),
                    "rate": f"{len(observed_attempt_ids)}/{len(attempt_ids)}",
                    "attempt_ids": attempt_ids,
                    "observed_attempt_ids": observed_attempt_ids,
                },
                "anchors": unique_sorted(item["anchor"] for item in group),
                "affected_variants": unique_sorted(variant for item in group for variant in item["affected_variants"]),
                "evidence": sorted(finding_evidence, key=lambda item: item["evidence_id"]),
                "evidence_dimensions": sorted({evidence_dimension(item["kind"]) for item in finding_evidence}),
                "sensitivity": {
                    "classification": classification,
                    "redaction_reviewed": all_redaction_reviewed,
                    "public_safe": all_public_safe,
                    "secret_pattern_detected": has_secret(
                        {
                            "description": [item["description"] for item in group],
                            "actual": [item["actual"] for item in group],
                            "expected": [item["expected"] for item in group],
                            "evidence": finding_evidence,
                        }
                    ),
                },
                "acceptance_criteria": criteria,
                "cleanup_states": sorted({item["cleanup"] for item in group}),
                "triage": decision,
            }
        )

    return merged_findings


def _probable_duplicates(merged_findings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    similarity_groups: dict[str, list[str]] = {}
    for item in merged_findings:
        identity = dict(item["identity"])
        identity.pop("failure_code")
        signature = digest("qas", identity)
        similarity_groups.setdefault(signature, []).append(item["finding_key"])
    probable_duplicates = [
        {"group_key": signature, "finding_keys": sorted(keys)}
        for signature, keys in sorted(similarity_groups.items())
        if len(keys) > 1
    ]

    return probable_duplicates


def merge_run(
    plan: dict[str, Any],
    handoffs: list[tuple[str, dict[str, Any]]],
    triage: dict[str, Any] | None,
    validation_receipts: Mapping[str, dict[str, Any]],
    orchestration_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    referral_results = getattr(handoffs, "referral_results", [])
    effective_orchestration = orchestration_state or getattr(
        handoffs, "orchestration_state", None
    )
    handoffs, acceptance_by_file = validated_handoff_tips(
        plan, handoffs, validation_receipts, effective_orchestration
    )
    lineage_authority_by_file = (
        {
            filename: validate_handoff_terminal_segment(
                effective_orchestration,
                attempt_lineage_id=handoff["attempt_lineage_id"],
                assignment_id=handoff_assignment_id(handoff),
                source_agent_id=handoff["source"]["agent_id"],
                path=f"{filename}:$.lineage_authority",
            )
            for filename, handoff in handoffs
        }
        if effective_orchestration is not None
        else {}
    )
    executions, evidence, candidates = _merge_handoff_content(plan, handoffs)
    referral_authority = merge_referral_candidates(referral_results, evidence, candidates)
    coverage_results = _merge_coverage(plan, executions)
    triage_map, grouped = _validate_triage(candidates, triage)
    merged_findings = _merge_findings(grouped, triage_map, evidence)
    probable_duplicates = _probable_duplicates(merged_findings)
    return seal_artifact({
        "schema_version": SCHEMA_VERSION,
        "kind": "ledger",
        "run_id": plan["run_id"],
        "plan_digest": document_digest(plan),
        "contract": plan["contract"],
        **({"referrals": referral_authority} if referral_authority else {}),
        "coverage": coverage_results,
        "findings": merged_findings,
        "probable_duplicate_groups": probable_duplicates,
        "cleanup": [
            {
                "file": filename,
                "agent_id": handoff["source"]["agent_id"],
                "status": handoff["cleanup"]["status"],
                "evidence": sorted(handoff["cleanup"]["evidence"], key=lambda item: item["evidence_id"]),
                "artifacts": sorted(handoff["cleanup"]["artifacts"], key=lambda item: item["artifact_id"]),
                "notes": handoff["cleanup"].get("notes"),
                **(
                    {
                        "attempt_lineage_id": handoff["attempt_lineage_id"],
                        "handoff_tip_id": lineage_authority_by_file[filename]["handoff_tip_id"],
                        "cleanup_artifact_id": lineage_authority_by_file[filename]["cleanup_artifact_id"],
                    }
                    if filename in lineage_authority_by_file
                    else {}
                ),
            }
            for filename, handoff in sorted(handoffs, key=lambda item: item[0])
        ],
        "sources": [
            {
                "file": filename,
                "agent_id": handoff["source"]["agent_id"],
                "assignment_id": handoff_assignment_id(handoff),
                "attempt_lineage_id": handoff["attempt_lineage_id"],
                "model": handoff["source"]["model"],
                **({"runtime": handoff["source"]["runtime"]} if "runtime" in handoff["source"] else {}),
                "reasoning_effort": handoff["source"]["reasoning_effort"],
                "roles": handoff["source"]["roles"],
                "validation": acceptance_by_file[filename],
                **(
                    {
                        "execution_proof": validation_receipts[
                            handoff["attempt_lineage_id"]
                        ]["execution_proof"]
                    }
                    if "execution_proof"
                    in validation_receipts[handoff["attempt_lineage_id"]]
                    else {}
                ),
                **(
                    {"lineage_authority": lineage_authority_by_file[filename]}
                    if filename in lineage_authority_by_file
                    else {}
                ),
                **(
                    {"execution_authority": handoff["execution_authority"]}
                    if "execution_authority" in handoff
                    else {}
                ),
            }
            for filename, handoff in sorted(handoffs, key=lambda item: item[0])
        ],
    })

def validate_ledger(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    ledger = expect_object(value, path)
    expect_keys(
        ledger,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "plan_digest",
            "content_digest",
            "contract",
            "coverage",
            "findings",
            "probable_duplicate_groups",
            "cleanup",
            "sources",
        },
        optional={"referrals"},
    )
    if ledger["schema_version"] != SCHEMA_VERSION:
        fail(
            f"schema_version must be {SCHEMA_VERSION}; restart unfinished browser QA from a fresh template",
            f"{path}.schema_version",
        )
    if ledger["kind"] != "ledger":
        fail("expected a sealed ledger artifact", path)
    if ledger["run_id"] != plan["run_id"]:
        fail("ledger run_id does not match plan", f"{path}.run_id")
    expected_plan_digest = document_digest(plan)
    if expect_digest(ledger["plan_digest"], f"{path}.plan_digest") != expected_plan_digest:
        fail(
            "ledger is bound to a different plan",
            f"{path}.plan_digest",
            details={"expected": expected_plan_digest, "received": ledger["plan_digest"]},
        )
    verify_artifact_seal(ledger, path)
    if canonical_json(ledger["contract"]) != canonical_json(plan["contract"]):
        fail("ledger contract does not match plan", f"{path}.contract")

    planned = {case["case_id"]: case for case in plan["coverage"]}
    assignments_by_agent = {
        assignment["agent_id"]: assignment for assignment in plan["agent_assignments"]
    }
    sources = validate_ledger_sources(ledger["sources"], assignments_by_agent, path)
    coverage_rows = expect_list(ledger["coverage"], f"{path}.coverage")
    if len(coverage_rows) != len(planned):
        fail("ledger must contain exactly one row per planned case", f"{path}.coverage")
    seen_cases: set[str] = set()
    seen_attempts: set[str] = set()
    for index, raw in enumerate(coverage_rows):
        row_path = f"{path}.coverage[{index}]"
        row = expect_object(raw, row_path)
        expect_keys(
            row,
            row_path,
            required={
                "case",
                "disposition",
                "executions",
                "evidence_dimensions",
                "evidence_gaps",
                "checkpoint_counts",
                "checkpoint_gaps",
            },
        )
        case = expect_object(row["case"], f"{row_path}.case")
        case_id = expect_string(case.get("case_id"), f"{row_path}.case.case_id")
        if case_id not in planned or canonical_json(case) != canonical_json(planned[case_id]):
            fail("ledger coverage row does not match plan", f"{row_path}.case")
        if case_id in seen_cases:
            fail("duplicate coverage row", f"{row_path}.case.case_id")
        seen_cases.add(case_id)
        disposition = expect_enum(row["disposition"], f"{row_path}.disposition", FINAL_COVERAGE_VALUES)
        executions = expect_list(row["executions"], f"{row_path}.executions")
        for execution_index, execution_raw in enumerate(executions):
            execution_path = f"{row_path}.executions[{execution_index}]"
            execution = expect_object(execution_raw, execution_path)
            attempt_id = expect_string(execution.get("attempt_id"), f"{execution_path}.attempt_id")
            if attempt_id in seen_attempts:
                fail("duplicate attempt_id in ledger", f"{execution_path}.attempt_id")
            seen_attempts.add(attempt_id)
            if execution.get("case_id") != case_id:
                fail("execution case_id does not match coverage row", f"{execution_path}.case_id")
            expect_enum(execution.get("status"), f"{execution_path}.status", STATUS_VALUES)
            if execution.get("source_role") != case["owner"]:
                fail("execution role does not match planned owner", f"{execution_path}.source_role")
            source_agent = execution.get("source_agent")
            source_assignment = execution.get("source_assignment_id", source_agent)
            source_lineage = execution.get("source_attempt_lineage_id")
            assignment = assignments_by_agent.get(source_assignment)
            if assignment is None or case_id not in assignment["case_ids"]:
                fail("execution assignment does not own the planned case", f"{execution_path}.source_assignment_id")
            source = sources.get((source_agent, source_assignment, source_lineage))
            if source is None:
                fail("execution does not resolve to an accepted handoff source", execution_path)
            if execution.get("source_model") != source["model"]:
                fail("execution model does not match its handoff source", f"{execution_path}.source_model")
            if execution.get("source_reasoning_effort") != source["reasoning_effort"]:
                fail(
                    "execution reasoning effort does not match its handoff source",
                    f"{execution_path}.source_reasoning_effort",
                )
            validate_execution_checkpoints(
                plan, case, execution, source, execution_path
            )
        if derive_disposition(executions) != disposition:
            fail("coverage disposition is inconsistent with executions", f"{row_path}.disposition")
        dimensions = expect_string_list(row["evidence_dimensions"], f"{row_path}.evidence_dimensions")
        gaps = expect_string_list(row["evidence_gaps"], f"{row_path}.evidence_gaps")
        if gaps != sorted(set(case["required_evidence"]) - set(dimensions)):
            fail("coverage evidence_gaps are not derived from the plan", f"{row_path}.evidence_gaps")
        expected_checkpoint_counts, expected_checkpoint_gaps = summarize_checkpoints(case, executions)
        checkpoint_counts = expect_object(row["checkpoint_counts"], f"{row_path}.checkpoint_counts")
        if checkpoint_counts != expected_checkpoint_counts:
            fail("checkpoint_counts are not derived from executions", f"{row_path}.checkpoint_counts")
        checkpoint_gaps = expect_id_list(row["checkpoint_gaps"], f"{row_path}.checkpoint_gaps")
        if checkpoint_gaps != expected_checkpoint_gaps:
            fail("checkpoint_gaps are not derived from executions", f"{row_path}.checkpoint_gaps")
    if seen_cases != set(planned):
        fail("ledger is missing planned coverage", f"{path}.coverage", details=sorted(set(planned) - seen_cases))

    finding_keys: set[str] = set()
    for index, raw in enumerate(expect_list(ledger["findings"], f"{path}.findings")):
        item_path = f"{path}.findings[{index}]"
        item = expect_object(raw, item_path)
        required_fields = {
            "finding_key",
            "identity",
            "title",
            "description",
            "candidate_ids",
            "source_agents",
            "source_roles",
            "source_models",
            "source_reasoning_efforts",
            "case_ids",
            "primary_reproduction",
            "canonical_candidate_id",
            "canonical_conflict",
            "actual_observations",
            "expected_observations",
            "impact_observations",
            "workarounds",
            "hypotheses",
            "related",
            "severity_proposals",
            "confidence",
            "reproduction_mode",
            "occurrence",
            "anchors",
            "affected_variants",
            "evidence",
            "evidence_dimensions",
            "sensitivity",
            "acceptance_criteria",
            "cleanup_states",
            "triage",
        }
        expect_keys(item, item_path, required=required_fields)
        identity = validate_finding_identity(item["identity"], f"{item_path}.identity")
        expected_key = finding_key(identity)
        if item["finding_key"] != expected_key:
            fail("finding_key does not match finding identity", f"{item_path}.finding_key")
        if expected_key in finding_keys:
            fail("duplicate finding_key", f"{item_path}.finding_key")
        finding_keys.add(expected_key)
        case_ids = expect_id_list(item["case_ids"], f"{item_path}.case_ids", nonempty=True)
        if set(case_ids) - set(planned):
            fail("finding references unknown planned case", f"{item_path}.case_ids")
        expect_string(item["description"], f"{item_path}.description")
        expect_bool(item["canonical_conflict"], f"{item_path}.canonical_conflict")
        occurrence = expect_object(item["occurrence"], f"{item_path}.occurrence")
        expect_keys(occurrence, f"{item_path}.occurrence", required={"attempts", "observed", "rate", "attempt_ids", "observed_attempt_ids"})
        attempts = expect_id_list(occurrence["attempt_ids"], f"{item_path}.occurrence.attempt_ids")
        observed = expect_id_list(occurrence["observed_attempt_ids"], f"{item_path}.occurrence.observed_attempt_ids")
        if set(observed) - set(attempts):
            fail("observed attempts must be a subset of attempts", f"{item_path}.occurrence")
        if occurrence["attempts"] != len(attempts) or occurrence["observed"] != len(observed) or occurrence["rate"] != f"{len(observed)}/{len(attempts)}":
            fail("occurrence totals are inconsistent", f"{item_path}.occurrence")
        dimensions = sorted({evidence_dimension(item_value["kind"]) for item_value in expect_list(item["evidence"], f"{item_path}.evidence")})
        if item["evidence_dimensions"] != dimensions:
            fail("finding evidence_dimensions are inconsistent", f"{item_path}.evidence_dimensions")

    for index, raw in enumerate(expect_list(ledger["probable_duplicate_groups"], f"{path}.probable_duplicate_groups")):
        group_path = f"{path}.probable_duplicate_groups[{index}]"
        group = expect_object(raw, group_path)
        expect_keys(group, group_path, required={"group_key", "finding_keys"})
        keys = expect_string_list(group["finding_keys"], f"{group_path}.finding_keys", nonempty=True)
        if set(keys) - finding_keys:
            fail("probable duplicate group references unknown finding", f"{group_path}.finding_keys")

    for cleanup_index, raw_cleanup in enumerate(expect_list(ledger["cleanup"], f"{path}.cleanup")):
        cleanup_path = f"{path}.cleanup[{cleanup_index}]"
        cleanup = expect_object(raw_cleanup, cleanup_path)
        expect_keys(
            cleanup,
            cleanup_path,
            required={"file", "agent_id", "status", "evidence", "artifacts", "notes"},
            optional={"attempt_lineage_id", "handoff_tip_id", "cleanup_artifact_id"},
        )
        expect_string(cleanup["file"], f"{cleanup_path}.file")
        expect_stable_id(cleanup["agent_id"], f"{cleanup_path}.agent_id")
        authority_fields = (
            "attempt_lineage_id", "handoff_tip_id", "cleanup_artifact_id"
        )
        present_authority = [field for field in authority_fields if field in cleanup]
        if present_authority and len(present_authority) != len(authority_fields):
            fail("cleanup lineage authority must be complete", cleanup_path)
        for field in present_authority:
            expect_stable_id(cleanup[field], f"{cleanup_path}.{field}")
        validate_cleanup(
            {
                "status": cleanup["status"],
                "evidence": cleanup["evidence"],
                "artifacts": cleanup["artifacts"],
                **({"notes": cleanup["notes"]} if cleanup["notes"] is not None else {}),
            },
            cleanup_path,
        )
    return ledger


def validate_canonical_ledger(
    value: Any,
    plan: dict[str, Any],
    handoffs: list[tuple[str, dict[str, Any]]],
    triage: dict[str, Any] | None,
    path: str = "$",
    *,
    validation_receipts: Mapping[str, dict[str, Any]] | None = None,
    orchestration_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate and rederive a ledger from its immutable authority inputs."""
    ledger = validate_ledger(value, plan, path)
    receipts = validation_receipts
    if receipts is None:
        receipts = getattr(handoffs, "validation_receipts", None)
    if receipts is None:
        raise HarnessError(
            EXIT_VALIDATION,
            "HANDOFF_VALIDATION_RECEIPTS_REQUIRED",
            "canonical ledger validation requires specialist validation receipts",
        )
    validated_triage = validate_triage(triage, plan, "triage:$") if triage is not None else None
    expected = merge_run(
        plan, handoffs, validated_triage, receipts,
        orchestration_state=orchestration_state,
    )
    if canonical_json(ledger) != canonical_json(expected):
        fail(
            "ledger does not equal the canonical artifact derived from plan, handoffs, and triage",
            path,
        )
    return ledger
