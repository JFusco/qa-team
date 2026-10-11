"""Small fixtures for the Lead-only attachment-lease execution path."""
from __future__ import annotations

from pathlib import Path

import qa_harness as qh
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.test_lead_takeover_handoff import LeadTakeoverHandoffTests
from scripts.tests.unit.test_memory_cli import initialize_run_for_plan, run_cli

EVALUATED_AT = "2026-09-10T14:10:00Z"
ASSIGNMENT_ID = "functional-a"
CLAIM_ID = "claim-functional-a"


def lead_context(*, readonly: bool = False) -> tuple[dict, dict, dict]:
    plan = plan_fixture(mode="off")
    plan["contract"]["completion_tier"] = "focused"
    plan["coverage"] = [plan["coverage"][0]]
    plan["agent_assignments"] = [plan["agent_assignments"][0]]
    if readonly:
        for workflow in plan["workflows"]:
            for step in workflow["steps"]:
                for operation in step["execution"]:
                    operation["mutation"] = "none"
    refresh_plan_intake(plan)
    packet = qh.build_agent_packets(plan)["packets"][0]
    state = LeadTakeoverHandoffTests()._initial_state(plan, packet, lead_owned=True)
    state["parallel_browser_execution"] = "off"
    return plan, packet, qh.validate_orchestration_state(qh.seal_artifact(state))


def materialize_lead_run(workspace: Path, *, readonly: bool = False) -> tuple[Path, dict, dict]:
    plan, packet, state = lead_context(readonly=readonly)
    run_dir = initialize_run_for_plan(workspace, plan)
    qh.atomic_write_json(run_dir / "intake.json", plan["contract"]["intake"])
    plan_path = workspace / "source-plan.json"
    qh.atomic_write_json(plan_path, plan)
    setup = {
        key: state[key] for key in (
            "lead_agent_id", "lead", "browser_resources", "parallel_browser_execution"
        )
    }
    setup["assignments"] = [{
        key: value for key, value in state["assignment_locks"][0].items()
        if key not in {
            "attempt_lineage_id", "case_ids", "packet_digest", "execution_queue_digest",
            "knowledge_depends_on_assignment_ids", "knowledge_wave", "priority",
        }
    }]
    setup_path = run_dir / "orchestration" / "setup.json"
    qh.atomic_write_json(setup_path, setup)
    observation_path = workspace / "bootstrap.json"
    qh.atomic_write_json(observation_path, {
        "coordination": state["browser_bootstrap"]["coordination"], "allocations": [],
    })
    for args in (
        ["agent-packets", "--plan", str(plan_path), "--run-dir", str(run_dir)],
        ["browser-bootstrap-preflight", "--plan", str(plan_path), "--run-dir", str(run_dir),
         "--input", str(observation_path)],
        ["orchestration-init", "--plan", str(plan_path), "--run-dir", str(run_dir),
         "--input", str(setup_path)],
    ):
        code, _, error = run_cli(*args)
        if code != qh.EXIT_OK:
            raise AssertionError(error)
    return run_dir, plan, packet
