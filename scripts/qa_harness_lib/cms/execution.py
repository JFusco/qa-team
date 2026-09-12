"""CMS execution-trace and cleanup validation."""
from __future__ import annotations

from datetime import datetime

from typing import Any

from ..core import (
    canonical_json,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
)
from .catalog import (
    CMS_ACTOR_ROLES,
    CMS_BLOCKER_KINDS,
    _parse_timestamp,
    _phase_machine,
    load_cms_catalog,
    resolve_cms_profile,
)

__all__ = ["validate_cms_cleanup", "validate_cms_execution_trace"]


def _expected_actor_role(phase: str) -> str:
    if phase == "optional-review-complete":
        return "reviewer"
    if phase in {"publish-submitted", "publish-complete", "restore-publish-complete"}:
        return "publisher"
    return "author"


def _actor_persona(cms: dict[str, Any], role: str) -> str:
    persona = cms["actors"].get(role)
    if persona is None and role == "publisher":
        persona = cms["actors"]["author"]
    assert isinstance(persona, str)
    return persona


def _validate_publish_job(
    value: Any,
    *,
    expected_statuses: set[str],
    expected_target: dict[str, str],
    path: str,
) -> dict[str, Any]:
    job = expect_object(value, path)
    expect_keys(job, path, required={"job_id", "status", "target", "mode", "scope"})
    expect_string(job["job_id"], f"{path}.job_id")
    if job["status"] not in expected_statuses:
        fail(
            "publish job status does not match its lifecycle phase",
            f"{path}.status",
            details={"expected": sorted(expected_statuses)},
        )
    if canonical_json(expect_object(job["target"], f"{path}.target")) != canonical_json(expected_target):
        fail("publish job target does not match the exact authorized target", f"{path}.target")
    if expect_stable_id(job["mode"], f"{path}.mode") != "immediate":
        fail("scheduled publishing is forbidden", f"{path}.mode")
    if expect_stable_id(job["scope"], f"{path}.scope") != "content":
        fail("site-wide and full-republish scopes are forbidden", f"{path}.scope")
    return job


