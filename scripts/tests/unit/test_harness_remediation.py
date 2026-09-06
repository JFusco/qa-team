#!/usr/bin/env python3
"""Focused deterministic QA harness contract tests."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import (
    cms_plan_fixture,
    cms_publish_trace_fixture,
    plan_fixture,
    refresh_plan_intake,
    remediation_plan_fixture,
)
from scripts.tests.unit.harness_result_fixtures import (
    IDENTITY,
    attachment_results,
    capture_index_fixture,
    existing_screenshot_evidence,
    handoff_fixture,
    materialize_capture_index_files,
    merge_run_fixture,
    provider_field_validation_fixture,
    scan_fixture,
    supporting_handoffs,
    triage_fixture,
)


class HarnessRemediationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = plan_fixture()
        qh.validate_plan(self.plan)
        self.handoff = handoff_fixture()
        qh.validate_handoff(self.handoff, self.plan)
        self.triage = triage_fixture()
        qh.validate_triage(self.triage, self.plan)
        self.supporting = supporting_handoffs()
        for _, handoff in self.supporting:
            qh.validate_handoff(handoff, self.plan)

    def merge(self, handoffs: list[tuple[str, dict]] | None = None) -> dict:
        return merge_run_fixture(
            self.plan,
            handoffs or [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )

    def test_full_loop_maps_ticket_fix_pr_and_independent_retest(self) -> None:
        plan = remediation_plan_fixture()
        qh.validate_plan(plan)
        triage = triage_fixture()
        triage["decisions"][0].update(
            {
                "root_cause_cluster": "checkout-submit-idempotency",
                "root_cause_rationale": "The duplicate successful POST proves one submit idempotency failure.",
                "root_cause_evidence_ids": ["ev-a-network"],
            }
        )
        ledger = merge_run_fixture(plan, [("functional.json", self.handoff), *self.supporting], triage)
        scan = scan_fixture(plan)
        ticket_manifest = qh.build_manifest(plan, ledger, scan)
        ticket_entry = ticket_manifest["entries"][0]
        action_review = qh.build_developer_action_review(
            plan, ledger, ticket_manifest, scan
        )
        action_selection = qh.parse_action_selection(
            action_review,
            f"QA ACTION {action_review['review_id']}: FIX Q1",
        )
        ticket_actions = qh.ticket_action_digests_by_tracking(
            plan, ledger, ticket_manifest, action_review, action_selection, scan
        )
        ticket_results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": plan["run_id"],
            "manifest_digest": qh.document_digest(ticket_manifest),
            "results": [
                {
                    "tracking_key": ticket_entry["tracking_key"],
                    "ticket_action_digest": ticket_actions[ticket_entry["tracking_key"]],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/23",
                    "external_id": "23",
                    "attachments": attachment_results(ticket_entry, "23"),
                }
            ],
        }
        remediation = qh.build_remediation_plan(
            plan,
            ledger,
            ticket_manifest,
            ticket_results,
            scan,
            action_review=action_review,
            action_selection=action_selection,
        )
        qh.validate_remediation_plan(
            remediation,
            plan,
            ledger,
            ticket_manifest,
            ticket_results,
            scan,
            action_review=action_review,
            action_selection=action_selection,
        )
        self.assertEqual(1, len(remediation["clusters"]))
        self.assertEqual([], remediation["decisions"])
        cluster = remediation["clusters"][0]
        fix_handoff = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "fix-handoff",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "cluster_id": cluster["cluster_id"],
            "source": {
                "agent_id": "fixer-checkout",
                "model": "gpt-5.6-terra",
                "reasoning_effort": "medium",
                "roles": ["fixer"],
            },
            "attempt": 1,
            "status": "fixed",
            "base_sha": "a" * 40,
            "worktree": "/tmp/qa-fix-checkout-submit-idempotency",
            "root_cause": "The submit action did not lock after the first accepted request.",
            "changed_files": ["src/checkout/submit.ts"],
            "commit": {
                "message": (
                    "fix(checkout): prevent duplicate order submission\n\n"
                    "Lock the action after the first accepted request.\n\n"
                    "Refs: #23\n"
                    f"QA-Run: {plan['run_id']}\n"
                    "Tests: pnpm test passed"
                ),
                "policy_source": "conventional-commits",
                "validator_argv": [],
                "validation_status": "passed",
                "evidence": "Fallback policy and required trailers passed.",
            },
            "tests": [
                {
                    "command_argv": ["pnpm", "test"],
                    "status": "passed",
                    "evidence": "Repository test suite passed.",
                }
            ],
            "patch_digest": "sha256:" + "b" * 64,
            "blockers": [],
        }
        qh.validate_fix_handoff(fix_handoff, plan, remediation)
        fix_handoffs = [("checkout-submit-idempotency.json", fix_handoff)]
        commit_results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "commit-results",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "fix_handoffs_digest": qh.document_digest([fix_handoff]),
            "results": [
                {
                    "cluster_id": cluster["cluster_id"],
                    "attempt": 1,
                    "fix_handoff_digest": qh.document_digest(fix_handoff),
                    "commit_sha": "c" * 40,
                    "parent_sha": "a" * 40,
                    "message_digest": qh.document_digest(fix_handoff["commit"]["message"]),
                    "patch_digest": fix_handoff["patch_digest"],
                    "verification_evidence": "Lead read the commit and parent from Git.",
                }
            ],
        }
        qh.validate_commit_results(commit_results, plan, remediation, fix_handoffs)
        pr_manifest = qh.build_pr_manifest(
            plan, remediation, fix_handoffs, commit_results
        )
        qh.validate_pr_manifest(
            pr_manifest,
            plan,
            remediation,
            fix_handoffs,
            commit_results,
        )
        pr_entry = pr_manifest["entries"][0]
        pr_results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "pr-results",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "results": [
                {
                    "cluster_id": cluster["cluster_id"],
                    "attempt": 1,
                    "pr_entry_digest": qh.document_digest(pr_entry),
                    "status": "created",
                    "verified": True,
                    "provider": "github",
                    "url": "https://github.com/example/web-app/pull/24",
                    "external_id": "24",
                    "base_sha": "a" * 40,
                    "head_branch": cluster["branch"],
                    "commit_sha": "c" * 40,
                    "draft": True,
                    "title_digest": qh.document_digest(pr_entry["title"]),
                    "body_digest": qh.document_digest(pr_entry["body"]),
                    "commit_message_digest": pr_entry["commit_message_digest"],
                    "patch_digest": pr_entry["patch_digest"],
                    "commit_verification_evidence": "GitHub returned the expected head commit.",
                }
            ],
        }
        qh.validate_pr_results(pr_results, plan, pr_manifest)
        temporary = tempfile.TemporaryDirectory(prefix="qa-full-loop-retest-")
        self.addCleanup(temporary.cleanup)
        retest_artifacts_root = Path(temporary.name)
        retest_capture = capture_index_fixture(
            "checkout.regression.desktop", "retest", phase="retest"
        )
        retest_capture["git_sha"] = "c" * 40
        retest_capture["captures"][0]["url"] = (
            "https://preview.example.test/checkout"
        )
        materialize_capture_index_files(
            retest_capture,
            plan,
            retest_artifacts_root,
            "artifacts/retest",
        )
        criterion_ref = cluster["acceptance_criteria"][0]["criterion_ref"]
        retest = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "retest-handoff",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "pr_entry_digest": qh.document_digest(pr_entry),
            "pr_result_digest": qh.document_digest(pr_results["results"][0]),
            "cluster_id": cluster["cluster_id"],
            "source": {
                "agent_id": "regression-retest",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["independent-retest"],
            },
            "attempt": 1,
            "attempt_id": "checkout-submit-retest-01",
            "observed_at": "2026-09-03T20:00:00Z",
            "status": "pass",
            "target": {"kind": "preview", "url": "https://preview.example.test"},
            "capture_indexes": [retest_capture],
            "evidence": [
                {
                    "evidence_id": "retest-ui",
                    "kind": "screenshot",
                    "path": "artifacts/retest/02-observed-bug.png",
                    "redaction_status": "reviewed-safe",
                    "capture": {
                        "capture_index_digest": retest_capture["content_digest"],
                        "checkpoint_id": "observed-bug",
                        "sha256": retest_capture["captures"][0]["sha256"],
                        "sidecar_path": "artifacts/retest/02-observed-bug.png.json",
                    },
                }
            ],
            "acceptance_criteria": [
                {
                    "criterion_ref": criterion_ref,
                    "status": "pass",
                    "observed": "Rapid activation created one order.",
                    "evidence_ids": ["retest-ui"],
                }
            ],
            "adjacent_regression": [
                {
                    "case_id": "checkout.regression.desktop",
                    "status": "pass",
                    "observed": "The adjacent checkout path remained intact.",
                    "evidence_ids": ["retest-ui"],
                }
            ],
            "blockers": [],
        }
        qh.validate_retest_handoff(
            retest,
            plan,
            remediation,
            pr_manifest,
            pr_results,
            artifacts_root=retest_artifacts_root,
        )
        self_retest = copy.deepcopy(retest)
        self_retest["source"]["agent_id"] = "fixer-checkout"
        with self.assertRaises(qh.HarnessError):
            qh.validate_retest_handoff(
                self_retest,
                plan,
                remediation,
                pr_manifest,
                pr_results,
                artifacts_root=retest_artifacts_root,
            )
        resolution = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "resolution-results",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "pr_results_digest": qh.document_digest(pr_results),
            "clusters": [
                {
                    "cluster_id": cluster["cluster_id"],
                    "status": "ready-for-review",
                    "pr_url": "https://github.com/example/web-app/pull/24",
                    "pr_ready": True,
                    "provider_state": "ready",
                    "provider_state_verified": True,
                    "tracker_links_verified": True,
                    "ticket_state": "open",
                    "provider_readback_evidence": "PR and ticket links were read back.",
                    "verification_summary": "Repository checks and browser retest passed.",
                }
            ],
        }
        report, exit_code = qh.finalize_run(
            plan,
            ledger,
            ticket_manifest,
            ticket_results,
            scan,
            remediation_plan=remediation,
            pr_manifest=pr_manifest,
            pr_results=pr_results,
            fix_handoffs=fix_handoffs,
            commit_results=commit_results,
            retest_handoffs=[retest],
            retest_artifacts_root=retest_artifacts_root,
            resolution_results=resolution,
            action_review=action_review,
            action_selection=action_selection,
        )
        self.assertEqual(qh.FINAL_FAIL, exit_code)
        self.assertEqual("complete", report["completion_status"])
        self.assertEqual("continue-remediation", report["tickets"]["next_action"]["kind"])
        self.assertEqual("ready-for-review", report["remediation"]["clusters"][0]["status"])
        self.assertEqual("c" * 40, report["remediation"]["clusters"][0]["commit_sha"])

        failed_retest = copy.deepcopy(retest)
        failed_retest["status"] = "fail"
        failed_retest["acceptance_criteria"][0]["status"] = "fail"
        failed_retest["adjacent_regression"][0]["status"] = "fail"
        qh.validate_retest_handoff(
            failed_retest,
            plan,
            remediation,
            pr_manifest,
            pr_results,
            artifacts_root=retest_artifacts_root,
        )
        fix_two = copy.deepcopy(fix_handoff)
        fix_two.update(
            {
                "attempt": 2,
                "worktree": "/tmp/qa-fix-checkout-submit-idempotency-02",
                "patch_digest": "sha256:" + "d" * 64,
            }
        )
        fix_two["commit"]["message"] = (
            "fix(checkout): harden duplicate order prevention\n\n"
            "Cover the independent retest failure.\n\n"
            "Refs: #23\n"
            f"QA-Run: {plan['run_id']}\n"
            "Tests: pnpm test passed"
        )
        fix_handoffs_two = [*fix_handoffs, ("checkout-submit-idempotency-02.json", fix_two)]
        commit_results_two = copy.deepcopy(commit_results)
        commit_results_two["fix_handoffs_digest"] = qh.document_digest(
            [item for _, item in sorted(fix_handoffs_two)]
        )
        commit_results_two["results"].append(
            {
                "cluster_id": cluster["cluster_id"],
                "attempt": 2,
                "fix_handoff_digest": qh.document_digest(fix_two),
                "commit_sha": "e" * 40,
                "parent_sha": "c" * 40,
                "message_digest": qh.document_digest(fix_two["commit"]["message"]),
                "patch_digest": fix_two["patch_digest"],
                "verification_evidence": "Lead read the retry commit and parent from Git.",
            }
        )
        pr_manifest_two = qh.build_pr_manifest(
            plan,
            remediation,
            fix_handoffs_two,
            commit_results_two,
            retest_handoffs=[failed_retest],
            pr_results=pr_results,
            artifacts_root=retest_artifacts_root,
        )
        pr_entry_two = next(
            item for item in pr_manifest_two["entries"] if item["attempt"] == 2
        )
        pr_result_two = {
            "cluster_id": cluster["cluster_id"],
            "attempt": 2,
            "pr_entry_digest": qh.document_digest(pr_entry_two),
            "status": "updated",
            "verified": True,
            "provider": "github",
            "url": "https://github.com/example/web-app/pull/24",
            "external_id": "24",
            "base_sha": "a" * 40,
            "head_branch": cluster["branch"],
            "commit_sha": "e" * 40,
            "draft": True,
            "title_digest": qh.document_digest(pr_entry_two["title"]),
            "body_digest": qh.document_digest(pr_entry_two["body"]),
            "commit_message_digest": pr_entry_two["commit_message_digest"],
            "patch_digest": pr_entry_two["patch_digest"],
            "commit_verification_evidence": "GitHub returned the retry head commit.",
        }
        pr_results_two, _ = qh.record_pr_result(
            pr_manifest_two, pr_results, pr_result_two, plan
        )
        retest_capture_two = capture_index_fixture(
            "checkout.regression.desktop", "retest-02", phase="retest"
        )
        retest_capture_two["git_sha"] = "e" * 40
        retest_capture_two["captures"][0]["url"] = (
            "https://preview.example.test/checkout"
        )
        materialize_capture_index_files(
            retest_capture_two,
            plan,
            retest_artifacts_root,
            "artifacts/retest-02",
        )
        retest_two = copy.deepcopy(retest)
        retest_two.update(
            {
                "pr_entry_digest": qh.document_digest(pr_entry_two),
                "pr_result_digest": qh.document_digest(pr_results_two["results"][1]),
                "attempt": 2,
                "attempt_id": "checkout-submit-retest-02",
                "observed_at": "2026-09-03T20:01:00Z",
                "capture_indexes": [retest_capture_two],
            }
        )
        retest_two["evidence"][0]["path"] = "artifacts/retest-02/02-observed-bug.png"
        retest_two["evidence"][0]["capture"] = {
            "capture_index_digest": retest_capture_two["content_digest"],
            "checkpoint_id": "observed-bug",
            "sha256": retest_capture_two["captures"][0]["sha256"],
            "sidecar_path": "artifacts/retest-02/02-observed-bug.png.json",
        }
        resolution_two = copy.deepcopy(resolution)
        resolution_two["pr_results_digest"] = qh.document_digest(pr_results_two)
        retry_report, retry_exit = qh.finalize_run(
            plan,
            ledger,
            ticket_manifest,
            ticket_results,
            scan,
            remediation_plan=remediation,
            pr_manifest=pr_manifest_two,
            pr_results=pr_results_two,
            fix_handoffs=fix_handoffs_two,
            commit_results=commit_results_two,
            retest_handoffs=[failed_retest, retest_two],
            retest_artifacts_root=retest_artifacts_root,
            resolution_results=resolution_two,
            action_review=action_review,
            action_selection=action_selection,
        )
        self.assertEqual(qh.FINAL_FAIL, retry_exit)
        self.assertEqual("e" * 40, retry_report["remediation"]["clusters"][0]["commit_sha"])
        self.assertEqual(
            "https://github.com/example/web-app/pull/24",
            retry_report["remediation"]["clusters"][0]["pr_url"],
        )
        self.assertEqual("pass", retry_report["remediation"]["clusters"][0]["retest"])

        incomplete_report, incomplete_exit = qh.finalize_run(
            plan,
            ledger,
            ticket_manifest,
            ticket_results,
            scan,
            remediation_plan=remediation,
            pr_manifest=pr_manifest,
            pr_results=pr_results,
            retest_handoffs=[retest],
            retest_artifacts_root=retest_artifacts_root,
            resolution_results=resolution,
            action_review=action_review,
            action_selection=action_selection,
        )
        self.assertEqual(qh.FINAL_INCOMPLETE, incomplete_exit)
        self.assertEqual("incomplete", incomplete_report["completion_status"])
        self.assertTrue(
            any("Fixer handoffs are missing" in reason for reason in incomplete_report["incomplete_reasons"])
        )
        self.assertTrue(
            any("commit results are missing" in reason for reason in incomplete_report["incomplete_reasons"])
        )

    def test_screenshot_attachment_failure_records_partial_and_blocks_created(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        review = qh.build_developer_action_review(self.plan, ledger, manifest, scan)
        selection = qh.parse_action_selection(
            review, f"QA ACTION {review['review_id']}: FILE Q1"
        )
        ticket_actions = qh.ticket_action_digests_by_tracking(
            self.plan, ledger, manifest, review, selection, scan
        )
        failed_attachments = [
            {
                "evidence_id": attachment["evidence_id"],
                "status": "failed",
                "verified": False,
                "reason": "The provider did not expose an attachment upload endpoint.",
                **(
                    {"sha256": attachment["sha256"]}
                    if attachment["kind"] == "screenshot"
                    else {}
                ),
            }
            for attachment in entry["attachments"]
        ]
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "ticket_action_digest": ticket_actions[entry["tracking_key"]],
                    "status": "partial",
                    "verified": False,
                    "url": "https://github.com/example/web-app/issues/25",
                    "external_id": "25",
                    "attachments": failed_attachments,
                }
            ],
        }
        actions = {entry["tracking_key"]: "FILE"}
        qh.validate_ticket_results(
            results,
            self.plan["run_id"],
            manifest=manifest,
            authorized_actions=actions,
            authorized_ticket_action_digests=ticket_actions,
        )
        invalid_created = copy.deepcopy(results)
        invalid_created["results"][0]["status"] = "created"
        invalid_created["results"][0]["verified"] = True
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_results(
                invalid_created,
                self.plan["run_id"],
                manifest=manifest,
                authorized_actions=actions,
                authorized_ticket_action_digests=ticket_actions,
            )
        self.assertEqual("TICKET_ATTACHMENT_REQUIRED", caught.exception.error_code)

    def test_fix_retry_history_selects_only_the_second_attempt(self) -> None:
        first = {"cluster_id": "checkout-submit", "attempt": 1, "status": "failed"}
        second = {"cluster_id": "checkout-submit", "attempt": 2, "status": "fixed"}
        latest = qh.latest_fix_handoffs(
            [("checkout-submit-01.json", first), ("checkout-submit-02.json", second)]
        )
        self.assertIs(second, latest["checkout-submit"])
        with self.assertRaises(qh.HarnessError) as caught:
            qh.latest_fix_handoffs([("checkout-submit-02.json", second)])
        self.assertEqual("FIX_ATTEMPT_SEQUENCE_INVALID", caught.exception.error_code)
        remediation = {
            "run_id": "checkout-run-001",
            "decisions": [],
            "clusters": [
                {
                    "cluster_id": "checkout-submit",
                    "title": "Checkout submission fails",
                    "finding_keys": ["qaf-v1-" + "a" * 24],
                    "tracking_keys": ["qa-v1-" + "b" * 24],
                    "evidence": [
                        {
                            "evidence_id": "checkout-failure",
                            "kind": "screenshot",
                            "summary": "artifacts/checkout-failure.png",
                        }
                    ],
                    "max_fix_attempts": 2,
                }
            ],
        }
        exhausted = {"cluster_id": "checkout-submit", "attempt": 2, "status": "failed"}
        queue = qh.build_decision_queue(
            remediation,
            [("checkout-submit-01.json", first), ("checkout-submit-02.json", exhausted)],
        )
        self.assertEqual("fix-attempts-exhausted", queue["decisions"][0]["blocker"])
        self.assertTrue(queue["decisions"][0]["evidence"])
        self.assertEqual(
            queue["decisions"][0]["recommended_option"],
            queue["decisions"][0]["options"][0]["option_id"],
        )

    def test_pr_urls_reject_empty_path_segments(self) -> None:
        github = remediation_plan_fixture()["contract"]["remediation"]["source_repository"]
        self.assertFalse(
            qh.pr_url_matches_source(
                "https://github.com/Example//Web-App/pull/17", "17", github
            )
        )
        azure = {
            "provider": "azure-repos",
            "organization": "contoso",
            "project": "PeopleOps",
            "repo": "Web",
        }
        self.assertFalse(
            qh.pr_url_matches_source(
                "https://dev.azure.com/contoso//PeopleOps/_git/Web/pullrequest/17",
                "17",
                azure,
            )
        )

    def test_repository_pr_template_is_content_bound_and_rendered(self) -> None:
        headings = remediation_plan_fixture()["contract"]["remediation"]["pull_request"][
            "required_sections"
        ]
        template = "# Project pull request\n\n" + "\n\n".join(
            f"## {heading}\n\nReplace this section." for heading in headings
        )
        generated = "\n\n".join(
            f"## {heading}\n\nGenerated {heading}." for heading in headings
        )
        rendered = qh.render_repository_pr_body(template, generated, headings)
        self.assertTrue(rendered.startswith("# Project pull request"))
        self.assertIn("Replace this section", rendered)
        self.assertIn("---", rendered)
        self.assertIn("Generated Browser Retest.", rendered)


if __name__ == "__main__":
    unittest.main()
