#!/usr/bin/env python3
"""Filesystem-boundary tests for durable QA memory."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.tests.unit.test_memory_cli import run_cli


class MemoryStorageSecurityTests(unittest.TestCase):
    def test_namespace_and_managed_storage_symlinks_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            outside = root / "outside"
            memory_dir.mkdir()
            outside.mkdir()
            namespace = memory_dir / "checkout-staging"
            namespace.symlink_to(outside, target_is_directory=True)

            code, _, error = run_cli(
                "memory-init",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--application",
                "storefront",
                "--environment-class",
                "staging",
                "--tenant",
                "shop-staging",
            )
            self.assertNotEqual(0, code)
            self.assertEqual("MEMORY_STORAGE_UNSAFE", error[-1]["error"]["code"])
            self.assertFalse((outside / "catalog.json").exists())

            namespace.unlink()
            code, _, error = run_cli(
                "memory-init",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--application",
                "storefront",
                "--environment-class",
                "staging",
                "--tenant",
                "shop-staging",
            )
            self.assertEqual(0, code, error)

            records = namespace / "records"
            records.rmdir()
            records.symlink_to(outside, target_is_directory=True)
            code, _, error = run_cli(
                "memory-inspect",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
            )
            self.assertNotEqual(0, code)
            self.assertEqual("MEMORY_STORAGE_UNSAFE", error[-1]["error"]["code"])
            self.assertEqual([], list(outside.iterdir()))


if __name__ == "__main__":
    unittest.main()
