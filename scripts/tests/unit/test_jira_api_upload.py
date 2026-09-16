"""REST multipart transport, durable upload recovery, and current QA authorization."""
from __future__ import annotations

import copy
import fcntl
from email.parser import BytesParser
from email.policy import default
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import urllib.error

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from qa_harness_lib.tickets.jira_attachment_api import JiraApi, JiraApiError, NoRedirect
from qa_harness_lib.tickets.jira_attachment_transport import binding, main, upload, upload_state
from qa_harness_lib.tickets.jira_attachment_files import stage_screenshots
from qa_harness_lib.cli.commands import _jira_upload_screenshots
from qa_harness_lib.core import HarnessError
from qa_harness_lib.tickets.jira_attachments import stage_action_screenshots
from qa_harness_lib.tickets.jira_upload import upload_action_screenshots
from scripts.tests.unit.test_jira_attachments import materialized_action

ROOT = Path(__file__).resolve().parents[3]
PNG = b"\x89PNG\r\n\x1a\nsynthetic-api-transport-test"
IDENTITY = {"site": "https://example.atlassian.net", "issue_key": "WEB-12", "issue_id": "1234",
            "project_id": "100", "issue_type_id": "1", "tracking_key": "qa-test-key",
            "cloud_id": None, "required_labels": ["qa-team"]}


class ResponseOpener:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.requests = []

    def open(self, request, timeout):
        self.requests.append(request)
        result = self.responses.pop(0)
        if isinstance(result, Exception):
            raise result
        return io.BytesIO(json.dumps(result).encode())


class FakeJira:
    def __init__(self, state):
        self.state = state
        self.limit = 1024 * 1024
        self.mode = "success"
        self.posts = []
        self.issue = {"id": "1234", "key": "WEB-12", "fields": {
            "project": {"id": "100"}, "issuetype": {"id": "1"}, "attachment": [],
            "labels": ["qa-team", "qa-test-key"], "description": "Tracking key: qa-test-key",
            "status": {"statusCategory": {"key": "new"}},
        }}

    def authenticate(self):
        pass

    def read_issue(self, issue_id, fields):
        if self.mode == "readback-fails" and self.posts:
            raise JiraApiError("Read-back unavailable")
        return copy.deepcopy(self.issue)

    def upload_limit(self, issue_id):
        if self.mode == "permission-denied":
            raise JiraApiError("No attachment permission")
        return self.limit

    def upload_image(self, issue_id, filename, mime_type, data):
        assert json.loads(self.state.read_text())["attempts"][filename] == "attempting"
        self.posts.append((issue_id, filename, mime_type, data))
        if self.mode == "rejected":
            raise JiraApiError("HTTP 413", 413)
        if self.mode != "timeout-uncommitted":
            self.issue["fields"]["attachment"].append({"id": str(900 + len(self.posts)), "filename": filename,
                                                       "size": len(data), "mimeType": mime_type})
        if self.mode.startswith("timeout"):
            raise JiraApiError("Connection timed out")


