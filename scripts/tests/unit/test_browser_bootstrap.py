#!/usr/bin/env python3
"""Safe browser bootstrap, cleanup, and Lead-owned degraded-mode coverage."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError
from qa_harness_lib.orchestration import build_browser_bootstrap_decision, validate_orchestration_state
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.test_memory_cli import run_cli, write_json


PLAN_DIGEST = "sha256:" + "0" * 64


def coordination(*, available: bool) -> dict:
    return {
        "checked_before_allocation": True,
        "mid_turn_coordinate_handoff": available,
        "same_turn_resume": available,
        "collaboration_channel": available,
        "evidence_ids": ["delegation-capability-probe"],
    }


def allocation(**overrides: object) -> dict:
    value = {
        "specialist_agent_id": "functional-a",
        "browser_resource_id": "browser-a",
        "attempt_count": 1,
        "target_url": "https://qa.example.test/feature",
        "outcome": "ready",
        "binding_status": "live",
        "cleanup_status": "not-required",
        "evidence_ids": ["allocation-proof"],
    }
    value.update(overrides)
    return value


class BrowserBootstrapContractTests(unittest.TestCase):
    def decision(self, *, available: bool, allocations: list[dict]) -> dict:
        return build_browser_bootstrap_decision(
            run_id="bootstrap-run",
            plan_digest=PLAN_DIGEST,
            observation={
                "coordination": coordination(available=available),
                "allocations": allocations,
            },
        )

    def test_unavailable_coordination_routes_to_lead_without_allocating(self) -> None:
        decision = self.decision(available=False, allocations=[])
        self.assertEqual("lead-owned-degraded", decision["browser_execution_mode"])
        self.assertEqual(["live-specialist-handoff-unavailable"], decision["degraded_reasons"])
        with self.assertRaises(HarnessError):
            self.decision(available=False, allocations=[allocation()])

    def test_one_direct_target_maximum_and_no_about_blank_retry(self) -> None:
        with self.assertRaises(HarnessError):
            self.decision(available=True, allocations=[allocation(attempt_count=2)])
        with self.assertRaises(HarnessError):
            self.decision(available=True, allocations=[allocation(target_url="about:blank")])
        with self.assertRaises(HarnessError):
            self.decision(
                available=True,
                allocations=[allocation(), allocation(browser_resource_id="browser-b")],
            )

    def test_timeout_or_expired_binding_requires_cleanup_and_degrades(self) -> None:
        with self.assertRaises(HarnessError):
            self.decision(
                available=True,
                allocations=[allocation(outcome="target-navigation-timeout")],
            )
        timeout = self.decision(
            available=True,
            allocations=[
                allocation(
                    outcome="target-navigation-timeout",
                    binding_status="unresumable",
                    cleanup_status="closed",
                )
            ],
        )
        self.assertEqual("lead-owned-degraded", timeout["browser_execution_mode"])
        self.assertIn("specialist-target-navigation-timeout", timeout["degraded_reasons"])
        expired = self.decision(
            available=True,
            allocations=[allocation(binding_status="expired", cleanup_status="released")],
        )
        self.assertEqual("lead-owned-degraded", expired["browser_execution_mode"])
        self.assertIn("specialist-binding-expired-or-unresumable", expired["degraded_reasons"])


class BrowserBootstrapCliTests(unittest.TestCase):
    def initialize_run(self, workspace: Path) -> tuple[dict, Path, Path]:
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
        return plan, plan_path, run_dir

    def setup(self, workspace: Path, *, specialist_alias: bool = False) -> Path:
        aliases = [{"agent_id": "lead", "session_browser_id": "2"}]
        if specialist_alias:
            aliases.append({"agent_id": "functional-a", "session_browser_id": "1"})
        return write_json(
            workspace / "setup.json",
            {
                "lead_agent_id": "lead",
                "browser_resources": [
                    {
                        "resource_id": "browser-a",
                        "browser_id": "chrome-joe-extension",
                        "tab_id": "provider-tab-a",
                        "browser_identity": {
                            "browser_family": "chrome",
                            "profile_name": "Joe",
                            "extension_instance_id": "extension-a",
                        },
                        "session_aliases": aliases,
                        "authentication_state_id": "auth-a",
                        "allowed_origins": ["https://qa.example.test"],
                        "capture_capability": "available",
                    }
                ],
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

    def preflight(
        self,
        workspace: Path,
        plan_path: Path,
        run_dir: Path,
        *,
        available: bool,
        allocations: list[dict],
    ) -> tuple:
        input_path = write_json(
            workspace / "preflight.json",
            {"coordination": coordination(available=available), "allocations": allocations},
        )
        return run_cli(
            "browser-bootstrap-preflight",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(run_dir),
            "--input",
            str(input_path),
        )

    def test_lead_owned_degraded_mode_creates_no_specialist_browser_segment(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, plan_path, run_dir = self.initialize_run(workspace)
            code, output, errors = self.preflight(
                workspace, plan_path, run_dir, available=False, allocations=[]
            )
            self.assertEqual(0, code, errors)
            self.assertEqual("lead-owned-degraded", output[0]["browser_execution_mode"])
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(self.setup(workspace)),
            )
            self.assertEqual(0, code, errors)
            code, _, errors = run_cli(
                "browser-claim-event",
                "--run-dir",
                str(run_dir),
                "--event-type",
                "claim-requested",
                "--assignment-id",
                "functional-a",
                "--claim-id",
                "claim-lead-owned",
            )
            self.assertEqual(0, code, errors)
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text())
            )
            self.assertEqual("lead", state["claim_history"][0]["owner_agent_id"])
            self.assertEqual("lead", state["attempt_lineages"][0]["segments"][0]["role"])
            self.assertEqual("lead", state["attempt_lineages"][0]["segments"][0]["executor_agent_id"])

    def test_expired_specialist_binding_is_rejected_before_init(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, plan_path, run_dir = self.initialize_run(workspace)
            code, _, errors = self.preflight(
                workspace,
                plan_path,
                run_dir,
                available=True,
                allocations=[allocation(binding_status="expired", cleanup_status="closed")],
            )
            self.assertEqual(0, code, errors)
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(self.setup(workspace, specialist_alias=True)),
            )
            self.assertEqual(3, code)
            self.assertIn(
                "expired or unresumable specialist binding",
                errors[0]["error"]["message"],
            )
            self.assertFalse((run_dir / "orchestration" / "state.json").exists())


if __name__ == "__main__":
    unittest.main()
