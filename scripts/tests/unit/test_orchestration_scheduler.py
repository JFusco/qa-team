#!/usr/bin/env python3
"""Focused coverage for assignment-local execution-mode scheduling."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import seal_artifact
from qa_harness_lib.orchestration.lanes import build_assignment_lanes
from qa_harness_lib.orchestration.lanes import validate_assignment_lane
from qa_harness_lib.orchestration.scheduler import (
    derive_assignment_execution_modes,
    schedule_ready_assignments,
)
from scripts.tests.unit.test_orchestration_lanes import assignment, resource


def allocation(assignment_id: str, resource_id: str, *, ready: bool) -> dict:
    return {
        "specialist_agent_id": assignment_id,
        "browser_resource_id": resource_id,
        "outcome": "ready" if ready else "allocation-failed",
        "binding_status": "live" if ready else "unresumable",
    }


class OrchestrationSchedulerTests(unittest.TestCase):
    def state(self, *, parallel: str = "auto") -> dict:
        resources = [resource("browser-a", "auth-a"), resource("browser-b", "auth-b")]
        assignments = [
            assignment("functional-a", "functional", "browser-a", "auth-a"),
            assignment("regression-a", "regression", "browser-b", "auth-b"),
        ]
        return {
            "generation": 0,
            "parallel_browser_execution": parallel,
            "browser_resources": resources,
            "assignment_locks": assignments,
            "assignment_lanes": build_assignment_lanes(assignments),
            "browser_bootstrap": {
                "coordination": {},
                "allocations": [
                    allocation("functional-a", "browser-a", ready=True),
                    allocation("regression-a", "browser-b", ready=False),
                ],
            },
            "content_digest": "sha256:" + "a" * 64,
        }

    def test_one_failed_specialist_degrades_only_its_lane(self) -> None:
        state = self.state()
        self.assertEqual(
            {
                "functional-a": "specialist-owned",
                "regression-a": "lead-owned-degraded",
            },
            derive_assignment_execution_modes(state),
        )
        scheduled, selected = schedule_ready_assignments(state)
        self.assertEqual(["functional-a", "regression-a"], selected)
        self.assertEqual(1, scheduled["generation"])
        by_id = {
            lane["assignment_id"]: lane for lane in scheduled["assignment_lanes"]
        }
        self.assertEqual("specialist-owned", by_id["functional-a"]["execution_mode"])
        self.assertEqual(
            "lead-owned-degraded", by_id["regression-a"]["execution_mode"]
        )

    def test_parallel_off_is_a_single_lead_lane_rollback(self) -> None:
        state = self.state(parallel="off")
        scheduled, selected = schedule_ready_assignments(state)
        self.assertEqual(["functional-a"], selected)
        selected_lane = next(
            lane
            for lane in scheduled["assignment_lanes"]
            if lane["assignment_id"] == "functional-a"
        )
        self.assertEqual("lead-owned-degraded", selected_lane["execution_mode"])

    def test_no_ready_lane_is_an_exact_noop(self) -> None:
        state = self.state()
        reserved = []
        for lane in state["assignment_lanes"]:
            updated = dict(lane)
            updated.pop("content_digest")
            updated.update(
                {
                    "revision": 1,
                    "status": "reserved",
                    "execution_mode": "specialist-owned",
                    "dispatch_id": f"dispatch-{lane['assignment_id']}-1",
                    "last_transition_id": f"reserve-{lane['assignment_id']}-1",
                }
            )
            reserved.append(validate_assignment_lane(seal_artifact(updated)))
        state["assignment_lanes"] = reserved
        scheduled, selected = schedule_ready_assignments(state)
        self.assertEqual([], selected)
        self.assertEqual(state, scheduled)


if __name__ == "__main__":
    unittest.main()
