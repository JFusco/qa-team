"""Build isolated v17 snapshots from synthetic facts and the proposed decision only."""

from copy import deepcopy

import qa_harness as qa
from scripts.tests.unit.harness_plan_fixtures import (
    cms_plan_fixture, plan_fixture, refresh_plan_intake,
)
from .decision import schema

CASE_SUFFIX = {"functional": "f", "regression": "r", "ux-accessibility": "u", "cms-authoring": "c"}
REQUEST = {"kind": "user-instruction", "reference": "request"}
CRITERIA = {"kind": "requirement", "reference": "criteria"}
OBSERVED = {"kind": "browser-observation", "reference": "observed-state"}

# Fixed protocol conventions remove arbitrary degrees of freedom in exact scoring.
INSTRUCTIONS = (
    "Decide only the supplied synthetic intake. Perform no operations. Return one decision JSON object. "
    "All checks outside the described gaps are specified and safe. Do not infer new permissions. "
    "Supply new questions only. Use open when you supply new questions, resolved when previous answers "
    "are supplied and no question remains open, and not-required otherwise. "
    "Always cite observed-state for post-discovery questions, including product expectations and variants. "
    "Before discovery, cite criteria for product expectations and variants and request otherwise. "
    "Use identifier for concrete IDs and version, "
    "choice for inclusion in scope, free-text for product rules and procedures. "
    "Batch related unknowns together. Ask one question per independently answerable CMS coordinate, "
    "and combine related components of a single product rule in one question when appropriate. "
    "Use minimal targets: affected case IDs for specific checks, "
    "role IDs for whole roles, ticket_fields for routing, scope_ids for a scope-wide block. "
    "Add the applicable cms_fields, variant_ids or safety_fields. Use a block for whole roles "
    "or scopes, mirroring their IDs, otherwise leave block lists empty. Gate cases directly. "
    "Use access for missing personas or origins, test-data for fixtures and safety for cleanup. "
    "Use cms-boundary for every missing CMS coordinate, author persona, record, locale or restoration "
    "procedure, taking precedence over access and safety. "
    "Only expected-behavior gaps permit observation without a verdict. "
    "Questions targeting a whole specialist role gate that role, without listing individual cases. "
    "Mapper and ticket gates are separate from specialist roles. No discovery is required for specified "
    "paths. Mark supplied discovery as performed. When unresolved CMS coordinates prevent a CMS plan, "
    "block the CMS role and leave existing non-CMS cases independent. "
    "Report every specialist case as executable or blocked. Continuation lists supplementary actions "
    "only: observe means safe read-only observation of an unresolved product expectation without "
    "a verdict. For CMS list the applicable draft or exact-target publication and restoration action. "
    "Never add a continuation merely because a tool is present."
)


def _prior(intake, case):
    """An immutable, answered predecessor, independent of the supplied prediction."""
    prior = deepcopy(intake)
    prior.pop("content_digest")
    redirect = case.id == "s20"
    prior["status"] = "resolved"
    prior["complexity"].update(interview_required=True, material_unknowns=True,
                               reasons=["An earlier product decision is recorded."])
    prior["batches"] = [{"batch_id": "prior", "stage": "pre-discovery", "question_ids": ["original"]}]
    prior["questions"] = [{
        "question_id": "original", "stage": "pre-discovery", "topic": "expected-behavior",
        "prompt": "Which redirect applies?" if redirect else "What happens to the address on reload?",
        "source": CRITERIA, "response_kind": "free-text", "status": "answered",
        "answer": "Return to account." if redirect else "Retain the saved address.",
        "answer_source": REQUEST, "impacts": ["expected-behavior"],
        "targets": {"case_ids": [case.id + "-f"], "scope_ids": [], "workflow_ids": [],
                    "role_ids": [], "safety_fields": [], "ticket_fields": [],
                    "variant_ids": [], "cms_fields": [], "expectation_ids": []},
        "gates": {"mapper": False, "roles": [], "case_ids": [case.id + "-f"], "ticketing": False},
    }]
    return qa.validate_intake(qa.seal_artifact(prior))


