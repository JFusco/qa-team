#!/usr/bin/env python3
"""Deterministic public-harness drivers for the three-run learning-loop test."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from qa_harness_lib.orchestration.run_next_batch import validate_run_next_batch
from qa_harness_lib.orchestration.run_next_contract import (
    HARNESS_PATH,
    validate_run_next_action,
)

from scripts.tests.unit.test_memory_cli import (
    run_cli,
    write_json,
)
from scripts.tests.unit.test_memory_promotion import _rebind_handoff_run
from scripts.tests.unit.harness_result_fixtures import (
    handoff_fixture,
    supporting_handoffs,
    triage_fixture,
)
from scripts.tests.unit.harness_browser_fixtures import (
    attachment_lease_observation,
    bootstrap_observation,
    browser_binding_attestation,
    browser_binding_revocation,
)
from scripts.tests.unit.memory_promotion_fixtures import (
    _passing_functional_handoff,
)


SOURCE_ASSIGNMENT_ID = "functional-a"
TARGET_ASSIGNMENT_ID = "regression-a"


_ACTION_SUBCOMMANDS = {
    "intake-required": "validate",
    "plan-required": "agent-packets",
    "packet-generation-required": "agent-packets",
    "orchestration-setup-required": "run-next",
    "browser-bootstrap-observation-required": "browser-bootstrap-preflight",
    "browser-bootstrap-preflight-required": "browser-bootstrap-preflight",
    "orchestration-init-required": "orchestration-init",
    "orchestration-schedule-required": "orchestration-schedule-ready",
    "browser-binding-open-required": "browser-binding-attest",
    "browser-binding-revocation-required": "browser-binding-revoke",
    "claim-request-required": "browser-claim-event",
    "claim-grant-required": "browser-claim-event",
    "claim-accept-required": "browser-claim-event",
    "browser-attachment-lease-required": "browser-attachment-lease",
    "browser-attachment-lease-renewal-required": "browser-attachment-lease",
    "browser-call-start-required": "browser-call-start",
    "browser-call-result-required": "browser-call-complete",
    "release-request-required": "browser-claim-event",
    "release-confirm-required": "browser-claim-event",
    "handoff-required": "validate",
    "handoff-validation-required": "validate",
    "ledger-merge-required": "merge",
    "feedback-seal-required": "learning-feedback",
    "manifest-generation-required": "manifest",
    "finalization-required": "finalize",
    "memory-review-approval-required": "memory-review",
    "memory-review-required": "memory-review",
}


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _run_ok(*arguments: str) -> list[dict]:
    code, output, error = run_cli(*arguments)
    if code != qh.EXIT_OK:
        raise AssertionError({"exit_code": code, "stdout": output, "stderr": error})
    return output


def _orchestration_setup(plan: dict) -> dict:
    return {
        "lead_agent_id": "lead",
        "lead": qh.build_agent_identity("lead", "lead"),
        "browser_resources": [
            {
                "resource_id": f"browser-{assignment['agent_id']}",
                "browser_id": "chrome",
                "tab_id": f"tab-{assignment['agent_id']}",
                "tab_id_source": "provider-tab-id",
                "browser_identity": {
                    "browser_family": "chrome",
                    "profile_name": "QA",
                    "extension_instance_id": f"extension-{assignment['agent_id']}",
                },
                "session_aliases": [{
                    "agent_id": assignment["agent_id"],
                    "session_browser_id": assignment["agent_id"],
                }],
                "authentication_state_id": f"auth-{assignment['agent_id']}",
                "allowed_origins": ["https://staging.example.test"],
                "capture_capability": "available",
            }
            for assignment in plan["agent_assignments"]
        ],
        "assignments": [
            {
                "assignment_id": assignment["agent_id"],
                "title": assignment["title"],
                "roster_slot": assignment["roster_slot"],
                "task_label": assignment["task_label"],
                "role": assignment["roles"][0],
                "browser_resource_id": f"browser-{assignment['agent_id']}",
                "authentication_state_id": f"auth-{assignment['agent_id']}",
                "mutation_keys": [f"record-{assignment['agent_id']}"],
                "namespace_keys": [f"namespace-{assignment['agent_id']}"],
                "depends_on_assignment_ids": [],
                "execution_wave": 0,
            }
            for assignment in plan["agent_assignments"]
        ],
    }


def _claim_event(
    run_dir: Path, assignment_id: str, claim_id: str, event_type: str
) -> list[dict]:
    return _run_ok(
        "browser-claim-event",
        "--run-dir",
        str(run_dir),
        "--event-type",
        event_type,
        "--assignment-id",
        assignment_id,
        "--claim-id",
        claim_id,
    )


def _finish_assignment(
    run_dir: Path,
    root: Path,
    assignment_id: str,
    *,
    claim_requested: bool = False,
) -> None:
    """Drive one assignment through the public fenced browser state machine."""

    fixture_handoffs = {
        handoff["source"]["agent_id"]: handoff
        for _, handoff in supporting_handoffs()
    }
    source_handoff = handoff_fixture()
    fixture_handoffs[source_handoff["source"]["agent_id"]] = source_handoff
    expected_handoff = fixture_handoffs[assignment_id]

    claim_id = f"claim-{assignment_id}"
    if not claim_requested:
        plan = _read(run_dir / "plan.json")
        assignment = next(
            item
            for item in plan["agent_assignments"]
            if item["agent_id"] == assignment_id
        )
        dependencies = set(
            assignment["knowledge_depends_on_assignment_ids"]
        )
        if dependencies:
            predecessor_handoffs = [
                _read(path)
                for path in sorted((run_dir / "handoffs").glob("*.json"))
                if _read(path)["source"]["agent_id"] in dependencies
            ]
            if {
                handoff["source"]["agent_id"]
                for handoff in predecessor_handoffs
            } != dependencies:
                raise AssertionError(
                    "dependent fixture claim requires every predecessor handoff"
                )
            evaluated_at = max(
                execution["observed_at"]
                for handoff in predecessor_handoffs
                for execution in handoff["executions"]
            )
            _run_ok(
                "learning-peer-insights",
                "--run-dir",
                str(run_dir),
                "--plan",
                str(run_dir / "plan.json"),
                "--target-assignment-id",
                assignment_id,
                "--evaluated-at",
                evaluated_at,
            )
        _claim_event(run_dir, assignment_id, claim_id, "claim-requested")
    _claim_event(run_dir, assignment_id, claim_id, "claim-granted")
    _claim_event(run_dir, assignment_id, claim_id, "claim-accepted")

    packet = _read(run_dir / "packets" / assignment_id / "packet.json")
    lease_at = max(
        execution["observed_at"] for execution in expected_handoff["executions"]
    )
    lease_state = _read(run_dir / "orchestration" / "state.json")
    lease_input = qh.attachment_lease_input_path(
        run_dir, lease_state, assignment_id
    )
    qh.atomic_write_json(
        lease_input,
        attachment_lease_observation(
            lease_state, assignment_id, issued_at=lease_at
        ),
    )
    _run_ok(
        "browser-attachment-lease", "--run-dir", str(run_dir),
        "--input", str(lease_input), "--evaluated-at", lease_at,
    )
    for action in packet["execution_queue"]["actions"]:
        started = _run_ok(
            "browser-call-start",
            "--run-dir",
            str(run_dir),
            "--action-id",
            action["action_id"],
            "--evaluated-at",
            lease_at,
        )
        call_id = started[0]["call_id"]
        checkpoint = next(
            (
                row
                for execution in expected_handoff["executions"]
                if execution["case_id"] == action["case_id"]
                for row in execution["checkpoint_results"]
                if row["checkpoint_id"] == action["checkpoint_id"]
            ),
            None,
        )
        observed = action["expected"]
        if checkpoint is not None and checkpoint["status"] == "fail":
            expected_value = action["expected"]["value"]
            observed = {
                "predicate": action["expected"]["predicate"],
                "value": (
                    not expected_value
                    if isinstance(expected_value, bool)
                    else expected_value + 1
                    if isinstance(expected_value, int)
                    else f"{expected_value}-mismatch"
                ),
            }
        result = {
            "call_id": call_id,
            "executor_agent_id": assignment_id,
            "executor_role": "specialist",
            "executor": {
                "agent_id": assignment_id,
                "title": packet["title"],
                "role": packet["roles"][0],
            },
            "status": "completed",
            "mutation_outcome": (
                "applied" if action["mutation_intent"] else "not-applicable"
            ),
            "observed": observed,
            "evidence_ids": (
                [] if checkpoint is None else sorted(checkpoint["evidence_ids"])
            ),
        }
        if action["action"] == "accessibility-readiness":
            result["accessibility"] = {
                "browser_id": "chrome",
                "tab_id": f"tab-{assignment_id}",
                "session_browser_id": assignment_id,
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "readable",
            }
        result_path = write_json(root / f"{call_id}-result.json", result)
        _run_ok(
            "browser-call-complete",
            "--run-dir",
            str(run_dir),
            "--input",
            str(result_path),
        )
    _claim_event(run_dir, assignment_id, claim_id, "release-requested")
    _claim_event(run_dir, assignment_id, claim_id, "release-confirmed")


def _bind_handoff_to_run(
    raw: dict,
    *,
    run_id: str,
    plan: dict,
    packet: dict,
    state: dict,
    peer_insights_digest: str | None = None,
    observed_at: str | None = None,
) -> dict:
    handoff = _rebind_handoff_run(raw, run_id)
    for execution in handoff["executions"]:
        for checkpoint in execution["checkpoint_results"]:
            checkpoint["evidence_ids"] = sorted(checkpoint["evidence_ids"])
    if observed_at is not None:
        for execution in handoff["executions"]:
            execution["observed_at"] = observed_at
    handoff["packet_digest"] = packet["content_digest"]
    handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
    proof = qh.derive_handoff_execution_proof(
        state,
        plan,
        attempt_lineage_id=packet["attempt_lineage_id"],
        assignment_id=packet["assignment_id"],
        source_agent_id=handoff["source"]["agent_id"],
    )
    for execution in handoff["executions"]:
        for checkpoint in execution["checkpoint_results"]:
            checkpoint["action_results"] = [
                row
                for row in proof["action_results"]
                if row["case_id"] == execution["case_id"]
                and row["checkpoint_id"] == checkpoint["checkpoint_id"]
            ]
    lineage = next(
        item
        for item in state["attempt_lineages"]
        if item["assignment_id"] == packet["assignment_id"]
    )
    accepted_peer_digest = lineage.get("peer_insights_digest")
    if (
        peer_insights_digest is not None
        and peer_insights_digest != accepted_peer_digest
    ):
        raise AssertionError("handoff peer digest differs from accepted lineage")
    cleanup_id = lineage["cleanup_artifact_id"]
    if handoff["cleanup"]["artifacts"]:
        handoff["cleanup"]["artifacts"][0]["artifact_id"] = cleanup_id
    else:
        handoff["cleanup"]["artifacts"].append(
            {
                "artifact_id": cleanup_id,
                "kind": "application-draft",
                "ownership": "current-run",
                "disposition": "discarded",
                "evidence_ids": [
                    handoff["cleanup"]["evidence"][0]["evidence_id"]
                ],
            }
        )
    if accepted_peer_digest is not None:
        handoff["peer_insights_digest"] = accepted_peer_digest
    return handoff


def _validate_handoff(
    run_dir: Path, plan_path: Path, handoff_path: Path, lineage_id: str
) -> dict:
    receipt_path = (
        run_dir
        / "orchestration"
        / "handoff-validations"
        / f"{lineage_id}.specialist.json"
    )
    _run_ok(
        "validate",
        "--kind",
        "handoff",
        "--input",
        str(handoff_path),
        "--plan",
        str(plan_path),
        "--run-dir",
        str(run_dir),
        "--receipt-out",
        str(receipt_path),
    )
    return _read(receipt_path)


def _run_handoffs(*, functional_pass: bool) -> dict[str, dict[str, Any]]:
    functional = (
        _passing_functional_handoff()
        if functional_pass
        else handoff_fixture()
    )
    return {
        handoff["source"]["agent_id"]: handoff
        for _, handoff in [
            ("functional.json", functional),
            *supporting_handoffs(),
        ]
    }


def _run_triage(plan: dict[str, Any], *, functional_pass: bool) -> dict[str, Any]:
    triage = (
        {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "triage",
            "run_id": plan["run_id"],
            "decisions": [],
        }
        if functional_pass
        else triage_fixture()
    )
    triage["run_id"] = plan["run_id"]
    return triage


def _browser_result_input(
    run_dir: Path,
    action: dict[str, Any],
    fixture_handoffs: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    assignment_id = action["assignment"]["assignment_id"]
    expected_handoff = fixture_handoffs[assignment_id]
    execution_action = action["execution_action"]
    state = _read(run_dir / "orchestration" / "state.json")
    before = next(
        row["before"]
        for row in state["browser_calls"]
        if "after" not in row
    )
    if before["execution_action"] != execution_action:
        raise AssertionError("run-next result request differs from the open browser call")
    checkpoint = next(
        (
            row
            for execution in expected_handoff["executions"]
            if execution["case_id"] == execution_action["case_id"]
            for row in execution["checkpoint_results"]
            if row["checkpoint_id"] == execution_action["checkpoint_id"]
        ),
        None,
    )
    observed = execution_action["expected"]
    if checkpoint is not None and checkpoint["status"] == "fail":
        expected_value = execution_action["expected"]["value"]
        observed = {
            "predicate": execution_action["expected"]["predicate"],
            "value": (
                not expected_value
                if isinstance(expected_value, bool)
                else expected_value + 1
                if isinstance(expected_value, int)
                else f"{expected_value}-mismatch"
            ),
        }
    result = {
        "call_id": before["call_id"],
        "executor_agent_id": action["required_actor"]["agent_id"],
        "executor_role": "specialist",
        "executor": action["required_actor"],
        "status": "completed",
        "mutation_outcome": (
            "applied" if execution_action["mutation_intent"] else "not-applicable"
        ),
        "observed": observed,
        "evidence_ids": (
            [] if checkpoint is None else sorted(checkpoint["evidence_ids"])
        ),
    }
    if execution_action["action"] == "accessibility-readiness":
        setup = _read(run_dir / "orchestration" / "setup.json")
        assignment = next(
            row
            for row in setup["assignments"]
            if row["assignment_id"] == assignment_id
        )
        resource = next(
            row
            for row in setup["browser_resources"]
            if row["resource_id"] == assignment["browser_resource_id"]
        )
        alias = next(
            row
            for row in resource["session_aliases"]
            if row["agent_id"] == assignment_id
        )
        result["accessibility"] = {
            "browser_id": resource["browser_id"],
            "tab_id": resource["tab_id"],
            "session_browser_id": alias["session_browser_id"],
            "origin": resource["allowed_origins"][0],
            "surface_kind": "document",
            "readable": True,
            "attributable": True,
            "control_plane_only": True,
            "summary": "readable",
        }
    return result


def _review_approval_input(
    run_dir: Path, *, evaluated_at: str
) -> dict[str, Any]:
    session = _read(run_dir / "learning" / "session.json")
    queue = _read(run_dir / "learning" / "review-queue.json")
    return qh.seal_artifact(
        {
            "schema_version": qh.MEMORY_SCHEMA_VERSION,
            "kind": "memory-review-approval",
            "run_id": queue["run_id"],
            "session_digest": session["content_digest"],
            "review_queue_digest": queue["content_digest"],
            "candidates_digest": queue["candidates_digest"],
            "expected_catalog_digest": queue["catalog_digest"],
            "evaluated_at": evaluated_at,
            "decisions": [
                {
                    "candidate_id": row["candidate_id"],
                    "candidate_digest": row["candidate_digest"],
                    "decision": "reject",
                    "details": {
                        "owner": "qa-lead",
                        "rationale": "The deterministic E2E keeps review-only candidates out of shared memory.",
                    },
                }
                for row in queue["held"]
            ],
        }
    )


def _input_for_action(
    *,
    run_dir: Path,
    plan: dict[str, Any],
    action: dict[str, Any],
    evaluated_at: str,
    fixture_handoffs: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    reason = action["reason_code"]
    if reason == "intake-required":
        return plan["contract"]["intake"]
    if reason == "plan-required":
        return plan
    if reason == "orchestration-setup-required":
        return _orchestration_setup(plan)
    if reason == "browser-bootstrap-observation-required":
        return bootstrap_observation(
            plan, _read(run_dir / "orchestration" / "setup.json")
        )
    if reason == "browser-binding-open-required":
        return browser_binding_attestation(
            _read(run_dir / "orchestration" / "state.json"),
            action["assignment"]["assignment_id"],
            observed_at=evaluated_at,
        )
    if reason == "browser-binding-revocation-required":
        return browser_binding_revocation(
            _read(run_dir / "orchestration" / "state.json"),
            action["assignment"]["assignment_id"],
            observed_at=evaluated_at,
        )
    if reason in {
        "browser-attachment-lease-required",
        "browser-attachment-lease-renewal-required",
    }:
        state = _read(run_dir / "orchestration" / "state.json")
        return attachment_lease_observation(
            state,
            action["assignment"]["assignment_id"],
            issued_at=evaluated_at,
        )
    if reason == "browser-call-result-required":
        return _browser_result_input(run_dir, action, fixture_handoffs)
    if reason == "handoff-required":
        assignment_id = action["assignment"]["assignment_id"]
        packet = _read(
            run_dir / "packets" / assignment_id / "packet.json"
        )
        return _bind_handoff_to_run(
            fixture_handoffs[assignment_id],
            run_id=plan["run_id"],
            plan=plan,
            packet=packet,
            state=_read(run_dir / "orchestration" / "state.json"),
            observed_at=evaluated_at,
        )
    if reason == "memory-review-approval-required":
        return _review_approval_input(run_dir, evaluated_at=evaluated_at)
    raise AssertionError(f"unhandled run-next input contract: {reason}")


def _validate_emitted_action(
    action: dict[str, Any], *, run_dir: Path, evaluated_at: str
) -> dict[str, Any]:
    validated = validate_run_next_action(action)
    if validated != action:
        raise AssertionError("run-next validation changed the emitted action")
    if action["run_id"] != run_dir.name:
        raise AssertionError("run-next action targets a different run")
    if action["evaluated_at"] != evaluated_at:
        raise AssertionError("run-next action changed evaluated_at")
    if action["action_kind"] == "complete":
        if action["command"] is not None or action["argv"]:
            raise AssertionError("terminal run-next action must not be executable")
        return action
    expected_subcommand = _ACTION_SUBCOMMANDS.get(action["reason_code"])
    if expected_subcommand is None:
        raise AssertionError(
            f"unhandled run-next command contract: {action['reason_code']}"
        )
    if action["command"] != "python3":
        raise AssertionError("run-next executable must use the canonical Python command")
    if action["argv"][:2] != [HARNESS_PATH, expected_subcommand]:
        raise AssertionError(
            {
                "reason": action["reason_code"],
                "expected": [HARNESS_PATH, expected_subcommand],
                "received": action["argv"][:2],
            }
        )
    if action["action_kind"] == "input-required":
        required = action["required_input"]
        if required is None or required["path"] not in action["paths"].values():
            raise AssertionError("input-required action did not name its exact input path")
    elif action["required_input"] is not None:
        raise AssertionError("automatic run-next action unexpectedly requires input")
    return action


def _validate_emitted_batch(
    value: dict[str, Any], *, run_dir: Path, evaluated_at: str
) -> dict[str, Any]:
    batch = validate_run_next_batch(value)
    if batch != value:
        raise AssertionError("run-next batch validation changed the emitted envelope")
    if batch["run_id"] != run_dir.name:
        raise AssertionError("run-next batch targets a different run")
    if batch["evaluated_at"] != evaluated_at:
        raise AssertionError("run-next batch changed evaluated_at")
    return batch


def _execute_emitted_action(action: dict[str, Any]) -> list[dict[str, Any]]:
    code, output, errors = run_cli(*action["argv"][1:])
    expected_codes = (
        {qh.FINAL_PASS, qh.FINAL_PASS_WITH_ISSUES, qh.FINAL_FAIL}
        if action["argv"][1] == "finalize"
        else {qh.EXIT_OK}
    )
    if code not in expected_codes:
        raise AssertionError(
            {
                "reason": action["reason_code"],
                "argv": action["argv"],
                "exit_code": code,
                "stdout": output,
                "stderr": errors,
            }
        )
    return output


def drive_run_next_learning_run(
    workspace: Path,
    plan: dict[str, Any],
    *,
    as_of: str,
    evaluated_at: str,
    functional_pass: bool,
) -> dict[str, Any]:
    """Drive a complete run only through repeated sealed ``run-next`` actions."""

    initialized = _run_ok(
        "init-run",
        "--workspace-root",
        str(workspace),
        "--run-id",
        plan["run_id"],
        "--as-of",
        as_of,
    )[-1]
    run_dir = Path(initialized["run_dir"])
    qh.atomic_write_json(
        run_dir / "triage.json",
        _run_triage(plan, functional_pass=functional_pass),
    )
    fixture_handoffs = _run_handoffs(functional_pass=functional_pass)
    actions: list[dict[str, Any]] = []
    batches: list[dict[str, Any]] = []
    action_states: dict[str, dict[str, Any]] = {}
    for _ in range(160):
        output = _run_ok(
            "run-next",
            "--run-dir",
            str(run_dir),
            "--evaluated-at",
            evaluated_at,
        )
        if len(output) != 1:
            raise AssertionError("run-next must emit exactly one batch envelope")
        batch = _validate_emitted_batch(
            output[0], run_dir=run_dir, evaluated_at=evaluated_at
        )
        batches.append(batch)
        if not batch["actions"]:
            raise AssertionError(
                f"run-next stopped with empty {batch['disposition']} disposition"
            )
        for emitted in batch["actions"]:
            action = _validate_emitted_action(
                emitted, run_dir=run_dir, evaluated_at=evaluated_at
            )
            actions.append(action)
            state_path = run_dir / "orchestration" / "state.json"
            if state_path.is_file():
                action_states[action["action_id"]] = _read(state_path)
            if action["action_kind"] == "complete":
                continue
            if action["action_kind"] == "input-required":
                value = _input_for_action(
                    run_dir=run_dir,
                    plan=plan,
                    action=action,
                    evaluated_at=evaluated_at,
                    fixture_handoffs=fixture_handoffs,
                )
                missing = set(action["required_input"]["required_fields"]) - set(value)
                if missing:
                    raise AssertionError(
                        {
                            "reason": action["reason_code"],
                            "missing_required_fields": sorted(missing),
                        }
                    )
                qh.atomic_write_json(Path(action["required_input"]["path"]), value)
            _execute_emitted_action(action)
        if batch["disposition"] == "complete":
            return {
                "run_dir": run_dir,
                "plan": run_dir / "plan.json",
                "ledger": run_dir / "ledger.json",
                "handoffs_dir": run_dir / "handoffs",
                "triage": run_dir / "triage.json",
                "manifest": run_dir / "tickets" / "manifest.json",
                "report": run_dir / "report.json",
                "report_value": _read(run_dir / "report.json"),
                "actions": actions,
                "batches": batches,
                "action_states": action_states,
            }
    raise AssertionError("run-next did not settle within 160 reducer decisions")
