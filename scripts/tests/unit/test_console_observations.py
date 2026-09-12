#!/usr/bin/env python3
"""Structured console-observation and known-noise contract tests."""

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
from scripts.tests.unit.test_memory_promotion import init_memory, materialize_completed_run
from scripts.tests.unit.test_memory_retrieval import make_query, retrieve


EVALUATED_AT = "2026-09-05T12:00:00Z"


def console_observations_fixture(
    *,
    message: str = "ResizeObserver loop completed.",
    plan: dict | None = None,
    case_id: str = "checkout.rapid-submit.desktop",
    attempt_id: str = "functional-a:rapid-submit:a",
    observed_at: str = "2026-09-02T15:10:00Z",
    classification: str = "expected-noise",
    correlation: str = "none",
    evidence_ids: list[str] | None = None,
) -> dict:
    plan_value = plan or plan_fixture(mode="off")
    run_id = plan_value["run_id"]
    source = "checkout.js:42"
    top_frame = "submitOrder (checkout.js:42:7)"
    item = {
        "observation_id": qh.digest(
            "qao",
            {
                "run_id": run_id,
                "case_id": case_id,
                "attempt_id": attempt_id,
                "message": message,
                "source": source,
            },
        ),
        "case_id": case_id,
        "attempt_id": attempt_id,
        "action_id": "submit-order",
        "checkpoint_id": "order-submitted",
        "browser_profile": "chrome-desktop",
        "persona": "buyer",
        "observed_at": observed_at,
        "level": "warning",
        "message_template": message,
        "message_digest": qh.document_digest(message),
        "source": source,
        "top_frame": top_frame,
        "route_pattern": "/checkout",
        "state_id": "submitting-payment",
        "occurrence_count": 2,
        "classification": classification,
        "correlation": correlation,
        "redaction_status": "reviewed-safe",
        "evidence_ids": evidence_ids or ["ev-a-console"],
        "signature": qh.console_signature("warning", message, source, top_frame),
    }
    return qh.seal_artifact(
        {
            "schema_version": qh.MEMORY_SCHEMA_VERSION,
            "kind": "console-observations",
            "run_id": run_id,
            "namespace": {
                "namespace_id": "checkout-staging",
                "application": "storefront",
                "environment_class": "staging",
                "tenant": None,
            },
            "source_artifact_digests": {
                "plan": qh.document_digest(plan_value),
            },
            "observations": [item],
        }
    )


