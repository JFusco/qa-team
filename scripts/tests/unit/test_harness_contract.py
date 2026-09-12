#!/usr/bin/env python3
"""Focused deterministic QA harness contract tests."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import (
    cms_plan_fixture,
    cms_publish_trace_fixture,
    plan_fixture,
    refresh_plan_intake,
)
from scripts.tests.unit.harness_result_fixtures import (
    IDENTITY,
    action_selection_fixture,
    capture_index_fixture,
    handoff_fixture,
    merge_run_fixture,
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
        return merge_run_fixture(
            self.plan,
            handoffs or [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )

    def test_assert_enabled_is_a_typed_boolean_plan_operation(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["workflows"][0]["steps"][1]["execution"].append(
            {
                "operation_id": "assert-place-order-enabled",
                "action": "assert-enabled",
                "target": {
                    "kind": "role",
                    "role": "button",
                    "name": "Place order",
                    "exact": True,
                },
                "parameters": {},
                "expected": {"predicate": "enabled", "value": True},
                "mutation": "none",
                "timeout_ms": 10000,
            }
        )

        validated = qh.validate_plan(plan)
        packet = next(
            item
            for item in qh.build_agent_packets(validated)["packets"]
            if item["assignment_id"] == "functional-a"
        )
        enabled = next(
            item
            for item in packet["execution_queue"]["actions"]
            if item["operation_id"] == "assert-place-order-enabled"
        )
        self.assertEqual("assert-enabled", enabled["action"])
        self.assertEqual({"predicate": "enabled", "value": True}, enabled["expected"])
        self.assertFalse(enabled["mutation_intent"])

    def test_generated_plan_template_fails_until_target_is_resolved(self) -> None:
        template = qh.build_template("plan", "qa-run-001")
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(template)
        packets = qh.build_agent_packets(template)
        self.assertEqual("agent-packets", packets["kind"])
        self.assertEqual(
            [
                "functional-example",
                "regression-example",
                "ux-accessibility-example",
            ],
            [packet["agent_id"] for packet in packets["packets"]],
        )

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
            "browser-qa/v10",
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

    def test_ticket_contract_rejects_removed_attachment_policy(self) -> None:
        legacy = copy.deepcopy(self.plan)
        legacy["contract"]["ticketing"]["attachment_policy"] = "best-effort"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(legacy)
        self.assertIn("unknown field", caught.exception.message)

    def test_package_metadata_is_the_single_skill_version_authority(self) -> None:
        package = json.loads(
            (Path(__file__).resolve().parents[3] / "package.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(package["version"], qh.SKILL_VERSION)

    def test_removed_ticket_fields_fail_at_every_authority_boundary(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        for field, value in (("screenshot", {}), ("attachments", [])):
            with self.subTest(artifact="manifest", field=field):
                legacy_manifest = copy.deepcopy(manifest)
                legacy_manifest["entries"][0][field] = value
                legacy_manifest = qh.seal_artifact(legacy_manifest)
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.validate_manifest(
                        legacy_manifest, self.plan, ledger, scan
                    )
                self.assertIn("unknown field", caught.exception.message)

        review = qh.build_developer_action_review(
            self.plan, ledger, manifest, scan
        )
        for field, value in (("screenshot", {}), ("attachments", [])):
            with self.subTest(artifact="action-review", field=field):
                legacy_review = copy.deepcopy(review)
                legacy_review["items"][0][field] = value
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.validate_action_review(legacy_review)
                self.assertIn("unknown field", caught.exception.message)

        selection = action_selection_fixture(review, file=("Q1",))
        action = qh.build_ticket_action(
            self.plan,
            ledger,
            manifest,
            review,
            selection,
            manifest["entries"][0]["tracking_key"],
            scan,
        )
        legacy_action = copy.deepcopy(action)
        legacy_action["provider_payload"]["attachments"] = []
        legacy_action = qh.seal_artifact(legacy_action)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_action(
                legacy_action,
                plan=self.plan,
                ledger=ledger,
                manifest=manifest,
                review=review,
                selection=selection,
                tracking_key=manifest["entries"][0]["tracking_key"],
                scan=scan,
            )
        self.assertIn("current per-finding", caught.exception.message)

    def test_action_review_rejects_provider_field_smuggling(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        review = qh.build_developer_action_review(
            self.plan, ledger, manifest, scan
        )
        legacy = copy.deepcopy(review)
        legacy["items"][0]["ticket_draft"]["fields"] = {"attachments": []}
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_action_review(legacy)
        self.assertIn("no provider fields", caught.exception.message)

    def test_ticket_result_template_uses_a_recordable_provider_outcome(self) -> None:
        template = qh.build_template("ticket-results", self.plan["run_id"])
        result = template["results"][0]
        self.assertEqual("failed", result["status"])
        self.assertFalse(result["verified"])
        self.assertIn("provider failure", result["message"])
        self.assertNotIn("attachments", result)

    def test_screenshot_free_runs_keep_interactive_browser_profiles(self) -> None:
        screenshot_free = plan_fixture(mode="off")
        screenshot_free["contract"]["capture"] = {"screenshots": "off"}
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

        unsupported = copy.deepcopy(screenshot_free)
        unsupported["contract"]["capture"]["screenshots"] = "not-required"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(unsupported)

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

    def test_missing_screenshot_is_qa_evidence_not_a_ticket_upload_gate(self) -> None:
        self.plan["contract"]["ticketing"]["required_evidence"] = ["console", "network"]
        ledger = self.merge()
        finding = ledger["findings"][0]
        finding["evidence"] = [item for item in finding["evidence"] if item["kind"] != "screenshot"]
        finding["evidence_dimensions"] = sorted(
            {qh.evidence_dimension(item["kind"]) for item in finding["evidence"]}
        )
        ledger = qh.seal_artifact(ledger)
        manifest = qh.build_manifest(self.plan, ledger, scan_fixture(self.plan))
        entry = manifest["entries"][0]
        self.assertEqual("create", entry["operation"])
        self.assertIsNone(entry["decision_card"])
        self.assertNotIn("screenshot", entry)
        self.assertNotIn("attachments", entry)
        self.assertNotIn("Screenshot evidence", entry["body_markdown"])

    def test_tracker_match_rejects_removed_screenshot_fields(self) -> None:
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
            "screenshot_evidence": [],
        }
        scan = scan_fixture(self.plan, matches=[match])
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_tracker_scan(scan, self.plan)
        self.assertIn("unknown field", caught.exception.message)

    def test_ticket_results_reject_removed_attachments(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        review = qh.build_developer_action_review(self.plan, ledger, manifest, scan)
        selection = action_selection_fixture(review, file=("Q1",))
        ticket_actions = qh.ticket_action_digests_by_tracking(
            self.plan, ledger, manifest, review, selection, scan
        )
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "ticket_action_digest": ticket_actions[entry["tracking_key"]],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/25",
                    "external_id": "25",
                    "attachments": [],
                }
            ],
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_results(
                results,
                self.plan["run_id"],
                manifest=manifest,
                authorized_actions={entry["tracking_key"]: "FILE"},
                authorized_ticket_action_digests=ticket_actions,
            )
        self.assertIn("unknown field", caught.exception.message)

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
            "model": "gpt-5.6-luna",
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
        ledger = merge_run_fixture(plan, [("functional.json", decision_handoff)], self.triage)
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
        tampered = copy.deepcopy(functional)
        tampered["title"] = "Generic Tester"
        with self.assertRaisesRegex(qh.HarnessError, "planned assignment"):
            qh.validate_agent_packet(tampered, self.plan)

    def test_matching_roles_can_coalesce_into_one_physical_agent(self) -> None:
        plan = copy.deepcopy(self.plan)
        second_case = copy.deepcopy(plan["coverage"][0])
        second_case.update(
            {
                "case_id": "checkout.rapid-submit.retry.desktop",
                "scenario_id": "rapid-submit-retry",
                "title": "Rapid submit retry creates one order",
            }
        )
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0], second_case]
        plan["agent_assignments"] = [
            {
                "agent_id": "qa-coalesced-a",
                "title": "Functional QA Specialist",
                "roster_slot": 1,
                "task_label": "functional_qa_specialist",
                "model": "gpt-5.6-luna",
                "reasoning_effort": "low",
                "roles": ["functional"],
                "case_ids": [case["case_id"] for case in plan["coverage"]],
                "knowledge_depends_on_assignment_ids": [],
            }
        ]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        packets = qh.build_agent_packets(plan)
        self.assertEqual(1, packets["cost_proxy"]["agent_invocations"])
        self.assertEqual("none", packets["packets"][0]["fork_turns"])

    def test_independent_cases_cannot_coalesce(self) -> None:
        plan = copy.deepcopy(self.plan)
        second_case = copy.deepcopy(plan["coverage"][0])
        second_case.update(
            {
                "case_id": "checkout.rapid-submit.retry.desktop",
                "scenario_id": "rapid-submit-retry",
                "title": "Rapid submit retry creates one order",
            }
        )
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0], second_case]
        plan["coverage"][0]["independent_from_case_ids"] = [
            second_case["case_id"]
        ]
        plan["agent_assignments"] = [
            {
                "agent_id": "qa-coalesced-a",
                "title": "Functional QA Specialist",
                "model": "gpt-5.6-luna",
                "reasoning_effort": "low",
                "roles": ["functional"],
                "case_ids": [case["case_id"] for case in plan["coverage"]],
                "knowledge_depends_on_assignment_ids": [],
            }
        ]
        refresh_plan_intake(plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn("cannot share an agent", caught.exception.message)

    def test_independent_same_role_cases_use_distinct_roster_slots(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["completion_tier"] = "focused"
        first, second = plan["coverage"][:2]
        second["owner"] = "functional"
        first["independent_from_case_ids"] = [second["case_id"]]
        second["independent_from_case_ids"] = [first["case_id"]]
        plan["agent_assignments"][1]["roles"] = ["functional"]
        refresh_plan_intake(plan)

        validated = qh.validate_plan(plan)
        functional = sorted(
            (
                item["agent_id"],
                item["roster_slot"],
                item["task_label"],
            )
            for item in validated["agent_assignments"]
            if item["roles"] == ["functional"]
        )
        self.assertEqual(
            [
                ("functional-a", 1, "functional_qa_specialist"),
                ("regression-a", 2, "functional_qa_specialist_2"),
            ],
            functional,
        )
        self.assertEqual(2, len({row[2] for row in functional}))

    def test_assignment_roster_slot_and_task_label_fail_closed(self) -> None:
        for field, value in (
            ("roster_slot", 2),
            ("task_label", "functional_qa_specialist_2"),
        ):
            with self.subTest(field=field):
                plan = copy.deepcopy(self.plan)
                plan["agent_assignments"][0][field] = value
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.validate_plan(plan)
                self.assertIn("roster", caught.exception.message)
        noncontiguous = copy.deepcopy(self.plan)
        slot_two = qh.build_assignment_identity("functional-a", "functional", 2)
        noncontiguous["agent_assignments"][0].update(
            {field: slot_two[field] for field in ("title", "roster_slot", "task_label")}
        )
        with self.assertRaisesRegex(qh.HarnessError, "contiguous"):
            qh.validate_plan(noncontiguous)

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
        self.assertEqual("gpt-5.6-luna", execution["source_model"])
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
                "model": "gpt-5.6-luna",
                "reasoning_effort": "low",
                "roles": ["functional"],
                "case_ids": ["checkout.rapid-submit.desktop"],
                "observed_at": "2026-09-04T12:00:00Z",
                "reason": "The Luna assignment recorded a model-capability block.",
                "execution_surface": "delegated-agent",
                "error_category": "model-not-supported",
                "runtime_error_code": "invalid_request_error",
                "delegation_attempt_id": "delegate-functional-luna",
                "failure_phase": "before-execution",
                "runtime_evidence": "The delegated runtime rejected Luna before execution.",
                "ui_model_picker_visible": True,
                "terra_authorization": {
                    "source": "user-instruction",
                    "observed_at": "2026-09-04T12:01:00Z",
                    "evidence": "The user explicitly authorized Terra for this assignment.",
                },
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

    def test_multi_role_assignment_fails_closed_as_ambiguous_identity(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["agent_assignments"] = [
            {
                "agent_id": "qa-coalesced-a",
                "title": "Functional QA Specialist",
                "model": "gpt-5.6-luna",
                "reasoning_effort": "low",
                "roles": ["functional", "regression", "ux-accessibility"],
                "roster_slot": 1,
                "task_label": "functional_qa_specialist",
                "case_ids": [case["case_id"] for case in plan["coverage"]],
                "knowledge_depends_on_assignment_ids": [],
            }
        ]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn("exactly one roster role", caught.exception.message)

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
        blocked["executions"][0]["checkpoint_results"][2]["action_results"][0][
            "status"
        ] = "error"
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

if __name__ == "__main__":
    unittest.main()
