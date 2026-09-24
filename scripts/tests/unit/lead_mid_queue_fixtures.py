"""Small compiled-run fixtures for a Lead takeover after navigation."""
from __future__ import annotations

from pathlib import Path

import qa_harness as qh

from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attest_fixture_browser_binding,
    bootstrap_decision,
    bootstrap_observation,
    lead_attachment_lease_observation,
    renew_attachment_lease,
    revoke_fixture_browser_binding,
)
from scripts.tests.unit.harness_execution_fixtures import reserve_ready_assignment
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_result_fixtures import passing_handoff
from scripts.tests.unit.test_lead_takeover_handoff import LeadTakeoverHandoffTests
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_orchestration_knowledge_gate import setup_for


ASSIGNMENT_ID = "functional-a"


class MidQueueFixture:
    def __init__(self, *, dependent: bool = False, mutating: bool = False, final_fill: bool = False):
        plan = plan_fixture(mode="off")
        plan["contract"]["completion_tier"] = "focused"
        count = 2 if dependent else 1
        plan["coverage"] = plan["coverage"][:count]
        plan["agent_assignments"] = plan["agent_assignments"][:count]
        operation = plan["workflows"][0]["steps"][2 if final_fill else 1]["execution"][0]
        operation.update({
            "operation_id": "fill-buyer-name",
            "action": "fill",
            "target": {"kind": "label", "value": "Name", "exact": True},
            "parameters": {"value": "Test Buyer"},
            "expected": {"predicate": "value-equals", "value": "Test Buyer"},
            "mutation": "update" if mutating else "none",
        })
        refresh_plan_intake(plan)
        self.plan = qh.validate_plan(plan)
        self.packet_set = qh.build_agent_packets(self.plan)
        self.packets = {p["assignment_id"]: p for p in self.packet_set["packets"]}
        self.packet = self.packets[ASSIGNMENT_ID]
        self.actions = self.packet["execution_queue"]["actions"]
        self.interrupted_index = len(self.actions) - 1 if final_fill else 2
        self.setup = setup_for(plan)
        if dependent:
            self.setup["assignments"][1].update(
                depends_on_assignment_ids=[ASSIGNMENT_ID], execution_wave=1
            )
        self.state = qh.build_initial_orchestration_state(
            self.plan, self.setup, self.packets,
            bootstrap_decision(self.plan, self.setup),
        )
        self.projection = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "lead"
        )
        self.helpers = LeadTakeoverHandoffTests()

    def complete(self, state: dict, action: dict) -> dict:
        if action["operation_kind"] != "accessibility-readiness":
            return self.helpers._complete_action(state, action, self.projection)
        before = state["browser_calls"][-1]["before"]
        resource = next(r for r in state["browser_resources"]
                        if r["resource_id"] == before["resource_id"])
        return qh.complete_browser_call(state, {
            **{k: before[k] for k in (
                "call_id", "executor_agent_id", "executor_role", "executor"
            )},
            "status": "completed", "mutation_outcome": "not-applicable",
            "observed": action["expected"], "evidence_ids": [],
            "accessibility": {
                "browser_id": before["browser_id"], "tab_id": before["tab_id"],
                "session_browser_id": before["session_browser_id"],
                "origin": resource["allowed_origins"][0],
                "surface_kind": "document", "readable": True,
                "attributable": True, "control_plane_only": True,
                "summary": "The current executor read the exact bound tab.",
            },
        })

    def interrupted(self, *, mutation_outcome: str = "not-applicable") -> dict:
        state = reserve_ready_assignment(self.state, ASSIGNMENT_ID)
        state = attest_fixture_browser_binding(state, ASSIGNMENT_ID)
        for event in ("claim-requested", "claim-granted", "claim-accepted"):
            state = qh.advance_browser_claim(
                state, event_type=event, assignment_id=ASSIGNMENT_ID,
                claim_id="claim-specialist",
            )
        state = renew_attachment_lease(state, ASSIGNMENT_ID)
        for action in self.actions[:self.interrupted_index]:
            state = qh.start_browser_call(
                state, self.plan, self.packet, action["action_id"],
                evaluated_at=LEASE_EVALUATED_AT,
            )
            state = self.complete(state, action)
        state = qh.start_browser_call(
            state, self.plan, self.packet, self.actions[self.interrupted_index]["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        return self.interrupt_open(state, mutation_outcome=mutation_outcome)

    def interrupt_open(self, state: dict, *, mutation_outcome: str = "not-applicable") -> dict:
        before = state["browser_calls"][-1]["before"]
        return qh.complete_browser_call(state, {
            **{k: before[k] for k in (
                "call_id", "executor_agent_id", "executor_role", "executor"
            )},
            "status": "interrupted", "mutation_outcome": mutation_outcome,
            "observed": {"predicate": "value-equals", "value": ""},
            "evidence_ids": [f"ev-{before['call_id']}-interruption"],
            "interruption_reason": "accessibility-tree-loss",
            "worker_responsive": False,
        })

    def lead_bound(self, state: dict) -> dict:
        state = revoke_fixture_browser_binding(state, ASSIGNMENT_ID, reason="fallback")
        return attest_fixture_browser_binding(state, ASSIGNMENT_ID)

    def request(self, state: dict) -> dict:
        pair = state["browser_calls"][-1]
        return {
            "assignment_id": ASSIGNMENT_ID,
            "failed_call_id": pair["before"]["call_id"],
            "lead_claim_id": "claim-lead", "lead_readiness_call_id": "lead-readiness",
            **{k: pair["after"][k] for k in (
                "status", "interruption_reason", "worker_responsive", "observed", "evidence_ids"
            )},
            "evaluated_at": LEASE_EVALUATED_AT,
            "attachment_lease": lead_attachment_lease_observation(state, ASSIGNMENT_ID),
        }

    def release(self, state: dict) -> dict:
        state = qh.advance_browser_claim(
            state, plan=self.plan, event_type="release-requested",
            assignment_id=ASSIGNMENT_ID, claim_id="claim-lead",
        )
        state = revoke_fixture_browser_binding(state, ASSIGNMENT_ID)
        return qh.advance_browser_claim(
            state, plan=self.plan, event_type="release-confirmed",
            assignment_id=ASSIGNMENT_ID, claim_id="claim-lead",
        )

    def handoff(self, state: dict) -> dict:
        return self.helpers._lead_handoff(self.plan, self.packet, state)

    def materialize(self, workspace: Path, state: dict) -> Path:
        code, output, errors = run_cli(
            "init-run", "--workspace-root", str(workspace),
            "--run-id", self.plan["run_id"], "--as-of", "2026-09-01T00:00:00Z",
        )
        if code != qh.EXIT_OK:
            raise AssertionError(errors)
        run_dir = Path(output[-1]["run_dir"])
        plan_path = run_dir / "plan.json"
        qh.atomic_write_json(plan_path, self.plan)
        qh.atomic_write_json(run_dir / "intake.json", self.plan["contract"]["intake"])
        code, _, errors = run_cli("agent-packets", "--plan", str(plan_path), "--run-dir", str(run_dir))
        if code != qh.EXIT_OK:
            raise AssertionError(errors)
        for filename, artifact in (
            ("state.json", state), ("setup.json", self.setup),
            ("bootstrap-observation.json", bootstrap_observation(self.plan, self.setup)),
            ("browser-bootstrap.json", state["browser_bootstrap"]),
        ):
            qh.atomic_write_json(run_dir / "orchestration" / filename, artifact)
        for lease in state["attachment_leases"]:
            qh.atomic_write_json(run_dir / "orchestration" / "attachment-leases" /
                       lease["assignment_id"] / f"{lease['content_digest'].split(':')[1]}.json", lease)
        return run_dir