class ConsoleObservationContractTests(unittest.TestCase):
    def test_console_sidecar_validates_against_exact_plan_context(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan_path = write_json(root / "plan.json", plan_fixture(mode="off"))
            observations_path = write_json(
                root / "console-observations.json", console_observations_fixture()
            )
            code, _, error = run_cli(
                "validate",
                "--kind",
                "console-observations",
                "--input",
                str(observations_path),
                "--plan",
                str(plan_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            legacy = copy.deepcopy(console_observations_fixture())
            legacy["schema_version"] = "browser-qa-observation/v1"
            legacy = qh.seal_artifact(legacy)
            legacy_path = write_json(root / "legacy-console-observations.json", legacy)
            code, _, error = run_cli(
                "validate",
                "--kind",
                "console-observations",
                "--input",
                str(legacy_path),
                "--plan",
                str(plan_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("version", error[-1]["error"]["message"].lower())

            for name, field, replacement, message in (
                ("message", "message_template", "A changed console message.", "message digest"),
                ("source", "source", "other.js:9", "signature"),
                ("action", "action_id", "unknown-action", "workflow"),
                ("checkpoint", "checkpoint_id", "unknown-checkpoint", "checkpoint"),
                ("browser", "browser_profile", "firefox-desktop", "planned case variant"),
                ("redaction", "redaction_status", "not-reviewed", "reviewed-safe"),
            ):
                with self.subTest(name=name):
                    invalid = copy.deepcopy(console_observations_fixture())
                    invalid["observations"][0][field] = replacement
                    invalid = qh.seal_artifact(invalid)
                    invalid_path = write_json(root / f"{name}.json", invalid)
                    code, _, error = run_cli(
                        "validate",
                        "--kind",
                        "console-observations",
                        "--input",
                        str(invalid_path),
                        "--plan",
                        str(plan_path),
                    )
                    self.assertEqual(qh.EXIT_VALIDATION, code)
                    self.assertIn(message, error[-1]["error"]["message"].lower())

    def test_console_signature_normalizes_whitespace_but_not_correlation_fields(self) -> None:
        signature = qh.console_signature(
            "WARNING",
            "  ResizeObserver   loop completed.  ",
            " checkout.js:42 ",
            " submitOrder   (checkout.js:42:7) ",
        )
        self.assertEqual(
            qh.console_signature(
                "warning",
                "ResizeObserver loop completed.",
                "checkout.js:42",
                "submitOrder (checkout.js:42:7)",
            ),
            signature,
        )
        self.assertNotEqual(
            signature,
            qh.console_signature(
                "error",
                "ResizeObserver loop completed.",
                "checkout.js:42",
                "submitOrder (checkout.js:42:7)",
            ),
        )
        self.assertNotEqual(
            signature,
            qh.console_signature(
                "warning",
                "ResizeObserver loop completed.",
                "checkout.js:43",
                "submitOrder (checkout.js:42:7)",
            ),
        )

    def test_shell_like_console_text_is_inert_and_capture_index_sources_are_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="off")
            plan_path = write_json(root / "plan.json", plan)
            inert = console_observations_fixture(
                plan=plan,
                message='Literal $(echo ignored) `noop` $HOME "quoted" \\server value.',
            )
            inert_path = write_json(root / "inert.json", inert)
            code, _, error = run_cli(
                "validate",
                "--kind",
                "console-observations",
                "--input",
                str(inert_path),
                "--plan",
                str(plan_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            capture_bound = copy.deepcopy(console_observations_fixture(plan=plan))
            capture_bound["source_artifact_digests"]["capture_index"] = (
                "sha256:" + "1" * 64
            )
            capture_bound_path = write_json(
                root / "capture-bound.json", qh.seal_artifact(capture_bound)
            )
            code, _, error = run_cli(
                "validate",
                "--kind",
                "console-observations",
                "--input",
                str(capture_bound_path),
                "--plan",
                str(plan_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("unknown field", error[-1]["error"]["message"])
            self.assertIn("capture_index", error[-1]["error"].get("details", []))

    def test_console_sidecars_reject_secrets_forbidden_files_and_unknown_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan_path = write_json(root / "plan.json", plan_fixture(mode="off"))
            cases = {
                "secret": "Authorization: Bearer abcdefghijklmnopqrstuvwxyz",
                "visual": "artifacts/console-screenshot.png",
            }
            for name, message in cases.items():
                with self.subTest(name=name):
                    artifact = console_observations_fixture(message=message)
                    path = write_json(root / f"{name}.json", artifact)
                    code, _, error = run_cli(
                        "validate",
                        "--kind",
                        "console-observations",
                        "--input",
                        str(path),
                        "--plan",
                        str(plan_path),
                    )
                    self.assertEqual(qh.EXIT_VALIDATION, code)
                    self.assertTrue(
                        any(
                            token in error[-1]["error"]["message"].lower()
                            for token in ("secret", "forbidden", "visual")
                        ),
                        error,
                    )

            unknown = console_observations_fixture()
            unknown["observations"][0]["stack_trace"] = "checkout.js:42"
            unknown = qh.seal_artifact(unknown)
            unknown_path = write_json(root / "unknown.json", unknown)
            code, _, error = run_cli(
                "validate",
                "--kind",
                "console-observations",
                "--input",
                str(unknown_path),
                "--plan",
                str(plan_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("unknown field", error[-1]["error"]["message"])


class KnownConsoleNoiseLifecycleTests(unittest.TestCase):
    def _derive(
        self,
        run: dict,
        memory_dir: Path,
        observations_dir: Path,
        output: Path,
    ) -> dict:
        code, _, error = run_cli(
            "memory-candidates",
            "--memory-dir",
            str(memory_dir),
            "--namespace-id",
            "checkout-staging",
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
            "--observations-dir",
            str(observations_dir),
            "--evaluated-at",
            EVALUATED_AT,
            "--out",
            str(output),
        )
        self.assertEqual(qh.EXIT_OK, code, error)
        return json.loads(output.read_text(encoding="utf-8"))

    def _promote(
        self,
        run: dict,
        memory_dir: Path,
        observations_dir: Path,
        candidates_path: Path,
        output: Path,
        *approval_arguments: str,
    ) -> dict:
        code, _, error = run_cli(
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
            "--observations-dir",
            str(observations_dir),
            "--evaluated-at",
            EVALUATED_AT,
            *approval_arguments,
            "--out",
            str(output),
        )
        self.assertEqual(qh.EXIT_OK, code, error)
        return json.loads(output.read_text(encoding="utf-8"))

    def test_only_uncorrelated_expected_noise_produces_a_console_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            init_memory(memory_dir)

            for name, classification, correlation, expected in (
                ("expected", "expected-noise", "none", 1),
                ("unexpected", "unexpected", "none", 0),
                ("correlated", "expected-noise", "ui-failure", 0),
            ):
                with self.subTest(name=name):
                    observations_dir = root / name
                    observations_dir.mkdir()
                    write_json(
                        observations_dir / "console.json",
                        console_observations_fixture(
                            plan=run["plan_value"],
                            classification=classification,
                            correlation=correlation,
                        ),
                    )
                    candidates = self._derive(
                        run,
                        memory_dir,
                        observations_dir,
                        root / f"{name}-candidates.json",
                    )
                    console_candidates = [
                        item
                        for item in candidates["candidates"]
                        if item["memory_kind"] == "known-console-noise"
                    ]
                    self.assertEqual(expected, len(console_candidates))
                    if console_candidates:
                        candidate = console_candidates[0]
                        self.assertEqual("guarded-hybrid", candidate["promotion_policy"])
                        self.assertTrue(candidate["review_required"])
                        self.assertTrue(candidate["promotion_eligible"])
                        self.assertEqual("candidate", candidate["record"]["status"])
                        payload = candidate["record"]["observations"][0]["payload"]
                        self.assertEqual([], payload["clean_run_ids"])
                        self.assertIsNone(payload["approval"])

    def test_three_clean_runs_and_structured_exact_approval_are_both_required(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            init_memory(memory_dir)
            runs: list[tuple[dict, Path, Path, dict]] = []
            for index in range(1, 4):
                run_id = f"checkout-run-00{index}"
                run = materialize_completed_run(
                    root / f"run-{index}",
                    run_id=run_id,
                    regression_console_evidence=True,
                )
                observations_dir = root / f"observations-{index}"
                observations_dir.mkdir()
                write_json(
                    observations_dir / "console.json",
                    console_observations_fixture(
                        plan=run["plan_value"],
                        case_id="checkout.regression.desktop",
                        attempt_id="regression-a:regression:01",
                        observed_at="2026-09-02T15:12:00Z",
                        evidence_ids=["ev-regression-console"],
                    ),
                )
                candidates_path = root / f"candidates-{index}.json"
                candidates = self._derive(
                    run, memory_dir, observations_dir, candidates_path
                )
                runs.append((run, observations_dir, candidates_path, candidates))

            for index, (run, observations_dir, candidates_path, candidates) in enumerate(
                runs, start=1
            ):
                candidate = next(
                    item
                    for item in candidates["candidates"]
                    if item["memory_kind"] == "known-console-noise"
                )
                approval_arguments = ("--approve", candidate["candidate_id"])
                self._promote(
                    run,
                    memory_dir,
                    observations_dir,
                    candidates_path,
                    root / f"promotion-{index}.json",
                    *approval_arguments,
                )
                catalog = json.loads(
                    (memory_dir / "checkout-staging" / "catalog.json").read_text(
                        encoding="utf-8"
                    )
                )
                record = next(
                    item
                    for item in catalog["records"]
                    if item["memory_id"] == candidate["memory_id"]
                )
                self.assertEqual("candidate", record["status"])
                self.assertEqual(
                    index,
                    len(record["aggregate_payload"]["clean_run_ids"]),
                )
                self.assertIsNone(record["aggregate_payload"]["approval"])

            run, observations_dir, candidates_path, candidates = runs[-1]
            candidate = next(
                item
                for item in candidates["candidates"]
                if item["memory_kind"] == "known-console-noise"
            )
            approval = {
                candidate["candidate_id"]: {
                    "owner": "qa-lead",
                    "rationale": "Confirmed in three completed clean regression runs.",
                    "valid_from": "2026-09-02T15:12:00Z",
                    "valid_until": "2026-10-03T15:12:00Z",
                    "occurrence_range": {"minimum": 0, "maximum": 2},
                    "context": {
                        "route_pattern": "/checkout",
                        "state_id": "submitting-payment",
                        "case_ids": ["checkout.regression.desktop"],
                        "action_ids": ["submit-order"],
                        "checkpoint_ids": ["order-submitted"],
                        "browser_profiles": ["chrome-desktop"],
                        "personas": ["buyer"],
                    },
                }
            }
            approval_path = write_json(root / "approval.json", approval)
            activated = self._promote(
                run,
                memory_dir,
                observations_dir,
                candidates_path,
                root / "promotion-activated.json",
                "--approval-file",
                str(approval_path),
            )
            self.assertIn(
                candidate["memory_id"],
                {item["memory_id"] for item in activated["activated"]},
            )
            catalog = json.loads(
                (memory_dir / "checkout-staging" / "catalog.json").read_text(
                    encoding="utf-8"
                )
            )
            record = next(
                item
                for item in catalog["records"]
                if item["memory_id"] == candidate["memory_id"]
            )
            self.assertEqual("active", record["status"])
            self.assertEqual(approval[candidate["candidate_id"]], record["aggregate_payload"]["approval"])

            query = make_query(
                root,
                memory_dir,
                intake=run["plan_value"]["contract"]["intake"],
                selector=[
                    "case_id=checkout.regression.desktop",
                    "route_pattern=/checkout",
                    "state_id=submitting-payment",
                    "action_id=submit-order",
                    "checkpoint_id=order-submitted",
                ],
                name="matching-console",
            )
            results = retrieve(query, memory_dir, root / "matching-console-results.json")
            match = next(
                item
                for item in results["matches"]
                if item["record"]["memory_id"] == candidate["memory_id"]
            )
            self.assertEqual("specialist", match["audience"])
            self.assertTrue(
                {"state_ids", "action_ids", "checkpoint_ids", "route_patterns"}
                <= set(match["matched_selectors"])
            )

            incompatible = make_query(
                root,
                memory_dir,
                intake=run["plan_value"]["contract"]["intake"],
                selector=[
                    "case_id=checkout.regression.desktop",
                    "browser_profile=firefox-desktop",
                ],
                name="incompatible-console",
            )
            incompatible_results = retrieve(
                incompatible, memory_dir, root / "incompatible-console-results.json"
            )
            self.assertEqual("incompatible", incompatible_results["status"])

            namespace_dir = memory_dir / "checkout-staging"
            object_path = (
                namespace_dir
                / "objects"
                / "sha256"
                / f"{record['aggregate_payload']['message_digest'].split(':', 1)[1]}.json"
            )
            record_dir = namespace_dir / "records" / record["memory_id"]
            self.assertFalse(object_path.exists())
            self.assertFalse(record_dir.exists())
            self.assertIn(record, catalog["records"])
            forget_path = root / "forget-console.json"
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
            self.assertFalse(record_dir.exists())
            self.assertFalse(object_path.exists())
            updated_catalog = qh.read_json(namespace_dir / "catalog.json")
            self.assertNotIn(record["memory_id"], {item["memory_id"] for item in updated_catalog["records"]})
            self.assertTrue((observations_dir / "console.json").is_file())

    def test_expired_console_approval_is_held_without_persisting_the_rule(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(
                root / "run", regression_console_evidence=True
            )
            memory_dir = root / "memory"
            init_memory(memory_dir)
            observations_dir = root / "observations"
            observations_dir.mkdir()
            write_json(
                observations_dir / "console.json",
                console_observations_fixture(
                    plan=run["plan_value"],
                    case_id="checkout.regression.desktop",
                    attempt_id="regression-a:regression:01",
                    observed_at="2026-09-02T15:12:00Z",
                    evidence_ids=["ev-regression-console"],
                ),
            )
            candidates_path = root / "candidates.json"
            candidates = self._derive(
                run, memory_dir, observations_dir, candidates_path
            )
            candidate = next(
                item
                for item in candidates["candidates"]
                if item["memory_kind"] == "known-console-noise"
            )
            approval = {
                candidate["candidate_id"]: {
                    "owner": "qa-lead",
                    "rationale": "Previously reviewed, but the approval has expired.",
                    "valid_from": "2026-08-01T00:00:00Z",
                    "valid_until": "2026-09-04T00:00:00Z",
                    "occurrence_range": {"minimum": 0, "maximum": 2},
                    "context": {
                        "route_pattern": "/checkout",
                        "state_id": "submitting-payment",
                        "case_ids": ["checkout.regression.desktop"],
                        "action_ids": ["submit-order"],
                        "checkpoint_ids": ["order-submitted"],
                        "browser_profiles": ["chrome-desktop"],
                        "personas": ["buyer"],
                    },
                }
            }
            approval_path = write_json(root / "expired-approval.json", approval)
            receipt = self._promote(
                run,
                memory_dir,
                observations_dir,
                candidates_path,
                root / "expired-approval-promotion.json",
                "--approval-file",
                str(approval_path),
            )
            outcome = next(
                item
                for item in receipt["held"]
                if item["candidate_id"] == candidate["candidate_id"]
            )
            self.assertIn("approval is already expired", outcome["reason"])
            catalog = json.loads(
                (memory_dir / "checkout-staging" / "catalog.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertNotIn(
                candidate["memory_id"],
                {item["memory_id"] for item in catalog["records"]},
            )


if __name__ == "__main__":
    unittest.main()
