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
    cli_json_bytes,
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


class MemoryBindingTests(unittest.TestCase):
    def _results(
        self,
        root: Path,
        *,
        selector: str = "case_id=checkout.rapid-submit.desktop",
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
            selector=selector,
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

            narrower = copy.deepcopy(results)
            narrower["matches"] = []
            narrower["status"] = "no-memory"
            narrower = qh.seal_artifact(narrower)
            narrower_path = write_json(root / "narrower-results.json", narrower)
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

    def test_specialist_memory_is_projected_but_lead_only_memory_never_reaches_workers(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan, plan_path, _, specialist_results_path = self._results(root / "specialist")
            specialist_selection_path = root / "specialist-selection.json"
            bind_selection(plan_path, specialist_results_path, specialist_selection_path)
            run_dir = initialize_run_for_plan(root / "specialist-workspace", plan)
            code, _, error = run_cli(
                "agent-packets",
                "--plan",
                str(plan_path),
                "--memory-selection",
                str(specialist_selection_path),
                "--run-dir",
                str(run_dir),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            packets = read_physical_packets(run_dir)
            functional = next(item for item in packets if item["agent_id"] == "functional-a")
            self.assertEqual("advisory-only", functional["memory"]["authority"])
            self.assertFalse(functional["memory"]["satisfies_current_run_evidence"])
            self.assertNotIn(
                "memory",
                next(item for item in packets if item["agent_id"] == "regression-a"),
            )

            lead_root = root / "lead"
            lead_plan, lead_plan_path, _, lead_results_path = self._results(
                lead_root, selector="workflow_id=place-order"
            )
            lead_results = json.loads(lead_results_path.read_text(encoding="utf-8"))
            self.assertTrue(lead_results["matches"])
            self.assertTrue(
                all(item["audience"] == "lead-only" for item in lead_results["matches"])
            )
            lead_selection_path = root / "lead-selection.json"
            selection = bind_selection(lead_plan_path, lead_results_path, lead_selection_path)
            self.assertEqual([], selection["lead_only_matches"])
            self.assertTrue(
                any(row["memories"] for row in selection["selections"])
            )
            lead_run_dir = initialize_run_for_plan(root / "lead-workspace", lead_plan)
            code, _, error = run_cli(
                "agent-packets",
                "--plan",
                str(lead_plan_path),
                "--memory-selection",
                str(lead_selection_path),
                "--run-dir",
                str(lead_run_dir),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            lead_packets = read_physical_packets(lead_run_dir)
            self.assertTrue(any("memory" in packet for packet in lead_packets))
            qh.validate_plan(lead_plan)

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
            finding_key = incompatible_record["selectors"]["finding_keys"][0]
            incompatible_query = make_query(
                incompatible_root,
                incompatible_memory_dir,
                selector=f"finding_key={finding_key}",
            )
            incompatible_results_path = incompatible_root / "results.json"
            incompatible_results = retrieve(
                incompatible_query,
                incompatible_memory_dir,
                incompatible_results_path,
            )
            self.assertTrue(incompatible_results["matches"])
            self.assertTrue(
                all(
                    item["audience"] == "lead-only"
                    for item in incompatible_results["matches"]
                )
            )
            incompatible_selection_path = incompatible_root / "selection.json"
            incompatible_selection = bind_selection(
                incompatible_plan_path,
                incompatible_results_path,
                incompatible_selection_path,
            )
            self.assertEqual(
                incompatible_results["matches"],
                incompatible_selection["lead_only_matches"],
            )
            incompatible_run_dir = initialize_run_for_plan(
                incompatible_root / "workspace", incompatible_plan
            )
            code, _, error = run_cli(
                "agent-packets",
                "--plan",
                str(incompatible_plan_path),
                "--memory-selection",
                str(incompatible_selection_path),
                "--run-dir",
                str(incompatible_run_dir),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            incompatible_packets = read_physical_packets(incompatible_run_dir)
            self.assertFalse(any("memory" in packet for packet in incompatible_packets))

    def test_non_browser_variant_mismatch_remains_lead_only(self) -> None:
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
                intake=plan["contract"]["intake"],
                selector="scope_id=checkout",
            )
            results_path = root / "results.json"
            results = retrieve(query_path, memory_dir, results_path)
            self.assertEqual("lead-only", results["matches"][0]["audience"])

            selection_path = root / "selection.json"
            selection = bind_selection(plan_path, results_path, selection_path)
            self.assertFalse(
                any(row["memories"] for row in selection["selections"])
            )
            self.assertEqual(
                [record["memory_id"]],
                [match["record"]["memory_id"] for match in selection["lead_only_matches"]],
            )

            run_dir = initialize_run_for_plan(root / "workspace", plan)
            code, _, error = run_cli(
                "agent-packets",
                "--plan",
                str(plan_path),
                "--memory-selection",
                str(selection_path),
                "--run-dir",
                str(run_dir),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            packets = read_physical_packets(run_dir)
            self.assertFalse(any("memory" in packet for packet in packets))

    def test_broad_preplan_scope_query_is_rescored_against_exact_planned_cases(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _, plan_path, _, results_path = self._results(
                root, selector="scope_id=checkout"
            )
            results = json.loads(results_path.read_text(encoding="utf-8"))
            self.assertTrue(results["matches"])
            self.assertTrue(
                all(item["audience"] == "lead-only" for item in results["matches"])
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

            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            run_dir = initialize_run_for_plan(root / "workspace", plan)
            code, _, error = run_cli(
                "agent-packets",
                "--plan",
                str(plan_path),
                "--memory-selection",
                str(selection_path),
                "--run-dir",
                str(run_dir),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            packets = read_physical_packets(run_dir)
            functional = next(item for item in packets if item["agent_id"] == "functional-a")
            self.assertTrue(functional["memory"]["selections"])

    def test_specialist_projection_has_a_hard_24_kib_limit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _, plan_path, _, results_path = self._results(
                root, record_count=10, max_bytes=65_536
            )
            selection_path = root / "selection.json"
            selection = bind_selection(plan_path, results_path, selection_path)
            projected = {
                "selection_digest": selection["content_digest"],
                "namespace": selection["namespace"],
                "authority": "advisory-only",
                "satisfies_current_run_evidence": False,
                "selections": [
                    row for row in selection["selections"] if row["memories"]
                ],
            }
            self.assertGreater(len(qh.canonical_json(projected).encode("utf-8")), 24 * 1024)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            run_dir = initialize_run_for_plan(root / "workspace", plan)
            code, _, error = run_cli(
                "agent-packets",
                "--plan",
                str(plan_path),
                "--memory-selection",
                str(selection_path),
                "--run-dir",
                str(run_dir),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("24 KiB", error[-1]["error"]["message"])
            self.assertEqual([], read_physical_packets(run_dir))

    def test_mapper_receives_only_optional_advisory_workflow_memory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan, _, _, results_path = self._results(
                root, selector="workflow_id=place-order"
            )
            intake = mapper_required_intake(plan)
            intake_path = write_json(root / "mapper-intake.json", intake)

            baseline_path = root / "mapper-baseline.json"
            code, _, error = run_cli(
                "mapper-packet",
                "--intake",
                str(intake_path),
                "--out",
                str(baseline_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
            self.assertNotIn("memory", baseline)

            stale_path = root / "mapper-stale-memory.json"
            code, _, error = run_cli(
                "mapper-packet",
                "--intake",
                str(intake_path),
                "--memory-results",
                str(results_path),
                "--out",
                str(stale_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("intake", error[-1]["error"]["message"].lower())
            self.assertFalse(stale_path.exists())

            matching_query = make_query(
                root,
                root / "memory",
                intake=intake,
                selector="workflow_id=place-order",
                name="mapper-query",
            )
            matching_results_path = root / "mapper-results.json"
            retrieve(matching_query, root / "memory", matching_results_path)
            memory_path = root / "mapper-memory.json"
            code, _, error = run_cli(
                "mapper-packet",
                "--intake",
                str(intake_path),
                "--memory-results",
                str(matching_results_path),
                "--out",
                str(memory_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            packet = json.loads(memory_path.read_text(encoding="utf-8"))
            self.assertEqual("advisory-only", packet["memory"]["authority"])
            self.assertFalse(packet["memory"]["satisfies_current_run_evidence"])
            self.assertTrue(packet["memory"]["matches"])
            self.assertTrue(
                all(
                    item["record"]["memory_kind"] == "workflow"
                    for item in packet["memory"]["matches"]
                )
            )

    def test_finalize_reports_memory_without_changing_current_run_verdict_or_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            plan = run["plan_value"]
            memory_dir = root / "memory"
            initialize_catalog(memory_dir, records=[memory_record("workflow", plan)])
            query_path = make_query(root, memory_dir)
            results_path = root / "results.json"
            retrieve(query_path, memory_dir, results_path)
            selection_path = root / "selection.json"
            bind_selection(run["plan"], results_path, selection_path)
            report_path = root / "report-with-memory.json"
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
                "--memory-selection",
                str(selection_path),
                "--out",
                str(report_path),
            )
            self.assertIn(code, {qh.FINAL_PASS, qh.FINAL_PASS_WITH_ISSUES, qh.FINAL_FAIL}, error)
            baseline = run["report_value"]
            report = json.loads(report_path.read_text(encoding="utf-8"))
            for field in ("verdict", "completion_status", "coverage", "checkpoints", "findings"):
                self.assertEqual(baseline[field], report[field])
            self.assertEqual("advisory-only", report["memory"]["authority"])
            self.assertFalse(report["memory"]["satisfies_current_run_evidence"])
            self.assertGreater(report["memory"]["selected_records"], 0)

    def test_finalize_without_memory_is_byte_identical_to_the_existing_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            report_path = root / "report-without-memory.json"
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
                "--out",
                str(report_path),
            )
            self.assertIn(
                code,
                {qh.FINAL_PASS, qh.FINAL_PASS_WITH_ISSUES, qh.FINAL_FAIL},
                error,
            )
            self.assertEqual(
                cli_json_bytes(run["report_value"]),
                report_path.read_bytes(),
            )
            self.assertNotIn("memory", run["report_value"])


if __name__ == "__main__":
    unittest.main()
