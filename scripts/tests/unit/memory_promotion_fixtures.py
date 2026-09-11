#!/usr/bin/env python3
"""Canonical completed-run fixtures shared by memory promotion tests."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    handoff_fixture,
    materialize_handoff_authority_fixture,
    merge_run_fixture,
    supporting_handoffs,
    triage_fixture,
)
from scripts.tests.unit.test_memory_cli import run_cli


PROMOTION_OUTCOME_BUCKETS = (
    "activated",
    "updated-active",
    "aggregated-pending",
    "quarantined",
    "held",
    "noop",
)
CANDIDATE_EVALUATED_AT = "2026-09-05T15:12:00Z"


def promotion_evaluated_at(candidates_path: Path) -> str:
    """Use the candidate artifact's sealed decision time explicitly."""

    return json.loads(candidates_path.read_text(encoding="utf-8"))["evaluated_at"]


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
    for index, checkpoint in enumerate(
        value["executions"][0]["checkpoint_results"]
    ):
        checkpoint["status"] = "pass"
        if checkpoint["checkpoint_id"] == "order-submitted":
            projection = checkpoint["action_results"][0]
            projection["expectation_outcome"] = "matched"
            projection["observed"] = {
                "predicate": "mutation-applied",
                "value": True,
            }
            projection["result_digest"] = qh.document_digest(
                {
                    "fixture": "passing-functional",
                    "sequence": index + 2,
                    "observed": projection["observed"],
                }
            )
    value["findings"] = []
    return value


def materialize_completed_run(
    root: Path,
    *,
    run_id: str = "checkout-run-001",
    plan_value: dict[str, Any] | None = None,
    packet_set_value: dict[str, Any] | None = None,
    functional_pass: bool = False,
    regression_fail: bool = False,
    regression_console_evidence: bool = False,
    observation_date: str | None = None,
) -> dict[str, Any]:
    """Write one small, canonical, completed v10 run for memory derivation."""

    plan = copy.deepcopy(plan_value or plan_fixture(mode="off"))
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
        checkpoint = regression["executions"][0]["checkpoint_results"][-1]
        checkpoint["status"] = "fail"
        checkpoint["action_results"][0]["expectation_outcome"] = "mismatched"
        checkpoint["action_results"][0]["observed"] = {
            "predicate": "mutation-applied",
            "value": False,
        }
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
                execution["observed_at"] = observation_date + execution["observed_at"][10:]
    if run_id != triage["run_id"]:
        triage["run_id"] = run_id
        handoffs = [
            (filename, _rebind_handoff_run(handoff, run_id))
            for filename, handoff in handoffs
        ]
    handoffs = materialize_handoff_authority_fixture(
        root, plan, handoffs, packet_set=packet_set_value
    )
    ledger = merge_run_fixture(plan, handoffs, triage)
    manifest = qh.build_manifest(plan, ledger, None)
    report, _ = qh.finalize_run(plan, ledger, manifest, None)
    if report["completion_status"] != "complete":
        raise AssertionError(report["incomplete_reasons"])

    handoffs_dir = root / "handoffs"
    canonical_paths = {
        "plan": root / "plan.json",
        "triage": root / "triage.json",
        "ledger": root / "ledger.json",
        "manifest": root / "manifest.json",
        "report": root / "report.json",
    }
    for name, path in canonical_paths.items():
        qh.atomic_write_json(path, locals()[name])
    paths = {**canonical_paths, "handoffs_dir": handoffs_dir}
    return {"plan_value": plan, "report_value": report, **paths}


def init_memory(
    memory_dir: Path, namespace_id: str = "checkout-staging"
) -> dict[str, Any]:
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
    run: dict[str, Any],
    memory_dir: Path,
    output: Path,
    namespace_id: str = "checkout-staging",
    *,
    evaluated_at: str = CANDIDATE_EVALUATED_AT,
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
        "--evaluated-at",
        evaluated_at,
        "--out",
        str(output),
    )
