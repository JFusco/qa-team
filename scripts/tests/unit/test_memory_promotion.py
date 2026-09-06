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

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    handoff_fixture,
    materialize_handoff_authority_fixture,
    merge_run_fixture,
    supporting_handoffs,
    triage_fixture,
)
from scripts.tests.unit.test_memory_cli import run_cli, write_json


def _rebind_handoff_run(handoff: dict[str, Any], run_id: str) -> dict[str, Any]:
    """Change the fixture run while preserving nested capture-index digest links."""

    value = copy.deepcopy(handoff)
    value["run_id"] = run_id
    for index, capture in enumerate(value.get("capture_indexes", [])):
        old_digest = capture["content_digest"]
        capture["run_id"] = run_id
        rebound = qh.seal_artifact(capture)
        value["capture_indexes"][index] = rebound
        replacement = rebound["content_digest"]
        for execution in value.get("executions", []):
            execution["capture_index_digests"] = [
                replacement if item == old_digest else item
                for item in execution.get("capture_index_digests", [])
            ]
            for evidence in execution.get("evidence", []):
                if evidence.get("capture", {}).get("capture_index_digest") == old_digest:
                    evidence["capture"]["capture_index_digest"] = replacement
    return value


def _passing_functional_handoff() -> dict[str, Any]:
    """Turn the evidence-complete functional fixture into a clean pass."""

    value = handoff_fixture()
    value["executions"][0]["status"] = "pass"
    for checkpoint in value["executions"][0]["checkpoint_results"]:
        checkpoint["status"] = "pass"
        if checkpoint["checkpoint_id"] == "order-submitted":
            checkpoint["observed"] = "Exactly one synthetic order was created."
    value["findings"] = []
    return value


def materialize_completed_run(
    root: Path,
    *,
    run_id: str = "checkout-run-001",
    functional_pass: bool = False,
    regression_fail: bool = False,
    regression_console_evidence: bool = False,
    observation_date: str | None = None,
) -> dict[str, Any]:
    """Write one small, canonical, completed v9 run for memory derivation."""

    plan = plan_fixture(mode="off")
    if run_id != plan["run_id"]:
        plan["run_id"] = run_id
        intake = copy.deepcopy(plan["contract"]["intake"])
        intake["run_id"] = run_id
        plan["contract"]["intake"] = qh.seal_artifact(intake)
    triage = (
        {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "triage",
            "run_id": "checkout-run-001",
            "decisions": [],
        }
        if functional_pass
        else triage_fixture()
    )
    functional = (
        _passing_functional_handoff()
        if functional_pass
        else handoff_fixture()
    )
    supporting = supporting_handoffs()
    if regression_console_evidence:
        regression = next(
            handoff for filename, handoff in supporting if filename == "regression.json"
        )
        regression["executions"][0]["evidence"].append(
            {
                "evidence_id": "ev-regression-console",
                "kind": "console",
                "summary": "No UI or network failure correlated with the warning.",
                "redaction_status": "reviewed-safe",
            }
        )
    if regression_fail:
        regression = next(
            handoff for filename, handoff in supporting if filename == "regression.json"
        )
        regression["executions"][0]["status"] = "fail"
        regression["executions"][0]["checkpoint_results"][-1].update(
            {"status": "fail", "observed": "Regression checkpoint failed."}
        )
        finding = copy.deepcopy(handoff_fixture()["findings"][0])
        finding.update(
            {
                "candidate_id": "finding-regression",
                "case_ids": ["checkout.regression.desktop"],
                "attempt_ids": ["regression-a:regression:01"],
                "observed_attempt_ids": ["regression-a:regression:01"],
                "evidence_ids": ["ev-regression-ui"],
            }
        )
        finding["identity"]["failure_code"] = "checkout-baseline-regressed"
        finding["identity"]["expected_invariant_id"] = "checkout-baseline-intact"
        regression["findings"] = [finding]
        decision = copy.deepcopy(triage_fixture()["decisions"][0])
        decision.update(
            {
                "finding_key": qh.finding_key(finding["identity"]),
                "canonical_title": "Adjacent checkout baseline regressed",
            }
        )
        triage["decisions"].append(decision)
    handoffs = [("functional.json", functional), *supporting]
    if observation_date is not None:
        for _, handoff in handoffs:
            for execution in handoff["executions"]:
                execution["observed_at"] = (
                    observation_date + execution["observed_at"][10:]
                )
    if run_id != triage["run_id"]:
        triage["run_id"] = run_id
        handoffs = [
            (filename, _rebind_handoff_run(handoff, run_id))
            for filename, handoff in handoffs
        ]
    handoffs = materialize_handoff_authority_fixture(root, plan, handoffs)
    ledger = merge_run_fixture(plan, handoffs, triage)
    manifest = qh.build_manifest(plan, ledger, None)
    report, _ = qh.finalize_run(plan, ledger, manifest, None)
    if report["completion_status"] != "complete":
        raise AssertionError(report["incomplete_reasons"])

    handoffs_dir = root / "handoffs"
    paths = {
        "plan": write_json(root / "plan.json", plan),
        "triage": write_json(root / "triage.json", triage),
        "ledger": write_json(root / "ledger.json", ledger),
        "manifest": write_json(root / "manifest.json", manifest),
        "report": write_json(root / "report.json", report),
        "handoffs_dir": handoffs_dir,
    }
    return {"plan_value": plan, "report_value": report, **paths}


