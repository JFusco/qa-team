#!/usr/bin/env python3
"""Regression checks for commit, PR, and private release gates."""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class DeliveryGateTests(unittest.TestCase):
    def test_pinned_pr_and_commitlint_workflows_remain_byte_exact(self) -> None:
        expected = {
            ".github/workflows/pr.yml": "d60405d89a5d442113723ac0e7ce73db6341220d0b984611cb8a32bdfc36050a",
            ".github/workflows/commitlint.yml": "ccf65891e5761beef63a9d77d42d4f40fb9dbf263fd67f452a6678b764b2bd69",
        }
        for relative_path, expected_digest in expected.items():
            with self.subTest(path=relative_path):
                actual = hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest()
                self.assertEqual(expected_digest, actual)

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

    def test_release_workflow_orders_nonpublishing_private_release_gates(self) -> None:
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        ordered = [
            "pnpm install --frozen-lockfile",
            "pnpm exec playwright install --with-deps chromium",
            "pnpm run release:preflight",
            "pnpm run release:preflight:selftest",
            "pnpm run verify:ci",
            "pnpm run cms:certifications",
            "pnpm exec semantic-release",
        ]
        self.assertIn('PLAYWRIGHT_BROWSERS_PATH: "0"', workflow)
        offsets = [workflow.index(item) for item in ordered]
        self.assertEqual(sorted(offsets), offsets)
        self.assertIn("contents: write", workflow)
        self.assertNotIn("id-token:", workflow)
        self.assertNotIn("NPM_TOKEN", workflow)
        release_config = (ROOT / ".releaserc.cjs").read_text(encoding="utf-8")
        self.assertIn('npmPublish: false', release_config)
        self.assertIn('@semantic-release/github', release_config)


if __name__ == "__main__":
    unittest.main()
