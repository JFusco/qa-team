#!/usr/bin/env python3
"""Focused browser-QA adaptive-intake and selective-routing tests."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import (
    cms_plan_fixture,
    plan_fixture,
    refresh_plan_intake,
)
from scripts.tests.unit.harness_result_fixtures import merge_run_fixture, supporting_handoffs


def affected_targets(**overrides: list[str]) -> dict[str, list[str]]:
    targets = {
        "scope_ids": [],
        "workflow_ids": [],
        "expectation_ids": [],
        "safety_fields": [],
        "variant_ids": [],
        "cms_fields": [],
        "ticket_fields": [],
        "role_ids": [],
        "case_ids": [],
    }
    targets.update(overrides)
    return targets


def intake_question(
    question_id: str,
    *,
    prompt: str = "Which expected behavior should the functional case enforce?",
    stage: str = "pre-discovery",
    topic: str = "expected-behavior",
    source_kind: str = "requirement",
    source_reference: str = "checkout-requirements",
    targets: dict[str, list[str]] | None = None,
    mapper: bool = False,
    roles: list[str] | None = None,
    case_ids: list[str] | None = None,
    ticketing: bool = False,
) -> dict:
    return {
        "question_id": question_id,
        "stage": stage,
        "topic": topic,
        "prompt": prompt,
        "source": {"kind": source_kind, "reference": source_reference},
        "response_kind": "choice",
        "options": [
            {
                "option_id": "documented-only",
                "label": "Documented behavior",
                "description": "Use only behavior supported by the supplied requirement.",
            },
            {
                "option_id": "product-decision",
                "label": "Product decision",
                "description": "Hold the affected work until the product owner decides.",
            },
        ],
        "recommended_option_id": "documented-only",
        "status": "open",
        "impacts": ["expected-behavior", "role-routing"],
        "targets": targets
        or affected_targets(
            scope_ids=["checkout"],
            workflow_ids=["place-order"],
            expectation_ids=["single-order-submit"],
            role_ids=roles or [],
            case_ids=case_ids or [],
        ),
        "gates": {
            "mapper": mapper,
            "roles": roles or [],
            "case_ids": case_ids or [],
            "ticketing": ticketing,
        },
    }


def install_open_intake(plan: dict, questions: list[dict]) -> dict:
    intake = copy.deepcopy(plan["contract"]["intake"])
    intake.pop("content_digest", None)
    intake["status"] = "open"
    intake["complexity"].update(
        {
            "signals": ["multi-step"],
            "material_unknowns": True,
            "interview_required": True,
            "reasons": ["A material product decision affects only identified work."],
        }
    )
    intake["questions"] = questions
    intake["batches"] = [
        {
            "batch_id": f"{question['stage']}-batch-{index + 1}",
            "stage": question["stage"],
            "question_ids": [question["question_id"]],
        }
        for index, question in enumerate(questions)
    ]
    role_questions = {role: [] for role in ("mapper", *qh.SPECIALIST_ROLE_VALUES)}
    for question in questions:
        if question["gates"]["mapper"]:
            role_questions["mapper"].append(question["question_id"])
        for role in question["gates"]["roles"]:
            role_questions[role].append(question["question_id"])
    for assessment in intake["role_assessments"]:
        question_ids = sorted(role_questions[assessment["role"]])
        assessment["question_ids"] = question_ids
        if question_ids:
            assessment["status"] = "blocked"
            assessment["reasons"] = ["Open intake questions block this role."]
    blocked_work = []
    for question in questions:
        gates = question["gates"]
        if gates["roles"] or gates["case_ids"]:
            blocked_work.append(
                {
                    "block_id": f"blocked-{question['question_id']}",
                    "description": "Coverage cannot be specified until the linked answer is available.",
                    "question_ids": [question["question_id"]],
                    "scope_ids": question["targets"]["scope_ids"],
                    "role_ids": gates["roles"],
                    "case_ids": gates["case_ids"],
                }
            )
    intake["blocked_work"] = blocked_work
    plan["contract"]["intake"] = qh.seal_artifact(intake)
    return plan


class IntakeContractTests(unittest.TestCase):
    def test_simple_and_fully_specified_complex_runs_skip_questions(self) -> None:
        complex_plan = plan_fixture(mode="draft")
        qh.validate_plan(complex_plan)
        self.assertEqual("not-required", complex_plan["contract"]["intake"]["status"])
        self.assertEqual([], complex_plan["contract"]["intake"]["questions"])

        simple_intake = copy.deepcopy(complex_plan["contract"]["intake"])
        simple_intake.pop("content_digest")
        simple_intake["complexity"]["signals"] = []
        simple_intake["complexity"]["reasons"] = ["The single observable check is fully specified."]
        qh.validate_intake(qh.seal_artifact(simple_intake))

    def test_simple_check_still_gates_material_expected_behavior(self) -> None:
        plan = plan_fixture(mode="off")
        question = intake_question("single-step-expectation", roles=["functional"])
        install_open_intake(plan, [question])
        intake = copy.deepcopy(plan["contract"]["intake"])
        intake.pop("content_digest")
        intake["complexity"]["signals"] = []
        validated = qh.validate_intake(qh.seal_artifact(intake))
        gates = qh.blocking_intake_questions(validated)
        self.assertEqual(["single-step-expectation"], gates["roles"]["functional"])
        self.assertNotIn("regression", gates["roles"])
        intake["complexity"]["interview_required"] = False
        with self.assertRaises(qh.HarnessError):
            qh.validate_intake(qh.seal_artifact(intake))

    def test_batches_are_bounded_and_choice_questions_recommend_an_option(self) -> None:
        intake = copy.deepcopy(plan_fixture(mode="draft")["contract"]["intake"])
        intake.pop("content_digest")
        intake["status"] = "open"
        intake["complexity"].update(
            {"material_unknowns": True, "interview_required": True}
        )
        intake["questions"] = [
            intake_question(
                f"ticket-target-{index}",
                prompt=f"Which exact ticket destination should be used for group {index}?",
                topic="ticketing",
                targets=affected_targets(ticket_fields=[f"destination-{index}"]),
                ticketing=True,
            )
            for index in range(4)
        ]
        intake["batches"] = [
            {
                "batch_id": "oversized-batch",
                "stage": "pre-discovery",
                "question_ids": [question["question_id"] for question in intake["questions"]],
            }
        ]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(qh.seal_artifact(intake))
        self.assertIn("at most three", caught.exception.message)

        intake["questions"] = intake["questions"][:1]
        intake["questions"][0].pop("recommended_option_id")
        intake["batches"][0]["question_ids"] = [intake["questions"][0]["question_id"]]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(qh.seal_artifact(intake))
        self.assertIn("recommended_option_id", caught.exception.path)

    def test_answered_choices_are_option_bound_and_intake_rejects_secrets(self) -> None:
        plan = plan_fixture(mode="draft")
        question = intake_question("resolved-expectation")
        install_open_intake(plan, [question])
        intake = copy.deepcopy(plan["contract"]["intake"])
        intake.pop("content_digest")
        intake["status"] = "resolved"
        intake["blocked_work"] = []
        intake["questions"][0].update(
            {
                "status": "answered",
                "answer": "invented-option",
                "answer_source": {
                    "kind": "user-instruction",
                    "reference": "lead-interview-answer",
                },
            }
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(qh.seal_artifact(intake))
        self.assertIn("listed option_id", caught.exception.message)

        intake["questions"][0]["response_kind"] = "identifier"
        intake["questions"][0].pop("options")
        intake["questions"][0].pop("recommended_option_id")
        intake["questions"][0]["answer"] = "Authorization: adversarial-secret-token"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(qh.seal_artifact(intake))
        self.assertIn("secret-like", caught.exception.message)

    def test_mapper_packet_is_blocked_only_by_mapper_questions(self) -> None:
        plan = plan_fixture(mode="draft")
        ticket_question = intake_question(
            "ticket-destination",
            prompt="Which exact ticket destination should be used?",
            topic="ticketing",
            targets=affected_targets(ticket_fields=["destination"]),
            ticketing=True,
        )
        install_open_intake(plan, [ticket_question])
        intake = copy.deepcopy(plan["contract"]["intake"])
        intake.pop("content_digest")
        mapper = next(item for item in intake["role_assessments"] if item["role"] == "mapper")
        mapper.update(
            {
                "status": "required",
                "reasons": ["Observable workflow gaps require browser discovery."],
            }
        )
        intake = qh.seal_artifact(intake)
        packet = qh.build_mapper_packet(intake)
        self.assertEqual("mapper-packet", packet["kind"])
        self.assertEqual(["ticket-destination"], [item["question_id"] for item in packet["known_open_questions"]])

        blocked = copy.deepcopy(intake)
        blocked.pop("content_digest")
        blocked["questions"][0]["gates"]["mapper"] = True
        blocked["questions"][0]["targets"]["role_ids"] = ["mapper"]
        mapper = next(item for item in blocked["role_assessments"] if item["role"] == "mapper")
        mapper.update(
            {
                "status": "blocked",
                "reasons": ["Discovery access is unresolved."],
                "question_ids": ["ticket-destination"],
            }
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.build_mapper_packet(qh.seal_artifact(blocked))
        self.assertEqual(["ticket-destination"], caught.exception.details["question_ids"])

    def test_mapper_receives_lead_brief_without_product_decision_authority(self) -> None:
        intake = copy.deepcopy(plan_fixture(mode="draft")["contract"]["intake"])
        intake.pop("content_digest")
        mapper = next(item for item in intake["role_assessments"] if item["role"] == "mapper")
        mapper.update(
            {
                "status": "required",
                "reasons": ["Observable workflow gaps require browser discovery."],
            }
        )
        intake = qh.seal_artifact(intake)

        packet = qh.build_mapper_packet(intake)

        self.assertEqual(intake["discovery_boundary"], packet["discovery_boundary"])
        self.assertNotIn("acceptance_criteria", packet)
        self.assertTrue(
            any(
                "never invent expected behavior" in instruction
                for instruction in packet["role_guidance"]
            )
        )

    def test_mapper_packet_includes_resolved_lead_inputs_and_full_open_context(self) -> None:
        plan = plan_fixture(mode="draft")
        resolved = intake_question("resolved-workflow-choice")
        resolved.update(
            {
                "status": "answered",
                "answer": "documented-only",
                "answer_source": {
                    "kind": "user-instruction",
                    "reference": "lead-interview-answer",
                },
            }
        )
        open_ticket = intake_question(
            "ticket-destination",
            prompt="Which exact ticket destination should be used?",
            topic="ticketing",
            targets=affected_targets(ticket_fields=["destination"]),
            ticketing=True,
        )
        install_open_intake(plan, [resolved, open_ticket])
        intake = copy.deepcopy(plan["contract"]["intake"])
        intake.pop("content_digest")
        mapper = next(item for item in intake["role_assessments"] if item["role"] == "mapper")
        mapper.update(
            {
                "status": "required",
                "reasons": ["Observable workflow gaps require browser discovery."],
            }
        )
        intake = qh.seal_artifact(intake)

        packet = qh.build_mapper_packet(intake)

        self.assertEqual(intake["revision"], packet["intake_revision"])
        self.assertEqual(
            ["resolved-workflow-choice"],
            [item["question_id"] for item in packet["resolved_inputs"]],
        )
        self.assertEqual("documented-only", packet["resolved_inputs"][0]["answer"])
        self.assertEqual(
            {"kind": "user-instruction", "reference": "lead-interview-answer"},
            packet["resolved_inputs"][0]["answer_source"],
        )
        self.assertEqual("ticketing", packet["known_open_questions"][0]["topic"])
        self.assertEqual(
            ["destination"],
            packet["known_open_questions"][0]["targets"]["ticket_fields"],
        )
        self.assertTrue(
            any(
                "Return source-tagged discovery evidence to the Lead" in instruction
                for instruction in packet["role_guidance"]
            )
        )
        tampered = copy.deepcopy(packet)
        tampered.pop("content_digest")
        tampered["title"] = "Generic Mapper"
        with self.assertRaisesRegex(qh.HarnessError, "canonical Mapper packet"):
            qh.validate_mapper_packet(qh.seal_artifact(tampered), intake)

    def test_only_one_post_discovery_batch_is_allowed(self) -> None:
        intake = copy.deepcopy(plan_fixture(mode="draft")["contract"]["intake"])
        intake.pop("content_digest")
        intake["status"] = "open"
        intake["complexity"].update(
            {"material_unknowns": True, "interview_required": True}
        )
        intake["questions"] = [
            intake_question(
                f"observed-decision-{index}",
                prompt=f"Which observed outcome should decision {index} require?",
                stage="post-discovery",
                source_kind="browser-observation",
                source_reference=f"mapper-evidence-{index}",
                targets=affected_targets(expectation_ids=[f"decision-{index}"]),
            )
            for index in range(2)
        ]
        intake["batches"] = [
            {
                "batch_id": f"post-discovery-{index}",
                "stage": "post-discovery",
                "question_ids": [question["question_id"]],
            }
            for index, question in enumerate(intake["questions"])
        ]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(qh.seal_artifact(intake))
        self.assertIn("only one post-discovery", caught.exception.message)

    def test_post_discovery_question_requires_mapper_evidence(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "performed",
            "reasons": ["Browser discovery resolved the observable workflow path."],
            "agent_id": "workflow-mapper-a",
            "model": "gpt-5.6-luna",
            "reasoning_effort": "low",
            "observed_at": "2026-09-04T13:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [
                {
                    "evidence_id": "mapper-choice-point",
                    "kind": "ui",
                    "summary": "Two reachable terminal states were observed.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": ["The intended terminal state is a product decision."],
            "cleanup": {
                "status": "not-required",
                "evidence": [],
                "artifacts": [],
                "notes": "Discovery did not mutate application data.",
            },
        }
        refresh_plan_intake(plan)
        question = intake_question(
            "terminal-state-decision",
            stage="post-discovery",
            source_kind="browser-observation",
            source_reference="mapper-choice-point",
            roles=["functional"],
            case_ids=["checkout.rapid-submit.desktop"],
        )
        install_open_intake(plan, [question])
        qh.validate_plan(plan)

        invalid = copy.deepcopy(plan)
        intake = invalid["contract"]["intake"]
        intake.pop("content_digest")
        intake["questions"][0]["source"]["reference"] = "missing-mapper-evidence"
        invalid["contract"]["intake"] = qh.seal_artifact(intake)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(invalid)
        self.assertIn("mapper discovery evidence", caught.exception.message)

    def test_selective_blocking_routes_independent_work_and_finalizes_incomplete(self) -> None:
        plan = plan_fixture(mode="draft")
        question = intake_question(
            "functional-expectation",
            roles=["functional"],
            case_ids=["checkout.rapid-submit.desktop"],
        )
        install_open_intake(plan, [question])
        qh.validate_plan(plan)

        packet_set = qh.build_agent_packets(plan)
        self.assertEqual(
            ["regression-a", "ux-accessibility-a"],
            [packet["agent_id"] for packet in packet_set["packets"]],
        )
        self.assertEqual(
            ["functional-expectation"],
            packet_set["blocked_assignments"][0]["blocked_cases"][0]["question_ids"],
        )

        ledger = merge_run_fixture(plan, supporting_handoffs(), None)
        manifest = qh.build_manifest(plan, ledger, None)
        report, exit_code = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertEqual(
            ["functional-expectation"],
            report["orchestration"]["blocked_roles"][0]["question_ids"],
        )
        self.assertTrue(
            any("functional-expectation" in reason for reason in report["incomplete_reasons"])
        )

    def test_scope_only_blocked_work_omits_every_case_in_that_scope(self) -> None:
        plan = plan_fixture(mode="draft")
        question = intake_question(
            "scope-boundary",
            targets=affected_targets(scope_ids=["checkout"]),
        )
        install_open_intake(plan, [question])
        intake = copy.deepcopy(plan["contract"]["intake"])
        intake.pop("content_digest")
        intake["questions"][0]["gates"] = {
            "mapper": False,
            "roles": [],
            "case_ids": [],
            "ticketing": False,
        }
        intake["blocked_work"] = [
            {
                "block_id": "scope-boundary-hold",
                "description": "The checkout coverage boundary is unresolved.",
                "question_ids": ["scope-boundary"],
                "scope_ids": ["checkout"],
                "role_ids": [],
                "case_ids": [],
            }
        ]
        plan["contract"]["intake"] = qh.seal_artifact(intake)
        qh.validate_plan(plan)

        packets = qh.build_agent_packets(plan)

        self.assertEqual([], packets["packets"])
        self.assertEqual(3, len(packets["blocked_assignments"]))
        self.assertEqual(
            {"scope-boundary"},
            {
                question_id
                for assignment in packets["blocked_assignments"]
                for case in assignment["blocked_cases"]
                for question_id in case["question_ids"]
            },
        )

    def test_cms_unknown_blocks_only_cms_and_never_reasks_publish_permission(self) -> None:
        plan = cms_plan_fixture(publish_boundary="authorized-publish")
        independent = plan_fixture(mode="draft")
        plan["coverage"].extend(copy.deepcopy(independent["coverage"][1:]))
        plan["agent_assignments"].extend(copy.deepcopy(independent["agent_assignments"][1:]))
        refresh_plan_intake(plan, signals=["cms", "multi-step"])
        question = intake_question(
            "cms-locale",
            prompt="Which locale contains the allowlisted CMS content record?",
            topic="cms-boundary",
            targets=affected_targets(
                scope_ids=["checkout"],
                workflow_ids=["place-order"],
                cms_fields=["locale", "content-ref"],
                role_ids=["cms-authoring"],
                case_ids=["checkout.rapid-submit.desktop"],
            ),
            roles=["cms-authoring"],
            case_ids=["checkout.rapid-submit.desktop"],
        )
        install_open_intake(plan, [question])
        intake = plan["contract"]["intake"]
        intake = copy.deepcopy(intake)
        intake.pop("content_digest")
        intake["complexity"]["signals"] = ["cms", "multi-step"]
        plan["contract"]["intake"] = qh.seal_artifact(intake)
        qh.validate_plan(plan)
        packets = qh.build_agent_packets(plan)
        self.assertEqual(
            ["regression-a", "ux-accessibility-a"],
            [packet["agent_id"] for packet in packets["packets"]],
        )

        invalid = copy.deepcopy(plan["contract"]["intake"])
        invalid.pop("content_digest")
        redundant_permission_prompts = (
            "Do I have permission to publish this non-production CMS record?",
            "Can we publish this non-production CMS record?",
            "Would you authorize us to publish this non-production CMS record?",
            "Is publication for this non-production CMS record authorized?",
            "May the CMS worker publish this non-production CMS record?",
            "Is it okay to publish this non-production CMS record?",
            "Can publication proceed for this non-production CMS record?",
        )
        for prompt in redundant_permission_prompts:
            with self.subTest(prompt=prompt):
                attempted = copy.deepcopy(invalid)
                attempted["questions"][0]["prompt"] = prompt
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.validate_intake(qh.seal_artifact(attempted))
                self.assertIn("already granted", caught.exception.message)

    def test_revision_lineage_and_v7_restart_are_explicit(self) -> None:
        first = copy.deepcopy(plan_fixture(mode="draft")["contract"]["intake"])
        intake = copy.deepcopy(first)
        intake.pop("content_digest")
        intake["revision"] = 2
        intake["previous_intake_digest"] = first["content_digest"]
        second = qh.seal_artifact(intake)

        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(second)
        self.assertIn("exact previous intake", caught.exception.message)
        qh.validate_intake(second, previous_intake=first)

        wrong_predecessor = copy.deepcopy(first)
        wrong_predecessor.pop("content_digest")
        wrong_predecessor["run_id"] = "different-run"
        wrong_predecessor = qh.seal_artifact(wrong_predecessor)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(second, previous_intake=wrong_predecessor)
        self.assertIn("different run", caught.exception.message)

        plan = plan_fixture(mode="draft")
        install_open_intake(plan, [intake_question("preserved-decision")])
        answered = copy.deepcopy(plan["contract"]["intake"])
        answered.pop("content_digest")
        answered["status"] = "resolved"
        answered["blocked_work"] = []
        answered["questions"][0].update(
            {
                "status": "answered",
                "answer": "documented-only",
                "answer_source": {
                    "kind": "user-instruction",
                    "reference": "lead-interview-answer",
                },
            }
        )
        answered = qh.seal_artifact(answered)
        qh.validate_intake(answered)
        rewritten = copy.deepcopy(answered)
        rewritten.pop("content_digest")
        rewritten["revision"] = 2
        rewritten["previous_intake_digest"] = answered["content_digest"]
        rewritten["questions"][0]["answer"] = "product-decision"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_intake(qh.seal_artifact(rewritten), previous_intake=answered)
        self.assertIn("preserve answered decisions", caught.exception.message)

        legacy = plan_fixture(mode="draft")
        legacy["schema_version"] = "browser-qa/v7"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(legacy)
        self.assertIn("fresh template", caught.exception.message)

    def test_cli_interfaces_expose_intake_mapper_and_binding(self) -> None:
        parser = qh.build_parser()
        self.assertEqual(
            "intake",
            parser.parse_args(["template", "--kind", "intake"]).kind,
        )
        self.assertEqual(
            "intake.json",
            str(
                parser.parse_args(
                    [
                        "mapper-packet",
                        "--intake",
                        "intake.json",
                        "--run-dir",
                        ".qa/runs/qa-run-001",
                        "--out",
                        "mapper.json",
                    ]
                ).intake
            ),
        )
        self.assertEqual(
            Path("intake.previous.json"),
            parser.parse_args(
                [
                    "validate",
                    "--kind",
                    "intake",
                    "--input",
                    "intake.json",
                    "--previous-intake",
                    "intake.previous.json",
                ]
            ).previous_intake,
        )
        self.assertEqual(
            qh.EXIT_USAGE,
            qh.main(
                [
                    "validate",
                    "--kind",
                    "plan",
                    "--input",
                    "unused.json",
                    "--previous-intake",
                    "intake.previous.json",
                ]
            ),
        )
        plan = plan_fixture(mode="draft")
        intake = copy.deepcopy(plan["contract"]["intake"])
        bound = qh.bind_intake(plan, intake)
        self.assertEqual(intake["content_digest"], bound["contract"]["intake"]["content_digest"])


if __name__ == "__main__":
    unittest.main()
