#!/usr/bin/env python3
"""Focused CLI and persistence coverage for QA orchestration."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.constants import SCHEMA_VERSION, SKILL_VERSION
from qa_harness_lib.core import HarnessError, seal_artifact
from qa_harness_lib.orchestration import (
    initialize_reference_set_layout,
    initialize_run_layout,
    persist_browser_call_after,
    persist_browser_call_before,
)
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.test_orchestration_contract import (
    LEAD_ID,
    PLAN_DIGEST,
    RUN_ID,
    LINEAGE_ID,
    OrchestrationFixtures,
    RecoveryAndReducerTests,
)


class OrchestrationCliPersistenceTests(unittest.TestCase, OrchestrationFixtures):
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

    def test_cli_initializes_stable_run_and_emits_deterministic_status(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            code, output, errors = run_cli(
                "init-run", "--workspace-root", str(workspace), "--run-id", RUN_ID
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(RUN_ID, output[0]["run_id"])
            self.assertTrue((workspace / ".qa" / "references").is_dir())
            self.assertTrue((workspace / ".qa" / "runs" / RUN_ID).is_dir())
            state = RecoveryAndReducerTests.reducer_state(self)
            state_path = write_json(workspace / "reducer-state.json", state)
            action_path = workspace / "next-action.json"
            code, output, errors = run_cli(
                "run-status", "--input", str(state_path), "--out", str(action_path)
            )
            self.assertEqual(0, code, errors)
            self.assertEqual("retry-once", output[0]["kind"])
            self.assertEqual(output[0], json.loads(action_path.read_text(encoding="utf-8")))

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
                return seal_artifact({
                    "schema_version": SCHEMA_VERSION,
                    "kind": "orchestration-state",
                    "run_id": RUN_ID,
                    "plan_digest": PLAN_DIGEST,
                    "lead_agent_id": LEAD_ID,
                    "browser_resources": [self.resource()],
                    "assignment_locks": [self.assignment()],
                    "authorizations": [],
                    "claim_history": self.claim_history()[:3],
                    "attempt_lineages": [self.lineage()],
                    "browser_calls": [{
                        "before": current_before,
                        **({"after": after} if after is not None else {}),
                    }],
                    "blockers": [],
                })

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
