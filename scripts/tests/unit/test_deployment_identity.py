"""Protect attribution through native validation and the historical read boundary."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import qa_harness as qh
from qa_harness_lib.deployment import validate_deployment_identity
from qa_harness_lib.planning.compiler import compile_plan_assignments
from scripts.tests.unit.deployment_fixtures import deployment_identity
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_result_fixtures import capture_index_fixture

ROOT = Path(__file__).resolve().parents[3]


class DeploymentIdentityTests(unittest.TestCase):
    def test_plan_and_capture_retain_git_build_and_unverified_attribution(self):
        git = deployment_identity()
        build = {**git, "identifier_type": "build-id", "value": "preview-123"}
        unknown = deployment_identity(sha=None)
        for identity, sha in ((git, git["value"]), (build, None), (unknown, None)):
            with self.subTest(status=identity["status"], identifier=identity.get("identifier_type")):
                plan = plan_fixture()
                plan["contract"]["target"].update(deployment_identity=identity, git_sha=sha)
                refresh_plan_intake(plan)
                plan.pop("agent_assignments")
                validated = compile_plan_assignments(plan)
                plan = validated
                self.assertEqual(identity, validated["contract"]["intake"]["discovery_boundary"]["target"]["deployment_identity"])
                capture = capture_index_fixture(plan["coverage"][0]["case_id"], "deployment")
                capture.update(deployment_identity=copy.deepcopy(identity), git_sha=sha)
                capture = qh.seal_artifact(capture)
                qh.validate_capture_index(capture, "capture:$", plan=plan)
                capture["deployment_identity"]["observed_at"] = "2026-09-05T14:00:00Z"
                with self.assertRaises(qh.HarnessError):
                    qh.validate_capture_index(qh.seal_artifact(capture), "capture:$", plan=plan)

    def test_missing_fabricated_and_conflicting_attribution_is_refused(self):
        unknown = deployment_identity(sha=None)
        invalid = {
            "unknown identifier": {**unknown, "value": "a" * 40},
            "unknown type": {**unknown, "identifier_type": "git-sha"},
            "placeholder commit": {**deployment_identity(), "value": "0" * 40},
            "short commit": {**deployment_identity(), "value": "abcdef"},
            "no timezone": {**unknown, "observed_at": "2026-10-07T12:00:00"},
            "missing seconds": {**unknown, "observed_at": "2026-10-07T12:00Z"},
            "invalid date": {**unknown, "observed_at": "2026-02-31T12:00:00Z"},
            "unbounded build": {**deployment_identity(), "identifier_type": "build-id", "value": "x" * 257},
            "wrong target": {**unknown, "url": "https://other.example.test"},
        }
        for label, identity in invalid.items():
            with self.subTest(label=label), self.assertRaises(qh.HarnessError):
                validate_deployment_identity(identity, "identity:$", url=unknown["url"])
        plan = plan_fixture()
        plan["contract"]["target"]["deployment_identity"] = unknown
        refresh_plan_intake(plan)
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(plan)
        plan = plan_fixture()
        plan["contract"]["intake"]["discovery_boundary"]["target"]["deployment_identity"]["value"] = "b" * 40
        plan["contract"]["intake"] = qh.seal_artifact(plan["contract"]["intake"])
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(plan)

    def test_historical_plan_reads_stay_strict_and_cannot_execute_or_write(self):
        # Synthetic v16 fixture; existing historical artifacts are never rewritten.
        plan = plan_fixture()
        plan["schema_version"] = "browser-qa/v16"
        plan["contract"]["target"].pop("deployment_identity")
        intake = plan["contract"]["intake"]
        intake["schema_version"] = "browser-qa/v16"
        intake["discovery_boundary"]["target"].pop("deployment_identity")
        plan["contract"]["intake"] = qh.seal_artifact(intake)
        env = {**os.environ, "QA_HARNESS_READ_SCHEMA": "browser-qa/v16"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(plan))
            command = [sys.executable, "-B", str(ROOT / "scripts/qa_harness.py")]
            valid = subprocess.run([*command, "validate", "--kind", "plan", "--input", str(path)], env=env, capture_output=True, text=True)
            self.assertEqual(0, valid.returncode, valid.stderr)
            current = subprocess.run([*command, "validate", "--kind", "plan", "--input", str(path)], env={k: v for k, v in env.items() if k != "QA_HARNESS_READ_SCHEMA"}, capture_output=True, text=True)
            self.assertNotEqual(0, current.returncode)
            execute = subprocess.run([*command, "init-run", "--workspace-root", directory, "--run-id", "legacy-attempt", "--as-of", "2026-10-07T12:00:00Z"], env=env, capture_output=True, text=True)
            self.assertNotEqual(0, execute.returncode)
            self.assertIn("read-only", execute.stderr)
            self.assertFalse((Path(directory) / ".qa").exists())
            write = subprocess.run([sys.executable, "-B", "-c", "from qa_harness_lib.core import atomic_write_json; from pathlib import Path; atomic_write_json(Path(" + repr(str(Path(directory) / "forbidden.json")) + "), {})"], env={**env, "PYTHONPATH": str(ROOT / "scripts")}, capture_output=True, text=True)
            self.assertNotEqual(0, write.returncode)
            self.assertFalse((Path(directory) / "forbidden.json").exists())
            plan["contract"]["target"]["git_sha"] = None
            path.write_text(json.dumps(plan))
            invalid = subprocess.run([*command, "validate", "--kind", "plan", "--input", str(path)], env=env, capture_output=True, text=True)
            self.assertNotEqual(0, invalid.returncode)
            self.assertIn("git_sha", invalid.stderr)


if __name__ == "__main__":
    unittest.main()
