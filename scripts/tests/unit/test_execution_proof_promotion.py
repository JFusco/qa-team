#!/usr/bin/env python3
"""Post-finalization proof consumption for guarded memory promotion."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from scripts.tests.unit.test_memory_run_finalization_v2 import _prepared, _reduce


class ExecutionProofPromotionTests(unittest.TestCase):
    def test_promotion_rejects_resealed_browser_result_proof(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            ledger = copy.deepcopy(value["ledger"])
            ledger.pop("content_digest")
            source = ledger["sources"][0]
            proof = source["execution_proof"]
            proof.pop("content_digest")
            proof["action_results"][-1]["result_digest"] = "sha256:" + "f" * 64
            source["execution_proof"] = qh.seal_artifact(proof)
            source["validation"]["execution_proof_digest"] = source[
                "execution_proof"
            ]["content_digest"]
            ledger = qh.seal_artifact(ledger)

            with self.assertRaises(qh.HarnessError):
                _reduce({**value, "ledger": ledger})


if __name__ == "__main__":
    unittest.main()
