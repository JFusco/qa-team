"""Current policy, provenance boundaries, and bounded retry behavior."""
from __future__ import annotations

import copy
import unittest

from scripts.qa_harness_lib.core import HarnessError
from scripts.qa_harness_lib.planning.model_policy import (
    build_model_policy, build_model_retry, model_for_role, validate_model_runtime,
)


def retry_input():
    return {
        "assignment_id": "functional-a", "original_executor_id": "worker-a",
        "executor_id": "worker-b", "role": "functional",
        "reason": "insufficient-results", "evidence": ["Required evidence is incomplete."],
        "prior_retries": [], "original_attempt_stopped": True,
        "authorization": {"source": "lead-policy", "assignment_id": "functional-a", "policy_revision": "revision-1", "budget_available": True},
        "original_runtime": {"requested": model_for_role("functional"), "observed": None, "evidence_source": "unreported"},
        "consumed_usage": {"input_tokens": 30, "output_tokens": 10, "elapsed_ms": 2000},
    }


class ModelPolicyTests(unittest.TestCase):
    def test_role_defaults_and_policy_version(self):
        policy = build_model_policy()
        self.assertEqual("qa-model-policy/v1", policy["schema_version"])
        for role in ("lead", "fixer", "regression-author"):
            self.assertEqual({"model": "gpt-6-sol", "reasoning_effort": "medium"}, model_for_role(role))
        for role in ("mapper", "functional", "regression", "ux-accessibility", "retest"):
            self.assertEqual({"model": "gpt-6-luna", "reasoning_effort": "high"}, model_for_role(role))

    def test_retry_retains_evidence_usage_and_identity(self):
        source = retry_input()
        before = copy.deepcopy(source)
        receipt = build_model_retry(source)
        self.assertEqual(before, source)
        self.assertEqual(2, receipt["attempt"])
        self.assertEqual("gpt-6-sol", receipt["requested"]["model"])
        self.assertEqual(source["consumed_usage"], receipt["consumed_usage"])
        self.assertIn("content_digest", receipt)
        source["prior_retries"] = [receipt]
        with self.assertRaises(HarnessError):
            build_model_retry(source)

    def test_retry_rejects_infrastructure_errors_missing_budget_and_live_original(self):
        for field, value in (("reason", "browser-timeout"), ("reason", "authentication"), ("original_attempt_stopped", False), ("executor_id", "worker-a")):
            source = retry_input()
            source[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(HarnessError):
                build_model_retry(source)
        for field, value in (("budget_available", False), ("assignment_id", "another-assignment")):
            source = retry_input()
            source["authorization"][field] = value
            with self.assertRaises(HarnessError):
                build_model_retry(source)

    def test_observation_does_not_default_to_requested_model(self):
        source = retry_input()["original_runtime"]
        self.assertIsNone(validate_model_runtime(source)["observed"])
        source["observed"] = model_for_role("functional")
        with self.assertRaises(HarnessError):
            validate_model_runtime(source)
        source["evidence_source"] = "declared"
        self.assertEqual("declared", validate_model_runtime(source)["evidence_source"])

    def test_managed_routes_through_cli(self):
        import tempfile
        from pathlib import Path
        from scripts.tests.unit.test_memory_cli import run_cli, write_json
        from scripts.tests.unit.harness_plan_fixtures import plan_fixture
        from scripts.tests.unit.harness_result_fixtures import handoff_fixture
        from scripts.qa_harness_lib.execution.handoff_receipts import build_handoff_validation_receipt
        specialists = {"functional", "regression", "ux-accessibility", "cms-authoring"}
        policy = build_model_policy()["escalation"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for role in [*sorted(specialists), "mapper", "lead", "fixer", "retest", "regression-author"]:
                for reason in ("model-unavailable", "model-not-supported", "insufficient-results"):
                    managed = role == "mapper" or (role in specialists and reason == "insufficient-results")
                    expected = "model-retry" if managed else "model-capability-escalate" if role in specialists else None
                    self.assertEqual(expected, policy["routes"][role].get(reason))
                    data = dict(retry_input(), role=role, reason=reason)
                    data["consumed_usage"]["output_tokens"] = None
                    path = write_json(root / "request.json", data)
                    output = root / f"{role}-{reason}.json"
                    code, _, errors = run_cli("model-retry", "--input", str(path), "--out", str(output))
                    self.assertEqual(managed, code == 0, (role, reason, errors))
                    self.assertEqual(managed, output.exists())
        data = retry_input()
        data["authorization"]["source"] = "missing"
        with self.assertRaises(HarnessError):
            build_model_retry(data)
        handoff = handoff_fixture()
        handoff["source"].update(build_model_retry(retry_input())["requested"])
        with self.assertRaises(HarnessError):
            build_handoff_validation_receipt(plan_fixture(mode="off"), handoff)

    def test_specialist_request_is_bound_even_without_observation(self):
        from scripts.tests.unit.harness_plan_fixtures import plan_fixture
        from scripts.tests.unit.harness_result_fixtures import handoff_fixture
        from scripts.qa_harness_lib.execution.handoff_receipts import build_handoff_validation_receipt
        plan, handoff = plan_fixture(mode="off"), handoff_fixture()
        for label in ("unreported", "declared", "runtime"):
            observed = None if label == "unreported" else model_for_role("functional")
            runtime = {"requested": model_for_role("functional"), "observed": observed, "evidence_source": label}
            handoff["source"]["runtime"] = runtime
            build_handoff_validation_receipt(plan, handoff)
            runtime["requested"] = model_for_role("lead")
            with self.assertRaises(HarnessError):
                build_handoff_validation_receipt(plan, handoff)

    def test_retest_retry_still_requires_independent_executor(self):
        source = retry_input()
        source["role"] = "retest"
        source["executor_id"] = source["original_executor_id"]
        with self.assertRaises(HarnessError):
            build_model_retry(source)
