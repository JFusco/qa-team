#!/usr/bin/env python3
"""Adversarial coverage for short-lived browser attachment authority."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attest_fixture_browser_binding,
    attachment_lease_observation,
    bootstrap_observation,
    renew_attachment_lease,
)
from scripts.tests.unit.harness_execution_fixtures import reserve_ready_assignment
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.test_orchestration_knowledge_gate import setup_for
from scripts.tests.unit.test_run_next import materialize_unstarted_run
from scripts.tests.unit.run_next_test_fixtures import (
    materialize_browser_binding_input,
    single_run_next_action,
)

ASSIGNMENT_ID = "functional-a"
CLAIM_ID = "claim-functional-a"


def claimed_context(
    *, bootstrap_method: str = "get-tab", adapter_tab_fallback: bool = False
) -> tuple[dict, dict, dict]:
    plan = qh.validate_plan(plan_fixture(mode="off"))
    packet_set = qh.build_agent_packets(plan)
    packet = next(
        item for item in packet_set["packets"]
        if item["assignment_id"] == ASSIGNMENT_ID
    )
    setup = setup_for(plan)
    if adapter_tab_fallback:
        resource = next(
            item for item in setup["browser_resources"]
            if item["resource_id"] == f"browser-{ASSIGNMENT_ID}"
        )
        resource["tab_id"] = "adapter-tab-functional-a"
        resource["tab_id_source"] = "adapter-tab-id"
    bootstrap = qh.build_browser_bootstrap_decision(
        run_id=plan["run_id"],
        plan_digest=qh.document_digest(plan),
        observation=bootstrap_observation(
            plan, setup, verification_method=bootstrap_method
        ),
    )
    state = qh.build_initial_orchestration_state(
        plan,
        setup,
        {item["assignment_id"]: item for item in packet_set["packets"]},
        bootstrap,
    )
    state = reserve_ready_assignment(state, ASSIGNMENT_ID)
    state = attest_fixture_browser_binding(state, ASSIGNMENT_ID)
    for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
        state = qh.advance_browser_claim(
            state, event_type=event_type, assignment_id=ASSIGNMENT_ID,
            claim_id=CLAIM_ID,
        )
    return plan, packet, state


class BrowserAttachmentLeaseTests(unittest.TestCase):
    def test_equivalent_rfc3339_spellings_share_one_lease_instant(self) -> None:
        _, _, state = claimed_context()
        issued_at = "2026-09-11T07:43:05.168000Z"
        observation = attachment_lease_observation(
            state, ASSIGNMENT_ID, issued_at=issued_at
        )
        observation["attachment_verification"]["observed_at"] = (
            "2026-09-11T03:43:05.168-04:00"
        )

        updated = qh.renew_browser_attachment_lease(
            state,
            observation,
            evaluated_at="2026-09-11T07:43:05.168Z",
        )

        self.assertEqual(issued_at, updated["attachment_leases"][-1]["issued_at"])

        different = attachment_lease_observation(
            state, ASSIGNMENT_ID, issued_at="2026-09-11T07:43:05.169000Z"
        )
        with self.assertRaisesRegex(qh.HarnessError, "command evaluated_at"):
            qh.renew_browser_attachment_lease(
                state,
                different,
                evaluated_at="2026-09-11T07:43:05.168Z",
            )

    def test_valid_lease_is_consumed_by_exact_call_start(self) -> None:
        plan, packet, state = claimed_context()
        state = renew_attachment_lease(state, ASSIGNMENT_ID)
        lease = state["attachment_leases"][-1]
        action = packet["execution_queue"]["actions"][0]
        started = qh.start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        self.assertEqual(
            lease["content_digest"],
            started["browser_calls"][-1]["before"]["attachment_lease_digest"],
        )

    def test_create_allocation_and_existing_handle_renewal_are_supported(self) -> None:
        plan, packet, state = claimed_context(
            bootstrap_method="create-browser-tab", adapter_tab_fallback=True
        )
        create_observation = attachment_lease_observation(
            state, ASSIGNMENT_ID, verification_method="create-browser-tab"
        )
        state = qh.renew_browser_attachment_lease(
            state, create_observation, evaluated_at=LEASE_EVALUATED_AT
        )
        first = state["attachment_leases"][-1]
        self.assertEqual(
            "create-browser-tab",
            first["attachment_verification"]["verification_method"],
        )
        self.assertEqual("adapter-tab-id", first["tab_id_source"])
        action = packet["execution_queue"]["actions"][0]
        state = qh.start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        before = state["browser_calls"][-1]["before"]
        state = qh.complete_browser_call(state, {
            "call_id": before["call_id"],
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
            "status": "completed",
            "mutation_outcome": "not-applicable",
            "observed": action["expected"],
            "evidence_ids": [],
            "accessibility": {
                "browser_id": before["browser_id"],
                "tab_id": before["tab_id"],
                "session_browser_id": before["session_browser_id"],
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "The created tab handle remained readable.",
            },
        })
        renewal_at = "2026-09-10T14:15:00Z"
        renewal = attachment_lease_observation(
            state,
            ASSIGNMENT_ID,
            issued_at=renewal_at,
            verification_method="existing-tab-handle",
        )
        state = qh.renew_browser_attachment_lease(
            state, renewal, evaluated_at=renewal_at
        )
        self.assertEqual(
            "existing-tab-handle",
            state["attachment_leases"][-1]["attachment_verification"][
                "verification_method"
            ],
        )

        unbound_create = attachment_lease_observation(
            state, ASSIGNMENT_ID, issued_at="2026-09-10T14:20:00Z"
        )
        unbound_create["attachment_verification"]["verification_method"] = (
            "create-browser-tab"
        )
        with self.assertRaisesRegex(qh.HarnessError, "bound run allocation"):
            qh.renew_browser_attachment_lease(
                state, unbound_create, evaluated_at="2026-09-10T14:20:00Z"
            )

    def test_missing_or_expired_lease_fails_closed(self) -> None:
        plan, packet, state = claimed_context()
        action_id = packet["execution_queue"]["actions"][0]["action_id"]
        with self.assertRaisesRegex(qh.HarnessError, "attachment lease"):
            qh.start_browser_call(
                state, plan, packet, action_id,
                evaluated_at=LEASE_EVALUATED_AT,
            )
        state = renew_attachment_lease(state, ASSIGNMENT_ID)
        with self.assertRaisesRegex(qh.HarnessError, "precedes"):
            qh.start_browser_call(
                state, plan, packet, action_id,
                evaluated_at="2026-09-10T14:09:59Z",
            )
        with self.assertRaisesRegex(qh.HarnessError, "attachment lease"):
            qh.start_browser_call(
                state, plan, packet, action_id,
                evaluated_at="2026-09-10T14:15:00Z",
            )

    def test_call_evaluation_time_is_sealed_bounded_and_nondecreasing(self) -> None:
        plan, packet, state = claimed_context()
        state = renew_attachment_lease(state, ASSIGNMENT_ID)
        first_action = packet["execution_queue"]["actions"][0]
        state = qh.start_browser_call(
            state, plan, packet, first_action["action_id"],
            evaluated_at="2026-09-10T14:11:00Z",
        )
        before = state["browser_calls"][-1]["before"]
        state = qh.complete_browser_call(state, {
            "call_id": before["call_id"],
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
            "status": "completed",
            "mutation_outcome": "not-applicable",
            "observed": first_action["expected"],
            "evidence_ids": [],
            "accessibility": {
                "browser_id": before["browser_id"],
                "tab_id": before["tab_id"],
                "session_browser_id": before["session_browser_id"],
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "The exact claimed tab exposed a readable document.",
            },
        })
        second_action = packet["execution_queue"]["actions"][1]
        state = qh.start_browser_call(
            state, plan, packet, second_action["action_id"],
            evaluated_at="2026-09-10T14:11:00Z",
        )
        tampered = copy.deepcopy(state)
        tampered.pop("content_digest")
        second_before = tampered["browser_calls"][-1]["before"]
        second_before.pop("content_digest")
        second_before["evaluated_at"] = "2026-09-10T14:10:30Z"
        tampered["browser_calls"][-1]["before"] = qh.seal_artifact(second_before)
        with self.assertRaisesRegex(qh.HarnessError, "nondecreasing"):
            qh.validate_orchestration_state(
                qh.seal_artifact(tampered), allow_open_final=True
            )

        outside = copy.deepcopy(state)
        outside.pop("content_digest")
        outside_before = outside["browser_calls"][-1]["before"]
        outside_before.pop("content_digest")
        outside_before["evaluated_at"] = "2026-09-10T14:15:00Z"
        outside["browser_calls"][-1]["before"] = qh.seal_artifact(outside_before)
        with self.assertRaisesRegex(qh.HarnessError, "outside its attachment lease"):
            qh.validate_orchestration_state(
                qh.seal_artifact(outside), allow_open_final=True
            )

    def test_get_tab_coordinate_actor_status_and_evidence_tampering_fails(self) -> None:
        _, _, state = claimed_context()
        mutations = {
            "provider-tab": lambda row: row["attachment_verification"].update(
                provider_tab_id="provider-tab-other"
            ),
            "browser": lambda row: row["attachment_verification"].update(
                browser_id="edge"
            ),
            "browser-identity": lambda row: row["attachment_verification"][
                "browser_identity"
            ].update(extension_instance_id="extension-other"),
            "agent": lambda row: row["attachment_verification"]["specialist"].update(
                agent_id="regression-a"
            ),
            "status": lambda row: row["attachment_verification"].update(status="failed"),
            "evidence": lambda row: row["attachment_verification"].update(evidence=[]),
            "inventory-only": lambda row: row["attachment_verification"].update(
                verification_method="get-state"
            ),
            "tab-id-source": lambda row: row["attachment_verification"].update(
                tab_id_source="adapter-tab-id"
            ),
            "stale-probe-time": lambda row: row["attachment_verification"].update(
                observed_at="2026-09-10T14:09:59Z"
            ),
            "mutating-probe": lambda row: row["attachment_verification"][
                "readable_probe"
            ].update(mutation="update"),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label):
                observation = attachment_lease_observation(state, ASSIGNMENT_ID)
                mutate(observation)
                with self.assertRaises(qh.HarnessError):
                    qh.renew_browser_attachment_lease(
                        state, observation, evaluated_at=LEASE_EVALUATED_AT
                    )

    def test_task_packet_and_sealed_lease_tampering_fails(self) -> None:
        _, _, state = claimed_context()
        for field, value in (
            ("task_label", "regression_qa_specialist"),
            ("packet_digest", "sha256:" + "f" * 64),
        ):
            with self.subTest(field=field):
                observation = attachment_lease_observation(state, ASSIGNMENT_ID)
                observation[field] = value
                with self.assertRaisesRegex(qh.HarnessError, "assignment authority"):
                    qh.renew_browser_attachment_lease(
                        state, observation, evaluated_at=LEASE_EVALUATED_AT
                    )
        stale_sequence = attachment_lease_observation(state, ASSIGNMENT_ID)
        stale_sequence["lease_sequence"] += 1
        with self.assertRaisesRegex(qh.HarnessError, "stale or skips"):
            qh.renew_browser_attachment_lease(
                state, stale_sequence, evaluated_at=LEASE_EVALUATED_AT
            )
        state = renew_attachment_lease(state, ASSIGNMENT_ID)
        for field, value in (
            ("task_label", "regression_qa_specialist"),
            ("packet_digest", "sha256:" + "e" * 64),
            ("attachment_digest", "sha256:" + "d" * 64),
        ):
            with self.subTest(sealed_field=field):
                tampered = copy.deepcopy(state)
                tampered.pop("content_digest")
                lease = tampered["attachment_leases"][-1]
                lease.pop("content_digest")
                lease[field] = value
                tampered["attachment_leases"][-1] = qh.seal_artifact(lease)
                with self.assertRaises(qh.HarnessError):
                    qh.validate_orchestration_state(qh.seal_artifact(tampered))

    def test_public_cli_retains_prior_consumed_receipt_after_renewal(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, _ = materialize_unstarted_run(workspace)
            code, output, errors = run_cli(
                "run-next", "--run-dir", str(run_dir),
                "--evaluated-at", LEASE_EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            schedule = single_run_next_action(output)
            self.assertEqual(
                "orchestration-schedule-required", schedule["reason_code"]
            )
            code, _, errors = run_cli(*schedule["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            code, output, errors = run_cli(
                "run-next", "--run-dir", str(run_dir),
                "--evaluated-at", LEASE_EVALUATED_AT,
                "--assignment-id", ASSIGNMENT_ID,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            binding = single_run_next_action(output)
            self.assertEqual(
                "browser-binding-open-required", binding["reason_code"]
            )
            materialize_browser_binding_input(run_dir, binding)
            code, _, errors = run_cli(*binding["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
                code, _, errors = run_cli(
                    "browser-claim-event", "--run-dir", str(run_dir),
                    "--event-type", event_type, "--assignment-id", ASSIGNMENT_ID,
                    "--claim-id", CLAIM_ID,
                )
                self.assertEqual(qh.EXIT_OK, code, errors)

            initial_state = json.loads(
                (run_dir / "orchestration" / "state.json").read_text()
            )
            wrong_input = workspace / "substituted-attachment-lease.json"
            qh.atomic_write_json(
                wrong_input,
                attachment_lease_observation(initial_state, ASSIGNMENT_ID),
            )
            code, _, errors = run_cli(
                "browser-attachment-lease", "--run-dir", str(run_dir),
                "--input", str(wrong_input),
                "--evaluated-at", LEASE_EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_VALIDATION, code, errors)

            def issue(at: str, reason: str) -> tuple[Path, Path]:
                state = json.loads(
                    (run_dir / "orchestration" / "state.json").read_text()
                )
                code, actions, errors = run_cli(
                    "run-next", "--run-dir", str(run_dir),
                    "--evaluated-at", at,
                    "--assignment-id", ASSIGNMENT_ID,
                )
                self.assertEqual(qh.EXIT_OK, code, errors)
                action = single_run_next_action(actions)
                self.assertEqual(reason, action["reason_code"])
                input_path = Path(action["required_input"]["path"])
                source = input_path
                qh.atomic_write_json(
                    source,
                    attachment_lease_observation(
                        state, ASSIGNMENT_ID, issued_at=at
                    ),
                )
                self.assertEqual(
                    qh.attachment_lease_input_path(run_dir, state, ASSIGNMENT_ID),
                    source,
                )
                code, output, errors = run_cli(
                    "browser-attachment-lease", "--run-dir", str(run_dir),
                    "--input", str(source), "--evaluated-at", at,
                )
                self.assertEqual(qh.EXIT_OK, code, errors)
                return Path(output[0]["receipt"]), source

            first_receipt, first_input = issue(
                LEASE_EVALUATED_AT, "browser-attachment-lease-required"
            )
            first_bytes = first_receipt.read_bytes()
            first_input_bytes = first_input.read_bytes()
            packet = json.loads(
                (run_dir / "packets" / ASSIGNMENT_ID / "packet.json").read_text()
            )
            action = packet["execution_queue"]["actions"][0]
            before_bytes = (run_dir / "orchestration" / "state.json").read_bytes()
            code, output, errors = run_cli(
                "run-next", "--run-dir", str(run_dir),
                "--evaluated-at", "2026-09-10T14:14:59Z",
                "--assignment-id", ASSIGNMENT_ID,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertEqual(
                "browser-attachment-lease-renewal-required",
                single_run_next_action(output)["reason_code"],
            )
            code, _, errors = run_cli(
                "browser-call-start", "--run-dir", str(run_dir),
                "--action-id", action["action_id"],
                "--evaluated-at", "2026-09-10T14:14:59Z",
            )
            self.assertEqual(qh.EXIT_VALIDATION, code, errors)
            self.assertEqual(
                before_bytes,
                (run_dir / "orchestration" / "state.json").read_bytes(),
            )
            code, output, errors = run_cli(
                "browser-call-start", "--run-dir", str(run_dir),
                "--action-id", action["action_id"],
                "--evaluated-at", LEASE_EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            state = json.loads((run_dir / "orchestration" / "state.json").read_text())
            before = state["browser_calls"][-1]["before"]
            result = write_json(workspace / "result.json", {
                "call_id": output[0]["call_id"],
                "executor_agent_id": before["executor_agent_id"],
                "executor_role": before["executor_role"],
                "executor": before["executor"],
                "status": "completed",
                "mutation_outcome": "not-applicable",
                "observed": action["expected"],
                "evidence_ids": [],
                "accessibility": {
                    "browser_id": "chrome",
                    "tab_id": f"tab-{ASSIGNMENT_ID}",
                    "session_browser_id": ASSIGNMENT_ID,
                    "origin": "https://staging.example.test",
                    "surface_kind": "document",
                    "readable": True,
                    "attributable": True,
                    "control_plane_only": True,
                    "summary": "readable",
                },
            })
            code, _, errors = run_cli(
                "browser-call-complete", "--run-dir", str(run_dir),
                "--input", str(result),
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            completed = json.loads(
                (run_dir / "orchestration" / "state.json").read_text()
            )["browser_calls"][-1]
            self.assertEqual(
                completed["before"]["evaluated_at"],
                completed["after"]["evaluated_at"],
            )
            second_receipt, second_input = issue(
                "2026-09-10T14:15:00Z",
                "browser-attachment-lease-renewal-required",
            )
            self.assertNotEqual(first_receipt, second_receipt)
            self.assertNotEqual(first_input, second_input)
            self.assertEqual(first_bytes, first_receipt.read_bytes())
            self.assertEqual(first_input_bytes, first_input.read_bytes())
            state = qh.validate_orchestration_state(
                json.loads((run_dir / "orchestration" / "state.json").read_text()),
                allow_open_final=True,
            )
            self.assertEqual(2, len(state["attachment_leases"]))
            self.assertEqual(
                [1, 2],
                [item["lease_sequence"] for item in state["attachment_leases"]],
            )
            self.assertEqual(
                state["attachment_leases"][0]["content_digest"],
                state["browser_calls"][0]["before"]["attachment_lease_digest"],
            )


if __name__ == "__main__":
    unittest.main()
