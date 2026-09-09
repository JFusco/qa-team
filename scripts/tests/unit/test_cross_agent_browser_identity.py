#!/usr/bin/env python3
"""Cross-agent browser alias and explicit Lead fallback regression coverage."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError
from qa_harness_lib.orchestration import validate_browser_resources, validate_orchestration_state
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.test_memory_cli import run_cli, write_json


IDENTITY = {
    "browser_family": "chrome",
    "profile_name": "Joe",
    "extension_instance_id": "5e0c73cc-2c3d-43f2-951f-2fd504b4629e",
}


class CrossAgentBrowserIdentityCliTests(unittest.TestCase):
    def resource(self) -> dict:
        return {
            "resource_id": "browser-a",
            "browser_id": "chrome-joe-5e0c73cc",
            "tab_id": "tab-01",
            "browser_identity": dict(IDENTITY),
            "session_aliases": [
                {"agent_id": "lead", "session_browser_id": "2"},
                {"agent_id": "functional-a", "session_browser_id": "1"},
            ],
            "authentication_state_id": "auth-a",
            "allowed_origins": ["https://qa.example.test"],
            "capture_capability": "available",
        }

    def alias_observation(self, **overrides: object) -> dict:
        value = {
            "assignment_id": "functional-a",
            "agent_id": "functional-a",
            "browser_identity": dict(IDENTITY),
            "session_browser_id": "1",
            "tab_id": "tab-01",
        }
        value.update(overrides)
        return value

    def initialize(self, workspace: Path) -> Path:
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
        preflight = write_json(
            workspace / "browser-bootstrap.json",
            {
                "coordination": {
                    "checked_before_allocation": True,
                    "mid_turn_coordinate_handoff": True,
                    "same_turn_resume": True,
                    "collaboration_channel": True,
                    "evidence_ids": ["same-turn-handoff-proof"],
                },
                "allocations": [
                    {
                        "specialist_agent_id": "functional-a",
                        "browser_resource_id": "browser-a",
                        "attempt_count": 1,
                        "target_url": "https://qa.example.test/checkout",
                        "outcome": "ready",
                        "binding_status": "live",
                        "cleanup_status": "not-required",
                        "evidence_ids": ["live-binding-proof"],
                    }
                ],
            },
        )
        code, _, errors = run_cli(
            "browser-bootstrap-preflight",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(run_dir),
            "--input",
            str(preflight),
        )
        self.assertEqual(0, code, errors)
        setup = write_json(
            workspace / "setup.json",
            {
                "lead_agent_id": "lead",
                "browser_resources": [self.resource()],
                "assignments": [
                    {
                        "assignment_id": "functional-a",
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
        code, _, errors = run_cli(
            "orchestration-init",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(run_dir),
            "--input",
            str(setup),
        )
        self.assertEqual(0, code, errors)
        return run_dir

    def bind_alias(self, workspace: Path, run_dir: Path, **overrides: object) -> tuple:
        observation = write_json(
            workspace / f"alias-{len(list(workspace.glob('alias-*.json')))}.json",
            self.alias_observation(**overrides),
        )
        return run_cli(
            "browser-alias-bind",
            "--run-dir",
            str(run_dir),
            "--input",
            str(observation),
        )

    def test_same_instance_different_local_alias_and_safe_retry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = self.initialize(workspace)
            code, output, errors = self.bind_alias(workspace, run_dir)
            self.assertEqual(0, code, errors)
            first_digest = output[0]["state_digest"]
            code, output, errors = self.bind_alias(workspace, run_dir)
            self.assertEqual(0, code, errors)
            self.assertEqual(first_digest, output[0]["state_digest"])
            code, _, errors = self.bind_alias(
                workspace, run_dir, session_browser_id="3"
            )
            self.assertEqual(3, code)
            self.assertIn("alias is immutable", errors[0]["error"]["message"])
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text())
            )
            self.assertEqual(
                [
                    {"agent_id": "lead", "session_browser_id": "2"},
                    {"agent_id": "functional-a", "session_browser_id": "1"},
                ],
                state["browser_resources"][0]["session_aliases"],
            )

    def test_different_instance_and_missing_tab_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = self.initialize(workspace)
            wrong_identity = {
                **IDENTITY,
                "extension_instance_id": "different-extension-instance",
            }
            code, _, errors = self.bind_alias(
                workspace, run_dir, browser_identity=wrong_identity
            )
            self.assertEqual(3, code)
            self.assertIn("different browser instance", errors[0]["error"]["message"])
            code, _, errors = self.bind_alias(workspace, run_dir, tab_id="missing-tab")
            self.assertEqual(3, code)
            self.assertIn("missing the claimed provider tab", errors[0]["error"]["message"])

    def test_duplicate_stable_instance_and_tab_is_rejected(self) -> None:
        duplicate = self.resource()
        duplicate["resource_id"] = "browser-b"
        duplicate["authentication_state_id"] = "auth-b"
        with self.assertRaises(HarnessError):
            validate_browser_resources([self.resource(), duplicate])

    def test_ineligible_open_readiness_transitions_to_fenced_lead_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = self.initialize(workspace)
            self.assertEqual(0, self.bind_alias(workspace, run_dir)[0])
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
                    "claim-specialist",
                )
                self.assertEqual(0, code, errors)
            readiness = write_json(
                workspace / "specialist-readiness.json",
                {
                    "assignment_id": "functional-a",
                    "call_id": "specialist-readiness",
                    "operation": "Read the specialist-local accessibility tree.",
                    "operation_kind": "accessibility-readiness",
                    "mutation_intent": False,
                    "timeout_ms": 30000,
                    "repeatability": "repeat-safe",
                    "intended_effect": "Prove specialist access.",
                    "expected_state": "The application tab is readable.",
                },
            )
            code, output, errors = run_cli(
                "browser-call-start",
                "--run-dir",
                str(run_dir),
                "--input",
                str(readiness),
            )
            self.assertEqual(0, code, errors)
            specialist_before_path = Path(output[0]["before_sidecar"])
            specialist_before_bytes = specialist_before_path.read_bytes()
            fallback = write_json(
                workspace / "fallback.json",
                {
                    "assignment_id": "functional-a",
                    "failed_call_id": "specialist-readiness",
                    "lead_claim_id": "claim-lead",
                    "lead_readiness_call_id": "lead-readiness",
                    "status": "interrupted",
                    "interruption_reason": "ownership-conflict",
                    "worker_responsive": True,
                    "resulting_state": "The specialist-local numeric alias did not select the stable browser instance.",
                    "evidence_ids": [],
                },
            )
            code, output, errors = run_cli(
                "browser-lead-fallback",
                "--run-dir",
                str(run_dir),
                "--input",
                str(fallback),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(specialist_before_bytes, specialist_before_path.read_bytes())
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text()),
                allow_open_final=True,
            )
            lineage = state["attempt_lineages"][0]
            self.assertEqual(["interrupted", "active"], [item["status"] for item in lineage["segments"]])
            self.assertTrue(lineage["segments"][0]["termination_confirmed"])
            self.assertEqual([1, 2], [item["lease_generation"] for item in lineage["segments"]])
            self.assertEqual("revoked", state["claim_history"][3]["event_type"])
            self.assertEqual("claim-accepted", state["claim_history"][-1]["event_type"])
            self.assertEqual("1", state["browser_calls"][0]["before"]["session_browser_id"])
            self.assertEqual("2", state["browser_calls"][1]["before"]["session_browser_id"])
            self.assertIsNone(state["browser_calls"][1].get("after"))
            self.assertTrue(Path(output[0]["specialist_after_sidecar"]).is_file())
            self.assertTrue(Path(output[0]["lead_before_sidecar"]).is_file())

            lead_result = write_json(
                workspace / "lead-result.json",
                {
                    "call_id": "lead-readiness",
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "state_class": "ordinary",
                    "resulting_state": "The Lead selected the same stable browser instance through local alias 2.",
                    "evidence_ids": [],
                    "accessibility": {
                        "browser_id": "chrome-joe-5e0c73cc",
                        "session_browser_id": "2",
                        "tab_id": "tab-01",
                        "origin": "https://qa.example.test",
                        "surface_kind": "document",
                        "readable": True,
                        "attributable": True,
                        "control_plane_only": True,
                        "summary": "The exact stable claimed tab exposed a readable accessibility tree.",
                    },
                },
            )
            code, _, errors = run_cli(
                "browser-call-complete",
                "--run-dir",
                str(run_dir),
                "--input",
                str(lead_result),
            )
            self.assertEqual(0, code, errors)

            prior_state = (run_dir / "orchestration" / "state.json").read_bytes()
            code, _, _ = run_cli(
                "browser-lead-fallback",
                "--run-dir",
                str(run_dir),
                "--input",
                str(fallback),
            )
            self.assertEqual(3, code)
            self.assertEqual(prior_state, (run_dir / "orchestration" / "state.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
