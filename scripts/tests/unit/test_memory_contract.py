#!/usr/bin/env python3
"""Strict artifact and safety contract tests for durable QA memory."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory import artifacts as memory_artifacts

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_cli import run_cli, write_json


MEMORY_KINDS = (
    "memory-query",
    "memory-results",
    "memory-selection",
    "memory-candidates",
    "memory-promotion",
    "memory-catalog",
)
AS_OF = "2026-09-05T12:00:00Z"


class MemoryArtifactContractTests(unittest.TestCase):
    def tearDown(self) -> None:
        memory_artifacts._VALIDATED_ARTIFACT_KEYS.clear()

    def test_identical_sealed_artifact_validation_is_reused_within_one_process(self) -> None:
        artifact = qh.build_memory_template("memory-results", "memory-cache-run")
        memory_artifacts._VALIDATED_ARTIFACT_KEYS.clear()
        with mock.patch.object(
            memory_artifacts,
            "_validate_results",
            wraps=memory_artifacts._validate_results,
        ) as validate_results:
            for _ in range(3):
                qh.validate_memory_artifact(copy.deepcopy(artifact), "memory-results")
        self.assertEqual(1, validate_results.call_count)

    def test_cached_validation_still_rejects_tampered_sealed_bytes(self) -> None:
        artifact = qh.build_memory_template("memory-results", "memory-cache-tamper")
        qh.validate_memory_artifact(copy.deepcopy(artifact), "memory-results")
        tampered = copy.deepcopy(artifact)
        tampered["status"] = "matched"
        with self.assertRaises(qh.HarnessError):
            qh.validate_memory_artifact(tampered, "memory-results")

    def test_cached_validation_is_bound_to_the_exact_context(self) -> None:
        artifact = qh.build_memory_template("memory-query", "memory-cache-context")
        qh.validate_memory_artifact(
            copy.deepcopy(artifact),
            "memory-query",
            namespace=artifact["namespace"],
        )
        changed_namespace = copy.deepcopy(artifact["namespace"])
        changed_namespace["application"] = "A different application."
        with self.assertRaises(qh.HarnessError):
            qh.validate_memory_artifact(
                copy.deepcopy(artifact),
                "memory-query",
                namespace=changed_namespace,
            )

    def test_mutating_memory_engines_are_not_root_public_api(self) -> None:
        self.assertFalse(hasattr(qh, "MemoryStore"))
        self.assertFalse(hasattr(qh, "derive_memory_candidates"))
        self.assertFalse(hasattr(qh, "forget_memory"))
        self.assertFalse(hasattr(qh, "init_memory_store"))
        self.assertFalse(hasattr(qh, "promote_memory"))
        self.assertFalse(hasattr(qh, "prune_memory"))

    def test_memory_init_is_idempotent_but_never_redefines_a_namespace(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            arguments = (
                "memory-init",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--application",
                "storefront",
                "--environment-class",
                "staging",
            )
            code, first, error = run_cli(*arguments)
            self.assertEqual(qh.EXIT_OK, code, error)
            catalog_path = memory_dir / "checkout-staging" / "catalog.json"
            original_bytes = catalog_path.read_bytes()
            code, second, error = run_cli(*arguments)
            self.assertEqual(qh.EXIT_OK, code, error)
            self.assertEqual(first[-1]["catalog_digest"], second[-1]["catalog_digest"])
            self.assertEqual(original_bytes, catalog_path.read_bytes())

            code, _, error = run_cli(
                "memory-init",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--application",
                "different-app",
                "--environment-class",
                "staging",
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("namespace", error[-1]["error"]["message"].lower())
            self.assertEqual(original_bytes, catalog_path.read_bytes())

            code, _, error = run_cli(
                "memory-init",
                "--memory-dir",
                "relative-memory",
                "--namespace-id",
                "checkout-staging",
                "--application",
                "storefront",
                "--environment-class",
                "staging",
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual("MEMORY_DIR_INVALID", error[-1]["error"]["code"])

    def test_internal_memory_builders_emit_valid_v2_artifacts(self) -> None:
        for kind in (*MEMORY_KINDS, "console-observations"):
            with self.subTest(kind=kind):
                artifact = qh.build_memory_template(kind, "memory-contract-run")
                self.assertEqual(qh.MEMORY_SCHEMA_VERSION, artifact["schema_version"])
                self.assertEqual(kind, artifact["kind"])
                self.assertTrue(artifact["content_digest"].startswith("sha256:"))
                self.assertEqual(
                    artifact,
                    qh.validate_memory_artifact(artifact, kind),
                )

    def test_query_schema_fails_closed_for_unknown_fields_tampering_and_v1(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            original = qh.build_memory_template("memory-query", "memory-contract-run")
            variants: list[tuple[str, dict, str]] = []

            unknown = copy.deepcopy(original)
            unknown["surprise"] = True
            variants.append(("unknown", qh.seal_artifact(unknown), "unknown field"))

            tampered = copy.deepcopy(original)
            tampered["limits"]["total"] -= 1
            variants.append(("tampered", tampered, "content digest"))

            for version in ("browser-qa-memory/v1", "browser-qa-memory/v2"):
                legacy = copy.deepcopy(original)
                legacy["schema_version"] = version
                variants.append((f"legacy-{version[-2:]}", qh.seal_artifact(legacy), "version"))

            for name, artifact, message in variants:
                with self.subTest(name=name):
                    path = write_json(root / f"{name}.json", artifact)
                    code, _, error = run_cli(
                        "validate",
                        "--kind",
                        "memory-query",
                        "--input",
                        str(path),
                    )
                    self.assertEqual(qh.EXIT_VALIDATION, code)
                    self.assertIn(message, error[-1]["error"]["message"])

    def test_memory_query_seals_intake_scope_selectors_and_all_three_caps(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            intake = plan_fixture(mode="draft")["contract"]["intake"]
            intake_path = write_json(root / "intake.json", intake)
            memory_dir = root / "memory"
            code, _, error = run_cli(
                "memory-init",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--application",
                "storefront",
                "--environment-class",
                "staging",
                "--tenant",
                "shop-staging",
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            query_path = root / "query.json"
            code, _, error = run_cli(
                "memory-query",
                "--intake",
                str(intake_path),
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--as-of",
                AS_OF,
                "--selector",
                "scope_id=checkout",
                "--selector",
                "term=Payment Error",
                "--selector",
                "term=payment   error",
                "--out",
                str(query_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            query = json.loads(query_path.read_text(encoding="utf-8"))
            self.assertEqual(qh.document_digest(intake), query["intake_digest"])
            self.assertEqual("checkout-staging", query["namespace"]["namespace_id"])
            self.assertEqual("storefront", query["namespace"]["application"])
            self.assertEqual("shop-staging", query["namespace"]["tenant"])
            self.assertEqual(AS_OF, query["as_of"])
            self.assertEqual(["checkout"], query["selectors"]["scope_ids"])
            self.assertEqual(["payment error"], query["selectors"]["terms"])
            self.assertEqual(
                {"per_kind": 10, "total": 40, "max_bytes": 65536},
                query["limits"],
            )

            for name, selector in (
                ("canonical-kind", "memory_kinds=workflow"),
                ("singular-kind", "memory_kind=workflow"),
            ):
                with self.subTest(name=name):
                    kind_query_path = root / f"{name}.json"
                    code, _, error = run_cli(
                        "memory-query",
                        "--intake",
                        str(intake_path),
                        "--memory-dir",
                        str(memory_dir),
                        "--namespace-id",
                        "checkout-staging",
                        "--as-of",
                        AS_OF,
                        "--selector",
                        selector,
                        "--out",
                        str(kind_query_path),
                    )
                    self.assertEqual(qh.EXIT_OK, code, error)
                    self.assertEqual(
                        ["workflow"],
                        json.loads(kind_query_path.read_text(encoding="utf-8"))[
                            "selectors"
                        ]["memory_kinds"],
                    )

            for name, flag, value in (
                ("per-kind", "--per-kind-limit", "11"),
                ("total", "--total-limit", "41"),
                ("bytes", "--max-bytes", "65537"),
            ):
                with self.subTest(name=name):
                    over_cap_path = root / f"over-cap-{name}.json"
                    code, _, error = run_cli(
                        "memory-query",
                        "--intake",
                        str(intake_path),
                        "--memory-dir",
                        str(memory_dir),
                        "--namespace-id",
                        "checkout-staging",
                        "--as-of",
                        AS_OF,
                        flag,
                        value,
                        "--out",
                        str(over_cap_path),
                    )
                    self.assertEqual(qh.EXIT_VALIDATION, code)
                    self.assertIn(
                        "must not exceed",
                        error[-1]["error"]["message"].lower(),
                    )
                    self.assertFalse(over_cap_path.exists())

            undersized_path = root / "undersized-query.json"
            code, _, error = run_cli(
                "memory-query",
                "--intake",
                str(intake_path),
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--as-of",
                AS_OF,
                "--max-bytes",
                "2047",
                "--out",
                str(undersized_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("at least 2048", error[-1]["error"]["message"])
            self.assertFalse(undersized_path.exists())

            invalid_path = root / "invalid-query.json"
            code, _, error = run_cli(
                "memory-query",
                "--intake",
                str(intake_path),
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--as-of",
                AS_OF,
                "--selector",
                "unsupported=value",
                "--out",
                str(invalid_path),
            )
            self.assertEqual(qh.EXIT_USAGE, code)
            self.assertEqual("USAGE_ERROR", error[-1]["error"]["code"])
            self.assertFalse(invalid_path.exists())

    def test_secret_and_forbidden_artifact_data_are_rejected_even_when_resealed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            base = qh.build_memory_template("memory-query", "memory-contract-run")
            cases = {
                "secret": (
                    "Authorization: Bearer abcdefghijklmnopqrstuvwxyz",
                    "secret",
                ),
                "ssn": ("Synthetic customer 123-45-6789", "personal identity"),
                "email": ("synthetic.user@example.test", "email"),
                "phone": ("Synthetic customer (212) 555-0199", "personal identity"),
                "payment-card": ("Test card 4111 1111 1111 1111", "payment-card"),
                "absolute-path": ("/tmp/private-artifact.json", "absolute"),
                "opt-artifact-path": ("/opt/qa/artifacts/run.json", "absolute"),
                "embedded-artifact-path": (
                    "Artifact was written to /opt/qa/artifacts/run.json",
                    "absolute",
                ),
                "service-artifact-path": ("/srv/qa/run.json", "absolute"),
                "root-artifact-path": ("/root/.cache/qa/run.json", "absolute"),
                "volume-artifact-path": ("/Volumes/QA/run.json", "absolute"),
                "unc-artifact-path": (r"\\qa-server\shared\run.json", "absolute"),
                "screenshot": ("artifacts/baseline.png", "media"),
                "har": ("artifacts/session.har", "media"),
                "video": ("artifacts/session.mp4", "media"),
                "credential-url": (
                    "https://qa-user:qa-password@localhost",
                    "credentials",
                ),
            }
            for name, (application, expected_message) in cases.items():
                with self.subTest(name=name):
                    artifact = copy.deepcopy(base)
                    artifact["namespace"]["application"] = application
                    artifact = qh.seal_artifact(artifact)
                    path = write_json(root / f"{name}.json", artifact)
                    code, _, error = run_cli(
                        "validate",
                        "--kind",
                        "memory-query",
                        "--input",
                        str(path),
                    )
                    self.assertEqual(qh.EXIT_VALIDATION, code)
                    self.assertIn(
                        expected_message,
                        error[-1]["error"]["message"].lower(),
                    )

    def test_namespace_labels_have_a_bounded_utf8_size(self) -> None:
        namespace = {
            "namespace_id": "checkout-staging",
            "application": "a" * 161,
            "environment_class": "staging",
            "tenant": None,
        }
        with self.assertRaises(qh.HarnessError) as raised:
            qh.validate_memory_namespace(namespace)
        self.assertEqual(qh.EXIT_VALIDATION, raised.exception.exit_code)
        self.assertIn("160 UTF-8 bytes", raised.exception.message)

    def test_forbidden_browser_payload_and_media_fields_are_rejected_recursively(self) -> None:
        cases = {
            "storage_state_path": "/tmp/browser-state.json",
            "artifact_path": "/tmp/current-run-artifact.json",
            "request_body": {"raw": "payload"},
            "response_body": {"raw": "payload"},
            "raw_payload": "opaque browser payload",
            "har_path": "artifacts/network.har",
            "video_digest": "sha256:" + "1" * 64,
            "screenshot_digest": "sha256:" + "2" * 64,
            "pixel_diff": {"changed": 12},
        }
        for field, value in cases.items():
            with self.subTest(field=field):
                with self.assertRaises(qh.HarnessError) as raised:
                    qh.reject_forbidden_memory_data({"safe": {field: value}})
                self.assertEqual(qh.EXIT_VALIDATION, raised.exception.exit_code)
                self.assertTrue(
                    any(
                        token in raised.exception.message.lower()
                        for token in ("forbidden", "visual", "media")
                    ),
                    raised.exception.message,
                )


if __name__ == "__main__":
    unittest.main()
