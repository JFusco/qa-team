#!/usr/bin/env python3
"""Tests for the deterministic pull request body contract."""

from __future__ import annotations

import os
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
VALIDATOR = ROOT / "scripts" / "validate_pr_body.cjs"
TEMPLATE = ROOT / ".github" / "pull_request_template.md"


class PullRequestBodyTests(unittest.TestCase):
    def valid_body(self) -> str:
        body = TEMPLATE.read_text(encoding="utf-8")
        replacements = {
            "<!-- Describe the outcome and why it is needed in 1-3 concise sentences. -->": "Standardize deterministic Git delivery for review.",
            "<!-- Use a GitHub closing keyword so the issue closes on merge, for example: Closes #123 -->": "Closes #111",
            "<!-- List the concrete, in-scope changes. -->": "- Add the canonical pull request contract.",
            "<!-- List the exact checks run and their outcomes. Distinguish local, hosted, and live-provider evidence. -->": "- pnpm run verify:ci passed locally.",
            "<!-- Describe the remaining risk, or state why risk is negligible. -->": "Existing pull requests must adopt the required structure.",
            "<!-- Describe the smallest safe way to revert or disable the change. -->": "Revert the delivery-tooling commit.",
            "- [ ]": "- [x]",
        }
        for old, new in replacements.items():
            body = body.replace(old, new)
        return body

    def run_validator(self, body: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["node", str(VALIDATOR)],
            cwd=ROOT,
            env={**os.environ, "PR_BODY": body},
            text=True,
            capture_output=True,
            check=False,
        )

    def test_canonical_body_passes(self) -> None:
        result = self.run_validator(self.valid_body())
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_issue_closure_fails(self) -> None:
        result = self.run_validator(self.valid_body().replace("Closes #111", "Related #111"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Linked issue must", result.stderr)


if __name__ == "__main__":
    unittest.main()
