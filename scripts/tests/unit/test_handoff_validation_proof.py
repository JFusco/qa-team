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
    orchestration_authority_fixture,
    supporting_handoffs,
    triage_fixture,
)
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.run_next_test_fixtures import single_run_next_action


class HandoffValidationProofTests(unittest.TestCase):
    def _authority(
        self, workspace: Path, plan: dict | None = None
    ) -> tuple[Path, dict, Path, dict, Path, Path]:
        plan = copy.deepcopy(plan or plan_fixture())
        root = qh.initialize_run_layout(workspace, plan["run_id"])["run_dir"]
        qh.initialize_run_learning(
            workspace,
            root,
            plan["run_id"],
            as_of="2026-09-10T14:00:00Z",
        )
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
        state_handoffs = [("functional.json", handoff)]
        for filename, supporting in supporting_handoffs():
            assignment_id = supporting["source"]["agent_id"]
            supporting_packet = json.loads(
                (root / "packets" / assignment_id / "packet.json").read_text(
                    encoding="utf-8"
                )
            )
            supporting["packet_digest"] = supporting_packet["content_digest"]
            supporting["attempt_lineage_id"] = supporting_packet[
                "attempt_lineage_id"
            ]
            state_handoffs.append((filename, supporting))
        orchestration_state, orchestration_setup, bootstrap_observation = (
            orchestration_authority_fixture(
                plan, state_handoffs
            )
        )
        setup_path = root / "orchestration" / "setup.json"
        qh.atomic_write_json(setup_path, orchestration_setup)
        bootstrap_observation_path = write_json(
            workspace / "bootstrap-observation.json", bootstrap_observation
        )
        code, _, stderr = run_cli(
            "browser-bootstrap-preflight",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(root),
            "--input",
            str(bootstrap_observation_path),
        )
        self.assertEqual(qh.EXIT_OK, code, stderr)
        code, _, stderr = run_cli(
            "orchestration-init",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(root),
            "--input",
            str(setup_path),
        )
        self.assertEqual(qh.EXIT_OK, code, stderr)
        qh.atomic_write_json(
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

    def test_successful_validation_persists_canonical_deterministic_receipt(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, plan_path, handoff, handoff_path, receipt_path = (
                self._authority(root)
            )
            code, stdout, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            self.assertEqual(1, len(stdout))
            self.assertEqual(
                json.dumps(
                    stdout[0], ensure_ascii=False, indent=2, sort_keys=True
                ) + "\n",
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
            self.assertEqual(
                4, len(receipt["execution_proof"]["action_results"])
            )
            self.assertEqual(
                "mismatched",
                receipt["execution_proof"]["action_results"][-1][
                    "expectation_outcome"
                ],
            )
            self.assertNotIn("timestamp", receipt)
            self.assertFalse(
                any(str(root) in str(value) for value in receipt.values())
            )
            qh.validate_handoff_validation_receipt(receipt, plan, handoff)

    def test_run_next_consumes_untouched_cli_receipt_and_rejects_noncanonical_bytes(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, plan_path, handoff, handoff_path, receipt_path = (
                self._authority(root)
            )
            qh.atomic_write_json(root / "intake.json", plan["contract"]["intake"])
            qh.atomic_write_json(plan_path, plan)
            qh.atomic_write_json(handoff_path, handoff)
            state_path = root / "orchestration" / "state.json"
            qh.atomic_write_json(
                state_path, json.loads(state_path.read_text(encoding="utf-8"))
            )
            code, _, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            canonical_bytes = receipt_path.read_bytes()

            code, stdout, stderr = run_cli(
                "run-next",
                "--run-dir",
                str(root),
                "--evaluated-at",
                "2026-09-10T15:30:00Z",
            )

            self.assertEqual(qh.EXIT_OK, code, stderr)
            self.assertEqual(
                "handoff-required", single_run_next_action(stdout)["reason_code"]
            )
            self.assertEqual(canonical_bytes, receipt_path.read_bytes())

            receipt = json.loads(canonical_bytes)
            receipt_path.write_text(
                json.dumps(receipt, ensure_ascii=False, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            code, _, stderr = run_cli(
                "run-next",
                "--run-dir",
                str(root),
                "--evaluated-at",
                "2026-09-10T15:30:00Z",
            )

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "RUN_NEXT_AUTHORITY_ENCODING_INVALID",
                stderr[0]["error"]["code"],
            )

    def test_handoff_status_and_evidence_must_project_exact_browser_results(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, _, handoff, _, _ = self._authority(root)
            state = json.loads(
                (root / "orchestration" / "state.json").read_text(
                    encoding="utf-8"
                )
            )

            wrong_status = copy.deepcopy(handoff)
            wrong_status["executions"][0]["checkpoint_results"][-1][
                "status"
            ] = "pass"
            with self.assertRaisesRegex(
                qh.HarnessError, "status does not match its exact browser"
            ):
                qh.validate_handoff(
                    wrong_status, plan, orchestration_state=state
                )

            wrong_evidence = copy.deepcopy(handoff)
            wrong_evidence["executions"][0]["checkpoint_results"][1][
                "evidence_ids"
            ] = ["ev-a-ui"]
            with self.assertRaisesRegex(
                qh.HarnessError, "evidence does not match its exact browser"
            ):
                qh.validate_handoff(
                    wrong_evidence, plan, orchestration_state=state
                )

    def test_checkpoint_action_results_reject_prose_reordering_omission_and_tampering(
        self,
    ) -> None:
        plan = plan_fixture()
        plan["workflows"][0]["steps"][0]["execution"].append(
            {
                "operation_id": "assert-checkout-url",
                "action": "assert-url",
                "target": {"kind": "url", "value": "/checkout"},
                "parameters": {},
                "expected": {"predicate": "url-equals", "value": "/checkout"},
                "mutation": "none",
                "timeout_ms": 10000,
            }
        )
        qh.validate_plan(plan)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, _, handoff, _, _ = self._authority(root, plan)
            state = json.loads(
                (root / "orchestration" / "state.json").read_text(
                    encoding="utf-8"
                )
            )
            open_result = handoff["executions"][0]["checkpoint_results"][0]
            self.assertEqual(2, len(open_result["action_results"]))

            prose = copy.deepcopy(handoff)
            prose["executions"][0]["checkpoint_results"][0][
                "action_results"
            ] = "Checkout was visible."
            with self.assertRaisesRegex(qh.HarnessError, "expected an array"):
                qh.validate_handoff(prose, plan, orchestration_state=state)

            reordered = copy.deepcopy(handoff)
            reordered["executions"][0]["checkpoint_results"][0][
                "action_results"
            ].reverse()
            with self.assertRaisesRegex(qh.HarnessError, "browser queue order"):
                qh.validate_handoff(reordered, plan, orchestration_state=state)

            missing = copy.deepcopy(handoff)
            missing["executions"][0]["checkpoint_results"][0][
                "action_results"
            ].pop()
            with self.assertRaisesRegex(
                qh.HarnessError, "do not match persisted browser result proof"
            ):
                qh.validate_handoff(missing, plan, orchestration_state=state)

            alterations = {
                "action_id": "qaxa-forged-action",
                "action_digest": "sha256:" + "1" * 64,
                "result_id": "forged-result",
                "result_digest": "sha256:" + "2" * 64,
                "status": "error",
                "expectation_outcome": "mismatched",
                "observed": {"predicate": "url-equals", "value": "/forged"},
                "evidence_ids": [],
            }
            for field, replacement in alterations.items():
                with self.subTest(field=field):
                    altered = copy.deepcopy(handoff)
                    altered["executions"][0]["checkpoint_results"][0][
                        "action_results"
                    ][0][field] = replacement
                    with self.assertRaisesRegex(
                        qh.HarnessError,
                        "do not match persisted browser result proof",
                    ):
                        qh.validate_handoff(
                            altered, plan, orchestration_state=state
                        )

    def test_resealed_receipt_cannot_substitute_a_browser_result_digest(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, plan, plan_path, handoff, handoff_path, receipt_path = (
                self._authority(root)
            )
            code, stdout, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            state = json.loads(
                (root / "orchestration" / "state.json").read_text(
                    encoding="utf-8"
                )
            )
            forged = copy.deepcopy(stdout[0])
            forged.pop("content_digest")
            proof = forged["execution_proof"]
            proof.pop("content_digest")
            proof["action_results"][-1]["result_digest"] = (
                "sha256:" + "f" * 64
            )
            forged["execution_proof"] = qh.seal_artifact(proof)
            forged = qh.seal_artifact(forged)

            with self.assertRaisesRegex(
                qh.HarnessError, "does not match orchestration results"
            ):
                qh.validate_handoff_validation_receipt(
                    forged,
                    plan,
                    handoff,
                    orchestration_state=state,
                )

    def test_canonical_validation_requires_orchestration_state_for_ordinary_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            root, _, plan_path, _, handoff_path, receipt_path = self._authority(root)
            (root / "orchestration" / "state.json").unlink()

            code, _, stderr = self._validate(
                root, plan_path, handoff_path, receipt_path
            )

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("orchestration state", stderr[-1]["error"]["message"])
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
            self.assertEqual(
                receipt["execution_proof"],
                ledger["sources"][0]["execution_proof"],
            )
            self.assertEqual(
                receipt["execution_proof"]["content_digest"],
                proof["execution_proof_digest"],
            )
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
