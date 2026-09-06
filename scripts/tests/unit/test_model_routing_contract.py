#!/usr/bin/env python3
"""Focused tests for cost-aware model routing and escalation provenance."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake


def capability_block(
    *,
    block_id: str = "functional-mini-capability-block",
    agent_id: str = "functional-mini-attempt",
    roles: list[str] | None = None,
    case_ids: list[str] | None = None,
) -> dict:
    return {
        "block_id": block_id,
        "agent_id": agent_id,
        "model": "gpt-5.4-mini",
        "reasoning_effort": "low",
        "roles": ["functional"] if roles is None else roles,
        "case_ids": (
            ["checkout.rapid-submit.desktop"] if case_ids is None else case_ids
        ),
        "observed_at": "2026-09-04T12:00:00Z",
        "reason": "The routine agent recorded a model-capability block.",
    }


def escalate_first_assignment(plan: dict, block: dict | None = None) -> dict:
    block = capability_block() if block is None else block
    plan["model_capability_blocks"] = [block]
    plan["agent_assignments"][0].update(
        {
            "agent_id": "functional-terra",
            "model": "gpt-5.6-terra",
            "reasoning_effort": "medium",
            "escalation_of": block["block_id"],
        }
    )
    return plan


class ModelRoutingContractTests(unittest.TestCase):
    def assert_plan_error(self, plan: dict, message: str) -> None:
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn(message, caught.exception.message)

    def test_plan_template_declares_empty_optional_capability_collection(self) -> None:
        template = qh.build_template("plan", "model-routing-template")
        self.assertEqual([], template["model_capability_blocks"])

        plan = plan_fixture()
        plan.pop("model_capability_blocks", None)
        qh.validate_plan(plan)
        plan["model_capability_blocks"] = []
        qh.validate_plan(plan)

    def test_escalation_must_resolve_a_prior_capability_block(self) -> None:
        plan = plan_fixture()
        plan["agent_assignments"][0].update(
            {
                "model": "gpt-5.6-terra",
                "reasoning_effort": "medium",
                "escalation_of": "fabricated-block",
            }
        )
        self.assert_plan_error(plan, "must resolve to a recorded model-capability block")

    def test_valid_escalation_is_embedded_in_the_routing_packet(self) -> None:
        plan = escalate_first_assignment(plan_fixture())
        qh.validate_plan(plan)

        packet = next(
            packet
            for packet in qh.build_agent_packets(plan)["packets"]
            if packet["agent_id"] == "functional-terra"
        )
        self.assertEqual("functional-mini-capability-block", packet["escalation_of"])
        self.assertEqual(plan["model_capability_blocks"][0], packet["model_capability_block"])

    def test_capability_block_must_be_exact_mini_low(self) -> None:
        for field, value in (
            ("model", "gpt-5.6-terra"),
            ("reasoning_effort", "medium"),
        ):
            with self.subTest(field=field):
                block = capability_block()
                block[field] = value
                self.assert_plan_error(
                    escalate_first_assignment(plan_fixture(), block),
                    "must come from gpt-5.4-mini with low reasoning",
                )

    def test_capability_block_must_match_agent_roles_and_cases(self) -> None:
        same_agent = escalate_first_assignment(plan_fixture())
        same_agent["model_capability_blocks"][0]["agent_id"] = "functional-terra"
        self.assert_plan_error(same_agent, "must differ from the blocked Mini agent")

        wrong_role = capability_block(roles=["regression"])
        self.assert_plan_error(
            escalate_first_assignment(plan_fixture(), wrong_role),
            "roles must match its case owners",
        )

        wrong_case = capability_block(case_ids=["checkout.regression.desktop"])
        self.assert_plan_error(
            escalate_first_assignment(plan_fixture(), wrong_case),
            "roles must match its case owners",
        )

    def test_capability_blocks_cannot_be_duplicate_or_orphaned(self) -> None:
        duplicate = escalate_first_assignment(plan_fixture())
        duplicate["model_capability_blocks"].append(
            capability_block(agent_id="another-mini-attempt")
        )
        self.assert_plan_error(duplicate, "duplicate model-capability block_id")

        orphaned = plan_fixture()
        orphaned["model_capability_blocks"] = [capability_block()]
        self.assert_plan_error(orphaned, "must authorize exactly one escalation")

    def test_mapper_uses_mini_low_unless_a_real_block_authorizes_terra(self) -> None:
        routine = plan_fixture()
        routine["contract"]["discovery"] = self._discovery_context(
            agent_id="mapper-mini",
            model="gpt-5.4-mini",
            effort="low",
        )
        refresh_plan_intake(routine)
        qh.validate_plan(routine)

        missing_block = copy.deepcopy(routine)
        missing_block["contract"]["discovery"].update(
            {"agent_id": "mapper-terra", "model": "gpt-5.6-terra", "reasoning_effort": "medium"}
        )
        self.assert_plan_error(missing_block, "requires escalation_of")

        escalated = copy.deepcopy(missing_block)
        block = capability_block(
            block_id="mapper-mini-capability-block",
            agent_id="mapper-mini-attempt",
            roles=["mapper"],
            case_ids=[],
        )
        escalated["model_capability_blocks"] = [block]
        escalated["contract"]["discovery"]["escalation_of"] = block["block_id"]
        qh.validate_plan(escalated)

        routine_with_escalation = copy.deepcopy(routine)
        routine_with_escalation["model_capability_blocks"] = [block]
        routine_with_escalation["contract"]["discovery"]["escalation_of"] = block["block_id"]
        self.assert_plan_error(routine_with_escalation, "allowed only with the escalation model")

    def test_coalescing_compares_the_complete_variants_object(self) -> None:
        coalesced = self._coalesced_plan()
        qh.validate_plan(coalesced)

        coalesced["coverage"][0]["variants"]["theme"] = "dark"
        self.assert_plan_error(coalesced, "complete variants object")

    def test_coalescing_distinguishes_absent_and_explicit_variant_keys(self) -> None:
        coalesced = self._coalesced_plan()
        coalesced["coverage"][0]["variants"]["feature_flags"] = "checkout-v2"
        self.assert_plan_error(coalesced, "complete variants object")

        coalesced["coverage"][1]["variants"]["feature_flags"] = "checkout-v2"
        coalesced["contract"]["variants"] = {"feature_flags": ["checkout-v2"]}
        qh.validate_plan(coalesced)

    def test_reordered_plan_bytes_make_packet_proof_stale(self) -> None:
        first_case = "checkout.rapid-submit.desktop"
        second_case = "checkout.regression.desktop"
        block = capability_block(
            block_id="combined-mini-capability-block",
            roles=["functional", "regression"],
            case_ids=[first_case, second_case],
        )
        plan = self._coalesced_plan()
        plan["model_capability_blocks"] = [block]
        plan["agent_assignments"][0].update(
            {
                "agent_id": "combined-terra",
                "model": "gpt-5.6-terra",
                "reasoning_effort": "medium",
                "escalation_of": block["block_id"],
            }
        )
        qh.validate_plan(plan)
        first = qh.build_agent_packets(plan)

        reordered = copy.deepcopy(plan)
        reordered["agent_assignments"][0]["roles"].reverse()
        reordered["agent_assignments"][0]["case_ids"].reverse()
        reordered["model_capability_blocks"][0]["roles"].reverse()
        reordered["model_capability_blocks"][0]["case_ids"].reverse()
        qh.validate_plan(reordered)
        second = qh.build_agent_packets(reordered)

        first_packet = first["packets"][0]
        second_packet = second["packets"][0]
        self.assertNotEqual(first_packet["plan_digest"], second_packet["plan_digest"])
        self.assertNotEqual(first_packet["content_digest"], second_packet["content_digest"])
        projection_fields = set(first_packet) - {
            "plan_digest",
            "context_digest",
            "content_digest",
        }
        self.assertEqual(
            {field: first_packet[field] for field in projection_fields},
            {field: second_packet[field] for field in projection_fields},
        )

    @staticmethod
    def _coalesced_plan() -> dict:
        plan = plan_fixture()
        plan["agent_assignments"] = [
            {
                "agent_id": "functional-regression-a",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["functional", "regression"],
                "case_ids": [
                    "checkout.rapid-submit.desktop",
                    "checkout.regression.desktop",
                ],
            },
            plan["agent_assignments"][2],
        ]
        return plan

    @staticmethod
    def _discovery_context(*, agent_id: str, model: str, effort: str) -> dict:
        return {
            "policy": "risk-triggered",
            "status": "performed",
            "reasons": ["Mapper coverage was required for the gated workflow."],
            "evidence": [
                {
                    "evidence_id": "mapper-navigation",
                    "kind": "ui",
                    "summary": "The mapper inspected the workflow boundaries.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": [],
            "cleanup": {
                "status": "completed",
                "evidence": [
                    {
                        "evidence_id": "mapper-cleanup",
                        "kind": "text",
                        "summary": "No mutable browser state remained.",
                        "redaction_status": "reviewed-safe",
                    }
                ],
                "artifacts": [],
            },
            "agent_id": agent_id,
            "model": model,
            "reasoning_effort": effort,
            "observed_at": "2026-09-04T12:05:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
        }


if __name__ == "__main__":
    unittest.main()
