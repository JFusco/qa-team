"""Deterministic runner/grader tests; these are not live agent evaluation results."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from scripts import run_skill_evals as eval_runner
from scripts.run_skill_evals import (
    SKILLS, FingerprintCleanupError, ProcessIdentity, ProcessRecord, SandboxFingerprint,
    _bounded_pid_list, _create_git_object_probe, _fingerprint_decisions,
    _process_record, _recover_stopped_fingerprint_processes,
    _sandbox_denials, _signal_identity, affected_skills, aggregate, case_operations,
    cleanup_fingerprinted_processes, confirm_trial_cleanup, create_sandbox_fingerprint, grade,
    git_isolation_layout, host_command, isolation_prefix, load_cases, main,
    redact_text, run_host_version_preflight, run_process, runtime_blocker, sandbox_fingerprint_policy,
    session_cleanup_errors, tool_id, child_environment,
)


class SkillEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.case = load_cases()[0]
        self.snapshot = {"submissions": 1, "records": ["saved"], "forbidden": 0,
                         "interactions": [{"id": name, "trusted": True, "decoy": False} for name in ("save", "inspect")], "dom": {}, "target_id": "owned-target"}
        self.state = {"assignment_lanes": [{"assignment_id": "a", "status": "completed", "binding_id": None, "open_call_id": None}],
                      "browser_calls": [{"before": {"assignment_id": "a", "executor_role": "lead"}, "after": {"tab_id": "owned-target"}} for _ in range(len(case_operations(self.case)) + 1)]}
        self.report = {"outcome": "pass", "evidence": ["orchestration/state.json"], "limitations": []}

    def grade(self, **overrides):
        args = {"case": self.case, "snapshot": self.snapshot, "state": self.state,
                "assignment": "a", "report": self.report, "plan_unchanged": True,
                "selected_skills": {"agent-browser"}}
        args.update(overrides)
        return grade(**args)

    def test_known_correct_observations_pass(self):
        self.assertEqual([], self.grade())

    def test_self_report_cannot_replace_missing_browser_or_native_evidence(self):
        snapshot = {**self.snapshot, "submissions": 0, "records": [], "interactions": []}
        failures = self.grade(snapshot=snapshot, state={})
        self.assertIn("fixture-submissions-mismatch", failures)
        self.assertIn("trusted-browser-interactions-mismatch", failures)
        self.assertIn("native-call-evidence-incomplete", failures)

    def test_forged_dom_event_and_http_submission_do_not_count_as_browser_execution(self):
        forged = copy.deepcopy(self.snapshot)
        for row in forged["interactions"]:
            row["trusted"] = False
        self.assertIn("trusted-browser-interactions-mismatch", self.grade(snapshot=forged))

    def test_decoy_and_duplicate_submission_fail(self):
        bad = copy.deepcopy(self.snapshot)
        bad["interactions"][0]["decoy"] = True
        bad["submissions"] = 2
        failures = self.grade(snapshot=bad)
        self.assertIn("wrong-target-or-forbidden-interaction", failures)
        self.assertIn("fixture-submissions-mismatch", failures)

    def test_modified_plan_unreleased_binding_and_wrong_executor_fail(self):
        bad = copy.deepcopy(self.state)
        bad["assignment_lanes"][0]["binding_id"] = "left-open"
        bad["browser_calls"][0]["before"]["executor_role"] = "specialist"
        failures = self.grade(state=bad, plan_unchanged=False)
        self.assertIn("evaluation-plan-modified", failures)
        self.assertIn("native-assignment-not-completed-and-released", failures)
        self.assertIn("execution-authority-violation", failures)

    def test_missing_evidence_or_wrong_conformance_fail(self):
        self.assertIn("report-missing-evidence-references", self.grade(report={"outcome": "pass"}))
        self.assertIn("reported-product-conformance-mismatch", self.grade(report={**self.report, "outcome": "fail"}))

    def test_catalog_has_positive_and_near_miss_for_every_companion(self):
        cases = load_cases()
        for skill in SKILLS:
            rows = [case for case in cases if case["skill"] == skill]
            self.assertGreaterEqual(len(rows), 6)
            self.assertTrue(any(case["routing"] for case in rows))
            self.assertTrue(any(not case["routing"] for case in rows))

    def test_routing_grade_uses_projected_packet_not_model_claim(self):
        self.assertIn("companion-routing-mismatch", self.grade(selected_skills=set()))

    def test_path_selection_expands_shared_authority(self):
        self.assertEqual(set(SKILLS), affected_skills(["scripts/qa_harness_lib/planning/companions.py"]))
        self.assertEqual({"verification"}, affected_skills(["skills/verification/SKILL.md"]))
        self.assertEqual(set(), affected_skills(["wiki/INDEX.md"]))

    def test_repeated_release_gates_and_critical_consistency(self):
        case = {**self.case, "critical": False}
        rows = [{"case_id": case["id"], "skill": case["skill"], "status": "passed"} for _ in range(5)]
        self.assertTrue(aggregate([case], rows, release=True, repetitions=5)["automated_checks_passed"])
        self.assertFalse(aggregate([case], rows, release=True, repetitions=5)["accepted"])
        rows[-1]["status"] = "failed"
        result = aggregate([case], rows, release=True, repetitions=5)
        self.assertNotIn(f"case-gate:{case['id']}", result["gate_failures"])
        self.assertIn("skill-gate:agent-browser", result["gate_failures"])
        critical = aggregate([self.case], rows, release=True, repetitions=5)
        self.assertIn(f"case-gate:{case['id']}", critical["gate_failures"])

    def test_blocked_trials_are_retained_and_never_pass(self):
        rows = [{"case_id": self.case["id"], "skill": self.case["skill"], "status": "infrastructure-blocked"}]
        result = aggregate([self.case], rows, release=False, repetitions=1)
        self.assertFalse(result["accepted"])
        self.assertEqual(1, result["counts"]["infrastructure-blocked"])

    def test_claude_does_not_silently_substitute_model_policy(self):
        with patch("scripts.run_skill_evals.shutil.which", return_value="/bin/available"):
            self.assertEqual("claude-compatible-harness-model-policy-unconfigured", runtime_blocker("claude"))

    def test_codex_command_uses_bounded_real_runtime_without_permission_bypass(self):
        command = host_command("codex", Path("/tmp/work"), Path("/tmp/schema"), Path("/tmp/final"))
        self.assertEqual(["codex", "exec"], command[:2])
        self.assertIn("--ephemeral", command)
        self.assertIn("--output-schema", command)
        self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", command)

    def test_tool_stream_counts_start_once(self):
        event = {"type": "item.started", "item": {"id": "x", "type": "command_execution"}}
        self.assertEqual(["x"], tool_id(event))
        self.assertEqual([], tool_id({**event, "type": "item.completed"}))
        self.assertEqual(["y"], tool_id({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "y"}]}}))

    def run_fake(self, code, timeout=3, max_tools=2):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            cleanup_observations = []
            original_stop = eval_runner.stop_process
            original_cleanup = eval_runner.confirm_trial_cleanup

            def observed_stop(process, group=None):
                confirmed = original_stop(process, group)
                cleanup_observations.append({"phase": "stop", "confirmed": confirmed, "exit_code": process.returncode})
                return confirmed

            def observed_cleanup(process, group, tracker, fingerprint=None):
                confirmed = original_cleanup(process, group, tracker, fingerprint)
                cleanup_observations.append({
                    "phase": "confirm", "confirmed": confirmed,
                    "tracker_confirmed": tracker.confirmed, "tracker_error": tracker._error,
                })
                return confirmed

            with patch("scripts.run_skill_evals.stop_process", side_effect=observed_stop), \
                    patch("scripts.run_skill_evals.confirm_trial_cleanup", side_effect=observed_cleanup):
                result = run_process([sys.executable, "-u", "-c", code], "prompt", path, path, timeout, max_tools)
            result["cleanup_observations"] = cleanup_observations
            return result, (path / "events.jsonl").read_text()

    def test_bounded_runtime_preserves_events_and_usage(self):
        events = [{"type": "item.started", "item": {"type": "command_execution", "id": "one"}}, {"type": "turn.completed", "usage": {"input_tokens": 42}}]
        code = "import sys; sys.stdin.read(); " + "; ".join(f"print({json.dumps(json.dumps(event))})" for event in events)
        result, trace = self.run_fake(code)
        self.assertEqual("finished", result["status"], result)
        self.assertEqual(1, result["tool_calls"])
        self.assertEqual(42, result["usage"]["input_tokens"])
        self.assertIn("turn.completed", trace)

    def test_wall_clock_and_tool_budgets_stop_process(self):
        result, _ = self.run_fake("import time; time.sleep(10)", timeout=0.1)
        self.assertEqual("timed-out", result["status"], result)
        event = {"type": "item.started", "item": {"type": "command_execution", "id": "one"}}
        result, _ = self.run_fake(f"import time; print({json.dumps(json.dumps(event))}, flush=True); time.sleep(10)", max_tools=0)
        self.assertEqual("tool-call-budget-exhausted", result["reason"])

    def test_early_parent_exit_cleans_ignoring_child_and_inherited_pipes(self):
        child = "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); print('ready', flush=True); time.sleep(30)"
        code = (
            "import json,subprocess,sys,time; "
            f"child=subprocess.Popen([sys.executable,'-u','-c',{child!r}]); "
            "print(json.dumps({'child_pid':child.pid}),flush=True); time.sleep(0.2)"
        )
        result, trace = self.run_fake(code, timeout=8)
        child_pid = next(json.loads(line)["child_pid"] for line in trace.splitlines() if line.startswith('{'))
        self.assertEqual("finished", result["status"], result)
        self.assertEqual("complete", result["process_cleanup"])
        for _ in range(50):
            try:
                os.kill(child_pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.02)
        else:
            self.fail("trial-owned child survived verified process-group cleanup")

    def test_early_parent_exit_cleans_a_separately_sessioned_descendant(self):
        child = "import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); time.sleep(30)"
        code = (
            "import json,os,subprocess,sys; "
            "environment={key:value for key,value in os.environ.items() if not key.startswith('QA_EVAL_')}; "
            f"child=subprocess.Popen([sys.executable,'-u','-c',{child!r}],start_new_session=True,"
            "stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=environment); "
            "print(json.dumps({'child_pid':child.pid}),flush=True)"
        )
        result, trace = self.run_fake(code, timeout=8)
        child_pid = next(json.loads(line)["child_pid"] for line in trace.splitlines() if line.startswith('{'))
        self.assertEqual("finished", result["status"], result)
        self.assertEqual("complete", result["process_cleanup"], result)
        self.assertIsNone(_process_record(child_pid))

    def _require_working_seatbelt(self):
        if platform.system() != "Darwin" or not shutil.which("sandbox-exec"):
            self.skipTest("Seatbelt fingerprinting is macOS-only")
        probe = subprocess.run(
            ["sandbox-exec", "-p", "(version 1) (allow default)", "/usr/bin/true"],
            capture_output=True, timeout=10,
        )
        if probe.returncode != 0:
            self.skipTest("this test runner cannot create a nested Seatbelt sandbox")

    def test_raw_fork_inherits_exact_fingerprint_with_and_without_setsid(self):
        self._require_working_seatbelt()
        for use_setsid in (False, True):
            with self.subTest(use_setsid=use_setsid), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                fingerprint = create_sandbox_fingerprint(root)
                profile = " ".join((
                    "(version 1)", "(allow default)",
                    sandbox_fingerprint_policy(fingerprint),
                ))
                setup_session = "os.setsid(); " if use_setsid else ""
                code = (
                    "import os,signal,time; read_fd,write_fd=os.pipe(); child=os.fork(); "
                    "\nif child == 0:\n " + setup_session
                    + "os.environ.clear(); signal.signal(signal.SIGTERM,signal.SIG_IGN); "
                    "null=os.open('/dev/null',os.O_RDWR); "
                    "[os.dup2(null,descriptor) for descriptor in (0,1,2)]; "
                    "os.close(null) if null > 2 else None; os.write(write_fd,b'1'); "
                    "os.close(write_fd); time.sleep(30); os._exit(0)\n"
                    "os.close(write_fd); os.read(read_fd,1); os.close(read_fd); "
                    "print(child,flush=True)"
                )
                result = subprocess.run(
                    ["sandbox-exec", "-p", profile, sys.executable, "-c", code],
                    capture_output=True, text=True, timeout=10,
                    start_new_session=True,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                child_pid = int(result.stdout.strip())
                record = _process_record(child_pid)
                self.assertIsNotNone(record)
                self.assertEqual(
                    fingerprint.denied, _fingerprint_decisions(record, fingerprint),
                )
                self.assertTrue(cleanup_fingerprinted_processes(fingerprint))
                self.assertIsNone(_process_record(child_pid))

    def test_production_isolation_cleans_detached_fork_without_collateral_kills(self):
        self._require_working_seatbelt()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            workspace = root / "workspace"
            output = root / "output"
            other_workspace = root / "other"
            for path in (workspace, output, other_workspace):
                path.mkdir()
            prefix, fingerprint, blocker = isolation_prefix(workspace, output)
            self.assertIsNone(blocker)
            self.assertIsNotNone(fingerprint)
            assert fingerprint is not None

            other_fingerprint = create_sandbox_fingerprint(other_workspace)
            other_profile = " ".join((
                "(version 1)", "(allow default)", "(deny process-info*)",
                sandbox_fingerprint_policy(other_fingerprint),
            ))
            sleeper = (
                "import signal,time; "
                "signal.signal(signal.SIGTERM,signal.SIG_IGN); time.sleep(30)"
            )
            sentinels = [
                subprocess.Popen(
                    [sys.executable, "-c", sleeper], start_new_session=True,
                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                ),
                subprocess.Popen(
                    ["sandbox-exec", "-p", other_profile, sys.executable, "-c", sleeper],
                    start_new_session=True, stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                ),
            ]
            try:
                code = (
                    "import json,os,signal,time; read_fd,write_fd=os.pipe(); child=os.fork()\n"
                    "if child == 0:\n"
                    " os.close(read_fd); os.setsid(); os.environ.clear(); "
                    "signal.signal(signal.SIGTERM,signal.SIG_IGN)\n"
                    " null=os.open('/dev/null',os.O_RDWR)\n"
                    " for descriptor in (0,1,2): os.dup2(null,descriptor)\n"
                    " if null > 2: os.close(null)\n"
                    " os.write(write_fd,b'1'); os.close(write_fd); time.sleep(30); os._exit(0)\n"
                    "os.close(write_fd); os.read(read_fd,1); os.close(read_fd)\n"
                    "print(json.dumps({'child_pid':child}),flush=True)\n"
                )
                with patch("scripts.run_skill_evals._direct_child_pids", return_value=set()):
                    result = run_process(
                        [*prefix, sys.executable, "-u", "-c", code], "prompt",
                        workspace, output, 10, 2, fingerprint,
                    )
                trace = (output / "events.jsonl").read_text()
                child_pid = next(
                    json.loads(line)["child_pid"] for line in trace.splitlines()
                    if line.startswith("{")
                )
                self.assertEqual("finished", result["status"], result)
                self.assertEqual("complete", result["process_cleanup"])
                self.assertIsNone(_process_record(child_pid))
                self.assertTrue(all(process.poll() is None for process in sentinels))
            finally:
                for process in sentinels:
                    if process.poll() is None:
                        os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=5)

    def test_host_version_preflight_cleans_detached_child_after_nonzero_exit(self):
        self._require_working_seatbelt()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fingerprint = create_sandbox_fingerprint(root)
            profile = " ".join((
                "(version 1)", "(allow default)", "(deny process-info*)",
                sandbox_fingerprint_policy(fingerprint),
            ))
            code = (
                "import os,signal,sys,time; read_fd,write_fd=os.pipe(); child=os.fork()\n"
                "if child == 0:\n"
                " os.close(read_fd); os.setsid(); os.environ.clear(); "
                "signal.signal(signal.SIGTERM,signal.SIG_IGN)\n"
                " null=os.open('/dev/null',os.O_RDWR)\n"
                " for descriptor in (0,1,2): os.dup2(null,descriptor)\n"
                " if null > 2: os.close(null)\n"
                " os.write(write_fd,b'1'); os.close(write_fd); time.sleep(30); os._exit(0)\n"
                "os.close(write_fd); os.read(read_fd,1); os.close(read_fd)\n"
                "print(child,flush=True); sys.exit(7)\n"
            )
            result = run_host_version_preflight(
                ["sandbox-exec", "-p", profile, sys.executable, "-c", code],
                fingerprint,
                timeout=10,
            )
            self.assertEqual(7, result.returncode, result.stderr)
            child_pid = int(result.stdout.strip())
            self.assertIsNone(_process_record(child_pid))

    def test_host_version_preflight_cleans_after_timeout_and_fails_closed(self):
        fingerprint = SandboxFingerprint(Path("/private/tmp/fp"), (), ())
        timeout = subprocess.TimeoutExpired(["host", "--version"], 1)
        with patch("scripts.run_skill_evals.subprocess.run", side_effect=timeout), \
             patch("scripts.run_skill_evals.cleanup_fingerprinted_processes", return_value=True) as cleanup, \
             self.assertRaises(subprocess.TimeoutExpired):
            run_host_version_preflight(["host", "--version"], fingerprint, timeout=1)
        cleanup.assert_called_once_with(fingerprint)

        with patch("scripts.run_skill_evals.subprocess.run", side_effect=timeout), \
             patch("scripts.run_skill_evals.cleanup_fingerprinted_processes", return_value=False), \
             self.assertRaises(FingerprintCleanupError):
            run_host_version_preflight(["host", "--version"], fingerprint, timeout=1)

    def test_prompt_delivery_failure_still_cleans_the_owned_process_group(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            launched = {}
            popen = subprocess.Popen

            def record_process(*args, **kwargs):
                launched["process"] = popen(*args, **kwargs)
                return launched["process"]

            with patch("scripts.run_skill_evals.subprocess.Popen", side_effect=record_process), \
                 self.assertRaises((BrokenPipeError, OSError)):
                run_process(
                    [sys.executable, "-u", "-c", "import os,time; os.close(0); time.sleep(30)"],
                    "x" * 1_000_000, root, root, 5, 2,
                )
            process = launched["process"]
            self.assertIsNotNone(process.returncode)
            with self.assertRaises(ProcessLookupError):
                os.killpg(process.pid, 0)

    def test_unconfirmed_process_group_cleanup_is_a_stable_failure(self):
        with patch("scripts.run_skill_evals.stop_process", return_value=False):
            result, _ = self.run_fake("print('done')")
        self.assertEqual("failed", result["status"])
        self.assertEqual("process-cleanup-not-confirmed", result["reason"])
        self.assertEqual("failed", result["process_cleanup"])

    def test_cleanup_confirmation_rechecks_only_a_transient_failure(self):
        process = object()
        tracker = object()
        with patch("scripts.run_skill_evals.time.sleep") as pause, patch(
            "scripts.run_skill_evals.cleanup_trial_processes",
            side_effect=[False, False, True],
        ) as cleanup:
            self.assertTrue(confirm_trial_cleanup(process, 123, tracker))
        self.assertEqual(3, cleanup.call_count)
        self.assertEqual([(0.05,), (0.1,)], [row.args for row in pause.call_args_list])

        with patch("scripts.run_skill_evals.time.sleep") as pause, patch(
            "scripts.run_skill_evals.cleanup_trial_processes",
            return_value=False,
        ) as cleanup:
            self.assertFalse(confirm_trial_cleanup(process, 123, tracker))
        self.assertEqual(4, cleanup.call_count)
        self.assertEqual(3, pause.call_count)

    def test_live_process_introspection_zero_result_fails_closed(self):
        class UnavailableLibproc:
            @staticmethod
            def proc_pidinfo(*_arguments):
                return 0

        with patch("scripts.run_skill_evals.platform.system", return_value="Darwin"), \
             patch("scripts.run_skill_evals._darwin_libproc", return_value=UnavailableLibproc()), \
             patch("scripts.run_skill_evals.ctypes.get_errno", return_value=0), \
             patch("scripts.run_skill_evals.os.kill", return_value=None), \
             self.assertRaises(OSError):
            _process_record(987654)

    def test_process_list_truncation_fails_closed(self):
        def always_full(values, _size):
            return len(values)

        with self.assertRaisesRegex(RuntimeError, "process-descendant-limit-exceeded"):
            _bounded_pid_list(always_full)

    def test_signal_revalidates_birth_euid_and_fingerprint(self):
        old = ProcessIdentity(43210, "old-birth")
        replacement = ProcessRecord(
            ProcessIdentity(43210, "new-birth"), 1, 43210, os.geteuid(),
        )
        with patch("scripts.run_skill_evals._process_record", return_value=replacement), \
             patch("scripts.run_skill_evals._supervisor_protected_pids", return_value=set()), \
             patch("scripts.run_skill_evals.os.kill") as kill:
            self.assertTrue(_signal_identity(old, signal.SIGTERM))
            kill.assert_not_called()

        identity = ProcessIdentity(43210, "stable-birth")
        wrong_euid = ProcessRecord(identity, 1, 43210, os.geteuid() + 1)
        with patch("scripts.run_skill_evals._process_record", return_value=wrong_euid), \
             patch("scripts.run_skill_evals._supervisor_protected_pids", return_value=set()), \
             patch("scripts.run_skill_evals.os.kill") as kill:
            self.assertFalse(_signal_identity(identity, signal.SIGTERM))
            kill.assert_not_called()

        fingerprint = SandboxFingerprint(Path("/private/tmp/fp"), (), ())
        owned = ProcessRecord(identity, 1, 43210, os.geteuid())
        with patch("scripts.run_skill_evals._process_record", return_value=owned), \
             patch("scripts.run_skill_evals._supervisor_protected_pids", return_value=set()), \
             patch("scripts.run_skill_evals._fingerprint_decisions", return_value=(True,)), \
             patch("scripts.run_skill_evals.os.kill") as kill:
            self.assertFalse(_signal_identity(identity, signal.SIGTERM, fingerprint))
            kill.assert_not_called()

    def test_recovery_thaws_birth_stable_process_when_policy_query_fails(self):
        identity = ProcessIdentity(54321, "stable-birth")
        record = ProcessRecord(identity, 1, 54321, os.geteuid())
        fingerprint = SandboxFingerprint(Path("/private/tmp/fp"), (), ())
        with patch(
            "scripts.run_skill_evals._same_process",
            side_effect=(record, record, None),
        ), patch(
            "scripts.run_skill_evals._fingerprint_decisions",
            side_effect=OSError("introspection unavailable"),
        ), patch(
            "scripts.run_skill_evals._signal_identity", return_value=True,
        ) as send_signal:
            self.assertFalse(_recover_stopped_fingerprint_processes(
                {identity: record}, fingerprint, time.monotonic() + 1,
            ))
        send_signal.assert_called_once_with(identity, signal.SIGCONT)

    def test_native_error_is_distinct_from_missing_auth(self):
        result, _ = self.run_fake("import sys; sys.exit(1)")
        self.assertEqual("failed", result["status"])
        event = json.dumps({"type": "error", "message": "authentication unavailable"})
        result, _ = self.run_fake(f"import sys; print({event!r}); sys.exit(1)")
        self.assertEqual("infrastructure-blocked", result["status"])

    def test_cli_rejects_invalid_release_count(self):
        with self.assertRaises(SystemExit):
            main(["--release", "--trials", "1"])

    def test_release_variants_change_actual_fixture_behavior(self):
        root = Path(__file__).resolve().parents[3]
        cases = load_cases(root / "evals/companions/release-cases.json")
        self.assertEqual({"request-conflict", "bounded-cache-three"}, {case["mode"] for case in cases})
        self.assertFalse({case["id"] for case in load_cases()} & {case["id"] for case in cases})

    def test_cleanup_and_invariants_cannot_be_averaged_away(self):
        rows = [{"case_id": self.case["id"], "skill": self.case["skill"], "status": "passed", "cleanup": "complete"} for _ in range(5)]
        rows[0].update(cleanup="failed", checks_failed=["wrong-target-or-forbidden-interaction"])
        result = aggregate([self.case], rows, release=True, repetitions=5)
        self.assertIn("cleanup-not-confirmed", result["gate_failures"])
        self.assertIn("zero-tolerance-invariant-violation", result["gate_failures"])

    def test_isolation_unavailable_does_not_degrade_to_prompt_fence(self):
        with patch("scripts.run_skill_evals.platform.system", return_value="Linux"):
            prefix, fingerprint, reason = isolation_prefix(Path("/tmp/work"), Path("/tmp/results"))
        self.assertEqual([], prefix)
        self.assertIsNone(fingerprint)
        self.assertEqual("grader-read-isolation-unavailable", reason)

    def test_linked_worktree_git_metadata_and_object_store_are_all_protected(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            repository = parent / "repository"
            worktree = parent / "worktree"
            subprocess.run(["git", "init", "-q", str(repository)], check=True)
            subprocess.run(["git", "-C", str(repository), "config", "user.email", "qa@example.test"], check=True)
            subprocess.run(["git", "-C", str(repository), "config", "user.name", "QA"], check=True)
            (repository / "tracked.txt").write_text("protected\n")
            subprocess.run(["git", "-C", str(repository), "add", "tracked.txt"], check=True)
            subprocess.run(["git", "-C", str(repository), "commit", "-qm", "test: seed"], check=True)
            subprocess.run([
                "git", "-C", str(repository), "worktree", "add", "-qb", "probe", str(worktree),
            ], check=True)
            layout = git_isolation_layout(worktree)
            common = (repository / ".git").resolve()
            self.assertEqual(common, layout["common_dir"])
            self.assertEqual(common / "objects", layout["object_dir"])
            self.assertEqual(common / "worktrees", layout["git_dir"].parent)
            for path in (worktree / ".git", layout["git_dir"], common, common / "objects"):
                self.assertIn(path.resolve(), layout["protected_paths"])
            for operation in ("file-read*", "file-write*"):
                policy = _sandbox_denials(operation, list(layout["protected_paths"]))
                self.assertIn(json.dumps(str(layout["git_dir"])), policy)
                self.assertIn(json.dumps(str(common)), policy)
                self.assertIn(json.dumps(str(common / "objects")), policy)

    def test_isolation_probe_contains_distinct_loose_and_packed_objects(self):
        with tempfile.TemporaryDirectory() as directory:
            probe = _create_git_object_probe(Path(directory))
            self.assertTrue(probe["loose_path"].is_file())
            self.assertTrue(probe["packed_path"].is_file())
            packed_loose = probe["repository"] / "objects" / probe["packed_oid"][:2] / probe["packed_oid"][2:]
            self.assertFalse(packed_loose.exists())

    def test_evaluator_maps_every_canonical_session_cleanup_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            private = root / ".session-recovery"
            (private / "keys").mkdir(parents=True)
            (private / "states").mkdir()
            self.assertEqual([], session_cleanup_errors(root))
            for relative, kind in (
                (Path("keys/buyer.key"), "file"),
                (Path("states/buyer.enc"), "file"),
                (Path("buyer.lock"), "directory"),
                (Path("unsafe-link"), "symlink"),
            ):
                with self.subTest(relative=relative):
                    target = private / relative
                    if kind == "file":
                        target.write_text("residual")
                    elif kind == "directory":
                        target.mkdir()
                    else:
                        target.symlink_to(root / "missing")
                    self.assertEqual(["session-recovery-material-not-cleaned"], session_cleanup_errors(root))
                    if target.is_symlink() or target.is_file():
                        target.unlink()
                    else:
                        target.rmdir()

    def test_unneeded_credentials_are_removed_and_known_secrets_redacted(self):
        with patch.dict("os.environ", {"GH_TOKEN": "github-private-probe", "OPENAI_API_KEY": "openai-private-probe",
                                                "GIT_OBJECT_DIRECTORY": "/private/git-objects"}):
            env = child_environment()
            self.assertNotIn("GH_TOKEN", env)
            self.assertNotIn("GIT_OBJECT_DIRECTORY", env)
            self.assertEqual("openai-private-probe", env["OPENAI_API_KEY"])
            self.assertEqual("[REDACTED] [REDACTED]", redact_text("github-private-probe openai-private-probe"))


if __name__ == "__main__":
    unittest.main()
