"""Screenshot file integrity, duplicate reconciliation, and sealed QA delivery."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.tickets.jira import jira_readback_fields
from qa_harness_lib.tickets.jira_attachment_files import (
    evidence_description, reconcile, stage_screenshots, verify_staged,
)
from qa_harness_lib.tickets.jira_attachments import (
    stage_action_screenshots, verify_action_screenshots,
)
from qa_harness_lib.tickets.jira_format import render_ticket
from scripts.tests.unit.harness_result_fixtures import (
    action_selection_fixture, handoff_fixture, materialize_capture_index_files,
    merge_run_fixture, triage_fixture,
)
from scripts.tests.unit.test_jira_ticketing import jira_fixture

ROOT = Path(__file__).resolve().parents[3]
PNG = b"\x89PNG\r\n\x1a\nsynthetic-unit-test-image"


def issue_attachments(bundle: dict) -> dict:
    return {"id": "1234", "key": "WEB-12", "fields": {"attachment": [
        {"id": str(700 + index), "filename": row["filename"],
         "size": row["size"], "mimeType": row["mime_type"]}
        for index, row in enumerate(bundle["files"])
    ]}}


def materialized_action(root: Path, *, reuse: bool = False) -> tuple:
    plan, _, scan, _ = jira_fixture("auto", screenshots=True)
    handoff = handoff_fixture()
    capture = handoff["capture_indexes"][0]
    old_index, old_sha = capture["content_digest"], capture["captures"][0]["sha256"]
    materialize_capture_index_files(capture, plan, root, "artifacts/a")
    handoff = json.loads(json.dumps(handoff).replace(old_index, capture["content_digest"])
                        .replace(old_sha, capture["captures"][0]["sha256"]))
    triage = triage_fixture()
    triage["decisions"][0]["ticket_target_id"] = plan["contract"]["ticketing"]["target"]["target_id"]
    ledger = merge_run_fixture(plan, [("functional.json", handoff)], triage)
    key = scan["searches"][0]["tracking_key"]
    if reuse:
        scan["searches"][0]["matches"] = [{
            "url": "https://example.atlassian.net/browse/WEB-12", "external_id": "WEB-12",
            "state": "open", "title": scan["searches"][0]["exact_title"], "key_match": True,
            "legacy_key_match": False, "title_match": True, "observed_tracking_key": key,
            "key_evidence": "connector:WEB-12:description", "requested_metadata_satisfied": True,
            "observed_metadata": {"labels": ["qa-team", key], "tags": []},
        }]
    manifest = qh.build_manifest(plan, ledger, scan)
    review = qh.build_developer_action_review(plan, ledger, manifest, scan)
    selection = action_selection_fixture(review, file=("Q1",))
    action = qh.build_ticket_action(plan, ledger, manifest, review, selection, key, scan)
    return plan, ledger, scan, manifest, review, selection, action


class JiraScreenshotFilesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "source.png").write_bytes(PNG)
        self.sources = [{"evidence_id": "evidence-1", "path": str(self.root / "source.png"),
                         "caption": "Synthetic screenshot for a unit test.", "redaction_status": "reviewed-safe"}]

    def stage(self) -> dict:
        return stage_screenshots(self.sources, self.root / "stage")

    def test_repeat_staging_keeps_identical_bytes_and_filename(self) -> None:
        first = self.stage()
        self.assertEqual(first, self.stage())
        self.assertEqual(PNG, Path(first["files"][0]["path"]).read_bytes())
        self.assertNotIn("source.png", first["files"][0]["filename"])

    def test_unreviewed_changed_oversize_and_disguised_files_are_rejected(self) -> None:
        for changed in ({"redaction_status": "not-reviewed"}, {"redaction_status": "blocked"},
                        {"sha256": "sha256:" + "0" * 64}, {"evidence_id": "../outside"}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                stage_screenshots([{**self.sources[0], **changed}], self.root / "stage")
        with self.assertRaises(ValueError):
            stage_screenshots(self.sources, self.root / "stage", max_bytes=2)
        (self.root / "source.png").write_bytes(b"<html>not an image</html>")
        with self.assertRaises(ValueError):
            self.stage()

    def test_paths_and_symlinks_cannot_escape_qa_artifacts_root(self) -> None:
        (self.root / "run").mkdir()
        (self.root / "run/link.png").symlink_to(self.root / "source.png")
        for path in ("../source.png", "link.png", str(self.root / "source.png")):
            with self.subTest(path=path), self.assertRaises(ValueError):
                stage_screenshots([{**self.sources[0], "path": path}], self.root / "stage", root=self.root / "run")

    def test_changed_staged_file_is_rejected_before_upload_or_verification(self) -> None:
        bundle = self.stage()
        Path(bundle["files"][0]["path"]).write_bytes(PNG + b"changed")
        with self.assertRaises(ValueError):
            verify_staged(bundle)
        with self.assertRaises(ValueError):
            reconcile(bundle, issue_attachments(bundle))

    def test_existing_upload_is_reused_and_duplicates_or_conflicts_hold(self) -> None:
        bundle = self.stage()
        issue = issue_attachments(bundle)
        result = reconcile(bundle, issue)
        self.assertTrue(result["complete"])
        self.assertEqual([], result["pending"])
        self.assertEqual("700", result["verified"][0]["attachment_id"])
        self.assertEqual(result, reconcile(bundle, issue))
        for change in ("duplicate", "size", "mime", "missing-field"):
            wrong = copy.deepcopy(issue)
            if change == "duplicate":
                wrong["fields"]["attachment"] *= 2
            elif change == "size":
                wrong["fields"]["attachment"][0]["size"] += 1
            elif change == "mime":
                wrong["fields"]["attachment"][0]["mimeType"] = "text/html"
            else:
                del wrong["fields"]["attachment"]
            with self.subTest(change=change), self.assertRaises(ValueError):
                reconcile(bundle, wrong)
        issue["fields"]["attachment"] = []
        self.assertFalse(reconcile(bundle, issue)["complete"])

    def test_description_update_preserves_media_and_all_other_sections(self) -> None:
        bundle = self.stage()
        description = render_ticket({"description": "Existing facts"})["description"]
        media = {"type": "mediaSingle", "content": [{"type": "media", "attrs": {"id": "existing-media"}}]}
        description["content"].insert(1, media)
        updated = evidence_description(description, bundle["files"])
        self.assertEqual(updated, evidence_description(updated, bundle["files"]))
        self.assertTrue(all(node in updated["content"] for node in description["content"]))
        self.assertEqual(len(description["content"]) + 1, len(updated["content"]))

    def test_standalone_cli_works_outside_checkout(self) -> None:
        shutil.copytree(ROOT / "skills/jira-ticket-creator", self.root / "copied-skill")
        (self.root / "sources.json").write_text(json.dumps(self.sources))
        completed = subprocess.run([
            sys.executable, "-I", "-B", str(self.root / "copied-skill/scripts/jira_attachments.py"),
            "prepare", "--sources", str(self.root / "sources.json"), "--stage-dir", str(self.root / "stage"),
            "--out", str(self.root / "bundle.json"),
        ], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual(self.stage(), json.loads((self.root / "bundle.json").read_text()))


class JiraScreenshotDeliveryTests(unittest.TestCase):
    def test_default_off_and_non_jira_contract_stays_unchanged(self) -> None:
        plan, _, _, manifest = jira_fixture()
        self.assertNotIn("jira_attachments", manifest["entries"][0])
        plan["contract"]["ticketing"]["jira_screenshots"] = "finding-evidence"
        del plan["contract"]["ticketing"]["target"]
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(plan)

    def test_manifest_review_and_file_action_bind_exact_screenshots(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            plan, ledger, scan, manifest, review, selection, action = materialized_action(Path(directory))
            expected = manifest["entries"][0]["jira_attachments"]
            self.assertEqual(expected, review["items"][0]["jira_attachments"])
            self.assertEqual(expected, action["provider_payload"]["jira_attachments"])
            self.assertIn(expected[0]["filename"], manifest["entries"][0]["body_markdown"])
            changed = copy.deepcopy(action)
            changed["provider_payload"]["jira_attachments"][0]["path"] = "unrelated.png"
            changed = qh.seal_artifact(changed)
            with self.assertRaises(qh.HarnessError):
                qh.validate_ticket_action(changed, plan=plan, ledger=ledger, manifest=manifest,
                                          review=review, selection=selection, scan=scan,
                                          tracking_key=action["tracking_key"])

    def test_create_and_reuse_require_all_attachment_receipts(self) -> None:
        for reuse in (False, True):
            with self.subTest(reuse=reuse), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                plan, ledger, scan, manifest, _, _, action = materialized_action(root, reuse=reuse)
                payload = action["provider_payload"]
                bundle = stage_action_screenshots(payload, root, root / "stage")
                issue = issue_attachments(bundle)
                if not reuse:
                    issue["fields"].update(payload["jira_fields"])
                receipts = verify_action_screenshots(payload, bundle, issue)
                record = {"tracking_key": payload["tracking_key"], "ticket_action_digest": qh.document_digest(action),
                          "status": "reused" if reuse else "created", "verified": True,
                          "url": "https://example.atlassian.net/browse/WEB-12", "external_id": "WEB-12", "jira_issue_id": "1234"}
                if not reuse:
                    record.update(applied_labels=issue["fields"]["labels"],
                                  verified_fields=jira_readback_fields(payload["jira_fields"], issue),
                                  field_verification_evidence="unit-test:issue-read-back")
                authority = {"authorized_actions": {payload["tracking_key"]: "FILE"},
                             "authorized_ticket_action_digests": {payload["tracking_key"]: qh.document_digest(action)}}
                with self.assertRaises(qh.HarnessError):
                    qh.record_ticket_result(plan, ledger, manifest, scan, None, record, **authority)
                record["jira_attachment_receipts"] = receipts
                results, _ = qh.record_ticket_result(plan, ledger, manifest, scan, None, record, **authority)
                _, status = qh.record_ticket_result(plan, ledger, manifest, scan, results, record, **authority)
                self.assertEqual("unchanged", status)
                issue["fields"]["attachment"] = []
                with self.assertRaises(qh.HarnessError):
                    verify_action_screenshots(payload, bundle, issue)

    def test_cli_stages_and_verifies_complete_ticket_and_rejects_changed_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            *_, action = materialized_action(root)
            (root / "action.json").write_text(json.dumps(action))
            base = [sys.executable, "-B", str(ROOT / "scripts/qa_harness.py")]
            result = subprocess.run(base + ["jira-stage-screenshots", "--ticket-action", str(root / "action.json"),
                "--artifacts-root", str(root), "--stage-dir", str(root / "stage"), "--out", str(root / "bundle.json")],
                capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            bundle = json.loads((root / "bundle.json").read_text())
            issue = issue_attachments(bundle)
            issue["fields"].update(action["provider_payload"]["jira_fields"])
            (root / "issue.json").write_text(json.dumps(issue))
            argv = base + ["jira-verify", "--ticket-action", str(root / "action.json"), "--issue", str(root / "issue.json"),
                "--attachment-bundle", str(root / "bundle.json"), "--evidence", "unit-test:read-back", "--out", str(root / "result.json")]
            result = subprocess.run(argv, capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(1, len(json.loads((root / "result.json").read_text())["jira_attachment_receipts"]))
            Path(bundle["files"][0]["path"]).write_bytes(PNG)
            self.assertNotEqual(0, subprocess.run(argv, capture_output=True, text=True).returncode)


if __name__ == "__main__":
    unittest.main()
