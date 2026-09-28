#!/usr/bin/env python3
"""Tests for deterministic semantic-release notes."""

from __future__ import annotations

import subprocess
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PLUGIN = ROOT / "scripts" / "semantic-release-notes.cjs"


class ReleaseNotesTests(unittest.TestCase):
    def render(self, commits: str, version: str = "2.3.0") -> str:
        script = textwrap.dedent(
            f"""
            const {{ generateNotes }} = require(process.argv[1]);
            const commits = {commits};
            generateNotes({{}}, {{ commits, nextRelease: {{ version: {version!r} }} }})
              .then((notes) => process.stdout.write(notes));
            """
        )
        result = subprocess.run(
            ["node", "-e", script, str(PLUGIN)],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_release_notes_use_the_fixed_deterministic_structure(self) -> None:
        notes = self.render(
            """[
              { message: "docs: update guide", hash: "dddddddd" },
              { message: "fix(api): correct output", hash: "bbbbbbbb" },
              { message: "feat(core)!: replace schema", hash: "cccccccc", notes: [{ title: "BREAKING CHANGE", text: "schema" }] },
              { message: "feat(ui): add search", hash: "aaaaaaaa" },
            ]"""
        )
        self.assertEqual(
            notes,
            """# Release 2.3.0

## Summary

This release contains 1 breaking change, 1 feature, 1 fix, and 1 other change.

## Breaking changes

- **core:** replace schema (`ccccccc`)

## Features

- **ui:** add search (`aaaaaaa`)

## Fixes

- **api:** correct output (`bbbbbbb`)

## Other changes

- update guide (`ddddddd`)
""",
        )

    def test_empty_sections_remain_explicit(self) -> None:
        self.assertEqual(self.render("[]", "1.0.0").count("- None."), 4)


if __name__ == "__main__":
    unittest.main()
