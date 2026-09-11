#!/usr/bin/env python3
"""Filesystem-boundary tests for durable QA memory."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import EXIT_VALIDATION, HarnessError
from qa_harness_lib.memory import store as store_module
from qa_harness_lib.memory.store import MemoryStore
from scripts.tests.unit.test_memory_cli import run_cli


class MemoryStorageSecurityTests(unittest.TestCase):
    def test_mutations_fail_closed_without_an_interprocess_lock(self) -> None:
        namespace = {
            "namespace_id": "checkout-staging",
            "application": "storefront",
            "environment_class": "staging",
            "tenant": "shop-staging",
        }
        with tempfile.TemporaryDirectory() as temporary:
            memory_dir = Path(temporary) / "memory"
            store = MemoryStore(memory_dir, namespace)
            initialized = store.initialize()
            catalog_bytes = store.catalog_path.read_bytes()
            transform_called = False

            def transform(catalog: dict[str, object]) -> dict[str, object]:
                nonlocal transform_called
                transform_called = True
                catalog["generation"] = int(catalog["generation"]) + 1
                return catalog

            with mock.patch.object(store_module, "fcntl", None):
                self.assertEqual(initialized, store.load())
                mutations = (
                    ("initialize", store.initialize),
                    ("compare-and-swap", lambda: store.compare_and_swap(transform)),
                )
                for name, mutate in mutations:
                    with self.subTest(mutation=name):
                        with self.assertRaises(HarnessError) as raised:
                            mutate()
                        self.assertEqual(EXIT_VALIDATION, raised.exception.exit_code)
                        self.assertEqual(
                            "MEMORY_LOCK_UNAVAILABLE", raised.exception.error_code
                        )

            self.assertFalse(transform_called)
            self.assertEqual(catalog_bytes, store.catalog_path.read_bytes())

    def test_mutations_fail_closed_when_lock_acquisition_fails(self) -> None:
        namespace = {
            "namespace_id": "checkout-staging",
            "application": "storefront",
            "environment_class": "staging",
            "tenant": None,
        }
        with tempfile.TemporaryDirectory() as temporary:
            store = MemoryStore(Path(temporary) / "memory", namespace)
            unavailable_lock = mock.Mock(LOCK_EX=1, LOCK_UN=2)
            unavailable_lock.flock.side_effect = OSError("locking unsupported")

            with mock.patch.object(store_module, "fcntl", unavailable_lock):
                with self.assertRaises(HarnessError) as raised:
                    store.initialize()

            self.assertEqual(EXIT_VALIDATION, raised.exception.exit_code)
            self.assertEqual("MEMORY_LOCK_UNAVAILABLE", raised.exception.error_code)
            self.assertFalse(store.catalog_path.exists())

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
