"""Sanitization reuse cannot hide changed data or carry validation authority."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError
from qa_harness_lib.memory import security


class MemorySanitizationCacheTests(unittest.TestCase):
    def setUp(self):
        security._SAFE_MEMORY_DIGESTS.clear()

    def tearDown(self):
        security._SAFE_MEMORY_DIGESTS.clear()

    def test_identical_contents_avoid_repeated_secret_scans(self):
        value = {"description": "Follow the current project link", "steps": ["open", "read"]}
        with patch.object(security, "has_secret", wraps=security.has_secret) as scan:
            security.reject_forbidden_memory_data(value)
            security.reject_forbidden_memory_data(copy.deepcopy(value))
            self.assertEqual(scan.call_count, 1)

    def test_in_place_nested_mutation_is_rechecked(self):
        value = {"steps": [{"description": "Read project policy"}]}
        security.reject_forbidden_memory_data(value)
        value["steps"][0]["description"] = "Contact private.person@example.com"
        with self.assertRaises(HarnessError) as caught:
            security.reject_forbidden_memory_data(value, "current")
        self.assertEqual(caught.exception.path, "current.steps[0].description")

    def test_added_forbidden_field_is_rejected_after_a_hit(self):
        value = {"description": "Read the project"}
        security.reject_forbidden_memory_data(value)
        security.reject_forbidden_memory_data(value)
        value["cookies"] = []
        with self.assertRaises(HarnessError):
            security.reject_forbidden_memory_data(value)

    def test_failed_values_are_not_cached_and_keep_current_error_path(self):
        for path in ("first", "second"):
            with self.assertRaises(HarnessError) as caught:
                security.reject_forbidden_memory_data({"email": "redacted"}, path)
            self.assertEqual(caught.exception.path, path + ".email")
        self.assertFalse(security._SAFE_MEMORY_DIGESTS)

    def test_mutation_during_scan_cannot_cache_unchecked_original_bytes(self):
        value = {"description": "private.person@example.com"}

        def mutate_original(_snapshot):
            value["description"] = "now safe"
            return False

        with patch.object(security, "has_secret", side_effect=mutate_original):
            with self.assertRaises(HarnessError):
                security.reject_forbidden_memory_data(value)
        self.assertFalse(security._SAFE_MEMORY_DIGESTS)

    def test_cache_is_bounded_and_retains_only_digests(self):
        with patch.object(security, "_SAFE_MEMORY_CACHE_LIMIT", 3):
            for index in range(10):
                security.reject_forbidden_memory_data({"description": f"safe procedure {index}"})
                self.assertLessEqual(len(security._SAFE_MEMORY_DIGESTS), 3)
        for digest in security._SAFE_MEMORY_DIGESTS:
            self.assertRegex(digest, r"^sha256:[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
