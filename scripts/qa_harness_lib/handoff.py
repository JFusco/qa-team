"""Specialist handoff, triage, tracker, and result validation."""
from __future__ import annotations

import re
from typing import Any, Callable, Iterable

from .core import CAPTURE_FILENAME_RE, CHECKPOINT_STATUS_VALUES, CONFIDENCE_VALUES, EXIT_TICKET_CONFLICT, EXIT_VALIDATION, HarnessError, MODEL_REASONING_EFFORTS, REPRODUCTION_VALUES, RESULTS_BY_OPERATION, RFC3339_RE, RISK_VALUES, SENSITIVITY_RANK, SPECIALIST_ROLE_VALUES, STATUS_VALUES, TICKET_RESULT_VALUES, TRIAGE_VALUES, canonical_json, canonical_text, derive_checkpoint_disposition, document_digest, expect_bool, expect_digest, expect_enum, expect_id_list, expect_int, expect_keys, expect_list, expect_object, expect_shell_safe_argument, expect_stable_id, expect_string, expect_string_list, expect_url, fail, finding_key, has_secret, required_provider_fields, validate_cleanup, validate_evidence, validate_top
from .targets import ticket_url_matches_target
from .capture import validate_capture_index, validate_evidence_capture_reference, validate_finding_identity
from .cms import resolve_cms_profile, validate_cms_cleanup, validate_cms_execution_trace

__all__ = [
    "validate_handoff",
    "validate_ticket_record_against_manifest",
    "validate_ticket_results",
    "validate_tracker_scan",
    "validate_triage",
]

