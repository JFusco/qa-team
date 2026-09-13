"""Identical safe bytes may skip regex scans, never changed data or rules."""
import copy
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from qa_harness_lib import core


class SecretScanCacheTests(unittest.TestCase):
    def setUp(self):
        core._SECRET_FREE_DIGESTS.clear()

    def tearDown(self):
        core._SECRET_FREE_DIGESTS.clear()

    def test_repeated_equal_bytes_skip_regex_work(self):
        pattern = Mock(wraps=re.compile("forbidden"))
        value = {"steps": ["Open shared route"]}
        with patch.object(core, "SECRET_PATTERNS", (pattern,)):
            self.assertFalse(core.has_secret(value))
            self.assertFalse(core.has_secret(copy.deepcopy(value)))
        self.assertEqual(1, pattern.search.call_count)

    def test_nested_mutation_is_rescanned(self):
        value = {"steps": ["Open shared route"]}
        self.assertFalse(core.has_secret(value))
        value["steps"][0] = "Authorization: Bearer synthetic-value-for-test"
        self.assertTrue(core.has_secret(value))

    def test_changed_rules_do_not_reuse_an_old_result(self):
        self.assertFalse(core.has_secret("shared route"))
        with patch.object(core, "SECRET_PATTERNS", (re.compile("shared"),)):
            self.assertTrue(core.has_secret("shared route"))

    def test_positive_detections_are_not_cached(self):
        value = "Authorization: Bearer synthetic-value-for-test"
        self.assertTrue(core.has_secret(value))
        self.assertTrue(core.has_secret(value))
        self.assertEqual(set(), core._SECRET_FREE_DIGESTS)

    def test_scan_and_cache_key_use_the_same_frozen_text(self):
        value = {"note": "safe"}
        def scan(text):
            value["note"] = "Authorization: Bearer synthetic-value-for-test"
            return None
        with patch.object(core, "SECRET_PATTERNS", (Mock(search=Mock(side_effect=scan)),)):
            self.assertFalse(core.has_secret(value))
        self.assertTrue(core.has_secret(value))

    def test_cache_is_bounded_and_retains_no_payload(self):
        with patch.object(core, "_SECRET_FREE_CACHE_LIMIT", 3):
            for index in range(9):
                self.assertFalse(core.has_secret({"description": "public fixture " + str(index)}))
                self.assertLessEqual(len(core._SECRET_FREE_DIGESTS), 3)
        for patterns, digest in core._SECRET_FREE_DIGESTS:
            self.assertEqual(core.SECRET_PATTERNS, patterns)
            self.assertRegex(digest, r"^[a-f0-9]{64}$")


if __name__ == "__main__":
    unittest.main()
