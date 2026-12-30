#!/usr/bin/env python3
"""Focused tests for cost-aware model routing and escalation provenance."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.test_memory_cli import run_cli, write_json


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
        "model": "gpt-6-luna",
        "reasoning_effort": "high",
        "roles": ["functional"] if roles is None else roles,
        "case_ids": (
            ["checkout.rapid-submit.desktop"] if case_ids is None else case_ids
        ),
        "observed_at": "2026-09-04T12:00:00Z",
        "reason": "The routine agent recorded a model-capability block.",
        "execution_surface": "delegated-agent",
        "error_category": "model-not-supported",
        "runtime_error_code": "invalid_request_error",
        "delegation_attempt_id": "delegate-functional-luna",
        "failure_phase": "before-execution",
        "runtime_evidence": "The delegated runtime rejected Luna before execution.",
        "ui_model_picker_visible": True,
        "escalation_authorization": {
            "source": "user-instruction",
            "observed_at": "2026-09-04T12:01:00Z",
            "evidence": "The user explicitly authorized Sol for this assignment.",
        },
    }


def escalate_first_assignment(plan: dict, block: dict | None = None) -> dict:
    block = capability_block() if block is None else block
    plan["model_capability_blocks"] = [block]
    plan["agent_assignments"][0].update(
        {
            "agent_id": "functional-sol",
            "model": "gpt-6-sol",
            "reasoning_effort": "medium",
            "escalation_of": block["block_id"],
        }
    )
    return qh.project_knowledge_dependencies(plan)


class ModelRoutingContractTests(unittest.TestCase):
    @staticmethod
    def rejection_event() -> dict:
        return {
            "block_id": "functional-luna-runtime-block",
            "blocked_agent_id": "functional-a",
            "escalation_agent_id": "functional-sol",
            "execution_surface": "delegated-agent",
            "error_category": "model-not-supported",
            "runtime_error_code": "invalid_request_error",
            "delegation_attempt_id": "delegate-functional-luna",
            "failure_phase": "before-execution",
            "observed_at": "2026-09-09T12:48:00Z",
            "runtime_evidence": "The delegated runtime rejected gpt-6-luna before the agent started.",
            "ui_model_picker_visible": True,
            "authorization_source": "user-instruction",
            "authorization_observed_at": "2026-09-09T12:49:00Z",
            "authorization_evidence": "The user explicitly said to use Sol for this QA run.",
        }

    def test_supported_transition_preserves_ui_visibility_as_diagnostic_only(self) -> None:
        updated, block = qh.escalate_delegated_model_rejection(
            plan_fixture(mode="off"), self.rejection_event()
        )
        assignment = updated["agent_assignments"][0]
        self.assertEqual("gpt-6-sol", assignment["model"])
        self.assertEqual("medium", assignment["reasoning_effort"])
        self.assertEqual(block["block_id"], assignment["escalation_of"])
        self.assertTrue(block["ui_model_picker_visible"])
        self.assertEqual("delegated-agent", block["execution_surface"])
        self.assertEqual("before-execution", block["failure_phase"])
        self.assertEqual(
            plan_fixture(mode="off")["agent_assignments"][0]["case_ids"],
            assignment["case_ids"],
        )
        dependencies = {
            item["agent_id"]: item["knowledge_depends_on_assignment_ids"]
            for item in updated["agent_assignments"]
        }
        self.assertEqual([], dependencies["functional-sol"])
        self.assertEqual(["functional-sol"], dependencies["regression-a"])
        self.assertEqual(["functional-sol"], dependencies["ux-accessibility-a"])

    def test_picker_visibility_or_browser_failures_cannot_authorize_sol(self) -> None:
        picker_only = self.rejection_event()
        picker_only["execution_surface"] = "model-picker"
        with self.assertRaises(qh.HarnessError):
            qh.escalate_delegated_model_rejection(plan_fixture(mode="off"), picker_only)

        browser_failure = self.rejection_event()
        browser_failure["error_category"] = "browser-timeout"
        with self.assertRaises(qh.HarnessError):
            qh.escalate_delegated_model_rejection(plan_fixture(mode="off"), browser_failure)

    def test_refuse_published_or_bound_inventory_without_writing(self):
        from scripts.tests.unit.test_memory_cli import initialize_run_for_plan
        for relative in ("packets/old/packet.json", "packets/index.json", "orchestration/setup.json",
                         "orchestration/browser-bootstrap.json", "orchestration/bootstrap-observation.json",
                         "learning/selection.json", "learning/plan-query.json", "learning/plan-results.json",
                         "learning/plan-impact.json", "learning/reuse-input.json", "learning/reuse-receipt.json"):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as tmp:
                plan = plan_fixture(mode="off")
                root = initialize_run_for_plan(Path(tmp), plan)
                path = write_json(root / "plan.json", plan)
                event = write_json(root / "event.json", self.rejection_event())
                (root / relative).parent.mkdir(exist_ok=True, parents=True)
                write_json(root / relative, {})
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                code, _, _ = run_cli("model-capability-escalate", "--run-dir", str(root),
                                     "--input", str(event), "--plan", str(path), "--out", str(path))
                self.assertNotEqual(0, code)
                self.assertEqual(before, {p: p.read_bytes() for p in before})
                self.assertFalse((root / "orchestration/model-capability-blocks").exists())

    def test_cli_records_transition_before_orchestration_and_requires_new_packets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            plan = plan_fixture(mode="off")
            plan_path = write_json(workspace / "plan.json", plan)
            event_path = write_json(workspace / "rejection.json", self.rejection_event())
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
            intake_path = run_dir / "intake.json"
            self.assertFalse(intake_path.exists())
            self.assertFalse((run_dir / "plan.json").exists())
            before = {path: path.read_bytes() for path in workspace.rglob("*") if path.is_file()}
            code, _, errors = run_cli(
                "model-capability-escalate", "--plan", str(plan_path),
                "--run-dir", str(run_dir), "--input", str(event_path),
                "--out", str(intake_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code, errors)
            self.assertIn("reserved for run intake", errors[-1]["error"]["message"])
            # CLI telemetry may add an immutable diagnostic span on rejection.
            telemetry = run_dir / "telemetry"
            self.assertEqual(before, {
                path: path.read_bytes()
                for path in workspace.rglob("*")
                if path.is_file() and (path in before or telemetry not in path.parents)
            })
            self.assertFalse((run_dir / "orchestration" / "model-capability-blocks").exists())

            output_path = run_dir / "plan.sol.json"
            code, output, errors = run_cli(
                "model-capability-escalate",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(event_path),
                "--out",
                str(output_path),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual("agent-packets", output[0]["next_command"])
            updated = json.loads(output_path.read_text())
            qh.validate_plan(updated)
            record_path = Path(output[0]["transition_record"])
            record = json.loads(record_path.read_text())
            qh.verify_artifact_seal(record, "transition:$")
            self.assertEqual(True, record["capability_block"]["ui_model_picker_visible"])

            (run_dir / "orchestration" / "state.json").write_text("{}\n", encoding="utf-8")
            code, _, _ = run_cli(
                "model-capability-escalate",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
                "--input",
                str(event_path),
                "--out",
                str(run_dir / "should-not-exist.json"),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertFalse((run_dir / "should-not-exist.json").exists())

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
                "model": "gpt-6-sol",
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
            if packet["agent_id"] == "functional-sol"
        )
        self.assertEqual("functional-mini-capability-block", packet["escalation_of"])
        self.assertEqual(plan["model_capability_blocks"][0], packet["model_capability_block"])

    def test_capability_block_must_be_exact_luna_high(self) -> None:
        for field, value in (
            ("model", "gpt-6-sol"),
            ("reasoning_effort", "medium"),
        ):
            with self.subTest(field=field):
                block = capability_block()
                block[field] = value
                self.assert_plan_error(
                    escalate_first_assignment(plan_fixture(), block),
                    "must come from gpt-6-luna with high reasoning",
                )

    def test_capability_block_must_match_agent_roles_and_cases(self) -> None:
        same_agent = escalate_first_assignment(plan_fixture())
        same_agent["model_capability_blocks"][0]["agent_id"] = "functional-sol"
        self.assert_plan_error(same_agent, "must differ from the blocked Luna agent")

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

    def test_mapper_uses_luna_high_unless_a_real_block_authorizes_sol(self) -> None:
        routine = plan_fixture()
        routine["contract"]["discovery"] = self._discovery_context(
            agent_id="mapper-mini",
            model="gpt-6-luna",
            effort="high",
        )
        refresh_plan_intake(routine)
        qh.validate_plan(routine)

        missing_block = copy.deepcopy(routine)
        missing_block["contract"]["discovery"].update(
            {"agent_id": "mapper-sol", "model": "gpt-6-sol", "reasoning_effort": "medium"}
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
            roles=["functional"],
            case_ids=[first_case, second_case],
        )
        plan = self._coalesced_plan()
        plan["model_capability_blocks"] = [block]
        plan["agent_assignments"][0].update(
            {
                "agent_id": "combined-sol",
                "model": "gpt-6-sol",
                "reasoning_effort": "medium",
                "escalation_of": block["block_id"],
            }
        )
        plan = qh.project_knowledge_dependencies(plan)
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
            "execution_queue",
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
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"][1]["owner"] = "functional"
        plan["agent_assignments"] = [
            {
                "agent_id": "functional-regression-a",
                "title": "Functional QA Specialist",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["functional"],
                "case_ids": [
                    "checkout.rapid-submit.desktop",
                    "checkout.regression.desktop",
                ],
                "knowledge_depends_on_assignment_ids": [],
            },
            plan["agent_assignments"][2],
        ]
        refresh_plan_intake(plan)
        return qh.project_knowledge_dependencies(plan)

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
