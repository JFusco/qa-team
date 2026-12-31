"""Exercise the production CLI with released packet and observation authority."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from scripts.tests.unit import test_handoff_validation_proof as proof
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.benchmarks import drafts


class CompactHandoffTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.fixture = proof.HandoffValidationProofTests()
        plan = proof.plan_fixture(mode="off")
        self.root = proof.qh.initialize_run_layout(Path(directory.name), plan["run_id"])["run_dir"]
        self.plan, rows, _ = drafts._fixture(self.root, "seeded")
        filename, self.full = rows[0]
        self.plan_path = write_json(self.root / "plan.json", self.plan)
        self.receipt = self.root / "orchestration" / "handoff-validations" / (
            self.full["attempt_lineage_id"] + ".specialist.json"
        )
        (self.root / "handoffs" / filename).unlink()
        self.receipt.unlink()
        self.full.setdefault("referrals", [])
        self.key = self.full["source"]["agent_id"]
        self.target = self.root / "handoffs" / f"{self.key}.json"
        self.args = ("compact-handoff", "--run-dir", str(self.root), "--assignment-id", self.key)
        code, data, errors = run_cli(*self.args)
        self.assertEqual(code, 0, errors)
        self.draft = copy.deepcopy(self.full)
        for execution in self.draft["executions"]:
            for check in execution["checkpoint_results"]:
                del check["action_results"]
        self.envelope = dict(version="compact/v1", binding=data[0]["binding"], handoff=self.draft)
        self.path = self.root / "draft.json"

    def submit(self):
        write_json(self.path, self.envelope)
        return run_cli(*self.args, "--input", str(self.path))

    def test_full_equivalence_and_no_overwrite(self):
        state = self.root / "orchestration" / "state.json"
        before = state.read_bytes()
        code, _, errors = self.submit()
        self.assertEqual(code, 0, errors)
        self.assertFalse(self.receipt.exists())
        self.assertEqual(json.loads(self.target.read_text()), self.full)
        code, output, errors = self.fixture._validate(self.root, self.plan_path, self.target, self.receipt)
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0], proof.qh.build_handoff_validation_receipt(
            self.plan, self.full, orchestration_state=json.loads(before)
        ))
        self.assertEqual(state.read_bytes(), before)
        self.assertNotEqual(self.submit()[0], 0)
        self.assertEqual(json.loads(self.target.read_text()), self.full)

    def test_reject_bad_drafts_before_writing(self):
        original = copy.deepcopy(self.envelope)
        for field in ("binding", "packet_digest", "attempt_lineage_id", "action_results",
                      "evidence_ids", "referrals", "missing-referrals", "model", "version"):
            with self.subTest(field=field):
                self.envelope = copy.deepcopy(original)
                h = self.envelope["handoff"]
                if field in ("version", "binding"):
                    self.envelope[field] = "stale"
                elif field in ("packet_digest", "attempt_lineage_id"):
                    h[field] = "stale"
                elif field in ("action_results", "evidence_ids"):
                    h["executions"][0]["checkpoint_results"][0][field] = []
                elif field == "referrals":
                    h[field] = [dict(requested_role="cms-authoring", reason_code="cms-review",
                                     case_ids=[h["executions"][0]["case_id"]], evidence_ids=["unknown"])]
                elif field == "missing-referrals":
                    del h["referrals"]
                else:
                    h["source"]["model"] = "gpt-6-sol"
                self.assertNotEqual(self.submit()[0], 0)
                self.assertFalse(self.target.exists())
                self.assertFalse(self.receipt.exists())

    def test_stale_packet_or_missing_state_never_produces_a_handoff(self):
        packet = self.root / "packets" / self.key / "packet.json"
        original = packet.read_bytes()
        packet.write_bytes(original + b" ")
        self.assertNotEqual(self.submit()[0], 0)
        packet.write_bytes(original)
        (self.root / "orchestration" / "state.json").unlink()
        self.assertNotEqual(self.submit()[0], 0)
        self.assertFalse(self.target.exists())
        self.assertFalse(self.receipt.exists())

    def test_multi_role_stays_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, _, _, _, path, _ = self.fixture._authority(Path(tmp))
            path.unlink()
            code, _, errors = run_cli("compact-handoff", "--run-dir", str(root),
                                      "--assignment-id", "functional-a")
            self.assertNotEqual(code, 0)
            self.assertIn("single-case functional", str(errors))

    def test_repeated_observations_retain_order_and_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = proof.plan_fixture(mode="off")
            root = proof.qh.initialize_run_layout(Path(tmp), plan["run_id"])["run_dir"]
            plan, rows, _ = drafts._fixture(root, "clean")
            write_json(root / "plan.json", plan)
            filename, full = rows[0]
            (root / "handoffs" / filename).unlink()
            (root / "orchestration" / "handoff-validations" /
             (full["attempt_lineage_id"] + ".specialist.json")).unlink()
            full["referrals"] = []
            draft = copy.deepcopy(full)
            for check in draft["executions"][0]["checkpoint_results"]:
                del check["action_results"]
            args = ("compact-handoff", "--run-dir", str(root), "--assignment-id", self.key)
            code, data, errors = run_cli(*args)
            self.assertEqual(code, 0, errors)
            write_json(self.path, dict(version="compact/v1", binding=data[0]["binding"], handoff=draft))
            code, _, errors = run_cli(*args, "--input", str(self.path))
            self.assertEqual(code, 0, errors)
            result = json.loads((root / "handoffs" / (self.key + ".json")).read_text())
            self.assertEqual(len(result["executions"][0]["checkpoint_results"][1]["action_results"]), 2)
            self.assertEqual(result, full)

    def test_duplicate_key_and_broken_link_are_rejected(self):
        self.path.write_text('{"version":"old",' + json.dumps(self.envelope)[1:])
        self.assertNotEqual(run_cli(*self.args, "--input", str(self.path))[0], 0)
        self.assertFalse(self.target.exists())
        self.target.symlink_to(self.root / "absent")
        self.assertNotEqual(self.submit()[0], 0)
        self.assertTrue(self.target.is_symlink())
        self.assertFalse((self.root / "absent").exists())
