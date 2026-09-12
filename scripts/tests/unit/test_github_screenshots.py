"""GitHub screenshot authority, receipt integrity, and uncertain-write reconciliation."""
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
from qa_harness_lib.tickets.github_attachments import (
    append_screenshots, image_reference, stage_action_screenshots, verify_action_screenshots,
)
from qa_harness_lib.tickets.github_delivery import publish
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    action_selection_fixture, handoff_fixture, materialize_capture_index_files,
    merge_run_fixture, scan_fixture, triage_fixture,
)


def github_action(root: Path) -> tuple:
    plan = plan_fixture(mode="auto")
    plan["contract"]["ticketing"].update(github_screenshots="finding-evidence", requested_labels=["bug"])
    handoff = handoff_fixture()
    capture = handoff["capture_indexes"][0]
    old_index, old_sha = capture["content_digest"], capture["captures"][0]["sha256"]
    materialize_capture_index_files(capture, plan, root, "artifacts/a")
    handoff = json.loads(json.dumps(handoff).replace(old_index, capture["content_digest"])
                        .replace(old_sha, capture["captures"][0]["sha256"]))
    ledger = merge_run_fixture(plan, [("functional.json", handoff)], triage_fixture())
    scan = scan_fixture(plan)
    scan["searches"][0]["metadata_validation"] = "passed"
    manifest = qh.build_manifest(plan, ledger, scan)
    review = qh.build_developer_action_review(plan, ledger, manifest, scan)
    selection = qh.build_intake_action_selection(plan, ledger, manifest, review, scan)
    key = manifest["entries"][0]["tracking_key"]
    action = qh.build_ticket_action(plan, ledger, manifest, review, selection, key, scan)
    return plan, ledger, scan, manifest, review, selection, action


class FakeGitHub:
    """A saved remote model: writes replace local refs exactly as gh does."""
    def __init__(self):
        self.saved = None
        self.writes = []
        self.uploads = []
        self.uncertain = False
        self.fail_read = False
        self.edit_drift = False
        self.upload_limit = None

    def run(self, argv, *, cwd=None):
        if "--help" in argv:
            return subprocess.CompletedProcess(argv, 0, "--attach", "")
        self.writes.append(argv)
        body = Path(argv[argv.index("--body-file") + 1]).read_text()
        if self.uncertain:
            raise subprocess.TimeoutExpired(argv, 1)
        for i, flag in enumerate(argv):
            if flag == "--attach":
                if self.upload_limit is not None and len(self.uploads) >= self.upload_limit:
                    continue
                self.uploads.append(argv[i+1])
                body = body.replace(argv[i+1], f"https://github.com/user-attachments/assets/00000000-0000-0000-0000-{len(self.uploads):012d}")
        if self.saved is None:
            self.saved = {"number": 17, "url": "https://github.com/example/web-app/issues/17",
                          "state": "OPEN", "title": argv[argv.index("--title")+1],
                          "labels": [{"name": "bug"}]}
        self.saved["body"] = body
        return subprocess.CompletedProcess(argv, 0, self.saved["url"], "")

    def json(self, argv):
        if argv[0] == "repo":
            return {"nameWithOwner": "example/web-app", "hasIssuesEnabled": True, "viewerPermission": "WRITE"}
        if argv[0] == "label":
            return [{"name": "bug"}]
        return [copy.deepcopy(self.saved)] if self.saved else []

    def issue(self, repo, url):
        if self.fail_read:
            raise OSError("simulated transport failure")
        return copy.deepcopy(self.saved)


class GitHubScreenshotsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.plan, self.ledger, self.scan, self.manifest, self.review, self.selection, self.action = github_action(self.root)
        self.bundle = stage_action_screenshots(self.action["provider_payload"], self.root, self.root / "stage")
        self.client = FakeGitHub()

    def publish(self, action=None, bundle=None):
        return publish(action or self.action, bundle or self.bundle, self.root / "state.json",
                       client=self.client, revalidate=lambda: None)

    def test_intake_selects_only_ready_file_with_no_implicit_fix(self):
        self.assertEqual({self.action["tracking_key"]: "FILE"}, qh.selected_actions_by_tracking(self.selection))
        self.assertEqual("intake", self.selection["authorization"]["source"])
        qh.validate_action_selection(self.selection, self.review, plan=self.plan, ledger=self.ledger,
                                     manifest=self.manifest, scan=self.scan)
        for mode in ("off", "draft"):
            plan = copy.deepcopy(self.plan)
            plan["contract"]["ticketing"]["mode"] = mode
            with self.assertRaises(qh.HarnessError):
                qh.build_intake_action_selection(plan, self.ledger, self.manifest, self.review, self.scan)
        manual = action_selection_fixture(self.review)
        self.assertNotIn("FILE", qh.selected_actions_by_tracking(manual).values())

    def test_changed_review_and_removed_azure_payloads_reject_stale_selection(self):
        for field, value in (("schema_version", "browser-qa-action-selection/v1"),
                             ("authorization", {"source": "intake", "reference": "forged"})):
            changed = {**self.selection, field: value}
            with self.assertRaises(qh.HarnessError):
                qh.validate_action_selection(changed, self.review, plan=self.plan, ledger=self.ledger,
                                             manifest=self.manifest, scan=self.scan)
        for field in ("body_html", "azure_fields", "requested_tags"):
            changed = copy.deepcopy(self.action)
            changed["provider_payload"][field] = {}
            changed = qh.seal_artifact(changed)
            with self.assertRaises(qh.HarnessError):
                qh.validate_ticket_action(changed, plan=self.plan, ledger=self.ledger, manifest=self.manifest,
                    review=self.review, selection=self.selection, scan=self.scan, tracking_key=changed["tracking_key"])

    def test_provider_switches_are_exclusive_and_default_off(self):
        plan = plan_fixture()
        self.assertNotIn("github_screenshots", plan["contract"]["ticketing"])
        for target in ({"target_id": "old", "provider": "azure"}, [plan["contract"]["ticketing"]["target"]]):
            changed = copy.deepcopy(plan)
            changed["contract"]["ticketing"]["target"] = target
            changed["contract"]["ticketing"]["github_screenshots"] = "finding-evidence"
            with self.assertRaises(qh.HarnessError):
                qh.validate_plan(changed)
        plan["contract"]["ticketing"]["jira_screenshots"] = "finding-evidence"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(plan)

    def test_review_action_and_receipt_bind_each_image(self):
        expected = self.manifest["entries"][0]["github_attachments"]
        self.assertEqual(expected, self.review["items"][0]["github_attachments"])
        self.assertEqual(expected, self.action["provider_payload"]["github_attachments"])
        result, issue = self.publish()
        self.assertEqual("created", result["status"])
        self.assertEqual(5, sum(line.startswith("## ") for line in issue["body"].splitlines()))
        authority = {"authorized_actions": qh.selected_actions_by_tracking(self.selection),
                     "authorized_ticket_action_digests": {self.action["tracking_key"]: qh.document_digest(self.action)}}
        qh.record_ticket_result(self.plan, self.ledger, self.manifest, self.scan, None, result, **authority)
        for receipts in ([], [{**result["github_attachment_receipts"][0], "sha256": "sha256:" + "0" * 64}]):
            with self.assertRaises(qh.HarnessError):
                qh.record_ticket_result(self.plan, self.ledger, self.manifest, self.scan, None,
                                       {**result, "github_attachment_receipts": receipts}, **authority)

    def test_repeat_reconciliation_and_reuse_upload_only_new_image(self):
        first, issue = self.publish()
        second, _ = self.publish()
        self.assertEqual(first, second)
        self.assertEqual(1, len(self.client.writes))
        source = self.root / "extra.png"
        source.write_bytes(Path(self.bundle["files"][0]["path"]).read_bytes() + b"second-unit-image")
        from qa_harness_lib.tickets.jira_attachment_files import stage_screenshots
        extra = stage_screenshots([{"evidence_id": "extra", "path": str(source), "caption": "Second synthetic test view",
                                    "redaction_status": "reviewed-safe"}], self.root / "stage")["files"][0]
        bundle = copy.deepcopy(self.bundle)
        bundle["files"].append(extra)
        action = copy.deepcopy(self.action)
        action["provider_operation"] = "reuse"
        action["provider_payload"].update(external_id="17", url=issue["url"])
        action["provider_payload"]["github_attachments"].append(extra)
        baseline = issue["body"]
        added, updated = self.publish(action, bundle)
        self.assertEqual("reused", added["status"])
        self.assertTrue(updated["body"].startswith(baseline))
        self.assertEqual(issue["labels"], updated["labels"])
        self.publish(action, bundle)
        self.assertEqual(2, len(self.client.writes))
        self.assertEqual(2, len(self.client.uploads))

    def test_partial_upload_persists_verified_image_and_reconciles_without_resending(self):
        from qa_harness_lib.tickets.jira_attachment_files import stage_screenshots

        source = self.root / "extra.png"
        source.write_bytes(Path(self.bundle["files"][0]["path"]).read_bytes() + b"second-unit-image")
        extra = stage_screenshots([{"evidence_id": "extra", "path": str(source), "caption": "Second test view",
                                    "redaction_status": "reviewed-safe"}], self.root / "stage")["files"][0]
        self.bundle["files"].append(extra)
        payload = self.action["provider_payload"]
        payload["github_attachments"].append(extra)
        payload["body_markdown"] = append_screenshots(payload["body_markdown"], [extra])
        self.client.upload_limit = 1
        first, _ = self.publish()
        self.assertEqual("partial", first["status"])
        self.assertEqual(1, len(first["github_attachment_receipts"]))
        state = json.loads((self.root / "state.json").read_text())
        self.assertEqual(first["url"], state["issue_url"])
        self.assertEqual(1, len(state["images"]))
        second, _ = self.publish()
        self.assertEqual("partial", second["status"])
        self.assertEqual(1, len(self.client.writes))
        self.client.saved["body"] = self.client.saved["body"].replace(
            image_reference(extra), image_reference(extra, "https://github.com/user-attachments/assets/00000000-0000-0000-0000-000000000002"))
        complete, _ = self.publish()
        self.assertTrue(complete["verified"])
        self.assertEqual(2, len(complete["github_attachment_receipts"]))
        self.assertEqual(1, len(self.client.writes))

    def test_final_report_retains_selected_images_and_saved_verification(self):
        from qa_harness_lib.tickets.readiness import build_finding_readiness
        from qa_harness_lib.execution.result_handoff import build_result_handoff

        result, _ = self.publish()
        for receipts in (result["github_attachment_receipts"], []):
            record = {**result, "github_attachment_receipts": receipts}
            if not receipts:
                record.update(status="partial", verified=False, message="Screenshot read-back was unavailable")
            readiness = build_finding_readiness(self.plan, self.ledger, self.manifest, self.scan,
                                                results={"results": [record]})
            report = build_result_handoff(self.plan, self.ledger, readiness)
            image = self.action["provider_payload"]["github_attachments"][0]
            self.assertIn(image["sha256"], report["markdown"])
            self.assertIn(image["filename"], report["markdown"])
            self.assertIn("github-body" if receipts else "Missing or unverified", report["markdown"])

    def test_uncertain_create_never_repeats_write(self):
        self.client.uncertain = True
        first, _ = self.publish()
        self.assertEqual("failed", first["status"])
        second, _ = self.publish()
        self.assertIn("uncertain", second["message"])
        self.assertEqual(1, len(self.client.writes))

    def test_known_issue_read_failure_is_partial_and_retains_identity(self):
        first, _ = self.publish()
        self.client.fail_read = True
        second, _ = self.publish()
        self.assertEqual("partial", second["status"])
        self.assertEqual(first["url"], second["url"])
        self.assertEqual(1, len(self.client.writes))

    def test_changed_or_missing_files_fail_before_writing(self):
        image = Path(self.bundle["files"][0]["path"])
        image.write_bytes(b"altered")
        with self.assertRaises(qh.HarnessError):
            self.publish()
        image.unlink()
        with self.assertRaises(qh.HarnessError):
            self.publish()
        self.assertFalse(self.client.writes)

    def test_saved_content_changes_and_local_refs_are_not_verified(self):
        _, issue = self.publish()
        for body in (issue["body"] + "unexpected edit", self.action["provider_payload"]["body_markdown"]):
            with self.assertRaises(qh.HarnessError):
                verify_action_screenshots(self.action["provider_payload"], self.bundle, {**issue, "body": body},
                    expected_body=self.action["provider_payload"]["body_markdown"])


if __name__ == "__main__":
    unittest.main()
