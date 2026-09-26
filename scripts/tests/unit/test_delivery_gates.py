#!/usr/bin/env python3
"""Regression checks for commit, PR, and private release gates."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from scripts.tests.run import shard


ROOT = Path(__file__).resolve().parents[3]


class DeliveryGateTests(unittest.TestCase):
    def test_pr_and_commitlint_keep_their_authority_boundaries(self) -> None:
        pr = (ROOT / ".github/workflows/pr.yml").read_text()
        self.assertIn("contents: read", pr)
        self.assertIn("pull-requests: write", pr)
        self.assertIn("pnpm run pr:create", pr)
        self.assertIn("PR_BOT_TOKEN", pr)
        self.assertIn("workflow_dispatch:", pr)
        self.assertNotIn("\n  push:", pr)
        commitlint = (ROOT / ".github/workflows/commitlint.yml").read_text()
        self.assertIn("contents: read", commitlint)
        self.assertIn("commitlint", commitlint)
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
            "commit",
            "pr:create",
            "lint:commit",
            "lint:commits:last",
            "release:dry",
            "release:preflight",
            "release:preflight:selftest",
            "cms:catalog",
            "cms:certifications",
        ):
            self.assertIn(script, package["scripts"])
        dependencies = package["devDependencies"]
        self.assertEqual("2.7.0", dependencies["@verndale/ai-commit"])
        self.assertEqual("^1.3.5", dependencies["@verndale/ai-pr"])
        for dependency in (
            "husky",
            "dotenv",
            "semantic-release",
            "@semantic-release/changelog",
            "@semantic-release/commit-analyzer",
            "@semantic-release/git",
            "@semantic-release/github",
            "@semantic-release/npm",
            "@semantic-release/release-notes-generator",
        ):
            self.assertIn(dependency, dependencies)

    def test_husky_hooks_preserve_exact_ai_commands_and_local_env(self) -> None:
        self.assertEqual(
            '#!/usr/bin/env sh\npnpm exec ai-commit prepare-commit-msg "$1" "$2"\n',
            (ROOT / ".husky/prepare-commit-msg").read_text(encoding="utf-8"),
        )
        self.assertEqual(
            '#!/usr/bin/env sh\npnpm exec ai-commit lint --edit "$1"\n',
            (ROOT / ".husky/commit-msg").read_text(encoding="utf-8"),
        )
        self.assertFalse((ROOT / ".githooks/pre-commit").exists())
        self.assertFalse((ROOT / ".githooks/pre-push").exists())
        self.assertFalse((ROOT / "scripts/install-git-hooks.cjs").exists())
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn(".env", ignored)
        self.assertIn(".env.local", ignored)
        self.assertTrue((ROOT / ".env.example").is_file())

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
        self.assertIn("git diff-tree --no-commit-id --name-only -r --first-parent", workflow)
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
