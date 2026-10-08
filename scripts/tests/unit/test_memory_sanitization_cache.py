"""Sanitization reuse cannot hide changed data or carry validation authority."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError
from qa_harness_lib.memory import security


class MemorySanitizationCacheTests(unittest.TestCase):
    def setUp(self):
        security._SAFE_MEMORY_DIGESTS.clear()
        security._SAFE_MEMORY_WALK_DIGESTS.clear()

    def tearDown(self):
        security._SAFE_MEMORY_DIGESTS.clear()
        security._SAFE_MEMORY_WALK_DIGESTS.clear()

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

    def test_generated_protocol_ids_do_not_trigger_payment_card_detection(self):
        luhn_payload = "abc27292866166151229def0"
        prefixes = (
            "qaca", "qaconsole", "qacontext", "qaedge", "qaf", "qam",
            "qamap", "qamc", "qame", "qao", "qapi", "qapi-event",
            "qavariant", "qaxa",
        )
        for prefix in prefixes:
            with self.subTest(prefix=prefix):
                security.reject_forbidden_memory_data(
                    {"protocol_id": f"{prefix}-v1-{luhn_payload}"}
                )

        security.reject_forbidden_memory_data(
            {"result_id": f"call-1-qaxa-v1-{luhn_payload}"}
        )
        for malformed in ("call-0-qaxa", "call-1-other", "call-qaxa"):
            with self.subTest(malformed=malformed), self.assertRaises(HarnessError):
                security.reject_forbidden_memory_data(
                    {"result_id": f"{malformed}-v1-{luhn_payload}"}
                )

        with self.assertRaises(HarnessError) as caught:
            security.reject_forbidden_memory_data(
                {"description": "Generated value 27292866166151229"},
                "current",
            )
        self.assertEqual("current.description", caught.exception.path)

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

    def test_different_wrappers_reuse_validated_subtrees(self):
        shared = {"description": "Read the current project", "steps": ["open", "inspect"]}
        pattern = Mock(wraps=security.EMAIL_RE)
        with patch.object(security, "EMAIL_RE", pattern):
            security.reject_forbidden_memory_data({"run_id": "first-run", "workflow": shared})
            first = pattern.search.call_count
            security.reject_forbidden_memory_data({"run_id": "second-run", "workflow": copy.deepcopy(shared)})
        self.assertEqual(first + 1, pattern.search.call_count)

    def test_cached_subtree_cannot_authorize_a_forbidden_parent_field(self):
        shared = {"description": "safe"}
        security.reject_forbidden_memory_data({"workflow": shared})
        with self.assertRaises(HarnessError) as caught:
            security.reject_forbidden_memory_data({"cookies": copy.deepcopy(shared)}, "current")
        self.assertEqual("current.cookies", caught.exception.path)

    def test_walk_cache_is_bounded_and_retains_only_digests(self):
        with patch.object(security, "_SAFE_MEMORY_WALK_CACHE_LIMIT", 3):
            for index in range(10):
                security.reject_forbidden_memory_data({"description": f"safe subtree {index}"})
                self.assertLessEqual(len(security._SAFE_MEMORY_WALK_DIGESTS), 3)
        for digest in security._SAFE_MEMORY_WALK_DIGESTS:
            self.assertRegex(digest, r"^sha256:[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
