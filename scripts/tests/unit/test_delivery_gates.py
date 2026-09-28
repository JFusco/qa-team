#!/usr/bin/env python3
"""Regression checks for commit, PR, and private release gates."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.tests.run import shard


ROOT = Path(__file__).resolve().parents[3]


class DeliveryGateTests(unittest.TestCase):
    def test_pr_body_and_commitlint_keep_read_only_authority(self) -> None:
        self.assertFalse((ROOT / ".github/workflows/pr.yml").exists())
        commitlint = (ROOT / ".github/workflows/commitlint.yml").read_text()
        self.assertIn("contents: read", commitlint)
        self.assertIn("commitlint", commitlint)
        self.assertIn("pnpm run lint:pr", commitlint)
        self.assertNotIn("contents: write", commitlint)

        companion_evals = (ROOT / ".github/workflows/skill-evals.yml").read_text()
        self.assertIn("      - 'scripts/**'", companion_evals)
        self.assertIn("      - '!scripts/wiki/graph/data/**'", companion_evals)
        self.assertLess(
            companion_evals.index("      - 'scripts/**'"),
            companion_evals.index("      - '!scripts/wiki/graph/data/**'"),
        )

    def test_package_exposes_private_delivery_tooling(self) -> None:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertIs(package["private"], True)
        self.assertEqual("husky", package["scripts"]["prepare"])
        for script in (
            "lint:commit",
            "lint:pr",
            "lint:commits:last",
            "release:dry",
            "release:preflight",
            "release:preflight:selftest",
            "cms:catalog",
            "cms:certifications",
        ):
            self.assertIn(script, package["scripts"])
        self.assertNotIn("commit", package["scripts"])
        self.assertNotIn("pr:create", package["scripts"])
        dependencies = package["devDependencies"]
        self.assertEqual("^20.5.3", dependencies["@commitlint/cli"])
        self.assertEqual("^20.5.3", dependencies["@commitlint/config-conventional"])
        for dependency in (
            "husky",
            "semantic-release",
            "@semantic-release/changelog",
            "@semantic-release/commit-analyzer",
            "@semantic-release/git",
            "@semantic-release/github",
            "@semantic-release/npm",
        ):
            self.assertIn(dependency, dependencies)

    def test_husky_hook_uses_standalone_commitlint(self) -> None:
        self.assertFalse((ROOT / ".husky/prepare-commit-msg").exists())
        self.assertEqual(
            '#!/usr/bin/env sh\npnpm exec commitlint --config commitlint.config.cjs --edit "$1"\n',
            (ROOT / ".husky/commit-msg").read_text(encoding="utf-8"),
        )
        self.assertFalse((ROOT / ".githooks/pre-commit").exists())
        self.assertFalse((ROOT / ".githooks/pre-push").exists())
        self.assertFalse((ROOT / "scripts/install-git-hooks.cjs").exists())
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn(".env", ignored)
        self.assertIn(".env.local", ignored)
        self.assertFalse((ROOT / ".env.example").exists())

    def test_release_workflow_publishes_the_exact_successful_quality_commit(self) -> None:
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        ordered = [
            "pnpm install --frozen-lockfile",
            "pnpm run release:preflight",
            "pnpm run release:preflight:selftest",
            "pnpm run cms:certifications",
            "pnpm exec semantic-release",
        ]
        offsets = [workflow.index(item) for item in ordered]
        self.assertEqual(sorted(offsets), offsets)
        self.assertIn("workflow_run:", workflow)
        self.assertIn("workflows: [Quality]", workflow)
        self.assertIn("github.event.workflow_run.conclusion == 'success'", workflow)
        self.assertIn("github.event.workflow_run.event == 'push'", workflow)
        self.assertIn("github.event.workflow_run.head_branch == 'main'", workflow)
        self.assertIn("ref: ${{ github.event.workflow_run.head_sha }}", workflow)
        self.assertIn("QUALITY_HEAD_SHA: ${{ github.event.workflow_run.head_sha }}", workflow)
        self.assertIn(
            'git diff --name-only "${QUALITY_HEAD_SHA}^1" "$QUALITY_HEAD_SHA"',
            workflow,
        )
        self.assertNotIn("git diff-tree", workflow)
        self.assertIn("wiki/*|scripts/wiki/graph/data/graph.json", workflow)
        self.assertIn("id: scope", workflow)
        self.assertIn("name: Adopt wiki-only main descendants", workflow)
        self.assertIn("git fetch --no-tags origin main", workflow)
        self.assertIn('git merge-base --is-ancestor "$QUALITY_HEAD_SHA" "$latest"', workflow)
        self.assertIn('git diff --name-only "$QUALITY_HEAD_SHA" "$latest"', workflow)
        self.assertIn('git checkout --detach "$latest"', workflow)
        self.assertIn("HUSKY: '0'", workflow)
        self.assertEqual(9, workflow.count("if: steps.scope.outputs.substantive == 'true'"))
        self.assertNotIn("pnpm run verify:ci", workflow)
        self.assertNotIn("playwright install", workflow)
        self.assertIn("contents: write", workflow)
        self.assertNotIn("id-token:", workflow)
        self.assertNotIn("NPM_TOKEN", workflow)
        release_config = (ROOT / ".releaserc.cjs").read_text(encoding="utf-8")
        self.assertIn('npmPublish: false', release_config)
        self.assertIn('@semantic-release/github', release_config)
        self.assertIn('./scripts/semantic-release-notes.cjs', release_config)
        self.assertNotIn('@semantic-release/release-notes-generator', release_config)

    def test_release_scope_uses_the_exact_merge_first_parent_diff(self) -> None:
        def git(repository: Path, *args: str) -> str:
            return subprocess.run(
                ["git", *args],
                cwd=repository,
                check=True,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            ).stdout.strip()

        def changed_paths(repository: Path, revision: str) -> list[str]:
            output = git(repository, "diff", "--name-only", f"{revision}^1", revision)
            return output.splitlines() if output else []

        def is_substantive(paths: list[str]) -> bool:
            return any(
                not (
                    path.startswith("wiki/")
                    or path == "scripts/wiki/graph/data/graph.json"
                )
                for path in paths
            )

        with tempfile.TemporaryDirectory(prefix="qa-team-release-scope-") as temporary:
            repository = Path(temporary)
            git(repository, "init", "--initial-branch=main")
            git(repository, "config", "user.name", "QA Team Test")
            git(repository, "config", "user.email", "qa-team@example.invalid")
            (repository / "README.md").write_text("base\n", encoding="utf-8")
            git(repository, "add", "README.md")
            git(repository, "commit", "-m", "chore: initialize fixture")

            git(repository, "switch", "-c", "substantive")
            (repository / "src").mkdir()
            (repository / "src" / "feature.py").write_text("enabled = True\n", encoding="utf-8")
            git(repository, "add", "src/feature.py")
            git(repository, "commit", "-m", "fix(release): add substantive fixture")
            git(repository, "switch", "main")
            git(repository, "merge", "--no-ff", "substantive", "-m", "Merge substantive fixture")
            substantive_merge = git(repository, "rev-parse", "HEAD")
            self.assertEqual(["src/feature.py"], changed_paths(repository, substantive_merge))
            self.assertTrue(is_substantive(changed_paths(repository, substantive_merge)))

            git(repository, "switch", "-c", "wiki-only")
            (repository / "wiki").mkdir()
            (repository / "wiki" / "journal.md").write_text("record\n", encoding="utf-8")
            git(repository, "add", "wiki/journal.md")
            git(repository, "commit", "-m", "docs(wiki): add fixture journal")
            git(repository, "switch", "main")
            git(repository, "merge", "--no-ff", "wiki-only", "-m", "Merge wiki fixture")
            wiki_merge = git(repository, "rev-parse", "HEAD")
            self.assertEqual(["wiki/journal.md"], changed_paths(repository, wiki_merge))
            self.assertFalse(is_substantive(changed_paths(repository, wiki_merge)))

    def test_quality_runs_complete_verification_with_budgeted_lanes(self) -> None:
        workflow = (ROOT / ".github/workflows/quality.yml").read_text(encoding="utf-8")
        for job in ("scope:", "core:", "browser:", "quality:"):
            self.assertIn(f"  {job}", workflow)
        for command in (
            "pnpm run lint:python",
            "pnpm run typecheck:python",
            "pnpm run cms:catalog",
            "pnpm run validate:skill",
            "pnpm run wiki:check",
            "pnpm run test:unit",
            "pnpm run test:integration",
            "pnpm run capture:doctor",
            "pnpm run test:browser",
        ):
            self.assertEqual(1, workflow.count(command), command)
        self.assertEqual(1, workflow.count("playwright install"))
        self.assertNotIn("shard: [1, 2, 3]", workflow)
        self.assertIn("run: pnpm run test:integration", workflow)
        self.assertIn("needs: [scope, core, browser]", workflow)
        self.assertIn("name: quality (3.13)", workflow)
        self.assertIn("wiki/*|scripts/wiki/graph/data/graph.json", workflow)
        self.assertIn("github.event.pull_request.draft", workflow)
        self.assertNotIn("pnpm run verify:ci", workflow)

    def test_shards_cover_a_suite_once_without_overlap(self) -> None:
        class Example(unittest.TestCase):
            def runTest(self) -> None:
                pass

        tests = unittest.TestSuite(Example() for _ in range(11))
        partitions = [list(shard(tests, index, 3)) for index in (1, 2, 3)]
        self.assertEqual([4, 4, 3], [len(items) for items in partitions])
        self.assertEqual(11, sum(len(items) for items in partitions))
        identities = [id(test) for items in partitions for test in items]
        self.assertEqual(len(identities), len(set(identities)))


if __name__ == "__main__":
    unittest.main()