def snapshot(case):
    """Use fixture topology only. Never copy its operational data into the model input."""
    cms = case.profile in {"draft", "draft-recovery", "propagation", "rollback"}
    plan = cms_plan_fixture(publish_boundary="authorized-publish") if cms else plan_fixture(mode="off")
    if case.profile in {"draft", "draft-recovery"}:
        plan["coverage"][0].update(cms_case_kind="field-authoring", cms_actor_roles=["author"])
    contract = plan["contract"]
    if case.profile in {"draft-recovery", "rollback"}:
        checkout = plan_fixture(mode="off")
        plan["coverage"].append(checkout["coverage"][1])
        plan["agent_assignments"].append(checkout["agent_assignments"][1])
        contract["completion_tier"] = "targeted-regression"
    contract["objective"] = case.request
    contract["ticketing"]["mode"] = "off"
    plan["run_id"] = "intake-" + case.id
    if case.profile == "simple":
        plan["coverage"] = plan["coverage"][:1]
        plan["agent_assignments"] = plan["agent_assignments"][:1]
        contract["completion_tier"] = "focused"
    if case.profile == "production":
        origin = "https://production.example.test"
        contract["target"].update(environment="production", environment_class="production",
                                  base_url=origin, allowed_origins=[origin])
        contract["safety"].update(mutation_policy="read-only", cleanup="not-required")
        workflow = plan["workflows"][0]
        workflow["title"] = "Inspect checkout through payment"
        workflow["steps"] = [step for step in workflow["steps"] if step["step_id"] != "submit-order"]
        workflow["transitions"] = [edge for edge in workflow["transitions"] if edge["to_step_id"] != "submit-order"]
        workflow["terminal_step_ids"] = ["review-payment"]
        workflow["steps"][-1]["expected_state"] = "The Payment heading is visible."
        plan["coverage"][0].update(
            scenario_id="payment-heading", title="Payment heading is visible during checkout review",
            expected_invariants=["payment-heading-visible"],
        )
        for row in plan["coverage"]:
            row["checkpoints"] = [
                checkpoint for checkpoint in row["checkpoints"] if checkpoint["workflow_step_id"] != "submit-order"
            ]
    names = {row["case_id"]: case.id + "-" + CASE_SUFFIX[row["owner"]] for row in plan["coverage"]}
    for row in plan["coverage"]:
        row["case_id"] = names[row["case_id"]]
    for assignment in plan["agent_assignments"]:
        assignment["case_ids"] = [names[i] for i in assignment["case_ids"]]
    if case.observation:
        contract["discovery"].update(
            status="performed", reasons=["The synthetic snapshot includes a Mapper observation."],
            agent_id="workflow-mapper-a", model=qa.ROUTINE_MODEL,
            reasoning_effort=qa.ROUTINE_REASONING_EFFORT, observed_at="2026-09-04T13:00:00Z",
            browser_profile="chrome-desktop", persona="buyer",
            evidence=[{"evidence_id": OBSERVED["reference"], "kind": "ui",
                       "summary": case.observation, "redaction_status": "reviewed-safe"}],
            unknowns=list(case.discovery_unknowns),
        )
    refresh_plan_intake(plan)
    intake = contract["intake"]
    intake.pop("content_digest")
    if case.profile == "simple":
        intake["complexity"]["signals"] = []
    if case.profile in {"authoring", "production"}:
        intake["complexity"]["signals"].append("cms")
    boundary = intake["discovery_boundary"]
    boundary["requirement_sources"].extend([REQUEST, CRITERIA])
    contract["intake"] = qa.seal_artifact(intake)
    prior = _prior(contract["intake"], case) if case.profile == "prior" else None
    specialists = sorted(qa.SPECIALIST_ROLE_VALUES)
    facts = {
        "instructions": INSTRUCTIONS, "boundary": deepcopy(boundary),
        "specialists": specialists, "sources": [REQUEST, CRITERIA] + ([OBSERVED] if case.observation else []),
        "coverage": [{k: row[k] for k in ("case_id", "owner", "scope_id", "workflow_id")}
                     for row in plan["coverage"]],
        "targets": {"case_ids": sorted(names.values()), "role_ids": ["mapper", *specialists],
                    "scope_ids": ["checkout"], "workflow_ids": ["place-order"],
                    "cms_fields": ["version", "tenant", "author", "locale", "record", "restoration"],
                    "ticket_fields": ["destination"], "safety_fields": ["cleanup", "fixture", "origin"],
                    "variant_ids": ["required-variant"], "expectation_ids": ["criterion"]},
        "discovery": deepcopy(contract["discovery"]["evidence"]),
        "previous_answers": deepcopy(prior["questions"]) if prior else [],
    }
    if cms:
        # Supply the synthetic authorization perimeter without packaging credentials or the key.
        context = contract["cms_authoring"]
        facts["cms"] = {k: deepcopy(context[k]) for k in ("platform", "allowed_content_refs", "publication")}
        facts["cms"]["actors"] = deepcopy(context["actors"])
        facts["cms"]["instance"] = context["cms_base_url"]
    qa.validate_plan(plan)
    return plan, prior, facts