def init_memory(memory_dir: Path, namespace_id: str = "checkout-staging") -> dict[str, Any]:
    code, stdout, stderr = run_cli(
        "memory-init",
        "--memory-dir",
        str(memory_dir),
        "--namespace-id",
        namespace_id,
        "--application",
        "storefront",
        "--environment-class",
        "staging",
    )
    if code != qh.EXIT_OK:
        raise AssertionError(stderr)
    return stdout[-1]


def derive_candidates(
    run: dict[str, Any], memory_dir: Path, output: Path, namespace_id: str = "checkout-staging"
) -> tuple[int, list[dict[str, Any]], list[dict[str, Any]]]:
    return run_cli(
        "memory-candidates",
        "--memory-dir",
        str(memory_dir),
        "--namespace-id",
        namespace_id,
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
        "--out",
        str(output),
    )


class MemoryCandidateAuthorityTests(unittest.TestCase):
    def test_candidates_are_sealed_to_canonical_v8_sources(self) -> None:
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
            self.assertEqual("browser-qa-memory/v1", candidates["schema_version"])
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
            legacy["schema_version"] = "browser-qa/v7"
            run["plan"] = write_json(root / "legacy-plan.json", legacy)
            code, _, error = derive_candidates(run, memory_dir, root / "legacy.json")
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("fresh template", error[-1]["error"]["message"])

            run["plan"] = write_json(root / "run" / "plan.json", run["plan_value"])
            incomplete = copy.deepcopy(run["report_value"])
            incomplete["completion_status"] = "incomplete"
            run["report"] = write_json(root / "incomplete-report.json", incomplete)
            code, _, error = derive_candidates(run, memory_dir, root / "incomplete.json")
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
            code, _, error = derive_candidates(
                run, memory_dir, derived_path
            )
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

    def test_auto_promotion_thresholds_idempotence_and_catalog_cas(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run, memory_dir, candidates_path, prepared = self._prepared(root)
            candidates = prepared["value"]
            self.assertTrue(candidates["candidates"])
            self.assertTrue(all(item["promotion_eligible"] for item in candidates["candidates"]))
            auto_ids = {
                item["candidate_id"]
                for item in candidates["candidates"]
                if item["promotion_policy"] == "auto"
            }
            explicit_ids = {
                item["candidate_id"]
                for item in candidates["candidates"]
                if item["promotion_policy"] == "explicit"
            }
            self.assertTrue(auto_ids)
            self.assertTrue(explicit_ids)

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
            self.assertEqual("promoted", first["status"])
            self.assertEqual(auto_ids, {item["candidate_id"] for item in first["promoted"]})
            self.assertEqual(explicit_ids, {item["candidate_id"] for item in first["held"]})
            self.assertEqual(0, first["generation_before"])
            self.assertEqual(1, first["generation_after"])
            self.assertEqual(len(first["promoted"]), stdout[-1]["promoted"])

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
            self.assertTrue({"workflow", "finding-history"}.issubset(active_kinds))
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
            self.assertEqual(auto_ids, {item["candidate_id"] for item in replay["noop"]})
            self.assertEqual(explicit_ids, {item["candidate_id"] for item in replay["held"]})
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
                approvals=sorted(explicit_ids),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            approved = json.loads(approval_path.read_text(encoding="utf-8"))
            self.assertEqual(
                explicit_ids,
                {item["candidate_id"] for item in approved["promoted"]},
            )
            approved_catalog = self._inspect(memory_dir, root / "approved-catalog.json")
            explicit_memory_ids = {
                item["memory_id"]
                for item in candidates["candidates"]
                if item["candidate_id"] in explicit_ids
            }
            self.assertTrue(
                all(
                    item["status"] == "active"
                    for item in approved_catalog["records"]
                    if item["memory_id"] in explicit_memory_ids
                )
            )

    def test_promotion_rederives_candidates_and_rejects_self_sealed_policy_forgery(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run, memory_dir, candidates_path, prepared = self._prepared(root)
            forged = copy.deepcopy(prepared["value"])
            forged_candidate = forged["candidates"][0]
            forged_candidate["promotion_eligible"] = not forged_candidate["promotion_eligible"]
            forged["candidates"][0] = qh.seal_artifact(forged_candidate)
            forged_path = write_json(root / "forged-candidates.json", qh.seal_artifact(forged))

            output = root / "forged-promotion.json"
            code, _, error = self._promote(
                run,
                forged_path,
                memory_dir,
                output,
                expected_catalog_digest=prepared["initialized"]["catalog_digest"],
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
                item for item in catalog["records"] if item["memory_kind"] == "workflow"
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
            code, _, error = derive_candidates(run, memory_dir, candidates_path)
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
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            receipt = json.loads(expired_path.read_text(encoding="utf-8"))
            self.assertEqual([], receipt["promoted"])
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
