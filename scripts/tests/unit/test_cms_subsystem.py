#!/usr/bin/env python3
"""Table-driven browser-QA CMS adapter and lifecycle tests."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from harness_plan_fixtures import (
    cms_plan_fixture,
    cms_publish_trace_fixture,
    plan_fixture,
)
from harness_result_fixtures import (
    existing_screenshot_evidence,
    handoff_fixture,
    merge_run_fixture,
    provider_field_validation_fixture,
    triage_fixture,
)


PROFILE_CASES = (
    {
        "adapter_id": "optimizely-saas-evergreen",
        "product": "optimizely-saas",
        "version": "evergreen",
        "surface": "visual-builder",
        "identity": {"project": "web-project", "environment": "staging", "application": "main-app"},
        "content": {"content_key": "announcement", "version": "7", "locale": "en-US"},
        "target": {"application_hostname": "staging.example.test", "locale": "en-US"},
    },
    {
        "adapter_id": "optimizely-paas-cms12",
        "product": "optimizely-paas",
        "version": "12.22.3",
        "surface": "all-properties",
        "identity": {"site": "staging-site", "draft_context": "primary-draft"},
        "content": {"content_link": "42_123", "version": "7", "language": "en-US"},
        "target": {"site_hostname": "staging.example.test", "language": "en-US"},
    },
    {
        "adapter_id": "optimizely-paas-cms13",
        "product": "optimizely-paas",
        "version": "13.0.1",
        "surface": "visual-builder",
        "identity": {"site": "staging-site", "draft_context": "project"},
        "content": {"content_link": "42_123", "version": "7", "language": "en-US"},
        "target": {"site_hostname": "staging.example.test", "language": "en-US"},
    },
    {
        "adapter_id": "contentstack-evergreen",
        "product": "contentstack",
        "version": "evergreen",
        "surface": "entry-editor",
        "identity": {"organization": "example-org", "stack": "web-stack", "branch": "main"},
        "content": {"content_type_uid": "announcement", "entry_uid": "entry-42", "version": "7", "locale": "en-US"},
        "target": {"environment_uid": "staging", "branch": "main", "locale": "en-US"},
    },
    {
        "adapter_id": "sitecoreai-evergreen",
        "product": "xm-cloud",
        "version": "evergreen",
        "surface": "page-builder-content",
        "identity": {"organization": "example-org", "project": "web-project", "environment": "staging", "site": "main-site"},
        "content": {"item_id_or_path": "item-42", "version": "7", "language": "en-US"},
        "target": {"site_hostname": "staging.example.test", "delivery_target": "experience-edge"},
    },
    {
        "adapter_id": "sitecore-onprem-10x",
        "product": "sitecore-onprem",
        "version": "10.4.1",
        "surface": "experience-editor",
        "identity": {"instance": "authoring-01", "site_root": "/sitecore/content/main", "database": "master"},
        "content": {"item_id_or_path": "item-42", "version": "7", "language": "en-US", "workflow_state": "approved"},
        "target": {"publishing_target": "web", "hostname": "staging.example.test", "language": "en-US", "database": "master", "publish_mode": "smart-publish"},
    },
)


def profile_plan(case: dict) -> dict:
    plan = cms_plan_fixture(publish_boundary="authorized-publish")
    cms = plan["contract"]["cms_authoring"]
    cms["platform"].update(
        {
            "product": case["product"],
            "version": case["version"],
            "release_marker": f"release-{case['version']}",
            "authoring_surface": case["surface"],
            "identity_coordinates": copy.deepcopy(case["identity"]),
        }
    )
    cms["allowed_content_refs"][0]["coordinates"] = copy.deepcopy(case["content"])
    cms["publication"]["target"] = copy.deepcopy(case["target"])
    return plan


def passing_cms_handoff(plan: dict) -> dict:
    handoff = handoff_fixture(agent="cms-author-a", role="cms-authoring", suffix="a")
    execution = handoff["executions"][0]
    execution["status"] = "pass"
    for checkpoint in execution["checkpoint_results"]:
        checkpoint["status"] = "pass"
        checkpoint.pop("reason", None)
        for action_result in checkpoint["action_results"]:
            action_result["status"] = "completed"
            action_result["expectation_outcome"] = "matched"
            if action_result["observed"]["predicate"] == "mutation-applied":
                action_result["observed"]["value"] = True
    handoff["findings"] = []
    trace, evidence = cms_publish_trace_fixture(plan)
    trace["adapter_id"] = qh.resolve_cms_profile(
        plan["contract"]["cms_authoring"]["platform"]
    )["adapter_id"]
    execution["cms_trace"] = trace
    execution["evidence"].extend(evidence)
    return handoff


class CmsCatalogAndPlanTests(unittest.TestCase):
    def assert_plan_error(self, plan: dict, message: str) -> None:
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn(message, caught.exception.message)

    def test_catalog_resolves_all_six_profiles_and_packets_are_minimal(self) -> None:
        catalog = qh.load_cms_catalog()
        self.assertEqual(6, len(catalog["profiles"]))
        self.assertEqual([], catalog["certifications"])
        self.assertFalse(catalog["certification_policy"]["require_all_profiles_for_release"])
        for case in PROFILE_CASES:
            with self.subTest(adapter=case["adapter_id"]):
                plan = profile_plan(case)
                qh.validate_plan(plan)
                first = qh.build_agent_packets(plan)
                second = qh.build_agent_packets(copy.deepcopy(plan))
                self.assertEqual(first, second)
                self.assertEqual(1, len(first["packets"]))
                packet = first["packets"][0]
                projected = packet["contract"]["cms_authoring"]
                self.assertEqual(case["adapter_id"], projected["adapter_id"])
                self.assertEqual("wait", projected["publish_wait_policy"]["pending_disposition"])
                self.assertEqual("succeeded", projected["publish_wait_policy"]["continue_status"])
                self.assertEqual(
                    "cms-nonproduction-blanket-publish-grant",
                    packet["contract"]["safety"]["authorization_source"],
                )
                self.assertEqual(
                    {
                        "mode": "blanket-nonproduction-publish-and-restore",
                        "authorization_source": "cms-nonproduction-blanket-publish-grant",
                        "prompt_required": False,
                        "activation": "case-phase-machine-only",
                    },
                    projected["publication_grant"],
                )
                self.assertNotIn("publication-authorization-missing", projected["allowed_blocker_kinds"])
                self.assertNotIn("publish-pending", projected["allowed_blocker_kinds"])
                self.assertIn("terminal-publish-failure", projected["allowed_blocker_kinds"])
                self.assertEqual(qh.SCHEMA_VERSION, first["schema_version"])
                serialized = qh.canonical_json(projected)
                for forbidden in ("source_provenance", "source_ids", "certifications", "https://docs", "https://www.contentstack.com"):
                    self.assertNotIn(forbidden, serialized)
                other_products = {
                    item["product"]
                    for item in PROFILE_CASES
                    if item["adapter_id"] != case["adapter_id"]
                    and item["product"] != case["product"]
                }
                for product in other_products:
                    canonical_product = "sitecoreai" if product == "xm-cloud" else product
                    self.assertNotIn(f'"product":"{canonical_product}"', serialized)

    def test_unsupported_versions_and_surfaces_fail_closed(self) -> None:
        unsupported = cms_plan_fixture(publish_boundary="authorized-publish")
        unsupported["contract"]["cms_authoring"]["platform"]["version"] = "11.20.0"
        self.assert_plan_error(unsupported, "unsupported or non-exact CMS version")

        explorer = profile_plan(PROFILE_CASES[4])
        explorer["contract"]["cms_authoring"]["platform"]["authoring_surface"] = "explorer"
        self.assert_plan_error(explorer, "deprecated CMS authoring surface")

        horizon = profile_plan(PROFILE_CASES[5])
        horizon["contract"]["cms_authoring"]["platform"]["authoring_surface"] = "horizon"
        self.assert_plan_error(horizon, "unsupported for the exact CMS version")

        paas_12_visual_builder = profile_plan(PROFILE_CASES[1])
        paas_12_visual_builder["contract"]["cms_authoring"]["platform"]["authoring_surface"] = "visual-builder"
        self.assert_plan_error(paas_12_visual_builder, "unsupported authoring surface")

    def test_overlapping_runtime_identity_is_rejected_as_ambiguous(self) -> None:
        catalog = copy.deepcopy(qh.load_cms_catalog())
        duplicate = copy.deepcopy(catalog["profiles"][0])
        duplicate["adapter_id"] = "optimizely-saas-shadow"
        catalog["profiles"].append(duplicate)
        qh.validate_cms_catalog(catalog)
        platform = profile_plan(PROFILE_CASES[0])["contract"]["cms_authoring"]["platform"]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.resolve_cms_profile(platform, catalog=catalog)
        self.assertIn("ambiguous", caught.exception.message)

    def test_identity_coordinates_and_evidence_are_strict(self) -> None:
        missing_coordinate = profile_plan(PROFILE_CASES[3])
        del missing_coordinate["contract"]["cms_authoring"]["platform"]["identity_coordinates"]["branch"]
        self.assert_plan_error(missing_coordinate, "missing required field")

        missing_evidence = profile_plan(PROFILE_CASES[3])
        missing_evidence["contract"]["cms_authoring"]["platform"]["identity_evidence"].pop()
        self.assert_plan_error(missing_evidence, "must cover product")

        locale_mismatch = profile_plan(PROFILE_CASES[3])
        locale_mismatch["contract"]["cms_authoring"]["publication"]["target"]["locale"] = "fr-FR"
        self.assert_plan_error(locale_mismatch, "do not match the exact publication target")

        branch_mismatch = profile_plan(PROFILE_CASES[3])
        branch_mismatch["contract"]["cms_authoring"]["publication"]["target"]["branch"] = "release"
        self.assert_plan_error(branch_mismatch, "do not match the exact publication target")

        unauthorized_hostname = profile_plan(PROFILE_CASES[0])
        unauthorized_hostname["contract"]["cms_authoring"]["publication"]["target"]["application_hostname"] = "unlisted.example.test"
        self.assert_plan_error(unauthorized_hostname, "must match an allowed target origin")

        secret = profile_plan(PROFILE_CASES[0])
        secret["contract"]["cms_authoring"]["platform"]["release_marker"] = "Bearer abcdefghijklmnop"
        self.assert_plan_error(secret, "secret-like")

    def test_publish_authority_is_a_scoped_nonproduction_blanket_grant(self) -> None:
        plan = cms_plan_fixture(publish_boundary="authorized-publish")
        self.assertEqual(
            "cms-nonproduction-blanket-publish-grant",
            plan["contract"]["safety"]["authorization_source"],
        )
        qh.validate_plan(plan)

        production = copy.deepcopy(plan)
        production["contract"]["target"]["environment_class"] = "production"
        self.assert_plan_error(production, "restricted to non-production")

        unauthorized = copy.deepcopy(plan)
        unauthorized["contract"]["safety"].pop("authorization_source")
        self.assert_plan_error(unauthorized, "requires an explicit authorization_source")

        wrong_grant = copy.deepcopy(plan)
        wrong_grant["contract"]["safety"]["authorization_source"] = "per-case-user-approval"
        self.assert_plan_error(wrong_grant, "must use the deterministic non-production blanket grant")

        draft_boundary = cms_plan_fixture()
        self.assert_plan_error(draft_boundary, "require the deterministic blanket publish-and-restore grant")

        blanket_authority = cms_plan_fixture(publish_boundary="authorized-publish")
        blanket_authority["coverage"][0]["cms_case_kind"] = "field-authoring"
        blanket_authority["coverage"][0]["cms_actor_roles"] = ["author"]
        qh.validate_plan(blanket_authority)
        projection = qh.build_agent_packets(blanket_authority)["packets"][0]["contract"]["cms_authoring"]
        self.assertEqual(
            qh.load_cms_catalog()["phase_machines"]["draft-only"],
            projection["phase_machine_by_case_kind"]["field-authoring"],
        )
        self.assertEqual("blanket-nonproduction-publish-and-restore", projection["publication_grant"]["mode"])
        self.assertEqual("wait", projection["publish_wait_policy"]["pending_disposition"])

    def test_cms_worker_cannot_be_coalesced_with_other_roles(self) -> None:
        plan = cms_plan_fixture(publish_boundary="authorized-publish")
        regular = plan_fixture(mode="draft")["coverage"][1]
        plan["coverage"].append(regular)
        assignment = plan["agent_assignments"][0]
        assignment["roles"].append("regression")
        assignment["case_ids"].append(regular["case_id"])
        self.assert_plan_error(plan, "exactly one roster role")

    def test_workflow_actor_separation_and_order_are_enforced(self) -> None:
        plan = cms_plan_fixture(publish_boundary="authorized-publish")
        cms = plan["contract"]["cms_authoring"]
        cms["workflow"] = {
            "mode": "configured",
            "workflow_id": "editorial",
            "initial_state": "draft",
            "publishable_state": "approved",
            "reviewer_separation_required": True,
        }
        cms["actors"]["reviewer"] = "buyer"
        plan["coverage"][0]["cms_actor_roles"] = ["author", "reviewer", "publisher"]
        self.assert_plan_error(plan, "persona distinct from the author")

        reviewer_persona = copy.deepcopy(plan["contract"]["personas"][0])
        reviewer_persona["persona_id"] = "reviewer"
        reviewer_persona["test_account_ref"] = "cms-reviewer"
        plan["contract"]["personas"].append(reviewer_persona)
        cms["actors"]["reviewer"] = "reviewer"
        qh.validate_plan(plan)
        projected = qh.build_agent_packets(plan)["packets"][0]["contract"]["cms_authoring"]
        self.assertEqual(
            {"author": "buyer", "reviewer": "reviewer", "publisher": "buyer"},
            projected["actors"],
        )
        self.assertTrue(projected["browser_context_policy"]["requires_separate_contexts"])
        self.assertEqual(
            [
                {"persona_id": "buyer", "actor_roles": ["author", "publisher"]},
                {"persona_id": "reviewer", "actor_roles": ["reviewer"]},
            ],
            projected["browser_context_policy"]["contexts"],
        )

        draft = cms_plan_fixture(publish_boundary="authorized-publish")
        draft["coverage"][0]["cms_case_kind"] = "field-authoring"
        draft["coverage"][0]["cms_actor_roles"] = ["author"]
        draft_projection = qh.build_agent_packets(draft)["packets"][0]["contract"]["cms_authoring"]
        self.assertEqual({"author": "buyer"}, draft_projection["actors"])
        self.assertEqual(
            qh.load_cms_catalog()["phase_machines"]["draft-only"],
            draft_projection["phase_machine_by_case_kind"]["field-authoring"],
        )
        self.assertEqual("blanket-nonproduction-publish-and-restore", draft_projection["publication_grant"]["mode"])
        self.assertEqual("wait", draft_projection["publish_wait_policy"]["pending_disposition"])
        reversed_roles = copy.deepcopy(plan)
        reversed_roles["coverage"][0]["cms_actor_roles"] = ["reviewer", "author", "publisher"]
        self.assert_plan_error(reversed_roles, "must begin with author")

        misordered_roles = copy.deepcopy(plan)
        misordered_roles["coverage"][0]["cms_actor_roles"] = ["author", "publisher", "reviewer"]
        self.assert_plan_error(misordered_roles, "ordered author, reviewer, publisher")

    def test_optional_corroboration_rejects_write_capable_tools(self) -> None:
        sitecore = profile_plan(PROFILE_CASES[4])
        sitecore["contract"]["cms_authoring"]["corroboration"] = {
            "mode": "optional-read-only",
            "connection_ref": "sitecore-qa-tenant",
            "connector_id": "sitecore-marketer-mcp",
            "scoping_mechanism": "organization-project-environment-site",
            "write_exclusion_mode": "per-tool-allowlist",
            "allowed_operations": ["update_content"],
        }
        self.assert_plan_error(sitecore, "write-capable operation")

        contentstack = profile_plan(PROFILE_CASES[3])
        contentstack["contract"]["cms_authoring"]["corroboration"] = {
            "mode": "optional-read-only",
            "connection_ref": "contentstack-read-profile",
            "connector_id": "contentstack-profile-hub",
            "scoping_mechanism": "custom-profile-stack-binding",
            "write_exclusion_mode": "profile-tool-selection",
            "allowed_operations": ["cda.get-entry"],
        }
        qh.validate_plan(contentstack)

        wrong_scope = copy.deepcopy(contentstack)
        wrong_scope["contract"]["cms_authoring"]["corroboration"]["scoping_mechanism"] = "stack-only"
        self.assert_plan_error(wrong_scope, "scoping mechanism is not approved")

    def test_implicit_related_content_requires_explicit_bundle(self) -> None:
        plan = cms_plan_fixture(publish_boundary="authorized-publish")
        cms = plan["contract"]["cms_authoring"]
        cms["allowed_content_refs"][0]["related_ref_ids"] = ["shared-block"]
        cms["allowed_content_refs"].append(
            {
                "ref_id": "shared-block",
                "coordinates": {"content_link": "43_123", "version": "2", "language": "en-US"},
            }
        )
        self.assert_plan_error(plan, "every implicitly related")
        cms["publication"]["mode"] = "explicit-bundle"
        cms["publication"]["affected_ref_ids"].append("shared-block")
        qh.validate_plan(plan)
        handoff = passing_cms_handoff(plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(handoff, plan)
        self.assertIn("every direct and implicit", caught.exception.message)


class CmsTraceAndCertificationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = cms_plan_fixture(publish_boundary="authorized-publish")
        qh.validate_plan(self.plan)
        self.handoff = passing_cms_handoff(self.plan)
        qh.validate_handoff(self.handoff, self.plan)

    def assert_handoff_error(self, handoff: dict, message: str) -> None:
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(handoff, self.plan)
        self.assertIn(message, caught.exception.message)

    def test_phase_order_timestamps_digests_jobs_and_cleanup_are_enforced(self) -> None:
        out_of_order = copy.deepcopy(self.handoff)
        events = out_of_order["executions"][0]["cms_trace"]["refs"][0]["events"]
        events[3], events[4] = events[4], events[3]
        self.assert_handoff_error(out_of_order, "strict prefix")

        nonmonotonic = copy.deepcopy(self.handoff)
        nonmonotonic["executions"][0]["cms_trace"]["refs"][0]["events"][4]["occurred_at"] = "2026-09-04T16:02:00Z"
        self.assert_handoff_error(nonmonotonic, "strictly increasing")

        unchanged = copy.deepcopy(self.handoff)
        unchanged["executions"][0]["cms_trace"]["refs"][0]["events"][2]["value_digest"] = "sha256:" + "1" * 64
        self.assert_handoff_error(unchanged, "must differ")

        changed_render_mismatch = copy.deepcopy(self.handoff)
        changed_render_mismatch["executions"][0]["cms_trace"]["refs"][0]["events"][5]["value_digest"] = "sha256:" + "3" * 64
        self.assert_handoff_error(changed_render_mismatch, "changed-state phases")

        restored_render_mismatch = copy.deepcopy(self.handoff)
        restored_render_mismatch["executions"][0]["cms_trace"]["refs"][0]["events"][8]["value_digest"] = "sha256:" + "2" * 64
        self.assert_handoff_error(restored_render_mismatch, "restored-state phases")

        wrong_target = copy.deepcopy(self.handoff)
        wrong_target["executions"][0]["cms_trace"]["refs"][0]["events"][4]["publish_job"]["target"]["language"] = "fr-FR"
        self.assert_handoff_error(wrong_target, "exact authorized target")

        failed_job = copy.deepcopy(self.handoff)
        failed_job["executions"][0]["cms_trace"]["refs"][0]["events"][4]["publish_job"]["status"] = "failed"
        self.assert_handoff_error(failed_job, "status does not match")

        incomplete_cleanup = copy.deepcopy(self.handoff)
        incomplete_cleanup["cleanup"]["status"] = "pending"
        incomplete_cleanup["cleanup"]["notes"] = "Cleanup remains pending."
        self.assert_handoff_error(incomplete_cleanup, "requires completed cleanup")

    def test_blocked_trace_reports_its_truthful_last_phase(self) -> None:
        blocked = copy.deepcopy(self.handoff)
        execution = blocked["executions"][0]
        execution["status"] = "blocked"
        execution["blocked_reason"] = "Publish job failed."
        execution["cms_blocker_kind"] = "terminal-publish-failure"
        execution["checkpoint_results"][-1]["status"] = "blocked"
        execution["checkpoint_results"][-1]["reason"] = "Publish job failed."
        execution["checkpoint_results"][-1]["action_results"][-1]["status"] = "error"
        ref_trace = execution["cms_trace"]["refs"][0]
        ref_trace["events"] = ref_trace["events"][:5]
        ref_trace["events"][-1]["publish_job"]["status"] = "failed"
        ref_trace["last_phase"] = "publish-complete"
        blocked["cleanup"]["status"] = "pending"
        blocked["cleanup"]["notes"] = "Original value still requires restoration."
        qh.validate_handoff(blocked, self.plan)
        ref_trace["last_phase"] = "draft-mutated"
        self.assert_handoff_error(blocked, "final recorded event")

        pending = copy.deepcopy(self.handoff)
        pending_execution = pending["executions"][0]
        pending_execution["status"] = "blocked"
        pending_execution["blocked_reason"] = "Publish remains pending."
        pending_execution["cms_blocker_kind"] = "terminal-publish-failure"
        pending_execution["checkpoint_results"][-1]["status"] = "blocked"
        pending_execution["checkpoint_results"][-1]["reason"] = "Publish remains pending."
        pending_execution["checkpoint_results"][-1]["action_results"][-1]["status"] = "error"
        pending_ref = pending_execution["cms_trace"]["refs"][0]
        pending_ref["events"] = pending_ref["events"][:4]
        pending_ref["last_phase"] = "publish-submitted"
        pending["cleanup"]["status"] = "pending"
        pending["cleanup"]["notes"] = "The worker must keep waiting for the publish job."
        self.assert_handoff_error(pending, "wait state, not a terminal blocker")

    def test_certificate_is_sanitized_sealed_and_profile_bound(self) -> None:
        certificate = qh.build_cms_certificate(self.plan, self.handoff)
        qh.validate_cms_certificate(certificate)
        serialized = qh.canonical_json(certificate)
        self.assertNotIn("staging.example.test", serialized)
        self.assertNotIn("announcement-bar", serialized)
        catalog = qh.load_cms_catalog()
        registered = qh.register_cms_certificate(catalog, certificate)
        report = qh.cms_release_certification_report(registered)
        self.assertIn("optimizely-paas-cms12", report["certified_adapters"])
        self.assertFalse(report["certifications_complete"])
        self.assertFalse(report["enforcement_enabled"])
        enforced = copy.deepcopy(registered)
        enforced["certification_policy"] = {
            **enforced["certification_policy"],
            "require_all_profiles_for_release": True,
        }
        enforced_report = qh.cms_release_certification_report(enforced)
        self.assertTrue(enforced_report["enforcement_enabled"])
        self.assertFalse(enforced_report["certifications_complete"])
        stale = copy.deepcopy(certificate)
        stale["profile_digest"] = "cmsprofile-v1-" + "0" * 24
        stale = qh.seal_artifact({key: value for key, value in stale.items() if key != "content_digest"})
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_cms_certificate(stale)
        self.assertIn("stale", caught.exception.message)

    def test_certify_cms_cli_emits_and_registers_a_sanitized_certificate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            plan_path = root / "plan.json"
            handoff_path = root / "handoff.json"
            catalog_path = root / "cms-catalog.json"
            certificate_path = root / "certificate.json"
            plan_path.write_text(json.dumps(self.plan), encoding="utf-8")
            handoff_path.write_text(json.dumps(self.handoff), encoding="utf-8")
            catalog_path.write_text(json.dumps(qh.load_cms_catalog()), encoding="utf-8")
            with patch("qa_harness_lib.cli.print_json") as print_json:
                exit_code = qh.main(
                    [
                        "certify-cms",
                        "--plan",
                        str(plan_path),
                        "--handoff",
                        str(handoff_path),
                        "--catalog",
                        str(catalog_path),
                        "--out",
                        str(certificate_path),
                        "--register",
                    ]
                )
            self.assertEqual(qh.EXIT_OK, exit_code)
            response = print_json.call_args.args[0]
            self.assertTrue(response["registered"])
            certificate = json.loads(certificate_path.read_text(encoding="utf-8"))
            qh.validate_cms_certificate(certificate)
            registered = json.loads(catalog_path.read_text(encoding="utf-8"))
            self.assertEqual(
                [certificate["content_digest"]],
                [item["content_digest"] for item in registered["certifications"]],
            )

    def test_cms_catalog_check_defers_release_enforcement_until_policy_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalog_path = root / "cms-catalog.json"
            catalog = qh.load_cms_catalog()
            catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
            with patch("qa_harness_lib.cli.print_json") as print_json:
                exit_code = qh.main(
                    [
                        "cms-catalog-check",
                        "--catalog",
                        str(catalog_path),
                        "--require-certifications",
                    ]
                )
            self.assertEqual(qh.EXIT_OK, exit_code)
            response = print_json.call_args.args[0]
            self.assertFalse(response["enforcement_enabled"])
            self.assertFalse(response["certifications_complete"])

            enforced = copy.deepcopy(catalog)
            enforced["certification_policy"] = {
                **enforced["certification_policy"],
                "require_all_profiles_for_release": True,
            }
            catalog_path.write_text(json.dumps(enforced), encoding="utf-8")
            exit_code = qh.main(
                [
                    "cms-catalog-check",
                    "--catalog",
                    str(catalog_path),
                    "--require-certifications",
                ]
            )
            self.assertEqual(qh.EXIT_GATE, exit_code)

    def test_cms_finding_keys_include_adapter_and_scan_legacy_v6_identity(self) -> None:
        self.plan["contract"]["ticketing"] = copy.deepcopy(
            plan_fixture(mode="auto")["contract"]["ticketing"]
        )
        qh.validate_plan(self.plan)
        failing = handoff_fixture(agent="cms-author-a", role="cms-authoring", suffix="a")
        trace, evidence = cms_publish_trace_fixture(self.plan)
        failing["executions"][0]["cms_trace"] = trace
        failing["executions"][0]["evidence"].extend(evidence)
        identity = failing["findings"][0]["identity"]
        identity["cms_adapter_id"] = "optimizely-paas-cms12"
        qh.validate_handoff(failing, self.plan)
        triage = triage_fixture()
        triage["decisions"][0]["finding_key"] = qh.finding_key(identity)
        ledger = merge_run_fixture(self.plan, [("cms.json", failing)], triage)
        scan_plan = qh.build_scan_plan(self.plan, ledger)
        search_plan = scan_plan["searches"][0]
        self.assertIsNotNone(search_plan["legacy_tracking_key"])
        self.assertNotEqual(search_plan["tracking_key"], search_plan["legacy_tracking_key"])

        legacy_key = search_plan["legacy_tracking_key"]
        scan = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "tracker-scan",
            "run_id": self.plan["run_id"],
            "provider_field_validation": provider_field_validation_fixture(self.plan),
            "searches": [
                {
                    "tracking_key": search_plan["tracking_key"],
                    "legacy_tracking_key": legacy_key,
                    "performed": True,
                    "exact_title": search_plan["exact_title"],
                    "metadata_validation": "not-required",
                    "matches": [
                        {
                            "url": "https://github.com/example/web-app/issues/17",
                            "external_id": "17",
                            "state": "open",
                            "title": search_plan["exact_title"],
                            "key_match": False,
                            "legacy_key_match": True,
                            "title_match": True,
                            "observed_tracking_key": legacy_key,
                            "key_evidence": "The legacy v6 tracking key was observed.",
                            "screenshot_evidence_validation": "passed",
                            "screenshot_evidence": existing_screenshot_evidence(),
                        }
                    ],
                }
            ],
        }
        qh.validate_tracker_scan(scan, self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G025_LEGACY_CMS_MATCH_REVIEW_REQUIRED", manifest["entries"][0]["reason_codes"])

        mismatched_scan = copy.deepcopy(scan)
        mismatched_scan["searches"][0]["legacy_tracking_key"] = "qa-v1-" + "0" * 24
        mismatched_scan["searches"][0]["matches"] = []
        qh.validate_tracker_scan(mismatched_scan, self.plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.build_manifest(self.plan, ledger, mismatched_scan)
        self.assertIn("legacy key does not match", caught.exception.message)


if __name__ == "__main__":
    unittest.main()
