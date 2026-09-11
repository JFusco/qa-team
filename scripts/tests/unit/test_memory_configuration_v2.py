#!/usr/bin/env python3
"""Focused v2 configuration, authority, and public CLI tests."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness_lib.cli as cli_module
from qa_harness_lib.constants import SCHEMA_VERSION
from qa_harness_lib.core import EXIT_GATE, EXIT_OK, HarnessError, seal_artifact
from qa_harness_lib.memory.configuration import (
    build_learning_session,
    build_memory_configuration,
    build_unconfigured_learning_session,
    enable_memory,
    qa_gitignore_health,
    resolve_learning_mode,
    validate_learning_session,
    validate_memory_configuration,
    write_learning_session,
)
from qa_harness_lib.memory.constants import MEMORY_SCHEMA_VERSION
from qa_harness_lib.memory.doctor import diagnose_memory

RUN_START = "2026-09-10T14:00:00Z"


def run_cli(*arguments: str) -> tuple[int, list[dict[str, Any]], list[dict[str, Any]]]:
    stdout: list[dict[str, Any]] = []
    stderr: list[dict[str, Any]] = []

    def emit(value: Any, *, stream: Any = None) -> None:
        (stderr if stream is not None else stdout).append(value)

    with mock.patch.object(cli_module, "print_json", side_effect=emit):
        code = cli_module.main(list(arguments))
    return code, stdout, stderr


def git_workspace(root: Path, *, ignored: bool = True) -> Path:
    subprocess.run(
        ["git", "init", "--quiet", str(root)],
        check=True,
        capture_output=True,
        text=True,
    )
    if ignored:
        (root / ".gitignore").write_text(".qa/\n", encoding="utf-8")
    return root


class MemoryConfigurationV2Tests(unittest.TestCase):
    def test_memory_enable_writes_sealed_v10_config_and_v2_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = git_workspace(Path(temporary))
            arguments = (
                "memory-enable",
                "--workspace-root",
                str(workspace),
                "--namespace-id",
                "checkout-staging",
                "--application",
                "Checkout",
                "--environment-class",
                "staging",
            )
            code, output, errors = run_cli(*arguments)
            self.assertEqual(EXIT_OK, code, errors)
            self.assertEqual("memory-enable", output[-1]["command"])
            self.assertEqual("read-write", output[-1]["mode"])

            config_path = workspace / ".qa" / "config.json"
            config = validate_memory_configuration(
                json.loads(config_path.read_text(encoding="utf-8")), workspace
            )
            self.assertEqual(SCHEMA_VERSION, config["schema_version"])
            self.assertEqual(MEMORY_SCHEMA_VERSION, config["memory"]["schema_version"])
            self.assertEqual(
                str((workspace / ".qa" / "memory").resolve()),
                config["memory"]["memory_dir"],
            )
            self.assertEqual("guarded-hybrid", config["memory"]["promotion_policy"])
            self.assertEqual("on-run-start", config["memory"]["expiry_policy"])
            self.assertIsNone(config["memory"]["namespace"]["tenant"])

            catalog_path = (
                workspace
                / ".qa"
                / "memory"
                / "checkout-staging"
                / "catalog.json"
            )
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            self.assertEqual(MEMORY_SCHEMA_VERSION, catalog["schema_version"])

            second_code, second_output, second_errors = run_cli(*arguments)
            self.assertEqual(EXIT_OK, second_code, second_errors)
            self.assertEqual(
                output[-1]["config_digest"], second_output[-1]["config_digest"]
            )
            self.assertEqual(
                output[-1]["catalog_digest"], second_output[-1]["catalog_digest"]
            )

    def test_enable_refuses_unignored_or_tracked_qa_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = git_workspace(Path(temporary), ignored=False)
            code, _, errors = run_cli(
                "memory-enable",
                "--workspace-root",
                str(workspace),
                "--namespace-id",
                "checkout-local",
                "--application",
                "Checkout",
                "--environment-class",
                "local",
            )
            self.assertEqual(EXIT_GATE, code)
            self.assertEqual("MEMORY_GITIGNORE_REQUIRED", errors[-1]["error"]["code"])
            self.assertEqual(
                "ignore-.qa", errors[-1]["error"]["details"]["next_action"]
            )
            self.assertFalse((workspace / ".qa").exists())

            (workspace / ".gitignore").write_text(".qa/\n", encoding="utf-8")
            (workspace / ".qa").mkdir()
            (workspace / ".qa" / "tracked.txt").write_text("tracked\n", encoding="utf-8")
            subprocess.run(
                ["git", "-C", str(workspace), "add", "-f", ".qa/tracked.txt"],
                check=True,
                capture_output=True,
                text=True,
            )
            with self.assertRaises(HarnessError) as raised:
                enable_memory(
                    workspace,
                    mode="read-write",
                    namespace_id="checkout-local",
                    application="Checkout",
                    environment_class="local",
                )
            self.assertEqual("MEMORY_GITIGNORE_REQUIRED", raised.exception.error_code)
            self.assertEqual("untrack-.qa", raised.exception.details["next_action"])

    def test_enable_requires_the_entire_qa_boundary_to_be_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = git_workspace(Path(temporary), ignored=False)
            (workspace / ".gitignore").write_text(
                ".qa/config.json\n.qa/memory/\n",
                encoding="utf-8",
            )

            health = qa_gitignore_health(workspace)
            self.assertEqual(
                {
                    "status": "fail",
                    "code": "QA_PATH_NOT_IGNORED",
                    "next_action": "ignore-.qa",
                },
                health,
            )
            with self.assertRaises(HarnessError) as raised:
                enable_memory(
                    workspace,
                    mode="read-write",
                    namespace_id="checkout-local",
                    application="Checkout",
                    environment_class="local",
                )
            self.assertEqual("MEMORY_GITIGNORE_REQUIRED", raised.exception.error_code)
            self.assertFalse((workspace / ".qa").exists())

    def test_config_is_clean_break_and_namespace_is_lowercase(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = git_workspace(Path(temporary))
            with self.assertRaises(HarnessError) as uppercase:
                build_memory_configuration(
                    workspace,
                    mode="read-write",
                    namespace_id="Checkout-Staging",
                    application="Checkout",
                    environment_class="staging",
                )
            self.assertEqual("VALIDATION_ERROR", uppercase.exception.error_code)

            config = build_memory_configuration(
                workspace,
                mode="read-only",
                namespace_id="checkout-staging",
                application="Checkout",
                environment_class="staging",
                tenant="shared-test",
            )
            old_harness = seal_artifact({**config, "schema_version": "browser-qa/v9"})
            with self.assertRaises(HarnessError) as harness_error:
                validate_memory_configuration(old_harness, workspace)
            self.assertEqual(
                "MEMORY_CONFIG_SCHEMA_INCOMPATIBLE", harness_error.exception.error_code
            )
            old_memory_value = dict(config)
            old_memory_value["memory"] = {
                **config["memory"],
                "schema_version": "browser-qa-memory/v1",
            }
            old_memory = seal_artifact(old_memory_value)
            with self.assertRaises(HarnessError) as memory_error:
                validate_memory_configuration(old_memory, workspace)
            self.assertEqual(
                "MEMORY_SCHEMA_INCOMPATIBLE", memory_error.exception.error_code
            )

    def test_per_run_authority_only_narrows_and_disabled_state_is_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = git_workspace(Path(temporary))
            config = build_memory_configuration(
                workspace,
                mode="read-write",
                namespace_id="checkout-test",
                application="Checkout",
                environment_class="test",
            )
            session = build_learning_session(
                config,
                "run-001",
                as_of=RUN_START,
                requested_mode="read-only",
            )
            self.assertEqual(RUN_START, session["as_of"])
            self.assertEqual("read-only", session["effective_mode"])
            self.assertNotIn("phase_statuses", session)
            self.assertNotIn("next_action", session)
            validate_learning_session(session, config=config, run_id="run-001")

            read_only = build_memory_configuration(
                workspace,
                mode="read-only",
                namespace_id="checkout-test",
                application="Checkout",
                environment_class="test",
            )
            with self.assertRaises(HarnessError) as escalation:
                build_learning_session(
                    read_only,
                    "run-001",
                    as_of=RUN_START,
                    requested_mode="read-write",
                )
            self.assertEqual("MEMORY_MODE_ESCALATION", escalation.exception.error_code)
            self.assertEqual("off", resolve_learning_mode("read-write", "off"))

            disabled = build_learning_session(
                config, "run-002", as_of=RUN_START, requested_mode="off"
            )
            self.assertEqual("effective-mode-off", disabled["reason"])
            self.assertNotIn("phase_statuses", disabled)
            self.assertNotIn("next_action", disabled)

            unconfigured = build_unconfigured_learning_session(
                "run-003", as_of=RUN_START
            )
            self.assertEqual("memory-not-configured", unconfigured["reason"])
            self.assertNotIn("next_action", unconfigured)
            self.assertFalse(
                {"config_digest", "namespace", "memory_dir"} & set(unconfigured)
            )
            validate_learning_session(unconfigured, run_id="run-003")

            stale = dict(session)
            stale.pop("content_digest")
            stale["phase_statuses"] = {
                "retrieval": "complete",
                "feedback": "complete",
                "promotion": "complete",
            }
            stale["next_action"] = "none"
            with self.assertRaises(HarnessError):
                validate_learning_session(seal_artifact(stale))

            unconfigured_dir = workspace / ".qa" / "runs" / "run-003"
            unconfigured_dir.mkdir(parents=True)
            _, persisted = write_learning_session(
                unconfigured_dir, None, as_of=RUN_START
            )
            self.assertEqual(unconfigured, persisted)

    def test_doctor_reports_exact_missing_and_run_session_health(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = git_workspace(Path(temporary))
            missing = diagnose_memory(workspace)
            self.assertFalse(missing["ok"])
            self.assertEqual("unhealthy", missing["status"])
            self.assertEqual("memory-enable", missing["next_action"])
            self.assertEqual(
                [
                    ("gitignore", "pass", "QA_PATH_IGNORED"),
                    ("config", "fail", "MEMORY_CONFIG_MISSING"),
                    ("catalog", "blocked", "MEMORY_CONFIG_REQUIRED"),
                ],
                [
                    (item["check_id"], item["status"], item["code"])
                    for item in missing["checks"]
                ],
            )

            config, _ = enable_memory(
                workspace,
                mode="read-write",
                namespace_id="checkout-test",
                application="Checkout",
                environment_class="test",
            )
            run_dir = workspace / ".qa" / "runs" / "run-001"
            run_dir.mkdir(parents=True)
            session_path, session = write_learning_session(
                run_dir, config, as_of=RUN_START
            )
            self.assertEqual(
                (run_dir / "learning" / "session.json").resolve(), session_path
            )
            healthy = diagnose_memory(workspace, run_id="run-001")
            self.assertTrue(healthy["ok"])
            self.assertEqual("healthy", healthy["status"])
            self.assertEqual("agent-packets", healthy["next_action"])

            code, output, errors = run_cli(
                "memory-doctor",
                "--workspace-root",
                str(workspace),
                "--run-id",
                "run-001",
            )
            self.assertEqual(EXIT_OK, code, errors)
            self.assertEqual(healthy, output[-1])

            (run_dir / "learning" / "plan-query.json").write_text(
                "{}\n", encoding="utf-8"
            )
            partial = diagnose_memory(workspace, run_id="run-001")
            self.assertFalse(partial["ok"])
            self.assertEqual("start-new-run", partial["next_action"])
            self.assertIn(
                ("recall", "fail", "LEARNING_RECALL_PARTIAL"),
                [
                    (item["check_id"], item["status"], item["code"])
                    for item in partial["checks"]
                ],
            )

    def test_unconfigured_run_session_is_observable_without_invented_authority(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = git_workspace(Path(temporary))
            run_dir = workspace / ".qa" / "runs" / "run-unconfigured"
            run_dir.mkdir(parents=True)
            _, session = write_learning_session(run_dir, None, as_of=RUN_START)
            self.assertEqual("memory-not-configured", session["reason"])
            diagnosis = diagnose_memory(workspace, run_id="run-unconfigured")
            self.assertFalse(diagnosis["ok"])
            self.assertEqual("memory-enable", diagnosis["next_action"])
            self.assertEqual(
                ("disabled", "LEARNING_SESSION_UNCONFIGURED", "memory-enable"),
                (
                    diagnosis["checks"][-1]["status"],
                    diagnosis["checks"][-1]["code"],
                    diagnosis["checks"][-1]["next_action"],
                ),
            )

    def test_public_parser_exposes_new_commands(self) -> None:
        parser = cli_module.build_parser()
        enabled = parser.parse_args(
            [
                "memory-enable",
                "--workspace-root",
                "workspace",
                "--namespace-id",
                "checkout-test",
                "--application",
                "Checkout",
                "--environment-class",
                "test",
            ]
        )
        self.assertEqual("read-write", enabled.mode)
        doctor = parser.parse_args(
            ["memory-doctor", "--workspace-root", "workspace", "--run-id", "run-001"]
        )
        self.assertEqual("run-001", doctor.run_id)
        review = parser.parse_args(
            [
                "memory-review",
                "--run-dir",
                "workspace/.qa/runs/run-001",
                "--approval-file",
                "approval.json",
            ]
        )
        self.assertEqual(Path("approval.json"), review.approval_file)


if __name__ == "__main__":
    unittest.main()
