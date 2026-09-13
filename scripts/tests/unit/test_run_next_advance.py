"""Local advancement preserves input, browser, role and run boundaries."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.cli import advance
from qa_harness_lib.cli.parser import build_parser
from scripts.tests.unit.harness_browser_fixtures import bootstrap_observation
from scripts.tests.unit.run_next_test_fixtures import validate_cli_run_next_batch
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_orchestration_knowledge_gate import learning_plan
from scripts.tests.unit.test_run_next import browser_setup

WHEN = "2026-09-10T14:10:00Z"


class RunNextAdvanceTests(unittest.TestCase):
    def test_real_bootstrap_advances_to_browser_boundary_with_nonoverlapping_effort(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary).resolve()
            plan = learning_plan()
            code, output, errors = run_cli(
                "init-run", "--workspace-root", str(workspace),
                "--run-id", plan["run_id"], "--as-of", WHEN,
            )
            self.assertEqual(0, code, errors)
            run = Path(output[-1]["run_dir"])
            qh.atomic_write_json(run / "intake.json", plan["contract"]["intake"])
            source = run / "source-plan.json"
            qh.atomic_write_json(source, plan)
            code, _, errors = run_cli("agent-packets", "--plan", str(source), "--run-dir", str(run))
            self.assertEqual(0, code, errors)
            arguments = ["run-next", "--run-dir", str(run), "--evaluated-at", WHEN, "--advance"]
            code, output, errors = run_cli(*arguments)
            self.assertEqual(0, code, errors)
            batch = validate_cli_run_next_batch(output)
            self.assertEqual("orchestration-setup-required", batch["actions"][0]["reason_code"])
            qh.atomic_write_json(run / "orchestration/setup.json", browser_setup(plan))
            code, output, errors = run_cli(*arguments)
            self.assertEqual(0, code, errors)
            self.assertEqual("browser-bootstrap-observation-required", output[0]["actions"][0]["reason_code"])
            qh.atomic_write_json(run / "orchestration/bootstrap-observation.json", bootstrap_observation(plan))
            with patch.object(advance, "record_command", wraps=advance.record_command) as recorded:
                code, output, errors = run_cli(*arguments)
            self.assertEqual(0, code, errors)
            batch = validate_cli_run_next_batch(output)
            self.assertTrue(batch["actions"])
            self.assertTrue(all(a["reason_code"] == "browser-binding-open-required" for a in batch["actions"]))
            self.assertEqual(
                ["run-next", "browser-bootstrap-preflight", "run-next", "orchestration-init", "run-next", "orchestration-schedule-ready", "run-next"],
                [call.args[0].command for call in recorded.call_args_list],
            )
            state = qh.read_json(run / "orchestration/state.json")
            self.assertEqual([], state["browser_calls"])
            # A subsequent call rechecks changed authority even within this
            # Python process; no prior validation grants durable permission.
            state["assignment_lanes"][0]["status"] = "completed"
            qh.atomic_write_json(run / "orchestration/state.json", state)
            code, _, errors = run_cli(*arguments)
            self.assertNotEqual(0, code)
            self.assertTrue(errors)

    def action(self, run: Path) -> dict:
        return {
            "action_id": "fixture-action", "action_kind": "command",
            "reason_code": "orchestration-schedule-required",
            "required_actor": {"role": "lead"}, "required_input": None,
            "command": "python3",
            "argv": [advance.HARNESS_PATH, "orchestration-schedule-ready", "--run-dir", str(run), "--expected-state-digest", "sha256:" + "0" * 64],
            "paths": {"run": str(run)}, "authority_digests": [],
        }

    def test_unsafe_or_interactive_commands_are_never_advanced(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = Path(temporary).resolve()
            original = self.action(run)
            changes = [
                {"action_kind": "input-required"},
                {"required_input": {"path": str(run / "already-present.json")}},
                {"required_actor": {"role": "functional"}},
                {"reason_code": "browser-call-start-required"},
                {"reason_code": "ticket-action-required"},
                {"reason_code": "memory-review-required"},
                {"command": "sh"},
                {"argv": ["/other/qa_harness.py", *original["argv"][1:]]},
                {"argv": [advance.HARNESS_PATH, "memory-review", *original["argv"][2:]]},
            ]
            parser = build_parser()
            for change in changes:
                with self.subTest(change=change):
                    self.assertIsNone(advance._local_arguments({**original, **change}, run, parser))

    def test_path_scope_checks_arguments_authorities_and_symlinks(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            run = root / "run"
            run.mkdir()
            (run / "escape").symlink_to(root, target_is_directory=True)
            original = self.action(run)
            for change in (
                {"paths": {"outside": str(root / "file.json")}},
                {"authority_digests": [{"path": str(run / "escape/file.json")}]},
                {"argv": [advance.HARNESS_PATH, "orchestration-schedule-ready", "--run-dir", str(root), "--expected-state-digest", "sha256:" + "0" * 64]},
            ):
                with self.subTest(change=change), self.assertRaisesRegex(qh.HarnessError, "escapes the current run"):
                    advance._local_arguments({**original, **change}, run, build_parser())

    def test_no_progress_is_not_replayed_and_final_batch_stays_visible(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = Path(temporary).resolve()
            action = self.action(run)
            batch = {"disposition": "actions", "actions": [action]}
            calls = []
            def dispatch(args, emit):
                calls.append(args.command)
                if args.command == "run-next":
                    emit(copy.deepcopy(batch))
                return 0
            args = Namespace(command="run-next", run_dir=run, evaluated_at=WHEN, assignment_id=None, advance=True)
            emitted = []
            with patch.object(advance, "validated_run_dir", return_value=(run, None)), patch("qa_harness_lib.cli.commands.dispatch", side_effect=dispatch):
                self.assertEqual(0, advance.advance_run(args, emitted.append))
            self.assertEqual(["run-next", "orchestration-schedule-ready", "run-next"], calls)
            self.assertEqual([batch], emitted)

    def test_advancement_is_bounded_even_when_every_action_changes(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = Path(temporary).resolve()
            calls = []
            def dispatch(args, emit):
                calls.append(args.command)
                if args.command == "run-next":
                    emit({"disposition": "actions", "actions": [{**self.action(run), "action_id": str(len(calls))}]})
                return 0
            args = Namespace(command="run-next", run_dir=run, evaluated_at=WHEN, assignment_id=None, advance=True)
            emitted = []
            with patch.object(advance, "validated_run_dir", return_value=(run, None)), patch.object(advance, "MAX_ADVANCE_COMMANDS", 2), patch("qa_harness_lib.cli.commands.dispatch", side_effect=dispatch):
                self.assertEqual(0, advance.advance_run(args, emitted.append))
            self.assertEqual(2, calls.count("orchestration-schedule-ready"))
            self.assertEqual(1, len(emitted))
            self.assertEqual("5", emitted[0]["actions"][0]["action_id"])

    def test_assignment_scoped_advance_is_rejected(self):
        code, _, errors = run_cli("run-next", "--run-dir", "/unused", "--evaluated-at", WHEN, "--assignment-id", "functional-a", "--advance")
        self.assertNotEqual(0, code)
        self.assertIn("Lead-only", errors[0]["error"]["message"])

    def test_failed_local_command_stops_with_its_result_and_failed_effort(self):
        with tempfile.TemporaryDirectory() as temporary:
            run = Path(temporary).resolve()
            calls = []
            def dispatch(args, emit):
                calls.append(args.command)
                if args.command == "run-next":
                    emit({"disposition": "actions", "actions": [self.action(run)]})
                    return 0
                emit({"ok": False, "reason": "fixture-command-failure"})
                return 3
            args = Namespace(command="run-next", run_dir=run, evaluated_at=WHEN, assignment_id=None, advance=True)
            emitted = []
            with patch.object(advance, "validated_run_dir", return_value=(run, None)), patch("qa_harness_lib.cli.commands.dispatch", side_effect=dispatch), patch.object(advance, "record_command") as recorded:
                self.assertEqual(3, advance.advance_run(args, emitted.append))
            self.assertEqual(["run-next", "orchestration-schedule-ready"], calls)
            self.assertEqual([{"ok": False, "reason": "fixture-command-failure"}], emitted)
            self.assertEqual([True, False], [call.args[2] for call in recorded.call_args_list])


if __name__ == "__main__":
    unittest.main()
