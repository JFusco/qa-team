#!/usr/bin/env python3
"""Integration tests for the deterministic Playwright capture adapter."""

from __future__ import annotations

import copy
import json
import os
import platform
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from scripts.tests.unit.deployment_fixtures import deployment_identity
from scripts.tests.unit.harness_plan_fixtures import plan_fixture


ROOT = Path(__file__).resolve().parents[3]
CAPTURE_SCRIPT = ROOT / "scripts" / "playwright_capture.mjs"


class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        if self.path == "/protected" and "persona=buyer" not in self.headers.get("Cookie", ""):
            self.send_response(302)
            self.send_header("Location", "/login")
            self.end_headers()
            return
        if self.path == "/login":
            body = b"<!doctype html><html><body><h1>Sign in</h1></body></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path not in {"/checkout", "/protected"}:
            self.send_response(404)
            self.end_headers()
            return
        body = b"""<!doctype html>
<html><head><style>
main { animation: pulse 10s infinite; }
@keyframes pulse { from { opacity: .9; } to { opacity: 1; } }
</style></head><body>
<main data-testid="checkout" data-persona="unknown">
  <label>Card number <input value="4111111111111111"></label>
  <button type="button">Submit</button>
  <div role="alert" hidden>Checkout failed deterministically</div>
</main>
<script>
document.querySelector('main').dataset.persona = document.cookie.includes('persona=buyer') ? 'buyer' : 'anonymous';
document.querySelector('button').addEventListener('click', () => {
  document.querySelector('[role=alert]').hidden = false;
});
</script></body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, _format: str, *_args: object) -> None:
        return


def node_arch() -> str:
    machine = platform.machine().lower()
    return {"x86_64": "x64", "amd64": "x64", "aarch64": "arm64"}.get(machine, machine)


class PlaywrightCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=5)

    def run_adapter(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PLAYWRIGHT_BROWSERS_PATH"] = "0"
        return subprocess.run(
            ["node", str(CAPTURE_SCRIPT), *args],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )

    def write_spec(self, root: Path) -> Path:
        storage_state = root / "buyer-storage-state.json"
        storage_state.write_text(
            json.dumps(
                {
                    "cookies": [
                        {
                            "name": "persona",
                            "value": "buyer",
                            "domain": "127.0.0.1",
                            "path": "/",
                            "expires": -1,
                            "httpOnly": False,
                            "secure": False,
                            "sameSite": "Lax",
                        }
                    ],
                    "origins": [],
                }
            ),
            encoding="utf-8",
        )
        spec = {
            "schema_version": qh.CAPTURE_SCHEMA_VERSION,
            "run_id": "capture-test-001",
            "phase": "initial",
            "case_id": "checkout.capture.desktop",
            "browser_profile_id": "chromium-desktop",
            "repro_spec_id": "checkout-error",
            "git_sha": "a" * 40,
            "deployment_identity": deployment_identity(self.base_url),
            "base_url": self.base_url,
            "allowed_origins": [self.base_url],
            "browser": {
                "engine": "chromium",
                "playwright_version": qh.PLAYWRIGHT_VERSION,
                "browser_version": qh.CHROMIUM_VERSION,
                "viewport": {"width": 960, "height": 720},
                "device_scale_factor": 1,
                "locale": "en-US",
                "timezone_id": "America/New_York",
                "color_scheme": "light",
                "expected_os": {"platform": sys.platform, "arch": node_arch()},
            },
            "persona": {
                "persona_id": "buyer",
                "storage_state_path": str(storage_state),
            },
            "assertion_timeout_ms": 10000,
            "steps": [
                {"kind": "action", "action": "goto", "url": "/checkout"},
                {
                    "kind": "action",
                    "action": "assert",
                    "locator": {"strategy": "test-id", "value": "checkout"},
                    "assertion": {"type": "attribute-equals", "name": "data-persona", "value": "buyer"},
                },
                {
                    "kind": "checkpoint",
                    "checkpoint_id": "repro-start",
                    "filename": "01-repro-start.png",
                    "locator": {"strategy": "test-id", "value": "checkout"},
                    "assertion": {"type": "visible"},
                    "masks": [{"strategy": "label", "value": "Card number"}],
                },
                {
                    "kind": "action",
                    "action": "click",
                    "locator": {"strategy": "role", "role": "button", "value": "Submit"},
                },
                {
                    "kind": "checkpoint",
                    "checkpoint_id": "observed-bug",
                    "filename": "02-observed-bug.png",
                    "locator": {"strategy": "css", "value": "[role='alert']"},
                    "assertion": {"type": "text-contains", "value": "failed deterministically"},
                    "masks": [],
                },
            ],
        }
        spec_path = root / "capture-spec.json"
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        return spec_path

    def test_doctor_reports_exact_pinned_runtime(self) -> None:
        result = self.run_adapter("doctor", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(qh.PLAYWRIGHT_VERSION, payload["playwright_version"])
        self.assertEqual(qh.CHROMIUM_VERSION, payload["browser_version"])
        self.assertEqual("chromium", payload["browser_engine"])

    def test_capture_uses_assertions_masks_auth_and_integrity_sidecars(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa playwright capture ") as raw:
            root = Path(raw)
            spec_path = self.write_spec(root)
            output = root / "artifacts"
            result = self.run_adapter("run", "--spec", str(spec_path), "--output-dir", str(output))
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(2, payload["captures"])
            index = json.loads((output / "capture-index.json").read_text(encoding="utf-8"))
            qh.validate_capture_index(index, "capture-index:$")
            qh.validate_capture_index_files(index, output)
            self.assertEqual(["01-repro-start.png", "02-observed-bug.png"], [item["filename"] for item in index["captures"]])
            first_sidecar = json.loads((output / "01-repro-start.png.json").read_text(encoding="utf-8"))
            self.assertEqual("buyer", first_sidecar["persona_id"])
            self.assertEqual(1, first_sidecar["mask_count"])
            self.assertTrue(first_sidecar["animations_disabled"])
            self.assertTrue(first_sidecar["local_integrity_verified"])
            spec = json.loads(spec_path.read_text())
            self.assertEqual(spec["steps"][2]["locator"], index["captures"][0]["locator"])
            self.assertEqual(index["captures"][0]["locator"], first_sidecar["locator"])

            with (output / "02-observed-bug.png").open("ab") as handle:
                handle.write(b"tampered")
            with self.assertRaises(qh.HarnessError) as caught:
                qh.validate_capture_index_files(index, output)
            self.assertIn("SHA-256", caught.exception.message)

    def test_unverified_and_opaque_build_captures_preserve_identity_without_a_commit(self) -> None:
        for status in ("unverified", "build-id"):
            with self.subTest(status=status), tempfile.TemporaryDirectory(prefix="qa capture identity ") as raw:
                root = Path(raw)
                spec_path = self.write_spec(root)
                spec = json.loads(spec_path.read_text())
                identity = deployment_identity(self.base_url, sha=None)
                if status == "build-id":
                    identity.update(status="verified", identifier_type="build-id", value="preview-123", source="synthetic-fixture")
                spec.update(deployment_identity=identity, git_sha=None)
                spec_path.write_text(json.dumps(spec))
                output = root / "artifacts"
                result = self.run_adapter("run", "--spec", str(spec_path), "--output-dir", str(output))
                self.assertEqual(0, result.returncode, result.stderr)
                index = json.loads((output / "capture-index.json").read_text())
                qh.validate_capture_index(index, "capture-index:$")
                qh.validate_capture_index_files(index, output)
                self.assertIsNone(index["git_sha"])
                self.assertEqual(identity, index["deployment_identity"])
                sidecar = json.loads((output / "01-repro-start.png.json").read_text())
                self.assertIsNone(sidecar["git_sha"])
                self.assertEqual(identity, sidecar["deployment_identity"])

    def test_login_diagnostic_cannot_replace_protected_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa playwright auth ") as raw:
            root = Path(raw)
            spec_path = self.write_spec(root)
            spec = json.loads(spec_path.read_text())
            Path(spec["persona"]["storage_state_path"]).write_text(json.dumps({"cookies": [], "origins": []}))
            checkpoint = {**spec["steps"][2], "masks": []}
            spec["steps"] = [{"kind": "action", "action": "goto", "url": "/protected"}, checkpoint]
            spec["assertion_timeout_ms"] = 300
            spec_path.write_text(json.dumps(spec))

            output = root / "initial"
            result = self.run_adapter("run", "--spec", str(spec_path), "--output-dir", str(output))
            self.assertNotEqual(0, result.returncode)
            blocked = json.loads((output / "capture-index.json").read_text())
            self.assertEqual("blocked", blocked["status"])
            self.assertEqual("failed", blocked["captures"][0]["status"])
            self.assertFalse(list(output.glob("*.png")))

            plan = plan_fixture()
            plan["run_id"] = spec["run_id"]
            plan["contract"]["target"].update(git_sha=spec["git_sha"], deployment_identity=spec["deployment_identity"], allowed_origins=spec["allowed_origins"])
            profile = plan["contract"]["browser_profiles"][0]
            profile.update({key: spec["browser"][key] for key in (
                "viewport", "device_scale_factor", "locale", "timezone_id", "color_scheme",
            )})
            profile.update(profile_id=spec["browser_profile_id"], version=spec["browser"]["browser_version"], os=spec["browser"]["expected_os"])
            plan["coverage"][0].update(case_id=spec["case_id"], capture_spec_id=spec["repro_spec_id"])
            plan["coverage"][0]["variants"].update(browser_profile=spec["browser_profile_id"], persona=spec["persona"]["persona_id"])
            plan["contract"]["capture"]["repro_specs"] = [{"spec_id": spec["repro_spec_id"], "steps": copy.deepcopy(spec["steps"])}]

            spec["steps"][1]["locator"] = {"strategy": "css", "value": "body"}
            diagnostic_spec = root / "diagnostic-spec.json"
            diagnostic_spec.write_text(json.dumps(spec))
            diagnostic_output = root / "diagnostic"
            result = self.run_adapter("run", "--spec", str(diagnostic_spec), "--output-dir", str(diagnostic_output))
            self.assertEqual(0, result.returncode, result.stderr)
            diagnostic = json.loads((diagnostic_output / "capture-index.json").read_text())
            self.assertEqual(f"{self.base_url}/login", diagnostic["captures"][0]["url"])
            qh.validate_capture_index_files(diagnostic, diagnostic_output)
            with self.assertRaises(qh.HarnessError) as caught:
                qh.validate_capture_index(diagnostic, "$", plan=plan)
            self.assertIn("capture locator does not match the plan", caught.exception.message)

    def test_wait_evaluate_and_full_page_shapes_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory(prefix="qa playwright invalid ") as raw:
            root = Path(raw)
            spec_path = self.write_spec(root)
            base = json.loads(spec_path.read_text(encoding="utf-8"))
            invalid_steps = [
                {"kind": "action", "action": "wait", "timeout": 500},
                {"kind": "action", "action": "evaluate", "script": "document.body"},
                {
                    **base["steps"][2],
                    "full_page": True,
                },
            ]
            for index, invalid in enumerate(invalid_steps):
                with self.subTest(index=index):
                    candidate = copy.deepcopy(base)
                    candidate["steps"] = [candidate["steps"][0], invalid]
                    candidate_path = root / f"invalid-{index}.json"
                    candidate_path.write_text(json.dumps(candidate), encoding="utf-8")
                    result = self.run_adapter(
                        "run",
                        "--spec",
                        str(candidate_path),
                        "--output-dir",
                        str(root / f"out-{index}"),
                    )
                    self.assertEqual(result.returncode, 3)
                    self.assertEqual("CAPTURE_SPEC_INVALID", json.loads(result.stderr)["error"]["code"])


if __name__ == "__main__":
    unittest.main()
