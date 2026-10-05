#!/usr/bin/env python3
"""Focused CLI and persistence coverage for QA orchestration."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.constants import SCHEMA_VERSION, SKILL_VERSION
from qa_harness_lib.core import (
    HarnessError,
    atomic_write_json,
    build_agent_identity,
    seal_artifact,
)
from qa_harness_lib.orchestration import (
    attachment_lease_input_path,
    build_assignment_lanes,
    initialize_reference_set_layout,
    initialize_run_layout,
    persist_browser_call_after,
    persist_browser_call_before,
    validate_handoff_terminal_segment,
    validate_orchestration_state,
)
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_execution_fixtures import (
    bind_handoff_action_results,
    reserve_ready_assignment,
)
from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attachment_lease_observation,
    bootstrap_observation,
    browser_binding_attestation,
    browser_binding_revocation,
    attest_fixture_browser_binding,
)
from scripts.tests.unit.harness_result_fixtures import handoff_fixture
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.test_orchestration_contract import (
    ASSIGNMENT_ID,
    LEAD_ID,
    PLAN_DIGEST,
    RUN_ID,
    LINEAGE_ID,
    OrchestrationFixtures,
    RecoveryAndReducerTests,
)
from scripts.tests.unit.test_run_next import materialize_unstarted_run
from scripts.tests.unit.run_next_test_fixtures import single_run_next_action


class OrchestrationCliPersistenceTests(unittest.TestCase, OrchestrationFixtures):
    def _schedule_and_bind(self, run_dir: Path, assignment_id: str) -> None:
        state_path = run_dir / "orchestration" / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        code, _, errors = run_cli(
            "orchestration-schedule-ready",
            "--run-dir", str(run_dir),
            "--expected-state-digest", state["content_digest"],
        )
        self.assertEqual(0, code, errors)
        state = json.loads(state_path.read_text(encoding="utf-8"))
        input_path = (
            run_dir / "orchestration" / "inputs"
            / f"{assignment_id}.browser-binding-attestation.json"
        )
        atomic_write_json(
            input_path,
            browser_binding_attestation(state, assignment_id),
        )
        code, _, errors = run_cli(
            "browser-binding-attest",
            "--run-dir", str(run_dir),
            "--input", str(input_path),
        )
        self.assertEqual(0, code, errors)

    def _revoke_completed_binding(
        self, run_dir: Path, assignment_id: str
    ) -> None:
        state = json.loads(
            (run_dir / "orchestration" / "state.json").read_text(
                encoding="utf-8"
            )
        )
        input_path = (
            run_dir / "orchestration" / "inputs"
            / f"{assignment_id}.browser-binding-revocation.json"
        )
        atomic_write_json(
            input_path,
            browser_binding_revocation(state, assignment_id),
        )
        code, _, errors = run_cli(
            "browser-binding-revoke",
            "--run-dir", str(run_dir),
            "--input", str(input_path),
        )
        self.assertEqual(0, code, errors)

    def test_cli_rejects_empty_evidence_then_records_empty_value_observation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _ = materialize_unstarted_run(Path(temporary))
            assignment_id = "functional-a"
            claim_id = "claim-functional-a"
            self._schedule_and_bind(run_dir, assignment_id)
            for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
                code, _, errors = run_cli(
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
                self.assertEqual(0, code, errors)

            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            lease_input = attachment_lease_input_path(
                run_dir,
                state,
                assignment_id,
            )
            atomic_write_json(
                lease_input,
                attachment_lease_observation(state, assignment_id),
            )
            code, _, errors = run_cli(
                "browser-attachment-lease",
                "--run-dir",
                str(run_dir),
                "--input",
                str(lease_input),
                "--evaluated-at",
                LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)

            packet = json.loads(
                (run_dir / "packets" / assignment_id / "packet.json").read_text(
                    encoding="utf-8"
                )
            )
            readiness, action = packet["execution_queue"]["actions"][:2]
            code, output, errors = run_cli(
                "browser-call-start",
                "--run-dir",
                str(run_dir),
                "--action-id",
                readiness["action_id"],
                "--evaluated-at",
                LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            before = state["browser_calls"][-1]["before"]
            readiness_result = write_json(
                Path(temporary) / "readiness-result.json",
                {
                    "call_id": output[0]["call_id"],
                    "executor_agent_id": before["executor_agent_id"],
                    "executor_role": before["executor_role"],
                    "executor": before["executor"],
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "observed": readiness["expected"],
                    "evidence_ids": [],
                    "accessibility": {
                        "browser_id": before["browser_id"],
                        "tab_id": before["tab_id"],
                        "session_browser_id": before["session_browser_id"],
                        "origin": "https://staging.example.test",
                        "surface_kind": "document",
                        "readable": True,
                        "attributable": True,
                        "control_plane_only": True,
                        "summary": "readable",
                    },
                },
            )
            code, _, errors = run_cli(
                "browser-call-complete",
                "--run-dir",
                str(run_dir),
                "--input",
                str(readiness_result),
            )
            self.assertEqual(0, code, errors)

            code, output, errors = run_cli(
                "browser-call-start",
                "--run-dir",
                str(run_dir),
                "--action-id",
                action["action_id"],
                "--evaluated-at",
                LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            before = state["browser_calls"][-1]["before"]
            cleared_result = write_json(
                Path(temporary) / "cleared-result.json",
                {
                    "call_id": output[0]["call_id"],
                    "executor_agent_id": before["executor_agent_id"],
                    "executor_role": before["executor_role"],
                    "executor": before["executor"],
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "observed": {"predicate": "value-equals", "value": ""},
                    "evidence_ids": [],
                },
            )
            original_bytes = state_path.read_bytes()
            before_path = Path(output[0]["before_sidecar"])
            original_sidecars = {path: path.read_bytes() for path in before_path.parent.iterdir() if path.is_file()}
            lane = next(item for item in state["assignment_lanes"] if item["assignment_id"] == assignment_id)
            guards = (
                "--expected-lane-revision", str(lane["revision"]),
                "--expected-lane-digest", qh.assignment_lane_authority_digest(state, assignment_id),
            )
            code, _, errors = run_cli(
                "browser-call-complete",
                "--run-dir",
                str(run_dir),
                "--input",
                str(cleared_result),
                *guards,
            )
            self.assertEqual(qh.EXIT_VALIDATION, code, errors)
            self.assertEqual("browser-call-result:$.evidence_ids", errors[0]["error"]["path"])
            self.assertEqual(original_bytes, state_path.read_bytes())
            self.assertEqual(original_sidecars, {path: path.read_bytes() for path in before_path.parent.iterdir() if path.is_file()})
            self.assertEqual(before["call_id"], lane["open_call_id"])
            self.assertNotIn("after", qh.read_json(state_path)["browser_calls"][-1])

            # Persist a sanitized observation and resubmit the same call/guards.
            write_json(run_dir / "observations" / "cleared-field.json", {
                "evidence_id": "ev-cleared-field", "kind": "ui",
                "redaction_status": "reviewed-safe",
                "summary": "The observed field value is empty.",
            })
            corrected = qh.read_json(cleared_result)
            corrected["evidence_ids"] = ["ev-cleared-field"]
            write_json(cleared_result, corrected)
            code, completed, errors = run_cli(
                "browser-call-complete", "--run-dir", str(run_dir),
                "--input", str(cleared_result), *guards,
            )
            self.assertEqual(0, code, errors)
            self.assertTrue(Path(completed[0]["after_sidecar"]).is_file())
            state = json.loads(state_path.read_text(encoding="utf-8"))
            after = state["browser_calls"][-1]["after"]
            self.assertEqual(before["call_id"], after["call_id"])
            self.assertEqual(["ev-cleared-field"], after["evidence_ids"])
            self.assertEqual(
                {"predicate": "value-equals", "value": ""},
                after["observed"],
            )
            self.assertEqual("mismatched", after["expectation_outcome"])

    def test_cli_records_absent_text_and_distinguishes_absent_from_empty_value(self) -> None:
        # Gap: valid host absence failed completion; absent and empty must differ.
        cases = {
            "absent-text": ("assert-text", "text-equals", "Required heading", False, "mismatched"),
            "absent-empty-value": ("click", "value-equals", "", False, "mismatched"),
            "existing-empty-value": ("click", "value-equals", "", True, "matched"),
        }
        for name, (action_kind, predicate, expected, present, outcome) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as temporary:
                plan = plan_fixture(mode="off")
                operation = plan["workflows"][0]["steps"][0]["execution"][0]
                operation.update(
                    action=action_kind, target={"kind": "css", "value": "#requested"},
                    parameters={"value": expected} if action_kind == "assert-text" else {},
                    expected={"predicate": predicate, "value": expected},
                )
                with patch("scripts.tests.unit.test_run_next.learning_plan", return_value=qh.validate_plan(plan)):
                    run_dir, _ = materialize_unstarted_run(Path(temporary))
                assignment_id = "functional-a"
                self._schedule_and_bind(run_dir, assignment_id)
                for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
                    code, _, errors = run_cli(
                        "browser-claim-event", "--run-dir", str(run_dir),
                        "--event-type", event_type, "--assignment-id", assignment_id,
                        "--claim-id", "claim-functional-a",
                    )
                    self.assertEqual(0, code, errors)
                state_path = run_dir / "orchestration/state.json"
                state = qh.read_json(state_path)
                lease_input = attachment_lease_input_path(run_dir, state, assignment_id)
                atomic_write_json(lease_input, attachment_lease_observation(state, assignment_id))
                code, _, errors = run_cli(
                    "browser-attachment-lease", "--run-dir", str(run_dir),
                    "--input", str(lease_input), "--evaluated-at", LEASE_EVALUATED_AT,
                )
                self.assertEqual(0, code, errors)
                packet = qh.read_json(run_dir / "packets" / assignment_id / "packet.json")
                for action in packet["execution_queue"]["actions"][:2]:
                    code, started, errors = run_cli(
                        "browser-call-start", "--run-dir", str(run_dir),
                        "--action-id", action["action_id"], "--evaluated-at", LEASE_EVALUATED_AT,
                    )
                    self.assertEqual(0, code, errors)
                    state = qh.read_json(state_path)
                    before = state["browser_calls"][-1]["before"]
                    readiness = action["action"] == "accessibility-readiness"
                    observed = (action["expected"] if readiness else
                                {"predicate": predicate, "value": "", **({} if present else {"present": False})})
                    result = {
                        "call_id": started[0]["call_id"],
                        **{key: before[key] for key in ("executor", "executor_agent_id", "executor_role")},
                        "status": "completed", "mutation_outcome": "not-applicable",
                        "observed": observed, "evidence_ids": [] if readiness else ["ev-observed-target"],
                    }
                    if readiness:
                        result["accessibility"] = {
                            "browser_id": before["browser_id"], "tab_id": before["tab_id"],
                            "session_browser_id": before["session_browser_id"],
                            "origin": "https://staging.example.test", "surface_kind": "document",
                            "readable": True, "attributable": True, "control_plane_only": True,
                            "summary": "Readable synthetic CLI fixture.",
                        }
                    else:
                        write_json(run_dir / "observations/observed-target.json", {
                            "evidence_id": "ev-observed-target", "kind": "ui",
                            "redaction_status": "reviewed-safe", "observed": observed,
                        })
                    input_path = write_json(Path(temporary) / "call-result.json", result)
                    lane = next(row for row in state["assignment_lanes"] if row["assignment_id"] == assignment_id)
                    code, completed, errors = run_cli(
                        "browser-call-complete", "--run-dir", str(run_dir), "--input", str(input_path),
                        "--expected-lane-revision", str(lane["revision"]),
                        "--expected-lane-digest", qh.assignment_lane_authority_digest(state, assignment_id),
                    )
                    self.assertEqual(0, code, errors)
                    if not readiness:
                        after = qh.read_json(Path(completed[0]["after_sidecar"]))
                        self.assertEqual({"predicate": predicate, "value": expected}, action["expected"])
                        self.assertEqual(observed, after["observed"])
                        self.assertEqual(outcome, after["expectation_outcome"])
                        self.assertEqual(["ev-observed-target"], after["evidence_ids"])
                        lane = next(row for row in qh.read_json(state_path)["assignment_lanes"]
                                    if row["assignment_id"] == assignment_id)
                        self.assertIsNone(lane["open_call_id"])

    def test_supported_cli_builds_claim_call_release_and_handoff_lineage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            plan = plan_fixture(mode="off")
            plan["contract"]["completion_tier"] = "focused"
            plan["coverage"] = [plan["coverage"][0]]
            plan["agent_assignments"] = [plan["agent_assignments"][0]]
            refresh_plan_intake(plan)
            plan_path = write_json(workspace / "plan.json", plan)
            self.assertEqual(
                0,
                run_cli(
                    "init-run",
                    "--workspace-root",
                    str(workspace),
                    "--run-id",
                    plan["run_id"],
                    "--as-of",
                    "2026-09-10T14:00:00Z",
                )[0],
            )
            run_dir = workspace / ".qa" / "runs" / plan["run_id"]
            self.assertEqual(
                0,
                run_cli(
                    "agent-packets",
                    "--plan",
                    str(plan_path),
                    "--run-dir",
                    str(run_dir),
                )[0],
            )
            setup_path = write_json(
                workspace / "orchestration-setup.json",
                {
                    "lead_agent_id": "lead",
                    "lead": build_agent_identity("lead", "lead"),
                    "browser_resources": [self.resource()],
                    "assignments": [
                        {
                            "assignment_id": "functional-a",
                            "title": "Functional QA Specialist",
                            "roster_slot": 1,
                            "task_label": "functional_qa_specialist",
                            "role": "functional",
                            "browser_resource_id": "browser-a",
                            "authentication_state_id": "auth-a",
                            "mutation_keys": ["record-a"],
                            "namespace_keys": ["qa-run"],
                            "depends_on_assignment_ids": [],
                            "execution_wave": 0,
                        }
                    ],
                },
            )
            setup = json.loads(setup_path.read_text(encoding="utf-8"))
            write_json(run_dir / "orchestration" / "setup.json", setup)
            observation_path = write_json(
                workspace / "bootstrap-observation.json",
                bootstrap_observation(plan, setup),
            )
            code, _, errors = run_cli(
                "browser-bootstrap-preflight",
                "--plan", str(plan_path),
                "--run-dir", str(run_dir),
                "--input", str(observation_path),
            )
            self.assertEqual(0, code, errors)
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(setup_path),
            )
            self.assertEqual(0, code, errors)
            initialized = json.loads(
                (run_dir / "orchestration" / "state.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(
                self.resource()["browser_identity"],
                initialized["browser_resources"][0]["browser_identity"],
            )
            self.assertEqual(
                "get-tab",
                initialized["browser_bootstrap"]["allocations"][0][
                    "attachment_verification"
                ]["verification_method"],
            )
            code, output, errors = run_cli(
                "validate",
                "--kind",
                "orchestration-state",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(run_dir / "orchestration" / "state.json"),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(
                {
                    "ok": True,
                    "command": "validate",
                    "kind": "orchestration-state",
                    "input": str(run_dir / "orchestration" / "state.json"),
                },
                output[0],
            )
            self._schedule_and_bind(run_dir, "functional-a")
            for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
                code, _, errors = run_cli(
                    "browser-claim-event",
                    "--run-dir",
                    str(run_dir),
                    "--event-type",
                    event_type,
                    "--assignment-id",
                    "functional-a",
                    "--claim-id",
                    "claim-functional-a",
                )
                self.assertEqual(0, code, errors)

            packet = json.loads(
                (run_dir / "packets" / "functional-a" / "packet.json").read_text()
            )
            lease_state = json.loads(
                (run_dir / "orchestration" / "state.json").read_text()
            )
            lease_input = attachment_lease_input_path(
                run_dir, lease_state, "functional-a"
            )
            atomic_write_json(
                lease_input,
                attachment_lease_observation(lease_state, "functional-a"),
            )
            code, _, errors = run_cli(
                "browser-attachment-lease", "--run-dir", str(run_dir),
                "--input", str(lease_input), "--evaluated-at", LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)
            handoff = handoff_fixture()
            handoff["packet_digest"] = packet["content_digest"]
            handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
            for checkpoint in handoff["executions"][0]["checkpoint_results"]:
                checkpoint["evidence_ids"] = sorted(checkpoint["evidence_ids"])
            for action in packet["execution_queue"]["actions"]:
                code, output, errors = run_cli(
                    "browser-call-start",
                    "--run-dir",
                    str(run_dir),
                    "--action-id",
                    action["action_id"],
                    "--evaluated-at",
                    LEASE_EVALUATED_AT,
                )
                self.assertEqual(0, code, errors)
                call_id = output[0]["call_id"]
                if action["sequence"] == 1:
                    code, output, errors = run_cli(
                        "validate",
                        "--kind",
                        "orchestration-state",
                        "--plan",
                        str(plan_path),
                        "--run-dir",
                        str(run_dir),
                        "--input",
                        str(run_dir / "orchestration" / "state.json"),
                    )
                    self.assertEqual(0, code, errors)
                    self.assertTrue(output[0]["ok"])
                checkpoint = next(
                    (
                        item
                        for item in handoff["executions"][0]["checkpoint_results"]
                        if item["checkpoint_id"] == action["checkpoint_id"]
                    ),
                    None,
                )
                observed = action["expected"]
                if checkpoint is not None and checkpoint["status"] == "fail":
                    observed = {
                        "predicate": action["expected"]["predicate"],
                        "value": not action["expected"]["value"],
                    }
                result = {
                    "call_id": call_id,
                    "executor_agent_id": "functional-a",
                    "executor_role": "specialist",
                    "executor": {
                        "agent_id": "functional-a",
                        "title": "Functional QA Specialist",
                        "role": "functional",
                    },
                    "status": "completed",
                    "mutation_outcome": (
                        "applied" if action["mutation_intent"] else "not-applicable"
                    ),
                    "observed": observed,
                    "evidence_ids": (
                        []
                        if checkpoint is None
                        else sorted(checkpoint["evidence_ids"])
                    ),
                }
                if action["action"] == "accessibility-readiness":
                    result["accessibility"] = self.accessibility()
                result_path = write_json(
                    workspace / f"{call_id}-result.json", result
                )
                code, _, errors = run_cli(
                    "browser-call-complete",
                    "--run-dir",
                    str(run_dir),
                    "--input",
                    str(result_path),
                )
                self.assertEqual(0, code, errors)
            code, _, errors = run_cli(
                "browser-claim-event",
                "--run-dir", str(run_dir),
                "--event-type", "release-requested",
                "--assignment-id", "functional-a",
                "--claim-id", "claim-functional-a",
            )
            self.assertEqual(0, code, errors)
            self._revoke_completed_binding(run_dir, "functional-a")
            code, _, errors = run_cli(
                "browser-claim-event",
                "--run-dir", str(run_dir),
                "--event-type", "release-confirmed",
                "--assignment-id", "functional-a",
                "--claim-id", "claim-functional-a",
            )
            self.assertEqual(0, code, errors)

            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text())
            )
            lineage_id = state["assignment_locks"][0]["attempt_lineage_id"]
            authority = validate_handoff_terminal_segment(
                state,
                attempt_lineage_id=lineage_id,
                assignment_id="functional-a",
                source_agent_id="functional-a",
            )
            self.assertEqual("claim-functional-a", authority["claim_id"])
            self.assertEqual("completed", state["attempt_lineages"][0]["segments"][0]["status"])
            self.assertEqual(8, len(list((run_dir / "orchestration" / "browser-calls" / lineage_id).glob("*.json"))))
            packet = json.loads(
                (run_dir / "packets" / "functional-a" / "packet.json").read_text()
            )
            handoff["cleanup"]["artifacts"][0]["artifact_id"] = authority[
                "cleanup_artifact_id"
            ]
            bind_handoff_action_results(
                state, plan, handoff, packet["assignment_id"]
            )
            handoff_path = write_json(run_dir / "handoffs" / "functional-a.json", handoff)
            receipt_path = (
                run_dir
                / "orchestration"
                / "handoff-validations"
                / f"{lineage_id}.specialist.json"
            )
            code, receipt, errors = run_cli(
                "validate",
                "--kind",
                "handoff",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(handoff_path),
                "--receipt-out",
                str(receipt_path),
            )
            self.assertEqual(0, code, errors)
            self.assertTrue(receipt[0]["ok"])
            self.assertEqual(receipt[0], json.loads(receipt_path.read_text()))

    def test_cli_initializes_a_sealed_stable_reference_set(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            code, output, errors = run_cli(
                "init-reference-set",
                "--workspace-root",
                str(workspace),
                "--reference-set-id",
                "authoring-reference-unlock-20260905",
            )
            self.assertEqual(0, code, errors)
            reference_dir = (
                workspace
                / ".qa"
                / "references"
                / "authoring-reference-unlock-20260905"
            )
            self.assertEqual(
                str(reference_dir.resolve()), output[0]["reference_set_dir"]
            )
            record = json.loads(
                (reference_dir / "reference-set.json").read_text(encoding="utf-8")
            )
            self.assertEqual(SCHEMA_VERSION, record["schema_version"])
            self.assertEqual(SKILL_VERSION, record["skill_version"])
            self.assertEqual(
                ".qa/references/authoring-reference-unlock-20260905",
                record["artifact_root"],
            )
            self.assertEqual(
                initialize_reference_set_layout(
                    workspace, "authoring-reference-unlock-20260905"
                ),
                initialize_reference_set_layout(
                    workspace, "authoring-reference-unlock-20260905"
                ),
            )

    def test_new_work_rejects_versioned_run_paths_and_preserves_v8(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            old_run = (
                workspace
                / ".qa"
                / "browser-qa"
                / "v8"
                / "runs"
                / "legacy-run"
            )
            old_run.mkdir(parents=True)
            sentinel = old_run / "sentinel.txt"
            sentinel.write_text("leave v8 unchanged\n", encoding="utf-8")
            plan = plan_fixture(mode="off")
            plan_path = write_json(workspace / "plan.json", plan)
            self.assertEqual(
                0,
                run_cli(
                    "init-run",
                    "--workspace-root",
                    str(workspace),
                    "--run-id",
                    plan["run_id"],
                    "--as-of",
                    "2026-09-10T14:00:00Z",
                )[0],
            )
            self.assertEqual(
                0,
                run_cli(
                    "init-reference-set",
                    "--workspace-root",
                    str(workspace),
                    "--reference-set-id",
                    "current-reference",
                )[0],
            )

            command_arguments = (
                (
                    "agent-packets", "--plan", str(plan_path),
                    "--run-dir", str(old_run),
                ),
                (
                    "validate", "--kind", "handoff", "--plan", str(plan_path),
                    "--run-dir", str(old_run), "--input", str(workspace / "handoff.json"),
                    "--receipt-out", str(old_run / "receipt.json"),
                ),
                (
                    "merge", "--plan", str(plan_path), "--run-dir", str(old_run),
                    "--handoffs-dir", str(old_run / "handoffs"),
                    "--out", str(old_run / "ledger.json"),
                ),
            )
            for arguments in command_arguments:
                with self.subTest(command=arguments[0]):
                    code, _, _ = run_cli(*arguments)
                    self.assertEqual(3, code)
            self.assertEqual("leave v8 unchanged\n", sentinel.read_text(encoding="utf-8"))
            self.assertEqual([sentinel], list(old_run.iterdir()))

            code, _, _ = run_cli(
                "agent-packets",
                "--plan",
                str(plan_path),
                "--out",
                str(workspace / "shared-packets.json"),
            )
            self.assertEqual(2, code)
            self.assertFalse((workspace / "shared-packets.json").exists())

    def test_cli_initializes_stable_run_and_emits_canonical_next_input(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            code, output, errors = run_cli(
                "init-run", "--workspace-root", str(workspace), "--run-id", RUN_ID,
                "--as-of", "2026-09-10T14:00:00Z"
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(RUN_ID, output[0]["run_id"])
            self.assertTrue((workspace / ".qa" / "references").is_dir())
            self.assertTrue((workspace / ".qa" / "runs" / RUN_ID).is_dir())
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(workspace / ".qa" / "runs" / RUN_ID),
                "--evaluated-at",
                "2026-09-10T14:00:00Z",
            )
            self.assertEqual(0, code, errors)
            action = single_run_next_action(output)
            self.assertEqual("input-required", action["action_kind"])
            self.assertEqual("intake-required", action["reason_code"])
            self.assertEqual(
                str(workspace.resolve() / ".qa" / "runs" / RUN_ID / "intake.json"),
                action["required_input"]["path"],
            )

    def test_browser_call_sidecars_are_written_in_order_and_remain_immutable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            paths = initialize_run_layout(temporary, RUN_ID)
            before = self.before(
                "inspect-context",
                1,
                claim_event_id="claim-event-03",
                operation_kind="accessibility-readiness",
            )

            def state(after: dict | None, current_before: dict = before) -> dict:
                value = seal_artifact({
                    "schema_version": SCHEMA_VERSION,
                    "kind": "orchestration-state",
                    "run_id": RUN_ID,
                    "generation": 0,
                    "parallel_browser_execution": "auto",
                    "plan_digest": PLAN_DIGEST,
                    "lead_agent_id": LEAD_ID,
                    "lead": build_agent_identity(LEAD_ID, "lead"),
                    "browser_resources": [self.resource()],
                    "browser_bootstrap": self.bootstrap(),
                    "assignment_locks": [self.assignment()],
                    "assignment_lanes": build_assignment_lanes([self.assignment()]),
                    "authorizations": [],
                    "claim_history": [],
                    "attempt_lineages": [],
                    "attachment_leases": [],
                    "browser_calls": [],
                    "browser_bindings": [],
                    "blockers": [],
                })
                value = reserve_ready_assignment(value, ASSIGNMENT_ID)
                value = attest_fixture_browser_binding(value, ASSIGNMENT_ID)
                lane = next(
                    item
                    for item in value["assignment_lanes"]
                    if item["assignment_id"] == ASSIGNMENT_ID
                )
                lane.pop("content_digest")
                lane["open_call_id"] = (
                    None if after is not None else current_before["call_id"]
                )
                value["assignment_lanes"] = qh.replace_assignment_lane(
                    value["assignment_lanes"], seal_artifact(lane)
                )
                value["claim_history"] = self.claim_history()[:3]
                value["attempt_lineages"] = [
                    self.lineage(specialist_status="active")
                ]
                value["browser_calls"] = [{
                    "before": current_before,
                    **({"after": after} if after is not None else {}),
                }]
                return seal_artifact(value)

            before_path = persist_browser_call_before(
                paths["run_dir"], state(None), before["call_id"]
            )
            self.assertTrue(before_path.is_file())
            after_path = persist_browser_call_after(
                paths["run_dir"],
                state(self.after(before, accessibility=self.accessibility())),
                before["call_id"],
            )
            self.assertTrue(after_path.is_file())
            self.assertEqual(before_path.parent, after_path.parent)
            with self.assertRaises(HarnessError):
                changed = self.before("inspect-context", 1, operation="Changed action")
                persist_browser_call_before(
                    paths["run_dir"], state(None, changed), changed["call_id"]
                )


if __name__ == "__main__":
    unittest.main()
