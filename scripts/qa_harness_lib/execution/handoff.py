"""Specialist handoff, triage, tracker, and result validation."""
from __future__ import annotations

from typing import Any

from ..planning.model_policy import model_for_role, validate_source_runtime

from ..core import (
    CHECKPOINT_STATUS_VALUES,
    CONFIDENCE_VALUES,
    MODEL_REASONING_EFFORTS,
    REPRODUCTION_VALUES,
    RFC3339_RE,
    RISK_VALUES,
    SENSITIVITY_RANK,
    SPECIALIST_ROLE_VALUES,
    STATUS_VALUES,
    canonical_json,
    derive_checkpoint_disposition,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_shell_safe_argument,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    has_secret,
    validate_cleanup,
    validate_top,
)
from .capture import validate_capture_index, validate_finding_identity
from .provenance import validate_lead_runtime_provenance
from .handoff_execution import (
    execution_proof_index,
    validate_checkpoint_execution_projection,
    validate_execution_case_projection,
    validate_execution_evidence,
)
from ..cms.catalog import resolve_cms_profile
from ..cms.execution import validate_cms_cleanup, validate_cms_execution_trace
from ..planning.execution import build_assignment_execution_queue
from ..planning.routing import assignment_intake_projection
from ..orchestration.contract import validate_orchestration_state
from ..orchestration.lineage import (
    derive_handoff_execution_proof,
    validate_handoff_terminal_segment,
    validate_lead_takeover_authority,
)
from ..tickets.tracking import (
    validate_ticket_record_against_manifest,
    validate_ticket_results,
    validate_tracker_scan,
    validate_triage,
)

__all__ = [
    "validate_handoff",
    "validate_ticket_record_against_manifest",
    "validate_ticket_results",
    "validate_tracker_scan",
    "validate_triage",
]