def validate_cms_execution_trace(
    execution: dict[str, Any],
    planned_case: dict[str, Any],
    plan: dict[str, Any],
    execution_evidence: dict[str, dict[str, Any]],
    path: str,
) -> dict[str, Any] | None:
    trace = execution.get("cms_trace")
    if planned_case["owner"] != "cms-authoring":
        if trace is not None:
            fail("cms_trace is allowed only for cms-authoring coverage", f"{path}.cms_trace")
        if "cms_blocker_kind" in execution:
            fail("cms_blocker_kind is allowed only for cms-authoring coverage", f"{path}.cms_blocker_kind")
        return None
    blocker_kind = execution.get("cms_blocker_kind")
    if execution["status"] == "blocked":
        if blocker_kind == "publication-authorization-missing":
            fail(
                "publication authorization is already supplied by the non-production blanket grant",
                f"{path}.cms_blocker_kind",
            )
        if blocker_kind == "publish-pending":
            fail("a pending publish is a wait state, not a CMS blocker", f"{path}.cms_blocker_kind")
        blocker_kind = expect_enum(blocker_kind, f"{path}.cms_blocker_kind", CMS_BLOCKER_KINDS)
    elif blocker_kind is not None:
        fail("cms_blocker_kind is allowed only on blocked CMS executions", f"{path}.cms_blocker_kind")
    if trace is None:
        if execution["status"] != "blocked":
            fail("completed CMS execution requires cms_trace", path)
        if blocker_kind in {"terminal-publish-failure", "restoration-failure"}:
            fail("publication and restoration blockers require a truthful cms_trace", f"{path}.cms_trace")
        return None
    catalog = load_cms_catalog()
    contract = plan["contract"]["cms_authoring"]
    resolved = resolve_cms_profile(contract["platform"], catalog=catalog)
    cms = {
        "actors": {role: contract["actors"].get(role) for role in ("author", "reviewer", "publisher")},
        "workflow": contract["workflow"],
        "publication": contract["publication"],
    }
    trace_path = f"{path}.cms_trace"
    trace = expect_object(trace, trace_path)
    expect_keys(trace, trace_path, required={"adapter_id", "refs"})
    if trace["adapter_id"] != resolved["adapter_id"]:
        fail("cms_trace adapter_id does not match the resolved CMS adapter", f"{trace_path}.adapter_id")
    expected_phases = _phase_machine(cms, planned_case["cms_case_kind"], catalog)
    affected_ref_ids = set(contract["publication"]["affected_ref_ids"])
    trace_refs: set[str] = set()
    summaries: list[dict[str, Any]] = []
    for ref_index, raw_ref_trace in enumerate(expect_list(trace["refs"], f"{trace_path}.refs", nonempty=True)):
        ref_path = f"{trace_path}.refs[{ref_index}]"
        ref_trace = expect_object(raw_ref_trace, ref_path)
        expect_keys(ref_trace, ref_path, required={"ref_id", "last_phase", "events"})
        ref_id = expect_stable_id(ref_trace["ref_id"], f"{ref_path}.ref_id")
        if ref_id in trace_refs:
            fail("duplicate CMS trace ref_id", f"{ref_path}.ref_id")
        trace_refs.add(ref_id)
        if ref_id not in affected_ref_ids:
            fail("cms_trace references content outside the publication boundary", f"{ref_path}.ref_id")
        events = expect_list(ref_trace["events"], f"{ref_path}.events", nonempty=True)
        if len(events) > len(expected_phases):
            fail("cms_trace contains more phases than the applicable state machine", f"{ref_path}.events")
        phases: list[str] = []
        timestamps: list[datetime] = []
        event_by_phase: dict[str, dict[str, Any]] = {}
        destructive_evidence: dict[str, set[str]] = {}
        first_publish_job_id: str | None = None
        terminal_failure_phase: str | None = None
        for event_index, raw_event in enumerate(events):
            event_path = f"{ref_path}.events[{event_index}]"
            event = expect_object(raw_event, event_path)
            expect_keys(event, event_path, required={"phase", "actor_role", "persona_id", "occurred_at", "revision_id", "value_digest", "evidence_ids"}, optional={"publish_job"})
            phase = expect_string(event["phase"], f"{event_path}.phase")
            if phase != expected_phases[event_index]:
                fail("cms_trace phases must be a strict prefix of the applicable state machine", f"{event_path}.phase", details={"expected": expected_phases[event_index], "received": phase})
            phases.append(phase)
            event_by_phase[phase] = event
            actor_role = expect_enum(event["actor_role"], f"{event_path}.actor_role", CMS_ACTOR_ROLES)
            expected_role = _expected_actor_role(phase)
            if actor_role != expected_role:
                fail("cms_trace phase uses the wrong actor role", f"{event_path}.actor_role", details={"expected": expected_role})
            if actor_role not in planned_case["cms_actor_roles"]:
                fail("cms_trace uses an actor role absent from planned coverage", f"{event_path}.actor_role")
            persona_id = expect_stable_id(event["persona_id"], f"{event_path}.persona_id")
            if persona_id != _actor_persona(cms, actor_role):
                fail("cms_trace persona does not match the declared actor", f"{event_path}.persona_id")
            timestamps.append(_parse_timestamp(expect_string(event["occurred_at"], f"{event_path}.occurred_at"), f"{event_path}.occurred_at"))
            expect_string(event["revision_id"], f"{event_path}.revision_id")
            expect_digest(event["value_digest"], f"{event_path}.value_digest")
            evidence_ids = expect_id_list(event["evidence_ids"], f"{event_path}.evidence_ids", nonempty=True)
            if phase != "cleanup-complete":
                unknown = sorted(set(evidence_ids) - set(execution_evidence))
                if unknown:
                    fail("CMS phase evidence must belong to its execution", f"{event_path}.evidence_ids", details=unknown)
            if phase in {"criterion-observed", "changed-render-verified", "restored-render-verified"} and not any(
                evidence_id in execution_evidence and execution_evidence[evidence_id]["kind"] in {"ui", "screenshot", "video"}
                for evidence_id in evidence_ids
            ):
                fail("CMS observation phase requires direct browser evidence", f"{event_path}.evidence_ids")
            if phase in {"draft-mutated", "publish-submitted", "original-restored", "restore-publish-complete", "draft-discarded/original-restored"}:
                destructive_evidence[phase] = set(evidence_ids)
            if phase == "publish-submitted":
                job = _validate_publish_job(
                    event.get("publish_job"),
                    expected_statuses={"submitted"},
                    expected_target=contract["publication"]["target"],
                    path=f"{event_path}.publish_job",
                )
                first_publish_job_id = job["job_id"]
            elif phase == "publish-complete":
                allowed_statuses = {catalog["publish_wait_policy"]["continue_status"]}
                if execution["status"] == "blocked":
                    allowed_statuses.update(catalog["publish_wait_policy"]["failure_statuses"])
                job = _validate_publish_job(
                    event.get("publish_job"),
                    expected_statuses=allowed_statuses,
                    expected_target=contract["publication"]["target"],
                    path=f"{event_path}.publish_job",
                )
                if job["job_id"] != first_publish_job_id:
                    fail("publish completion must bind the submitted job", f"{event_path}.publish_job.job_id")
                if job["status"] != catalog["publish_wait_policy"]["continue_status"]:
                    terminal_failure_phase = phase
            elif phase == "restore-publish-complete":
                allowed_statuses = {catalog["publish_wait_policy"]["continue_status"]}
                if execution["status"] == "blocked":
                    allowed_statuses.update(catalog["publish_wait_policy"]["failure_statuses"])
                job = _validate_publish_job(
                    event.get("publish_job"),
                    expected_statuses=allowed_statuses,
                    expected_target=contract["publication"]["target"],
                    path=f"{event_path}.publish_job",
                )
                if job["job_id"] == first_publish_job_id:
                    fail("restore publication requires a distinct publish job", f"{event_path}.publish_job.job_id")
                if job["status"] != catalog["publish_wait_policy"]["continue_status"]:
                    terminal_failure_phase = phase
            elif "publish_job" in event:
                fail("publish_job is allowed only on publication phases", f"{event_path}.publish_job")
        if any(left >= right for left, right in zip(timestamps, timestamps[1:])):
            fail("cms_trace timestamps must be strictly increasing", f"{ref_path}.events")
        last_phase = expect_string(ref_trace["last_phase"], f"{ref_path}.last_phase")
        if last_phase != phases[-1]:
            fail("cms_trace last_phase must equal its final recorded event", f"{ref_path}.last_phase")
        if execution["status"] == "blocked" and last_phase == "publish-submitted":
            fail(
                "a submitted or pending publish is a wait state, not a terminal blocker",
                f"{ref_path}.last_phase",
            )
        if terminal_failure_phase is not None and last_phase != terminal_failure_phase:
            fail(
                "CMS execution cannot continue after a terminal publish failure",
                f"{ref_path}.events",
            )
        for phase, ids in destructive_evidence.items():
            other_ids = set().union(*(values for name, values in destructive_evidence.items() if name != phase))
            reused = sorted(ids & other_ids)
            if reused:
                fail("destructive CMS phases require distinct evidence", f"{ref_path}.events", details=reused)
        original = event_by_phase.get("original-captured")
        changed = event_by_phase.get("draft-mutated")
        if original and changed and original["value_digest"] == changed["value_digest"]:
            fail("CMS changed-value digest must differ from the original", f"{ref_path}.events")
        restored = event_by_phase.get("original-restored") or event_by_phase.get("draft-discarded/original-restored")
        if original and restored and original["value_digest"] != restored["value_digest"]:
            fail("CMS restored-value digest must equal the original", f"{ref_path}.events")
        if original and changed:
            for phase in (
                "draft-mutated",
                "criterion-observed",
                "optional-review-complete",
                "publish-submitted",
                "publish-complete",
                "changed-render-verified",
            ):
                event = event_by_phase.get(phase)
                if event is not None and event["value_digest"] != changed["value_digest"]:
                    fail(
                        "CMS changed-state phases must retain the changed-value digest",
                        f"{ref_path}.events",
                        details={"phase": phase},
                    )
            for phase in (
                "original-restored",
                "draft-discarded/original-restored",
                "restore-publish-complete",
                "restored-render-verified",
                "cleanup-complete",
            ):
                event = event_by_phase.get(phase)
                if event is not None and event["value_digest"] != original["value_digest"]:
                    fail(
                        "CMS restored-state phases must retain the original-value digest",
                        f"{ref_path}.events",
                        details={"phase": phase},
                    )
        complete = phases == expected_phases
        if execution["status"] != "blocked" and not complete:
            fail("successful CMS execution must complete its entire phase machine", ref_path)
        summaries.append({
            "ref_id": ref_id,
            "last_phase": last_phase,
            "complete": complete,
            "mutated": "draft-mutated" in event_by_phase,
            "restored": restored is not None,
            "cleanup_evidence_ids": event_by_phase.get("cleanup-complete", {}).get("evidence_ids", []),
        })
    if trace_refs != affected_ref_ids:
        fail("cms_trace must cover every direct and implicit affected record", f"{trace_path}.refs", details={"expected": sorted(affected_ref_ids), "received": sorted(trace_refs)})
    return {"adapter_id": resolved["adapter_id"], "refs": summaries}


def validate_cms_cleanup(traces: list[dict[str, Any]], cleanup: dict[str, Any], path: str) -> None:
    cleanup_evidence_ids = {item["evidence_id"] for item in cleanup["evidence"]}
    for trace in traces:
        for reference in trace["refs"]:
            unknown = set(reference["cleanup_evidence_ids"]) - cleanup_evidence_ids
            if unknown:
                fail("CMS cleanup evidence must belong to handoff cleanup", f"{path}.cleanup.evidence", details=sorted(unknown))
            if reference["complete"] and cleanup["status"] != "completed":
                fail("complete CMS lifecycle requires completed cleanup", f"{path}.cleanup")
            if not reference["complete"] and reference["mutated"] and not reference["restored"] and cleanup["status"] not in {"blocked", "pending"}:
                fail("an unrestored CMS mutation must leave cleanup blocked or pending", f"{path}.cleanup.status")
