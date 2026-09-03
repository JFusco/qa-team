#!/usr/bin/env python3
"""Tests for the cross-IDE skill installer."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SETUP = ROOT / "setup.sh"


class SetupScriptTests(unittest.TestCase):
    def run_setup(
        self,
        *args: str,
        home: Path,
        input_text: str | None = None,
        script: Path = SETUP,
        codex_home: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["HOME"] = str(home)
        if codex_home is None:
            env.pop("CODEX_HOME", None)
        else:
            env["CODEX_HOME"] = str(codex_home)
        return subprocess.run(
            ["bash", str(script), *args],
            input=input_text,
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )

    def assert_link(self, path: Path, target: Path = ROOT) -> None:
        self.assertTrue(path.is_symlink(), path)
        self.assertEqual(path.resolve(), target.resolve())

    def test_codex_flag_uses_codex_home_override(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            codex_home = home / "custom codex"
            result = self.run_setup("--ide", "codex", home=home, codex_home=codex_home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(codex_home / "skills" / "qa-team")
            self.assertFalse((home / ".claude" / "skills" / "qa-team").exists())

    def test_claude_flag_installs_only_claude(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup("--ide=claude", home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".claude" / "skills" / "qa-team")
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_both_installs_both_targets(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup("--ide", "both", home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".codex" / "skills" / "qa-team")
            self.assert_link(home / ".claude" / "skills" / "qa-team")

    def test_interactive_selection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            result = self.run_setup(home=home, input_text="2\n")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Choose 1, 2, or 3", result.stdout)
            self.assert_link(home / ".claude" / "skills" / "qa-team")

    def test_matching_link_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            first = self.run_setup("--ide", "codex", home=home)
            second = self.run_setup("--ide", "codex", home=home)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn("already installed", second.stdout)
            self.assert_link(home / ".codex" / "skills" / "qa-team")

    def test_conflict_aborts_both_without_partial_install(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            conflict = home / ".claude" / "skills" / "qa-team"
            conflict.mkdir(parents=True)
            result = self.run_setup("--ide", "both", home=home)
            self.assertEqual(result.returncode, 1)
            self.assertIn("will not be replaced", result.stderr)
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())
            self.assertTrue(conflict.is_dir())

    def test_broken_link_is_not_replaced(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            destination = home / ".codex" / "skills" / "qa-team"
            destination.parent.mkdir(parents=True)
            destination.symlink_to(home / "missing checkout")
            result = self.run_setup("--ide", "codex", home=home)
            self.assertEqual(result.returncode, 1)
            self.assertIn("broken symlink or points elsewhere", result.stderr)
            self.assertTrue(destination.is_symlink())

    def test_parent_conflict_aborts_before_other_target_is_installed(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            claude_root = home / ".claude"
            claude_root.mkdir()
            (claude_root / "skills").write_text("not a directory", encoding="utf-8")
            result = self.run_setup("--ide", "both", home=home)
            self.assertEqual(result.returncode, 1)
            self.assertIn("non-directory parent", result.stderr)
            self.assertFalse((home / ".codex" / "skills" / "qa-team").exists())

    def test_repo_path_with_spaces_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup test ") as raw:
            workspace = Path(raw)
            home = workspace / "home with spaces"
            home.mkdir()
            checkout = workspace / "repo with spaces"
            checkout.mkdir()
            copied_setup = checkout / "setup.sh"
            shutil.copy2(SETUP, copied_setup)
            result = self.run_setup("--ide", "codex", home=home, script=copied_setup)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_link(home / ".codex" / "skills" / "qa-team", checkout)

    def test_invalid_selection_and_unknown_argument_are_usage_errors(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa setup home ") as raw:
            home = Path(raw)
            invalid_value = self.run_setup("--ide", "vim", home=home)
            unknown = self.run_setup("--wat", home=home)
            interactive = self.run_setup(home=home, input_text="9\n")
            self.assertEqual(invalid_value.returncode, 2)
            self.assertEqual(unknown.returncode, 2)
            self.assertEqual(interactive.returncode, 2)


if __name__ == "__main__":
    unittest.main()
