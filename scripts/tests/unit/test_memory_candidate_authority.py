#!/usr/bin/env python3
"""Canonical source-authority tests for v2 QA memory candidates."""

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
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.test_memory_promotion import (
    derive_candidates,
    init_memory,
    materialize_completed_run,
    promotion_evaluated_at,
)
from scripts.tests.unit.test_memory_retrieval import (
    initialize_catalog,
    make_query,
    retrieve,
)


class MemoryCandidateAuthorityTests(unittest.TestCase):
    def test_observed_workflow_retrieval_preserves_exact_url_and_value_results(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = copy.deepcopy(plan_fixture())
            exact_url = "/checkout/" + "segment-" * 36
            exact_value = "QA-" + "normalized-value-" * 20
            open_operation = plan["workflows"][0]["steps"][0]["execution"][0]
            open_operation["target"]["value"] = exact_url
            open_operation["expected"]["value"] = exact_url
            plan["workflows"][0]["steps"][1]["execution"].append(
                {
                    "operation_id": "assert-normalized-checkout-value",
                    "action": "assert-value",
                    "target": {
                        "kind": "label",
                        "value": "Normalized checkout value",
                        "exact": True,
                    },
                    "parameters": {"value": exact_value},
                    "expected": {
                        "predicate": "value-equals",
                        "value": exact_value,
                    },
                    "mutation": "none",
                    "timeout_ms": 10000,
                }
            )
            plan = qh.validate_plan(plan)
            run = materialize_completed_run(
                root / "run", plan_value=plan, functional_pass=True
            )
            candidate_memory = root / "candidate-memory"
            init_memory(candidate_memory)
            candidates_path = root / "candidates.json"
            code, _, error = derive_candidates(
                run, candidate_memory, candidates_path
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
            observed_workflow = next(
                item
                for item in candidates["candidates"]
                if item["memory_kind"] == "workflow"
                and item["record"]["observations"][0]["payload"].get(
                    "checkpoint_reachability"
                )
            )
            reachability = observed_workflow["record"]["observations"][0][
                "payload"
            ]["checkpoint_reachability"]
            observations = [
                action_result["observed"]
                for checkpoint in reachability
                for action_result in checkpoint["action_results"]
            ]
            self.assertIn(
                {"predicate": "url-equals", "value": exact_url}, observations
            )
            self.assertIn(
                {"predicate": "value-equals", "value": exact_value},
                observations,
            )
            self.assertGreater(len(exact_url), 240)
            self.assertGreater(len(exact_value), 240)

            active_record = copy.deepcopy(observed_workflow["record"])
            active_record.pop("content_digest")
            active_record["status"] = "active"
            active_record = qh.seal_artifact(active_record)
            retrieval_memory = root / "retrieval-memory"
            initialize_catalog(retrieval_memory, records=[active_record])
            query_path = make_query(
                root,
                retrieval_memory,
                plan=plan,
                name="exact-action-results",
            )
            results = retrieve(
                query_path, retrieval_memory, root / "results.json"
            )
            retrieved = next(
                match["record"]
                for match in results["matches"]
                if match["record"]["memory_id"] == active_record["memory_id"]
            )
            self.assertEqual(active_record, retrieved)
            retrieved_observations = [
                action_result["observed"]
                for checkpoint in retrieved["observations"][0]["payload"][
                    "checkpoint_reachability"
                ]
                for action_result in checkpoint["action_results"]
            ]
            self.assertIn(
                {"predicate": "url-equals", "value": exact_url},
                retrieved_observations,
            )
            self.assertIn(
                {"predicate": "value-equals", "value": exact_value},
                retrieved_observations,
            )

    def test_candidates_are_sealed_to_canonical_v10_sources(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            init_memory(memory_dir)
            candidates_path = root / "candidates.json"
            code, stdout, stderr = derive_candidates(run, memory_dir, candidates_path)
            self.assertEqual(qh.EXIT_OK, code, stderr)
            self.assertEqual("memory-candidates", stdout[-1]["command"])
            candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
            self.assertEqual(qh.MEMORY_SCHEMA_VERSION, candidates["schema_version"])
            self.assertEqual("memory-candidates", candidates["kind"])
            self.assertEqual(run["plan_value"]["run_id"], candidates["run_id"])
            self.assertEqual(
                {"handoffs", "ledger", "plan", "report", "triage"},
                set(candidates["authority_digests"]),
            )
            self.assertEqual(
                qh.document_digest(candidates["authority_digests"]),
                candidates["source_digest"],
            )
            self.assertTrue(
                all(
                    value.startswith("sha256:")
                    for value in candidates["authority_digests"].values()
                )
            )

            unknown = qh.seal_artifact({**candidates, "unexpected": True})
            unknown_path = write_json(root / "unknown.json", unknown)
            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-candidates",
                "--input",
                str(unknown_path),
                "--plan",
                str(run["plan"]),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("unknown field", error[-1]["error"]["message"])

            wrong_source = copy.deepcopy(candidates)
            wrong_source["authority_digests"]["plan"] = "sha256:" + "f" * 64
            wrong_source = qh.seal_artifact(wrong_source)
            wrong_path = write_json(root / "wrong-source.json", wrong_source)
            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-candidates",
                "--input",
                str(wrong_path),
                "--plan",
                str(run["plan"]),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("authority", error[-1]["error"]["message"].lower())

    def test_candidates_reject_legacy_or_incomplete_run_authority(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            init_memory(memory_dir)

            legacy = copy.deepcopy(run["plan_value"])
            legacy["schema_version"] = "browser-qa/v9"
            run["plan"] = write_json(root / "legacy-plan.json", legacy)
            code, _, error = derive_candidates(run, memory_dir, root / "legacy.json")
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("fresh template", error[-1]["error"]["message"])

            run["plan"] = write_json(root / "run" / "plan.json", run["plan_value"])
            incomplete = copy.deepcopy(run["report_value"])
            incomplete["completion_status"] = "incomplete"
            run["report"] = write_json(root / "incomplete-report.json", incomplete)
            code, _, error = derive_candidates(
                run, memory_dir, root / "incomplete.json"
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_FINAL_REPORT_MISMATCH", error[-1]["error"]["code"]
            )

    def test_candidates_and_promotion_reject_a_noncanonical_final_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            initialized = init_memory(memory_dir)
            canonical_candidates_path = root / "canonical-candidates.json"
            code, _, error = derive_candidates(
                run, memory_dir, canonical_candidates_path
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            forged = copy.deepcopy(run["report_value"])
            forged["residual_risk"] = [
                *forged["residual_risk"],
                "A self-asserted report statement that was not finalized.",
            ]
            run["report"] = write_json(root / "forged-report.json", forged)
            derived_path = root / "forged-report-candidates.json"
            code, _, error = derive_candidates(run, memory_dir, derived_path)
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_FINAL_REPORT_MISMATCH", error[-1]["error"]["code"]
            )
            self.assertFalse(derived_path.exists())

            promotion_path = root / "forged-report-promotion.json"
            code, _, error = run_cli(
                "memory-promote",
                "--candidates",
                str(canonical_candidates_path),
                "--memory-dir",
                str(memory_dir),
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--manifest",
                str(run["manifest"]),
                "--triage",
                str(run["triage"]),
                "--report",
                str(run["report"]),
                "--evaluated-at",
                promotion_evaluated_at(canonical_candidates_path),
                "--expected-catalog-digest",
                initialized["catalog_digest"],
                "--out",
                str(promotion_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_FINAL_REPORT_MISMATCH", error[-1]["error"]["code"]
            )
            self.assertFalse(promotion_path.exists())
            catalog = json.loads(
                (memory_dir / "checkout-staging" / "catalog.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(0, catalog["generation"])
            self.assertEqual([], catalog["records"])

    def test_self_sealed_observed_workflow_cannot_bypass_exact_review(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            init_memory(memory_dir)
            candidates_path = root / "candidates.json"
            code, _, error = derive_candidates(
                run, memory_dir, candidates_path
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
            workflow_index = next(
                index
                for index, item in enumerate(candidates["candidates"])
                if item["promotion_basis"] == "browser-observed-workflow"
            )
            forged = copy.deepcopy(candidates)
            workflow = copy.deepcopy(forged["candidates"][workflow_index])
            workflow["review_required"] = False
            workflow.pop("content_digest")
            forged["candidates"][workflow_index] = qh.seal_artifact(workflow)
            forged.pop("content_digest")
            forged_path = write_json(
                root / "forged-workflow-policy.json", qh.seal_artifact(forged)
            )

            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-candidates",
                "--input",
                str(forged_path),
                "--plan",
                str(run["plan"]),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn(
                "deterministic promotion basis", error[-1]["error"]["message"]
            )


if __name__ == "__main__":
    unittest.main()
