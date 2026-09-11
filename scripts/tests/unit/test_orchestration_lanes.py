#!/usr/bin/env python3
"""Focused tests for deterministic per-assignment lane scheduling."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.constants import QA_AGENT_ROSTER, SCHEMA_VERSION
from qa_harness_lib.core import document_digest, seal_artifact
from qa_harness_lib.orchestration.lanes import (
    build_assignment_lanes,
    reserve_conflict_free_ready_lanes,
    select_conflict_free_ready_assignments,
    transition_assignment_to_lead_fallback,
    validate_assignment_lane,
)


DIGEST = document_digest({"fixture": True})


def resource(resource_id: str, authentication_id: str) -> dict:
    return {
        "resource_id": resource_id,
        "browser_id": "chrome-qa-extension",
        "tab_id": f"tab-{resource_id}",
        "tab_id_source": "provider-tab-id",
        "browser_identity": {
            "browser_family": "chrome",
            "profile_name": resource_id,
            "extension_instance_id": f"extension-{resource_id}",
        },
        "session_aliases": [
            {"agent_id": "qa-lead", "session_browser_id": resource_id}
        ],
        "authentication_state_id": authentication_id,
        "allowed_origins": ["https://staging.example.test"],
        "capture_capability": "available",
    }


def assignment(
    assignment_id: str,
    role: str,
    resource_id: str,
    authentication_id: str,
    *,
    execution_wave: int = 0,
    depends_on: list[str] | None = None,
    knowledge_depends_on: list[str] | None = None,
    knowledge_wave: int = 0,
) -> dict:
    return {
        "assignment_id": assignment_id,
        "title": QA_AGENT_ROSTER[role]["title"],
        "roster_slot": 1,
        "task_label": QA_AGENT_ROSTER[role]["task_label"],
        "role": role,
        "attempt_lineage_id": f"lineage-{assignment_id}",
        "case_ids": [f"case-{assignment_id}"],
        "packet_digest": DIGEST,
        "execution_queue_digest": DIGEST,
        "browser_resource_id": resource_id,
        "authentication_state_id": authentication_id,
        "mutation_keys": [f"record-{assignment_id}"],
        "namespace_keys": [f"namespace-{assignment_id}"],
        "depends_on_assignment_ids": depends_on or [],
        "execution_wave": execution_wave,
        "knowledge_depends_on_assignment_ids": knowledge_depends_on or [],
        "knowledge_wave": knowledge_wave,
    }


class AssignmentLaneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.resources = [
            resource("browser-a", "auth-a"),
            resource("browser-b", "auth-b"),
            resource("browser-c", "auth-a"),
        ]
        self.assignments = [
            assignment("functional-a", "functional", "browser-a", "auth-a"),
            assignment("regression-a", "regression", "browser-b", "auth-b"),
            assignment(
                "ux-accessibility-a",
                "ux-accessibility",
                "browser-c",
                "auth-a",
                execution_wave=1,
            ),
        ]
        self.lanes = build_assignment_lanes(self.assignments)
        self.modes = {
            item["assignment_id"]: "specialist-owned" for item in self.assignments
        }

    def test_selects_maximal_conflict_free_ready_set_in_stable_order(self) -> None:
        selected = select_conflict_free_ready_assignments(
            self.assignments,
            self.resources,
            self.lanes,
            execution_modes=self.modes,
            specialist_capacity=3,
        )
        self.assertEqual(["functional-a", "regression-a"], selected)

        reserved, selected = reserve_conflict_free_ready_lanes(
            self.assignments,
            self.resources,
            self.lanes,
            execution_modes=self.modes,
            specialist_capacity=3,
        )
        self.assertEqual(["functional-a", "regression-a"], selected)
        by_id = {item["assignment_id"]: item for item in reserved}
        self.assertEqual("reserved", by_id["functional-a"]["status"])
        self.assertEqual(1, by_id["functional-a"]["revision"])
        self.assertEqual("pending", by_id["ux-accessibility-a"]["status"])

    def test_capacity_and_lead_executor_are_independent_constraints(self) -> None:
        modes = dict(self.modes)
        modes["functional-a"] = "lead-owned-degraded"
        modes["regression-a"] = "lead-owned-degraded"
        selected = select_conflict_free_ready_assignments(
            self.assignments,
            self.resources,
            self.lanes,
            execution_modes=modes,
            specialist_capacity=3,
            lead_capacity=1,
        )
        self.assertEqual(["functional-a"], selected)

        selected = select_conflict_free_ready_assignments(
            self.assignments,
            self.resources,
            self.lanes,
            execution_modes=self.modes,
            specialist_capacity=1,
        )
        self.assertEqual(["functional-a"], selected)

    def test_fallback_requires_confirmed_exact_binding_revocation(self) -> None:
        lane = dict(self.lanes[0])
        lane.pop("content_digest")
        lane.update(
            {
                "revision": 2,
                "status": "active",
                "execution_mode": "specialist-owned",
                "dispatch_id": "dispatch-functional-a-1",
                "worker_ref_digest": DIGEST,
                "binding_id": "binding-functional-a",
                "binding_generation": 1,
                "last_transition_id": "binding-open-functional-a",
            }
        )
        lane = validate_assignment_lane(seal_artifact(lane))
        revocation = {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-binding-revocation",
            "assignment_id": "functional-a",
            "binding_id": "binding-functional-a",
            "binding_generation": 1,
            "status": "revoked",
        }
        fallback = transition_assignment_to_lead_fallback(
            lane, revocation, transition_id="fallback-functional-a"
        )
        self.assertEqual("fallback-pending", fallback["status"])
        self.assertEqual("lead-owned-degraded", fallback["execution_mode"])
        self.assertIsNone(fallback["binding_id"])

        revocation["status"] = "pending"
        with self.assertRaisesRegex(Exception, "confirmed binding revocation"):
            transition_assignment_to_lead_fallback(
                lane, revocation, transition_id="fallback-functional-a"
            )


if __name__ == "__main__":
    unittest.main()
