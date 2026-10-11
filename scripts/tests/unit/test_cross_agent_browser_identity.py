#!/usr/bin/env python3
"""Cross-agent browser alias and explicit Lead fallback regression coverage."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError, atomic_write_json, build_agent_identity
from qa_harness_lib.orchestration import (
    attachment_lease_input_path,
    validate_browser_resources,
    validate_orchestration_state,
)
from qa_harness_lib.orchestration.resources import validate_browser_identity
from qa_harness_lib.orchestration.bootstrap import validate_attachment_verification
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attachment_lease_observation,
    browser_binding_attestation,
    browser_binding_revocation,
    lead_attachment_lease_observation,
    readable_probe,
)
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.run_next_test_fixtures import (
    materialize_browser_binding_input,
    single_run_next_action,
)


IDENTITY = {
    "browser_family": "chrome",
    "profile_name": "Joe",
    "extension_instance_id": "5e0c73cc-2c3d-43f2-951f-2fd504b4629e",
}
IAB_IDENTITY = {
    "browser_family": "iab",
    "codex_session_id": "01a12b00-ae33-7e52-95a5-66963f4eaacb",
}


class CrossAgentBrowserIdentityCliTests(unittest.TestCase):
    def resource(self, identity: dict | None = None) -> dict:
        return {
            "resource_id": "browser-a",
            "browser_id": "chrome-joe-5e0c73cc",
            "tab_id": "tab-01",
            "tab_id_source": "provider-tab-id",
            "browser_identity": dict(identity or IDENTITY),
            "session_aliases": [
                {"agent_id": "lead", "session_browser_id": "2"},
                {"agent_id": "functional-a", "session_browser_id": "1"},
            ],
            "authentication_state_id": "auth-a",
            "allowed_origins": ["https://qa.example.test"],
            "capture_capability": "available",
        }

    def alias_observation(self, **overrides: object) -> dict:
        value = {
            "assignment_id": "functional-a",
            "agent_id": "functional-a",
            "title": "Functional QA Specialist",
            "role": "functional",
            "browser_identity": dict(IDENTITY),
            "session_browser_id": "1",
            "tab_id": "tab-01",
            "tab_id_source": "provider-tab-id",
        }
        value.update(overrides)
        return value

    def initialize(self, workspace: Path, identity: dict | None = None) -> Path:
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        plan_path = write_json(workspace / "plan.json", plan)
        self.assertEqual(
            0,
            run_cli(
                "init-run",
                "--workspace-root",
                str(workspace),
                "--run-id",
                plan["run_id"],
                "--as-of",
                "2026-09-10T14:00:00Z",
            )[0],
        )
        run_dir = workspace / ".qa" / "runs" / plan["run_id"]
        atomic_write_json(run_dir / "intake.json", plan["contract"]["intake"])
        self.assertEqual(
            0,
            run_cli(
                "agent-packets",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
            )[0],
        )
        setup = run_dir / "orchestration" / "setup.json"
        atomic_write_json(
            setup,
            {
                "lead_agent_id": "lead",
                "lead": build_agent_identity("lead", "lead"),
                "browser_resources": [self.resource(identity)],
                "assignments": [
                    {
                        "assignment_id": "functional-a",
                        "title": "Functional QA Specialist",
                        "roster_slot": 1,
                        "task_label": "functional_qa_specialist",
                        "role": "functional",
                        "browser_resource_id": "browser-a",
                        "authentication_state_id": "auth-a",
                        "mutation_keys": ["record-a"],
                        "namespace_keys": ["qa-run"],
                        "depends_on_assignment_ids": [],
                        "execution_wave": 0,
                    }
                ],
            },
        )
        preflight = write_json(
            workspace / "browser-bootstrap.json",
            {
                "coordination": {
                    "checked_before_allocation": True,
                    "mid_turn_coordinate_handoff": True,
                    "same_turn_resume": True,
                    "collaboration_channel": True,
                    "max_concurrent_bindings": 1,
                    "evidence_ids": ["same-turn-handoff-proof"],
                },
                "allocations": [
                    {
                        "specialist_agent_id": "functional-a",
                        "browser_resource_id": "browser-a",
                        "attempt_count": 1,
                        "target_url": "https://qa.example.test/checkout",
                        "outcome": "ready",
                        "binding_status": "live",
                        "cleanup_status": "not-required",
                        "evidence_ids": ["live-binding-proof"],
                        "attachment_verification": {
                            "verification_method": "get-tab",
                            "status": "attached",
                            "specialist": build_agent_identity(
                                "functional-a", "functional"
                            ),
                            "browser_resource_id": "browser-a",
                            "browser_id": "chrome-joe-5e0c73cc",
                            "browser_identity": dict(identity or IDENTITY),
                            "session_browser_id": "1",
                            "provider_tab_id": "tab-01",
                            "tab_id_source": "provider-tab-id",
                            "observed_at": LEASE_EVALUATED_AT,
                            "readable_probe": readable_probe(),
                            "evidence": [
                                {
                                    "evidence_id": "live-binding-proof",
                                    "kind": "ui",
                                    "summary": (
                                        "The specialist attached to the exact configured "
                                        "browser tab with getTab."
                                    ),
                                    "redaction_status": "reviewed-safe",
                                }
                            ],
                        },
                    }
                ],
            },
        )
        code, _, errors = run_cli(
            "browser-bootstrap-preflight",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(run_dir),
            "--input",
            str(preflight),
        )
        self.assertEqual(0, code, errors)
        code, _, errors = run_cli(
            "orchestration-init",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(run_dir),
            "--input",
            str(setup),
        )
        self.assertEqual(0, code, errors)
        code, output, errors = run_cli(
            "run-next",
            "--run-dir",
            str(run_dir),
            "--evaluated-at",
            LEASE_EVALUATED_AT,
        )
        self.assertEqual(0, code, errors)
        schedule = single_run_next_action(output)
        self.assertEqual("orchestration-schedule-required", schedule["reason_code"])
        self.assertEqual("orchestration-schedule-ready", schedule["argv"][1])
        code, _, errors = run_cli(*schedule["argv"][1:])
        self.assertEqual(0, code, errors)
        code, output, errors = run_cli(
            "run-next",
            "--run-dir",
            str(run_dir),
            "--evaluated-at",
            LEASE_EVALUATED_AT,
        )
        self.assertEqual(0, code, errors)
        binding = single_run_next_action(output)
        self.assertEqual(
            "browser-binding-open-required", binding["reason_code"]
        )
        materialize_browser_binding_input(run_dir, binding)
        code, _, errors = run_cli(*binding["argv"][1:])
        self.assertEqual(0, code, errors)
        return run_dir

    def bind_alias(self, workspace: Path, run_dir: Path, **overrides: object) -> tuple:
        observation = write_json(
            workspace / f"alias-{len(list(workspace.glob('alias-*.json')))}.json",
            self.alias_observation(**overrides),
        )
        return run_cli(
            "browser-alias-bind",
            "--run-dir",
            str(run_dir),
            "--input",
            str(observation),
        )

    def test_same_instance_different_local_alias_and_safe_retry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = self.initialize(workspace)
            code, output, errors = self.bind_alias(workspace, run_dir)
            self.assertEqual(0, code, errors)
            first_digest = output[0]["state_digest"]
            code, output, errors = self.bind_alias(workspace, run_dir)
            self.assertEqual(0, code, errors)
            self.assertEqual(first_digest, output[0]["state_digest"])
            code, _, errors = self.bind_alias(
                workspace, run_dir, session_browser_id="3"
            )
            self.assertEqual(3, code)
            self.assertIn("alias is immutable", errors[0]["error"]["message"])
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text())
            )
            self.assertEqual(
                [
                    {"agent_id": "lead", "session_browser_id": "2"},
                    {"agent_id": "functional-a", "session_browser_id": "1"},
                ],
                state["browser_resources"][0]["session_aliases"],
            )

    def test_different_instance_and_missing_tab_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = self.initialize(workspace)
            wrong_identity = {
                **IDENTITY,
                "extension_instance_id": "different-extension-instance",
            }
            code, _, errors = self.bind_alias(
                workspace, run_dir, browser_identity=wrong_identity
            )
            self.assertEqual(3, code)
            self.assertIn("different browser instance", errors[0]["error"]["message"])
            code, _, errors = self.bind_alias(workspace, run_dir, tab_id="missing-tab")
            self.assertEqual(3, code)
            self.assertIn("missing the claimed provider tab", errors[0]["error"]["message"])

    def test_duplicate_stable_instance_and_tab_is_rejected(self) -> None:
        duplicate = self.resource()
        duplicate["resource_id"] = "browser-b"
        duplicate["authentication_state_id"] = "auth-b"
        with self.assertRaises(HarnessError):
            validate_browser_resources([self.resource(), duplicate])

    def test_in_app_cli_binding_and_lease_use_the_real_session_identity(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = self.initialize(workspace, IAB_IDENTITY)
            self.assertEqual(0, self.bind_alias(workspace, run_dir, browser_identity=IAB_IDENTITY)[0])
            state_bytes = (run_dir / "orchestration/state.json").read_bytes()
            different_session = {**IAB_IDENTITY, "codex_session_id": "01a12b00-ae33-7e52-95a5-66963f4eaacc"}
            code, _, errors = self.bind_alias(workspace, run_dir, browser_identity=different_session)
            self.assertEqual(3, code)
            self.assertIn("different browser instance", errors[0]["error"]["message"])
            self.assertEqual(state_bytes, (run_dir / "orchestration/state.json").read_bytes())
            for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
                code, _, errors = run_cli(
                    "browser-claim-event", "--run-dir", str(run_dir), "--event-type", event_type,
                    "--assignment-id", "functional-a", "--claim-id", "claim-iab",
                )
                self.assertEqual(0, code, errors)
            state = json.loads((run_dir / "orchestration/state.json").read_text())
            lease_input = attachment_lease_input_path(run_dir, state, "functional-a")
            observation = attachment_lease_observation(state, "functional-a")
            observation["attachment_verification"]["readable_probe"]["method"] = "dom-snapshot"
            atomic_write_json(lease_input, observation)
            code, _, errors = run_cli(
                "browser-attachment-lease", "--run-dir", str(run_dir), "--input", str(lease_input),
                "--evaluated-at", LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)
            packet = json.loads((run_dir / "packets/functional-a/packet.json").read_text())
            code, output, errors = run_cli(
                "browser-call-start", "--run-dir", str(run_dir),
                "--action-id", packet["execution_queue"]["actions"][0]["action_id"],
                "--evaluated-at", LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)
            before = json.loads(Path(output[0]["before_sidecar"]).read_text())
            state = json.loads((run_dir / "orchestration/state.json").read_text())
            self.assertEqual(IAB_IDENTITY, state["browser_resources"][0]["browser_identity"])
            self.assertTrue(before["attachment_lease_digest"].startswith("sha256:"))
            self.assertEqual("tab-01", before["tab_id"])

    def test_in_app_identity_rejects_missing_mixed_or_noncanonical_session(self) -> None:
        for identity in (
            {"browser_family": "iab"},
            {**IAB_IDENTITY, "profile_name": "fabricated-profile"},
            {**IAB_IDENTITY, "extension_instance_id": "fabricated-extension"},
            {**IAB_IDENTITY, "cdp_endpoint_id": "fabricated-endpoint"},
            {**IAB_IDENTITY, "codex_session_id": "2"},
            {**IAB_IDENTITY, "codex_session_id": IAB_IDENTITY["codex_session_id"].upper()},
            {**IAB_IDENTITY, "browser_family": "chrome"},
        ):
            with self.subTest(identity=identity), self.assertRaises(HarnessError):
                validate_browser_identity(identity, "browser_identity")

    def test_in_app_resources_fence_session_tab_and_provider_coordinates(self) -> None:
        first = self.resource(IAB_IDENTITY)
        second = copy.deepcopy(first)
        second.update(resource_id="browser-b", authentication_state_id="auth-b")
        second["session_aliases"] = [{"agent_id": "lead", "session_browser_id": "3"}]
        with self.assertRaises(HarnessError):
            validate_browser_resources([copy.deepcopy(first), copy.deepcopy(second)])
        second["browser_identity"]["codex_session_id"] = "01a12b00-ae33-7e52-95a5-66963f4eaacc"
        self.assertEqual(2, len(validate_browser_resources([first, second])))
        fallback = self.resource(IAB_IDENTITY)
        fallback["tab_id_source"] = "adapter-tab-id"
        with self.assertRaises(HarnessError):
            validate_browser_resources([fallback])

    def test_cdp_identity_and_adapter_tab_fallback_remain_unchanged(self) -> None:
        identity = {"browser_family": "chromium", "profile_name": "qa-operations", "cdp_endpoint_id": "endpoint-one"}
        resource = self.resource(identity)
        resource["tab_id_source"] = "adapter-tab-id"
        validated = validate_browser_resources([resource])["browser-a"]
        self.assertEqual(identity, validated["browser_identity"])
        self.assertEqual("adapter-tab-id", validated["tab_id_source"])

    def test_dom_snapshot_attachment_is_specific_to_a_readable_in_app_probe(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            state = json.loads((self.initialize(Path(temporary), IAB_IDENTITY) / "orchestration/state.json").read_text())
            attachment = copy.deepcopy(state["browser_bootstrap"]["allocations"][0]["attachment_verification"])
            attachment["readable_probe"]["method"] = "dom-snapshot"
            validate_attachment_verification(attachment, "attachment", specialist_agent_id="functional-a", allowed_methods={"get-tab"})
            invalid = [
                {**attachment, "browser_identity": IDENTITY},
                {**attachment, "readable_probe": {"method":"dom-snapshot", "status":"unreadable", "mutation":"none"}},
                {**attachment, "readable_probe": {"method":"dom-snapshot", "status":"readable", "mutation":"update"}},
            ]
            for candidate in invalid:
                with self.subTest(candidate=candidate), self.assertRaises(HarnessError):
                    validate_attachment_verification(candidate, "attachment", specialist_agent_id="functional-a", allowed_methods={"get-tab"})

    def test_v12_resource_rejects_missing_partial_or_empty_browser_identity(self) -> None:
        candidates = []
        for field in ("browser_identity", "session_aliases"):
            candidate = self.resource()
            candidate.pop(field)
            candidates.append(candidate)
        partial = self.resource()
        partial["browser_identity"].pop("extension_instance_id")
        candidates.append(partial)
        empty_aliases = self.resource()
        empty_aliases["session_aliases"] = []
        candidates.append(empty_aliases)
        for candidate in candidates:
            with self.subTest(candidate=candidate):
                with self.assertRaises(HarnessError):
                    validate_browser_resources([copy.deepcopy(candidate)])

    def test_ineligible_open_readiness_transitions_to_fenced_lead_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir = self.initialize(workspace)
            self.assertEqual(0, self.bind_alias(workspace, run_dir)[0])
            for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
                code, _, errors = run_cli(
                    "browser-claim-event",
                    "--run-dir",
                    str(run_dir),
                    "--event-type",
                    event_type,
                    "--assignment-id",
                    "functional-a",
                    "--claim-id",
                    "claim-specialist",
                )
                self.assertEqual(0, code, errors)
            packet = json.loads(
                (run_dir / "packets" / "functional-a" / "packet.json").read_text()
            )
            state = json.loads((run_dir / "orchestration" / "state.json").read_text())
            lease_input = attachment_lease_input_path(
                run_dir, state, "functional-a"
            )
            atomic_write_json(
                lease_input,
                attachment_lease_observation(state, "functional-a"),
            )
            code, _, errors = run_cli(
                "browser-attachment-lease", "--run-dir", str(run_dir),
                "--input", str(lease_input), "--evaluated-at", LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)
            readiness = packet["execution_queue"]["actions"][0]
            code, output, errors = run_cli(
                "browser-call-start",
                "--run-dir",
                str(run_dir),
                "--action-id",
                readiness["action_id"],
                "--evaluated-at",
                LEASE_EVALUATED_AT,
            )
            self.assertEqual(0, code, errors)
            readiness_call_id = output[0]["call_id"]
            specialist_before_path = Path(output[0]["before_sidecar"])
            specialist_before_bytes = specialist_before_path.read_bytes()
            state = json.loads((run_dir / "orchestration" / "state.json").read_text())
            before = state["browser_calls"][-1]["before"]
            interrupted = write_json(
                workspace / "specialist-interrupted.json",
                {
                    "call_id": readiness_call_id,
                    "executor_agent_id": before["executor_agent_id"],
                    "executor_role": before["executor_role"],
                    "executor": before["executor"],
                    "status": "interrupted",
                    "mutation_outcome": "not-applicable",
                    "observed": {"predicate": "accessible", "value": False},
                    "evidence_ids": [],
                    "interruption_reason": "ownership-conflict",
                    "worker_responsive": True,
                },
            )
            code, _, errors = run_cli(
                "browser-call-complete",
                "--run-dir", str(run_dir),
                "--input", str(interrupted),
            )
            self.assertEqual(0, code, errors)
            state = json.loads((run_dir / "orchestration" / "state.json").read_text())
            revocation_path = workspace / "specialist-binding-revocation.json"
            atomic_write_json(
                revocation_path,
                browser_binding_revocation(
                    state,
                    "functional-a",
                    reason="fallback",
                ),
            )
            code, _, errors = run_cli(
                "browser-binding-revoke",
                "--run-dir", str(run_dir),
                "--input", str(revocation_path),
            )
            self.assertEqual(0, code, errors)
            state = json.loads((run_dir / "orchestration" / "state.json").read_text())
            lead_binding_path = workspace / "lead-binding-attestation.json"
            atomic_write_json(
                lead_binding_path,
                browser_binding_attestation(state, "functional-a"),
            )
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir", str(run_dir),
                "--input", str(lead_binding_path),
            )
            self.assertEqual(0, code, errors)
            state = json.loads((run_dir / "orchestration" / "state.json").read_text())
            fallback = write_json(
                workspace / "fallback.json",
                {
                    "assignment_id": "functional-a",
                    "failed_call_id": readiness_call_id,
                    "lead_claim_id": "claim-lead",
                    "lead_readiness_call_id": "lead-readiness",
                    "status": "interrupted",
                    "interruption_reason": "ownership-conflict",
                    "worker_responsive": True,
                    "observed": {"predicate": "accessible", "value": False},
                    "evidence_ids": [],
                    "evaluated_at": LEASE_EVALUATED_AT,
                    "attachment_lease": lead_attachment_lease_observation(
                        state, "functional-a"
                    ),
                },
            )
            code, output, errors = run_cli(
                "browser-lead-fallback",
                "--run-dir",
                str(run_dir),
                "--input",
                str(fallback),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(specialist_before_bytes, specialist_before_path.read_bytes())
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text()),
                allow_open_final=True,
            )
            lineage = state["attempt_lineages"][0]
            self.assertEqual(["interrupted", "active"], [item["status"] for item in lineage["segments"]])
            self.assertTrue(lineage["segments"][0]["termination_confirmed"])
            self.assertEqual([1, 2], [item["lease_generation"] for item in lineage["segments"]])
            self.assertEqual("revoked", state["claim_history"][3]["event_type"])
            self.assertEqual("claim-accepted", state["claim_history"][-1]["event_type"])
            self.assertEqual("1", state["browser_calls"][0]["before"]["session_browser_id"])
            self.assertEqual("2", state["browser_calls"][1]["before"]["session_browser_id"])
            self.assertIsNone(state["browser_calls"][1].get("after"))
            self.assertTrue(Path(output[0]["specialist_after_sidecar"]).is_file())
            self.assertTrue(Path(output[0]["lead_before_sidecar"]).is_file())

            lead_result = write_json(
                workspace / "lead-result.json",
                {
                    "call_id": "lead-readiness",
                    "executor_agent_id": "lead",
                    "executor_role": "lead",
                    "executor": build_agent_identity("lead", "lead"),
                    "status": "completed",
                    "mutation_outcome": "not-applicable",
                    "observed": {"predicate": "accessible", "value": True},
                    "evidence_ids": [],
                    "accessibility": {
                        "browser_id": "chrome-joe-5e0c73cc",
                        "session_browser_id": "2",
                        "tab_id": "tab-01",
                        "origin": "https://qa.example.test",
                        "surface_kind": "document",
                        "readable": True,
                        "attributable": True,
                        "control_plane_only": True,
                        "summary": "The exact stable claimed tab exposed a readable accessibility tree.",
                    },
                },
            )
            code, _, errors = run_cli(
                "browser-call-complete",
                "--run-dir",
                str(run_dir),
                "--input",
                str(lead_result),
            )
            self.assertEqual(0, code, errors)

            prior_state = (run_dir / "orchestration" / "state.json").read_bytes()
            code, _, _ = run_cli(
                "browser-lead-fallback",
                "--run-dir",
                str(run_dir),
                "--input",
                str(fallback),
            )
            self.assertEqual(3, code)
            self.assertEqual(prior_state, (run_dir / "orchestration" / "state.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
