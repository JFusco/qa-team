#!/usr/bin/env python3
"""Public CLI coverage for durable browser-binding lane transitions."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.constants import QA_AGENT_ROSTER
from qa_harness_lib.core import (
    atomic_write_json,
    document_digest,
    read_json,
    seal_artifact,
)
from qa_harness_lib.orchestration import (
    assignment_lane_authority_digest,
    seal_browser_binding_attestation,
    seal_browser_binding_revocation,
)
from scripts.tests.unit.harness_browser_fixtures import (
    attest_fixture_browser_binding,
    renew_attachment_lease,
    revoke_fixture_browser_binding,
)
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.run_next_test_fixtures import (
    single_run_next_action,
    validate_cli_run_next_batch,
)
from scripts.tests.unit.test_run_next import materialize_unstarted_run


DIGEST = document_digest({"provider": "binding-cli-test"})


def _reserved_specialist(state: dict) -> tuple[dict, dict, dict]:
    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["status"] == "reserved"
        and item["execution_mode"] == "specialist-owned"
    )
    assignment = next(
        item
        for item in state["assignment_locks"]
        if item["assignment_id"] == lane["assignment_id"]
    )
    resource = next(
        item
        for item in state["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    return lane, assignment, resource


def _attestation(
    state: dict,
    assignment: dict,
    resource: dict,
    *,
    generation: int,
    sequence: int = 1,
    executor_role: str = "specialist",
) -> dict:
    minute = sequence - 1
    return seal_browser_binding_attestation(
        {
            "run_id": state["run_id"],
            "assignment_id": assignment["assignment_id"],
            "assignment_role": assignment["role"],
            "assignment_title": assignment["title"],
            "roster_slot": assignment["roster_slot"],
            "executor_role": executor_role,
            "executor_title": (
                QA_AGENT_ROSTER["lead"]["title"]
                if executor_role == "lead"
                else assignment["title"]
            ),
            "worker_ref_digest": DIGEST,
            "binding_id": f"binding-{assignment['assignment_id']}-{generation}",
            "binding_generation": generation,
            "attestation_sequence": sequence,
            "attestation_method": "open" if sequence == 1 else "resume",
            "status": "attached",
            "browser_resource_id": resource["resource_id"],
            "browser_identity": resource["browser_identity"],
            "provider_tab_id": resource["tab_id"],
            "tab_id_source": resource["tab_id_source"],
            "readable_probe": {
                "method": "accessibility-tree",
                "status": "readable",
                "mutation": "none",
            },
            "provider_attestation_digest": DIGEST,
            "evidence_ids": [f"binding-readable-{generation}-{sequence}"],
            "observed_at": f"2026-09-11T14:{minute:02d}:00Z",
            "lease_expires_at": f"2026-09-11T14:{minute + 5:02d}:00Z",
        }
    )


def _schedule(run_dir: Path) -> dict:
    state_path = run_dir / "orchestration" / "state.json"
    state = read_json(state_path)
    code, _, errors = run_cli(
        "orchestration-schedule-ready",
        "--run-dir",
        str(run_dir),
        "--expected-state-digest",
        state["content_digest"],
    )
    if code != 0:
        raise AssertionError(errors)
    return read_json(state_path)


def _complete_assignment(run_dir: Path, plan: dict, assignment_id: str) -> dict:
    state_path = run_dir / "orchestration" / "state.json"
    state = read_json(state_path)
    packet = read_json(run_dir / "packets" / assignment_id / "packet.json")
    state = attest_fixture_browser_binding(state, assignment_id)
    claim_id = f"claim-{assignment_id}"
    for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
        state = qh.advance_browser_claim(
            state,
            event_type=event_type,
            assignment_id=assignment_id,
            claim_id=claim_id,
        )
    state = renew_attachment_lease(state, assignment_id)
    for execution_action in packet["execution_queue"]["actions"]:
        state = qh.start_browser_call(
            state,
            plan,
            packet,
            execution_action["action_id"],
            evaluated_at="2026-09-10T14:10:00Z",
        )
        before = state["browser_calls"][-1]["before"]
        result = {
            "call_id": before["call_id"],
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
            "status": "completed",
            "mutation_outcome": (
                "applied"
                if execution_action["mutation_intent"]
                else "not-applicable"
            ),
            "observed": execution_action["expected"],
            "evidence_ids": (
                [] if execution_action["checkpoint_id"] == "accessibility-readiness"
                else [f"ev-{execution_action['action_id']}"]
            ),
        }
        if execution_action["action"] == "accessibility-readiness":
            result["accessibility"] = {
                "browser_id": "chrome",
                "tab_id": f"tab-{assignment_id}",
                "session_browser_id": before["session_browser_id"],
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "The assignment tab remained readable.",
            }
        state = qh.complete_browser_call(state, result)
    state = qh.advance_browser_claim(
        state,
        plan=plan,
        event_type="release-requested",
        assignment_id=assignment_id,
        claim_id=claim_id,
    )
    state = revoke_fixture_browser_binding(state, assignment_id)
    state = qh.advance_browser_claim(
        state,
        plan=plan,
        event_type="release-confirmed",
        assignment_id=assignment_id,
        claim_id=claim_id,
    )
    atomic_write_json(state_path, state)
    return state


class BrowserBindingCliTests(unittest.TestCase):
    def test_global_run_next_replenishes_capacity_before_lane_actions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan = materialize_unstarted_run(Path(temporary))
            _schedule(run_dir)
            state = _complete_assignment(run_dir, plan, "functional-a")
            statuses = {
                item["assignment_id"]: item["status"]
                for item in state["assignment_lanes"]
            }
            self.assertEqual("reserved", statuses["ux-accessibility-a"])
            self.assertEqual("pending", statuses["regression-a"])

            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                "2026-09-10T14:10:00Z",
            )
            self.assertEqual(0, code, errors)
            batch = validate_cli_run_next_batch(output)
            self.assertEqual(1, len(batch["actions"]))
            schedule = batch["actions"][0]
            self.assertEqual("orchestration-schedule-required", schedule["reason_code"])
            self.assertIsNone(schedule["assignment"])

            code, _, errors = run_cli(*schedule["argv"][1:])
            self.assertEqual(0, code, errors)
            current = read_json(run_dir / "orchestration" / "state.json")
            statuses = {
                item["assignment_id"]: item["status"]
                for item in current["assignment_lanes"]
            }
            self.assertEqual("reserved", statuses["ux-accessibility-a"])
            self.assertEqual("reserved", statuses["regression-a"])

            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                "2026-09-10T14:10:00Z",
            )
            self.assertEqual(0, code, errors)
            lane_batch = validate_cli_run_next_batch(output)
            self.assertEqual(
                ["functional-a", "ux-accessibility-a"],
                [
                    action["assignment"]["assignment_id"]
                    for action in lane_batch["actions"]
                ],
            )
            self.assertNotIn(
                "orchestration-schedule-required",
                [action["reason_code"] for action in lane_batch["actions"]],
            )

    def test_recovery_lane_emits_and_accepts_one_same_binding_resume(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, _ = materialize_unstarted_run(workspace)
            state = _schedule(run_dir)
            lane, assignment, resource = _reserved_specialist(state)
            opened = _attestation(state, assignment, resource, generation=1)
            input_path = workspace / "binding-attestation.json"
            atomic_write_json(input_path, opened)
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertEqual(0, code, errors)

            state_path = run_dir / "orchestration" / "state.json"
            state = read_json(state_path)
            lane = next(
                item
                for item in state["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            recovering = dict(lane)
            recovering.pop("content_digest")
            recovering.update(
                {
                    "revision": lane["revision"] + 1,
                    "status": "active",
                    "recovery_attempts": 1,
                    "last_transition_id": "recovery-fence-functional-a-test",
                }
            )
            pending = dict(state)
            pending.pop("content_digest")
            pending["generation"] += 1
            pending["assignment_lanes"] = [
                seal_artifact(recovering)
                if item["assignment_id"] == assignment["assignment_id"]
                else item
                for item in state["assignment_lanes"]
            ]
            atomic_write_json(state_path, seal_artifact(pending))

            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                "2026-09-11T14:01:00Z",
                "--assignment-id",
                assignment["assignment_id"],
            )
            self.assertEqual(0, code, errors)
            action = single_run_next_action(output)
            self.assertEqual("browser-binding-resume-required", action["reason_code"])
            self.assertEqual("browser-binding-attest", action["argv"][1])
            self.assertEqual(assignment["assignment_id"], action["required_actor"]["agent_id"])

            resumed = _attestation(
                read_json(state_path), assignment, resource, generation=1, sequence=2
            )
            atomic_write_json(Path(action["required_input"]["path"]), resumed)
            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(0, code, errors)
            current = read_json(state_path)
            lane = next(
                item
                for item in current["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            self.assertEqual("active", lane["status"])
            self.assertEqual(1, lane["recovery_attempts"])
            self.assertEqual(2, len(current["browser_bindings"][0]["attestations"]))

    def test_attest_resume_and_revoke_are_lane_cas_transitions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, _ = materialize_unstarted_run(workspace)
            state = _schedule(run_dir)
            _, assignment, resource = _reserved_specialist(state)
            input_path = workspace / "binding-attestation.json"
            opened = _attestation(state, assignment, resource, generation=1)
            atomic_write_json(input_path, opened)

            code, output, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertEqual(0, code, errors)
            self.assertTrue(Path(output[0]["receipt"]).is_file())
            state = read_json(run_dir / "orchestration" / "state.json")
            lane = next(
                item
                for item in state["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            self.assertEqual("active", lane["status"])
            self.assertEqual(opened["binding_id"], lane["binding_id"])

            resumed = _attestation(
                state, assignment, resource, generation=1, sequence=2
            )
            atomic_write_json(input_path, resumed)
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertEqual(0, code, errors)
            state = read_json(run_dir / "orchestration" / "state.json")
            self.assertEqual(2, len(state["browser_bindings"][0]["attestations"]))

            revocation = seal_browser_binding_revocation(
                {
                    "run_id": state["run_id"],
                    "assignment_id": assignment["assignment_id"],
                    "binding_id": resumed["binding_id"],
                    "binding_generation": 1,
                    "status": "revoked",
                    "reason": "assignment-complete",
                    "provider_attestation_digest": DIGEST,
                    "evidence_ids": ["binding-revoked-complete"],
                    "observed_at": "2026-09-11T14:02:00Z",
                }
            )
            revocation_path = workspace / "binding-revocation.json"
            atomic_write_json(revocation_path, revocation)
            code, output, errors = run_cli(
                "browser-binding-revoke",
                "--run-dir",
                str(run_dir),
                "--input",
                str(revocation_path),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual("reserved", output[0]["lane_status"])
            state = read_json(run_dir / "orchestration" / "state.json")
            lane = next(
                item
                for item in state["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            self.assertIsNone(lane["binding_id"])
            self.assertEqual("revoked", state["browser_bindings"][0]["revocation"]["status"])

            reopened = _attestation(state, assignment, resource, generation=2)
            atomic_write_json(input_path, reopened)
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertEqual(0, code, errors)
            state = read_json(run_dir / "orchestration" / "state.json")
            fallback = seal_browser_binding_revocation(
                {
                    "run_id": state["run_id"],
                    "assignment_id": assignment["assignment_id"],
                    "binding_id": reopened["binding_id"],
                    "binding_generation": 2,
                    "status": "revoked",
                    "reason": "fallback",
                    "provider_attestation_digest": DIGEST,
                    "evidence_ids": ["binding-revoked-fallback"],
                    "observed_at": "2026-09-11T14:03:00Z",
                }
            )
            atomic_write_json(revocation_path, fallback)
            code, output, errors = run_cli(
                "browser-binding-revoke",
                "--run-dir",
                str(run_dir),
                "--input",
                str(revocation_path),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual("fallback-pending", output[0]["lane_status"])
            state = read_json(run_dir / "orchestration" / "state.json")
            lane = next(
                item
                for item in state["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            self.assertEqual("lead-owned-degraded", lane["execution_mode"])
            self.assertIsNone(lane["binding_id"])

    def test_confirmed_run_cancellation_revokes_binding_and_terminally_blocks_lane(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, _ = materialize_unstarted_run(workspace)
            state = _schedule(run_dir)
            _, assignment, resource = _reserved_specialist(state)
            stale_lane = next(
                item for item in state["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            stale_revision = stale_lane["revision"]
            stale_digest = assignment_lane_authority_digest(
                state, assignment["assignment_id"]
            )
            input_path = workspace / "binding-attestation.json"
            opened = _attestation(state, assignment, resource, generation=1)
            atomic_write_json(input_path, opened)
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertEqual(0, code, errors)
            state = read_json(run_dir / "orchestration" / "state.json")
            revocation = seal_browser_binding_revocation(
                {
                    "run_id": state["run_id"],
                    "assignment_id": assignment["assignment_id"],
                    "binding_id": opened["binding_id"],
                    "binding_generation": 1,
                    "status": "revoked",
                    "reason": "run-cancelled",
                    "provider_attestation_digest": DIGEST,
                    "evidence_ids": ["provider-confirmed-run-cancelled"],
                    "observed_at": "2026-09-11T14:02:00Z",
                }
            )
            revocation_path = workspace / "binding-revocation.json"
            atomic_write_json(revocation_path, revocation)
            code, _, errors = run_cli(
                "browser-binding-revoke",
                "--run-dir",
                str(run_dir),
                "--input",
                str(revocation_path),
                "--expected-lane-revision",
                str(stale_revision),
                "--expected-lane-digest",
                stale_digest,
            )
            self.assertNotEqual(0, code)
            self.assertEqual("ORCHESTRATION_LANE_CONFLICT", errors[0]["error"]["code"])
            code, output, errors = run_cli(
                "browser-binding-revoke",
                "--run-dir",
                str(run_dir),
                "--input",
                str(revocation_path),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual("blocked", output[0]["lane_status"])
            state = read_json(run_dir / "orchestration" / "state.json")
            lane = next(
                item for item in state["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            self.assertEqual("blocked", lane["status"])
            self.assertIsNone(lane["binding_id"])
            blocker = next(
                item for item in state["blockers"]
                if item["blocker_id"] == lane["blocker_id"]
            )
            self.assertEqual("qa-orchestration", blocker["domain"])
            self.assertEqual("run-cancelled", blocker["code"])
            self.assertEqual("terminal", blocker["recoverability"])
            self.assertEqual(revocation["evidence_ids"], blocker["evidence_ids"])
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertNotEqual(0, code)
            self.assertIn("reserved assignment lane", errors[0]["error"]["message"])

    def test_run_cancellation_rejects_an_unresolved_browser_call(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, plan = materialize_unstarted_run(workspace)
            state = _schedule(run_dir)
            _, assignment, resource = _reserved_specialist(state)
            opened = _attestation(state, assignment, resource, generation=1)
            input_path = workspace / "binding-attestation.json"
            atomic_write_json(input_path, opened)
            code, _, errors = run_cli(
                "browser-binding-attest", "--run-dir", str(run_dir),
                "--input", str(input_path),
            )
            self.assertEqual(0, code, errors)
            state_path = run_dir / "orchestration" / "state.json"
            state = read_json(state_path)
            claim_id = f"claim-{assignment['assignment_id']}"
            for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
                state = qh.advance_browser_claim(
                    state,
                    event_type=event_type,
                    assignment_id=assignment["assignment_id"],
                    claim_id=claim_id,
                )
            state = renew_attachment_lease(state, assignment["assignment_id"])
            packet = read_json(
                run_dir / "packets" / assignment["assignment_id"] / "packet.json"
            )
            state = qh.start_browser_call(
                state,
                plan,
                packet,
                packet["execution_queue"]["actions"][0]["action_id"],
                evaluated_at="2026-09-10T14:10:00Z",
            )
            atomic_write_json(state_path, state)
            revocation = seal_browser_binding_revocation(
                {
                    "run_id": state["run_id"],
                    "assignment_id": assignment["assignment_id"],
                    "binding_id": opened["binding_id"],
                    "binding_generation": 1,
                    "status": "revoked",
                    "reason": "run-cancelled",
                    "provider_attestation_digest": DIGEST,
                    "evidence_ids": ["provider-confirmed-run-cancelled"],
                    "observed_at": "2026-09-11T14:02:00Z",
                }
            )
            revocation_path = workspace / "binding-revocation.json"
            atomic_write_json(revocation_path, revocation)
            code, _, errors = run_cli(
                "browser-binding-revoke", "--run-dir", str(run_dir),
                "--input", str(revocation_path),
            )
            self.assertNotEqual(0, code)
            self.assertIn("assignment call to close", errors[0]["error"]["message"])
            current = read_json(state_path)
            lane = next(
                item for item in current["assignment_lanes"]
                if item["assignment_id"] == assignment["assignment_id"]
            )
            self.assertEqual(opened["binding_id"], lane["binding_id"])
            self.assertEqual("active", lane["status"])

    def test_role_generation_and_lane_cas_fences_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_dir, _ = materialize_unstarted_run(workspace)
            state = _schedule(run_dir)
            lane, assignment, resource = _reserved_specialist(state)
            stale_digest = assignment_lane_authority_digest(
                state, assignment["assignment_id"]
            )
            input_path = workspace / "binding-attestation.json"

            wrong_role = _attestation(
                state, assignment, resource, generation=1, executor_role="lead"
            )
            atomic_write_json(input_path, wrong_role)
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertNotEqual(0, code)
            self.assertIn("does not match assignment lane mode", errors[0]["error"]["message"])

            opened = _attestation(state, assignment, resource, generation=1)
            atomic_write_json(input_path, opened)
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
            )
            self.assertEqual(0, code, errors)

            resumed = _attestation(
                state, assignment, resource, generation=1, sequence=2
            )
            atomic_write_json(input_path, resumed)
            code, _, errors = run_cli(
                "browser-binding-attest",
                "--run-dir",
                str(run_dir),
                "--input",
                str(input_path),
                "--expected-lane-revision",
                str(lane["revision"]),
                "--expected-lane-digest",
                stale_digest,
            )
            self.assertNotEqual(0, code)
            self.assertEqual("ORCHESTRATION_LANE_CONFLICT", errors[0]["error"]["code"])


if __name__ == "__main__":
    unittest.main()
