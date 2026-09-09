#!/usr/bin/env python3
"""Focused tests for immutable, attempt-keyed remediation retries."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.cli import authority as cli_authority_module
from scripts.tests.unit.harness_plan_fixtures import remediation_plan_fixture


CLUSTER_ID = "checkout-submit-idempotency"
CRITERION_REF = "qaf-v1-" + "a" * 24 + ":one-order"
CASE_ID = "checkout.regression.desktop"


class RemediationRetryLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = remediation_plan_fixture()
        self.plan["contract"]["capture"]["screenshots"] = "not-required"
        self.cluster = {
            "cluster_id": CLUSTER_ID,
            "title": "Prevent duplicate order submission",
            "finding_keys": ["qaf-v1-" + "a" * 24],
            "tracking_keys": ["qa-v1-" + "b" * 24],
            "tickets": [{
                "tracking_key": "qa-v1-" + "b" * 24,
                "status": "created",
                "external_id": "23",
                "url": "https://github.com/Example/Web-App/issues/23",
            }],
            "acceptance_criteria": [{"criterion_ref": CRITERION_REF}],
            "evidence": [],
            "root_cause_evidence": [],
            "regression_case_ids": [CASE_ID],
            "branch": "codex/qa-fix-checkout-submit-idempotency",
            "base_sha": "a" * 40,
            "max_fix_attempts": 2,
        }
        self.remediation = {
            "run_id": self.plan["run_id"],
            "clusters": [self.cluster],
            "decisions": [],
        }

    def fix(self, attempt: int, status: str = "fixed") -> dict:
        fixed = status == "fixed"
        return {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "fix-handoff",
            "run_id": self.plan["run_id"],
            "remediation_plan_digest": qh.document_digest(self.remediation),
            "cluster_id": CLUSTER_ID,
            "source": {
                "agent_id": "fixer-checkout",
                "model": "gpt-5.6-terra",
                "reasoning_effort": "medium",
                "roles": ["fixer"],
            },
            "attempt": attempt,
            "status": status,
            "base_sha": "a" * 40,
            "worktree": f"/tmp/qa-fix-checkout-{attempt}",
            "root_cause": "The submit action did not lock after the accepted request.",
            "changed_files": ["src/checkout/submit.ts"] if fixed else [],
            "commit": {
                "message": (
                    f"fix(checkout): prevent duplicate submission attempt {attempt}\n\n"
                    "Lock the action after the accepted request.\n\n"
                    "Refs: #23\n"
                    f"QA-Run: {self.plan['run_id']}\n"
                    "Tests: pnpm test passed"
                ),
                "policy_source": "conventional-commits",
                "validator_argv": [],
                "validation_status": "passed",
                "evidence": "The commit policy passed.",
            },
            "tests": [{
                "command_argv": ["pnpm", "test"],
                "status": "passed",
                "evidence": "The repository tests passed.",
            }] if fixed else [],
            "patch_digest": "sha256:" + ("b" if attempt == 1 else "d") * 64 if fixed else None,
            "blockers": [] if fixed else ["repository tests failed"],
        }

    @staticmethod
    def named(*fixes: dict) -> list[tuple[str, dict]]:
        return [(f"fix-{item['attempt']:02d}.json", item) for item in fixes]

    def commits(self, fixes: list[tuple[str, dict]]) -> dict:
        records = []
        prior_commit = "a" * 40
        for _, handoff in fixes:
            if handoff["status"] != "fixed":
                continue
            attempt = handoff["attempt"]
            records.append({
                "cluster_id": CLUSTER_ID,
                "attempt": attempt,
                "fix_handoff_digest": qh.document_digest(handoff),
                "commit_sha": ("c" if attempt == 1 else "e") * 40,
                "parent_sha": prior_commit,
                "message_digest": qh.document_digest(handoff["commit"]["message"]),
                "patch_digest": handoff["patch_digest"],
                "verification_evidence": "Lead verified the commit and parent SHA.",
            })
            prior_commit = records[-1]["commit_sha"]
        return {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "commit-results",
            "run_id": self.plan["run_id"],
            "remediation_plan_digest": qh.document_digest(self.remediation),
            "fix_handoffs_digest": qh.document_digest([item for _, item in sorted(fixes)]),
            "results": records,
        }

    def pr_record(self, manifest: dict, attempt: int, status: str) -> dict:
        entry = next(item for item in manifest["entries"] if item["attempt"] == attempt)
        return {
            "cluster_id": CLUSTER_ID,
            "attempt": attempt,
            "status": status,
            "verified": status in {"created", "updated"},
            "provider": "github",
            "url": "https://github.com/Example/Web-App/pull/24",
            "external_id": "24",
            "base_sha": "a" * 40,
            "head_branch": self.cluster["branch"],
            "commit_sha": entry["commit_sha"],
            "draft": True,
            "title_digest": qh.document_digest(entry["title"]),
            "body_digest": qh.document_digest(entry["body"]),
            "commit_message_digest": entry["commit_message_digest"],
            "patch_digest": entry["patch_digest"],
            "commit_verification_evidence": "Provider read-back matched the commit.",
        }

    def retest(self, manifest: dict, results: dict, attempt: int, status: str) -> dict:
        entry = next(item for item in manifest["entries"] if item["attempt"] == attempt)
        result = next(item for item in results["results"] if item["attempt"] == attempt)
        return {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "retest-handoff",
            "run_id": self.plan["run_id"],
            "remediation_plan_digest": qh.document_digest(self.remediation),
            "pr_entry_digest": qh.document_digest(entry),
            "pr_result_digest": qh.document_digest(result),
            "cluster_id": CLUSTER_ID,
            "source": {
                "agent_id": "independent-retest-a",
                "model": "gpt-5.6-luna",
                "reasoning_effort": "low",
                "roles": ["independent-retest"],
            },
            "attempt": attempt,
            "attempt_id": f"checkout-retest-{attempt:02d}",
            "observed_at": f"2026-09-04T16:0{attempt}:00Z",
            "status": status,
            "target": {"kind": "preview", "url": "https://preview.example.test"},
            "capture_indexes": [],
            "evidence": [{
                "evidence_id": f"retest-{attempt}-text",
                "kind": "text",
                "summary": "Independent browser observations were recorded.",
                "redaction_status": "reviewed-safe",
            }],
            "acceptance_criteria": [{
                "criterion_ref": CRITERION_REF,
                "status": status,
                "observed": "The synthetic order count was observed.",
                "evidence_ids": [f"retest-{attempt}-text"],
            }],
            "adjacent_regression": [{
                "case_id": CASE_ID,
                "status": status,
                "observed": "The adjacent checkout path was observed.",
                "evidence_ids": [f"retest-{attempt}-text"],
            }],
            "blockers": ["target unavailable"] if status == "blocked" else [],
        }

    def test_failed_fix_can_retry_and_first_fixed_attempt_creates_pr(self) -> None:
        fixes = self.named(self.fix(1, "failed"), self.fix(2))
        commits = self.commits(fixes)
        self.assertEqual("a" * 40, commits["results"][0]["parent_sha"])
        qh.validate_commit_results(commits, self.plan, self.remediation, fixes)
        manifest = qh.build_pr_manifest(self.plan, self.remediation, fixes, commits)
        self.assertEqual([(2, "create-draft")], [(item["attempt"], item["operation"]) for item in manifest["entries"]])

        results, _ = qh.record_pr_result(
            manifest, None, self.pr_record(manifest, 2, "created"), self.plan
        )
        retest = self.retest(manifest, results, 2, "pass")
        qh.validate_retest_handoff(retest, self.plan, self.remediation, manifest, results)
        qh.validate_retry_lifecycle(self.remediation, fixes, [retest])

    def test_failed_retest_appends_update_without_invalidating_attempt_one(self) -> None:
        fix_one = self.fix(1)
        fixes_one = self.named(fix_one)
        commits_one = self.commits(fixes_one)
        manifest_one = qh.build_pr_manifest(self.plan, self.remediation, fixes_one, commits_one)
        results_one, _ = qh.record_pr_result(
            manifest_one, None, self.pr_record(manifest_one, 1, "created"), self.plan
        )
        retest_one = self.retest(manifest_one, results_one, 1, "fail")
        qh.validate_retest_handoff(retest_one, self.plan, self.remediation, manifest_one, results_one)

        fixes_two = self.named(fix_one, self.fix(2))
        commits_two = self.commits(fixes_two)
        self.assertEqual("c" * 40, commits_two["results"][1]["parent_sha"])
        manifest_two = qh.build_pr_manifest(
            self.plan,
            self.remediation,
            fixes_two,
            commits_two,
            retest_handoffs=[retest_one],
            pr_results=results_one,
        )
        self.assertEqual("update-draft", manifest_two["entries"][1]["operation"])
        self.assertEqual(
            qh.document_digest(manifest_one["entries"][0]),
            qh.document_digest(manifest_two["entries"][0]),
        )
        qh.validate_retest_handoff(retest_one, self.plan, self.remediation, manifest_two, results_one)

        results_two, operation = qh.record_pr_result(
            manifest_two, results_one, self.pr_record(manifest_two, 2, "updated"), self.plan
        )
        self.assertEqual("created", operation)
        self.assertEqual(["created", "updated"], [item["status"] for item in results_two["results"]])
        retest_two = self.retest(manifest_two, results_two, 2, "pass")
        qh.validate_retest_handoff(retest_two, self.plan, self.remediation, manifest_two, results_two)
        qh.validate_retry_lifecycle(self.remediation, fixes_two, [retest_one, retest_two])

    def test_retry_requires_prior_fix_or_retest_failure(self) -> None:
        fix_one, fix_two = self.fix(1), self.fix(2)
        fixes = self.named(fix_one, fix_two)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_commit_results(self.commits(fixes), self.plan, self.remediation, fixes)
        self.assertIn("prior fix or same-attempt independent retest", caught.exception.message)

        first_fixes = self.named(fix_one)
        first_commits = self.commits(first_fixes)
        manifest = qh.build_pr_manifest(self.plan, self.remediation, first_fixes, first_commits)
        results, _ = qh.record_pr_result(
            manifest, None, self.pr_record(manifest, 1, "created"), self.plan
        )
        passing = self.retest(manifest, results, 1, "pass")
        with self.assertRaises(qh.HarnessError):
            qh.validate_retry_lifecycle(self.remediation, fixes, [passing])
        with self.assertRaises(qh.HarnessError) as gap:
            qh.latest_fix_handoffs(self.named(fix_two))
        self.assertEqual("FIX_ATTEMPT_SEQUENCE_INVALID", gap.exception.error_code)

    def test_commit_result_keys_are_validated_before_indexing(self) -> None:
        fixes = self.named(self.fix(1))
        commits = self.commits(fixes)
        commits["results"][0]["attempt"] = []
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_commit_results(commits, self.plan, self.remediation, fixes)
        self.assertEqual(qh.EXIT_VALIDATION, caught.exception.exit_code)
        self.assertIn("integer", caught.exception.message)

    def test_cli_reuses_retest_directory_parent_as_default_artifacts_root(self) -> None:
        args = qh.build_parser().parse_args([
            "finalize", "--plan", "plan.json", "--ledger", "ledger.json",
            "--handoffs-dir", "handoffs", "--manifest", "manifest.json",
            "--retest-handoffs-dir", "/tmp/qa-run/retests", "--out", "report.json",
        ])
        self.assertEqual(
            Path("/tmp/qa-run"), cli_authority_module._effective_retest_artifacts_root(args)
        )
        args.artifacts_root = Path("/tmp/explicit-artifacts")
        self.assertEqual(
            args.artifacts_root, cli_authority_module._effective_retest_artifacts_root(args)
        )

    def test_update_status_and_provider_identity_are_attempt_specific(self) -> None:
        fix_one = self.fix(1)
        fixes_one = self.named(fix_one)
        manifest_one = qh.build_pr_manifest(
            self.plan, self.remediation, fixes_one, self.commits(fixes_one)
        )
        wrong_create = self.pr_record(manifest_one, 1, "updated")
        wrong_create["verified"] = False
        with self.assertRaises(qh.HarnessError):
            qh.record_pr_result(manifest_one, None, wrong_create, self.plan)

        results_one, _ = qh.record_pr_result(
            manifest_one, None, self.pr_record(manifest_one, 1, "created"), self.plan
        )
        failed_retest = self.retest(manifest_one, results_one, 1, "fail")
        fixes_two = self.named(fix_one, self.fix(2))
        manifest_two = qh.build_pr_manifest(
            self.plan,
            self.remediation,
            fixes_two,
            self.commits(fixes_two),
            retest_handoffs=[failed_retest],
            pr_results=results_one,
        )
        wrong_update = self.pr_record(manifest_two, 2, "created")
        wrong_update["verified"] = False
        with self.assertRaises(qh.HarnessError):
            qh.record_pr_result(manifest_two, results_one, wrong_update, self.plan)
        changed_identity = self.pr_record(manifest_two, 2, "updated")
        changed_identity["url"] = "https://github.com/Example/Web-App/pull/25"
        changed_identity["external_id"] = "25"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_pr_result(manifest_two, results_one, changed_identity, self.plan)
        self.assertIn("reuse the verified draft PR identity", caught.exception.message)

    def test_templates_and_cli_expose_attempt_keyed_contract(self) -> None:
        commit = qh.build_template("commit-results", self.plan["run_id"])["results"][0]
        retest = qh.build_template("retest-handoff", self.plan["run_id"])
        pr_results = qh.build_template("pr-results", self.plan["run_id"])
        self.assertEqual(1, commit["attempt"])
        self.assertIn("fix_handoff_digest", commit)
        self.assertIn("pr_entry_digest", retest)
        self.assertIn("pr_result_digest", retest)
        self.assertNotIn("pr_manifest_digest", retest)
        self.assertIn("remediation_plan_digest", pr_results)

        args = qh.build_parser().parse_args([
            "record-pr", "--plan", "plan.json", "--ledger", "ledger.json",
            "--handoffs-dir", "handoffs", "--manifest", "manifest.json",
            "--ticket-results", "tickets.json", "--remediation-plan", "remediation.json",
            "--fix-handoffs-dir", "fixes", "--commit-results", "commits.json",
            "--pr-manifest", "prs.json", "--results", "pr-results.json",
            "--cluster-id", CLUSTER_ID, "--attempt", "2", "--status", "updated",
        ])
        self.assertEqual((2, "updated"), (args.attempt, args.status))

    def test_item_digest_rejects_cross_attempt_or_mutated_pr_binding(self) -> None:
        fixes = self.named(self.fix(1))
        manifest = qh.build_pr_manifest(self.plan, self.remediation, fixes, self.commits(fixes))
        results, _ = qh.record_pr_result(
            manifest, None, self.pr_record(manifest, 1, "created"), self.plan
        )
        retest = self.retest(manifest, results, 1, "pass")
        tampered = copy.deepcopy(results)
        tampered["results"][0]["commit_verification_evidence"] = "Different read-back."
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_retest_handoff(retest, self.plan, self.remediation, manifest, tampered)
        self.assertIn("immutable same-attempt PR entry/result", caught.exception.message)


if __name__ == "__main__":
    unittest.main()
