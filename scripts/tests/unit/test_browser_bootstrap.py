#!/usr/bin/env python3
"""Safe browser bootstrap, cleanup, and Lead-owned degraded-mode coverage."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import (
    HarnessError,
    atomic_write_json,
    build_agent_identity,
    seal_artifact,
)
from qa_harness_lib.orchestration import build_browser_bootstrap_decision, validate_orchestration_state
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.run_next_test_fixtures import (
    materialize_browser_binding_input,
    single_run_next_action,
)


PLAN_DIGEST = "sha256:" + "0" * 64
OBSERVED_AT = "2026-09-10T14:10:00Z"


def readable_probe() -> dict:
    return {
        "method": "accessibility-tree",
        "status": "readable",
        "mutation": "none",
    }


def coordination(*, available: bool) -> dict:
    return {
        "checked_before_allocation": True,
        "mid_turn_coordinate_handoff": available,
        "same_turn_resume": available,
        "collaboration_channel": available,
        "max_concurrent_bindings": 1 if available else 0,
        "evidence_ids": ["delegation-capability-probe"],
    }


def allocation(**overrides: object) -> dict:
    value = {
        "specialist_agent_id": "functional-a",
        "browser_resource_id": "browser-a",
        "attempt_count": 1,
        "target_url": "https://qa.example.test/feature",
        "outcome": "ready",
        "binding_status": "live",
        "cleanup_status": "not-required",
        "evidence_ids": ["allocation-proof"],
        "attachment_verification": {
            "verification_method": "get-tab",
            "status": "attached",
            "specialist": build_agent_identity("functional-a", "functional"),
            "browser_resource_id": "browser-a",
            "browser_id": "chrome-joe-extension",
            "browser_identity": {
                "browser_family": "chrome",
                "profile_name": "Joe",
                "extension_instance_id": "extension-a",
            },
            "session_browser_id": "1",
            "provider_tab_id": "provider-tab-a",
            "tab_id_source": "provider-tab-id",
            "observed_at": OBSERVED_AT,
            "readable_probe": readable_probe(),
            "evidence": [
                {
                    "evidence_id": "allocation-proof",
                    "kind": "ui",
                    "summary": "The specialist attached to the exact configured browser tab with getTab.",
                    "redaction_status": "reviewed-safe",
                }
            ],
        },
    }
    value.update(overrides)
    if (
        value["outcome"] != "ready" or value["binding_status"] != "live"
    ) and "attachment_verification" not in overrides:
        value.pop("attachment_verification")
    return value


class BrowserBootstrapContractTests(unittest.TestCase):
    def decision(self, *, available: bool, allocations: list[dict]) -> dict:
        return build_browser_bootstrap_decision(
            run_id="bootstrap-run",
            plan_digest=PLAN_DIGEST,
            observation={
                "coordination": coordination(available=available),
                "allocations": allocations,
            },
        )

    def test_unavailable_coordination_routes_to_lead_without_allocating(self) -> None:
        decision = self.decision(available=False, allocations=[])
        self.assertEqual(
            "unavailable", decision["specialist_handoff_capability"]
        )
        self.assertEqual(["live-specialist-handoff-unavailable"], decision["degraded_reasons"])
        with self.assertRaises(HarnessError):
            self.decision(available=False, allocations=[allocation()])

    def test_one_direct_target_maximum_and_no_about_blank_retry(self) -> None:
        with self.assertRaises(HarnessError):
            self.decision(available=True, allocations=[allocation(attempt_count=2)])
        with self.assertRaises(HarnessError):
            self.decision(available=True, allocations=[allocation(target_url="about:blank")])
        with self.assertRaises(HarnessError):
            self.decision(
                available=True,
                allocations=[allocation(), allocation(browser_resource_id="browser-b")],
            )

    def test_timeout_or_expired_binding_requires_cleanup_and_degrades(self) -> None:
        with self.assertRaises(HarnessError):
            self.decision(
                available=True,
                allocations=[allocation(outcome="target-navigation-timeout")],
            )
        timeout = self.decision(
            available=True,
            allocations=[
                allocation(
                    outcome="target-navigation-timeout",
                    binding_status="unresumable",
                    cleanup_status="closed",
                )
            ],
        )
        self.assertEqual("supported", timeout["specialist_handoff_capability"])
        self.assertIn("specialist-target-navigation-timeout", timeout["degraded_reasons"])
        expired = self.decision(
            available=True,
            allocations=[allocation(binding_status="expired", cleanup_status="released")],
        )
        self.assertEqual("supported", expired["specialist_handoff_capability"])
        self.assertIn("specialist-binding-expired-or-unresumable", expired["degraded_reasons"])

    def test_ready_requires_successful_attach_or_create_and_safe_evidence(self) -> None:
        ready = allocation()
        self.assertEqual(
            "supported",
            self.decision(available=True, allocations=[ready])[
                "specialist_handoff_capability"
            ],
        )
        invalid = []
        missing = copy.deepcopy(ready)
        missing.pop("attachment_verification")
        invalid.append(missing)
        get_state_only = copy.deepcopy(ready)
        get_state_only["attachment_verification"]["verification_method"] = "get-state"
        invalid.append(get_state_only)
        existing_handle_only = copy.deepcopy(ready)
        existing_handle_only["attachment_verification"][
            "verification_method"
        ] = "existing-tab-handle"
        invalid.append(existing_handle_only)
        duplicate_get_tab = copy.deepcopy(ready)
        duplicate_get_tab["attachment_verification"]["status"] = (
            "already-part-of-browser-session"
        )
        invalid.append(duplicate_get_tab)
        not_attached = copy.deepcopy(ready)
        not_attached["attachment_verification"]["status"] = "failed"
        invalid.append(not_attached)
        wrong_agent = copy.deepcopy(ready)
        wrong_agent["attachment_verification"]["specialist"] = build_agent_identity(
            "regression-a", "regression"
        )
        invalid.append(wrong_agent)
        missing_evidence = copy.deepcopy(ready)
        missing_evidence["attachment_verification"]["evidence"] = []
        invalid.append(missing_evidence)
        unsafe_evidence = copy.deepcopy(ready)
        unsafe_evidence["attachment_verification"]["evidence"][0][
            "redaction_status"
        ] = "not-reviewed"
        invalid.append(unsafe_evidence)
        mismatched_evidence = copy.deepcopy(ready)
        mismatched_evidence["attachment_verification"]["evidence"][0][
            "evidence_id"
        ] = "other-proof"
        invalid.append(mismatched_evidence)
        inventory_probe = copy.deepcopy(ready)
        inventory_probe["attachment_verification"]["readable_probe"] = {
            "method": "get-state",
            "status": "listed",
            "mutation": "none",
        }
        invalid.append(inventory_probe)
        for candidate in invalid:
            with self.subTest(candidate=candidate):
                with self.assertRaises(HarnessError):
                    self.decision(available=True, allocations=[candidate])

        direct_create = copy.deepcopy(ready)
        direct_create["attachment_verification"]["verification_method"] = (
            "create-browser-tab"
        )
        self.assertEqual(
            "supported",
            self.decision(
                available=True, allocations=[direct_create]
            )["specialist_handoff_capability"],
        )


class BrowserBootstrapCliTests(unittest.TestCase):
    def initialize_run(self, workspace: Path) -> tuple[dict, Path, Path]:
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
        atomic_write_json(run_dir / "plan.json", plan)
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
        return plan, plan_path, run_dir

    def setup(self, workspace: Path, *, specialist_alias: bool = False) -> Path:
        aliases = [{"agent_id": "lead", "session_browser_id": "2"}]
        if specialist_alias:
            aliases.append({"agent_id": "functional-a", "session_browser_id": "1"})
        return write_json(
            workspace / "setup.json",
            {
                "lead_agent_id": "lead",
                "lead": build_agent_identity("lead", "lead"),
                "parallel_browser_execution": "auto",
                "browser_resources": [
                    {
                        "resource_id": "browser-a",
                        "browser_id": "chrome-joe-extension",
                        "tab_id": "provider-tab-a",
                        "tab_id_source": "provider-tab-id",
                        "browser_identity": {
                            "browser_family": "chrome",
                            "profile_name": "Joe",
                            "extension_instance_id": "extension-a",
                        },
                        "session_aliases": aliases,
                        "authentication_state_id": "auth-a",
                        "allowed_origins": ["https://qa.example.test"],
                        "capture_capability": "available",
                    }
                ],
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

    def preflight(
        self,
        workspace: Path,
        plan_path: Path,
        run_dir: Path,
        *,
        available: bool,
        allocations: list[dict],
    ) -> tuple:
        specialist_alias = any(
            item.get("outcome") == "ready" and item.get("binding_status") == "live"
            for item in allocations
        )
        setup_path = self.setup(workspace, specialist_alias=specialist_alias)
        atomic_write_json(
            run_dir / "orchestration" / "setup.json",
            json.loads(setup_path.read_text(encoding="utf-8")),
        )
        input_path = write_json(
            workspace / "preflight.json",
            {"coordination": coordination(available=available), "allocations": allocations},
        )
        return run_cli(
            "browser-bootstrap-preflight",
            "--plan",
            str(plan_path),
            "--run-dir",
            str(run_dir),
            "--input",
            str(input_path),
        )

    def test_ready_preflight_binds_exact_setup_coordinates_and_persists_proof(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, plan_path, run_dir = self.initialize_run(workspace)
            code, output, errors = self.preflight(
                workspace,
                plan_path,
                run_dir,
                available=True,
                allocations=[allocation()],
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(
                "supported", output[0]["specialist_handoff_capability"]
            )
            persisted = json.loads(
                (run_dir / "orchestration" / "browser-bootstrap.json").read_text()
            )
            attachment = persisted["allocations"][0]["attachment_verification"]
            self.assertEqual("get-tab", attachment["verification_method"])
            self.assertEqual("provider-tab-a", attachment["provider_tab_id"])
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(self.setup(workspace, specialist_alias=True)),
            )
            self.assertEqual(0, code, errors)
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text())
            )
            self.assertEqual(
                "attached",
                state["browser_bootstrap"]["allocations"][0][
                    "attachment_verification"
                ]["status"],
            )
            self.assertEqual(
                attachment,
                state["browser_bootstrap"]["allocations"][0][
                    "attachment_verification"
                ],
            )
            self.assertEqual("auto", state["parallel_browser_execution"])

            missing = copy.deepcopy(state)
            missing.pop("content_digest")
            missing.pop("browser_bootstrap")
            with self.assertRaises(HarnessError):
                validate_orchestration_state(seal_artifact(missing))

            tampered = copy.deepcopy(state)
            tampered.pop("content_digest")
            bootstrap = tampered["browser_bootstrap"]
            bootstrap.pop("content_digest")
            bootstrap["allocations"][0]["attachment_verification"][
                "provider_tab_id"
            ] = "provider-tab-b"
            tampered["browser_bootstrap"] = seal_artifact(bootstrap)
            with self.assertRaises(HarnessError):
                validate_orchestration_state(seal_artifact(tampered))

    def test_direct_create_accepts_adapter_tab_id_fallback_as_exact_coordinate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, plan_path, run_dir = self.initialize_run(workspace)
            setup_path = self.setup(workspace, specialist_alias=True)
            setup = json.loads(setup_path.read_text(encoding="utf-8"))
            resource = setup["browser_resources"][0]
            resource["tab_id"] = "adapter-tab-7"
            resource["tab_id_source"] = "adapter-tab-id"
            atomic_write_json(setup_path, setup)
            atomic_write_json(run_dir / "orchestration" / "setup.json", setup)
            candidate = allocation()
            attachment = candidate["attachment_verification"]
            attachment["verification_method"] = "create-browser-tab"
            attachment["provider_tab_id"] = "adapter-tab-7"
            attachment["tab_id_source"] = "adapter-tab-id"
            preflight_input = write_json(
                workspace / "create-preflight.json",
                {
                    "coordination": coordination(available=True),
                    "allocations": [candidate],
                },
            )
            code, _, errors = run_cli(
                "browser-bootstrap-preflight",
                "--plan", str(plan_path),
                "--run-dir", str(run_dir),
                "--input", str(preflight_input),
            )
            self.assertEqual(0, code, errors)
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan", str(plan_path),
                "--run-dir", str(run_dir),
                "--input", str(setup_path),
            )
            self.assertEqual(0, code, errors)
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text())
            )
            persisted = state["browser_bootstrap"]["allocations"][0][
                "attachment_verification"
            ]
            self.assertEqual("create-browser-tab", persisted["verification_method"])
            self.assertEqual("adapter-tab-7", persisted["provider_tab_id"])
            self.assertEqual("adapter-tab-id", persisted["tab_id_source"])

    def test_preflight_rejects_mismatched_tab_browser_and_specialist_binding(self) -> None:
        mutations = {
            "provider-tab": lambda item: item["attachment_verification"].update(
                {"provider_tab_id": "provider-tab-b"}
            ),
            "tab-id-source": lambda item: item["attachment_verification"].update(
                {"tab_id_source": "adapter-tab-id"}
            ),
            "configured-browser": lambda item: item[
                "attachment_verification"
            ].update({"browser_id": "chrome-other-extension"}),
            "browser-identity": lambda item: item["attachment_verification"][
                "browser_identity"
            ].update({"extension_instance_id": "other-extension"}),
            "session-browser": lambda item: item["attachment_verification"].update(
                {"session_browser_id": "99"}
            ),
            "browser-resource": lambda item: item[
                "attachment_verification"
            ].update({"browser_resource_id": "browser-b"}),
            "specialist": lambda item: item["attachment_verification"].update(
                {"specialist": build_agent_identity("regression-a", "regression")}
            ),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temporary:
                workspace = Path(temporary)
                _, plan_path, run_dir = self.initialize_run(workspace)
                candidate = allocation()
                mutate(candidate)
                code, _, errors = self.preflight(
                    workspace,
                    plan_path,
                    run_dir,
                    available=True,
                    allocations=[candidate],
                )
                self.assertEqual(3, code)
                self.assertTrue(errors)
                self.assertFalse(
                    (run_dir / "orchestration" / "browser-bootstrap.json").exists()
                )

    def test_run_next_rejects_directly_written_unattached_observation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, _, run_dir = self.initialize_run(workspace)
            setup_path = self.setup(workspace, specialist_alias=True)
            atomic_write_json(
                run_dir / "orchestration" / "setup.json",
                json.loads(setup_path.read_text(encoding="utf-8")),
            )
            candidate = allocation()
            candidate["attachment_verification"]["provider_tab_id"] = (
                "provider-tab-from-inventory-only"
            )
            atomic_write_json(
                run_dir / "orchestration" / "bootstrap-observation.json",
                {
                    "coordination": coordination(available=True),
                    "allocations": [candidate],
                },
            )
            code, _, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                "2026-09-10T14:01:00Z",
            )
            self.assertEqual(3, code)
            self.assertIn(
                "differs from configured specialist coordinates",
                errors[0]["error"]["message"],
            )
            self.assertFalse(
                (run_dir / "orchestration" / "browser-bootstrap.json").exists()
            )

    def test_run_next_revalidates_persisted_resource_identity_and_aliases(self) -> None:
        mutations = {
            "browser-identity": lambda resource: resource["browser_identity"].update(
                {"extension_instance_id": "substituted-extension"}
            ),
            "session-alias": lambda resource: resource["session_aliases"][1].update(
                {"session_browser_id": "99"}
            ),
            "missing-identity": lambda resource: resource.pop("browser_identity"),
            "missing-aliases": lambda resource: resource.pop("session_aliases"),
            "missing-tab-id-source": lambda resource: resource.pop("tab_id_source"),
            "changed-tab-id-source": lambda resource: resource.update(
                {"tab_id_source": "adapter-tab-id"}
            ),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temporary:
                workspace = Path(temporary)
                _, plan_path, run_dir = self.initialize_run(workspace)
                code, _, errors = self.preflight(
                    workspace,
                    plan_path,
                    run_dir,
                    available=True,
                    allocations=[allocation()],
                )
                self.assertEqual(0, code, errors)
                setup_path = run_dir / "orchestration" / "setup.json"
                setup = json.loads(setup_path.read_text(encoding="utf-8"))
                mutate(setup["browser_resources"][0])
                atomic_write_json(setup_path, setup)
                code, _, errors = run_cli(
                    "run-next",
                    "--run-dir", str(run_dir),
                    "--evaluated-at", "2026-09-10T14:01:00Z",
                )
                self.assertEqual(3, code)
                self.assertTrue(errors)
                self.assertFalse(
                    (run_dir / "orchestration" / "state.json").exists()
                )

    def test_cli_rejects_self_consistent_resealed_state_bootstrap_substitution(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, plan_path, run_dir = self.initialize_run(workspace)
            code, _, errors = self.preflight(
                workspace,
                plan_path,
                run_dir,
                available=True,
                allocations=[allocation()],
            )
            self.assertEqual(0, code, errors)
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(self.setup(workspace, specialist_alias=True)),
            )
            self.assertEqual(0, code, errors)
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state.pop("content_digest")
            bootstrap = state["browser_bootstrap"]
            bootstrap.pop("content_digest")
            allocation_record = bootstrap["allocations"][0]
            allocation_record["evidence_ids"] = ["substituted-proof"]
            allocation_record["attachment_verification"]["evidence"][0][
                "evidence_id"
            ] = "substituted-proof"
            state["browser_bootstrap"] = seal_artifact(bootstrap)
            atomic_write_json(state_path, seal_artifact(state))
            prior_state = state_path.read_bytes()

            code, _, errors = run_cli(
                "browser-claim-event",
                "--run-dir",
                str(run_dir),
                "--event-type",
                "claim-requested",
                "--assignment-id",
                "functional-a",
                "--claim-id",
                "claim-functional-a",
            )
            self.assertEqual(3, code)
            self.assertIn(
                "differs from persisted bootstrap authority",
                errors[0]["error"]["message"],
            )
            self.assertEqual(prior_state, state_path.read_bytes())
            self.assertEqual(
                [], list((run_dir / "orchestration").glob("*.before.json"))
            )

    def test_lead_owned_degraded_mode_creates_no_specialist_browser_segment(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, plan_path, run_dir = self.initialize_run(workspace)
            code, output, errors = self.preflight(
                workspace, plan_path, run_dir, available=False, allocations=[]
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(
                "unavailable", output[0]["specialist_handoff_capability"]
            )
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(self.setup(workspace)),
            )
            self.assertEqual(0, code, errors)
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                "2026-09-10T14:01:00Z",
            )
            self.assertEqual(0, code, errors)
            schedule = single_run_next_action(output)
            self.assertEqual(
                "orchestration-schedule-required", schedule["reason_code"]
            )
            self.assertEqual("orchestration-schedule-ready", schedule["argv"][1])
            code, _, errors = run_cli(*schedule["argv"][1:])
            self.assertEqual(0, code, errors)
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                "2026-09-10T14:01:00Z",
            )
            self.assertEqual(0, code, errors)
            action = single_run_next_action(output)
            self.assertEqual(
                "browser-binding-open-required", action["reason_code"]
            )
            self.assertEqual(
                build_agent_identity("lead", "lead"), action["required_actor"]
            )
            materialize_browser_binding_input(
                run_dir, action, observed_at="2026-09-10T14:01:00Z"
            )
            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(0, code, errors)
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                "2026-09-10T14:01:00Z",
            )
            self.assertEqual(0, code, errors)
            action = single_run_next_action(output)
            self.assertEqual("claim-request-required", action["reason_code"])
            self.assertEqual(
                build_agent_identity("lead", "lead"), action["required_actor"]
            )
            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(0, code, errors)
            state = validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text())
            )
            self.assertEqual("lead", state["claim_history"][0]["owner_agent_id"])
            self.assertEqual("lead", state["attempt_lineages"][0]["segments"][0]["role"])
            self.assertEqual("lead", state["attempt_lineages"][0]["segments"][0]["executor_agent_id"])

    def test_expired_specialist_binding_is_rejected_before_init(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _, plan_path, run_dir = self.initialize_run(workspace)
            code, _, errors = self.preflight(
                workspace,
                plan_path,
                run_dir,
                available=True,
                allocations=[allocation(binding_status="expired", cleanup_status="closed")],
            )
            self.assertEqual(0, code, errors)
            code, _, errors = run_cli(
                "orchestration-init",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(self.setup(workspace, specialist_alias=True)),
            )
            self.assertEqual(3, code)
            self.assertIn(
                "expired or unresumable specialist binding",
                errors[0]["error"]["message"],
            )
            self.assertFalse((run_dir / "orchestration" / "state.json").exists())


if __name__ == "__main__":
    unittest.main()
