#!/usr/bin/env python3
"""Deterministic pre-plan mapper recall gate coverage."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_cli import (
    enable_learning_workspace,
    initialize_run_for_plan,
    run_cli,
    write_json,
)
from scripts.tests.unit.test_memory_binding import (
    materialize_canonical_learning_run,
)
from scripts.tests.unit.test_memory_e2e import finalize_canonical_run
from scripts.tests.unit.run_next_test_fixtures import single_run_next_action


AS_OF = "2026-09-10T14:00:00Z"
EVALUATED_AT = "2026-09-10T14:05:00Z"


def _agent_packets(run_dir: Path, plan_path: Path) -> tuple[int, list, list]:
    return run_cli(
        "agent-packets",
        "--plan",
        str(plan_path),
        "--run-dir",
        str(run_dir),
    )


def _mapper_required_intake(plan: dict) -> dict:
    intake = copy.deepcopy(plan["contract"]["intake"])
    intake.pop("content_digest")
    mapper = next(
        row for row in intake["role_assessments"] if row["role"] == "mapper"
    )
    mapper["status"] = "required"
    mapper["reasons"] = ["Browser discovery is required."]
    return qh.seal_artifact(intake)


def _write_mapper_result(run_dir: Path, plan: dict, intake: dict) -> dict:
    from scripts.tests.unit.mapper_discovery_fixture import materialize_mapper_discovery
    return materialize_mapper_discovery(run_dir, plan, intake)


def _performed_discovery() -> dict:
    return {
        "policy": "risk-triggered",
        "status": "performed",
        "reasons": ["Browser discovery resolved the workflow path."],
        "agent_id": "workflow-mapper",
        "model": "gpt-6-luna",
        "reasoning_effort": "high",
        "observed_at": EVALUATED_AT,
        "browser_profile": "chrome-desktop",
        "persona": "buyer",
        "evidence": [
            {
                "evidence_id": "mapper-path",
                "kind": "ui",
                "summary": "The mapped checkout path was observed.",
                "redaction_status": "reviewed-safe",
            }
        ],
        "unknowns": [],
        "cleanup": {
            "status": "not-required",
            "evidence": [],
            "artifacts": [],
            "notes": "Discovery did not mutate application data.",
        },
    }


def _validated_mapper_run(workspace: Path, *, records: int = 0) -> tuple[Path, dict, dict]:
    memory_dir = enable_learning_workspace(workspace, mode="read-only")
    plan = plan_fixture(mode="off")
    if records:
        from scripts.tests.unit.test_memory_retrieval import initialize_catalog, memory_record
        initialize_catalog(memory_dir, records=[memory_record("workflow", plan, suffix=f"mapper-{index}") for index in range(records)])
    initial = _mapper_required_intake(plan)
    run_dir = initialize_run_for_plan(workspace, plan, as_of=AS_OF)
    qh.atomic_write_json(run_dir / "intake.json", initial)
    code, output, errors = run_cli(
        "run-next", "--run-dir", str(run_dir), "--evaluated-at", EVALUATED_AT
    )
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    action = single_run_next_action(output)
    code, _, errors = run_cli(*action["argv"][1:])
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    final_intake = copy.deepcopy(initial)
    final_intake.pop("content_digest")
    final_intake["revision"] = 2
    final_intake["previous_intake_digest"] = initial["content_digest"]
    final_intake = qh.seal_artifact(final_intake)
    qh.atomic_write_json(run_dir / "intake.previous.json", initial)
    qh.atomic_write_json(run_dir / "intake.json", final_intake)
    plan = copy.deepcopy(plan)
    plan["contract"]["intake"] = final_intake
    plan["contract"]["discovery"] = _performed_discovery()
    _write_mapper_result(run_dir, plan, final_intake)
    code, output, errors = run_cli(
        "run-next", "--run-dir", str(run_dir), "--evaluated-at", EVALUATED_AT
    )
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    action = single_run_next_action(output)
    if action["reason_code"] != "mapper-result-validation-required":
        raise AssertionError(errors or output)
    code, _, errors = run_cli(*action["argv"][1:])
    if code != qh.EXIT_OK:
        raise AssertionError(errors)
    return run_dir, plan, final_intake


class MemoryMapperGateTests(unittest.TestCase):
    def test_mode_off_preserves_plan_to_packet_flow_without_mapper_recall(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "workspace"
            plan = plan_fixture(mode="off")
            run_dir = initialize_run_for_plan(workspace, plan, as_of=AS_OF)
            plan_path = write_json(Path(temporary) / "plan.json", plan)

            code, _, errors = _agent_packets(run_dir, plan_path)

            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertFalse(
                (run_dir / "learning" / "mapper-query.json").exists()
            )
            self.assertFalse(
                (run_dir / "learning" / "mapper-results.json").exists()
            )
            self.assertTrue((run_dir / "packets" / "index.json").is_file())

    def test_enabled_packet_generation_rejects_missing_mapper_lineage(self) -> None:
        for mode in ("read-only", "read-write"):
            for missing in ("all", "results"):
                with self.subTest(mode=mode, missing=missing):
                    with tempfile.TemporaryDirectory() as temporary:
                        workspace = Path(temporary) / "workspace"
                        enable_learning_workspace(workspace, mode=mode)
                        plan = plan_fixture(mode="off")
                        run_dir = initialize_run_for_plan(
                            workspace, plan, as_of=AS_OF
                        )
                        if missing == "results":
                            qh.recall_mapper_memory(
                                run_dir, plan["contract"]["intake"]
                            )
                            (
                                run_dir / "learning" / "mapper-results.json"
                            ).unlink()
                        plan_path = write_json(
                            Path(temporary) / "plan.json", plan
                        )

                        code, _, errors = _agent_packets(run_dir, plan_path)

                        self.assertEqual(qh.EXIT_VALIDATION, code)
                        self.assertEqual(
                            (
                                "LEARNING_MAPPER_RECALL_REQUIRED"
                                if missing == "all"
                                else "LEARNING_MAPPER_RECALL_INCOMPLETE"
                            ),
                            errors[0]["error"]["code"],
                        )
                        self.assertFalse((run_dir / "plan.json").exists())
                        self.assertFalse(
                            (run_dir / "learning" / "plan-query.json").exists()
                        )
                        self.assertFalse(
                            (run_dir / "packets" / "index.json").exists()
                        )

    def test_resealed_mapper_query_tampering_fails_before_plan_or_packets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "workspace"
            enable_learning_workspace(workspace, mode="read-only")
            plan = plan_fixture(mode="off")
            run_dir = initialize_run_for_plan(workspace, plan, as_of=AS_OF)
            qh.recall_mapper_memory(run_dir, plan["contract"]["intake"])
            query_path = run_dir / "learning" / "mapper-query.json"
            query = json.loads(query_path.read_text(encoding="utf-8"))
            query.pop("content_digest")
            query["limits"] = {**query["limits"], "max_bytes": 24_575}
            qh.atomic_write_json(query_path, qh.seal_artifact(query))
            plan_path = write_json(Path(temporary) / "plan.json", plan)

            code, _, errors = _agent_packets(run_dir, plan_path)

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "LEARNING_MAPPER_QUERY_MISMATCH",
                errors[0]["error"]["code"],
            )
            self.assertFalse((run_dir / "plan.json").exists())
            self.assertFalse((run_dir / "packets" / "index.json").exists())

    def test_run_next_seals_mapper_recall_before_plan_and_packets(self) -> None:
        for mode in ("read-only", "read-write"):
            with self.subTest(mode=mode):
                with tempfile.TemporaryDirectory() as temporary:
                    workspace = Path(temporary) / "workspace"
                    enable_learning_workspace(workspace, mode=mode)
                    plan = plan_fixture(mode="off")
                    run_dir = initialize_run_for_plan(
                        workspace, plan, as_of=AS_OF
                    )
                    qh.atomic_write_json(
                        run_dir / "intake.json", plan["contract"]["intake"]
                    )

                    code, output, errors = run_cli(
                        "run-next",
                        "--run-dir",
                        str(run_dir),
                        "--evaluated-at",
                        EVALUATED_AT,
                    )

                    self.assertEqual(qh.EXIT_OK, code, errors)
                    action = single_run_next_action(output)
                    self.assertEqual("plan-required", action["reason_code"])
                    authority_names = {
                        row["name"] for row in action["authority_digests"]
                    }
                    self.assertIn("mapper-query", authority_names)
                    self.assertIn("mapper-results", authority_names)
                    mapper_query = json.loads(
                        (run_dir / "learning" / "mapper-query.json").read_text(
                            encoding="utf-8"
                        )
                    )
                    self.assertEqual("mapper", mapper_query["phase"])
                    self.assertEqual(AS_OF, mapper_query["as_of"])

                    qh.atomic_write_json(run_dir / "plan.json", plan)
                    code, output, errors = run_cli(
                        "run-next",
                        "--run-dir",
                        str(run_dir),
                        "--evaluated-at",
                        EVALUATED_AT,
                    )
                    self.assertEqual(qh.EXIT_OK, code, errors)
                    action = single_run_next_action(output)
                    self.assertEqual(
                        "packet-generation-required", action["reason_code"]
                    )
                    code, _, errors = run_cli(*action["argv"][1:])
                    self.assertEqual(qh.EXIT_OK, code, errors)
                    self.assertTrue(
                        (run_dir / "learning" / "plan-query.json").is_file()
                    )
                    self.assertTrue(
                        (run_dir / "packets" / "index.json").is_file()
                    )

    def test_mapper_packet_recall_precedes_and_anchors_revised_plan_intake(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "workspace"
            enable_learning_workspace(workspace, mode="read-only")
            plan = plan_fixture(mode="off")
            initial = _mapper_required_intake(plan)
            run_dir = initialize_run_for_plan(workspace, plan, as_of=AS_OF)
            qh.atomic_write_json(run_dir / "intake.json", initial)

            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            action = single_run_next_action(output)
            self.assertEqual(
                "mapper-packet-generation-required", action["reason_code"]
            )
            self.assertTrue(
                (run_dir / "learning" / "mapper-query.json").is_file()
            )
            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            mapper_packet = json.loads(
                (run_dir / "mapper-packet.json").read_text(encoding="utf-8")
            )
            self.assertNotIn("name", mapper_packet)
            self.assertEqual("Workflow Mapper", mapper_packet["title"])
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            action = single_run_next_action(output)
            self.assertEqual("mapper-discovery-resource-required", action["reason_code"])
            self.assertNotIn("name", action["required_actor"])

            final_intake = copy.deepcopy(initial)
            final_intake.pop("content_digest")
            final_intake["revision"] = 2
            final_intake["previous_intake_digest"] = initial["content_digest"]
            final_intake = qh.seal_artifact(final_intake)
            qh.atomic_write_json(run_dir / "intake.previous.json", initial)
            qh.atomic_write_json(run_dir / "intake.json", final_intake)
            plan = copy.deepcopy(plan)
            plan["contract"]["intake"] = final_intake
            plan["contract"]["discovery"] = _performed_discovery()
            _write_mapper_result(run_dir, plan, final_intake)

            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            action = single_run_next_action(output)
            self.assertEqual(
                "mapper-result-validation-required", action["reason_code"]
            )
            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            action = single_run_next_action(output)
            self.assertEqual("plan-required", action["reason_code"])
            self.assertTrue(
                (run_dir / "orchestration" / "mapper-validation.json").is_file()
            )
            qh.atomic_write_json(run_dir / "plan.json", plan)
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            action = single_run_next_action(output)
            self.assertEqual(
                "packet-generation-required", action["reason_code"]
            )
            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            mapper_query = json.loads(
                (run_dir / "learning" / "mapper-query.json").read_text(
                    encoding="utf-8"
                )
            )
            plan_query = json.loads(
                (run_dir / "learning" / "plan-query.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(qh.document_digest(initial), mapper_query["intake_digest"])
            self.assertEqual(qh.document_digest(final_intake), plan_query["intake_digest"])

    def test_resealed_mapper_identity_tampering_fails_before_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "workspace"
            enable_learning_workspace(workspace, mode="read-only")
            plan = plan_fixture(mode="off")
            intake = _mapper_required_intake(plan)
            run_dir = initialize_run_for_plan(workspace, plan, as_of=AS_OF)
            qh.atomic_write_json(run_dir / "intake.json", intake)
            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            action = single_run_next_action(output)
            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            packet_path = run_dir / "mapper-packet.json"
            packet = json.loads(packet_path.read_text(encoding="utf-8"))
            packet.pop("content_digest")
            packet["name"] = "Arbitrary Mapper"
            qh.atomic_write_json(packet_path, qh.seal_artifact(packet))

            code, _, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn(
                "does not match its intake and recall authority",
                errors[0]["error"]["message"],
            )
            self.assertFalse((run_dir / "plan.json").exists())

    def test_post_execution_missing_mapper_lineage_blocks_only_learning(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "workspace"
            run = materialize_canonical_learning_run(
                workspace,
                plan=plan_fixture(mode="off"),
                functional_pass=True,
                as_of=AS_OF,
            )
            run_dir = run["run_dir"]
            for name in ("mapper-query.json", "mapper-results.json"):
                (run_dir / "learning" / name).unlink()
            catalog_path = (
                run["memory_dir"] / "checkout-staging" / "catalog.json"
            )
            catalog_before = catalog_path.read_bytes()

            report = finalize_canonical_run(run, evaluated_at=EVALUATED_AT)

            self.assertEqual("complete", report["completion_status"])
            self.assertEqual(
                run["baseline_report_value"]["verdict"], report["verdict"]
            )
            self.assertEqual("blocked", report["learning"]["status"])
            self.assertEqual(
                "LEARNING_MAPPER_RECALL_REQUIRED",
                report["learning"]["reason_code"],
            )
            self.assertEqual("memory-doctor", report["learning"]["next_action"])
            self.assertFalse(
                (
                    run_dir
                    / "learning"
                    / "finalization-transaction.json"
                ).exists()
            )
            self.assertEqual(catalog_before, catalog_path.read_bytes())

    def test_mapper_result_and_receipt_tampering_fail_closed(self) -> None:
        for target in ("result-actor", "result-discovery", "receipt"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as temporary:
                run_dir, _, _ = _validated_mapper_run(Path(temporary) / "workspace")
                path = (
                    run_dir / "mapper-result.json"
                    if target != "receipt"
                    else run_dir / "orchestration" / "mapper-validation.json"
                )
                value = json.loads(path.read_text(encoding="utf-8"))
                value.pop("content_digest")
                if target == "result-actor":
                    value["actor"]["name"] = "Caller Chosen"
                elif target == "result-discovery":
                    value["discovery"]["agent_id"] = "caller-chosen-mapper"
                else:
                    value["mapper_result_digest"] = "sha256:" + "0" * 64
                qh.atomic_write_json(path, qh.seal_artifact(value))

                code, _, errors = run_cli(
                    "run-next", "--run-dir", str(run_dir),
                    "--evaluated-at", EVALUATED_AT,
                )

                self.assertEqual(qh.EXIT_VALIDATION, code)
                self.assertFalse((run_dir / "plan.json").exists())
                self.assertTrue(errors)

    def test_packet_index_does_not_bypass_mapper_authority_revalidation(self) -> None:
        for target in ("result", "receipt"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                run_dir, plan, _ = _validated_mapper_run(root / "workspace")
                plan_path = write_json(root / "plan.json", plan)
                code, _, errors = _agent_packets(run_dir, plan_path)
                self.assertEqual(qh.EXIT_OK, code, errors)
                self.assertTrue((run_dir / "packets" / "index.json").is_file())

                path = (
                    run_dir / "mapper-result.json"
                    if target == "result"
                    else run_dir / "orchestration" / "mapper-validation.json"
                )
                value = json.loads(path.read_text(encoding="utf-8"))
                value.pop("content_digest")
                if target == "result":
                    value["discovery"]["reasons"] = [
                        "Resealed after packet materialization."
                    ]
                else:
                    value["mapper_result_digest"] = "sha256:" + "0" * 64
                qh.atomic_write_json(path, qh.seal_artifact(value))

                code, output, errors = run_cli(
                    "run-next",
                    "--run-dir",
                    str(run_dir),
                    "--evaluated-at",
                    EVALUATED_AT,
                )

                self.assertEqual(qh.EXIT_VALIDATION, code)
                self.assertEqual([], output)
                self.assertTrue(errors)

    def test_accepted_mapper_workflows_are_exact_plan_authority(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "workspace"
            run_dir, plan, _ = _validated_mapper_run(workspace)
            plan["workflows"][0]["title"] = "Lead-authored replacement"
            plan_path = write_json(Path(temporary) / "plan.json", plan)

            code, _, errors = _agent_packets(run_dir, plan_path)

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn(
                "workflows must exactly match",
                errors[0]["error"]["message"],
            )
            self.assertFalse((run_dir / "packets" / "index.json").exists())


if __name__ == "__main__":
    unittest.main()