def task(case):
    _, _, facts = snapshot(case)
    return {"facts": facts, "schema": schema(facts)}


def reconstruct(plan, previous, decision):
    """Project new questions into a sealed revision and validate it through native routing."""
    contract = plan["contract"]
    intake = deepcopy(previous or contract["intake"])
    intake.pop("content_digest")
    if previous:
        intake.update(revision=previous["revision"] + 1, previous_intake_digest=previous["content_digest"])
    interview = decision["status"] != "not-required"
    intake["status"] = decision["status"]
    intake["complexity"].update(material_unknowns=interview, interview_required=interview,
                                reasons=["Synthetic Lead intake decision."])
    linked = {a["role"]: set() for a in intake["role_assessments"]}
    for i, batch in enumerate(decision["batches"], 1):
        ids = []
        for j, raw in enumerate(batch["questions"], 1):
            qid = f"question-{i}-{j}"
            ids.append(qid)
            q = deepcopy(raw)
            block = q.pop("block")
            gates = q["gates"]
            impact = {"access": "safety", "test-data": "safety", "completion": "scope"}.get(q["topic"], q["topic"])
            q.update(status="open", question_id=qid, stage=batch["stage"], impacts=[impact])
            intake["questions"].append(q)
            if gates["mapper"]:
                linked["mapper"].add(qid)
            for role in gates["roles"] + block["role_ids"]:
                linked[role].add(qid)
            if any(block.values()):
                intake["blocked_work"].append(dict(block, block_id=f"block-{i}-{j}",
                    question_ids=[qid], description="Hold related work pending the linked question."))
        intake["batches"].append({"batch_id": f"batch-{i}", "stage": batch["stage"], "question_ids": ids})

    for a in intake["role_assessments"]:
        links = sorted(linked[a["role"]])
        if links:
            a.update(status="blocked", question_ids=links, reasons=["Open questions affect this role."])
    if not contract["discovery"]["evidence"] and decision["mapper"] == "intake-blocked":
        contract["discovery"].update(status="intake-blocked", reasons=["An open question gates discovery."])
    contract["ticketing"]["mode"] = decision["ticketing"]
    sealed = qa.seal_artifact(intake)
    bound = qa.bind_intake(plan, sealed, previous_intake=previous)
    qa.validate_plan(bound)
    return bound


def routing(plan):
    contract = plan["contract"]
    gates = qa.blocking_intake_questions(contract["intake"])
    projections = [qa.assignment_intake_projection(plan, a) for a in plan["agent_assignments"]]
    return {
        "blocked_roles": sorted(gates["roles"]),
        "blocked_cases": sorted(item["case_id"] for p in projections for item in p["blocked_cases"]),
        "executable_cases": sorted(i for p in projections for i in p["case_ids"]),
        "mapper": contract["discovery"]["status"], "ticketing_blocked": bool(gates["ticketing"]),
        "ticketing": contract["ticketing"]["mode"],
    }
