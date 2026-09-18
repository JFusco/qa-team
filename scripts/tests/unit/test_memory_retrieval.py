#!/usr/bin/env python3
"""Deterministic retrieval, namespace, quota, and catalog compatibility tests."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory.store import MemoryStore

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import IDENTITY
from scripts.tests.unit.test_memory_cli import run_cli, write_json


SELECTOR_FIELDS = tuple(qh.SELECTOR_FIELDS)
MEMORY_RECORD_KINDS = (
    "workflow",
    "finding-history",
    "flaky-path",
    "regression-edge",
    "known-console-noise",
)
AS_OF = "2026-09-05T12:00:00Z"


def selectors(memory_kind: str, *, case_ids: list[str] | None = None) -> dict[str, list[str]]:
    value = {key: [] for key in SELECTOR_FIELDS}
    value.update(
        {
            "memory_kinds": [memory_kind],
            "case_ids": case_ids or ["checkout.rapid-submit.desktop"],
            "scope_ids": ["checkout"],
            "module_ids": ["payment"],
            "workflow_ids": ["place-order"],
            "route_patterns": ["/checkout"],
            "browser_profiles": ["chrome-desktop"],
            "personas": ["buyer"],
        }
    )
    if memory_kind == "known-console-noise":
        value.update(
            {
                "state_ids": ["submitting-payment"],
                "action_ids": ["submit-order"],
                "checkpoint_ids": ["order-submitted"],
            }
        )
    if memory_kind in {"finding-history", "regression-edge"}:
        value["finding_keys"] = [qh.finding_key(IDENTITY)]
    return value


def memory_payload(memory_kind: str, plan: dict[str, Any]) -> dict[str, Any]:
    finding = qh.finding_key(IDENTITY)
    if memory_kind == "workflow":
        return {"workflow": copy.deepcopy(plan["workflows"][0])}
    if memory_kind == "finding-history":
        return {
            "finding_key": finding,
            "identity": copy.deepcopy(IDENTITY),
            "title": "Rapid checkout submission creates duplicate orders",
            "triage": {
                "disposition": "validated",
                "severity": "critical",
                "expected_behavior_confirmed": True,
                "lead_reviewed": True,
            },
            "occurrence": {"attempts": 1, "observed": 1, "rate": "1/1"},
            "case_ids": ["checkout.rapid-submit.desktop"],
        }
    if memory_kind == "flaky-path":
        return {
            "case_id": "checkout.rapid-submit.desktop",
            "outcome_counts": {
                "pass": 2,
                "fail": 1,
                "blocked": 0,
                "needs-product-decision": 0,
                "not-run": 0,
            },
            "attempts": 3,
            "observed_failures": 1,
            "checkpoint_gaps": [],
            "run_ids": [
                "checkout-run-001",
                "checkout-run-002",
                "checkout-run-003",
            ],
            "case_variants": [
                {
                    "case_id": "checkout.rapid-submit.desktop",
                    "variants": {
                        "browser_profile": "chrome-desktop",
                        "persona": "buyer",
                    },
                }
            ],
        }
    if memory_kind == "regression-edge":
        return {
            "left_case_id": "checkout.rapid-submit.desktop",
            "right_case_id": "checkout.regression.desktop",
            "basis": "shared-root-cause",
            "finding_keys": [finding],
            "support_count": 2,
            "joint_failure_run_ids": ["checkout-run-001", "checkout-run-002"],
            "case_variants": [
                {
                    "case_id": "checkout.rapid-submit.desktop",
                    "variants": {
                        "browser_profile": "chrome-desktop",
                        "persona": "buyer",
                    },
                },
                {
                    "case_id": "checkout.regression.desktop",
                    "variants": {
                        "browser_profile": "chrome-desktop",
                        "persona": "buyer",
                    },
                },
            ],
        }
    if memory_kind == "known-console-noise":
        message = "ResizeObserver loop completed."
        source = "checkout.js:42"
        top_frame = "submitOrder (checkout.js:42:7)"
        return {
            "signature": qh.console_signature("warning", message, source, top_frame),
            "level": "warning",
            "message_template": message,
            "message_digest": qh.document_digest(message),
            "source": source,
            "top_frame": top_frame,
            "route_pattern": "/checkout",
            "state_id": "submitting-payment",
            "max_occurrences": 2,
            "case_ids": ["checkout.rapid-submit.desktop"],
            "action_ids": ["submit-order"],
            "checkpoint_ids": ["order-submitted"],
            "correlation": "none",
            "clean_run_ids": [
                "checkout-run-001",
                "checkout-run-002",
                "checkout-run-003",
            ],
            "approval": {
                "owner": "qa-lead",
                "rationale": "Observed only on three clean completed checkout runs.",
                "valid_from": "2026-09-02T15:10:00Z",
                "valid_until": "2026-10-02T15:10:00Z",
                "occurrence_range": {"minimum": 0, "maximum": 2},
                "context": {
                    "route_pattern": "/checkout",
                    "state_id": "submitting-payment",
                    "case_ids": ["checkout.rapid-submit.desktop"],
                    "action_ids": ["submit-order"],
                    "checkpoint_ids": ["order-submitted"],
                    "browser_profiles": ["chrome-desktop"],
                    "personas": ["buyer"],
                },
            },
        }
    raise AssertionError(memory_kind)


def memory_record(
    memory_kind: str,
    plan: dict[str, Any],
    *,
    suffix: str = "a",
    confidence: str = "confirmed",
    observed_at: str = "2026-09-02T15:10:00Z",
) -> dict[str, Any]:
    payload = memory_payload(memory_kind, plan)
    expiry = datetime.fromisoformat(observed_at.replace("Z", "+00:00")) + timedelta(
        days=qh.DEFAULT_RETENTION_DAYS[memory_kind]
    )
    observation_payloads = [(f"checkout-run-{suffix}", payload)]
    aggregate_payload = None
    if memory_kind == "flaky-path":
        observation_payloads = []
        outcomes = ("pass", "pass", "fail")
        for run_id, outcome in zip(payload["run_ids"], outcomes):
            observation_payload = copy.deepcopy(payload)
            observation_payload["outcome_counts"] = {
                key: int(key == outcome) for key in payload["outcome_counts"]
            }
            observation_payload["attempts"] = 1
            observation_payload["observed_failures"] = int(outcome == "fail")
            observation_payload["run_ids"] = [run_id]
            observation_payloads.append((run_id, observation_payload))
        aggregate_payload = payload
    elif memory_kind == "regression-edge":
        observation_payloads = []
        for run_id in payload["joint_failure_run_ids"]:
            observation_payload = copy.deepcopy(payload)
            observation_payload["support_count"] = 1
            observation_payload["joint_failure_run_ids"] = [run_id]
            observation_payloads.append((run_id, observation_payload))
        aggregate_payload = payload
    elif memory_kind == "known-console-noise":
        observation_payloads = []
        for run_id in payload["clean_run_ids"]:
            observation_payload = copy.deepcopy(payload)
            observation_payload["clean_run_ids"] = [run_id]
            observation_payload["approval"] = None
            observation_payloads.append((run_id, observation_payload))
        aggregate_payload = payload
    observations = []
    for run_id, observation_payload in observation_payloads:
        observations.append(
            qh.seal_artifact(
                {
                    "observation_id": qh.digest(
                        "qao",
                        {
                            "kind": memory_kind,
                            "suffix": suffix,
                            "run_id": run_id,
                            "payload": observation_payload,
                        },
                    ),
                    "run_id": run_id,
                    "observed_at": observed_at,
                    "authority_digests": {"plan": qh.document_digest(plan)},
                    "evidence_ids": [],
                    "payload": observation_payload,
                    "payload_digest": qh.document_digest(observation_payload),
                }
            )
        )
    observations.sort(key=lambda item: item["observation_id"])
    if memory_kind == "flaky-path":
        aggregate_payload["run_ids"] = [
            item["run_id"] for item in observations
        ]
    record = {
            "memory_id": qh.digest("qam", {"kind": memory_kind, "suffix": suffix}),
            "memory_kind": memory_kind,
            "subject_key": f"{memory_kind}:{suffix}",
            "status": "active",
            "confidence": confidence,
            "selectors": selectors(memory_kind),
            "first_observed_at": observed_at,
            "last_observed_at": observed_at,
            "expires_at": expiry.isoformat().replace("+00:00", "Z"),
            "observations": observations,
        }
    if aggregate_payload is not None:
        record["aggregate_payload"] = aggregate_payload
    return qh.seal_artifact(record)


def initialize_catalog(
    memory_dir: Path,
    *,
    namespace_id: str = "checkout-staging",
    records: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    code, _, error = run_cli(
        "memory-init",
        "--memory-dir",
        str(memory_dir),
        "--namespace-id",
        namespace_id,
        "--application",
        "storefront",
        "--environment-class",
        "staging",
        "--tenant",
        "shop-staging",
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)
    catalog_path = memory_dir / namespace_id / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    if records:
        catalog["generation"] += 1
        catalog["records"] = sorted(
            records, key=lambda item: (item["memory_kind"], item["memory_id"])
        )
        catalog = qh.seal_artifact(catalog)
        qh.validate_memory_artifact(catalog, "memory-catalog")
        write_json(catalog_path, catalog)
    return catalog


def make_query(
    root: Path,
    memory_dir: Path,
    *,
    intake: dict[str, Any] | None = None,
    plan: dict[str, Any] | None = None,
    namespace_id: str = "checkout-staging",
    selector: str | list[str] = "case_id=checkout.rapid-submit.desktop",
    per_kind: int = 10,
    total: int = 40,
    max_bytes: int = 65536,
    name: str = "query",
    as_of: str = AS_OF,
) -> Path:
    if intake is not None and plan is not None:
        raise AssertionError("query source must be either intake or plan")
    source_value = plan or intake or plan_fixture(mode="draft")["contract"]["intake"]
    source_kind = "plan" if plan is not None else "intake"
    source_path = write_json(root / f"{name}-{source_kind}.json", source_value)
    query_path = root / f"{name}.json"
    selector_arguments: list[str] = []
    for item in [selector] if isinstance(selector, str) else selector:
        selector_arguments.extend(["--selector", item])
    code, _, error = run_cli(
        "memory-query",
        f"--{source_kind}",
        str(source_path),
        "--memory-dir",
        str(memory_dir),
        "--namespace-id",
        namespace_id,
        "--as-of",
        as_of,
        *([] if plan is not None else selector_arguments),
        "--per-kind-limit",
        str(per_kind),
        "--total-limit",
        str(total),
        "--max-bytes",
        str(max_bytes),
        "--out",
        str(query_path),
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)
    return query_path


def retrieve(query_path: Path, memory_dir: Path, output: Path) -> dict[str, Any]:
    code, _, error = run_cli(
        "memory-retrieve",
        "--query",
        str(query_path),
        "--memory-dir",
        str(memory_dir),
        "--out",
        str(output),
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)
    return json.loads(output.read_text(encoding="utf-8"))


class MemoryRetrievalTests(unittest.TestCase):
    def test_grown_record_is_projected_without_losing_catalog_authority(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            plan = qh.validate_plan(plan_fixture(mode="off"))
            record = memory_record("finding-history", plan, suffix="grown")
            source_observation = record["observations"][0]
            observations = []
            for index in range(30):
                observation = {
                    **source_observation,
                    "observation_id": qh.digest(
                        "qao",
                        {"source": source_observation["observation_id"], "index": index},
                    ),
                    "run_id": f"checkout-run-history-{index:02d}",
                }
                observations.append(qh.seal_artifact({
                    key: value for key, value in observation.items()
                    if key != "content_digest"
                }))
            record["observations"] = sorted(
                observations, key=lambda item: item["observation_id"]
            )
            record = qh.seal_artifact({
                key: value for key, value in record.items()
                if key != "content_digest"
            })
            self.assertGreater(
                len(qh.canonical_json(record).encode("utf-8")), 24_576
            )
            initialize_catalog(memory_dir, records=[record])

            query_path = make_query(
                root, memory_dir, plan=plan, max_bytes=24_576, name="grown"
            )
            results = retrieve(query_path, memory_dir, root / "results.json")
            repeated = retrieve(query_path, memory_dir, root / "results-repeated.json")

            self.assertEqual(results, repeated)
            self.assertEqual("matched", results["status"])
            self.assertEqual(0, results["diagnostics"]["omitted_by_byte_cap"])
            self.assertEqual(1, len(results["matches"]))
            projected = results["matches"][0]["record"]
            self.assertEqual(1, len(projected["observations"]))
            self.assertEqual(
                record["content_digest"],
                projected["delivery_projection"]["source_record_digest"],
            )
            self.assertEqual(
                30,
                projected["delivery_projection"]["source_observation_count"],
            )
            self.assertEqual(
                sorted(item["run_id"] for item in record["observations"]),
                projected["delivery_projection"]["source_run_ids"],
            )
            self.assertLessEqual(
                len(qh.canonical_json(results).encode("utf-8")), 24_576
            )

            selection = qh.bind_memory(plan, results)
            packets = qh.build_agent_packets(plan, selection)
            packet = next(
                item for item in packets["packets"]
                if item["assignment_id"] == "functional-a"
            )
            delivered = packet["memory"]["records"][0]["record"]
            self.assertEqual(projected["content_digest"], delivered["content_digest"])
            tampered = copy.deepcopy(delivered)
            tampered["delivery_projection"]["source_observation_count"] = 17
            with self.assertRaises(qh.HarnessError):
                qh.validate_memory_record(tampered)

            catalog = MemoryStore(str(memory_dir), results["namespace"]).load()
            self.assertEqual(record["content_digest"], catalog["records"][0]["content_digest"])
            self.assertEqual(30, len(catalog["records"][0]["observations"]))

    def test_empty_catalog_reports_explicit_status_at_minimum_byte_budget(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            initialize_catalog(memory_dir)
            query_path = make_query(root, memory_dir, max_bytes=2_048)
            results = retrieve(query_path, memory_dir, root / "results.json")
            self.assertEqual("empty-catalog", results["status"])
            self.assertEqual([], results["matches"])
            self.assertLessEqual(
                len(qh.canonical_json(results).encode("utf-8")), 2_048
            )

    def test_qualified_ranking_order_and_count_quotas_are_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            plan = plan_fixture(mode="off")
            records = [memory_record(kind, plan) for kind in MEMORY_RECORD_KINDS]
            records.append(memory_record("workflow", plan, suffix="b", confidence="high"))
            initialize_catalog(memory_dir, records=records)

            query_path = make_query(
                root, memory_dir, per_kind=1, total=3, name="specialist"
            )
            first = retrieve(query_path, memory_dir, root / "first.json")
            second = retrieve(query_path, memory_dir, root / "second.json")
            self.assertEqual(first, second)
            self.assertEqual("matched-with-omissions", first["status"])
            self.assertEqual([1, 2, 3], [row["rank"] for row in first["matches"]])
            self.assertEqual(
                sorted(
                    first["matches"],
                    key=lambda row: (
                        -row["score"],
                        -datetime.fromisoformat(
                            row["record"]["last_observed_at"].replace(
                                "Z", "+00:00"
                            )
                        ).timestamp(),
                        row["record"]["memory_id"],
                    ),
                ),
                first["matches"],
            )
            kinds = [row["record"]["memory_kind"] for row in first["matches"]]
            self.assertEqual(len(kinds), len(set(kinds)))
            self.assertTrue(
                all(
                    row["audience"]
                    == (
                        "lead-only"
                        if row["record"]["memory_kind"] == "known-console-noise"
                        else "specialist"
                    )
                    for row in first["matches"]
                )
            )
            self.assertTrue(
                all(row["qualification"] in {"exact", "corroborated"} for row in first["matches"])
            )

            kind_query = make_query(
                root,
                memory_dir,
                selector=[
                    "case_id=checkout.rapid-submit.desktop",
                    "memory_kinds=workflow",
                ],
                name="workflow-only",
            )
            workflow_only = retrieve(
                kind_query, memory_dir, root / "workflow-only.json"
            )
            self.assertTrue(workflow_only["matches"])
            self.assertTrue(
                all(
                    item["record"]["memory_kind"] == "workflow"
                    for item in workflow_only["matches"]
                )
            )

            lead_query = make_query(
                root,
                memory_dir,
                selector="workflow_id=place-order",
                name="lead",
            )
            lead = retrieve(lead_query, memory_dir, root / "lead.json")
            self.assertTrue(lead["matches"])
            self.assertTrue(all(row["audience"] == "lead-only" for row in lead["matches"]))
            self.assertTrue(
                all(row["qualification"] in {"exact", "corroborated"} for row in lead["matches"])
            )

            weak_memory_dir = root / "weak-memory"
            weak_record = memory_record("finding-history", plan, suffix="weak")
            weak_record["selectors"]["personas"] = []
            weak_record = qh.seal_artifact(weak_record)
            initialize_catalog(weak_memory_dir, records=[weak_record])
            weak_query = make_query(
                root,
                weak_memory_dir,
                selector=[
                    "case_id=unknown-case",
                    "memory_kinds=finding-history",
                ],
                name="weak",
            )
            weak = retrieve(weak_query, weak_memory_dir, root / "weak.json")
            self.assertEqual("weak-relevance", weak["status"])
            self.assertEqual([], weak["matches"])

    def test_fully_byte_omitted_eligible_results_report_the_omission(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            plan = plan_fixture(mode="off")
            initialize_catalog(memory_dir, records=[memory_record("workflow", plan)])
            query_path = make_query(root, memory_dir, max_bytes=2048)
            results = retrieve(query_path, memory_dir, root / "results.json")
            self.assertEqual("matched-with-omissions", results["status"])
            self.assertEqual([], results["matches"])
            self.assertEqual(1, results["diagnostics"]["eligible_matches"])
            self.assertEqual(0, results["diagnostics"]["omitted_by_count_cap"])
            self.assertEqual(1, results["diagnostics"]["omitted_by_byte_cap"])
            self.assertEqual(0, results["diagnostics"]["excluded_incompatible"])
            qh.validate_memory_artifact(results, "memory-results")

    def test_byte_cap_keeps_a_smaller_eligible_record(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            plan = qh.validate_plan(plan_fixture(mode="off"))
            smaller = memory_record(
                "workflow",
                plan,
                suffix="smaller",
                observed_at="2026-09-02T15:10:00Z",
            )
            larger = memory_record(
                "workflow",
                plan,
                suffix="larger",
                observed_at="2026-09-03T15:10:00Z",
            )
            observation = copy.deepcopy(larger["observations"][0])
            observation["evidence_ids"] = [
                f"evidence-byte-cap-{index:04d}" for index in range(1000)
            ]
            observation = qh.seal_artifact(
                {
                    key: value
                    for key, value in observation.items()
                    if key != "content_digest"
                }
            )
            larger["observations"] = [observation]
            larger = qh.seal_artifact(
                {key: value for key, value in larger.items() if key != "content_digest"}
            )
            self.assertGreater(
                len(qh.canonical_json(larger).encode("utf-8")), 24_576
            )
            initialize_catalog(memory_dir, records=[larger, smaller])

            query_path = make_query(root, memory_dir, max_bytes=24_576)
            results = retrieve(query_path, memory_dir, root / "results.json")

            self.assertEqual("matched-with-omissions", results["status"])
            self.assertEqual(2, results["diagnostics"]["eligible_matches"])
            self.assertEqual(1, results["diagnostics"]["omitted_by_byte_cap"])
            self.assertEqual(
                [smaller["memory_id"]],
                [item["record"]["memory_id"] for item in results["matches"]],
            )

    def test_missing_or_mismatched_namespace_fails_closed_and_namespaces_are_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            plan = plan_fixture(mode="off")
            initialize_catalog(
                memory_dir,
                namespace_id="checkout-staging",
                records=[memory_record("workflow", plan)],
            )
            initialize_catalog(memory_dir, namespace_id="checkout-test", records=[])

            query_a = make_query(root, memory_dir, namespace_id="checkout-staging", name="a")
            query_b = make_query(root, memory_dir, namespace_id="checkout-test", name="b")
            self.assertEqual(
                "matched", retrieve(query_a, memory_dir, root / "a-results.json")["status"]
            )
            self.assertEqual(
                "empty-catalog", retrieve(query_b, memory_dir, root / "b-results.json")["status"]
            )

            query = json.loads(query_a.read_text(encoding="utf-8"))
            query["namespace"]["tenant"] = "different-tenant"
            query = qh.seal_artifact(query)
            mismatched = write_json(root / "mismatched.json", query)
            code, _, error = run_cli(
                "memory-retrieve",
                "--query",
                str(mismatched),
                "--memory-dir",
                str(memory_dir),
                "--out",
                str(root / "mismatched-results.json"),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("namespace", error[-1]["error"]["message"].lower())

            code, _, error = run_cli(
                "memory-retrieve",
                "--query",
                str(query_a),
                "--memory-dir",
                str(root / "missing-memory"),
                "--out",
                str(root / "missing-results.json"),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual("MEMORY_CATALOG_NOT_FOUND", error[-1]["error"]["code"])

    def test_legacy_indexes_and_mirrors_do_not_change_retrieval_or_get_rewritten(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            plan = plan_fixture(mode="off")
            catalog = initialize_catalog(memory_dir, records=[memory_record("workflow", plan)])
            query_path = make_query(root, memory_dir)
            expected = retrieve(query_path, memory_dir, root / "expected.json")
            namespace = memory_dir / "checkout-staging"
            self.assertFalse((namespace / "index.sqlite3").exists())
            self.assertFalse((namespace / "records").exists())
            legacy_files = {
                namespace / "index.sqlite3": b"obsolete sqlite contents",
                namespace / "records" / "old" / "revision.json": b"historical record",
                namespace / "objects" / "sha256" / "old.json": b"historical evidence",
            }
            for path, content in legacy_files.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            actual = retrieve(query_path, memory_dir, root / "legacy.json")
            self.assertEqual(expected, actual)
            self.assertEqual("json", actual["diagnostics"]["backend"])
            self.assertEqual(catalog, MemoryStore(memory_dir, catalog["namespace"]).load())
            for path, content in legacy_files.items():
                self.assertEqual(content, path.read_bytes())

    def test_tampered_catalog_still_fails_without_materialized_mirrors(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            catalog = initialize_catalog(
                memory_dir, records=[memory_record("workflow", plan_fixture(mode="off"))]
            )
            catalog["records"][0]["subject_key"] = "workflow:tampered"
            write_json(memory_dir / "checkout-staging" / "catalog.json", catalog)
            with self.assertRaises(qh.HarnessError):
                MemoryStore(memory_dir, catalog["namespace"]).load()


if __name__ == "__main__":
    unittest.main()
