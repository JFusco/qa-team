"""Evidence-bound specialist referrals as bounded, independently runnable child runs."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

from ..core import (
    atomic_write_json, canonical_json, digest, document_digest, fail,
    read_json, seal_artifact,
)
from ..planning.compiler import compile_plan_assignments
from ..planning.intake import blocking_intake_questions, build_intake_template
from .storage import initialize_run_layout

def _write_once(path: Path, value: dict[str, Any]) -> None:
    if path.is_symlink():
        fail("referral artifact cannot be a symlink", str(path))
    if path.exists():
        if canonical_json(read_json(path)) != canonical_json(value):
            fail("referral artifact is immutable", str(path))
    else:
        atomic_write_json(path, value)


def _child_plan(parent: dict[str, Any], request: dict[str, Any], child_id: str) -> dict[str, Any]:
    """Narrow to already-authorized cases; the referral grants no new browser actions."""
    plan = deepcopy(parent)
    plan["run_id"] = child_id
    plan["referral_context"] = {
        "source_run_id": parent["run_id"],
        **{key: request[key] for key in (
            "source_assignment_id", "source_attempt_lineage_id", "source_handoff", "source_handoff_digest",
            "source_receipt_digest", "requested_role", "reason_code", "case_ids", "evidence_ids",
        )},
    }
    plan.pop("agent_assignments", None)
    plan.pop("model_capability_blocks", None)
    cases = [row for row in plan["coverage"] if row["case_id"] in request["case_ids"]]
    for case in cases:
        case["owner"] = request["requested_role"]
        for field in ("independent_from_case_ids", "depends_on_case_ids"):
            if field in case:
                case[field] = [item for item in case[field] if item in request["case_ids"]]
        if case["owner"] == "ux-accessibility":
            case["required_evidence"] = sorted(set(case["required_evidence"]) | {"accessibility"})
        else:
            case["required_evidence"] = [kind for kind in case["required_evidence"] if kind != "accessibility"]
        if case["owner"] != "cms-authoring":
            case.pop("cms_case_kind", None)
            case.pop("cms_actor_roles", None)
    plan["coverage"] = cases
    workflow_ids = {case["workflow_id"] for case in cases}
    plan["workflows"] = [row for row in plan["workflows"] if row["workflow_id"] in workflow_ids]
    contract = plan["contract"]
    contract["completion_tier"] = "focused"
    scopes = {case["scope_id"] for case in cases}
    contract["scope"] = [row for row in contract["scope"] if row["scope_id"] in scopes]
    for scope in contract["scope"]:
        scope["critical"] = any(case["critical"] and case["scope_id"] == scope["scope_id"] for case in cases)
    if request["requested_role"] != "cms-authoring":
        contract.pop("cms_authoring", None)
    contract["discovery"] = {
        "policy": "risk-triggered", "status": "not-required",
        "reasons": ["The source receipt binds this already-observed workflow and its requirements."],
        "evidence": [], "unknowns": [],
        "cleanup": {"status": "not-required", "evidence": [], "artifacts": [], "notes": "No additional discovery."},
    }
    # Browser authority stays unchanged. Publishing and code changes remain owned
    # by the parent report's existing triage/remediation pipeline.
    contract["ticketing"] = {**contract["ticketing"], "mode": "off", "max_new_tickets": 0}
    contract["ticketing"].pop("target", None)
    contract["ticketing"].pop("authorization_source", None)
    contract["remediation"] = {
        key: value for key, value in contract["remediation"].items()
        if key in {"mode", "delivery", "eligibility", "max_fix_attempts", "ticket_lifecycle", "branch_prefix"}
    }
    contract["remediation"]["mode"] = "off"
    target, safety = contract["target"], contract["safety"]
    intake = build_intake_template(
        child_id, objective=contract["objective"], base_url=target["base_url"],
        environment=target["environment"], environment_class=target["environment_class"],
        allowed_origins=target["allowed_origins"], browser_profile_id=cases[0]["variants"]["browser_profile"],
        persona_id=cases[0]["variants"]["persona"], mutation_policy=safety["mutation_policy"],
        test_data_namespace=safety["test_data_namespace"], forbidden_actions=safety["forbidden_actions"], cleanup=safety["cleanup"],
    )
    intake["discovery_boundary"] = deepcopy(parent["contract"]["intake"]["discovery_boundary"])
    for row in intake["role_assessments"]:
        row["status"] = "required" if row["role"] == request["requested_role"] else "not-needed"
        row["reasons"] = ["Role selected by a validated scoped specialist referral."]
    contract["intake"] = seal_artifact(intake)
    return compile_plan_assignments(plan)


def _requests(plan: dict[str, Any], handoffs: Any) -> list[dict[str, Any]]:
    requests = {}
    assignments = {row["agent_id"]: row for row in plan["agent_assignments"]}
    for filename, handoff in handoffs:
        source_id = handoff.get("execution_authority", {}).get("assignment_id", handoff["source"]["agent_id"])
        if not handoff.get("referrals"):
            continue
        from ..planning.referral_contract import validate_referrals
        evidence_by_case: dict[str, set[str]] = {}
        for execution in handoff["executions"]:
            evidence_by_case.setdefault(execution["case_id"], set()).update(
                item["evidence_id"] for item in execution["evidence"]
            )
        for request in validate_referrals(handoff, plan, evidence_by_case):
            request_id = digest("referral", {
                "run_id": plan["run_id"], "source_assignment_id": source_id,
                "role": request["requested_role"], "case_ids": sorted(request["case_ids"]),
            })
            entry = {
                "referral_id": request_id, "source_assignment_id": source_id,
                "source_role": assignments[source_id]["roles"][0],
                "source_attempt_lineage_id": handoff["attempt_lineage_id"],
                "source_handoff": filename, "source_handoff_digest": document_digest(handoff),
                "source_receipt_digest": document_digest(handoffs.validation_receipts[handoff["attempt_lineage_id"]]),
                **request, "case_ids": sorted(request["case_ids"]),
                "evidence_ids": sorted(request["evidence_ids"]),
            }
            if request_id in requests:
                entry["evidence_ids"] = sorted(set(entry["evidence_ids"]) | set(requests[request_id]["evidence_ids"]))
            requests[request_id] = entry
    return [requests[key] for key in sorted(requests)]


def _referral_entries(run_dir: Path, plan: dict[str, Any], handoffs: Any) -> list[dict[str, Any]]:
    record = read_json(run_dir / "run.json")
    ancestry = record["metadata"].get("referral_ancestry", [])
    policy = plan.get("referral_policy", {"max_children": 4, "max_depth": 2})
    blocked = blocking_intake_questions(plan["contract"]["intake"])
    entries = []
    for index, request in enumerate(_requests(plan, handoffs)):
        role = request["requested_role"]
        reason = None
        if index >= policy["max_children"] or len(ancestry) >= policy["max_depth"]:
            reason = "referral-limit"
        elif role in ancestry or role == request["source_role"]:
            reason = "referral-cycle"
        elif (
            blocked["roles"].get(role)
            or any(blocked["cases"].get(case_id) for case_id in request["case_ids"])
            or any(blocked["scopes"].get(case["scope_id"]) for case in plan["coverage"] if case["case_id"] in request["case_ids"])
        ):
            reason = "intake-blocked"
        elif role == "cms-authoring" and any(
            "cms_case_kind" not in row for row in plan["coverage"] if row["case_id"] in request["case_ids"]
        ):
            reason = "cms-criteria-not-authorized"
        if reason:
            entries.append({**request, "status": "blocked", "reason": reason})
        else:
            entries.append({
                **request, "child_run_id": request["referral_id"],
                "child_run_dir": str(run_dir.parent / request["referral_id"]),
                "status": "queued",
            })
    return entries


def _child_metadata(run_dir: Path, plan: dict[str, Any], request: dict[str, Any]) -> dict[str, Any]:
    ancestry = read_json(run_dir / "run.json")["metadata"].get("referral_ancestry", [])
    return {
        "parent_run_id": plan["run_id"], "parent_plan_digest": document_digest(plan),
        "referral_id": request["referral_id"], "referral_ancestry": ancestry + [request["source_role"]],
    }


def load_referral_summary(run_dir: Path, plan: dict[str, Any], accepted_handoffs: Any, *, evaluated_at: str, verify_child_report: Any = None) -> dict[str, Any]:
    """Read-only rederivation: persisted summary/status is never treated as authority."""
    from .storage import validate_run_layout

    run_dir = run_dir.resolve()
    rows = _referral_entries(run_dir, plan, accepted_handoffs)
    for entry in rows:
        if entry["status"] == "blocked":
            continue
        child = Path(entry["child_run_dir"])
        if not child.exists():
            continue
        if child.is_symlink():
            fail("referral run cannot be a symlink", str(child))
        validate_run_layout(run_dir.parents[2], entry["child_run_id"])
        if read_json(child / "run.json")["metadata"] != _child_metadata(run_dir, plan, entry):
            fail("referral lineage does not match its source", str(child))
        expected_plan = _child_plan(plan, entry, entry["child_run_id"])
        if canonical_json(read_json(child / "plan.json")) != canonical_json(expected_plan):
            fail("referral child plan differs from its scoped source", str(child / "plan.json"))
        entry["status"] = "running" if (child / "orchestration" / "state.json").exists() else "queued"
        report = read_json(child / "report.json")
        if report.get("kind") == "final-report":
            if verify_child_report is None:
                fail("referral completion requires canonical child report verification", str(child))
            expected = verify_child_report(child, evaluated_at)
            if canonical_json(report) != canonical_json(expected):
                fail("referral report differs from canonical child results", str(child / "report.json"))
            entry.update(status="completed", report_digest=document_digest(report), report=report)
    return seal_artifact({
        "kind": "referral-summary", "run_id": plan["run_id"], "plan_digest": document_digest(plan),
        "entries": rows, "pending": sum(row["status"] in {"queued", "running"} for row in rows),
        "blocked": sum(row["status"] == "blocked" for row in rows),
    })


def reconcile_referrals(run_dir: Path, plan: dict[str, Any], accepted_handoffs: Any, *, evaluated_at: str, verify_child_report: Any = None) -> dict[str, Any]:
    """Create missing child inputs once; subsequent reductions only verify authority."""
    from ..memory.lifecycle import initialize_run_learning, load_run_learning_session, recall_mapper_memory, recall_plan_memory
    from ..planning.routing import build_agent_packets, build_agent_packet_index
    from ..execution.observations import build_observation_log

    run_dir = run_dir.resolve()
    for request in _referral_entries(run_dir, plan, accepted_handoffs):
        if request["status"] == "blocked":
            continue
        child_id = request["child_run_id"]
        child_plan = _child_plan(plan, request, child_id)
        paths = initialize_run_layout(run_dir.parents[2], child_id, metadata=_child_metadata(run_dir, plan, request))
        child = paths["run_dir"]
        _write_once(child / "intake.json", child_plan["contract"]["intake"])
        _write_once(child / "plan.json", child_plan)
        if (child / "packets" / "index.json").exists():
            continue
        session = load_run_learning_session(run_dir)
        initialize_run_learning(run_dir.parents[2], child, child_id, as_of=session["as_of"], requested_mode=session["effective_mode"])
        observation_path = child / "observations" / "runtime-observations.json"
        if not observation_path.exists():
            _write_once(observation_path, build_observation_log(child_id))
        recall_mapper_memory(child, child_plan["contract"]["intake"])
        selection = recall_plan_memory(child, child_plan)
        packets = build_agent_packets(child_plan, selection)
        for packet in packets["packets"]:
            _write_once(child / "packets" / packet["assignment_id"] / "packet.json", packet)
        _write_once(child / "packets" / "index.json", build_agent_packet_index(child_plan, packets))
    summary = load_referral_summary(run_dir, plan, accepted_handoffs, evaluated_at=evaluated_at, verify_child_report=verify_child_report)
    if summary["entries"]:
        atomic_write_json(run_dir / "referrals" / "summary.json", summary)
    return summary


def load_referral_authority(run_dir: Path, plan: dict[str, Any], handoffs: Any, *, evaluated_at: str, verify_child_report: Any) -> dict[str, Any]:
    """Attach receipt-validated child findings to the parent's canonical merge input.

    Descendants enter through their own child ledger once; root coverage execution
    remains attributable to its originally compiled assignments.
    """
    from ..execution.ledger import _merge_handoff_content, load_handoffs, validate_canonical_ledger
    from ..tickets.tracking import validate_triage

    summary = load_referral_summary(run_dir, plan, handoffs, evaluated_at=evaluated_at, verify_child_report=verify_child_report)
    if summary["pending"]:
        fail("required specialist referrals must finish before parent ledger merge", str(run_dir))
    overlays = []
    for entry in summary["entries"]:
        if entry["status"] != "completed":
            continue
        child = Path(entry["child_run_dir"])
        child_plan = read_json(child / "plan.json")
        child_handoffs = load_handoffs(child / "handoffs", child_plan, run_dir=child)
        load_referral_authority(child, child_plan, child_handoffs, evaluated_at=evaluated_at, verify_child_report=verify_child_report)
        triage_path = child / "triage.json"
        triage = validate_triage(read_json(triage_path), child_plan) if triage_path.is_file() else None
        ledger = validate_canonical_ledger(read_json(child / "ledger.json"), child_plan, child_handoffs, triage)
        _, evidence, candidates = _merge_handoff_content(child_plan, child_handoffs)
        overlays.append({
            "referral_id": entry["referral_id"], "source_handoff_digest": entry["source_handoff_digest"],
            "source_receipt_digest": entry["source_receipt_digest"], "child_run_id": child_plan["run_id"],
            "child_run_dir": str(child), "child_ledger_digest": document_digest(ledger),
            "evidence": evidence, "candidates": candidates,
        })
        overlays.extend(child_handoffs.referral_results)
    handoffs.referral_results = overlays
    handoffs.referral_summary = summary
    return summary
