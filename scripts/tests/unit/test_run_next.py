#!/usr/bin/env python3
"""Adversarial coverage for the canonical artifact-driven run-next reducer."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.orchestration.run_next_contract import validate_run_next_action
from qa_harness_lib.orchestration.run_next_learning import blocked_learning_action
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.harness_browser_fixtures import (
    attachment_lease_observation,
    bootstrap_observation,
)
from scripts.tests.unit.test_memory_binding import materialize_canonical_learning_run
from scripts.tests.unit.test_memory_e2e import finalize_canonical_run
from scripts.tests.unit.test_orchestration_knowledge_gate import (
    learning_plan,
    materialize_cli_peer_run,
    setup_for,
)
from scripts.tests.unit.run_next_test_fixtures import finish_ux_assignment


EVALUATED_AT = "2026-09-10T14:10:00Z"


def browser_setup(plan: dict) -> dict:
    resources = []
    assignments = []
    for index, assignment in enumerate(plan["agent_assignments"], start=1):
        assignment_id = assignment["agent_id"]
        resource_id = f"browser-{assignment_id}"
        authentication_id = f"auth-{assignment_id}"
        resources.append(
            {
                "resource_id": resource_id,
                "browser_id": "chrome-qa-extension",
                "tab_id": f"provider-tab-{assignment_id}",
                "tab_id_source": "provider-tab-id",
                "browser_identity": {
                    "browser_family": "chrome",
                    "profile_name": "QA",
                    "extension_instance_id": f"extension-{assignment_id}",
                },
                "session_aliases": [
                    {
                        "agent_id": assignment_id,
                        "session_browser_id": str(index),
                    }
                ],
                "authentication_state_id": authentication_id,
                "allowed_origins": ["https://staging.example.test"],
                "capture_capability": "available",
            }
        )
        assignments.append(
            {
                "assignment_id": assignment_id,
                "name": assignment["name"],
                "title": assignment["title"],
                "roster_slot": assignment["roster_slot"],
                "task_label": assignment["task_label"],
                "role": assignment["roles"][0],
                "browser_resource_id": resource_id,
                "authentication_state_id": authentication_id,
                "mutation_keys": [f"record-{assignment_id}"],
                "namespace_keys": [f"namespace-{assignment_id}"],
                "depends_on_assignment_ids": [],
                "execution_wave": 0,
            }
        )
    return {
        "lead_agent_id": "lead",
        "lead": qh.build_agent_identity("lead", "lead"),
        "browser_resources": resources,
        "assignments": assignments,
    }


def mapper_discovery() -> dict:
    return {
        "policy": "risk-triggered",
        "status": "performed",
        "reasons": ["Browser discovery resolved the workflow path."],
        "agent_id": "workflow-mapper",
        "model": "gpt-5.6-luna",
        "reasoning_effort": "low",
        "observed_at": EVALUATED_AT,
        "browser_profile": "chrome-desktop",
        "persona": "buyer",
        "evidence": [
            {
                "evidence_id": "mapper-path",
                "kind": "ui",
                "summary": "The mapper observed the workflow path.",
                "redaction_status": "reviewed-safe",
            }
        ],
        "unknowns": [],
        "cleanup": {
            "status": "not-required",
            "evidence": [],
            "artifacts": [],
            "notes": "Discovery did not mutate application data.",
        },
    }


def write_mapper_result(run_dir: Path, plan: dict, intake: dict) -> dict:
    context = qh.load_mapper_packet_authority(run_dir, intake)
    result = qh.build_mapper_result(
        context["packet"],
        context["source_intake"],
        mapper_discovery(),
        plan["workflows"],
    )
    qh.atomic_write_json(run_dir / "mapper-result.json", result)
    return result


def materialize_unstarted_run(workspace: Path) -> tuple[Path, dict]:
    plan = learning_plan()
    plan_path = write_json(workspace / "source-plan.json", plan)
    code, output, errors = run_cli(
        "init-run",
        "--workspace-root", str(workspace),
        "--run-id", plan["run_id"],
        "--as-of", "2026-09-01T00:00:00Z",
    )
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    run_dir = Path(output[-1]["run_dir"])
    qh.atomic_write_json(run_dir / "intake.json", plan["contract"]["intake"])
    code, _, errors = run_cli(
        "agent-packets",
        "--plan", str(plan_path),
        "--run-dir", str(run_dir),
    )
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    setup = setup_for(plan)
    setup_path = write_json(workspace / "orchestration-setup.json", setup)
    qh.atomic_write_json(run_dir / "orchestration" / "setup.json", setup)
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
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    code, _, errors = run_cli(
        "orchestration-init",
        "--plan", str(plan_path),
        "--run-dir", str(run_dir),
        "--input", str(setup_path),
    )
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    return run_dir, plan


def materialize_peer_run(workspace: Path) -> tuple[Path, dict, Path, dict]:
    run_dir, plan, peer_path, artifact = materialize_cli_peer_run(workspace)
    qh.atomic_write_json(run_dir / "intake.json", plan["contract"]["intake"])
    return run_dir, plan, peer_path, artifact


def materialize_finalized_run(workspace: Path) -> tuple[Path, dict]:
    plan = learning_plan()
    run = materialize_canonical_learning_run(
        workspace,
        plan=plan,
        records=[],
        functional_pass=True,
        as_of="2026-09-01T00:00:00Z",
    )
    run_dir = run["run_dir"]
    qh.atomic_write_json(run_dir / "intake.json", plan["contract"]["intake"])
    qh.atomic_write_json(
        run_dir / "tickets" / "manifest.json",
        json.loads(run["manifest"].read_text(encoding="utf-8")),
    )
    report = finalize_canonical_run(
        run, evaluated_at="2026-09-02T15:15:00Z"
    )
    return run_dir, report


class CanonicalRunNextTests(unittest.TestCase):
    def _run_next(self, run_dir: Path) -> dict:
        code, output, errors = run_cli(
            "run-next",
            "--run-dir", str(run_dir),
            "--evaluated-at", EVALUATED_AT,
        )
        self.assertEqual(qh.EXIT_OK, code, errors)
        self.assertEqual(1, len(output))
        return validate_run_next_action(output[0])

    def test_caller_reducer_input_cannot_force_close_or_choose_target(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, _ = materialize_unstarted_run(workspace)
            fabricated = write_json(
                workspace / "fabricated-reducer-state.json",
                {
                    "action_kind": "complete",
                    "assignment_id": "regression-a",
                    "continue": False,
                    "reason_code": "run-complete",
                },
            )
            code, _, _ = run_cli("run-status", "--input", str(fabricated))
            self.assertEqual(qh.EXIT_USAGE, code)
            code, _, _ = run_cli(
                "run-next",
                "--run-dir", str(run_dir),
                "--evaluated-at", EVALUATED_AT,
                "--input", str(fabricated),
            )
            self.assertEqual(qh.EXIT_USAGE, code)

            first = self._run_next(run_dir)
            second = self._run_next(run_dir)
            self.assertEqual(first, second)
            self.assertEqual("claim-request-required", first["reason_code"])
            self.assertEqual("functional-a", first["assignment"]["assignment_id"])
            self.assertEqual(0, first["assignment"]["knowledge_wave"])
            self.assertEqual(
                [
                    "--run-dir", str(run_dir),
                    "--event-type", "claim-requested",
                    "--assignment-id", "functional-a",
                    "--claim-id", "claim-functional-a",
                ],
                first["argv"][2:],
            )
            authority_names = {
                item["name"] for item in first["authority_digests"]
            }
            self.assertIn("packet-functional-a", authority_names)
            self.assertIn("orchestration-state", authority_names)

            tampered = copy.deepcopy(first)
            tampered.pop("content_digest")
            tampered["assignment"]["assignment_id"] = "regression-a"
            with self.assertRaisesRegex(qh.HarnessError, "roster specialist"):
                validate_run_next_action(qh.seal_artifact(tampered))

    def test_packet_compiled_action_drives_browser_start_and_structured_result(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, _ = materialize_unstarted_run(workspace)
            for expected_reason in (
                "claim-request-required",
                "claim-grant-required",
                "claim-accept-required",
            ):
                action = self._run_next(run_dir)
                self.assertEqual(expected_reason, action["reason_code"])
                code, _, errors = run_cli(*action["argv"][1:])
                self.assertEqual(qh.EXIT_OK, code, errors)

            lease_action = self._run_next(run_dir)
            self.assertEqual("input-required", lease_action["action_kind"])
            self.assertEqual(
                "browser-attachment-lease-required",
                lease_action["reason_code"],
            )
            lease_input = Path(lease_action["required_input"]["path"])
            qh.atomic_write_json(
                lease_input,
                attachment_lease_observation(
                    json.loads(
                        (run_dir / "orchestration" / "state.json").read_text()
                    ),
                    "functional-a",
                    issued_at=EVALUATED_AT,
                ),
            )
            code, _, errors = run_cli(*lease_action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)

            start = self._run_next(run_dir)
            self.assertEqual("command", start["action_kind"])
            self.assertEqual("browser-call-start-required", start["reason_code"])
            compiled = start["execution_action"]
            self.assertEqual("accessibility-readiness", compiled["action"])
            self.assertEqual(
                [
                    "--run-dir", str(run_dir), "--action-id", compiled["action_id"],
                    "--evaluated-at", EVALUATED_AT,
                ],
                start["argv"][2:],
            )
            fabricated = write_json(
                workspace / "free-form-browser-intent.json",
                {
                    "assignment_id": "regression-a",
                    "operation": "caller-selected-operation",
                },
            )
            code, _, _ = run_cli(
                "browser-call-start",
                "--run-dir", str(run_dir),
                "--input", str(fabricated),
            )
            self.assertEqual(qh.EXIT_USAGE, code)
            code, _, errors = run_cli(*start["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)

            result_action = self._run_next(run_dir)
            self.assertEqual("input-required", result_action["action_kind"])
            self.assertEqual("browser-call-result-required", result_action["reason_code"])
            self.assertEqual(compiled, result_action["execution_action"])
            result_path = Path(result_action["required_input"]["path"])
            write_json(
                result_path,
                {
                    "call_id": f"call-{compiled['sequence']}-{compiled['action_id']}",
                    "executor_agent_id": result_action["required_actor"]["agent_id"],
                    "executor_role": "specialist",
                    "executor": result_action["required_actor"],
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "observed": compiled["expected"],
                    "evidence_ids": [],
                    "accessibility": {
                        "browser_id": "chrome",
                        "tab_id": "tab-functional-a",
                        "session_browser_id": "functional-a",
                        "origin": "https://staging.example.test",
                        "surface_kind": "document",
                        "readable": True,
                        "attributable": True,
                        "control_plane_only": True,
                        "summary": "readable",
                    },
                },
            )
            code, _, errors = run_cli(*result_action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            next_action = self._run_next(run_dir)
            self.assertEqual("browser-call-start-required", next_action["reason_code"])
            self.assertEqual(2, next_action["execution_action"]["sequence"])

    def test_semantically_equal_reformatted_authority_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _ = materialize_unstarted_run(Path(temporary))
            packet_path = run_dir / "packets" / "functional-a" / "packet.json"
            packet = json.loads(packet_path.read_text(encoding="utf-8"))
            packet_path.write_text(
                json.dumps(packet, sort_keys=True) + "\n", encoding="utf-8"
            )

            code, _, errors = run_cli(
                "run-next",
                "--run-dir", str(run_dir),
                "--evaluated-at", EVALUATED_AT,
            )

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "RUN_NEXT_AUTHORITY_ENCODING_INVALID",
                errors[0]["error"]["code"],
            )

    def test_resealed_final_report_cannot_override_rederived_authority(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, original = materialize_finalized_run(Path(temporary))
            baseline = self._run_next(run_dir)
            self.assertEqual(
                "memory-review-approval-required", baseline["reason_code"]
            )

            mutations = {
                "completion": lambda report: report.__setitem__(
                    "completion_status", "incomplete"
                ),
                "learning": lambda report: report["learning"].__setitem__(
                    "status", "complete"
                ),
                "verdict": lambda report: report.__setitem__("verdict", "fail"),
                "next-action": lambda report: report["learning"].__setitem__(
                    "next_action", "none"
                ),
            }
            for label, mutate in mutations.items():
                with self.subTest(field=label):
                    tampered = copy.deepcopy(original)
                    tampered.pop("content_digest")
                    mutate(tampered)
                    qh.atomic_write_json(
                        run_dir / "report.json", qh.seal_artifact(tampered)
                    )

                    code, output, errors = run_cli(
                        "run-next",
                        "--run-dir", str(run_dir),
                        "--evaluated-at", EVALUATED_AT,
                    )

                    self.assertEqual(qh.EXIT_VALIDATION, code)
                    self.assertEqual([], output)
                    self.assertEqual(
                        "RUN_NEXT_FINAL_REPORT_MISMATCH",
                        errors[0]["error"]["code"],
                    )
                    qh.atomic_write_json(run_dir / "report.json", original)

    def test_missing_external_authority_returns_exact_input_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            plan = learning_plan()
            code, output, errors = run_cli(
                "init-run",
                "--workspace-root", str(workspace),
                "--run-id", plan["run_id"],
                "--as-of", "2026-09-01T00:00:00Z",
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            run_dir = Path(output[-1]["run_dir"])
            action = self._run_next(run_dir)
            self.assertEqual("input-required", action["action_kind"])
            self.assertFalse(action["automatic"])
            self.assertEqual("intake-required", action["reason_code"])
            self.assertEqual(str(run_dir / "intake.json"), action["required_input"]["path"])
            self.assertEqual(
                f"{qh.SCHEMA_VERSION}#intake", action["required_input"]["schema_id"]
            )

            qh.atomic_write_json(
                run_dir / "intake.json", plan["contract"]["intake"]
            )
            plan_action = self._run_next(run_dir)
            self.assertEqual("plan-required", plan_action["reason_code"])
            self.assertEqual(
                str(run_dir / "plan.json"),
                plan_action["required_input"]["path"],
            )

    def test_browser_setup_requires_exact_bootstrap_authority_before_init(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            plan = learning_plan()
            plan_path = write_json(workspace / "source-plan.json", plan)
            code, output, errors = run_cli(
                "init-run",
                "--workspace-root", str(workspace),
                "--run-id", plan["run_id"],
                "--as-of", "2026-09-01T00:00:00Z",
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            run_dir = Path(output[-1]["run_dir"])
            qh.atomic_write_json(
                run_dir / "intake.json", plan["contract"]["intake"]
            )
            code, _, errors = run_cli(
                "agent-packets",
                "--plan", str(plan_path),
                "--run-dir", str(run_dir),
            )
            self.assertEqual(qh.EXIT_OK, code, errors)

            setup_action = self._run_next(run_dir)
            self.assertEqual("input-required", setup_action["action_kind"])
            self.assertEqual(
                "orchestration-setup-required", setup_action["reason_code"]
            )
            self.assertEqual("run-next", setup_action["argv"][1])
            setup_path = run_dir / "orchestration" / "setup.json"
            qh.atomic_write_json(setup_path, browser_setup(plan))

            observation_action = self._run_next(run_dir)
            self.assertEqual("input-required", observation_action["action_kind"])
            self.assertEqual(
                "browser-bootstrap-observation-required",
                observation_action["reason_code"],
            )
            self.assertEqual(
                ["allocations", "coordination"],
                observation_action["required_input"]["required_fields"],
            )
            self.assertEqual(
                f"{qh.SCHEMA_VERSION}#browser-bootstrap-observation",
                observation_action["required_input"]["schema_id"],
            )
            observation_path = run_dir / "orchestration" / "bootstrap-observation.json"
            qh.atomic_write_json(observation_path, bootstrap_observation(plan))

            preflight = self._run_next(run_dir)
            self.assertEqual("command", preflight["action_kind"])
            self.assertEqual(
                "browser-bootstrap-preflight-required", preflight["reason_code"]
            )
            self.assertEqual("browser-bootstrap-preflight", preflight["argv"][1])
            self.assertEqual(preflight, self._run_next(run_dir))
            code, _, errors = run_cli(*preflight["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)

            initialize = self._run_next(run_dir)
            self.assertEqual("command", initialize["action_kind"])
            self.assertEqual("orchestration-init-required", initialize["reason_code"])
            self.assertEqual("orchestration-init", initialize["argv"][1])
            names = {row["name"] for row in initialize["authority_digests"]}
            self.assertIn("browser-bootstrap-observation", names)
            self.assertIn("browser-bootstrap-decision", names)

            decision_path = run_dir / "orchestration" / "browser-bootstrap.json"
            mismatched = qh.build_browser_bootstrap_decision(
                run_id=plan["run_id"],
                plan_digest=qh.document_digest(plan),
                observation={
                    "coordination": {
                        "checked_before_allocation": True,
                        "mid_turn_coordinate_handoff": False,
                        "same_turn_resume": False,
                        "collaboration_channel": False,
                        "evidence_ids": ["delegation-capability-probe"],
                    },
                    "allocations": [],
                },
            )
            qh.atomic_write_json(decision_path, mismatched)
            code, _, errors = run_cli(
                "run-next",
                "--run-dir", str(run_dir),
                "--evaluated-at", EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn(
                "differs from the canonical observation",
                errors[0]["error"]["message"],
            )

    def test_required_mapper_packet_is_canonical_before_plan_input(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            plan = learning_plan()
            code, output, errors = run_cli(
                "init-run",
                "--workspace-root", str(workspace),
                "--run-id", plan["run_id"],
                "--as-of", "2026-09-01T00:00:00Z",
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            run_dir = Path(output[-1]["run_dir"])
            intake = copy.deepcopy(plan["contract"]["intake"])
            intake.pop("content_digest")
            mapper = next(
                row for row in intake["role_assessments"]
                if row["role"] == "mapper"
            )
            mapper["status"] = "required"
            mapper["reasons"] = ["Browser discovery is required."]
            intake = qh.seal_artifact(intake)
            qh.atomic_write_json(run_dir / "intake.json", intake)

            first = self._run_next(run_dir)
            self.assertEqual("command", first["action_kind"])
            self.assertEqual(
                "mapper-packet-generation-required", first["reason_code"]
            )
            self.assertEqual(
                [
                    "--intake", str(run_dir / "intake.json"),
                    "--run-dir", str(run_dir),
                    "--out", str(run_dir / "mapper-packet.json"),
                ],
                first["argv"][2:],
            )
            self.assertEqual(first, self._run_next(run_dir))

            code, _, errors = run_cli(*first["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            second = self._run_next(run_dir)
            self.assertEqual("input-required", second["action_kind"])
            self.assertEqual("mapper-result-required", second["reason_code"])
            self.assertEqual("Maya", second["required_actor"]["name"])
            self.assertEqual("Workflow Mapper", second["required_actor"]["title"])
            self.assertIn(
                "mapper-packet",
                {row["name"] for row in second["authority_digests"]},
            )
            self.assertEqual(second, self._run_next(run_dir))
            mapper_result = write_mapper_result(run_dir, plan, intake)
            self.assertEqual("received", mapper_result["attestation"]["packet_status"])
            third = self._run_next(run_dir)
            self.assertEqual("command", third["action_kind"])
            self.assertEqual(
                "mapper-result-validation-required", third["reason_code"]
            )
            code, _, errors = run_cli(*third["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            fourth = self._run_next(run_dir)
            self.assertEqual("plan-required", fourth["reason_code"])
            self.assertIn(
                "mapper-validation",
                {row["name"] for row in fourth["authority_digests"]},
            )

            packet_path = run_dir / "mapper-packet.json"
            packet = json.loads(packet_path.read_text(encoding="utf-8"))
            packet.pop("content_digest")
            packet["agent_id"] = "caller-selected-mapper"
            qh.atomic_write_json(packet_path, qh.seal_artifact(packet))
            code, _, errors = run_cli(
                "run-next",
                "--run-dir", str(run_dir),
                "--evaluated-at", EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("Mapper packet", errors[0]["error"]["message"])

    def test_learning_blocked_terminal_embeds_exact_doctor_next_action(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_id = "blocked-learning-run"
            run_dir = workspace / ".qa" / "runs" / run_id
            report_path = run_dir / "report.json"
            report = qh.seal_artifact(
                {
                    "schema_version": qh.SCHEMA_VERSION,
                    "kind": "final-report",
                    "run_id": run_id,
                    "learning": {
                        "status": "blocked",
                        "next_action": "memory-doctor",
                    },
                }
            )
            action = blocked_learning_action(
                run_dir=run_dir,
                run_id=run_id,
                evaluated_at=EVALUATED_AT,
                report_path=report_path,
                authorities={"final-report": (report_path, report)},
            )

            self.assertEqual("complete", action["action_kind"])
            self.assertEqual(
                "run-complete-learning-blocked", action["reason_code"]
            )
            diagnosis = action["learning_diagnosis"]
            self.assertEqual("memory-doctor", diagnosis["kind"])
            self.assertEqual(run_id, diagnosis["run_id"])
            self.assertEqual("initialize-git-worktree", diagnosis["next_action"])
            self.assertEqual(
                action,
                blocked_learning_action(
                    run_dir=run_dir,
                    run_id=run_id,
                    evaluated_at=EVALUATED_AT,
                    report_path=report_path,
                    authorities={"final-report": (report_path, report)},
                ),
            )

    def test_missing_peer_is_built_before_dependent_claim_is_emitted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, peer_path, _ = materialize_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            qh.atomic_write_json(state_path, finish_ux_assignment(state, plan))
            peer_path.unlink()

            first = self._run_next(run_dir)
            self.assertTrue(peer_path.is_file())
            peer_bytes = peer_path.read_bytes()
            peer = json.loads(peer_bytes)
            qh.verify_artifact_seal(peer, "peer-insights:$")
            self.assertEqual("peer-insights", peer["kind"])
            self.assertEqual("regression-a", peer["target_assignment_id"])
            self.assertEqual("regression-a", first["assignment"]["assignment_id"])
            self.assertEqual(1, first["assignment"]["knowledge_wave"])
            self.assertEqual("claim-request-required", first["reason_code"])
            peer_authority = next(
                item
                for item in first["authority_digests"]
                if item["name"] == "peer-insights-regression-a"
            )
            self.assertEqual(str(peer_path), peer_authority["path"])
            self.assertEqual(qh.document_digest(peer), peer_authority["digest"])

            second = self._run_next(run_dir)
            self.assertEqual(peer_bytes, peer_path.read_bytes())
            self.assertEqual(first, second)

    def test_untriaged_network_blocks_later_wave_before_peer_projection(self) -> None:
        from scripts.tests.unit.test_observations_action_handoff import occurrence

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, peer_path, _ = materialize_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            qh.atomic_write_json(state_path, finish_ux_assignment(state, plan))
            peer_path.unlink()
            observed = occurrence("a-network")
            qh.atomic_write_json(
                run_dir / "observations" / "runtime-observations.json",
                qh.build_observation_log("checkout-run-001", [observed]),
            )

            action = self._run_next(run_dir)

            self.assertEqual("input-required", action["action_kind"])
            self.assertEqual("observation-triage-required", action["reason_code"])
            self.assertEqual(
                str(run_dir / "observations" / "triage-decisions.json"),
                action["required_input"]["path"],
            )
            self.assertFalse(peer_path.exists())

    def test_console_annotation_is_a_canonical_driver_action(self) -> None:
        from scripts.tests.unit.test_console_learning_v2 import observations

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, peer_path, _ = materialize_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            qh.atomic_write_json(state_path, finish_ux_assignment(state, plan))
            peer_path.unlink()
            source_path = run_dir / "observations" / "console" / "source.json"
            source = observations(plan)
            source.pop("content_digest")
            source["namespace"] = json.loads(
                (run_dir / "learning" / "session.json").read_text(encoding="utf-8")
            )["namespace"]
            qh.atomic_write_json(source_path, qh.seal_artifact(source))

            annotation_action = self._run_next(run_dir)

            self.assertEqual("command", annotation_action["action_kind"])
            self.assertEqual(
                "console-annotation-required", annotation_action["reason_code"]
            )
            self.assertEqual(str(source_path), annotation_action["paths"]["observations"])
            code, _, errors = run_cli(*annotation_action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)

            claim_action = self._run_next(run_dir)
            self.assertEqual("claim-request-required", claim_action["reason_code"])
            self.assertTrue(peer_path.is_file())


if __name__ == "__main__":
    unittest.main()