def validate_handoff(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    handoff = validate_top(
        value,
        "handoff",
        path,
        required={"source", "executions", "findings", "cleanup"},
        optional={"capture_indexes"},
    )
    if handoff["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    case_ids = {case["case_id"] for case in plan["coverage"]}
    profiles = {profile["profile_id"] for profile in plan["contract"]["browser_profiles"]}
    personas = {persona["persona_id"] for persona in plan["contract"]["personas"]}
    scope_ids = {scope["scope_id"] for scope in plan["contract"]["scope"]}
    coverage_by_id = {case["case_id"]: case for case in plan["coverage"]}
    capture_mode = plan["contract"]["capture"]["screenshots"]
    capture_indexes: dict[str, dict[str, Any]] = {}
    for index, raw_capture_index in enumerate(expect_list(handoff.get("capture_indexes", []), f"{path}.capture_indexes")):
        item_path = f"{path}.capture_indexes[{index}]"
        capture_index = validate_capture_index(
            raw_capture_index,
            item_path,
            plan=plan,
            expected_phase="initial",
        )
        capture_digest = capture_index["content_digest"]
        if capture_digest in capture_indexes:
            fail("duplicate capture index", f"{item_path}.content_digest")
        capture_indexes[capture_digest] = capture_index

    source = expect_object(handoff["source"], f"{path}.source")
    expect_keys(
        source,
        f"{path}.source",
        required={"agent_id", "model", "reasoning_effort", "roles"},
    )
    source_agent_id = expect_stable_id(source["agent_id"], f"{path}.source.agent_id")
    assignments_by_agent = {
        assignment["agent_id"]: assignment for assignment in plan["agent_assignments"]
    }
    assignment = assignments_by_agent.get(source_agent_id)
    if assignment is None:
        fail("handoff source is not a planned agent", f"{path}.source.agent_id")
    source_model = expect_enum(
        source["model"], f"{path}.source.model", set(MODEL_REASONING_EFFORTS)
    )
    source_effort = expect_string(source["reasoning_effort"], f"{path}.source.reasoning_effort")
    source_roles = expect_string_list(source["roles"], f"{path}.source.roles", nonempty=True)
    for role_index, role in enumerate(source_roles):
        expect_enum(role, f"{path}.source.roles[{role_index}]", SPECIALIST_ROLE_VALUES)
    if (
        source_model != assignment["model"]
        or source_effort != assignment["reasoning_effort"]
        or set(source_roles) != set(assignment["roles"])
    ):
        fail(
            "handoff source model, effort, and roles must match the planned assignment",
            f"{path}.source",
        )
    assigned_case_ids = set(assignment["case_ids"])

    executions = expect_list(handoff["executions"], f"{path}.executions")
    attempt_ids: set[str] = set()
    evidence_ids: set[str] = set()
    attempts_by_id: dict[str, dict[str, Any]] = {}
    cms_traces: list[dict[str, Any]] = []
    for index, raw in enumerate(executions):
        item_path = f"{path}.executions[{index}]"
        execution = expect_object(raw, item_path)
        expect_keys(
            execution,
            item_path,
            required={
                "attempt_id",
                "case_id",
                "status",
                "observed_at",
                "browser_profile",
                "persona",
                "evidence",
                "checkpoint_results",
            },
            optional={
                "notes",
                "blocked_reason",
                "capture_index_digests",
                "cms_blocker_kind",
                "cms_trace",
            },
        )
        attempt_id = expect_stable_id(execution["attempt_id"], f"{item_path}.attempt_id")
        if attempt_id in attempt_ids:
            fail("duplicate attempt_id within handoff", f"{item_path}.attempt_id")
        attempt_ids.add(attempt_id)
        execution_case_id = expect_stable_id(execution["case_id"], f"{item_path}.case_id")
        if execution_case_id not in case_ids:
            fail("unknown case_id", f"{item_path}.case_id")
        if execution_case_id not in assigned_case_ids:
            fail("execution case is not assigned to the source agent", f"{item_path}.case_id")
        planned_owner = coverage_by_id[execution_case_id]["owner"]
        if planned_owner not in source_roles:
            fail(
                "execution planned case owner must be declared by the source agent",
                f"{item_path}.case_id",
                details={
                    "case_id": execution_case_id,
                    "owner": planned_owner,
                    "source_roles": source_roles,
                },
            )
        status = expect_enum(execution["status"], f"{item_path}.status", STATUS_VALUES)
        observed_at = expect_string(execution["observed_at"], f"{item_path}.observed_at")
        if not RFC3339_RE.fullmatch(observed_at):
            fail("expected an RFC 3339 timestamp", f"{item_path}.observed_at")
        if expect_stable_id(execution["browser_profile"], f"{item_path}.browser_profile") not in profiles:
            fail("unknown browser_profile", f"{item_path}.browser_profile")
        if expect_stable_id(execution["persona"], f"{item_path}.persona") not in personas:
            fail("unknown persona", f"{item_path}.persona")
        planned_variants = coverage_by_id[execution_case_id]["variants"]
        if execution["browser_profile"] != planned_variants["browser_profile"]:
            fail(
                "execution browser_profile must match the planned case variant",
                f"{item_path}.browser_profile",
                details={"expected": planned_variants["browser_profile"]},
            )
        if execution["persona"] != planned_variants["persona"]:
            fail(
                "execution persona must match the planned case variant",
                f"{item_path}.persona",
                details={"expected": planned_variants["persona"]},
            )
        bound_capture_digests = set(
            expect_string_list(
                execution.get("capture_index_digests", []),
                f"{item_path}.capture_index_digests",
                nonempty=capture_mode == "required",
            )
        )
        unknown_capture_indexes = sorted(bound_capture_digests - set(capture_indexes))
        if unknown_capture_indexes:
            fail(
                "execution references an unknown capture index",
                f"{item_path}.capture_index_digests",
                details=unknown_capture_indexes,
            )
        for capture_digest in bound_capture_digests:
            capture_index = capture_indexes[capture_digest]
            if (
                capture_index["case_id"] != execution_case_id
                or capture_index["browser_profile_id"] != execution["browser_profile"]
                or capture_index["persona_id"] != execution["persona"]
            ):
                fail("execution capture index context does not match the execution", f"{item_path}.capture_index_digests")
        execution_evidence_ids: set[str] = set()
        execution_evidence: dict[str, dict[str, Any]] = {}
        observed_capture_refs: set[tuple[str, str]] = set()
        for evidence_index, raw_evidence in enumerate(expect_list(execution["evidence"], f"{item_path}.evidence")):
            evidence_path = f"{item_path}.evidence[{evidence_index}]"
            evidence = validate_evidence(raw_evidence, evidence_path)
            evidence_id = evidence["evidence_id"]
            if evidence_id in evidence_ids:
                fail("duplicate evidence_id within handoff", f"{item_path}.evidence[{evidence_index}].evidence_id")
            evidence_ids.add(evidence_id)
            execution_evidence_ids.add(evidence_id)
            execution_evidence[evidence_id] = evidence
            capture_ref = validate_evidence_capture_reference(
                evidence,
                capture_indexes,
                bound_capture_digests,
                evidence_path,
            )
            if capture_ref is not None:
                if capture_ref in observed_capture_refs:
                    fail("a Playwright checkpoint may be bound to only one evidence record", evidence_path)
                observed_capture_refs.add(capture_ref)

        expected_capture_refs = {
            (capture_digest, capture["checkpoint_id"])
            for capture_digest in bound_capture_digests
            for capture in capture_indexes[capture_digest]["captures"]
            if capture["status"] == "succeeded"
        }
        if observed_capture_refs != expected_capture_refs:
            fail(
                "execution screenshot evidence must bind every successful Playwright checkpoint",
                f"{item_path}.evidence",
                details={
                    "expected": sorted([list(item) for item in expected_capture_refs]),
                    "received": sorted([list(item) for item in observed_capture_refs]),
                },
            )
        if capture_mode == "required" and not expected_capture_refs and status != "blocked":
            fail("a screenshot-required execution without a successful capture must be blocked", item_path)

        planned_case = coverage_by_id[execution_case_id]
        planned_checkpoints = planned_case["checkpoints"]
        checkpoint_results = expect_list(
            execution["checkpoint_results"], f"{item_path}.checkpoint_results", nonempty=True
        )
        if len(checkpoint_results) != len(planned_checkpoints):
            fail(
                "checkpoint_results must contain exactly one result per planned checkpoint",
                f"{item_path}.checkpoint_results",
                details={"expected": len(planned_checkpoints), "received": len(checkpoint_results)},
            )
        workflow = next(item for item in plan["workflows"] if item["workflow_id"] == planned_case["workflow_id"])
        workflow_steps = {item["step_id"]: item for item in workflow["steps"]}
        checkpoint_statuses: list[str] = []
        for checkpoint_index, raw_result in enumerate(checkpoint_results):
            result_path = f"{item_path}.checkpoint_results[{checkpoint_index}]"
            result = expect_object(raw_result, result_path)
            expect_keys(
                result,
                result_path,
                required={"checkpoint_id", "status", "observed", "evidence_ids"},
                optional={"reason"},
            )
            expected_checkpoint = planned_checkpoints[checkpoint_index]
            checkpoint_id = expect_stable_id(result["checkpoint_id"], f"{result_path}.checkpoint_id")
            if checkpoint_id != expected_checkpoint["checkpoint_id"]:
                fail(
                    "checkpoint_results must follow the exact planned checkpoint order",
                    f"{result_path}.checkpoint_id",
                    details={"expected": expected_checkpoint["checkpoint_id"]},
                )
            checkpoint_status = expect_enum(
                result["status"], f"{result_path}.status", CHECKPOINT_STATUS_VALUES
            )
            checkpoint_statuses.append(checkpoint_status)
            expect_string(result["observed"], f"{result_path}.observed")
            result_evidence_ids = expect_id_list(
                result["evidence_ids"],
                f"{result_path}.evidence_ids",
                nonempty=checkpoint_status != "not-run",
            )
            unknown_evidence = sorted(set(result_evidence_ids) - execution_evidence_ids)
            if unknown_evidence:
                fail(
                    "checkpoint result references evidence outside its execution",
                    f"{result_path}.evidence_ids",
                    details=unknown_evidence,
                )
            if checkpoint_status in {"blocked", "not-run"} and not result.get("reason"):
                fail(f"{checkpoint_status} checkpoint requires reason", f"{result_path}.reason")
            if "reason" in result:
                expect_string(result["reason"], f"{result_path}.reason")
            step = workflow_steps[expected_checkpoint["workflow_step_id"]]
            if step["source"]["kind"] == "unknown" and checkpoint_status in {"pass", "fail"}:
                fail(
                    "a checkpoint with an unknown expectation cannot pass or fail",
                    f"{result_path}.status",
                )
        derived_status = derive_checkpoint_disposition(checkpoint_statuses)
        if derived_status == "not-run":
            derived_status = "blocked"
        if status != derived_status:
            fail(
                "execution status is inconsistent with checkpoint results",
                f"{item_path}.status",
                details={"expected": derived_status, "received": status},
            )
        if "notes" in execution and execution["notes"] is not None:
            expect_string(execution["notes"], f"{item_path}.notes")
        if status == "blocked" and not execution.get("blocked_reason"):
            fail("blocked execution requires blocked_reason", item_path)
        if "blocked_reason" in execution and execution["blocked_reason"] is not None:
            expect_string(execution["blocked_reason"], f"{item_path}.blocked_reason")
        cms_trace = validate_cms_execution_trace(
            execution,
            planned_case,
            plan,
            execution_evidence,
            item_path,
        )
        if cms_trace is not None:
            cms_traces.append(cms_trace)
        attempts_by_id[attempt_id] = execution

    cleanup = validate_cleanup(handoff["cleanup"], f"{path}.cleanup", used_evidence_ids=evidence_ids)
    validate_cms_cleanup(cms_traces, cleanup, path)

    findings = expect_list(handoff["findings"], f"{path}.findings")
    candidate_ids: set[str] = set()
    referenced_attempts: set[str] = set()
    observed_finding_attempts: set[str] = set()
    for index, raw in enumerate(findings):
        item_path = f"{path}.findings[{index}]"
        finding = expect_object(raw, item_path)
        expect_keys(
            finding,
            item_path,
            required={
                "candidate_id",
                "case_ids",
                "identity",
                "title",
                "description",
                "preconditions",
                "steps",
                "actual",
                "expected",
                "attempt_ids",
                "observed_attempt_ids",
                "reproduction_mode",
                "impact",
                "severity_proposed",
                "confidence",
                "anchor",
                "affected_variants",
                "evidence_ids",
                "sensitivity",
                "acceptance_criteria",
                "cleanup",
            },
            optional={"workaround", "related", "hypothesis"},
        )
        candidate_id = expect_stable_id(finding["candidate_id"], f"{item_path}.candidate_id")
        if candidate_id in candidate_ids:
            fail("duplicate candidate_id within handoff", f"{item_path}.candidate_id")
        candidate_ids.add(candidate_id)
        finding_case_ids = expect_id_list(finding["case_ids"], f"{item_path}.case_ids", nonempty=True)
        unknown_cases = sorted(set(finding_case_ids) - case_ids)
        if unknown_cases:
            fail("unknown case_id", f"{item_path}.case_ids", details=unknown_cases)
        unassigned_cases = sorted(set(finding_case_ids) - assigned_case_ids)
        if unassigned_cases:
            fail(
                "finding cases must be assigned to the source agent",
                f"{item_path}.case_ids",
                details=unassigned_cases,
            )
        identity = validate_finding_identity(finding["identity"], f"{item_path}.identity")
        if identity["scope_id"] not in scope_ids:
            fail("unknown scope_id", f"{item_path}.identity.scope_id")
        for case_id in finding_case_ids:
            case = coverage_by_id[case_id]
            for identity_field, case_field in (("scope_id", "scope_id"), ("workflow_id", "workflow_id")):
                if identity[identity_field] != case[case_field]:
                    fail(
                        f"identity {identity_field} does not match referenced coverage",
                        f"{item_path}.identity.{identity_field}",
                        details={"case_id": case_id, "expected": case[case_field]},
                    )
            if case.get("module_id") and identity["module_id"] != case["module_id"]:
                fail(
                    "identity module_id does not match referenced coverage",
                    f"{item_path}.identity.module_id",
                    details={"case_id": case_id, "expected": case["module_id"]},
                )
            if identity["expected_invariant_id"] not in case["expected_invariants"]:
                fail(
                    "identity expected_invariant_id is absent from referenced coverage",
                    f"{item_path}.identity.expected_invariant_id",
                    details={"case_id": case_id},
                )
        cms_finding = all(coverage_by_id[case_id]["owner"] == "cms-authoring" for case_id in finding_case_ids)
        if cms_finding:
            expected_adapter = resolve_cms_profile(
                plan["contract"]["cms_authoring"]["platform"]
            )["adapter_id"]
            if identity.get("cms_adapter_id") != expected_adapter:
                fail(
                    "CMS finding identity requires the resolved cms_adapter_id",
                    f"{item_path}.identity.cms_adapter_id",
                    details={"expected": expected_adapter},
                )
        elif "cms_adapter_id" in identity:
            fail(
                "non-CMS finding identity must omit cms_adapter_id",
                f"{item_path}.identity.cms_adapter_id",
            )
        expect_shell_safe_argument(finding["title"], f"{item_path}.title")
        expect_string_list(finding["preconditions"], f"{item_path}.preconditions")
        steps = expect_list(finding["steps"], f"{item_path}.steps", nonempty=True)
        for step_index, raw_step in enumerate(steps):
            step_path = f"{item_path}.steps[{step_index}]"
            step = expect_object(raw_step, step_path)
            expect_keys(step, step_path, required={"step", "action"})
            if expect_int(step["step"], f"{step_path}.step", minimum=1) != step_index + 1:
                fail("step numbers must be contiguous and start at 1", f"{step_path}.step")
            expect_string(step["action"], f"{step_path}.action")
        for field in ("description", "actual", "expected", "impact"):
            expect_string(finding[field], f"{item_path}.{field}")
        finding_attempts = expect_id_list(finding["attempt_ids"], f"{item_path}.attempt_ids", nonempty=True)
        observed_attempts = expect_id_list(finding["observed_attempt_ids"], f"{item_path}.observed_attempt_ids", nonempty=True)
        referenced_attempts.update(finding_attempts)
        observed_finding_attempts.update(observed_attempts)
        if set(finding_attempts) - attempt_ids:
            fail("finding references unknown attempt_id", f"{item_path}.attempt_ids", details=sorted(set(finding_attempts) - attempt_ids))
        if set(observed_attempts) - set(finding_attempts):
            fail("observed_attempt_ids must be a subset of attempt_ids", f"{item_path}.observed_attempt_ids")
        wrong_cases = sorted(
            attempt_id for attempt_id in finding_attempts if attempts_by_id[attempt_id]["case_id"] not in finding_case_ids
        )
        if wrong_cases:
            fail("finding attempts must belong to a referenced case", f"{item_path}.attempt_ids", details=wrong_cases)
        nonfailed_observations = sorted(
            attempt_id
            for attempt_id in observed_attempts
            if attempts_by_id[attempt_id]["status"] not in {"fail", "needs-product-decision"}
        )
        if nonfailed_observations:
            fail(
                "observed finding attempts must have execution status fail or needs-product-decision",
                f"{item_path}.observed_attempt_ids",
                details=nonfailed_observations,
            )
        for observed_attempt_id in observed_attempts:
            observed_execution = attempts_by_id[observed_attempt_id]
            observed_case = coverage_by_id[observed_execution["case_id"]]
            step_by_checkpoint = {
                checkpoint["checkpoint_id"]: checkpoint["workflow_step_id"]
                for checkpoint in observed_case["checkpoints"]
            }
            matching_results = [
                result
                for result in observed_execution["checkpoint_results"]
                if step_by_checkpoint[result["checkpoint_id"]] == identity["action_id"]
                and result["status"] in {"fail", "needs-product-decision"}
            ]
            if not matching_results:
                fail(
                    "finding action_id must identify a failed or product-decision workflow checkpoint",
                    f"{item_path}.identity.action_id",
                    details={"attempt_id": observed_attempt_id},
                )
        expect_enum(finding["reproduction_mode"], f"{item_path}.reproduction_mode", REPRODUCTION_VALUES)
        expect_enum(finding["severity_proposed"], f"{item_path}.severity_proposed", RISK_VALUES)
        expect_enum(finding["confidence"], f"{item_path}.confidence", CONFIDENCE_VALUES)
        anchor = expect_object(finding["anchor"], f"{item_path}.anchor")
        expect_keys(anchor, f"{item_path}.anchor", required={"kind", "reference"})
        expect_enum(anchor["kind"], f"{item_path}.anchor.kind", {"requirement", "wcag", "design-system", "heuristic", "product-convention"})
        expect_string(anchor["reference"], f"{item_path}.anchor.reference")
        variants = expect_list(finding["affected_variants"], f"{item_path}.affected_variants", nonempty=True)
        planned_variant_docs = {canonical_json(coverage_by_id[case_id]["variants"]) for case_id in finding_case_ids}
        for variant_index, variant in enumerate(variants):
            variant_path = f"{item_path}.affected_variants[{variant_index}]"
            variant_value = expect_object(variant, variant_path)
            if canonical_json(variant_value) not in planned_variant_docs:
                fail("affected variant must match a referenced coverage row", variant_path)
        finding_evidence_ids = expect_id_list(finding["evidence_ids"], f"{item_path}.evidence_ids", nonempty=True)
        if set(finding_evidence_ids) - evidence_ids:
            fail("finding references unknown evidence_id", f"{item_path}.evidence_ids", details=sorted(set(finding_evidence_ids) - evidence_ids))
        observed_evidence_ids = {
            item["evidence_id"]
            for attempt_id in observed_attempts
            for item in attempts_by_id[attempt_id]["evidence"]
        }
        if set(finding_evidence_ids) - observed_evidence_ids:
            fail(
                "finding evidence must belong to an observed failed attempt",
                f"{item_path}.evidence_ids",
                details=sorted(set(finding_evidence_ids) - observed_evidence_ids),
            )
        sensitivity = expect_object(finding["sensitivity"], f"{item_path}.sensitivity")
        expect_keys(sensitivity, f"{item_path}.sensitivity", required={"classification", "redaction_review", "public_safe"})
        expect_enum(sensitivity["classification"], f"{item_path}.sensitivity.classification", set(SENSITIVITY_RANK))
        expect_enum(sensitivity["redaction_review"], f"{item_path}.sensitivity.redaction_review", {"passed", "failed", "pending"})
        expect_bool(sensitivity["public_safe"], f"{item_path}.sensitivity.public_safe")
        criteria = expect_list(finding["acceptance_criteria"], f"{item_path}.acceptance_criteria")
        criterion_ids: set[str] = set()
        for criterion_index, raw_criterion in enumerate(criteria):
            criterion_path = f"{item_path}.acceptance_criteria[{criterion_index}]"
            criterion = expect_object(raw_criterion, criterion_path)
            expect_keys(criterion, criterion_path, required={"criterion_id", "outcome"})
            criterion_id = expect_stable_id(criterion["criterion_id"], f"{criterion_path}.criterion_id")
            if criterion_id in criterion_ids:
                fail("duplicate criterion_id", f"{criterion_path}.criterion_id")
            criterion_ids.add(criterion_id)
            expect_string(criterion["outcome"], f"{criterion_path}.outcome")
        expect_enum(finding["cleanup"], f"{item_path}.cleanup", {"completed", "not-required", "blocked", "pending"})
        for field in ("workaround", "hypothesis"):
            if field in finding and finding[field] is not None:
                expect_string(finding[field], f"{item_path}.{field}")
        if "related" in finding:
            expect_string_list(finding["related"], f"{item_path}.related")
    orphan_failures = sorted(
        attempt_id
        for attempt_id, execution in attempts_by_id.items()
        if execution["status"] == "fail" and attempt_id not in observed_finding_attempts
    )
    orphan_decisions = sorted(
        attempt_id
        for attempt_id, execution in attempts_by_id.items()
        if execution["status"] == "needs-product-decision" and attempt_id not in referenced_attempts
    )
    if orphan_failures or orphan_decisions:
        fail(
            "fail and needs-product-decision executions require a candidate finding",
            f"{path}.findings",
            details={"unreferenced_failures": orphan_failures, "unreferenced_product_decisions": orphan_decisions},
        )
    if has_secret(handoff):
        fail(
            "handoff contains a secret-like value; redact the source artifact and validate again",
            path,
        )
    return handoff


def validate_triage(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    triage = validate_top(value, "triage", path, required={"decisions"})
    if triage["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    target = plan["contract"]["ticketing"].get("target")
    target_id = target.get("target_id") if target else None
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(triage["decisions"], f"{path}.decisions")):
        item_path = f"{path}.decisions[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "finding_key",
                "disposition",
                "severity",
                "canonical_title",
                "expected_behavior_confirmed",
                "duplicate_resolution",
                "ticket_target_id",
                "lead_reviewed",
            },
            optional={
                "duplicate_of", "canonical_candidate_id", "notes", "root_cause_cluster",
                "root_cause_rationale", "root_cause_evidence_ids",
            },
        )
        finding_key = expect_string(item["finding_key"], f"{item_path}.finding_key")
        if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", finding_key):
            fail("invalid finding_key", f"{item_path}.finding_key")
        if finding_key in seen:
            fail("duplicate triage decision", f"{item_path}.finding_key")
        seen.add(finding_key)
        disposition = expect_enum(item["disposition"], f"{item_path}.disposition", TRIAGE_VALUES)
        expect_enum(item["severity"], f"{item_path}.severity", RISK_VALUES)
        expect_shell_safe_argument(item["canonical_title"], f"{item_path}.canonical_title")
        expect_bool(item["expected_behavior_confirmed"], f"{item_path}.expected_behavior_confirmed")
        expect_enum(item["duplicate_resolution"], f"{item_path}.duplicate_resolution", {"distinct", "duplicate", "not-applicable", "unresolved"})
        expect_stable_id(item["ticket_target_id"], f"{item_path}.ticket_target_id")
        if target_id is not None and item["ticket_target_id"] != target_id:
            fail("ticket_target_id does not match the plan", f"{item_path}.ticket_target_id")
        expect_bool(item["lead_reviewed"], f"{item_path}.lead_reviewed")
        if disposition == "duplicate" and not item.get("duplicate_of"):
            fail("duplicate disposition requires duplicate_of", item_path)
        if "duplicate_of" in item:
            duplicate_of = expect_string(item["duplicate_of"], f"{item_path}.duplicate_of")
            if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", duplicate_of):
                fail("invalid duplicate_of finding key", f"{item_path}.duplicate_of")
        if "canonical_candidate_id" in item:
            expect_stable_id(item["canonical_candidate_id"], f"{item_path}.canonical_candidate_id")
        root_cause_fields = {
            "root_cause_cluster", "root_cause_rationale", "root_cause_evidence_ids"
        } & set(item)
        if root_cause_fields and root_cause_fields != {
            "root_cause_cluster", "root_cause_rationale", "root_cause_evidence_ids"
        }:
            fail(
                "root-cause grouping requires cluster, rationale, and evidence IDs",
                item_path,
            )
        if "root_cause_cluster" in item:
            expect_stable_id(item["root_cause_cluster"], f"{item_path}.root_cause_cluster")
            expect_string(item["root_cause_rationale"], f"{item_path}.root_cause_rationale")
            expect_id_list(
                item["root_cause_evidence_ids"],
                f"{item_path}.root_cause_evidence_ids",
                nonempty=True,
            )
        if "notes" in item and item["notes"] is not None:
            expect_string(item["notes"], f"{item_path}.notes")
    return triage


def validate_tracker_scan(value: Any, plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    scan = validate_top(
        value,
        "tracker-scan",
        path,
        required={"searches", "provider_field_validation"},
    )
    if scan["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    expected_provider_fields = required_provider_fields(
        plan["contract"]["ticketing"].get("target")
    )
    provider_validation = expect_object(
        scan["provider_field_validation"],
        f"{path}.provider_field_validation",
    )
    expect_keys(
        provider_validation,
        f"{path}.provider_field_validation",
        required={"status", "required_fields", "observed_fields", "evidence"},
    )
    provider_status = expect_enum(
        provider_validation["status"],
        f"{path}.provider_field_validation.status",
        {"passed", "not-required", "failed"},
    )
    declared_fields = expect_string_list(
        provider_validation["required_fields"],
        f"{path}.provider_field_validation.required_fields",
    )
    if declared_fields != expected_provider_fields:
        fail(
            "provider field validation does not match the planned target",
            f"{path}.provider_field_validation.required_fields",
            details={"expected": expected_provider_fields, "received": declared_fields},
        )
    expect_string(
        provider_validation["evidence"],
        f"{path}.provider_field_validation.evidence",
    )
    observed_fields: dict[str, dict[str, Any]] = {}
    for field_index, raw_field in enumerate(
        expect_list(
            provider_validation["observed_fields"],
            f"{path}.provider_field_validation.observed_fields",
        )
    ):
        field_path = f"{path}.provider_field_validation.observed_fields[{field_index}]"
        field = expect_object(raw_field, field_path)
        expect_keys(
            field,
            field_path,
            required={"reference_name", "data_type", "read_only"},
        )
        reference_name = expect_string(field["reference_name"], f"{field_path}.reference_name")
        if reference_name in observed_fields:
            fail("duplicate observed provider field", f"{field_path}.reference_name")
        expect_string(field["data_type"], f"{field_path}.data_type")
        expect_bool(field["read_only"], f"{field_path}.read_only")
        observed_fields[reference_name] = field
    if not expected_provider_fields:
        if provider_status != "not-required" or observed_fields:
            fail(
                "provider field validation must be not-required for this target",
                f"{path}.provider_field_validation",
            )
    elif provider_status == "not-required":
        fail(
            "provider field validation is required for this target",
            f"{path}.provider_field_validation.status",
        )
    elif provider_status == "passed":
        if set(observed_fields) != set(expected_provider_fields):
            fail(
                "passed provider field validation requires exact observed fields",
                f"{path}.provider_field_validation.observed_fields",
                details={
                    "expected": expected_provider_fields,
                    "received": sorted(observed_fields),
                },
            )
        for reference_name in expected_provider_fields:
            observed = observed_fields[reference_name]
            if observed["data_type"] != "html" or observed["read_only"]:
                fail(
                    "required provider fields must be writable HTML fields",
                    f"{path}.provider_field_validation.observed_fields",
                    details={"reference_name": reference_name},
                )
    if has_secret(provider_validation):
        fail(
            "provider field validation contains a secret-like value; retain only sanitized evidence",
            f"{path}.provider_field_validation",
        )
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(scan["searches"], f"{path}.searches")):
        item_path = f"{path}.searches[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "tracking_key",
                "legacy_tracking_key",
                "performed",
                "exact_title",
                "metadata_validation",
                "matches",
            },
        )
        key = expect_string(item["tracking_key"], f"{item_path}.tracking_key")
        if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", key):
            fail("invalid tracking_key", f"{item_path}.tracking_key")
        if key in seen:
            fail("duplicate tracker search", f"{item_path}.tracking_key")
        seen.add(key)
        legacy_key = item["legacy_tracking_key"]
        if legacy_key is not None:
            legacy_key = expect_string(legacy_key, f"{item_path}.legacy_tracking_key")
            if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", legacy_key):
                fail("invalid legacy_tracking_key", f"{item_path}.legacy_tracking_key")
            if legacy_key == key:
                fail("legacy_tracking_key must differ from the current key", f"{item_path}.legacy_tracking_key")
        expect_bool(item["performed"], f"{item_path}.performed")
        expect_string(item["exact_title"], f"{item_path}.exact_title")
        expect_enum(item["metadata_validation"], f"{item_path}.metadata_validation", {"passed", "not-required", "failed"})
        for match_index, raw_match in enumerate(expect_list(item["matches"], f"{item_path}.matches")):
            match_path = f"{item_path}.matches[{match_index}]"
            match = expect_object(raw_match, match_path)
            expect_keys(
                match,
                match_path,
                required={
                    "url",
                    "external_id",
                    "state",
                    "title",
                    "key_match",
                    "legacy_key_match",
                    "title_match",
                    "observed_tracking_key",
                    "key_evidence",
                    "screenshot_evidence_validation",
                    "screenshot_evidence",
                },
                optional={"requested_metadata_satisfied", "observed_metadata", "screenshot_evidence_notes"},
            )
            match_url = expect_url(match["url"], f"{match_path}.url")
            external_id = expect_string(match["external_id"], f"{match_path}.external_id")
            target = plan["contract"]["ticketing"].get("target")
            if target and not ticket_url_matches_target(match_url, external_id, target):
                fail("tracker match URL does not belong to the planned target", f"{match_path}.url")
            expect_enum(match["state"], f"{match_path}.state", {"open", "closed", "resolved", "unknown"})
            match_title = expect_string(match["title"], f"{match_path}.title")
            key_match = expect_bool(match["key_match"], f"{match_path}.key_match")
            legacy_key_match = expect_bool(
                match["legacy_key_match"], f"{match_path}.legacy_key_match"
            )
            if legacy_key_match and legacy_key is None:
                fail(
                    "legacy_key_match requires a planned legacy tracking key",
                    f"{match_path}.legacy_key_match",
                )
            if key_match and legacy_key_match:
                fail(
                    "one tracker match cannot claim both current and legacy keys",
                    match_path,
                )
            title_match = expect_bool(match["title_match"], f"{match_path}.title_match")
            screenshot_validation = expect_enum(
                match["screenshot_evidence_validation"],
                f"{match_path}.screenshot_evidence_validation",
                {"passed", "not-required", "failed"},
            )
            screenshot_evidence = expect_list(
                match["screenshot_evidence"],
                f"{match_path}.screenshot_evidence",
            )
            for evidence_index, raw_evidence in enumerate(screenshot_evidence):
                evidence_path = f"{match_path}.screenshot_evidence[{evidence_index}]"
                evidence = expect_object(raw_evidence, evidence_path)
                expect_keys(
                    evidence,
                    evidence_path,
                    required={"filename", "url", "sha256", "remote_sha256", "verification_evidence"},
                )
                filename = expect_string(evidence["filename"], f"{evidence_path}.filename")
                if not CAPTURE_FILENAME_RE.fullmatch(filename):
                    fail("existing screenshot filename must follow the capture convention", f"{evidence_path}.filename")
                expect_url(evidence["url"], f"{evidence_path}.url")
                local_digest = expect_digest(evidence["sha256"], f"{evidence_path}.sha256")
                remote_digest = expect_digest(evidence["remote_sha256"], f"{evidence_path}.remote_sha256")
                if local_digest != remote_digest:
                    fail("existing screenshot remote digest does not match its recorded digest", evidence_path)
                expect_string(evidence["verification_evidence"], f"{evidence_path}.verification_evidence")
            if "screenshot_evidence_notes" in match:
                expect_string(match["screenshot_evidence_notes"], f"{match_path}.screenshot_evidence_notes")
            capture_required = plan["contract"]["capture"]["screenshots"] == "required"
            if capture_required and screenshot_validation == "not-required":
                fail(
                    "existing-ticket screenshot evidence must be checked for screenshot-required runs",
                    f"{match_path}.screenshot_evidence_validation",
                )
            if screenshot_validation == "passed" and not screenshot_evidence:
                fail(
                    "passed screenshot evidence validation requires a digest-verified attachment",
                    f"{match_path}.screenshot_evidence",
                )
            if screenshot_validation != "passed" and screenshot_evidence:
                fail(
                    "only passed screenshot evidence validation may list qualifying attachments",
                    f"{match_path}.screenshot_evidence",
                )
            if screenshot_validation == "failed" and not match.get("screenshot_evidence_notes"):
                fail(
                    "failed screenshot evidence validation requires diagnostic notes",
                    f"{match_path}.screenshot_evidence_notes",
                )
            if not capture_required and screenshot_validation != "not-required":
                fail(
                    "existing-ticket screenshot evidence must be not-required for screenshot-free runs",
                    f"{match_path}.screenshot_evidence_validation",
                )
            if title_match != (canonical_text(match_title) == canonical_text(item["exact_title"])):
                fail("title_match must equal the exact normalized title comparison", f"{match_path}.title_match")
            observed_key = match["observed_tracking_key"]
            key_evidence = match["key_evidence"]
            if key_match or legacy_key_match:
                expected_observed_key = key if key_match else legacy_key
                if expect_string(observed_key, f"{match_path}.observed_tracking_key") != expected_observed_key:
                    fail("observed tracking key must equal the matched current or legacy key", f"{match_path}.observed_tracking_key")
                expect_string(key_evidence, f"{match_path}.key_evidence")
            else:
                if observed_key is not None:
                    observed_key = expect_string(observed_key, f"{match_path}.observed_tracking_key")
                    if not re.fullmatch(r"qa-v1-[0-9a-f]{24}", observed_key):
                        fail("invalid observed tracking key", f"{match_path}.observed_tracking_key")
                    if observed_key in {key, legacy_key}:
                        fail("the matching current or legacy key flag must be true", f"{match_path}.key_match")
                if key_evidence is not None:
                    expect_string(key_evidence, f"{match_path}.key_evidence")
            if "requested_metadata_satisfied" in match:
                expect_bool(match["requested_metadata_satisfied"], f"{match_path}.requested_metadata_satisfied")
            if "observed_metadata" in match:
                metadata = expect_object(match["observed_metadata"], f"{match_path}.observed_metadata")
                expect_keys(metadata, f"{match_path}.observed_metadata", required={"labels", "tags"})
                expect_string_list(metadata["labels"], f"{match_path}.observed_metadata.labels")
                expect_string_list(metadata["tags"], f"{match_path}.observed_metadata.tags")
            if match.get("requested_metadata_satisfied") is True:
                if "observed_metadata" not in match:
                    fail(
                        "requested_metadata_satisfied requires observed_metadata",
                        f"{match_path}.observed_metadata",
                    )
                observed = match["observed_metadata"]
                requested_labels = set(plan["contract"]["ticketing"].get("requested_labels", []))
                requested_tags = set(plan["contract"]["ticketing"].get("requested_tags", []))
                if requested_labels - set(observed["labels"]) or requested_tags - set(observed["tags"]):
                    fail(
                        "observed metadata does not satisfy requested tracker metadata",
                        f"{match_path}.requested_metadata_satisfied",
                    )
    return scan