class JiraApiTransportTests(unittest.TestCase):
    def test_same_site_environment_and_explicit_scoped_gateway(self):
        env = {"ATLASSIAN_SITE_NAME": "example", "ATLASSIAN_USER_EMAIL": "qa@example.com",
               "ATLASSIAN_API_TOKEN": "test-secret"}
        client = JiraApi.from_environment(IDENTITY["site"], environment=env)
        self.assertEqual(IDENTITY["site"] + "/rest/api/3/", client.base)
        for site, values in (("https://wrong.atlassian.net", env), (IDENTITY["site"], {}),
                             (IDENTITY["site"], {**env, "ATLASSIAN_API_TOKEN": ""})):
            with self.assertRaises(ValueError) as raised:
                JiraApi.from_environment(site, environment=values)
            self.assertNotIn("test-secret", str(raised.exception))
        cloud = "895a2f07-b050-4db4-aee9-c895c5c6113e"
        self.assertEqual(f"https://api.atlassian.com/ex/jira/{cloud}/rest/api/3/",
                         JiraApi.from_environment(IDENTITY["site"], environment=env, cloud_id=cloud).base)

    def test_multipart_preserves_file_bytes_and_required_headers(self):
        opener = ResponseOpener([])
        client = JiraApi(IDENTITY["site"], "qa@example.com", "test-secret", opener=opener)
        filename = "qa-screen-" + "a" * 64 + ".png"
        client.upload_image("1234", filename, "image/png", PNG)
        request = opener.requests[0]
        headers = {key.lower(): value for key, value in request.header_items()}
        self.assertEqual("POST", request.method)
        self.assertEqual(IDENTITY["site"] + "/rest/api/3/issue/1234/attachments", request.full_url)
        self.assertEqual("no-check", headers["x-atlassian-token"])
        self.assertTrue(headers["authorization"].startswith("Basic "))
        message = BytesParser(policy=default).parsebytes(
            ("Content-Type: " + headers["content-type"] + "\r\n\r\n").encode() + request.data)
        parts = list(message.iter_parts())
        self.assertEqual(1, len(parts))
        self.assertEqual("file", parts[0].get_param("name", header="content-disposition"))
        self.assertEqual(filename, parts[0].get_filename())
        self.assertEqual(PNG, parts[0].get_payload(decode=True))

    def test_scoped_gateway_must_resolve_to_the_configured_site(self):
        opener = ResponseOpener({"active": True, "accountId": "test-account"}, {"baseUrl": "https://wrong.atlassian.net"})
        with self.assertRaises(JiraApiError):
            JiraApi(IDENTITY["site"], "qa@example.com", "token", cloud_id="895a2f07-b050-4db4-aee9-c895c5c6113e",
                    opener=opener).authenticate()
        self.assertTrue(all(request.method == "GET" for request in opener.requests))

    def test_http_errors_hide_bodies_and_credentials_and_do_not_retry(self):
        opener = ResponseOpener(urllib.error.HTTPError("secret-url", 401, "test-secret", {}, io.BytesIO(b"secret-body")))
        with self.assertRaises(JiraApiError) as raised:
            JiraApi(IDENTITY["site"], "qa@example.com", "test-secret", opener=opener).authenticate()
        self.assertEqual(401, raised.exception.status)
        self.assertNotIn("secret", str(raised.exception))
        self.assertEqual(1, len(opener.requests))
        self.assertIsNone(NoRedirect().redirect_request(None, None, 302, "", {}, "https://elsewhere.test"))

    def test_settings_and_issue_permissions_are_required(self):
        granted = {"permissions": {key: {"havePermission": True} for key in ("BROWSE_PROJECTS", "CREATE_ATTACHMENTS")}}
        for settings, permissions in (({"enabled": False, "uploadLimit": 100}, granted),
                                      ({"enabled": True, "uploadLimit": 100}, {"permissions": {}}),
                                      ({"enabled": True, "uploadLimit": None}, granted)):
            with self.subTest(settings=settings, permissions=permissions), self.assertRaises(JiraApiError):
                JiraApi(IDENTITY["site"], "qa@example.com", "token",
                        opener=ResponseOpener(settings, permissions)).upload_limit("1234")


class JiraUploadRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        image = self.root / "screen.png"
        image.write_bytes(PNG)
        self.bundle = stage_screenshots([{"evidence_id": "screen", "caption": "Synthetic API transport test",
                                          "redaction_status": "reviewed-safe", "path": str(image)}], self.root / "staged")
        self.state = self.root / "state.json"
        self.client = FakeJira(self.state)

    def run_upload(self, execute=True):
        return upload(self.client, IDENTITY, self.bundle, self.state, execute=execute, fields=[])[0]

    def test_preflight_then_success_and_repeat_do_not_duplicate(self):
        self.assertEqual("ready", self.run_upload(False)["status"])
        self.assertFalse(self.state.exists())
        self.assertEqual([], self.client.posts)
        self.assertEqual(["901"], self.run_upload()["created_attachment_ids"])
        repeat = self.run_upload()
        self.assertEqual(["901"], repeat["reused_attachment_ids"])
        self.assertEqual([], repeat["created_attachment_ids"])
        self.assertEqual(1, len(self.client.posts))
        self.assertEqual(PNG, self.client.posts[0][3])

    def test_additional_reviewed_image_reuses_saved_progress_and_uploads_once(self):
        self.assertTrue(self.run_upload()["complete"])
        second = self.root / "second.png"
        second.write_bytes(PNG + b"additional-unit-image")
        extra = stage_screenshots([{"evidence_id": "extra", "caption": "Additional reviewed test view",
            "redaction_status": "reviewed-safe", "path": str(second)}], self.root / "staged")
        self.bundle["files"].extend(extra["files"])
        result = self.run_upload()
        self.assertTrue(result["complete"])
        self.assertEqual(1, len(result["created_attachment_ids"]))
        self.assertTrue(self.run_upload()["complete"])
        self.assertEqual(2, len(self.client.posts))
        self.bundle["files"].pop(0)
        with self.assertRaises(ValueError):
            self.run_upload()

    def test_timeout_after_commit_reconciles_without_resending(self):
        self.client.mode = "timeout-committed"
        self.assertTrue(self.run_upload()["complete"])
        self.assertTrue(self.run_upload()["complete"])
        self.assertEqual(1, len(self.client.posts))

    def test_timeout_without_visible_commit_stays_held_on_later_run(self):
        self.client.mode = "timeout-uncommitted"
        self.assertEqual("partial", self.run_upload()["status"])
        self.client.mode = "success"
        self.assertEqual("partial", self.run_upload()["status"])
        self.assertEqual(1, len(self.client.posts))
        state = upload_state(self.state, binding(IDENTITY, self.bundle["files"]), self.bundle["files"])
        self.assertEqual({"attempting"}, set(state["attempts"].values()))

    def test_readback_failure_preserves_attempt_and_recovers_committed_file(self):
        self.client.mode = "readback-fails"
        with self.assertRaises(JiraApiError):
            self.run_upload()
        self.client.mode = "success"
        self.assertEqual(["901"], self.run_upload()["reused_attachment_ids"])
        self.assertEqual(1, len(self.client.posts))

    def test_definitive_rejection_can_retry_after_cause_resolved(self):
        self.client.mode = "rejected"
        self.assertEqual("partial", self.run_upload()["status"])
        self.client.mode = "success"
        self.assertTrue(self.run_upload()["complete"])
        self.assertEqual(2, len(self.client.posts))

    def test_permissions_limits_identity_and_changed_files_prevent_post(self):
        self.client.mode = "permission-denied"
        with self.assertRaises(JiraApiError):
            self.run_upload()
        self.client.mode = "success"
        self.client.limit = 1
        with self.assertRaises(ValueError):
            self.run_upload()
        self.client.limit = 1024
        self.client.issue["key"] = "WEB-13"
        with self.assertRaises(ValueError):
            self.run_upload()
        self.client.issue["key"] = "WEB-12"
        Path(self.bundle["files"][0]["path"]).write_bytes(PNG + b"changed")
        with self.assertRaises(ValueError):
            self.run_upload()
        self.assertEqual([], self.client.posts)

    def test_disappeared_verified_attachment_cannot_be_resent(self):
        self.run_upload()
        self.client.issue["fields"]["attachment"] = []
        self.assertEqual("partial", self.run_upload()["status"])
        self.assertEqual(1, len(self.client.posts))

    def test_state_cannot_be_reused_for_changed_bundle(self):
        self.run_upload()
        self.bundle["files"][0]["caption"] = "Changed selection"
        with self.assertRaises(ValueError):
            self.run_upload()
        self.assertEqual(1, len(self.client.posts))

    def test_concurrent_state_lock_and_artifact_aliases_prevent_upload(self):
        bundle_path = self.root / "bundle.json"
        bundle_path.write_text(json.dumps(self.bundle))
        output, readback = self.root / "result.json", self.root / "issue.json"
        argv = ["jira_attachment_transport.py", "upload", "--issue-url", IDENTITY["site"] + "/browse/WEB-12", "--issue-id", "1234",
                "--project-id", "100", "--issue-type-id", "1", "--bundle", str(bundle_path), "--state", str(self.state),
                "--out", str(output), "--issue-out", str(readback)]
        with self.state.with_name(self.state.name + ".lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with patch.object(sys, "argv", argv), patch("qa_harness_lib.tickets.jira_attachment_transport.JiraApi.from_environment", return_value=self.client), \
                    patch("sys.stdout", new_callable=io.StringIO):
                self.assertEqual(1, main())
        self.assertEqual([], self.client.posts)
        argv[argv.index("--out") + 1] = str(bundle_path)
        with patch.object(sys, "argv", argv), patch("qa_harness_lib.tickets.jira_attachment_transport.JiraApi.from_environment", return_value=self.client), \
                patch("sys.stdout", new_callable=io.StringIO):
            self.assertEqual(1, main())
        self.assertEqual(self.bundle, json.loads(bundle_path.read_text()))
        self.assertEqual([], self.client.posts)

    def test_copied_qa_transport_cli_fails_cleanly_without_auth(self):
        helper = self.root / "standalone"
        helper.mkdir()
        for name in ("jira_attachment_api.py", "jira_attachment_files.py", "jira_attachment_transport.py"):
            shutil.copy2(ROOT / "scripts/qa_harness_lib/tickets" / name, helper / name)
        bundle_path = self.root / "bundle.json"
        bundle_path.write_text(json.dumps(self.bundle))
        result_path, readback_path = self.root / "result.json", self.root / "issue.json"
        command = [sys.executable, "-B", str(helper / "jira_attachment_transport.py"), "preflight", "--issue-url",
                   IDENTITY["site"] + "/browse/WEB-12", "--issue-id", "1234", "--project-id", "100",
                   "--issue-type-id", "1", "--bundle", str(bundle_path), "--state", str(self.state),
                   "--out", str(result_path), "--issue-out", str(readback_path)]
        result = subprocess.run(command, cwd=self.root, env={}, capture_output=True, text=True)
        self.assertEqual(1, result.returncode)
        self.assertEqual("blocked", json.loads(result.stdout)["status"])
        self.assertEqual("blocked", json.loads(result_path.read_text())["status"])
        self.assertIn("error", json.loads(readback_path.read_text()))
        self.assertNotIn("Traceback", result.stderr)


class QaApiUploadAuthorizationTests(unittest.TestCase):
    def test_current_selection_and_exact_bundle_gate_subprocess(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan, ledger, scan, manifest, review, selection, action = materialized_action(root)
            bundle = stage_action_screenshots(action["provider_payload"], root, root / "stage")
            paths = {}
            for name, value in (("manifest", manifest), ("action_review", review), ("action_selection", selection),
                                ("ticket_action", action), ("attachment_bundle", bundle)):
                paths[name] = root / (name + ".json")
                paths[name].write_text(json.dumps(value))
            args = SimpleNamespace(**paths, tracking_key=action["tracking_key"], command="jira-upload-screenshots",
                                   issue_url="https://example.atlassian.net/browse/WEB-12", issue_id="1234",
                                   state=root / "state.json", out=root / "out.json", issue_out=root / "read.json",
                                   preflight=True, api_gateway=False)

            def fake_process(command, **kwargs):
                self.assertIn("--tracking-key", command)
                self.assertNotIn("--cloud-id", command)
                self.assertTrue(command[2].endswith("scripts/qa_harness_lib/tickets/jira_attachment_transport.py"))
                args.out.write_text(json.dumps({"status": "ready", "complete": False}))
                return SimpleNamespace(returncode=0)

            with patch("qa_harness_lib.cli.commands._ledger_context", return_value=(plan, [], None, ledger, scan)), \
                    patch("qa_harness_lib.tickets.jira_upload.subprocess.run", side_effect=fake_process) as process:
                self.assertEqual(0, _jira_upload_screenshots(args, lambda value: None))
                self.assertEqual(1, process.call_count)
                # A changed selection seal fails before reaching the transport.
                selection["file"] = []
                paths["action_selection"].write_text(json.dumps(selection))
                with self.assertRaises(HarnessError):
                    _jira_upload_screenshots(args, lambda value: None)
                self.assertEqual(1, process.call_count)
                changed = copy.deepcopy(bundle)
                changed["files"][0]["caption"] = "Substituted screenshot"
                paths["attachment_bundle"].write_text(json.dumps(changed))
                with self.assertRaises(HarnessError):
                    upload_action_screenshots(action, args)
                self.assertEqual(1, process.call_count)


if __name__ == "__main__":
    unittest.main()
