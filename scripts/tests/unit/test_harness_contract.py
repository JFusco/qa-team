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
    provider_field_validation_fixture,
    scan_fixture,
    supporting_handoffs,
    triage_fixture,
)


class HarnessContractTests(unittest.TestCase):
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
        return qh.merge_run(
            self.plan,
            handoffs or [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )

    def test_generated_plan_template_fails_until_target_is_resolved(self) -> None:
        template = qh.build_template("plan", "qa-run-001")
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(template)
        packets = qh.build_agent_packets(template)
        self.assertEqual("agent-packets", packets["kind"])
        self.assertEqual(["qa-example"], [packet["agent_id"] for packet in packets["packets"]])

    def test_unknown_plan_field_fails_closed(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["surprise"] = True
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(value)
        self.assertEqual(qh.EXIT_VALIDATION, caught.exception.exit_code)

    def test_legacy_plans_are_rejected_with_clear_version_error(self) -> None:
        for legacy_version in (
            "browser-qa/v1",
            "browser-qa/v2",
            "browser-qa/v4",
            "browser-qa/v6",
            "browser-qa/v7",
        ):
            with self.subTest(legacy_version=legacy_version):
                value = copy.deepcopy(self.plan)
                value["schema_version"] = legacy_version
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.validate_plan(value)
                self.assertIn(qh.SCHEMA_VERSION, caught.exception.message)
                self.assertIn("restart", caught.exception.message)
        legacy_scan = scan_fixture(self.plan)
        legacy_scan["schema_version"] = "browser-qa/v2"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_tracker_scan(legacy_scan, self.plan)
        self.assertIn(qh.SCHEMA_VERSION, caught.exception.message)

    def test_capture_contract_is_playwright_only_and_rejects_nondeterministic_steps(self) -> None:
        wrong_adapter = copy.deepcopy(self.plan)
        wrong_adapter["contract"]["capture"]["adapter"] = "interactive-browser"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(wrong_adapter)
        self.assertIn("Playwright", caught.exception.message)

        for invalid_step in (
            {"kind": "action", "action": "wait", "timeout": 1000},
            {"kind": "action", "action": "evaluate", "script": "document.body"},
        ):
            with self.subTest(action=invalid_step["action"]):
                invalid = copy.deepcopy(self.plan)
                invalid["contract"]["capture"]["repro_specs"][0]["steps"].append(invalid_step)
                with self.assertRaises(qh.HarnessError):
                    qh.validate_plan(invalid)

        full_page = copy.deepcopy(self.plan)
        full_page["contract"]["capture"]["repro_specs"][0]["steps"][1]["full_page"] = True
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(full_page)
        self.assertIn("unknown field", caught.exception.message)

        duplicate_name = copy.deepcopy(self.plan)
        checkpoint = copy.deepcopy(duplicate_name["contract"]["capture"]["repro_specs"][0]["steps"][1])
        checkpoint["checkpoint_id"] = "another-checkpoint"
        duplicate_name["contract"]["capture"]["repro_specs"][0]["steps"].append(checkpoint)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(duplicate_name)
        self.assertIn("duplicate capture checkpoint filename", caught.exception.message)

    def test_auto_ticketing_requires_capture_and_required_attachments(self) -> None:
        screenshot_free = copy.deepcopy(self.plan)
        screenshot_free["contract"]["capture"] = {"screenshots": "not-required"}
        for case in screenshot_free["coverage"]:
            case.pop("capture_spec_id")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(screenshot_free)
        self.assertIn("automatic ticketing requires", caught.exception.message)

        best_effort = copy.deepcopy(self.plan)
        best_effort["contract"]["ticketing"]["attachment_policy"] = "best-effort"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(best_effort)
        self.assertIn("attachment_policy: required", caught.exception.message)

    def test_screenshot_free_runs_keep_interactive_browser_profiles(self) -> None:
        screenshot_free = plan_fixture(mode="off")
        screenshot_free["contract"]["capture"] = {"screenshots": "not-required"}
        screenshot_free["contract"]["ticketing"]["attachment_policy"] = "off"
        screenshot_free["contract"]["browser_profiles"] = [
            {
                "profile_id": "firefox-desktop",
                "browser": "firefox",
                "os": "macOS",
                "viewport": {"width": 1280, "height": 800},
            }
        ]
        screenshot_free["contract"]["personas"][0].pop("storage_state_path")
        for case in screenshot_free["coverage"]:
            case.pop("capture_spec_id")
            case["variants"]["browser_profile"] = "firefox-desktop"
        refresh_plan_intake(screenshot_free)
        qh.validate_plan(screenshot_free)

    def test_screenshot_evidence_requires_a_bound_playwright_capture(self) -> None:
        missing_binding = copy.deepcopy(self.handoff)
        missing_binding["executions"][0]["evidence"][0].pop("capture")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(missing_binding, self.plan)
        self.assertIn("Playwright capture binding", caught.exception.message)

        wrong_digest = copy.deepcopy(self.handoff)
        wrong_digest["executions"][0]["evidence"][0]["capture"]["sha256"] = "sha256:" + "f" * 64
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(wrong_digest, self.plan)
        self.assertIn("digest does not match", caught.exception.message)

    def test_capture_index_is_content_sealed_and_context_bound(self) -> None:
        index = capture_index_fixture("checkout.rapid-submit.desktop", "seal")
        qh.validate_capture_index(index, "capture:$", plan=self.plan, expected_phase="initial")

        changed = copy.deepcopy(index)
        changed["locale"] = "fr-FR"
        changed["content_digest"] = qh.document_digest({key: value for key, value in changed.items() if key != "content_digest"})
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index(changed, "capture:$", plan=self.plan)
        self.assertIn("pinned browser profile", caught.exception.message)

        unsealed = copy.deepcopy(index)
        unsealed["persona_id"] = "tampered"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index(unsealed, "capture:$")
        self.assertIn("content_digest", caught.exception.message)

    def test_missing_screenshot_holds_with_capture_decision_card(self) -> None:
        ledger = self.merge()
        finding = ledger["findings"][0]
        finding["evidence"] = [item for item in finding["evidence"] if item["kind"] != "screenshot"]
        finding["evidence_dimensions"] = sorted(
            {qh.evidence_dimension(item["kind"]) for item in finding["evidence"]}
        )
        ledger = qh.seal_artifact(ledger)
        manifest = qh.build_manifest(self.plan, ledger, scan_fixture(self.plan))
        entry = manifest["entries"][0]
        self.assertEqual("hold", entry["operation"])
        self.assertIn("G023_PLAYWRIGHT_SCREENSHOT_REQUIRED", entry["reason_codes"])
        self.assertEqual("capture-failed", entry["decision_card"]["blocker"])
        self.assertEqual(
            ["retry-capture", "keep-blocked"],
            [item["option_id"] for item in entry["decision_card"]["options"]],
        )

    def test_exact_key_reuse_requires_existing_screenshot_proof_without_mutation(self) -> None:
        ledger = self.merge()
        key = qh.tracking_key(self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
        match = {
            "url": "https://github.com/example/web-app/issues/17",
            "external_id": "17",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": True,
            "title_match": True,
            "observed_tracking_key": key,
            "key_evidence": "Exact tracking-key line observed in the issue body.",
            "screenshot_evidence_validation": "failed",
            "screenshot_evidence": [],
            "screenshot_evidence_notes": "No qualifying screenshot attachment was found.",
        }
        scan = scan_fixture(self.plan, matches=[match])
        qh.validate_tracker_scan(scan, self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        self.assertEqual("hold", entry["operation"])
        self.assertIn("G024_REUSE_SCREENSHOT_EVIDENCE_NOT_VERIFIED", entry["reason_codes"])
        self.assertEqual("existing-evidence-unverified", entry["decision_card"]["blocker"])

    def test_created_ticket_rejects_remote_screenshot_digest_mismatch(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        attachments = attachment_results(entry)
        attachments[0]["remote_sha256"] = "sha256:" + "f" * 64
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/25",
                    "external_id": "25",
                    "attachments": attachments,
                }
            ],
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_results(results, self.plan["run_id"], manifest=manifest)
        self.assertEqual("TICKET_ATTACHMENT_DIGEST_MISMATCH", caught.exception.error_code)

    def test_browser_observation_source_requires_discovery_evidence(self) -> None:
        value = copy.deepcopy(self.plan)
        value["workflows"][0]["steps"][0]["source"] = {
            "kind": "browser-observation",
            "reference": "missing-discovery-evidence",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(value)
        self.assertIn("must reference discovery evidence", caught.exception.message)

        value["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "performed",
            "reasons": ["The gated checkout behavior was not documented."],
            "agent_id": "workflow-mapper-a",
            "model": "gpt-5.4-mini",
            "reasoning_effort": "low",
            "observed_at": "2026-09-02T15:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [
                {
                    "evidence_id": "missing-discovery-evidence",
                    "kind": "ui",
                    "summary": "The checkout entry state was observed in the browser.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": [],
            "cleanup": {
                "status": "completed",
                "evidence": [
                    {
                        "evidence_id": "discovery-cleanup",
                        "kind": "ui",
                        "summary": "Discovery test data was removed.",
                        "redaction_status": "reviewed-safe",
                        }
                    ],
                    "artifacts": [],
                },
        }
        refresh_plan_intake(value)
        qh.validate_plan(value)

    def test_checkpoint_path_must_follow_workflow_transitions(self) -> None:
        invalid = copy.deepcopy(self.plan)
        invalid["coverage"][0]["checkpoints"][1]["via_transition_id"] = "payment-to-submit"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(invalid)
        self.assertIn("does not connect", caught.exception.message)

        repeated = copy.deepcopy(self.plan)
        repeated["workflows"][0]["transitions"].append(
            {
                "transition_id": "retry-payment",
                "from_step_id": "review-payment",
                "to_step_id": "review-payment",
                "condition": "The buyer corrects rejected synthetic payment input.",
                "unmet_behavior": "The payment step remains visible with validation guidance.",
                "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
            }
        )
        repeated["coverage"][0]["checkpoints"].insert(
            2,
            {
                "checkpoint_id": "payment-retried",
                "workflow_step_id": "review-payment",
                "via_transition_id": "retry-payment",
            },
        )
        qh.validate_plan(repeated)

    def test_checkpoint_results_are_complete_ordered_and_evidence_bound(self) -> None:
        missing = copy.deepcopy(self.handoff)
        missing["executions"][0]["checkpoint_results"].pop()
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(missing, self.plan)
        self.assertIn("exactly one result", caught.exception.message)

        reordered = copy.deepcopy(self.handoff)
        reordered["executions"][0]["checkpoint_results"][0:2] = reversed(
            reordered["executions"][0]["checkpoint_results"][0:2]
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(reordered, self.plan)
        self.assertIn("exact planned checkpoint order", caught.exception.message)

        unknown_evidence = copy.deepcopy(self.handoff)
        unknown_evidence["executions"][0]["checkpoint_results"][0]["evidence_ids"] = ["not-in-execution"]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(unknown_evidence, self.plan)
        self.assertIn("outside its execution", caught.exception.message)

    def test_execution_status_is_derived_from_checkpoint_results(self) -> None:
        invalid = copy.deepcopy(self.handoff)
        invalid["executions"][0]["status"] = "pass"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, self.plan)
        self.assertIn("inconsistent with checkpoint results", caught.exception.message)

    def test_unknown_expectation_cannot_be_recorded_as_pass_or_fail(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["workflows"][0]["steps"][2]["source"] = {
            "kind": "unknown",
            "reference": "No authoritative expectation was found.",
        }
        qh.validate_plan(plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(self.handoff, plan)
        self.assertIn("unknown expectation", caught.exception.message)

        decision_handoff = copy.deepcopy(self.handoff)
        decision_handoff["executions"][0]["status"] = "needs-product-decision"
        decision_handoff["executions"][0]["checkpoint_results"][2]["status"] = "needs-product-decision"
        qh.validate_handoff(decision_handoff, plan)
        ledger = qh.merge_run(plan, [("functional.json", decision_handoff)], self.triage)
        manifest = qh.build_manifest(plan, ledger, scan_fixture(plan))
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G021_EXPECTATION_SOURCE_UNKNOWN", manifest["entries"][0]["reason_codes"])

    def test_finding_action_must_match_failed_workflow_step(self) -> None:
        invalid = copy.deepcopy(self.handoff)
        invalid["findings"][0]["identity"]["action_id"] = "open-checkout"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, self.plan)
        self.assertIn("failed or product-decision workflow checkpoint", caught.exception.message)

    def test_agent_packets_include_relevant_workflow_graphs(self) -> None:
        packets = qh.build_agent_packets(self.plan)["packets"]
        functional = next(packet for packet in packets if packet["agent_id"] == "functional-a")
        self.assertEqual(["place-order"], [workflow["workflow_id"] for workflow in functional["workflows"]])

    def test_matching_roles_can_coalesce_into_one_physical_agent(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["agent_assignments"] = [
            {
                "agent_id": "qa-coalesced-a",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["functional", "regression", "ux-accessibility"],
                "case_ids": [case["case_id"] for case in plan["coverage"]],
            }
        ]
        qh.validate_plan(plan)
        packets = qh.build_agent_packets(plan)
        self.assertEqual(1, packets["cost_proxy"]["agent_invocations"])
        self.assertEqual("none", packets["packets"][0]["fork_turns"])

    def test_independent_cases_cannot_coalesce(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["coverage"][0]["independent_from_case_ids"] = [
            "checkout.regression.desktop"
        ]
        plan["agent_assignments"] = [
            {
                "agent_id": "qa-coalesced-a",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["functional", "regression", "ux-accessibility"],
                "case_ids": [case["case_id"] for case in plan["coverage"]],
            }
        ]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn("cannot share an agent", caught.exception.message)

    def test_model_metadata_is_exact_and_never_silently_substituted(self) -> None:
        wrong_source = copy.deepcopy(self.handoff)
        wrong_source["source"]["model"] = "gpt-5.6-terra"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(wrong_source, self.plan)
        self.assertIn("must match the planned assignment", caught.exception.message)

        unavailable = copy.deepcopy(self.plan)
        unavailable["agent_assignments"][0]["model"] = "gpt-9-unavailable"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(unavailable)
        self.assertIn("unexpected value", caught.exception.message)
        self.assertEqual("gpt-9-unavailable", unavailable["agent_assignments"][0]["model"])

        ledger = self.merge()
        execution = ledger["coverage"][0]["executions"][0]
        self.assertEqual("gpt-5.4-mini", execution["source_model"])
        self.assertEqual("low", execution["source_reasoning_effort"])

    def test_escalation_model_requires_recorded_provenance(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["agent_assignments"][0].update(
            {"model": "gpt-5.6-terra", "reasoning_effort": "medium"}
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn("requires escalation_of", caught.exception.message)
        plan["model_capability_blocks"] = [
            {
                "block_id": "functional-mini-capability-block",
                "agent_id": "functional-mini-attempt",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["functional"],
                "case_ids": ["checkout.rapid-submit.desktop"],
                "observed_at": "2026-09-04T12:00:00Z",
                "reason": "The Mini assignment recorded a model-capability block.",
            }
        ]
        plan["agent_assignments"][0]["escalation_of"] = "functional-mini-capability-block"
        qh.validate_plan(plan)

    def test_agent_packets_exclude_unused_context_and_report_byte_proxy(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["browser_profiles"].append(
            {
                "profile_id": "unused-mobile",
                "browser": "chromium",
                "version": qh.CHROMIUM_VERSION,
                "os": {"platform": "darwin", "arch": "arm64"},
                "viewport": {"width": 390, "height": 844},
                "device_scale_factor": 2,
                "locale": "en-US",
                "timezone_id": "America/New_York",
                "color_scheme": "light",
            }
        )
        plan["contract"]["personas"].append(
            {
                "persona_id": "unused-author",
                "test_account_ref": "qa-unused",
                "storage_state_path": "/tmp/qa-unused-storage-state.json",
            }
        )
        unused_spec = copy.deepcopy(plan["contract"]["capture"]["repro_specs"][0])
        unused_spec["spec_id"] = "unused-repro"
        plan["contract"]["capture"]["repro_specs"].append(unused_spec)
        qh.validate_plan(plan)
        result = qh.build_agent_packets(plan)
        packet = next(item for item in result["packets"] if item["agent_id"] == "functional-a")
        self.assertEqual(["chrome-desktop"], [item["profile_id"] for item in packet["contract"]["browser_profiles"]])
        self.assertEqual(["buyer"], [item["persona_id"] for item in packet["contract"]["personas"]])
        self.assertEqual(["checkout-repro"], [item["spec_id"] for item in packet["contract"]["capture"]["repro_specs"]])
        self.assertNotIn("ticketing", packet["contract"])
        self.assertNotIn("remediation", packet["contract"])
        self.assertGreater(packet["context_bytes"], 0)
        self.assertFalse(result["cost_proxy"]["exact_token_count_available"])

    def test_multi_role_handoff_derives_logical_role_per_case(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["agent_assignments"] = [
            {
                "agent_id": "qa-coalesced-a",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["functional", "regression", "ux-accessibility"],
                "case_ids": [case["case_id"] for case in plan["coverage"]],
            }
        ]
        qh.validate_plan(plan)
        handoff = copy.deepcopy(self.handoff)
        handoff["source"].update(
            {
                "agent_id": "qa-coalesced-a",
                "roles": ["functional", "regression", "ux-accessibility"],
            }
        )
        qh.validate_handoff(handoff, plan)
        ledger = qh.merge_run(plan, [("coalesced.json", handoff)], self.triage)
        self.assertEqual("functional", ledger["coverage"][0]["executions"][0]["source_role"])

    def test_regression_tier_and_accessibility_criteria_activate_their_roles(self) -> None:
        no_regression = copy.deepcopy(self.plan)
        no_regression["coverage"] = [no_regression["coverage"][0]]
        no_regression["agent_assignments"] = [no_regression["agent_assignments"][0]]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(no_regression)
        self.assertIn("requires regression coverage", caught.exception.message)

        wrong_accessibility_owner = copy.deepcopy(self.plan)
        wrong_accessibility_owner["coverage"][0]["required_evidence"].append("accessibility")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(wrong_accessibility_owner)
        self.assertIn("must be owned by ux-accessibility", caught.exception.message)

    def test_cms_publication_is_blocked_or_restored_under_explicit_boundaries(self) -> None:
        draft_plan = cms_plan_fixture(publish_boundary="authorized-publish")
        draft_plan["coverage"][0]["cms_case_kind"] = "field-authoring"
        draft_plan["coverage"][0]["cms_actor_roles"] = ["author"]
        qh.validate_plan(draft_plan)
        unsafe = copy.deepcopy(self.handoff)
        unsafe["source"].update({"agent_id": "cms-author-a", "roles": ["cms-authoring"]})
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(unsafe, draft_plan)
        self.assertIn("requires cms_trace", caught.exception.message)

        blocked = copy.deepcopy(unsafe)
        blocked["executions"][0]["status"] = "blocked"
        blocked["executions"][0]["blocked_reason"] = "Publication was not authorized."
        blocked["executions"][0]["cms_blocker_kind"] = "publication-authorization-missing"
        blocked["executions"][0]["checkpoint_results"][2].update(
            {"status": "blocked", "reason": "Publication was not authorized."}
        )
        blocked["findings"] = []
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(blocked, draft_plan)
        self.assertIn("already supplied by the non-production blanket grant", caught.exception.message)

        publish_plan = cms_plan_fixture(publish_boundary="authorized-publish")
        qh.validate_plan(publish_plan)
        published = copy.deepcopy(unsafe)
        published["findings"][0]["identity"]["cms_adapter_id"] = "optimizely-paas-cms12"
        cms_trace, cms_evidence = cms_publish_trace_fixture(publish_plan)
        published["executions"][0]["evidence"].extend(cms_evidence)
        published["executions"][0]["cms_trace"] = cms_trace
        qh.validate_handoff(published, publish_plan)
        reused_evidence = copy.deepcopy(published)
        reused_evidence["executions"][0]["cms_trace"]["refs"][0]["events"][6][
            "evidence_ids"
        ] = ["ev-cms-02"]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(reused_evidence, publish_plan)
        self.assertIn("distinct evidence", caught.exception.message)
        published["executions"][0]["cms_trace"]["refs"][0]["events"][6][
            "value_digest"
        ] = "sha256:" + "3" * 64
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(published, publish_plan)
        self.assertIn("must equal", caught.exception.message)

    def test_finalization_reports_intentionally_skipped_roles_without_gaps(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], self.triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        report, _ = qh.finalize_run(plan, ledger, manifest, None, scan)
        skipped = {item["role"] for item in report["orchestration"]["skipped_roles"]}
        self.assertTrue({"regression", "ux-accessibility", "cms-authoring"}.issubset(skipped))
        self.assertFalse(any(reason.startswith("role ") for reason in report["incomplete_reasons"]))
        agent = report["orchestration"]["agents"][0]
        self.assertGreater(agent["context_bytes"], 0)
        self.assertTrue(agent["context_digest"].startswith("qap-v1-"))

    def test_final_report_summarizes_planned_checkpoint_dispositions(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        report, _ = qh.finalize_run(self.plan, ledger, manifest, None, scan)
        self.assertEqual(9, report["checkpoints"]["total"])
        self.assertEqual(8, report["checkpoints"]["by_disposition"]["pass"])
        self.assertEqual(1, report["checkpoints"]["by_disposition"]["fail"])
        self.assertEqual("auto", report["tickets"]["mode"])
        self.assertEqual("publishing-incomplete", report["tickets"]["status"])
        self.assertEqual("pending", report["tickets"]["findings"][0]["disposition"])
        self.assertEqual(
            "resolve-publishing-blockers",
            report["tickets"]["next_action"]["kind"],
        )

    def test_draft_final_report_requests_target_before_filing_authorization(self) -> None:
        plan = plan_fixture(mode="draft")
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            triage,
        )
        manifest = qh.build_manifest(plan, ledger, None)
        report, _ = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("target-required", report["tickets"]["status"])
        self.assertEqual(1, report["tickets"]["by_disposition"]["drafted"])
        self.assertEqual("drafted", report["tickets"]["findings"][0]["disposition"])
        self.assertEqual(
            "select-ticket-target",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertTrue(report["tickets"]["next_action"]["required"])
        self.assertIn("No external tickets were created", report["tickets"]["next_action"]["instruction"])
        self.assertIn("separate filing authorization", report["tickets"]["next_action"]["instruction"])
        preview = report["tickets"]["findings"][0]["ticket_preview"]
        self.assertEqual("markdown", preview["format"])
        self.assertEqual("unresolved", preview["provider"])
        self.assertFalse(preview["exact_for_filing"])
        self.assertIn("## Summary", preview["body"])
        self.assertIn("Environment: staging", preview["body"])
        self.assertIn("Browser/profile:", preview["body"])
        self.assertIn("### Steps to reproduce", preview["body"])
        self.assertIn("### Actual behavior", preview["body"])
        self.assertIn("## Expected Outcome", preview["body"])
        self.assertIn("**Acceptance Criteria**", preview["body"])

    def test_resolved_draft_requests_separate_authorization_for_exact_preview(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            triage,
        )
        manifest = qh.build_manifest(plan, ledger, None)
        report, _ = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("drafts-ready", report["tickets"]["status"])
        self.assertEqual(
            "authorize-auto-publishing",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertIn(
            'reply: "Create these 1 ticket in GitHub Example/Web-App."',
            report["tickets"]["next_action"]["instruction"],
        )
        preview = report["tickets"]["findings"][0]["ticket_preview"]
        self.assertEqual("github", preview["provider"])
        self.assertTrue(preview["exact_for_filing"])

    def test_incomplete_draft_is_held_without_filing_authorization(self) -> None:
        plan = plan_fixture(mode="draft")
        qh.validate_plan(plan)
        incomplete_handoff = copy.deepcopy(self.handoff)
        incomplete_handoff["findings"][0]["acceptance_criteria"] = []
        qh.validate_handoff(incomplete_handoff, plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", incomplete_handoff), *self.supporting],
            triage,
        )

        manifest = qh.build_manifest(plan, ledger, None)
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G013_ACCEPTANCE_CRITERIA_MISSING", manifest["entries"][0]["reason_codes"])

        report, exit_code = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("drafts-incomplete", report["tickets"]["status"])
        self.assertEqual("held", report["tickets"]["findings"][0]["disposition"])
        self.assertNotIn("ticket_preview", report["tickets"]["findings"][0])
        self.assertEqual(
            "resolve-draft-blockers",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertIn(
            "no filing authorization is requested",
            report["tickets"]["next_action"]["instruction"],
        )
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)

    def test_blocked_discovery_keeps_run_incomplete(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "blocked",
            "reasons": ["The discovery account could not enter the gated payment step."],
            "agent_id": "workflow-mapper-a",
            "model": "gpt-5.4-mini",
            "reasoning_effort": "low",
            "observed_at": "2026-09-02T15:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [
                {
                    "evidence_id": "discovery-blocked",
                    "kind": "ui",
                    "summary": "The payment gate remained inaccessible.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": ["The required account entitlement is unknown."],
                "cleanup": {
                    "status": "not-required",
                    "evidence": [],
                    "artifacts": [],
                    "notes": "Discovery did not mutate application data.",
                },
        }
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff), *self.supporting], self.triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        report, exit_code = qh.finalize_run(plan, ledger, manifest, None, scan)
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertTrue(any(reason.startswith("discovery: blocked") for reason in report["incomplete_reasons"]))

    def test_consequential_mutation_requires_authorization_in_staging(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["safety"]["mutation_policy"] = "authorized-consequential"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(value)
        value["contract"]["safety"]["authorization_source"] = "explicit-user-request"
        refresh_plan_intake(value)
        qh.validate_plan(value)

    def test_retry_limit_rejects_more_than_one_retry(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["ticketing"]["max_write_attempts"] = 3
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(value)

    def test_batch_review_mode_is_rejected(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["ticketing"]["mode"] = "batch-review"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(value)

    def test_ticket_target_is_single_provider_only(self) -> None:
        mixed = copy.deepcopy(self.plan)
        mixed["contract"]["ticketing"]["target"].update(
            {
                "organization": "example-org",
                "project": "Web Project",
                "work_item_type": "Bug",
            }
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(mixed)
        self.assertIn("provider-incompatible", caught.exception.message)

        multiple = copy.deepcopy(self.plan)
        multiple["contract"]["ticketing"]["target"] = [
            copy.deepcopy(self.plan["contract"]["ticketing"]["target"]),
            {
                "target_id": "azure-main",
                "provider": "azure",
                "organization": "example-org",
                "project": "Web Project",
                "work_item_type": "Bug",
            },
        ]
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(multiple)

    def test_azure_target_rejects_noncanonical_whitespace(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["ticketing"]["target"] = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Bug ",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn("canonical whitespace", caught.exception.message)

    def test_unneeded_roles_are_not_required_or_packetized(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["completion_tier"] = "focused"
        value["coverage"] = [value["coverage"][0]]
        value["agent_assignments"] = [value["agent_assignments"][0]]
        refresh_plan_intake(value)
        qh.validate_plan(value)
        packets = qh.build_agent_packets(value)["packets"]
        self.assertEqual(["functional-a"], [packet["agent_id"] for packet in packets])

    def test_critical_scopes_and_risk_flags_are_consistent(self) -> None:
        inconsistent = copy.deepcopy(self.plan)
        inconsistent["coverage"][0]["critical"] = False
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(inconsistent)
        self.assertIn("critical flag", caught.exception.message)

        missing = copy.deepcopy(self.plan)
        missing["coverage"][0]["critical"] = False
        missing["coverage"][0]["risk"] = "low"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(missing)
        self.assertIn("critical scope", caught.exception.message)

    def test_coverage_variants_are_required_and_known(self) -> None:
        missing = copy.deepcopy(self.plan)
        missing["coverage"][0]["variants"] = {}
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(missing)
        typo = copy.deepcopy(self.plan)
        typo["coverage"][0]["variants"]["browser_profiel"] = "chrome-desktop"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(typo)

    def test_source_role_cannot_complete_another_roles_case(self) -> None:
        value = copy.deepcopy(self.handoff)
        value["source"]["roles"] = ["regression"]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(value, self.plan)
        self.assertIn("planned assignment", caught.exception.message)

    def test_execution_must_match_the_cases_exact_variants(self) -> None:
        alternate = copy.deepcopy(self.plan)
        alternate["contract"]["browser_profiles"].append(
            {
                "profile_id": "chrome-mobile",
                "browser": "chromium",
                "version": qh.CHROMIUM_VERSION,
                "os": {"platform": "darwin", "arch": "arm64"},
                "viewport": {"width": 390, "height": 844},
                "device_scale_factor": 2,
                "locale": "en-US",
                "timezone_id": "America/New_York",
                "color_scheme": "light",
            }
        )
        qh.validate_plan(alternate)
        invalid = copy.deepcopy(self.handoff)
        invalid["executions"][0]["browser_profile"] = "chrome-mobile"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, alternate)
        self.assertIn("planned case variant", caught.exception.message)

    def test_full_templates_show_validator_shaped_entries(self) -> None:
        plan = qh.build_template("plan", "qa-run-001")
        plan["contract"]["target"]["base_url"] = "https://staging.example.test"
        plan["contract"]["target"]["allowed_origins"] = ["https://staging.example.test"]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        handoff = qh.build_template("handoff", "qa-run-001")
        qh.validate_handoff(handoff, plan)
        qh.validate_triage(qh.build_template("triage", "qa-run-001"), plan)
        tracker = qh.build_template("tracker-scan", "qa-run-001")
        self.assertEqual(1, len(tracker["searches"]))
        self.assertEqual(1, len(tracker["searches"][0]["matches"]))
        tracker["searches"][0]["matches"] = []
        qh.validate_tracker_scan(tracker, plan)


if __name__ == "__main__":
    unittest.main()