def _prepare_handoff(
    value: Any,
    plan: dict[str, Any],
    path: str,
    orchestration_state: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    handoff = validate_top(
        value,
        "handoff",
        path,
        required={
            "packet_digest",
            "attempt_lineage_id",
            "source",
            "executions",
            "findings",
            "cleanup",
        },
        optional={
            "capture_indexes",
            "execution_authority",
            "peer_insights_digest",
            "referrals",
        },
    )
    if handoff["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    expect_digest(handoff["packet_digest"], f"{path}.packet_digest")
    if "peer_insights_digest" in handoff:
        expect_digest(
            handoff["peer_insights_digest"], f"{path}.peer_insights_digest"
        )
    expect_stable_id(
        handoff["attempt_lineage_id"], f"{path}.attempt_lineage_id"
    )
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
        optional={"runtime"},
    )
    source_agent_id = expect_stable_id(source["agent_id"], f"{path}.source.agent_id")
    if orchestration_state is not None and orchestration_state["run_id"] != handoff["run_id"]:
        fail(
            "orchestration state run does not match the handoff",
            f"{path}.attempt_lineage_id",
        )
    execution_authority = (
        validate_lead_takeover_authority(
            handoff["execution_authority"],
            run_id=handoff["run_id"],
            attempt_lineage_id=handoff["attempt_lineage_id"],
            source_agent_id=source_agent_id,
            orchestration_state=orchestration_state,
            path=f"{path}.execution_authority",
        )
        if "execution_authority" in handoff
        else None
    )
    assignment_id = (
        execution_authority["assignment_id"]
        if execution_authority is not None
        else source_agent_id
    )
    terminal_authority = execution_authority
    if execution_authority is None and orchestration_state is not None:
        terminal_authority = validate_handoff_terminal_segment(
            orchestration_state,
            attempt_lineage_id=handoff["attempt_lineage_id"],
            assignment_id=assignment_id,
            source_agent_id=source_agent_id,
            path=f"{path}.orchestration_authority",
        )
        if terminal_authority["executor_role"] != "specialist":
            fail(
                "ordinary handoff source is stale after ownership transferred to the Lead",
                f"{path}.source.agent_id",
            )
    assignments_by_agent = {
        assignment["agent_id"]: assignment for assignment in plan["agent_assignments"]
    }
    assignment = assignments_by_agent.get(assignment_id)
    if assignment is None:
        fail("handoff authority does not resolve to a planned assignment", f"{path}.source.agent_id")
    planned_executor = execution_authority is None
    if planned_executor:
        source_model = expect_enum(
            source["model"], f"{path}.source.model", set(MODEL_REASONING_EFFORTS)
        )
        source_effort = expect_string(source["reasoning_effort"], f"{path}.source.reasoning_effort")
    else:
        source_model, source_effort = validate_lead_runtime_provenance(source, f"{path}.source")
    source_roles = expect_string_list(source["roles"], f"{path}.source.roles", nonempty=True)
    for role_index, role in enumerate(source_roles):
        expect_enum(role, f"{path}.source.roles[{role_index}]", SPECIALIST_ROLE_VALUES)
    intake_projection = assignment_intake_projection(plan, assignment)
    if not intake_projection["case_ids"]:
        fail(
            "handoff source has no executable cases after intake gating",
            f"{path}.source.agent_id",
        )
    if (
        (planned_executor and source_model != assignment["model"])
        or (planned_executor and source_effort != assignment["reasoning_effort"])
        or set(source_roles) != set(intake_projection["roles"])
    ):
        fail(
            "handoff source model, effort, and roles must match the planned assignment after intake gating",
            f"{path}.source",
        )
    if planned_executor and source_effort not in MODEL_REASONING_EFFORTS[source_model]:
        fail(
            "handoff source reasoning effort is unsupported by its model",
            f"{path}.source.reasoning_effort",
        )
    validate_source_runtime(source, f"{path}.source", assignment if planned_executor else model_for_role("lead"))
    assigned_case_ids = set(intake_projection["case_ids"])
    cleanup_inventory_required = terminal_authority is not None and any(
        action["mutation_intent"]
        for action in build_assignment_execution_queue(
            plan, assignment_id, intake_projection["case_ids"]
        )["actions"]
    )
    execution_proof = (
        derive_handoff_execution_proof(
            orchestration_state,
            plan,
            attempt_lineage_id=handoff["attempt_lineage_id"],
            assignment_id=assignment_id,
            source_agent_id=source_agent_id,
            path=f"{path}.orchestration_authority.execution_proof",
        )
        if orchestration_state is not None
        else None
    )

    return handoff, {
        "case_ids": case_ids,
        "profiles": profiles,
        "personas": personas,
        "scope_ids": scope_ids,
        "coverage_by_id": coverage_by_id,
        "capture_mode": capture_mode,
        "capture_indexes": capture_indexes,
        "assigned_case_ids": assigned_case_ids,
        "source_roles": source_roles,
        "assignment_id": assignment_id,
        "execution_segment_id": (
            execution_authority["segment_id"]
            if execution_authority is not None
            else None
        ),
        "cleanup_artifact_id": (
            terminal_authority["cleanup_artifact_id"]
            if terminal_authority is not None
            else None
        ),
        "terminal_authority": terminal_authority,
        "execution_proof": execution_proof,
        "cleanup_inventory_required": cleanup_inventory_required,
    }


def _validate_executions(
    handoff: dict[str, Any], plan: dict[str, Any], path: str, context: dict[str, Any]
) -> tuple[dict[str, dict[str, Any]], set[str], list[dict[str, Any]], dict[str, set[str]]]:
    execution_proof = context["execution_proof"]
    proof_by_checkpoint, proof_case_ids = execution_proof_index(execution_proof)
    executions = expect_list(handoff["executions"], f"{path}.executions")
    attempt_ids: set[str] = set()
    evidence_ids: set[str] = set()
    evidence_by_case: dict[str, set[str]] = {}
    attempts_by_id: dict[str, dict[str, Any]] = {}
    execution_case_ids: set[str] = set()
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
                "segment_id",
            },
        )
        expected_segment_id = context["execution_segment_id"]
        if expected_segment_id is not None:
            if expect_stable_id(execution.get("segment_id"), f"{item_path}.segment_id") != expected_segment_id:
                fail("takeover execution must belong to the latest fenced terminal segment", f"{item_path}.segment_id")
        elif "segment_id" in execution:
            fail("execution segment_id requires explicit takeover authority", f"{item_path}.segment_id")
        attempt_id = expect_stable_id(execution["attempt_id"], f"{item_path}.attempt_id")
        if attempt_id in attempt_ids:
            fail("duplicate attempt_id within handoff", f"{item_path}.attempt_id")
        attempt_ids.add(attempt_id)
        execution_case_id = expect_stable_id(execution["case_id"], f"{item_path}.case_id")
        if execution_proof is not None and execution_case_id in execution_case_ids:
            fail(
                "execution-proof handoff permits exactly one attempt per case",
                f"{item_path}.case_id",
            )
        execution_case_ids.add(execution_case_id)
        if execution_case_id not in context["case_ids"]:
            fail("unknown case_id", f"{item_path}.case_id")
        if execution_case_id not in context["assigned_case_ids"]:
            fail("execution case is not assigned to the source agent", f"{item_path}.case_id")
        planned_owner = context["coverage_by_id"][execution_case_id]["owner"]
        if planned_owner not in context["source_roles"]:
            fail(
                "execution planned case owner must be declared by the source agent",
                f"{item_path}.case_id",
                details={
                    "case_id": execution_case_id,
                    "owner": planned_owner,
                    "source_roles": context["source_roles"],
                },
            )
        status = expect_enum(execution["status"], f"{item_path}.status", STATUS_VALUES)
        observed_at = expect_string(execution["observed_at"], f"{item_path}.observed_at")
        if not RFC3339_RE.fullmatch(observed_at):
            fail("expected an RFC 3339 timestamp", f"{item_path}.observed_at")
        if expect_stable_id(execution["browser_profile"], f"{item_path}.browser_profile") not in context["profiles"]:
            fail("unknown browser_profile", f"{item_path}.browser_profile")
        if expect_stable_id(execution["persona"], f"{item_path}.persona") not in context["personas"]:
            fail("unknown persona", f"{item_path}.persona")
        planned_variants = context["coverage_by_id"][execution_case_id]["variants"]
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
        execution_evidence, execution_evidence_ids = validate_execution_evidence(
            execution,
            execution_case_id,
            status,
            item_path,
            context,
            evidence_ids,
        )

        evidence_by_case.setdefault(execution_case_id, set()).update(execution_evidence_ids)
        planned_case = context["coverage_by_id"][execution_case_id]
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
        projected_action_results: list[dict[str, Any]] = []
        for checkpoint_index, raw_result in enumerate(checkpoint_results):
            result_path = f"{item_path}.checkpoint_results[{checkpoint_index}]"
            result = expect_object(raw_result, result_path)
            expect_keys(
                result,
                result_path,
                required={
                    "checkpoint_id",
                    "status",
                    "action_results",
                    "evidence_ids",
                },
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
            projected_action_results.extend(
                validate_checkpoint_execution_projection(
                    execution_proof,
                    proof_by_checkpoint,
                    case_id=execution_case_id,
                    checkpoint_id=checkpoint_id,
                    checkpoint_status=checkpoint_status,
                    action_results=result["action_results"],
                    evidence_ids=result_evidence_ids,
                    source_kind=step["source"]["kind"],
                    path=result_path,
                )
            )
        projected_sequences = [
            result["sequence"] for result in projected_action_results
        ]
        projected_action_ids = [
            result["action_id"] for result in projected_action_results
        ]
        projected_result_ids = [
            result["result_id"] for result in projected_action_results
        ]
        if (
            projected_sequences != sorted(projected_sequences)
            or len(projected_sequences) != len(set(projected_sequences))
            or len(projected_action_ids) != len(set(projected_action_ids))
            or len(projected_result_ids) != len(set(projected_result_ids))
        ):
            fail(
                "execution checkpoint action results must preserve one unique browser queue order",
                f"{item_path}.checkpoint_results",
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

    validate_execution_case_projection(
        execution_proof, execution_case_ids, proof_case_ids, path
    )
    return attempts_by_id, evidence_ids, cms_traces, evidence_by_case

def _validate_findings(
    handoff: dict[str, Any], plan: dict[str, Any], path: str,
    context: dict[str, Any], attempts_by_id: dict[str, dict[str, Any]],
    evidence_ids: set[str],
) -> None:
    case_ids = context["case_ids"]
    scope_ids = context["scope_ids"]
    coverage_by_id = context["coverage_by_id"]
    assigned_case_ids = context["assigned_case_ids"]
    attempt_ids = set(attempts_by_id)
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



def validate_handoff(
    value: Any,
    plan: dict[str, Any],
    path: str = "$",
    *,
    orchestration_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    validated_orchestration = (
        validate_orchestration_state(
            orchestration_state,
            "orchestration-state:$",
            expected_plan_digest=document_digest(plan),
            expected_plan=plan,
        )
        if orchestration_state is not None
        else None
    )
    handoff, context = _prepare_handoff(
        value, plan, path, validated_orchestration
    )
    attempts, evidence_ids, cms_traces, evidence_by_case = _validate_executions(handoff, plan, path, context)
    cleanup = validate_cleanup(handoff["cleanup"], f"{path}.cleanup", used_evidence_ids=evidence_ids)
    cleanup_artifact_id = context["cleanup_artifact_id"]
    if cleanup["status"] == "not-required" and context["cleanup_inventory_required"]:
        fail(
            "not-required cleanup is allowed only for a mutation-free execution queue",
            f"{path}.cleanup.status",
        )
    if (
        context["cleanup_inventory_required"]
        and cleanup_artifact_id is not None
        and cleanup_artifact_id not in {
            artifact["artifact_id"] for artifact in cleanup["artifacts"]
        }
    ):
        fail(
            "takeover cleanup does not contain its stable lineage artifact identity",
            f"{path}.cleanup.artifacts",
        )
    validate_cms_cleanup(cms_traces, cleanup, path)
    _validate_findings(handoff, plan, path, context, attempts, evidence_ids)
    from ..planning.referral_contract import validate_referrals
    validate_referrals(handoff, plan, evidence_by_case)
    if has_secret(handoff):
        fail(
            "handoff contains a secret-like value; redact the source artifact and validate again",
            path,
        )
    return handoff
