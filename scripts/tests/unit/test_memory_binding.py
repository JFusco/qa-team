#!/usr/bin/env python3
"""Plan binding and advisory packet/final-report integration tests."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_cli import (
    AS_OF,
    enable_learning_workspace,
    initialize_run_for_plan,
    read_physical_packets,
    run_cli,
    write_json,
)
from scripts.tests.unit.test_memory_promotion import materialize_completed_run
from scripts.tests.unit.test_memory_retrieval import (
    initialize_catalog,
    make_query,
    memory_record,
    retrieve,
)


def bind_selection(plan_path: Path, results_path: Path, output: Path) -> dict[str, Any]:
    code, _, error = run_cli(
        "memory-bind",
        "--plan",
        str(plan_path),
        "--results",
        str(results_path),
        "--out",
        str(output),
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)
    return json.loads(output.read_text(encoding="utf-8"))


def mapper_required_intake(plan: dict[str, Any]) -> dict[str, Any]:
    intake = copy.deepcopy(plan["contract"]["intake"])
    intake.pop("content_digest")
    assessment = next(
        item for item in intake["role_assessments"] if item["role"] == "mapper"
    )
    assessment.update(
        {
            "status": "required",
            "reasons": ["Observable workflow gaps require browser discovery."],
        }
    )
    return qh.seal_artifact(intake)


def materialize_canonical_learning_run(
    workspace: Path,
    *,
    plan: dict[str, Any] | None = None,
    records: list[dict[str, Any]] | None = None,
    functional_pass: bool = True,
    as_of: str = AS_OF,
) -> dict[str, Any]:
    """Complete one stable run after automatic plan recall and packet projection."""

    plan_value = copy.deepcopy(plan or plan_fixture(mode="off"))
    memory_dir = enable_learning_workspace(workspace)
    initialize_catalog(memory_dir, records=records or [])
    run_dir = initialize_run_for_plan(workspace, plan_value, as_of=as_of)
    qh.recall_mapper_memory(run_dir, plan_value["contract"]["intake"])
    plan_path = run_dir / "plan.json"
    qh.atomic_write_json(plan_path, plan_value)
    code, _, error = run_cli(
        "agent-packets",
        "--plan",
        str(plan_path),
        "--run-dir",
        str(run_dir),
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)

    packet_index = json.loads(
        (run_dir / "packets" / "index.json").read_text(encoding="utf-8")
    )
    packet_set = {
        "packets": read_physical_packets(run_dir),
        "blocked_assignments": packet_index["blocked_assignments"],
        "blocked_work": packet_index["blocked_work"],
        **(
            {"memory_selection_digest": packet_index["memory_selection_digest"]}
            if "memory_selection_digest" in packet_index
            else {}
        ),
    }
    run = materialize_completed_run(
        run_dir,
        run_id=plan_value["run_id"],
        plan_value=plan_value,
        packet_set_value=packet_set,
        functional_pass=functional_pass,
    )
    plan_value = run["plan_value"]
    baseline_report = run["report_value"]
    _, baseline_exit_code = qh.finalize_run(
        plan_value,
        json.loads(run["ledger"].read_text(encoding="utf-8")),
        json.loads(run["manifest"].read_text(encoding="utf-8")),
        None,
    )

    code, _, error = run_cli(
        "learning-feedback",
        "--run-dir",
        str(run_dir),
        "--plan",
        str(run["plan"]),
        "--ledger",
        str(run["ledger"]),
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)
    return {
        **run,
        "run_dir": run_dir,
        "memory_dir": memory_dir,
        "packet_index_value": packet_index,
        "packet_set_value": packet_set,
        "baseline_report_value": baseline_report,
        "baseline_exit_code": baseline_exit_code,
    }


class MemoryBindingTests(unittest.TestCase):
    def _results(
        self,
        root: Path,
        *,
        record_count: int = 1,
        max_bytes: int = 65536,
    ) -> tuple[dict[str, Any], Path, Path, Path]:
        root.mkdir(parents=True, exist_ok=True)
        plan = plan_fixture(mode="off")
        plan_path = write_json(root / "plan.json", plan)
        memory_dir = root / "memory"
        records = [
            memory_record("workflow", plan, suffix=f"record-{index:02d}")
            for index in range(record_count)
        ]
        initialize_catalog(memory_dir, records=records)
        query_path = make_query(
            root,
            memory_dir,
            plan=plan,
            per_kind=min(record_count, 10),
            total=min(record_count, 10),
            max_bytes=max_bytes,
        )
        results_path = root / "results.json"
        retrieve(query_path, memory_dir, results_path)
        return plan, plan_path, query_path, results_path

    def test_binding_is_exactly_plan_and_results_bound(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan, plan_path, _, results_path = self._results(root)
            selection_path = root / "selection.json"
            selection = bind_selection(plan_path, results_path, selection_path)
            self.assertEqual(qh.document_digest(plan), selection["plan_digest"])
            results = json.loads(results_path.read_text(encoding="utf-8"))
            self.assertEqual(results["content_digest"], selection["results_digest"])
            self.assertEqual("advisory-only", selection["authority"])
            self.assertFalse(selection["satisfies_current_run_evidence"])
            self.assertEqual(
                sorted(case["case_id"] for case in plan["coverage"]),
                [row["case_id"] for row in selection["selections"]],
            )

            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-selection",
                "--input",
                str(selection_path),
                "--plan",
                str(plan_path),
                "--memory-results",
                str(results_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            stale_plan = copy.deepcopy(plan)
            stale_plan["contract"]["ticketing"]["max_new_tickets"] = 9
            qh.validate_plan(stale_plan)
            stale_plan_path = write_json(root / "stale-plan.json", stale_plan)
            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-selection",
                "--input",
                str(selection_path),
                "--plan",
                str(stale_plan_path),
                "--memory-results",
                str(results_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("different plan", error[-1]["error"]["message"])

            alternate_query = make_query(
                root,
                root / "memory",
                plan=plan,
                name="alternate-query",
                as_of="2026-09-06T12:00:00Z",
            )
            narrower_path = root / "alternate-results.json"
            retrieve(alternate_query, root / "memory", narrower_path)
            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-selection",
                "--input",
                str(selection_path),
                "--plan",
                str(plan_path),
                "--memory-results",
                str(narrower_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("different results", error[-1]["error"]["message"])

    def test_plan_scoped_workflow_memory_projects_only_as_advisory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan, plan_path, _, specialist_results_path = self._results(root / "specialist")
            specialist_selection_path = root / "specialist-selection.json"
            specialist_selection = bind_selection(
                plan_path, specialist_results_path, specialist_selection_path
            )
            packets = qh.build_agent_packets(plan, specialist_selection)["packets"]
            functional = next(item for item in packets if item["agent_id"] == "functional-a")
            self.assertEqual("advisory-only", functional["memory"]["authority"])
            self.assertFalse(functional["memory"]["satisfies_current_run_evidence"])
            self.assertTrue(
                all(packet["memory"]["records"] for packet in packets)
            )
            self.assertTrue(
                all(
                    binding["case_id"] in packet["case_ids"]
                    for packet in packets
                    for binding in packet["memory"]["bindings"]
                )
            )

            incompatible_root = root / "incompatible"
            incompatible_plan = plan_fixture(mode="off")
            incompatible_plan_path = write_json(
                incompatible_root / "plan.json", incompatible_plan
            )
            incompatible_record = memory_record("finding-history", incompatible_plan)
            incompatible_record["selectors"].update(
                {
                    "case_ids": ["legacy-case"],
                    "scope_ids": ["legacy-scope"],
                    "module_ids": ["legacy-module"],
                    "workflow_ids": ["legacy-workflow"],
                    "route_patterns": ["/legacy"],
                }
            )
            incompatible_record = qh.seal_artifact(incompatible_record)
            incompatible_memory_dir = incompatible_root / "memory"
            initialize_catalog(
                incompatible_memory_dir, records=[incompatible_record]
            )
            incompatible_query = make_query(
                incompatible_root,
                incompatible_memory_dir,
                plan=incompatible_plan,
            )
            incompatible_results_path = incompatible_root / "results.json"
            incompatible_results = retrieve(
                incompatible_query,
                incompatible_memory_dir,
                incompatible_results_path,
            )
            self.assertEqual("weak-relevance", incompatible_results["status"])
            self.assertEqual([], incompatible_results["matches"])
            incompatible_selection_path = incompatible_root / "selection.json"
            incompatible_selection = bind_selection(
                incompatible_plan_path,
                incompatible_results_path,
                incompatible_selection_path,
            )
            self.assertEqual("no-memory", incompatible_selection["status"])
            self.assertEqual([], incompatible_selection["lead_only_matches"])
            incompatible_packets = qh.build_agent_packets(
                incompatible_plan, incompatible_selection
            )["packets"]
            self.assertTrue(
                all(not packet["memory"]["records"] for packet in incompatible_packets)
            )

    def test_non_browser_variant_mismatch_is_not_projected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            plan["coverage"][0]["variants"]["locale"] = "en-us"
            plan_path = write_json(root / "plan.json", plan)

            record = memory_record("flaky-path", plan)
            for index, source in enumerate(record["observations"]):
                observation = copy.deepcopy(source)
                observation.pop("content_digest")
                observation["payload"]["case_variants"][0]["variants"][
                    "locale"
                ] = "fr-fr"
                observation["payload_digest"] = qh.document_digest(
                    observation["payload"]
                )
                record["observations"][index] = qh.seal_artifact(observation)
            record["aggregate_payload"]["case_variants"][0]["variants"][
                "locale"
            ] = "fr-fr"
            record.pop("content_digest")
            record = qh.seal_artifact(record)

            memory_dir = root / "memory"
            initialize_catalog(memory_dir, records=[record])
            query_path = make_query(
                root,
                memory_dir,
                plan=plan,
            )
            results_path = root / "results.json"
            results = retrieve(query_path, memory_dir, results_path)
            self.assertEqual("specialist", results["matches"][0]["audience"])

            selection_path = root / "selection.json"
            selection = bind_selection(plan_path, results_path, selection_path)
            self.assertFalse(
                any(row["memories"] for row in selection["selections"])
            )
            self.assertEqual([], selection["lead_only_matches"])

            packets = qh.build_agent_packets(plan, selection)["packets"]
            self.assertTrue(all(not packet["memory"]["records"] for packet in packets))

    def test_fresh_plan_query_is_bound_to_exact_planned_cases(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _, plan_path, _, results_path = self._results(root)
            results = json.loads(results_path.read_text(encoding="utf-8"))
            self.assertTrue(results["matches"])
            query = json.loads((root / "query.json").read_text(encoding="utf-8"))
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertEqual("plan", query["phase"])
            self.assertEqual(qh.document_digest(plan), query["plan_digest"])
            self.assertTrue(
                all(item["audience"] == "specialist" for item in results["matches"])
            )

            selection_path = root / "broad-scope-selection.json"
            selection = bind_selection(plan_path, results_path, selection_path)
            selected = [
                memory
                for row in selection["selections"]
                for memory in row["memories"]
            ]
            self.assertTrue(selected)
            self.assertTrue(
                all(item["audience"] == "specialist" for item in selected)
            )
            self.assertTrue(
                all(item["record"] in [match["record"] for match in results["matches"]] for item in selected)
            )

            packets = qh.build_agent_packets(plan, selection)["packets"]
            functional = next(item for item in packets if item["agent_id"] == "functional-a")
            self.assertTrue(functional["memory"]["records"])
            self.assertTrue(functional["memory"]["bindings"])

    def test_specialist_projection_is_deterministically_compacted_below_24_kib(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _, plan_path, _, results_path = self._results(
                root, record_count=10, max_bytes=65_536
            )
            selection_path = root / "selection.json"
            selection = bind_selection(plan_path, results_path, selection_path)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            first = qh.build_agent_packets(plan, selection)["packets"]
            second = qh.build_agent_packets(plan, selection)["packets"]
            self.assertEqual(first, second)
            projections = [packet["memory"] for packet in first]
            self.assertTrue(
                all(
                    len(qh.canonical_json(projection).encode("utf-8"))
                    <= 24 * 1024
                    for projection in projections
                )
            )
            self.assertTrue(
                any(projection["omissions"]["record_count"] for projection in projections)
            )
            for projection in projections:
                delivered = {item["memory_id"] for item in projection["records"]}
                self.assertTrue(
                    all(
                        binding["memory_id"] in delivered
                        for binding in projection["bindings"]
                    )
                )

    def test_mapper_recall_uses_only_canonical_run_learning_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = mapper_required_intake(plan)
            intake_path = write_json(root / "mapper-intake.json", intake)

            off_workspace = root / "off-workspace"
            off_run_dir = initialize_run_for_plan(off_workspace, plan)
            baseline_path = root / "mapper-baseline.json"
            code, _, error = run_cli(
                "mapper-packet",
                "--intake",
                str(intake_path),
                "--run-dir",
                str(off_run_dir),
                "--out",
                str(baseline_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
            self.assertNotIn("memory", baseline)

            workspace = root / "learning-workspace"
            memory_dir = enable_learning_workspace(workspace)
            initialize_catalog(
                memory_dir,
                records=[memory_record("workflow", plan)],
            )
            run_dir = initialize_run_for_plan(workspace, plan)
            memory_path = root / "mapper-memory.json"
            code, _, error = run_cli(
                "mapper-packet",
                "--intake",
                str(intake_path),
                "--run-dir",
                str(run_dir),
                "--out",
                str(memory_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            packet = json.loads(memory_path.read_text(encoding="utf-8"))
            query = json.loads(
                (run_dir / "learning" / "mapper-query.json").read_text(
                    encoding="utf-8"
                )
            )
            results = json.loads(
                (run_dir / "learning" / "mapper-results.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual("mapper", query["phase"])
            self.assertEqual("2026-09-05T12:00:00Z", query["as_of"])
            self.assertEqual(query["content_digest"], results["query_digest"])
            self.assertEqual("advisory-only", packet["memory"]["authority"])
            self.assertFalse(packet["memory"]["satisfies_current_run_evidence"])
            self.assertTrue(packet["memory"]["matches"])
            self.assertTrue(
                all(
                    item["record"]["memory_kind"] == "workflow"
                    for item in packet["memory"]["matches"]
                )
            )

    def test_stable_run_reports_learning_without_changing_product_outcomes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            run = materialize_canonical_learning_run(
                root / "workspace",
                plan=plan,
                records=[memory_record("workflow", plan)],
            )
            report_path = run["run_dir"] / "report.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--ledger",
                str(run["ledger"]),
                "--manifest",
                str(run["manifest"]),
                "--learning-evaluated-at",
                AS_OF,
                "--out",
                str(report_path),
            )
            self.assertIn(code, {qh.FINAL_PASS, qh.FINAL_PASS_WITH_ISSUES, qh.FINAL_FAIL}, error)
            baseline = run["baseline_report_value"]
            report = json.loads(report_path.read_text(encoding="utf-8"))
            for field in ("verdict", "completion_status", "coverage", "checkpoints", "findings"):
                self.assertEqual(baseline[field], report[field])
            self.assertNotIn("memory", report)
            self.assertEqual("partial", report["learning"]["status"])
            self.assertEqual("memory-review", report["learning"]["next_action"])
            self.assertEqual("read-write", report["learning"]["effective_mode"])
            self.assertEqual(AS_OF, report["learning"]["as_of"])
            self.assertEqual("advisory-only", report["learning"]["authority"])
            self.assertFalse(report["learning"]["satisfies_current_run_evidence"])
            self.assertGreater(report["learning"]["delivery"]["binding_count"], 0)
            for name in (
                "session.json",
                "plan-query.json",
                "plan-results.json",
                "selection.json",
                "plan-impact.json",
                "feedback.json",
            ):
                self.assertTrue((run["run_dir"] / "learning" / name).is_file())

    def test_unconfigured_stable_run_preserves_ordinary_product_outcomes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            run_dir = initialize_run_for_plan(root / "workspace", plan)
            run = materialize_completed_run(run_dir)
            report_path = run_dir / "report.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--ledger",
                str(run["ledger"]),
                "--manifest",
                str(run["manifest"]),
                "--learning-evaluated-at",
                AS_OF,
                "--out",
                str(report_path),
            )
            self.assertIn(
                code,
                {qh.FINAL_PASS, qh.FINAL_PASS_WITH_ISSUES, qh.FINAL_FAIL},
                error,
            )
            report = json.loads(report_path.read_text(encoding="utf-8"))
            for field in (
                "verdict",
                "completion_status",
                "coverage",
                "checkpoints",
                "findings",
            ):
                self.assertEqual(run["report_value"][field], report[field])
            self.assertNotIn("memory", report)
            self.assertEqual("disabled", report["learning"]["status"])
            self.assertEqual("off", report["learning"]["effective_mode"])
            self.assertEqual(AS_OF, report["learning"]["as_of"])
            self.assertFalse(
                any(
                    (run_dir / "learning" / name).exists()
                    for name in (
                        "plan-query.json",
                        "plan-results.json",
                        "selection.json",
                        "plan-impact.json",
                        "feedback.json",
                    )
                )
            )


if __name__ == "__main__":
    unittest.main()
