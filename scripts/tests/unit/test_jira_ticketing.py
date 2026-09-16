"""Jira destination/metadata, sealed filing, and real read-back contract tests."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.tickets.jira import (
    field_format, jira_readback_fields, jira_summary_query, parse_jira_url,
    resolve_jira_target, validate_field_value, validate_jira_metadata,
)
from qa_harness_lib.tickets.readiness import build_finding_readiness
from qa_harness_lib.tickets.jira_format import plain_text
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    action_selection_fixture, handoff_fixture, merge_run_fixture, triage_fixture,
)

URL = "https://example.atlassian.net/jira/software/c/projects/WEB/boards/42/backlog"


def jira_metadata() -> dict:
    fields = []
    for field_id, name, kind, required in (
        ("project", "Project", "project", True), ("issuetype", "Issue Type", "issuetype", True),
        ("summary", "Summary", "string", True), ("description", "Description", "string", False),
        ("labels", "Labels", "array", False),
        ("customfield_101", "Steps to Reproduce", "string", False),
        ("customfield_102", "Expected Results", "string", False),
        ("customfield_103", "Actual Results", "string", False),
        ("customfield_104", "Project Environment", "option", True),
    ):
        row = {"fieldId": field_id, "name": name, "schema": {"type": kind}, "required": required, "operations": ["set"]}
        if field_id == "labels":
            row["schema"]["items"] = "string"
        if field_id in {"customfield_101", "customfield_102", "customfield_103"}:
            row["schema"]["custom"] = "com.atlassian.jira.plugin.system.customfieldtypes:textarea"
        if field_id == "customfield_104":
            row["allowedValues"] = [{"id": "200", "value": "QA"}, {"id": "201", "value": "Production"}]
        fields.append(row)
    return {
        "complete": True, "site_url": "https://example.atlassian.net",
        "cloud_id": "00000000-0000-0000-0000-000000000001",
        "project_id": "100", "project_key": "WEB", "issue_type_id": "1", "issue_type_name": "Bug",
        "fields": fields, "field_values": {"customfield_104": {"id": "200"}},
        "board": {"id": "42", "project_keys": ["WEB"]},
    }


def jira_fixture(mode: str = "draft", *, screenshots: bool = False) -> tuple[dict, dict, dict, dict]:
    metadata = jira_metadata()
    target = resolve_jira_target(URL, metadata)
    plan = plan_fixture(mode=mode)
    plan["contract"]["ticketing"]["target"] = target
    plan["contract"]["ticketing"]["requested_labels"] = ["qa-team"]
    if screenshots:
        plan["contract"]["ticketing"]["jira_screenshots"] = "finding-evidence"
    qh.validate_plan(plan)
    triage = triage_fixture()
    triage["decisions"][0]["ticket_target_id"] = target["target_id"]
    ledger = merge_run_fixture(plan, [("functional.json", handoff_fixture())], triage)
    entry = ledger["findings"][0]
    required = qh.required_provider_fields(target)
    types = {row["fieldId"]: field_format(row) for row in metadata["fields"]}
    scan = {
        "schema_version": qh.SCHEMA_VERSION, "kind": "tracker-scan", "run_id": plan["run_id"],
        "provider_field_validation": {
            "status": "passed", "required_fields": required,
            "observed_fields": [{"reference_name": key, "data_type": types[key], "read_only": False} for key in required],
            "evidence": "connector:create-metadata:WEB:Bug", "metadata_complete": True,
            "create_metadata": metadata["fields"],
        },
        "searches": [{"tracking_key": qh.tracking_key(target, entry["finding_key"]), "legacy_tracking_key": None,
                      "performed": True, "exact_title": entry["title"], "metadata_validation": "passed", "matches": []}],
    }
    qh.validate_tracker_scan(scan, plan)
    manifest = qh.build_manifest(plan, ledger, scan)
    qh.validate_manifest(manifest, plan, ledger, scan)
    return plan, ledger, scan, manifest


class JiraTicketTests(unittest.TestCase):
    def test_equivalent_links_keep_tracking_identity(self) -> None:
        board = resolve_jira_target(URL, jira_metadata())
        project = resolve_jira_target("https://example.atlassian.net/projects/WEB", jira_metadata())
        self.assertEqual(qh.canonical_ticket_target(board), qh.canonical_ticket_target(project))
        self.assertEqual({"field_id": "customfield_103", "format": "adf"}, board["field_map"]["actual_behavior"])
        self.assertNotIn("system_information", board["field_map"])
        legacy = parse_jira_url("https://example.atlassian.net/secure/RapidBoard.jspa?rapidView=42")
        self.assertEqual("42", legacy["board_id"])

    def test_bug_field_contract_uses_live_metadata_for_each_project(self) -> None:
        metadata = jira_metadata()
        metadata.update(project_id="900", project_key="MOBILE")
        metadata["board"] = {"id": "84", "project_keys": ["MOBILE"]}
        replacements = {
            "customfield_101": "customfield_901",
            "customfield_102": "customfield_902",
            "customfield_103": "customfield_903",
            "customfield_104": "customfield_904",
        }
        for field in metadata["fields"]:
            field["fieldId"] = replacements.get(field["fieldId"], field["fieldId"])
        metadata["fields"].append({
            "fieldId": "customfield_905", "name": "System Information",
            "schema": {"type": "string"}, "required": False, "operations": ["set"],
        })
        metadata["field_values"] = {"customfield_904": {"id": "200"}}

        target = resolve_jira_target(
            "https://example.atlassian.net/jira/software/c/projects/MOBILE/boards/84/backlog",
            metadata,
        )

        self.assertEqual("MOBILE", target["project_key"])
        self.assertEqual({
            "steps_to_reproduce": {"field_id": "customfield_901", "format": "adf"},
            "expected_behavior": {"field_id": "customfield_902", "format": "adf"},
            "actual_behavior": {"field_id": "customfield_903", "format": "adf"},
            "system_information": {"field_id": "customfield_905", "format": "string"},
        }, target["field_map"])

    def test_bad_or_ambiguous_destinations(self) -> None:
        for url in ("https://example.atlassian.net/", "http://example.atlassian.net/projects/WEB", "https://evil.test/projects/WEB", "https://user@example.atlassian.net/projects/WEB", "https://example.atlassian.net/projects/OTHER"):
            with self.subTest(url=url), self.assertRaises(qh.HarnessError):
                resolve_jira_target(url, jira_metadata())
        metadata = jira_metadata()
        metadata["board"]["project_keys"] = ["WEB", "OTHER"]
        with self.assertRaises(qh.HarnessError):
            resolve_jira_target("https://example.atlassian.net/jira/boards/42", metadata)

    def test_metadata_missing_required_value_wrong_type_and_duplicate_names(self) -> None:
        for mutate in (
            lambda x: x.update(complete=False),
            lambda x: x.update(field_values={}),
            lambda x: x["field_values"].update(customfield_104={"id": "999"}),
            lambda x: x["fields"][5].update(operations=[]),
            lambda x: x["fields"].append({**x["fields"][5], "fieldId": "customfield_999"}),
        ):
            metadata = jira_metadata()
            mutate(metadata)
            with self.assertRaises(qh.HarnessError):
                resolve_jira_target(URL, metadata)

    def test_review_contains_native_fields_and_system_information(self) -> None:
        plan, ledger, scan, manifest = jira_fixture()
        entry = manifest["entries"][0]
        fields = entry["jira_fields"]
        description = json.dumps(fields["description"])
        self.assertIn("System Information", description)
        self.assertIn("Viewport", description)
        self.assertIn("OS", description)
        self.assertEqual("- " + ledger["findings"][0]["expected_observations"][0], plain_text(fields["customfield_102"]))
        self.assertIn(entry["tracking_key"], fields["labels"])
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        self.assertEqual(fields, review["items"][0]["ticket_draft"]["fields"])
        self.assertEqual("jira-ticket-creator", build_finding_readiness(plan, ledger, manifest, scan)[0]["ticket_draft"]["skill"])

    def test_only_selected_file_payload_is_authorized(self) -> None:
        plan, ledger, scan, manifest = jira_fixture()
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        key = manifest["entries"][0]["tracking_key"]
        with self.assertRaises(qh.HarnessError):
            qh.build_ticket_action(plan, ledger, manifest, review, action_selection_fixture(review), key, scan)
        action = qh.build_ticket_action(plan, ledger, manifest, review, action_selection_fixture(review, file=("Q1",)), key, scan)
        self.assertEqual("create", action["provider_operation"])
        self.assertEqual(manifest["entries"][0]["jira_fields"], action["provider_payload"]["jira_fields"])
        self.assertEqual("hold-uncertain-create-until-reconciled", action["provider_payload"]["retry_policy"]["no_exact_key_after_search"])
        corrupted = copy.deepcopy(manifest)
        corrupted["entries"][0]["jira_fields"]["customfield_102"] = {
            "type": "doc", "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Changed expectation"}]}],
        }
        corrupted = qh.seal_artifact(corrupted)
        with self.assertRaises(qh.HarnessError):
            qh.validate_manifest(corrupted, plan, ledger, scan)

    def test_unverified_metadata_blocks_filing(self) -> None:
        plan, ledger, scan, _ = jira_fixture()
        scan["provider_field_validation"]["status"] = "failed"
        manifest = qh.build_manifest(plan, ledger, scan)
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G022_PROVIDER_FIELD_VALIDATION_FAILED", manifest["entries"][0]["reason_codes"])
        with self.assertRaises(qh.HarnessError):
            validate_jira_metadata(plan["contract"]["ticketing"]["target"], [])

    def test_readback_requires_fields_project_and_numeric_id(self) -> None:
        plan, ledger, scan, manifest = jira_fixture()
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = action_selection_fixture(review, file=("Q1",))
        key = manifest["entries"][0]["tracking_key"]
        action = qh.build_ticket_action(plan, ledger, manifest, review, selection, key, scan)
        fields = action["provider_payload"]["jira_fields"]
        issue = {"id": "1234", "key": "WEB-12", "fields": copy.deepcopy(fields)}
        issue["fields"]["project"]["key"] = "WEB"
        record = {"tracking_key": key, "status": "created", "verified": True,
                  "ticket_action_digest": qh.document_digest(action), "url": "https://example.atlassian.net/browse/WEB-12",
                  "external_id": "WEB-12", "jira_issue_id": "1234", "applied_labels": fields["labels"],
                  "verified_fields": jira_readback_fields(fields, issue), "field_verification_evidence": "connector:WEB-12"}
        qh.validate_ticket_record_against_manifest(record, manifest, "$", authorized_action="FILE")
        for changed in ({"external_id": "OTHER-12"}, {"jira_issue_id": None}, {"verified_fields": []}):
            with self.subTest(changed=changed), self.assertRaises(qh.HarnessError):
                qh.validate_ticket_record_against_manifest({**record, **changed}, manifest, "$", authorized_action="FILE")
        issue["fields"]["customfield_103"] = {"type": "doc", "version": 1, "content": []}
        with self.assertRaises(qh.HarnessError):
            jira_readback_fields(fields, issue)

    def test_optional_screen_metadata_and_off_mode(self) -> None:
        plan, ledger, scan, _ = jira_fixture()
        profile = plan["contract"]["browser_profiles"][0]
        profile.update(screen={"width": 1920, "height": 1080}, os_release="test-release", system_info_source="observed:test-runtime")
        qh.validate_plan(plan)
        lines, _ = qh.ticket_context(plan, ledger["findings"][0])
        text = "\n".join(lines)
        self.assertIn("screen 1920x1080 CSS pixels", text)
        self.assertIn("viewport", text)
        profile["screen"]["width"] = -1
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(plan)
        plan, ledger, scan, manifest = jira_fixture("off")
        self.assertNotIn("jira_fields", manifest["entries"][0])
        self.assertIsNone(manifest["entries"][0]["body_markdown"])

    def test_jira_target_cli(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, output = root / "metadata.json", root / "target.json"
            source.write_text(json.dumps(jira_metadata()))
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve().parents[2] / "qa_harness.py"), "jira-target", "--url", URL, "--metadata", str(source), "--out", str(output)], capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual("WEB", json.loads(output.read_text())["project_key"])

    def test_live_metadata_issue_type_selector_and_display_identity(self) -> None:
        metadata = jira_metadata()
        metadata["fields"][1].update(operations=[], allowedValues=[{"id": "1", "name": "Bug"}])
        self.assertEqual("1", resolve_jira_target(URL, metadata)["issue_type_id"])
        metadata["fields"][1]["allowedValues"][0]["name"] = "Task"
        with self.assertRaises(qh.HarnessError):
            resolve_jira_target(URL, metadata)
        metadata["fields"][1]["allowedValues"] = []
        with self.assertRaises(qh.HarnessError):
            resolve_jira_target(URL, metadata)

    def test_generated_schemas_array_values_and_native_fallback(self) -> None:
        metadata = jira_metadata()
        metadata["fields"] = [row for row in metadata["fields"] if row["fieldId"] not in {"customfield_101", "customfield_102", "customfield_103"}]
        self.assertEqual({}, resolve_jira_target(URL, metadata)["field_map"])
        for mutate in (
            lambda x: x["fields"][2]["schema"].update(type="number"),
            lambda x: x["fields"][4]["schema"].update(items="number"),
            lambda x: x.update(field_map={"typo": "customfield_101"}),
            lambda x: x["fields"][0].update(allowedValues=[{"id": "100", "key": "OTHER"}]),
        ):
            metadata = jira_metadata()
            mutate(metadata)
            with self.subTest(mutate=mutate), self.assertRaises(qh.HarnessError):
                resolve_jira_target(URL, metadata)
        array = {"schema": {"type": "array", "items": "component"}, "allowedValues": [{"id": "100", "name": "Web"}]}
        validate_field_value([{"id": "100"}], array, "test")
        for invalid in (["Web"], [{"id": "999"}], [True]):
            with self.assertRaises(qh.HarnessError):
                validate_field_value(invalid, array, "test")
        self.assertEqual(qh.document_digest([{"id": "100"}]), jira_readback_fields(
            {"components": [{"id": "100"}]}, {"fields": {"components": [{"id": "100", "name": "Web"}]}}
        )[0]["content_digest"])

    def test_jql_quotes_untrusted_titles_and_plan_labels(self) -> None:
        title = '[QA] "hello" OR project = OTHER \\ *'
        query = jira_summary_query("100", title)
        self.assertTrue(query.startswith("project = 100 AND summary ~ "))
        phrase = json.loads(query.split(" ~ ", 1)[1])
        self.assertIn(r'\[QA\]', phrase)
        self.assertIn(r'\"hello\"', phrase)
        plan, ledger, _, _ = jira_fixture()
        search = qh.build_scan_plan(plan, ledger)["searches"][0]
        self.assertIn('AND labels = "qa-v1-', search["tracking_key_query"])
        self.assertIsNone(search["legacy_tracking_key"])
        plan["contract"]["ticketing"]["requested_labels"] = ["QA Team"]
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(plan)

    def test_exact_key_reuse_is_read_only_and_conflicts_hold(self) -> None:
        plan, ledger, scan, manifest = jira_fixture("auto")
        key = manifest["entries"][0]["tracking_key"]
        match = {"url": "https://example.atlassian.net/browse/WEB-12", "external_id": "WEB-12",
                 "state": "open", "title": scan["searches"][0]["exact_title"], "key_match": True,
                 "legacy_key_match": False, "title_match": True, "observed_tracking_key": key,
                 "key_evidence": "connector:WEB-12:description", "requested_metadata_satisfied": True,
                 "observed_metadata": {"labels": ["qa-team", key]}}
        scan["searches"][0]["matches"] = [match]
        manifest = qh.build_manifest(plan, ledger, scan)
        self.assertEqual("reuse", manifest["entries"][0]["operation"])
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        action = qh.build_ticket_action(plan, ledger, manifest, review, action_selection_fixture(review, file=("Q1",)), key, scan)
        self.assertNotIn("jira_fields", action["provider_payload"])
        self.assertEqual("jira-ticket-creator", action["provider_payload"]["creator_skill"])
        self.assertEqual("WEB-12", action["provider_payload"]["external_id"])
        for changed in ({"state": "closed"}, {"key_match": False, "observed_tracking_key": None, "key_evidence": None}, {"requested_metadata_satisfied": False}):
            scan["searches"][0]["matches"] = [{**match, **changed}]
            with self.subTest(changed=changed):
                self.assertEqual("hold", qh.build_manifest(plan, ledger, scan)["entries"][0]["operation"])

    def test_verify_cli_and_idempotent_result_recording(self) -> None:
        plan, ledger, scan, manifest = jira_fixture()
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        key = manifest["entries"][0]["tracking_key"]
        action = qh.build_ticket_action(plan, ledger, manifest, review, action_selection_fixture(review, file=("Q1",)), key, scan)
        issue = {"id": "1234", "key": "WEB-12", "fields": copy.deepcopy(action["provider_payload"]["jira_fields"])}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "action.json").write_text(json.dumps(action))
            (root / "issue.json").write_text(json.dumps(issue))
            argv = [sys.executable, "-B", str(Path(__file__).resolve().parents[2] / "qa_harness.py"), "jira-verify", "--ticket-action", str(root / "action.json"), "--issue", str(root / "issue.json"), "--evidence", "connector:WEB-12", "--out", str(root / "result.json")]
            completed = subprocess.run(argv, capture_output=True, text=True)
            self.assertEqual(0, completed.returncode, completed.stderr)
            record = json.loads((root / "result.json").read_text())
            authority = {"authorized_actions": {key: "FILE"}, "authorized_ticket_action_digests": {key: qh.document_digest(action)}}
            results, _ = qh.record_ticket_result(plan, ledger, manifest, scan, None, record, **authority)
            repeated, status = qh.record_ticket_result(plan, ledger, manifest, scan, results, record, **authority)
            self.assertEqual("unchanged", status)
            self.assertEqual(results, repeated)
            with self.assertRaises(qh.HarnessError):
                qh.record_ticket_result(plan, ledger, manifest, scan, results, {**record, "jira_issue_id": "9999"}, **authority)
            issue["id"] = "not-numeric"
            (root / "issue.json").write_text(json.dumps(issue))
            self.assertNotEqual(0, subprocess.run(argv, capture_output=True, text=True).returncode)


if __name__ == "__main__":
    unittest.main()
