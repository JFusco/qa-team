"""Execution helpers kept outside the bounded run-next test module."""
from __future__ import annotations

import unittest
from pathlib import Path
from typing import Any

import qa_harness as qh
from qa_harness_lib.orchestration.run_next_batch import validate_run_next_batch

from scripts.tests.unit.harness_browser_fixtures import (
    attest_fixture_browser_binding,
    browser_binding_attestation,
    browser_binding_revocation,
    renew_attachment_lease,
    revoke_fixture_browser_binding,
)
from scripts.tests.unit.harness_execution_fixtures import reserve_ready_assignment
from scripts.tests.unit.test_memory_cli import run_cli

EVALUATED_AT = "2026-09-10T14:10:00Z"
UX_ASSIGNMENT_ID = "ux-accessibility-a"


class RunNextCliTestCase(unittest.TestCase):
    """Shared batch-aware run-next CLI assertions for split test modules."""

    def _run_next_batch(self, run_dir: Path) -> dict:
        code, output, errors = run_cli(
            "run-next",
            "--run-dir", str(run_dir),
            "--evaluated-at", EVALUATED_AT,
        )
        self.assertEqual(qh.EXIT_OK, code, errors)
        return validate_cli_run_next_batch(output)

    def _run_next(self, run_dir: Path) -> dict:
        return single_run_next_action(self._run_next_output(run_dir))

    def _run_next_output(
        self, run_dir: Path, *, assignment_id: str | None = None
    ) -> list[dict]:
        arguments = [
            "run-next",
            "--run-dir", str(run_dir),
            "--evaluated-at", EVALUATED_AT,
        ]
        if assignment_id is not None:
            arguments.extend(["--assignment-id", assignment_id])
        code, output, errors = run_cli(*arguments)
        self.assertEqual(qh.EXIT_OK, code, errors)
        return output

    def _run_next_for(self, run_dir: Path, assignment_id: str) -> dict:
        return single_run_next_action(
            self._run_next_output(run_dir, assignment_id=assignment_id)
        )

    def _reserve_ready_assignments(self, run_dir: Path) -> dict:
        action = self._run_next(run_dir)
        self.assertEqual("orchestration-schedule-required", action["reason_code"])
        self.assertEqual("orchestration-schedule-ready", action["argv"][1])
        code, _, errors = run_cli(*action["argv"][1:])
        self.assertEqual(qh.EXIT_OK, code, errors)
        return action

    def _execute_binding_open(
        self,
        run_dir: Path,
        assignment_id: str,
        action: dict | None = None,
    ) -> dict:
        action = action or self._run_next_for(run_dir, assignment_id)
        self.assertEqual("input-required", action["action_kind"])
        self.assertEqual("browser-binding-open-required", action["reason_code"])
        materialize_browser_binding_input(run_dir, action)
        code, _, errors = run_cli(*action["argv"][1:])
        self.assertEqual(qh.EXIT_OK, code, errors)
        return action


def validate_cli_run_next_batch(
    output: list[dict[str, Any]],
) -> dict[str, Any]:
    """Validate the one JSON-line envelope emitted by the run-next CLI."""

    if len(output) != 1:
        raise AssertionError("run-next must emit exactly one batch envelope")
    return validate_run_next_batch(output[0])


def single_run_next_action(
    output: list[dict[str, Any]],
) -> dict[str, Any]:
    """Return the sole independently sealed action from a validated batch."""

    batch = validate_cli_run_next_batch(output)
    if len(batch["actions"]) != 1:
        raise AssertionError(
            f"expected one run-next action, received {len(batch['actions'])} "
            f"with disposition {batch['disposition']}"
        )
    return batch["actions"][0]


def materialize_browser_binding_input(
    run_dir: Any,
    action: dict[str, Any],
    *,
    observed_at: str = EVALUATED_AT,
) -> dict[str, Any]:
    """Write the exact sealed binding input requested by a run-next action."""

    assignment_id = action["assignment"]["assignment_id"]
    state = qh.read_json(run_dir / "orchestration" / "state.json")
    if action["reason_code"] == "browser-binding-open-required":
        value = browser_binding_attestation(
            state, assignment_id, observed_at=observed_at
        )
    elif action["reason_code"] == "browser-binding-revocation-required":
        value = browser_binding_revocation(
            state, assignment_id, observed_at=observed_at
        )
    else:
        raise AssertionError(
            f"run-next action is not a binding input: {action['reason_code']}"
        )
    qh.atomic_write_json(Path(action["required_input"]["path"]), value)
    return value


def finish_ux_assignment(state: dict, plan: dict) -> dict:
    state = reserve_ready_assignment(state, UX_ASSIGNMENT_ID)
    state = attest_fixture_browser_binding(state, UX_ASSIGNMENT_ID)
    claim_id = "claim-ux-accessibility-a"
    for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
        state = qh.advance_browser_claim(
            state, event_type=event_type, assignment_id=UX_ASSIGNMENT_ID,
            claim_id=claim_id,
        )
    packet = next(
        item for item in qh.build_agent_packets(plan)["packets"]
        if item["assignment_id"] == UX_ASSIGNMENT_ID
    )
    state = renew_attachment_lease(
        state, UX_ASSIGNMENT_ID, evaluated_at=EVALUATED_AT
    )
    for action in packet["execution_queue"]["actions"]:
        state = qh.start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=EVALUATED_AT,
        )
        before = state["browser_calls"][-1]["before"]
        result = {
            "call_id": before["call_id"],
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
            "status": "completed",
            "mutation_outcome": "applied" if action["mutation_intent"] else "not-applicable",
            "observed": action["expected"],
            "evidence_ids": (
                [] if action["checkpoint_id"] == "accessibility-readiness"
                else [f"ev-{action['action_id']}"]
            ),
        }
        if action["action"] == "accessibility-readiness":
            result["accessibility"] = {
                "browser_id": "chrome",
                "tab_id": "tab-ux-accessibility-a",
                "session_browser_id": "ux-accessibility-a",
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "readable",
            }
        state = qh.complete_browser_call(state, result)
    state = qh.advance_browser_claim(
        state, plan=plan, event_type="release-requested",
        assignment_id=UX_ASSIGNMENT_ID, claim_id=claim_id,
    )
    state = revoke_fixture_browser_binding(state, UX_ASSIGNMENT_ID)
    state = qh.advance_browser_claim(
        state, plan=plan, event_type="release-confirmed",
        assignment_id=UX_ASSIGNMENT_ID, claim_id=claim_id,
    )
    return state
