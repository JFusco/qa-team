#!/usr/bin/env python3
"""Physical packet and specialist-validator proof tests."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.cli.authority import load_ledger_authority

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    handoff_fixture,
    orchestration_state_fixture,
    triage_fixture,
)
from scripts.tests.unit.test_memory_cli import run_cli, write_json


class HandoffValidationProofTests(unittest.TestCase):
    def _authority(self, workspace: Path) -> tuple[Path, dict, Path, dict, Path, Path]:
        plan = plan_fixture()
        root = qh.initialize_run_layout(workspace, plan["run_id"])["run_dir"]
        plan_path = write_json(root / "plan.json", plan)
        code, _, stderr = run_cli(
            "agent-packets",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(root),
        )
        self.assertEqual(qh.EXIT_OK, code, stderr)
        packet_path = root / "packets" / "functional-a" / "packet.json"
        packet = json.loads(packet_path.read_text(encoding="utf-8"))
        handoff = handoff_fixture()
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        orchestration_state = orchestration_state_fixture(
            plan, [("functional.json", handoff)]
        )
        write_json(
            root / "orchestration" / "state.json", orchestration_state
        )
        handoff_path = write_json(root / "handoffs" / "functional.json", handoff)
        receipt_path = (
            root
            / "orchestration"
            / "handoff-validations"
            / f"{handoff['attempt_lineage_id']}.specialist.json"
        )
        return root, plan, plan_path, handoff, handoff_path, receipt_path

    def _validate(
        self, root: Path, plan_path: Path, handoff_path: Path, receipt_path: Path
    ) -> tuple[int, list[dict], list[dict]]:
        return run_cli(
            "validate",
            "--kind",
            "handoff",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(root),
            "--input",
            str(handoff_path),
            "--receipt-out",
            str(receipt_path),
        )

    def test_agent_packets_writes_one_sealed_file_per_assignment_and_lead_index(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, _, _, _, _ = self._authority(root)
            packet_set = qh.build_agent_packets(qh.validate_plan(plan))
            expected_ids = {
                packet["assignment_id"] for packet in packet_set["packets"]
            }
            packet_files = sorted((root / "packets").glob("*/packet.json"))
            self.assertEqual(
                expected_ids,
                {path.parent.name for path in packet_files},
            )
            for path in packet_files:
                qh.validate_agent_packet(
                    json.loads(path.read_text(encoding="utf-8")),
                    plan,
                    expected_assignment_id=path.parent.name,
                )
            index = json.loads((root / "packets" / "index.json").read_text())
            qh.verify_artifact_seal(index, "index:$")
            self.assertEqual("agent-packet-index", index["kind"])
            self.assertEqual(expected_ids, {item["assignment_id"] for item in index["entries"]})
            self.assertNotIn("packets", index)

    def test_successful_validation_stdout_exactly_matches_deterministic_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, plan_path, handoff, handoff_path, receipt_path = self._authority(root)
            code, stdout, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            self.assertEqual(1, len(stdout))
            self.assertEqual(
                json.dumps(stdout[0], ensure_ascii=False, sort_keys=True) + "\n",
                receipt_path.read_text(encoding="utf-8"),
            )
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual(stdout[0], receipt)
            self.assertEqual("browser-qa-validation/v1", receipt["schema_version"])
            self.assertTrue(receipt["ok"])
            self.assertEqual(0, receipt["exit_code"])
            self.assertEqual(qh.document_digest(plan), receipt["plan_digest"])
            self.assertEqual(qh.document_digest(handoff), receipt["handoff_digest"])
            self.assertEqual(handoff["packet_digest"], receipt["packet_digest"])
            self.assertNotIn("timestamp", receipt)
            self.assertFalse(
                any(str(root) in str(value) for value in receipt.values())
            )
            qh.validate_handoff_validation_receipt(receipt, plan, handoff)

    def test_canonical_validation_requires_orchestration_state_for_ordinary_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, _, plan_path, _, handoff_path, receipt_path = self._authority(root)
            (root / "orchestration" / "state.json").unlink()

            code, _, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("state.json", stderr[-1]["error"]["message"])
            self.assertFalse(receipt_path.exists())

    def test_stable_ledger_consumers_reject_a_substitute_handoff_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            root, plan, plan_path, _, _, _ = self._authority(workspace)
            substitute = workspace / "substitute-handoffs"
            substitute.mkdir()
            args = SimpleNamespace(
                plan=plan_path,
                handoffs_dir=substitute,
                triage=None,
            )

            with self.assertRaises(qh.HarnessError) as caught:
                load_ledger_authority(args, plan)

            self.assertIn("canonical handoffs", caught.exception.message)

    def test_failed_validation_writes_no_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, _, plan_path, handoff, handoff_path, receipt_path = self._authority(root)
            handoff["source"]["model"] = "gpt-5.6-terra"
            write_json(handoff_path, handoff)
            code, _, _ = self._validate(root, plan_path, handoff_path, receipt_path)
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertFalse(receipt_path.exists())

    def test_changed_handoff_makes_receipt_stale_and_merge_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, _, plan_path, handoff, handoff_path, receipt_path = self._authority(root)
            code, _, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            handoff["cleanup"]["notes"] = "Changed after specialist validation."
            write_json(handoff_path, handoff)
            ledger_path = root / "ledger.json"
            triage_path = write_json(root / "triage.json", triage_fixture())
            code, _, stderr = run_cli(
                "merge",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(root),
                "--handoffs-dir",
                str(root / "handoffs"),
                "--triage",
                str(triage_path),
                "--out",
                str(ledger_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("handoff_digest", stderr[-1]["error"]["message"])
            self.assertFalse(ledger_path.exists())

    def test_packet_lineage_and_plan_bindings_fail_closed(self) -> None:
        mutations = ("packet", "lineage", "plan")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                root, plan, plan_path, handoff, handoff_path, receipt_path = self._authority(root)
                if mutation == "packet":
                    handoff["packet_digest"] = "sha256:" + "f" * 64
                    write_json(handoff_path, handoff)
                elif mutation == "lineage":
                    handoff["attempt_lineage_id"] = "different-lineage"
                    write_json(handoff_path, handoff)
                    receipt_path = (
                        root
                        / "orchestration"
                        / "handoff-validations"
                        / "different-lineage.specialist.json"
                    )
                else:
                    changed_plan = copy.deepcopy(plan)
                    changed_plan["agent_assignments"].reverse()
                    write_json(plan_path, changed_plan)
                code, _, stderr = self._validate(
                    root, plan_path, handoff_path, receipt_path
                )
                self.assertEqual(qh.EXIT_VALIDATION, code, stderr)
                self.assertFalse(receipt_path.exists())

    def test_lead_merge_requires_receipt_and_records_acceptance_proof(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, plan_path, handoff, handoff_path, receipt_path = self._authority(root)
            with self.assertRaises(qh.HarnessError) as caught:
                qh.merge_run(
                    plan,
                    [("functional.json", handoff)],
                    triage_fixture(),
                    {},
                )
            self.assertEqual(
                "HANDOFF_VALIDATION_RECEIPT_MISSING", caught.exception.error_code
            )

            code, stdout, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            receipt = stdout[0]
            ledger = qh.merge_run(
                plan,
                [("functional.json", handoff)],
                triage_fixture(),
                {handoff["attempt_lineage_id"]: receipt},
            )
            proof = ledger["sources"][0]["validation"]
            self.assertEqual("passed", proof["lead_status"])
            self.assertEqual(qh.document_digest(handoff), proof["handoff_digest"])
            self.assertEqual(handoff["packet_digest"], proof["packet_digest"])
            self.assertEqual(receipt["content_digest"], proof["specialist_receipt_digest"])
            qh.validate_ledger(ledger, plan)

    def test_forged_valid_looking_receipt_cannot_bypass_lead_revalidation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, plan_path, handoff, handoff_path, receipt_path = self._authority(root)
            code, stdout, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            invalid = copy.deepcopy(handoff)
            invalid["source"]["model"] = "gpt-5.6-terra"
            write_json(handoff_path, invalid)
            forged = dict(stdout[0])
            forged["handoff_digest"] = qh.document_digest(invalid)
            forged = qh.seal_artifact(forged)
            write_json(receipt_path, forged)
            ledger_path = root / "ledger.json"
            code, _, stderr = run_cli(
                "merge",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(root),
                "--handoffs-dir",
                str(root / "handoffs"),
                "--triage",
                str(write_json(root / "triage.json", triage_fixture())),
                "--out",
                str(ledger_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("planned assignment", stderr[-1]["error"]["message"])
            self.assertFalse(ledger_path.exists())

    def test_merge_rejects_two_physical_tips_for_one_lineage(self) -> None:
        plan = plan_fixture()
        first = handoff_fixture(suffix="a")
        second = handoff_fixture(suffix="b")
        second["attempt_lineage_id"] = first["attempt_lineage_id"]
        second["packet_digest"] = first["packet_digest"]
        receipt = qh.build_handoff_validation_receipt(plan, first)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.merge_run(
                plan,
                [("first.json", first), ("second.json", second)],
                triage_fixture(),
                {first["attempt_lineage_id"]: receipt},
            )
        self.assertEqual("DUPLICATE_HANDOFF_LINEAGE", caught.exception.error_code)


if __name__ == "__main__":
    unittest.main()
