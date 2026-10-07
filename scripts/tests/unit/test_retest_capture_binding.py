#!/usr/bin/env python3
"""Focused regression tests for PR-bound retest capture authority and integrity."""

from __future__ import annotations

import copy
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
import qa_harness_lib.cli as cli_module
from qa_harness_lib.cli import validation as cli_validation_module
from scripts.tests.unit.harness_plan_fixtures import remediation_plan_fixture
from scripts.tests.unit.harness_result_fixtures import capture_index_fixture


PR_HEAD_SHA = "c" * 40
CLUSTER_ID = "checkout-submit-idempotency"
REGRESSION_CASE_ID = "checkout.regression.desktop"
CRITERION_REF = "qaf-v1-" + "a" * 24 + ":prevents-duplicate-order"


class RetestCaptureBindingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = remediation_plan_fixture()
        self.remediation_plan = {
            "run_id": self.plan["run_id"],
            "clusters": [
                {
                    "cluster_id": CLUSTER_ID,
                    "max_fix_attempts": 2,
                    "regression_case_ids": [REGRESSION_CASE_ID],
                    "acceptance_criteria": [{"criterion_ref": CRITERION_REF}],
                }
            ],
        }
        pr_entry = {
            "cluster_id": CLUSTER_ID,
            "attempt": 1,
            "fixer_agent_id": "fixer-checkout",
        }
        self.pr_manifest = {"entries": [pr_entry]}
        self.pr_results = {
            "results": [
                {
                    "cluster_id": CLUSTER_ID,
                    "attempt": 1,
                    "pr_entry_digest": qh.document_digest(pr_entry),
                    "status": "created",
                    "verified": True,
                    "commit_sha": PR_HEAD_SHA,
                }
            ]
        }
        temporary = tempfile.TemporaryDirectory(prefix="qa-retest-binding-")
        self.addCleanup(temporary.cleanup)
        self.run_root = Path(temporary.name)

    @staticmethod
    def _digest_bytes(value: bytes) -> str:
        return f"sha256:{hashlib.sha256(value).hexdigest()}"

    def _build_retest(
        self,
        *,
        target: dict[str, object] | None = None,
        capture_url: str = "https://preview.example.test/checkout",
        git_sha: str = PR_HEAD_SHA,
        case_id: str = REGRESSION_CASE_ID,
        output_directory: str = "artifacts/retest-01",
    ) -> dict:
        target = target or {"kind": "preview", "url": "https://preview.example.test"}
        capture_index = capture_index_fixture(case_id, "retest-bound", phase="retest")
        capture_index["git_sha"] = git_sha
        capture_index["deployment_identity"]["value"] = git_sha
        capture_index["captures"][0]["url"] = capture_url

        output_root = self.run_root / output_directory
        output_root.mkdir(parents=True, exist_ok=True)
        image_bytes = b"\x89PNG\r\n\x1a\nfocused-retest-image"
        image_path = output_root / capture_index["captures"][0]["image_path"]
        image_path.write_bytes(image_bytes)
        image_digest = self._digest_bytes(image_bytes)
        capture_index["captures"][0]["sha256"] = image_digest

        checkpoint = next(
            item
            for item in self.plan["contract"]["capture"]["repro_specs"][0]["steps"]
            if item["kind"] == "checkpoint"
        )
        capture = capture_index["captures"][0]
        sidecar = {
            "schema_version": qh.CAPTURE_SCHEMA_VERSION,
            "kind": "capture-metadata",
            "run_id": capture_index["run_id"],
            "phase": capture_index["phase"],
            "case_id": capture_index["case_id"],
            "browser_profile_id": capture_index["browser_profile_id"],
            "repro_spec_id": capture_index["repro_spec_id"],
            "checkpoint_id": capture["checkpoint_id"],
            "filename": capture["filename"],
            "url": capture["url"],
            "adapter": capture_index["adapter"],
            "playwright_version": capture_index["playwright_version"],
            "browser_engine": capture_index["browser_engine"],
            "browser_version": capture_index["browser_version"],
            "os": capture_index["os"],
            "viewport": capture_index["viewport"],
            "device_scale_factor": capture_index["device_scale_factor"],
            "locale": capture_index["locale"],
            "timezone_id": capture_index["timezone_id"],
            "color_scheme": capture_index["color_scheme"],
            "persona_id": capture_index["persona_id"],
            "captured_at": "2026-09-04T16:00:00Z",
            "git_sha": capture_index["git_sha"],
            "deployment_identity": capture_index["deployment_identity"],
            "locator": capture["locator"],
            "assertion": checkpoint["assertion"],
            "animations_disabled": True,
            "mask_count": len(checkpoint["masks"]),
            "sha256": image_digest,
            "local_integrity_verified": True,
        }
        sidecar_bytes = (json.dumps(sidecar, sort_keys=True) + "\n").encode("utf-8")
        sidecar_path = output_root / capture["sidecar_path"]
        sidecar_path.write_bytes(sidecar_bytes)
        capture["sidecar_digest"] = self._digest_bytes(sidecar_bytes)
        capture_index["content_digest"] = qh.document_digest(
            {key: value for key, value in capture_index.items() if key != "content_digest"}
        )

        evidence_path = f"{output_directory}/{capture['image_path']}"
        sidecar_evidence_path = f"{output_directory}/{capture['sidecar_path']}"
        return {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "retest-handoff",
            "run_id": self.plan["run_id"],
            "remediation_plan_digest": qh.document_digest(self.remediation_plan),
            "pr_entry_digest": qh.document_digest(self.pr_manifest["entries"][0]),
            "pr_result_digest": qh.document_digest(self.pr_results["results"][0]),
            "cluster_id": CLUSTER_ID,
            "source": {
                "agent_id": "independent-retest-a",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["independent-retest"],
            },
            "attempt": 1,
            "attempt_id": "checkout-retest-01",
            "observed_at": "2026-09-04T16:01:00Z",
            "status": "pass",
            "target": target,
            "capture_indexes": [capture_index],
            "evidence": [
                {
                    "evidence_id": "retest-ui",
                    "kind": "screenshot",
                    "path": evidence_path,
                    "redaction_status": "reviewed-safe",
                    "capture": {
                        "capture_index_digest": capture_index["content_digest"],
                        "checkpoint_id": capture["checkpoint_id"],
                        "sha256": image_digest,
                        "sidecar_path": sidecar_evidence_path,
                    },
                }
            ],
            "acceptance_criteria": [
                {
                    "criterion_ref": CRITERION_REF,
                    "status": "pass",
                    "observed": "Rapid activation created one order.",
                    "evidence_ids": ["retest-ui"],
                }
            ],
            "adjacent_regression": [
                {
                    "case_id": REGRESSION_CASE_ID,
                    "status": "pass",
                    "observed": "The adjacent checkout path remained intact.",
                    "evidence_ids": ["retest-ui"],
                }
            ],
            "blockers": [],
        }

    @staticmethod
    def _reseal_capture(retest: dict) -> None:
        capture_index = retest["capture_indexes"][0]
        capture_index["content_digest"] = qh.document_digest(
            {key: value for key, value in capture_index.items() if key != "content_digest"}
        )
        retest["evidence"][0]["capture"]["capture_index_digest"] = capture_index[
            "content_digest"
        ]

    def _validate(self, retest: dict) -> dict:
        return qh.validate_retest_handoff(
            retest,
            self.plan,
            self.remediation_plan,
            self.pr_manifest,
            self.pr_results,
            artifacts_root=self.run_root,
        )

    def test_retest_rejects_resealed_locator_substitution(self) -> None:
        retest = self._build_retest()
        retest["capture_indexes"][0]["captures"][0]["locator"] = {"strategy": "css", "value": "body"}
        self._reseal_capture(retest)
        with self.assertRaises(qh.HarnessError) as caught:
            self._validate(retest)
        self.assertIn("capture locator does not match the plan", caught.exception.message)

    def test_preview_capture_binds_exact_pr_head_origin_and_files(self) -> None:
        self._validate(self._build_retest())

        wrong_sha = self._build_retest(output_directory="artifacts/wrong-sha")
        wrong_sha["capture_indexes"][0]["git_sha"] = self.plan["contract"]["target"]["git_sha"]
        wrong_sha["capture_indexes"][0]["deployment_identity"]["value"] = self.plan["contract"]["target"]["git_sha"]
        self._reseal_capture(wrong_sha)
        with self.assertRaises(qh.HarnessError) as caught:
            self._validate(wrong_sha)
        self.assertIn("tested target commit", caught.exception.message)

        wrong_origin = self._build_retest(output_directory="artifacts/wrong-origin")
        wrong_origin["capture_indexes"][0]["captures"][0]["url"] = (
            "https://staging.example.test/checkout"
        )
        self._reseal_capture(wrong_origin)
        with self.assertRaises(qh.HarnessError) as caught:
            self._validate(wrong_origin)
        self.assertIn("target binding's allowed origins", caught.exception.message)

    def test_initial_capture_cannot_accept_a_retest_override(self) -> None:
        initial = capture_index_fixture("checkout.rapid-submit.desktop", "initial")
        qh.validate_capture_index(initial, "initial:$", plan=self.plan, expected_phase="initial")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index(
                initial,
                "initial:$",
                plan=self.plan,
                expected_phase="initial",
                target_binding=qh.CaptureTargetBinding(
                    phase="retest",
                    git_sha=PR_HEAD_SHA,
                    allowed_origins=frozenset({"https://preview.example.test"}),
                ),
            )
        self.assertIn("derived only from the plan target", caught.exception.message)

    def test_preview_requires_https_and_local_requires_loopback_trusted_command(self) -> None:
        insecure_preview = self._build_retest(
            target={"kind": "preview", "url": "http://preview.example.test"},
            capture_url="http://preview.example.test/checkout",
            output_directory="artifacts/insecure-preview",
        )
        with self.assertRaises(qh.HarnessError) as caught:
            self._validate(insecure_preview)
        self.assertIn("must use HTTPS", caught.exception.message)

        self.plan["contract"]["remediation"]["verification"].update(
            {
                "trusted_start_source": "package.json#scripts.preview",
                "trusted_start_argv": ["pnpm", "run", "preview"],
            }
        )
        local_target = {
            "kind": "local",
            "url": "http://127.0.0.1:4173",
            "command_source": "package.json#scripts.preview",
            "command_argv": ["pnpm", "run", "preview"],
        }
        self._validate(
            self._build_retest(
                target=local_target,
                capture_url="http://127.0.0.1:4173/checkout",
                output_directory="artifacts/local",
            )
        )

        remote_local = copy.deepcopy(local_target)
        remote_local["url"] = "https://remote.example.test"
        retest = self._build_retest(
            target=remote_local,
            capture_url="https://remote.example.test/checkout",
            output_directory="artifacts/remote-local",
        )
        with self.assertRaises(qh.HarnessError) as caught:
            self._validate(retest)
        self.assertIn("loopback origin", caught.exception.message)

    def test_capture_case_must_belong_to_cluster_regression_scope(self) -> None:
        retest = self._build_retest(
            case_id="checkout.rapid-submit.desktop",
            output_directory="artifacts/wrong-case",
        )
        with self.assertRaises(qh.HarnessError) as caught:
            self._validate(retest)
        self.assertIn("cluster regression scope", caught.exception.message)

    def test_nonblocked_retest_requires_and_rechecks_local_artifacts(self) -> None:
        retest = self._build_retest(output_directory="artifacts/rechecked")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_retest_handoff(
                retest,
                self.plan,
                self.remediation_plan,
                self.pr_manifest,
                self.pr_results,
            )
        self.assertIn("artifacts root", caught.exception.message)

        retests_directory = self.run_root / "retests"
        retests_directory.mkdir()
        (retests_directory / "checkout-retest-01.json").write_text(
            json.dumps(retest), encoding="utf-8"
        )
        qh.load_retest_handoffs(
            retests_directory,
            self.plan,
            self.remediation_plan,
            self.pr_manifest,
            self.pr_results,
        )

        image_path = self.run_root / retest["evidence"][0]["path"]
        with image_path.open("ab") as stream:
            stream.write(b"tampered")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.load_retest_handoffs(
                retests_directory,
                self.plan,
                self.remediation_plan,
                self.pr_manifest,
                self.pr_results,
            )
        self.assertIn("SHA-256 does not match", caught.exception.message)

        sidecar_retest = self._build_retest(output_directory="artifacts/sidecar-rechecked")
        sidecar_path = self.run_root / sidecar_retest["evidence"][0]["capture"]["sidecar_path"]
        with sidecar_path.open("ab") as stream:
            stream.write(b"tampered")
        with self.assertRaises(qh.HarnessError) as caught:
            self._validate(sidecar_retest)
        self.assertIn("sidecar SHA-256 does not match", caught.exception.message)

    def test_standalone_cli_forwards_the_retest_artifacts_root(self) -> None:
        artifacts_root = self.run_root / "explicit-artifacts-root"
        argv = [
            "validate",
            "--kind",
            "retest-handoff",
            "--input",
            "retest.json",
            "--plan",
            "plan.json",
            "--ledger",
            "ledger.json",
            "--handoffs-dir",
            "handoffs",
            "--manifest",
            "manifest.json",
            "--ticket-results",
            "ticket-results.json",
            "--remediation-plan",
            "remediation-plan.json",
            "--fix-handoffs-dir",
            "fixes",
            "--commit-results",
            "commit-results.json",
            "--pr-manifest",
            "pr-manifest.json",
            "--pr-results",
            "pr-results.json",
            "--artifacts-root",
            str(artifacts_root),
        ]
        with (
            mock.patch.object(cli_validation_module, "read_json", return_value={}),
            mock.patch.object(cli_validation_module, "validate_plan", return_value=self.plan),
            mock.patch.object(
                cli_validation_module,
                "load_remediation_authority",
                return_value=({}, None, {}, {}, self.remediation_plan),
            ),
            mock.patch.object(cli_validation_module, "load_fix_handoffs", return_value=[]),
            mock.patch.object(cli_validation_module, "validate_commit_results", return_value={}),
            mock.patch.object(cli_validation_module, "validate_pr_manifest", return_value=self.pr_manifest),
            mock.patch.object(cli_validation_module, "validate_pr_results", return_value=self.pr_results),
            mock.patch.object(cli_validation_module, "validate_retest_handoff", return_value={}) as validator,
            mock.patch.object(cli_module, "print_json"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(qh.EXIT_OK, cli_module.main(argv))
        self.assertEqual(artifacts_root, validator.call_args.kwargs["artifacts_root"])

    def test_retest_template_uses_the_validator_role(self) -> None:
        template = qh.build_template("retest-handoff", self.plan["run_id"])
        self.assertEqual(["independent-retest"], template["source"]["roles"])


if __name__ == "__main__":
    unittest.main()
