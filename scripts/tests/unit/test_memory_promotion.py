#!/usr/bin/env python3
"""Promotion and lifecycle tests for cross-run QA memory."""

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
from qa_harness_lib.memory.operations import plan_memory_promotion

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.memory_promotion_fixtures import (
    CANDIDATE_EVALUATED_AT,
    PROMOTION_OUTCOME_BUCKETS,
    _passing_functional_handoff,
    _rebind_handoff_run,
    derive_candidates,
    init_memory,
    materialize_completed_run,
    promotion_evaluated_at,
)
from scripts.tests.unit.test_memory_cli import run_cli, write_json


class MemoryPromotionLifecycleTests(unittest.TestCase):
    def _prepared(self, root: Path) -> tuple[dict[str, Any], Path, Path, dict[str, Any]]:
        run = materialize_completed_run(root / "run")
        memory_dir = root / "memory"
        initialized = init_memory(memory_dir)
        candidates_path = root / "candidates.json"
        code, _, error = derive_candidates(run, memory_dir, candidates_path)
        self.assertEqual(qh.EXIT_OK, code, error)
        candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
        return run, memory_dir, candidates_path, {"initialized": initialized, "value": candidates}

    def test_workflow_auto_promotion_requires_exact_sealed_intake_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, source_reference in (
                ("matching", None),
                ("different", "different-requirement-source"),
            ):
                with self.subTest(source_reference=name):
                    plan = plan_fixture(mode="off")
                    if source_reference is not None:
                        intake = copy.deepcopy(plan["contract"]["intake"])
                        intake.pop("content_digest")
                        intake["discovery_boundary"]["requirement_sources"] = [
                            {
                                "kind": "requirement",
                                "reference": source_reference,
                            }
                        ]
                        plan["contract"]["intake"] = qh.seal_artifact(intake)
                    run = materialize_completed_run(
                        root / f"run-{name}", plan_value=plan
                    )
                    memory_dir = root / f"memory-{name}"
                    init_memory(memory_dir)
                    candidates_path = root / f"candidates-{name}.json"
                    code, _, error = derive_candidates(
                        run, memory_dir, candidates_path
                    )
                    self.assertEqual(qh.EXIT_OK, code, error)
                    candidates = json.loads(
                        candidates_path.read_text(encoding="utf-8")
                    )
                    workflows = [
                        item
                        for item in candidates["candidates"]
                        if item["memory_kind"] == "workflow"
                    ]
                    authored = next(
                        item
                        for item in workflows
                        if "checkpoint_reachability"
                        not in item["record"]["observations"][0]["payload"]
                    )
                    observed = next(
                        item
                        for item in workflows
                        if item["record"]["observations"][0]["payload"].get(
                            "checkpoint_reachability"
                        )
                    )
                    if source_reference is None:
                        self.assertEqual(
                            "source-backed-workflow",
                            authored["promotion_basis"],
                        )
                        self.assertFalse(authored["review_required"])
                        self.assertEqual("active", authored["record"]["status"])
                    else:
                        self.assertEqual(
                            "unverified-workflow", authored["promotion_basis"]
                        )
                        self.assertTrue(authored["review_required"])
                        self.assertEqual(
                            "candidate", authored["record"]["status"]
                        )
                    self.assertEqual(
                        "browser-observed-workflow",
                        observed["promotion_basis"],
                    )
                    self.assertTrue(observed["review_required"])
                    self.assertEqual("candidate", observed["record"]["status"])

    def _promote(
        self,
        run: dict[str, Any],
        candidates_path: Path,
        memory_dir: Path,
        output: Path,
        *,
        expected_catalog_digest: str | None = None,
        approvals: list[str] | None = None,
        approval_file: Path | None = None,
        evaluated_at: str | None = None,
    ) -> tuple[int, list[dict[str, Any]], list[dict[str, Any]]]:
        arguments = [
            "memory-promote",
            "--candidates",
            str(candidates_path),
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
            evaluated_at or promotion_evaluated_at(candidates_path),
        ]
        for candidate_id in approvals or []:
            arguments.extend(["--approve", candidate_id])
        if approval_file is not None:
            arguments.extend(["--approval-file", str(approval_file)])
        if expected_catalog_digest is not None:
            arguments.extend(["--expected-catalog-digest", expected_catalog_digest])
        arguments.extend(["--out", str(output)])
        return run_cli(*arguments)

    def _inspect(self, memory_dir: Path, output: Path) -> dict[str, Any]:
        code, _, error = run_cli(
            "memory-inspect",
            "--memory-dir",
            str(memory_dir),
            "--namespace-id",
            "checkout-staging",
            "--out",
            str(output),
        )
        self.assertEqual(qh.EXIT_OK, code, error)
        return json.loads(output.read_text(encoding="utf-8"))["catalog"]

    def test_guarded_hybrid_promotion_outcomes_idempotence_and_catalog_cas(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run, memory_dir, candidates_path, prepared = self._prepared(root)
            candidates = prepared["value"]
            self.assertTrue(candidates["candidates"])
            self.assertTrue(all(item["promotion_eligible"] for item in candidates["candidates"]))
            self.assertTrue(
                all(
                    item["promotion_policy"] == "guarded-hybrid"
                    for item in candidates["candidates"]
                )
            )
            self.assertEqual(
                {
                    "browser-observed-workflow",
                    "safe-aggregate",
                    "source-backed-fact",
                    "source-backed-workflow",
                },
                {item["promotion_basis"] for item in candidates["candidates"]},
            )
            direct_ids = {
                item["candidate_id"]
                for item in candidates["candidates"]
                if not item["review_required"]
            }
            review_required_ids = {
                item["candidate_id"]
                for item in candidates["candidates"]
                if item["review_required"]
            }
            activation_ids = {
                item["candidate_id"]
                for item in candidates["candidates"]
                if not item["review_required"] and item["record"]["status"] == "active"
            }
            pending_ids = direct_ids - activation_ids
            self.assertTrue(activation_ids)
            self.assertTrue(pending_ids)
            self.assertTrue(review_required_ids)

            initial_digest = prepared["initialized"]["catalog_digest"]
            first_path = root / "promotion-1.json"
            code, stdout, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                first_path,
                expected_catalog_digest=initial_digest,
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            first = json.loads(first_path.read_text(encoding="utf-8"))
            self.assertEqual("activated", first["status"])
            self.assertEqual(
                activation_ids,
                {item["candidate_id"] for item in first["activated"]},
            )
            self.assertEqual(
                pending_ids,
                {item["candidate_id"] for item in first["aggregated-pending"]},
            )
            self.assertEqual(
                review_required_ids,
                {item["candidate_id"] for item in first["held"]},
            )
            self.assertEqual([], first["updated-active"])
            self.assertEqual([], first["quarantined"])
            self.assertEqual([], first["noop"])
            for bucket in PROMOTION_OUTCOME_BUCKETS:
                self.assertIsInstance(first[bucket], list)
            self.assertEqual(0, first["generation_before"])
            self.assertEqual(1, first["generation_after"])
            self.assertEqual(len(first["activated"]), stdout[-1]["activated"])
            self.assertEqual(
                len(first["aggregated-pending"]),
                stdout[-1]["aggregated_pending"],
            )
            self.assertEqual(len(first["held"]), stdout[-1]["held"])

            catalog = self._inspect(memory_dir, root / "inspect-1.json")
            namespace_dir = memory_dir / "checkout-staging"
            self.assertTrue((namespace_dir / "catalog.json").is_file())
            self.assertTrue((namespace_dir / "index.sqlite3").is_file())
            self.assertTrue((namespace_dir / ".catalog.lock").is_file())
            for stored_record in catalog["records"]:
                revision = (
                    namespace_dir
                    / "records"
                    / stored_record["memory_id"]
                    / f"{stored_record['content_digest'].split(':', 1)[1]}.json"
                )
                self.assertEqual(
                    stored_record,
                    json.loads(revision.read_text(encoding="utf-8")),
                )
            receipt_directory = (
                namespace_dir
                / "promotions"
                / candidates["source_digest"].split(":", 1)[1]
            )
            receipt_path = (
                receipt_directory
                / f"{first['content_digest'].split(':', 1)[1]}.json"
            )
            self.assertEqual(first, json.loads(receipt_path.read_text(encoding="utf-8")))

            exact_path = root / "inspect-record.json"
            exact_id = catalog["records"][0]["memory_id"]
            code, _, error = run_cli(
                "memory-inspect",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--memory-id",
                exact_id,
                "--out",
                str(exact_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            self.assertEqual(
                exact_id,
                json.loads(exact_path.read_text(encoding="utf-8"))["record"]["memory_id"],
            )
            exact_inspection = json.loads(exact_path.read_text(encoding="utf-8"))
            self.assertEqual(
                [receipt_path.relative_to(namespace_dir).as_posix()],
                [item["relative_path"] for item in exact_inspection["promotions"]],
            )
            active_kinds = {
                item["memory_kind"]
                for item in catalog["records"]
                if item["status"] == "active"
            }
            self.assertIn("finding-history", active_kinds)
            self.assertIn("workflow", active_kinds)
            flake_records = [
                item for item in catalog["records"] if item["memory_kind"] == "flaky-path"
            ]
            self.assertTrue(flake_records)
            self.assertTrue(all(item["status"] == "candidate" for item in flake_records))

            replay_path = root / "promotion-replay.json"
            code, _, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                replay_path,
                expected_catalog_digest=catalog["content_digest"],
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            replay = json.loads(replay_path.read_text(encoding="utf-8"))
            self.assertEqual("held", replay["status"])
            self.assertEqual(
                direct_ids,
                {item["candidate_id"] for item in replay["noop"]},
            )
            self.assertEqual(
                review_required_ids,
                {item["candidate_id"] for item in replay["held"]},
            )
            for bucket in (
                "activated",
                "updated-active",
                "aggregated-pending",
                "quarantined",
            ):
                self.assertEqual([], replay[bucket])
            self.assertEqual(catalog["content_digest"], replay["catalog_after_digest"])
            self.assertEqual(replay["generation_before"], replay["generation_after"])
            replay_receipt = (
                receipt_directory
                / f"{replay['content_digest'].split(':', 1)[1]}.json"
            )
            self.assertEqual(
                replay, json.loads(replay_receipt.read_text(encoding="utf-8"))
            )
            self.assertEqual(2, len(list(receipt_directory.glob("*.json"))))

            stale_path = root / "stale-promotion.json"
            code, _, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                stale_path,
                expected_catalog_digest=initial_digest,
            )
            self.assertEqual(qh.EXIT_MERGE_CONFLICT, code)
            self.assertEqual("MEMORY_CATALOG_CONFLICT", error[-1]["error"]["code"])
            self.assertFalse(stale_path.exists())

            approval_path = root / "approved-observed-workflow.json"
            code, _, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                approval_path,
                expected_catalog_digest=catalog["content_digest"],
                approvals=sorted(review_required_ids),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            approved = json.loads(approval_path.read_text(encoding="utf-8"))
            self.assertEqual(
                review_required_ids,
                {item["candidate_id"] for item in approved["activated"]},
            )
            self.assertEqual(
                direct_ids,
                {item["candidate_id"] for item in approved["noop"]},
            )
            for bucket in (
                "updated-active",
                "aggregated-pending",
                "quarantined",
                "held",
            ):
                self.assertEqual([], approved[bucket])
            approved_catalog = self._inspect(memory_dir, root / "approved-catalog.json")
            reviewed_memory_ids = {
                item["memory_id"]
                for item in candidates["candidates"]
                if item["candidate_id"] in review_required_ids
            }
            self.assertTrue(
                all(
                    item["status"] == "active"
                    for item in approved_catalog["records"]
                    if item["memory_id"] in reviewed_memory_ids
                )
            )
            self.assertIn(
                "workflow",
                {
                    item["memory_kind"]
                    for item in approved_catalog["records"]
                    if item["status"] == "active"
                },
            )

    def test_promotion_rederives_candidates_and_rejects_self_sealed_policy_forgery(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            intake = copy.deepcopy(plan["contract"]["intake"])
            intake.pop("content_digest")
            intake["discovery_boundary"]["requirement_sources"] = [
                {
                    "kind": "requirement",
                    "reference": "unrelated-authority",
                }
            ]
            plan["contract"]["intake"] = qh.seal_artifact(intake)
            run = materialize_completed_run(root / "run", plan_value=plan)
            memory_dir = root / "memory"
            initialized = init_memory(memory_dir)
            candidates_path = root / "candidates.json"
            code, _, error = derive_candidates(run, memory_dir, candidates_path)
            self.assertEqual(qh.EXIT_OK, code, error)
            forged = json.loads(candidates_path.read_text(encoding="utf-8"))
            workflow_index = next(
                index
                for index, item in enumerate(forged["candidates"])
                if item["promotion_basis"] == "unverified-workflow"
            )
            forged_candidate = copy.deepcopy(forged["candidates"][workflow_index])
            forged_record = copy.deepcopy(forged_candidate["record"])
            forged_record.pop("content_digest")
            forged_record["status"] = "active"
            forged_candidate["record"] = qh.seal_artifact(forged_record)
            forged_candidate["promotion_basis"] = "source-backed-workflow"
            forged_candidate["review_required"] = False
            forged_candidate.pop("content_digest")
            forged["candidates"][workflow_index] = qh.seal_artifact(
                forged_candidate
            )
            forged.pop("content_digest")
            forged = qh.seal_artifact(forged)
            forged_path = write_json(root / "forged-candidates.json", qh.seal_artifact(forged))

            output = root / "forged-promotion.json"
            code, _, error = self._promote(
                run,
                forged_path,
                memory_dir,
                output,
                expected_catalog_digest=initialized["catalog_digest"],
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_CANDIDATES_SOURCE_MISMATCH",
                error[-1]["error"]["code"],
            )
            self.assertFalse(output.exists())
            catalog = self._inspect(memory_dir, root / "unmodified-catalog.json")
            self.assertEqual(0, catalog["generation"])
            self.assertEqual([], catalog["records"])

    def test_low_level_auto_workflow_promotion_requires_source_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run, memory_dir, candidates_path, _ = self._prepared(root)
            candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
            catalog = self._inspect(memory_dir, root / "catalog.json")

            with self.assertRaises(qh.HarnessError) as caught:
                plan_memory_promotion(
                    candidates,
                    catalog,
                    None,
                    evaluated_at=promotion_evaluated_at(candidates_path),
                )

            self.assertEqual(
                "MEMORY_PROMOTION_SOURCE_AUTHORITY_REQUIRED",
                caught.exception.error_code,
            )
            promotion, after = plan_memory_promotion(
                candidates,
                catalog,
                None,
                evaluated_at=promotion_evaluated_at(candidates_path),
                source_plan=run["plan_value"],
            )
            outcome_ids = {
                item["candidate_id"]
                for bucket in PROMOTION_OUTCOME_BUCKETS
                for item in promotion[bucket]
            }
            self.assertEqual(
                {item["candidate_id"] for item in candidates["candidates"]},
                outcome_ids,
            )
            self.assertEqual(1, after["generation"])

    def test_forget_prune_and_tombstones_prevent_stale_resurrection(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run, memory_dir, candidates_path, prepared = self._prepared(root)
            first_path = root / "promotion.json"
            code, _, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                first_path,
                expected_catalog_digest=prepared["initialized"]["catalog_digest"],
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            catalog = self._inspect(memory_dir, root / "catalog-before.json")
            record = next(
                item
                for item in catalog["records"]
                if item["memory_kind"] == "finding-history"
            )
            record_directory = memory_dir / "checkout-staging" / "records" / record["memory_id"]
            self.assertTrue(record_directory.is_dir())

            conflict_path = root / "forget-conflict.json"
            code, _, error = run_cli(
                "memory-forget",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--memory-id",
                record["memory_id"],
                "--expected-digest",
                "sha256:" + "f" * 64,
                "--out",
                str(conflict_path),
            )
            self.assertEqual(qh.EXIT_MERGE_CONFLICT, code)
            self.assertEqual("MEMORY_RECORD_CONFLICT", error[-1]["error"]["code"])
            self.assertFalse(conflict_path.exists())

            forget_path = root / "forget.json"
            code, _, error = run_cli(
                "memory-forget",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--memory-id",
                record["memory_id"],
                "--expected-digest",
                record["content_digest"],
                "--expected-catalog-digest",
                catalog["content_digest"],
                "--out",
                str(forget_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            forgotten = json.loads(forget_path.read_text(encoding="utf-8"))
            self.assertEqual([record["memory_id"]], forgotten["forgotten"])
            after_forget = self._inspect(memory_dir, root / "catalog-forgotten.json")
            self.assertNotIn(record["memory_id"], {item["memory_id"] for item in after_forget["records"]})
            tombstone = next(
                item
                for item in after_forget["tombstones"]
                if item["memory_id"] == record["memory_id"]
            )
            self.assertEqual("explicit-forget", tombstone["reason"])
            self.assertEqual(record["content_digest"], tombstone["record_digest"])
            self.assertFalse(record_directory.exists())

            replay_path = root / "promotion-after-forget.json"
            code, _, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                replay_path,
                expected_catalog_digest=after_forget["content_digest"],
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            replay = json.loads(replay_path.read_text(encoding="utf-8"))
            self.assertIn(record["memory_id"], {item["memory_id"] for item in replay["held"]})
            after_replay = self._inspect(memory_dir, root / "catalog-after-replay.json")
            self.assertNotIn(record["memory_id"], {item["memory_id"] for item in after_replay["records"]})

            prune_path = root / "prune.json"
            code, _, error = run_cli(
                "memory-prune",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--as-of",
                "2100-01-01T00:00:00Z",
                "--expected-catalog-digest",
                after_replay["content_digest"],
                "--out",
                str(prune_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            pruned = json.loads(prune_path.read_text(encoding="utf-8"))
            self.assertTrue(pruned["pruned"])
            final_catalog = self._inspect(memory_dir, root / "catalog-pruned.json")
            self.assertEqual([], final_catalog["records"])
            self.assertEqual(
                {record["memory_id"]},
                {item["memory_id"] for item in final_catalog["tombstones"]},
            )
            self.assertFalse(
                any(
                    (memory_dir / "checkout-staging" / "records" / memory_id).exists()
                    for memory_id in pruned["pruned"]
                )
            )
            self.assertTrue(run["plan"].is_file())
            self.assertTrue(run["report"].is_file())

    def test_promotion_holds_expired_candidates_and_rejects_unknown_approvals(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(
                root / "run", observation_date="2025-01-01"
            )
            memory_dir = root / "memory"
            initialized = init_memory(memory_dir)
            candidates_path = root / "candidates.json"
            code, _, error = derive_candidates(
                run,
                memory_dir,
                candidates_path,
                evaluated_at="2026-01-02T15:12:00Z",
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            candidates = json.loads(candidates_path.read_text(encoding="utf-8"))

            unknown_path = root / "unknown-approval.json"
            code, _, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                unknown_path,
                approvals=[qh.digest("qamc", {"absent": True})],
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual("MEMORY_APPROVAL_INVALID", error[-1]["error"]["code"])
            self.assertFalse(unknown_path.exists())

            expired_path = root / "expired-promotion.json"
            code, _, error = self._promote(
                run,
                candidates_path,
                memory_dir,
                expired_path,
                expected_catalog_digest=initialized["catalog_digest"],
                evaluated_at="2026-01-02T15:12:00Z",
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            receipt = json.loads(expired_path.read_text(encoding="utf-8"))
            self.assertEqual("2026-01-02T15:12:00Z", receipt["evaluated_at"])
            self.assertEqual("held", receipt["status"])
            for bucket in (
                "activated",
                "updated-active",
                "aggregated-pending",
                "quarantined",
                "noop",
            ):
                self.assertEqual([], receipt[bucket])
            self.assertEqual(
                {item["candidate_id"] for item in candidates["candidates"]},
                {item["candidate_id"] for item in receipt["held"]},
            )
            self.assertTrue(
                all("expired" in item["reason"] for item in receipt["held"])
            )
            stored = self._inspect(memory_dir, root / "expired-catalog.json")
            self.assertEqual(0, stored["generation"])
            self.assertEqual([], stored["records"])



if __name__ == "__main__":
    unittest.main()
