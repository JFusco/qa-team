#!/usr/bin/env python3
"""Tests for the cross-IDE skill installer."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SETUP = ROOT / "setup.sh"
BASH = shutil.which("bash") or "/bin/bash"
RUNTIME_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
      "references/azure-repos.md",
    "references/browser-execution.md",
    "references/cms-authoring.md",
    "references/findings-and-ticketing.md",
    "references/github-issues.md",
    "references/github-pull-requests.md",
    "references/harness-contract.md",
    "references/playwright-capture.md",
    "references/regression-strategy.md",
    "references/remediation.md",
    "references/role-briefs.md",
    "references/ux-accessibility.md",
    "companion-skills.json",
    "scripts/toolchain_doctor.mjs",
    "references/companion-skills.md",
    "package.json",
    "pnpm-lock.yaml",
    "scripts/playwright_capture.mjs",
    "scripts/qa_harness.py",
)


class SetupScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._fake_runtime = tempfile.TemporaryDirectory(prefix="qa setup fake runtime ")
        cls.fake_bin = Path(cls._fake_runtime.name)
        for command in ("node", "pnpm"):
            executable = cls.fake_bin / command
            failure_checks = (
                'if [ "${QA_SETUP_DOCTOR_FAIL:-}" = "1" ]; then\n'
                '  case "$1" in */toolchain_doctor.mjs) exit 1 ;; esac\n'
                'fi\n'
                'if [ "${QA_SETUP_NODE_TOO_OLD:-}" = "1" ]; then\n'
                '  if [ "$1" = "--version" ]; then echo "v23.9.0"; exit 0; fi\n'
                '  exit 1\n'
                'fi\n'
                if command == "node"
                else 'if [ "${QA_SETUP_PNPM_FAIL:-}" = "1" ]; then exit 1; fi\n'
            )
            executable.write_text(
                "#!/bin/sh\n"
                + failure_checks
                + "if [ -n \"${QA_SETUP_COMMAND_LOG:-}\" ]; then\n"
                f"  printf '{command} %s\\n' \"$*\" >> \"$QA_SETUP_COMMAND_LOG\"\n"
                "fi\n"
                "exit 0\n",
                encoding="utf-8",
            )
            executable.chmod(0o755)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._fake_runtime.cleanup()

    def run_setup(
        self,
        *args: str,
        home: Path | None,
        script: Path = SETUP,
        codex_home: Path | str | None = None,
        env_overrides: dict[str, str | None] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        if home is None:
            env.pop("HOME", None)
        else:
            env["HOME"] = str(home)
        if codex_home is None:
            env.pop("CODEX_HOME", None)
        else:
            env["CODEX_HOME"] = str(codex_home)
        for key, value in (env_overrides or {}).items():
            if value is None:
                env.pop(key, None)
            else:
                env[key] = value
        env["PATH"] = f"{self.fake_bin}{os.pathsep}{env.get('PATH', '')}"
        return subprocess.run(
            [BASH, str(script), *args],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def assert_link(self, path: Path, target: Path = ROOT) -> None:
        self.assertTrue(path.is_symlink(), path)
        self.assertEqual(path.resolve(), target.resolve())

    def assert_default_links_absent(self, home: Path) -> None:
        self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())
        self.assertFalse((home / ".claude" / "skills" / "qa-team").exists())

    def copy_runtime(self, checkout: Path) -> Path:
        checkout.mkdir(parents=True)
        copied_setup = checkout / "setup.sh"
        shutil.copy2(SETUP, copied_setup)
        shutil.copytree(
            ROOT / "scripts" / "qa_harness_lib",
            checkout / "scripts" / "qa_harness_lib",
        )
        shutil.copytree(ROOT / "skills", checkout / "skills")
        for relative in RUNTIME_FILES:
            source = ROOT / relative
            destination = checkout / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        return copied_setup

    def test_help_describes_positional_contract_without_installing(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            for option in ("-h", "--help"):
                with self.subTest(option=option):
                    result = self.run_setup(option, home=home)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(
                        "Usage: bash setup.sh [codex] [claude] [options]",
                        result.stdout,
                    )
                    self.assertIn("--codex-home=<absolute-path>", result.stdout)
                    self.assertIn("--claude-home=<absolute-path>", result.stdout)
                    self.assert_default_links_absent(home)

    def test_codex_positional_uses_home_default(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup("codex", home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".codex" / "skills" / "qa-team")
            self.assertFalse((home / ".claude" / "skills" / "qa-team").exists())

    def test_claude_positional_uses_home_default(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup("claude", home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".claude" / "skills" / "qa-team")
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_multiple_positional_hosts_install_both(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup("claude", "codex", home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".codex" / "skills" / "qa-team")
            self.assert_link(home / ".claude" / "skills" / "qa-team")
            self.assertIn("selected hosts", result.stdout)

    def test_all_companions_install_for_both_hosts(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa companion setup ") as raw:
            home = Path(raw)
            result = self.run_setup("codex", "claude", home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            for host in (".codex", ".claude"):
                for name in ("agent-browser", "verification", "investigation-mode", "chrome-devtools", "memory-leak-debugging", "qa-session-recovery"):
                    self.assert_link(home / host / "skills" / name, ROOT / "skills" / name)

    def test_companion_conflict_prevents_partial_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa companion conflict ") as raw:
            home = Path(raw)
            conflict = home / ".claude" / "skills" / "chrome-devtools"
            conflict.mkdir(parents=True)
            marker = conflict / "keep.txt"
            marker.write_text("existing installation", encoding="utf-8")
            result = self.run_setup("codex", "claude", home=home)
            self.assertEqual(result.returncode, 1)
            self.assert_default_links_absent(home)
            self.assertFalse((home / ".codex" / "skills" / "agent-browser").exists())
            self.assertEqual(marker.read_text(encoding="utf-8"), "existing installation")

    def test_install_prepares_pinned_playwright_and_runs_doctor(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup runtime ") as raw:
            workspace = Path(raw)
            home = workspace / "home"
            log = workspace / "commands.log"
            result = self.run_setup(
                "codex",
                home=home,
                env_overrides={"QA_SETUP_COMMAND_LOG": str(log)},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            commands = log.read_text(encoding="utf-8")
            self.assertIn("pnpm --dir", commands)
            self.assertIn("install --frozen-lockfile", commands)
            self.assertIn("exec playwright install chromium", commands)
            self.assertIn("playwright_capture.mjs doctor --json", commands)
            self.assertIn("toolchain_doctor.mjs --json", commands)

    def test_failed_companion_capability_check_installs_no_links(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa companion failed doctor ") as raw:
            home = Path(raw)
            result = self.run_setup("codex", "claude", home=home,
                                    env_overrides={"QA_SETUP_DOCTOR_FAIL": "1"})
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Companion toolchain preflight failed", result.stderr)
            self.assert_default_links_absent(home)
            self.assertFalse((home / ".codex" / "skills" / "agent-browser").exists())

    def test_install_fails_clearly_for_old_node(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup runtime ") as raw:
            result = self.run_setup(
                "codex",
                home=Path(raw),
                env_overrides={"QA_SETUP_NODE_TOO_OLD": "1"},
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Node.js 24.14.0 or newer", result.stderr)
            self.assertIn("v23.9.0", result.stderr)

    def test_install_fails_clearly_when_playwright_install_fails(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup runtime ") as raw:
            result = self.run_setup(
                "codex",
                home=Path(raw),
                env_overrides={"QA_SETUP_PNPM_FAIL": "1"},
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("pnpm install failed", result.stderr)

    def test_codex_home_precedence_is_cli_then_environment_then_home(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            environment_root = home / "environment codex"
            cli_root = home / "cli codex"

            cli_result = self.run_setup(
                "codex",
                f"--codex-home={cli_root}",
                home=home,
                codex_home=environment_root,
            )
            self.assertEqual(cli_result.returncode, 0, cli_result.stderr)
            self.assert_link(cli_root / "skills" / "qa-team")
            self.assertFalse((environment_root / "skills" / "qa-team").exists())
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            environment_root = home / "environment codex"
            environment_result = self.run_setup(
                "codex", home=home, codex_home=environment_root
            )
            self.assertEqual(environment_result.returncode, 0, environment_result.stderr)
            self.assert_link(environment_root / "skills" / "qa-team")
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_claude_home_option_overrides_home_default(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            claude_root = home / "custom claude"
            result = self.run_setup(
                "claude", f"--claude-home={claude_root}", home=home
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(claude_root / "skills" / "qa-team")
            self.assertFalse((home / ".claude" / "skills" / "qa-team").exists())

    def test_claude_home_environment_variable_is_not_an_implicit_override(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            unsupported_root = home / "unsupported claude env"
            result = self.run_setup(
                "claude",
                home=home,
                env_overrides={"CLAUDE_HOME": str(unsupported_root)},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".claude" / "skills" / "qa-team")
            self.assertFalse((unsupported_root / "skills" / "qa-team").exists())

    def test_home_options_select_matching_hosts_without_positionals(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            codex_root = home / "custom codex"
            claude_root = home / "custom claude"
            result = self.run_setup(
                f"--codex-home={codex_root}",
                f"--claude-home={claude_root}",
                home=home,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(codex_root / "skills" / "qa-team")
            self.assert_link(claude_root / "skills" / "qa-team")

    def test_explicit_home_options_work_without_home_environment(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup roots ") as raw:
            workspace = Path(raw)
            codex_root = workspace / "codex"
            claude_root = workspace / "claude"
            result = self.run_setup(
                f"--codex-home={codex_root}",
                f"--claude-home={claude_root}",
                home=None,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(codex_root / "skills" / "qa-team")
            self.assert_link(claude_root / "skills" / "qa-team")

    def test_no_args_auto_detects_existing_default_roots(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            (home / ".codex").mkdir()
            (home / ".claude").mkdir()
            result = self.run_setup(home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".codex" / "skills" / "qa-team")
            self.assert_link(home / ".claude" / "skills" / "qa-team")

    def test_no_args_auto_detects_existing_codex_home_override(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            codex_root = home / "configured codex"
            codex_root.mkdir()
            result = self.run_setup(home=home, codex_home=codex_root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(codex_root / "skills" / "qa-team")
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_no_args_without_configured_roots_is_usage_error(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup(home=home)
            self.assertEqual(result.returncode, 2)
            self.assertIn("no configured Codex or Claude root", result.stderr)
            self.assert_default_links_absent(home)

    def test_matching_link_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            first = self.run_setup("codex", home=home)
            second = self.run_setup("codex", home=home)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn("already installed", second.stdout)
            self.assert_link(home / ".codex" / "skills" / "qa-team")

    def test_shared_host_root_is_idempotent_within_one_run(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            shared_root = home / "shared"
            result = self.run_setup(
                f"--codex-home={shared_root}",
                f"--claude-home={shared_root}",
                home=home,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(shared_root / "skills" / "qa-team")
            self.assertIn("already installed", result.stdout)

    def test_conflict_aborts_all_hosts_without_partial_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            conflict = home / ".claude" / "skills" / "qa-team"
            conflict.mkdir(parents=True)
            result = self.run_setup("codex", "claude", home=home)
            self.assertEqual(result.returncode, 1)
            self.assertIn("exists and is not the qa-team link", result.stderr)
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())
            self.assertTrue(conflict.is_dir())

    def test_broken_and_wrong_links_are_not_replaced(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            for name, target in (
                ("broken", home / "missing checkout"),
                ("wrong", home / "other checkout"),
            ):
                with self.subTest(name=name):
                    if name == "wrong":
                        target.mkdir()
                    codex_root = home / name
                    destination = codex_root / "skills" / "qa-team"
                    destination.parent.mkdir(parents=True)
                    destination.symlink_to(target)
                    result = self.run_setup(
                        "codex", f"--codex-home={codex_root}", home=home
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("broken symlink or points elsewhere", result.stderr)
                    self.assertTrue(destination.is_symlink())

    def test_non_link_destination_is_not_replaced(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            destination = home / ".codex" / "skills" / "qa-team"
            destination.mkdir(parents=True)
            marker = destination / "keep.txt"
            marker.write_text("keep", encoding="utf-8")
            result = self.run_setup("codex", home=home)
            self.assertEqual(result.returncode, 1)
            self.assertIn("exists and is not the qa-team link", result.stderr)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_parent_conflict_aborts_before_other_target_is_installed(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            claude_root = home / ".claude"
            claude_root.mkdir()
            (claude_root / "skills").write_text("not a directory", encoding="utf-8")
            result = self.run_setup("codex", "claude", home=home)
            self.assertEqual(result.returncode, 1)
            self.assertIn("non-directory ancestor", result.stderr)
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_non_writable_ancestor_is_rejected_before_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            locked_root = home / "locked"
            locked_root.mkdir()
            locked_root.chmod(0o500)
            try:
                if os.access(locked_root, os.W_OK):
                    self.skipTest("test user can write through restrictive directory mode")
                result = self.run_setup(
                    "codex", f"--codex-home={locked_root}", home=home
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn("non-writable ancestor", result.stderr)
                self.assertFalse((locked_root / "skills" / "qa-team").exists())
            finally:
                locked_root.chmod(0o700)

    def test_repo_path_with_spaces_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup test ") as raw:
            workspace = Path(raw)
            home = workspace / "home with spaces"
            home.mkdir()
            checkout = workspace / "repo with spaces"
            copied_setup = self.copy_runtime(checkout)
            result = self.run_setup("codex", home=home, script=copied_setup)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".codex" / "skills" / "qa-team", checkout)

    def test_every_required_runtime_file_is_preflighted_before_install(self) -> None:
        for missing_file in RUNTIME_FILES:
            with self.subTest(missing_file=missing_file):
                with tempfile.TemporaryDirectory(prefix="qa setup payload ") as raw:
                    workspace = Path(raw)
                    home = workspace / "home"
                    home.mkdir()
                    checkout = workspace / "checkout"
                    copied_setup = self.copy_runtime(checkout)
                    (checkout / missing_file).unlink()
                    result = self.run_setup("codex", home=home, script=copied_setup)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("checkout is incomplete", result.stderr)
                    self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_required_runtime_directories_are_preflighted_before_install(self) -> None:
        for missing_directory in (
            "agents",
            "references",
            "scripts",
            "scripts/qa_harness_lib/orchestration",
        ):
            with self.subTest(missing_directory=missing_directory):
                with tempfile.TemporaryDirectory(prefix="qa setup payload ") as raw:
                    workspace = Path(raw)
                    home = workspace / "home"
                    home.mkdir()
                    checkout = workspace / "checkout"
                    copied_setup = self.copy_runtime(checkout)
                    shutil.rmtree(checkout / missing_directory)
                    result = self.run_setup("codex", home=home, script=copied_setup)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("missing directory", result.stderr)
                    self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_unreadable_runtime_file_is_rejected_before_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup payload ") as raw:
            workspace = Path(raw)
            home = workspace / "home"
            home.mkdir()
            checkout = workspace / "checkout"
            copied_setup = self.copy_runtime(checkout)
            protected_file = checkout / "SKILL.md"
            protected_file.chmod(0o000)
            try:
                if os.access(protected_file, os.R_OK):
                    self.skipTest("test user can read a mode-000 file")
                result = self.run_setup("codex", home=home, script=copied_setup)
                self.assertEqual(result.returncode, 1)
                self.assertIn("file is not readable", result.stderr)
                self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())
            finally:
                protected_file.chmod(0o600)

    def test_python_is_required_before_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup tools ") as raw:
            workspace = Path(raw)
            home = workspace / "home"
            home.mkdir()
            tools = workspace / "tools"
            tools.mkdir()
            dirname = shutil.which("dirname")
            self.assertIsNotNone(dirname)
            (tools / "dirname").symlink_to(dirname)
            result = self.run_setup(
                "codex", home=home, env_overrides={"PATH": str(tools)}
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("install python3 and retry", result.stderr)
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_python_minimum_313_is_enforced_before_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup tools ") as raw:
            workspace = Path(raw)
            tools = workspace / "tools"
            tools.mkdir()
            real_python = shutil.which("python3")
            self.assertIsNotNone(real_python)
            fake_python = tools / "python3"
            for minor in (10, 12, 13, 14):
                with self.subTest(python=f"3.{minor}"):
                    home = workspace / f"home-{minor}"
                    home.mkdir()
                    fake_python.write_text(
                        '#!/bin/sh\n'
                        f'if [ "$1" = "--version" ]; then echo "Python 3.{minor}.0"; exit 0; fi\n'
                        'if [ "$1" = "-c" ]; then\n'
                        f'  exec "{real_python}" -c \'import sys; sys.version_info = (3, {minor}, 0); sys.argv = sys.argv[1:]; exec(sys.argv[0])\' "$2" "${{3:-}}"\n'
                        'fi\n'
                        f'exec "{real_python}" "$@"\n',
                        encoding="utf-8",
                    )
                    fake_python.chmod(0o755)
                    result = self.run_setup(
                        "codex", home=home,
                        env_overrides={"PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"},
                    )
                    if minor < 13:
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertIn("Python 3.13 or newer", result.stderr)
                        self.assertIn(f"Python 3.{minor}.0", result.stderr)
                        self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assert_link(home / ".codex" / "skills" / "qa-team")

    def test_harness_help_must_succeed_before_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup tools ") as raw:
            workspace = Path(raw)
            home = workspace / "home"
            home.mkdir()
            tools = workspace / "tools"
            tools.mkdir()
            real_python = shutil.which("python3")
            self.assertIsNotNone(real_python)
            fake_python = tools / "python3"
            fake_python.write_text(
                f'#!/bin/sh\nif [ "$1" = "-B" ]; then echo "simulated import failure" >&2; exit 1; fi\nexec "{real_python}" "$@"\n',
                encoding="utf-8",
            )
            fake_python.chmod(0o755)
            result = self.run_setup(
                "codex",
                home=home,
                env_overrides={"PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"},
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("harness preflight failed", result.stderr)
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_unexpected_second_link_failure_rolls_back_first_link(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup rollback ") as raw:
            workspace = Path(raw)
            home = workspace / "home"
            home.mkdir()
            tools = workspace / "tools"
            tools.mkdir()
            counter = workspace / "ln-called"
            real_ln = shutil.which("ln")
            self.assertIsNotNone(real_ln)
            fake_ln = tools / "ln"
            fake_ln.write_text(
                '#!/bin/sh\nif [ ! -e "$QA_SETUP_LN_COUNTER" ]; then\n'
                '  : > "$QA_SETUP_LN_COUNTER"\n'
                f'  exec "{real_ln}" "$@"\n'
                'fi\necho "simulated ln failure" >&2\nexit 73\n',
                encoding="utf-8",
            )
            fake_ln.chmod(0o755)
            result = self.run_setup(
                "codex",
                "claude",
                home=home,
                env_overrides={
                    "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}",
                    "QA_SETUP_LN_COUNTER": str(counter),
                },
            )
            self.assertEqual(result.returncode, 73)
            self.assertIn("rolling back links created by this run", result.stderr)
            self.assertIn("Rolled back:", result.stderr)
            self.assert_default_links_absent(home)

    def test_removed_hosts_options_and_unknown_values_are_usage_errors(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            cases = (
                ("--ide", "codex"),
                ("--ide=codex",),
                ("both",),
                ("cursor",),
                ("vim",),
                ("--wat",),
                ("codex", "codex"),
            )
            for args in cases:
                with self.subTest(args=args):
                    result = self.run_setup(*args, home=home)
                    self.assertEqual(result.returncode, 2)
                    self.assert_default_links_absent(home)

    def test_late_parse_error_does_not_write_an_earlier_valid_destination(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            codex_root = home / "custom codex"
            result = self.run_setup(
                "codex", f"--codex-home={codex_root}", "--wat", home=home
            )
            self.assertEqual(result.returncode, 2)
            self.assertFalse((codex_root / "skills" / "qa-team").exists())

    def test_home_property_shape_is_strictly_validated_before_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            first = home / "first"
            second = home / "second"
            cases = (
                ("codex", "--codex-home="),
                ("codex", "--codex-home=relative/path"),
                ("codex", "--codex-home"),
                ("claude", "--claude-home="),
                ("claude", "--claude-home=relative/path"),
                ("claude", "--claude-home"),
                ("codex", f"--codex-home={first}", f"--codex-home={second}"),
                ("claude", f"--claude-home={first}", f"--claude-home={second}"),
            )
            for args in cases:
                with self.subTest(args=args):
                    result = self.run_setup(*args, home=home)
                    self.assertEqual(result.returncode, 2)
                    self.assert_default_links_absent(home)
                    self.assertFalse((first / "skills" / "qa-team").exists())
                    self.assertFalse((second / "skills" / "qa-team").exists())

    def test_unused_home_properties_are_rejected_before_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            cases = (
                ("claude", f"--codex-home={home / 'codex'}"),
                ("codex", f"--claude-home={home / 'claude'}"),
            )
            for args in cases:
                with self.subTest(args=args):
                    result = self.run_setup(*args, home=home)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("unused", result.stderr)
                    self.assert_default_links_absent(home)
                    self.assertFalse((home / "codex" / "skills" / "qa-team").exists())
                    self.assertFalse((home / "claude" / "skills" / "qa-team").exists())

    def test_relative_codex_home_environment_is_rejected_when_used(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup("codex", home=home, codex_home="relative/codex")
            self.assertEqual(result.returncode, 1)
            self.assertIn("CODEX_HOME must resolve to an absolute path", result.stderr)
            self.assert_default_links_absent(home)

    def test_missing_home_is_actionable_when_default_is_required(self) -> None:
        result = self.run_setup("claude", home=None)
        self.assertEqual(result.returncode, 1)
        self.assertIn("set HOME or pass --claude-home", result.stderr)


if __name__ == "__main__":
    unittest.main()
