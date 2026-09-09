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
    validate_handoff_terminal_segment,
    validate_orchestration_state,
)
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_result_fixtures import handoff_fixture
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
                str(setup_path),
            )
            self.assertEqual(0, code, errors)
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

            readiness_intent = write_json(
                workspace / "readiness-intent.json",
                {
                    "assignment_id": "functional-a",
                    "call_id": "readiness-functional-a",
                    "operation": "Read the claimed tab accessibility tree.",
                    "operation_kind": "accessibility-readiness",
                    "mutation_intent": False,
                    "timeout_ms": 30000,
                    "repeatability": "repeat-safe",
                    "intended_effect": "Verify the exact claimed tab is readable.",
                    "expected_state": "The claimed application document is attributable and readable.",
                },
            )
            self.assertEqual(
                0,
                run_cli(
                    "browser-call-start",
                    "--run-dir",
                    str(run_dir),
                    "--input",
                    str(readiness_intent),
                )[0],
            )
            readiness_result = write_json(
                workspace / "readiness-result.json",
                {
                    "call_id": "readiness-functional-a",
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "state_class": "ordinary",
                    "resulting_state": "The assigned tab exposed the application document.",
                    "evidence_ids": [],
                    "accessibility": self.accessibility(),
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

            operation_intent = write_json(
                workspace / "operation-intent.json",
                {
                    "assignment_id": "functional-a",
                    "call_id": "inspect-checkout",
                    "operation": "Inspect the assigned checkout checkpoint.",
                    "operation_kind": "read-only",
                    "mutation_intent": False,
                    "timeout_ms": 30000,
                    "repeatability": "repeat-safe",
                    "intended_effect": "Observe the assigned product state.",
                    "expected_state": "The checkout checkpoint is observable.",
                },
            )
            self.assertEqual(
                0,
                run_cli(
                    "browser-call-start",
                    "--run-dir",
                    str(run_dir),
                    "--input",
                    str(operation_intent),
                )[0],
            )
            operation_result = write_json(
                workspace / "operation-result.json",
                {
                    "call_id": "inspect-checkout",
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "state_class": "terminal",
                    "resulting_state": "The assigned product checkpoint was observed.",
                    "evidence_ids": [],
                },
            )
            self.assertEqual(
                0,
                run_cli(
                    "browser-call-complete",
                    "--run-dir",
                    str(run_dir),
                    "--input",
                    str(operation_result),
                )[0],
            )
            for event_type in ("release-requested", "release-confirmed"):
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
            self.assertEqual(4, len(list((run_dir / "orchestration" / "browser-calls" / lineage_id).glob("*.json"))))
            packet = json.loads(
                (run_dir / "packets" / "functional-a" / "packet.json").read_text()
            )
            handoff = handoff_fixture()
            handoff["packet_digest"] = packet["content_digest"]
            handoff["attempt_lineage_id"] = lineage_id
            handoff["cleanup"]["artifacts"][0]["artifact_id"] = authority[
                "cleanup_artifact_id"
            ]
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
