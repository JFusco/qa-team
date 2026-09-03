#!/usr/bin/env python3
"""Tests for tracked Git hook activation and pre-push delegation."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BOOTSTRAP = ROOT / "scripts" / "install-git-hooks.cjs"
PRE_PUSH = ROOT / ".githooks" / "pre-push"


def clean_git_environment() -> dict[str, str]:
    env = os.environ.copy()
    for name in (
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_CONFIG",
        "GIT_CONFIG_COUNT",
        "GIT_CONFIG_GLOBAL",
        "GIT_CONFIG_NOSYSTEM",
        "GIT_DIR",
        "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_PREFIX",
        "GIT_WORK_TREE",
    ):
        env.pop(name, None)
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def make_executable(path: Path) -> None:
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class HookBootstrapTests(unittest.TestCase):
    def make_repo(self, parent: Path) -> Path:
        repo = parent / "repo"
        repo.mkdir()
        (repo / ".githooks").mkdir()
        subprocess.run(
            ["git", "init", "-q"],
            cwd=repo,
            env=clean_git_environment(),
            check=True,
        )
        return repo

    def run_bootstrap(
        self,
        cwd: Path,
        extra_env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = clean_git_environment()
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            ["node", str(BOOTSTRAP)],
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def hooks_path(self, repo: Path) -> str:
        result = subprocess.run(
            ["git", "config", "--local", "--get", "core.hooksPath"],
            cwd=repo,
            env=clean_git_environment(),
            text=True,
            capture_output=True,
            check=False,
        )
        return result.stdout.strip()

    def test_unset_hooks_path_is_configured(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa hooks bootstrap ") as raw:
            repo = self.make_repo(Path(raw))
            result = self.run_bootstrap(repo)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.hooks_path(repo), ".githooks")
            self.assertIn("configured core.hooksPath=.githooks", result.stdout)

    def test_matching_hooks_path_is_left_in_place(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa hooks bootstrap ") as raw:
            repo = self.make_repo(Path(raw))
            subprocess.run(
                ["git", "config", "--local", "core.hooksPath", ".githooks"],
                cwd=repo,
                env=clean_git_environment(),
                check=True,
            )
            result = self.run_bootstrap(repo)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.hooks_path(repo), ".githooks")
            self.assertIn("already .githooks", result.stdout)

    def test_custom_hooks_path_is_preserved_with_warning(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa hooks bootstrap ") as raw:
            repo = self.make_repo(Path(raw))
            subprocess.run(
                ["git", "config", "--local", "core.hooksPath", "custom-hooks"],
                cwd=repo,
                env=clean_git_environment(),
                check=True,
            )
            result = self.run_bootstrap(repo)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.hooks_path(repo), "custom-hooks")
            self.assertIn("preserving the custom value", result.stderr)

    def test_global_custom_hooks_path_is_preserved_without_local_override(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa hooks bootstrap ") as raw:
            parent = Path(raw)
            repo = self.make_repo(parent)
            global_config = parent / "global.gitconfig"
            isolated_home = parent / "home"
            isolated_home.mkdir()
            (repo / ".githooks").rmdir()
            subprocess.run(
                [
                    "git",
                    "config",
                    "--file",
                    str(global_config),
                    "core.hooksPath",
                    "global-hooks",
                ],
                env=clean_git_environment(),
                check=True,
            )
            git_env = {
                "GIT_CONFIG_GLOBAL": str(global_config),
                "GIT_CONFIG_NOSYSTEM": "1",
                "HOME": str(isolated_home),
            }

            result = self.run_bootstrap(repo, git_env)
            local_value = subprocess.run(
                ["git", "config", "--local", "--get", "core.hooksPath"],
                cwd=repo,
                env={**clean_git_environment(), **git_env},
                text=True,
                capture_output=True,
                check=False,
            )
            effective_value = subprocess.run(
                ["git", "config", "--get", "core.hooksPath"],
                cwd=repo,
                env={**clean_git_environment(), **git_env},
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(local_value.returncode, 1)
            self.assertEqual(effective_value.stdout.strip(), "global-hooks")
            self.assertIn("preserving the custom value", result.stderr)

    def test_non_git_checkout_is_a_safe_noop(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa hooks no git ") as raw:
            result = self.run_bootstrap(Path(raw))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("not a Git working tree", result.stderr)

    def test_missing_tracked_hooks_directory_is_not_configured(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa hooks bootstrap ") as raw:
            repo = self.make_repo(Path(raw))
            (repo / ".githooks").rmdir()

            result = self.run_bootstrap(repo)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(self.hooks_path(repo), "")
            self.assertIn("refusing to configure a broken hooks path", result.stderr)


class PrePushHookTests(unittest.TestCase):
    def make_repo(self, parent: Path) -> tuple[Path, Path, Path]:
        repo = parent / "repo"
        repo.mkdir()
        subprocess.run(
            ["git", "init", "-q"],
            cwd=repo,
            env=clean_git_environment(),
            check=True,
        )
        hook = repo / ".githooks" / "pre-push"
        hook.parent.mkdir()
        shutil.copy2(PRE_PUSH, hook)

        fake_bin = parent / "bin"
        fake_bin.mkdir()
        fake_pnpm = fake_bin / "pnpm"
        fake_pnpm.write_text(
            "#!/bin/sh\n"
            "printf '%s\\n' \"$PWD\" > \"$QA_PNPM_CWD_LOG\"\n"
            "printf '%s\\n' \"$*\" > \"$QA_PNPM_ARGS_LOG\"\n",
            encoding="utf-8",
        )
        make_executable(fake_pnpm)
        return repo, hook, fake_bin

    def run_hook(
        self,
        repo: Path,
        hook: Path,
        fake_bin: Path,
        *,
        cwd: Path,
        input_text: str = "",
    ) -> tuple[subprocess.CompletedProcess[str], Path, Path]:
        pnpm_cwd_log = repo.parent / "pnpm-cwd.log"
        pnpm_args_log = repo.parent / "pnpm-args.log"
        env = clean_git_environment()
        env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
        env["QA_PNPM_CWD_LOG"] = str(pnpm_cwd_log)
        env["QA_PNPM_ARGS_LOG"] = str(pnpm_args_log)
        result = subprocess.run(
            ["sh", str(hook), "origin", "git@example.test:qa-team.git"],
            cwd=cwd,
            env=env,
            input=input_text,
            text=True,
            capture_output=True,
            check=False,
        )
        return result, pnpm_cwd_log, pnpm_args_log

    def test_executable_legacy_hook_runs_before_verification_from_repo_root(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa pre-push ") as raw:
            parent = Path(raw)
            repo, hook, fake_bin = self.make_repo(parent)
            nested = repo / "nested"
            nested.mkdir()
            legacy_args_log = parent / "legacy-args.log"
            legacy_stdin_log = parent / "legacy-stdin.log"
            legacy = repo / ".git" / "hooks" / "pre-push"
            legacy.write_text(
                "#!/bin/sh\n"
                "printf '%s|%s\\n' \"$1\" \"$2\" > \"$QA_LEGACY_ARGS_LOG\"\n"
                "cat > \"$QA_LEGACY_STDIN_LOG\"\n",
                encoding="utf-8",
            )
            make_executable(legacy)

            env = clean_git_environment()
            env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
            env["QA_PNPM_CWD_LOG"] = str(parent / "pnpm-cwd.log")
            env["QA_PNPM_ARGS_LOG"] = str(parent / "pnpm-args.log")
            env["QA_LEGACY_ARGS_LOG"] = str(legacy_args_log)
            env["QA_LEGACY_STDIN_LOG"] = str(legacy_stdin_log)
            ref_update = "refs/heads/main local refs/heads/main remote\n"
            result = subprocess.run(
                ["sh", str(hook), "origin", "git@example.test:qa-team.git"],
                cwd=nested,
                env=env,
                input=ref_update,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                legacy_args_log.read_text(encoding="utf-8").strip(),
                "origin|git@example.test:qa-team.git",
            )
            self.assertEqual(legacy_stdin_log.read_text(encoding="utf-8"), ref_update)
            self.assertEqual(
                (parent / "pnpm-cwd.log").read_text(encoding="utf-8").strip(),
                str(repo.resolve()),
            )
            self.assertEqual(
                (parent / "pnpm-args.log").read_text(encoding="utf-8").strip(),
                "run verify:push",
            )

    def test_linked_worktree_uses_legacy_hook_from_common_git_directory(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa pre-push worktree ") as raw:
            parent = Path(raw)
            repo, _, fake_bin = self.make_repo(parent)
            subprocess.run(
                ["git", "commit", "--allow-empty", "-qm", "initial"],
                cwd=repo,
                env={
                    **clean_git_environment(),
                    "GIT_AUTHOR_NAME": "QA Test",
                    "GIT_AUTHOR_EMAIL": "qa@example.test",
                    "GIT_COMMITTER_NAME": "QA Test",
                    "GIT_COMMITTER_EMAIL": "qa@example.test",
                },
                check=True,
            )
            worktree = parent / "linked worktree"
            subprocess.run(
                ["git", "worktree", "add", "-qb", "test-worktree", str(worktree)],
                cwd=repo,
                env=clean_git_environment(),
                check=True,
            )
            worktree_hook = worktree / ".githooks" / "pre-push"
            worktree_hook.parent.mkdir()
            shutil.copy2(PRE_PUSH, worktree_hook)

            legacy_marker = parent / "legacy-worktree.log"
            legacy = repo / ".git" / "hooks" / "pre-push"
            legacy.write_text(
                "#!/bin/sh\n"
                "printf '%s|%s\\n' \"$1\" \"$2\" > \"$QA_LEGACY_MARKER\"\n",
                encoding="utf-8",
            )
            make_executable(legacy)

            env = clean_git_environment()
            env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
            env["QA_PNPM_CWD_LOG"] = str(parent / "pnpm-cwd.log")
            env["QA_PNPM_ARGS_LOG"] = str(parent / "pnpm-args.log")
            env["QA_LEGACY_MARKER"] = str(legacy_marker)
            result = subprocess.run(
                [
                    "sh",
                    str(worktree_hook),
                    "origin",
                    "git@example.test:qa-team.git",
                ],
                cwd=worktree,
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                legacy_marker.read_text(encoding="utf-8").strip(),
                "origin|git@example.test:qa-team.git",
            )
            self.assertEqual(
                (parent / "pnpm-cwd.log").read_text(encoding="utf-8").strip(),
                str(worktree.resolve()),
            )
            self.assertEqual(
                (parent / "pnpm-args.log").read_text(encoding="utf-8").strip(),
                "run verify:push",
            )

    def test_failing_legacy_hook_blocks_verification(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa pre-push ") as raw:
            parent = Path(raw)
            repo, hook, fake_bin = self.make_repo(parent)
            legacy = repo / ".git" / "hooks" / "pre-push"
            legacy.write_text("#!/bin/sh\nexit 23\n", encoding="utf-8")
            make_executable(legacy)

            result, pnpm_cwd_log, pnpm_args_log = self.run_hook(
                repo,
                hook,
                fake_bin,
                cwd=repo,
            )
            self.assertEqual(result.returncode, 23, result.stderr)
            self.assertFalse(pnpm_cwd_log.exists())
            self.assertFalse(pnpm_args_log.exists())

    def test_non_executable_legacy_hook_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa pre-push ") as raw:
            parent = Path(raw)
            repo, hook, fake_bin = self.make_repo(parent)
            legacy = repo / ".git" / "hooks" / "pre-push"
            legacy.write_text("#!/bin/sh\nexit 29\n", encoding="utf-8")

            result, pnpm_cwd_log, pnpm_args_log = self.run_hook(
                repo,
                hook,
                fake_bin,
                cwd=repo,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(pnpm_cwd_log.exists())
            self.assertTrue(pnpm_args_log.exists())

    def test_legacy_symlink_to_tracked_hook_does_not_recurse(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa pre-push ") as raw:
            parent = Path(raw)
            repo, hook, fake_bin = self.make_repo(parent)
            legacy = repo / ".git" / "hooks" / "pre-push"
            legacy.symlink_to(Path("../../.githooks/pre-push"))

            result, pnpm_cwd_log, pnpm_args_log = self.run_hook(
                repo,
                hook,
                fake_bin,
                cwd=repo,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(pnpm_cwd_log.exists())
            self.assertTrue(pnpm_args_log.exists())


if __name__ == "__main__":
    unittest.main()
