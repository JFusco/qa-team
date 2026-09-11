#!/usr/bin/env python3
"""Deterministic risk/scope projection tests for peer-learning waves."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import (
    plan_fixture,
    refresh_plan_intake,
)


def assignment_dependencies(plan: dict) -> dict[str, list[str]]:
    return {
        item["agent_id"]: item["knowledge_depends_on_assignment_ids"]
        for item in plan["agent_assignments"]
    }


class PlanKnowledgeWaveTests(unittest.TestCase):
    def test_empty_dependencies_cannot_bypass_shared_scope_risk_order(self) -> None:
        plan = plan_fixture(mode="off")
        for assignment in plan["agent_assignments"]:
            assignment["knowledge_depends_on_assignment_ids"] = []

        with self.assertRaisesRegex(
            qh.HarnessError, "must exactly match the risk-and-scope projection"
        ):
            qh.validate_plan(plan)

    def test_fabricated_dependency_is_rejected(self) -> None:
        plan = plan_fixture(mode="off")
        regression = next(
            item
            for item in plan["agent_assignments"]
            if item["agent_id"] == "regression-a"
        )
        regression["knowledge_depends_on_assignment_ids"] = ["ux-accessibility-a"]

        with self.assertRaisesRegex(
            qh.HarnessError, "must exactly match the risk-and-scope projection"
        ):
            qh.validate_plan(plan)

    def test_cross_scope_assignment_has_no_knowledge_predecessor(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["scope"].append(
            {
                "scope_id": "account",
                "kind": "module",
                "critical": False,
                "includes": ["profile"],
                "excludes": [],
            }
        )
        next(
            item
            for item in plan["coverage"]
            if item["case_id"] == "checkout.ux.desktop"
        )["scope_id"] = "account"
        refresh_plan_intake(plan)

        validated = qh.validate_plan(plan)
        self.assertEqual(
            [], assignment_dependencies(validated)["ux-accessibility-a"]
        )

    def test_same_risk_assignments_remain_parallel(self) -> None:
        plan = plan_fixture(mode="off")
        for case in plan["coverage"]:
            case["risk"] = "critical"
            case["critical"] = True
            case["required_evidence"] = sorted(
                {*case["required_evidence"], "ui", "console", "network"}
            )
        plan = qh.project_knowledge_dependencies(plan)

        validated = qh.validate_plan(plan)
        self.assertEqual(
            {
                "functional-a": [],
                "regression-a": [],
                "ux-accessibility-a": [],
            },
            assignment_dependencies(validated),
        )
        self.assertEqual(
            {
                "functional-a": 0,
                "regression-a": 0,
                "ux-accessibility-a": 0,
            },
            qh.knowledge_assignment_waves(validated),
        )

    def test_graded_risks_produce_stable_sorted_dependencies_and_waves(self) -> None:
        plan = plan_fixture(mode="off")
        regression_case = next(
            item
            for item in plan["coverage"]
            if item["case_id"] == "checkout.regression.desktop"
        )
        regression_case["risk"] = "high"
        plan = qh.project_knowledge_dependencies(plan)

        expected_dependencies = {
            "functional-a": [],
            "regression-a": ["functional-a"],
            "ux-accessibility-a": ["functional-a", "regression-a"],
        }
        expected_waves = {
            "functional-a": 0,
            "regression-a": 1,
            "ux-accessibility-a": 2,
        }
        validated = qh.validate_plan(plan)
        self.assertEqual(expected_dependencies, assignment_dependencies(validated))
        self.assertEqual(expected_waves, qh.knowledge_assignment_waves(validated))

        reordered = copy.deepcopy(plan)
        reordered["coverage"].reverse()
        reordered["agent_assignments"].reverse()
        reordered = qh.project_knowledge_dependencies(reordered)
        self.assertEqual(
            expected_dependencies, assignment_dependencies(qh.validate_plan(reordered))
        )
        self.assertEqual(expected_waves, qh.knowledge_assignment_waves(reordered))


if __name__ == "__main__":
    unittest.main()