def validate_ticket_record_against_manifest(
    item: dict[str, Any],
    manifest: dict[str, Any],
    path: str,
    *,
    conflict: bool = False,
) -> None:
    entry = next(
        (candidate for candidate in manifest["entries"] if candidate["tracking_key"] == item["tracking_key"]),
        None,
    )
    exit_code = EXIT_TICKET_CONFLICT if conflict else EXIT_VALIDATION

    def reject(code: str, message: str, *, details: Any = None) -> None:
        raise HarnessError(exit_code, code, message, path=path, details=details)

    if entry is None:
        reject("UNKNOWN_TRACKING_KEY", "tracking key is not present in the manifest")
    operation = entry["operation"]
    status = item["status"]
    if status not in RESULTS_BY_OPERATION[operation]:
        reject(
            "TICKET_OPERATION_RESULT_MISMATCH",
            "ticket result is incompatible with the manifest operation",
            details={"operation": operation, "status": status},
        )
    should_be_verified = status in {"created", "reused"}
    if item["verified"] is not should_be_verified:
        reject(
            "TICKET_VERIFICATION_MISMATCH",
            "only successfully created or reused results may be verified",
            details={"status": status, "verified": item["verified"]},
        )
    if operation == "reuse" and status == "reused":
        dedupe = entry["dedupe"]
        if item.get("url") != dedupe.get("matched_url") or item.get("external_id") != dedupe.get("matched_external_id"):
            reject(
                "REUSE_RESULT_MISMATCH",
                "reused ticket URL and external ID must match the manifest dedupe result",
            )
    if status in {"created", "reused", "partial"}:
        target = manifest.get("target")
        if not target or not ticket_url_matches_target(item.get("url", ""), str(item.get("external_id", "")), target):
            reject(
                "TICKET_DESTINATION_MISMATCH",
                "ticket result URL does not match the manifest target and external ID",
                details={"url": item.get("url")},
            )
    if operation == "create" and status in {"created", "partial"}:
        expected_attachments = {attachment["evidence_id"] for attachment in entry.get("attachments", [])}
        attachment_records = item.get("attachments", [])
        observed_attachments = {attachment["evidence_id"] for attachment in attachment_records}
        if expected_attachments != observed_attachments:
            reject(
                "TICKET_ATTACHMENT_RESULT_MISMATCH",
                "created or partial ticket result must record every screenshot or video attachment candidate",
                details={"expected": sorted(expected_attachments), "received": sorted(observed_attachments)},
            )
        expected_by_id = {attachment["evidence_id"]: attachment for attachment in entry.get("attachments", [])}
        for attachment in attachment_records:
            expected_attachment = expected_by_id[attachment["evidence_id"]]
            if expected_attachment["kind"] != "screenshot":
                continue
            expected_digest = expected_attachment["sha256"]
            if attachment.get("sha256") != expected_digest:
                reject(
                    "TICKET_ATTACHMENT_DIGEST_MISMATCH",
                    "screenshot attachment result must retain the local capture digest",
                    details={"evidence_id": attachment["evidence_id"]},
                )
            if attachment["status"] == "attached" and attachment.get("remote_sha256") != expected_digest:
                reject(
                    "TICKET_ATTACHMENT_DIGEST_MISMATCH",
                    "attached screenshot must have a downloaded remote digest matching the local capture",
                    details={"evidence_id": attachment["evidence_id"]},
                )

    if operation == "create" and status == "created":
        requested_labels = set(entry["requested_labels"])
        requested_tags = set(entry["requested_tags"])
        if requested_labels - set(item.get("applied_labels", [])) or requested_tags - set(item.get("applied_tags", [])):
            reject(
                "TICKET_METADATA_MISMATCH",
                "created ticket result does not verify all requested labels and tags",
            )
        if manifest.get("attachment_policy") == "required" and any(
            attachment["status"] != "attached" or not attachment["verified"]
            for attachment in attachment_records
        ):
            reject(
                "TICKET_ATTACHMENT_REQUIRED",
                "required ticket evidence was not attached and verified",
            )
        if entry.get("operation") == "create" and not any(
            attachment["kind"] == "screenshot"
            for attachment in entry.get("attachments", [])
        ):
            reject(
                "TICKET_SCREENSHOT_REQUIRED",
                "a new ticket requires at least one verified Playwright screenshot attachment",
            )
    target = manifest.get("target")
    field_records = item.get("verified_fields", [])
    field_evidence = item.get("field_verification_evidence")
    azure_create = bool(
        operation == "create"
        and status == "created"
        and target
        and target["provider"] == "azure"
    )
    if azure_create:
        expected_fields = entry.get("azure_fields") or {}
        observed = {
            field["reference_name"]: field["content_digest"]
            for field in field_records
        }
        expected_digests = {
            reference_name: document_digest(content)
            for reference_name, content in expected_fields.items()
        }
        if observed != expected_digests or not field_evidence:
            reject(
                "TICKET_FIELD_VERIFICATION_MISMATCH",
                "created Azure work item requires exact read-back proof for every manifest field",
                details={
                    "expected_fields": sorted(expected_digests),
                    "verified_fields": sorted(observed),
                },
            )
    elif field_records or field_evidence:
        reject(
            "TICKET_FIELD_VERIFICATION_UNEXPECTED",
            "provider field verification is allowed only for a created Azure work item",
        )


