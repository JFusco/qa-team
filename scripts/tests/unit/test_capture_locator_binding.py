#!/usr/bin/env python3
"""Bind screenshot subjects to their planned checkpoints and immutable sidecars."""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    capture_index_fixture,
    handoff_fixture,
    materialize_capture_index_files,
)


class CaptureLocatorBindingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = plan_fixture()
        self.locator = {
            "strategy": "role", "role": "heading", "value": "Page Structure Locked.", "exact": True,
        }
        self.plan["contract"]["capture"]["repro_specs"][0]["steps"][1]["locator"] = copy.deepcopy(self.locator)
        self.index = capture_index_fixture("checkout.rapid-submit.desktop", "locator")
        self.index["captures"][0]["locator"] = copy.deepcopy(self.locator)
        temporary = tempfile.TemporaryDirectory(prefix="qa-capture-locator-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        materialize_capture_index_files(self.index, self.plan, root, "capture")
        self.output = root / "capture"

    @staticmethod
    def reseal(index: dict) -> None:
        index["content_digest"] = qh.document_digest(
            {key: value for key, value in index.items() if key != "content_digest"}
        )

    def rewrite_sidecar(self, update) -> None:
        capture = self.index["captures"][0]
        path = self.output / capture["sidecar_path"]
        sidecar = json.loads(path.read_text())
        update(sidecar)
        data = (json.dumps(sidecar) + "\n").encode()
        path.write_bytes(data)
        capture["sidecar_digest"] = f"sha256:{hashlib.sha256(data).hexdigest()}"
        self.reseal(self.index)

    def test_matching_meaningful_visible_locator_passes(self) -> None:
        qh.validate_capture_index(self.index, "$", plan=self.plan)
        qh.validate_capture_index_files(self.index, self.output, plan=self.plan)

    def test_every_locator_field_remains_bound_to_plan(self) -> None:
        alternatives = [
            {"strategy": "css", "value": "body"},
            {"strategy": "text", "value": self.locator["value"], "exact": True},
            {**self.locator, "value": "Sign in"},
            {**self.locator, "role": "button"},
            {**self.locator, "exact": False},
            {key: value for key, value in self.locator.items() if key != "exact"},
        ]
        for locator in alternatives:
            with self.subTest(locator=locator):
                index = copy.deepcopy(self.index)
                index["captures"][0]["locator"] = locator
                self.reseal(index)
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.validate_capture_index(index, "$", plan=self.plan)
                self.assertIn("capture locator does not match the plan", caught.exception.message)

    def test_missing_or_invalid_record_locator_fails(self) -> None:
        for locator in (None, {"strategy": "role", "value": "Missing role"}):
            with self.subTest(locator=locator):
                index = copy.deepcopy(self.index)
                if locator is None:
                    index["captures"][0].pop("locator")
                else:
                    index["captures"][0]["locator"] = locator
                self.reseal(index)
                with self.assertRaises(qh.HarnessError):
                    qh.validate_capture_index(index, "$", plan=self.plan)

    def test_resealed_sidecar_locator_mismatch_fails(self) -> None:
        self.rewrite_sidecar(lambda sidecar: sidecar.update(locator={"strategy": "css", "value": "body"}))
        qh.validate_capture_index(self.index, "$", plan=self.plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index_files(self.index, self.output, plan=self.plan)
        self.assertTrue(caught.exception.path.endswith(".sidecar.locator"))

    def test_missing_sidecar_locator_fails(self) -> None:
        self.rewrite_sidecar(lambda sidecar: sidecar.pop("locator"))
        with self.assertRaises(qh.HarnessError):
            qh.validate_capture_index_files(self.index, self.output, plan=self.plan)

    def test_v1_index_requires_recapture(self) -> None:
        self.index["schema_version"] = "browser-qa-capture/v1"
        self.index["captures"][0].pop("locator")
        self.reseal(self.index)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index(self.index, "$", plan=self.plan)
        self.assertIn("recapture", caught.exception.message)
        self.assertEqual("browser-qa/v14", qh.SCHEMA_VERSION)

    def test_v1_sidecar_is_rejected_even_with_matching_locator(self) -> None:
        self.rewrite_sidecar(lambda sidecar: sidecar.update(schema_version="browser-qa-capture/v1"))
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index_files(self.index, self.output, plan=self.plan)
        self.assertTrue(caught.exception.path.endswith(".sidecar.schema_version"))

    def test_initial_handoff_rejects_resealed_locator_substitution(self) -> None:
        plan = plan_fixture()
        handoff = handoff_fixture()
        qh.validate_handoff(handoff, plan)
        index = handoff["capture_indexes"][0]
        index["captures"][0]["locator"] = {"strategy": "css", "value": "body"}
        self.reseal(index)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(handoff, plan)
        self.assertIn("capture locator does not match the plan", caught.exception.message)


if __name__ == "__main__":
    unittest.main()