def validate_ticket_results(
    value: Any,
    run_id: str,
    path: str = "$",
    *,
    expected_manifest_digest: str | None = None,
    manifest: dict[str, Any] | None = None,
    conflict: bool = False,
) -> dict[str, Any]:
    if manifest is None:
        fail("ticket-results validation requires the exact bound manifest", path)
    results = validate_top(value, "ticket-results", path, required={"results", "manifest_digest"})
    if results["run_id"] != run_id:
        fail("run_id does not match", f"{path}.run_id")
    manifest_digest = expect_digest(results["manifest_digest"], f"{path}.manifest_digest")
    canonical_manifest_digest = document_digest(manifest)
    expected_digest = expected_manifest_digest or canonical_manifest_digest
    if manifest_digest != expected_digest or manifest_digest != canonical_manifest_digest:
        fail("ticket results are bound to a different manifest", f"{path}.manifest_digest")
    seen: set[str] = set()
    for index, raw in enumerate(expect_list(results["results"], f"{path}.results")):
        item_path = f"{path}.results[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"tracking_key", "status", "verified"},
            optional={
                "url",
                "external_id",
                "message",
                "applied_labels",
                "applied_tags",
                "verified_fields",
                "field_verification_evidence",
                "attachments",
            },
        )
        key = expect_string(item["tracking_key"], f"{item_path}.tracking_key")
        if key in seen:
            fail("duplicate ticket result", f"{item_path}.tracking_key")
        seen.add(key)
        expect_enum(item["status"], f"{item_path}.status", TICKET_RESULT_VALUES)
        expect_bool(item["verified"], f"{item_path}.verified")
        if item["status"] in {"created", "reused", "partial"}:
            if "url" not in item or "external_id" not in item:
                fail("created, reused, and partial results require url and external_id", item_path)
            expect_url(item["url"], f"{item_path}.url")
            expect_string(item["external_id"], f"{item_path}.external_id")
        if item["status"] == "failed" and not item.get("message"):
            fail("failed result requires message", item_path)
        if "message" in item:
            expect_string(item["message"], f"{item_path}.message")
        for field in ("applied_labels", "applied_tags"):
            if field in item:
                expect_string_list(item[field], f"{item_path}.{field}")
        seen_verified_fields: set[str] = set()
        for field_index, raw_field in enumerate(
            expect_list(item.get("verified_fields", []), f"{item_path}.verified_fields")
        ):
            field_path = f"{item_path}.verified_fields[{field_index}]"
            field = expect_object(raw_field, field_path)
            expect_keys(field, field_path, required={"reference_name", "content_digest"})
            reference_name = expect_string(field["reference_name"], f"{field_path}.reference_name")
            if reference_name in seen_verified_fields:
                fail("duplicate verified provider field", f"{field_path}.reference_name")
            seen_verified_fields.add(reference_name)
            expect_digest(field["content_digest"], f"{field_path}.content_digest")
        if "field_verification_evidence" in item:
            expect_string(item["field_verification_evidence"], f"{item_path}.field_verification_evidence")
        seen_attachments: set[str] = set()
        for attachment_index, raw_attachment in enumerate(
            expect_list(item.get("attachments", []), f"{item_path}.attachments")
        ):
            attachment_path = f"{item_path}.attachments[{attachment_index}]"
            attachment = expect_object(raw_attachment, attachment_path)
            expect_keys(
                attachment,
                attachment_path,
                required={"evidence_id", "status", "verified"},
                optional={"url", "reason", "sha256", "remote_sha256"},
            )
            evidence_id = expect_stable_id(attachment["evidence_id"], f"{attachment_path}.evidence_id")
            if evidence_id in seen_attachments:
                fail("duplicate ticket attachment result", f"{attachment_path}.evidence_id")
            seen_attachments.add(evidence_id)
            attachment_status = expect_enum(
                attachment["status"], f"{attachment_path}.status", {"attached", "unavailable", "failed"}
            )
            attachment_verified = expect_bool(attachment["verified"], f"{attachment_path}.verified")
            if "sha256" in attachment:
                expect_digest(attachment["sha256"], f"{attachment_path}.sha256")
            if "remote_sha256" in attachment:
                expect_digest(attachment["remote_sha256"], f"{attachment_path}.remote_sha256")
            if attachment_verified != (attachment_status == "attached"):
                fail("only attached evidence may be verified", f"{attachment_path}.verified")
            if attachment_status == "attached":
                if "url" not in attachment:
                    fail("attached evidence requires a provider URL", attachment_path)
                expect_url(attachment["url"], f"{attachment_path}.url")
                if "reason" in attachment:
                    fail("attached evidence must not include a failure reason", f"{attachment_path}.reason")
            else:
                if not attachment.get("reason"):
                    fail("unavailable or failed evidence requires a reason", f"{attachment_path}.reason")
                expect_string(attachment["reason"], f"{attachment_path}.reason")
                if "url" in attachment:
                    fail("unattached evidence must not claim a provider URL", f"{attachment_path}.url")
                if "remote_sha256" in attachment:
                    fail("unattached evidence must not claim a remote digest", f"{attachment_path}.remote_sha256")
        if has_secret(item):
            fail(
                "ticket result contains a secret-like value; retain only sanitized verification evidence",
                item_path,
            )
        validate_ticket_record_against_manifest(item, manifest, item_path, conflict=conflict)
    return results
