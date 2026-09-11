#!/usr/bin/env python3
"""Deterministic, receipt-bound peer-wave learning tests."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory.configuration import (
    build_unconfigured_learning_session,
    enable_memory,
    validate_learning_session,
)
from qa_harness_lib.memory.doctor import diagnose_memory
from qa_harness_lib.memory.lifecycle import initialize_run_learning
from qa_harness_lib.orchestration.storage import initialize_run_layout

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import handoff_fixture


NAMESPACE = {
    "namespace_id": "checkout-staging",
    "application": "storefront",
    "environment_class": "staging",
    "tenant": None,
}


def learning_plan() -> dict:
    return qh.validate_plan(plan_fixture(mode="off"))


def learning_session(
    plan: dict,
    *,
    mode: str = "read-only",
    as_of: str = "2026-09-02T15:00:00Z",
) -> dict:
    session = qh.seal_artifact(
        {
            "schema_version": qh.MEMORY_SCHEMA_VERSION,
            "kind": "learning-session",
            "run_id": plan["run_id"],
            "as_of": as_of,
            "config_digest": qh.document_digest({"config": "test"}),
            "configured_mode": mode,
            "effective_mode": mode,
            "memory_dir": "/private/tmp/qa-learning-tests/.qa/memory",
            "namespace": NAMESPACE,
            "promotion_policy": "guarded-hybrid",
            "expiry_policy": "on-run-start",
            **({"reason": "effective-mode-off"} if mode == "off" else {}),
        }
    )
    return validate_learning_session(session, run_id=plan["run_id"])


def peer_authority(
    plan: dict, handoff: dict | None = None
) -> tuple[dict, dict[str, dict]]:
    source = handoff or handoff_fixture()
    receipt = qh.build_handoff_validation_receipt(plan, source)
    return source, {source["attempt_lineage_id"]: receipt}


class PeerLearningV2Tests(unittest.TestCase):
    def test_waves_and_peer_projection_are_deterministic_and_prose_free(self) -> None:
        plan = learning_plan()
        session = learning_session(plan)
        handoff = handoff_fixture()
        handoff, receipts = peer_authority(plan, handoff)

        first = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
        )
        second = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
        )

        self.assertEqual(first, second)
        self.assertEqual(
            {"functional-a": 0, "regression-a": 1, "ux-accessibility-a": 1},
            qh.knowledge_assignment_waves(plan),
        )
        finding_insight = next(
            item
            for item in first["insights"]
            if item["signal_kind"] == "validated-finding"
        )
        self.assertEqual(0, finding_insight["source_wave"])
        self.assertEqual(1, finding_insight["target_wave"])
        self.assertEqual(
            receipts[handoff["attempt_lineage_id"]]["content_digest"],
            finding_insight["validation_receipt_digest"],
        )
        self.assertNotIn(
            "unexplained-console",
            {item["signal_kind"] for item in first["insights"]},
        )
        serialized = qh.canonical_json(first)
        for prose in (
            handoff["findings"][0]["description"],
            handoff["findings"][0]["actual"],
            handoff["findings"][0]["expected"],
            handoff["cleanup"]["notes"],
        ):
            self.assertNotIn(prose, serialized)
        qh.validate_peer_insights(
            first,
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
        )

    def test_console_events_require_machine_classification_and_known_noise_is_not_forwarded(self) -> None:
        from scripts.tests.unit.test_console_learning_v2 import observations, selection

        plan = learning_plan()
        session = learning_session(plan, as_of="2026-09-02T15:10:00Z")
        handoff, receipts = peer_authority(plan)
        memory = selection(plan, as_of=session["as_of"])

        known_source = observations(plan)
        known_annotations = qh.build_console_annotations(
            plan,
            session,
            known_source,
            memory,
            as_of=session["as_of"],
            evaluated_at="2026-09-02T15:11:00Z",
        )
        known = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
            memory_selection=memory,
            console_authorities=[(known_source, known_annotations)],
        )
        self.assertNotIn(
            "unexplained-console",
            {item["signal_kind"] for item in known["insights"]},
        )

        unexplained_source = observations(
            plan, message="ResizeObserver loop limit exceeded."
        )
        unexplained_annotations = qh.build_console_annotations(
            plan,
            session,
            unexplained_source,
            memory,
            as_of=session["as_of"],
            evaluated_at="2026-09-02T15:11:00Z",
        )
        unexplained = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
            memory_selection=memory,
            console_authorities=[(unexplained_source, unexplained_annotations)],
        )
        console_insight = next(
            item
            for item in unexplained["insights"]
            if item["signal_kind"] == "unexplained-console"
        )
        self.assertEqual(["ev-a-console"], console_insight["evidence_ids"])
        qh.validate_peer_insights(
            unexplained,
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            memory_selection=memory,
            console_authorities=[(unexplained_source, unexplained_annotations)],
        )

    def test_memory_off_console_classification_reaches_dependent_wave(self) -> None:
        from scripts.tests.unit.test_console_learning_v2 import observations

        plan = learning_plan()
        session = learning_session(
            plan, mode="off", as_of="2026-09-02T15:10:00Z"
        )
        handoff, receipts = peer_authority(plan)
        source = observations(
            plan, message="ResizeObserver loop limit exceeded."
        )
        annotations = qh.build_console_annotations(
            plan,
            session,
            source,
            None,
            as_of=session["as_of"],
            evaluated_at="2026-09-02T15:11:00Z",
        )

        peer = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
            memory_selection=None,
            console_authorities=[(source, annotations)],
        )

        insight = next(
            item
            for item in peer["insights"]
            if item["signal_kind"] == "unexplained-console"
        )
        self.assertEqual(["ev-a-console"], insight["evidence_ids"])
        self.assertEqual(
            [
                {
                    "source_observations_digest": source["content_digest"],
                    "annotations_digest": annotations["content_digest"],
                }
            ],
            peer["classification_authority"]["console"],
        )
        qh.validate_peer_insights(
            peer,
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            memory_selection=None,
            console_authorities=[(source, annotations)],
        )

    def test_memory_doctor_allows_same_run_peer_artifacts_but_forbids_cross_run_state(self) -> None:
        from scripts.tests.unit.test_console_learning_v2 import observations
        from scripts.tests.unit.test_memory_cli import run_cli

        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            subprocess.run(
                ["git", "init", "--quiet", str(workspace)],
                check=True,
                capture_output=True,
                text=True,
            )
            (workspace / ".gitignore").write_text(".qa/\n", encoding="utf-8")
            enable_memory(
                workspace,
                mode="off",
                namespace_id=NAMESPACE["namespace_id"],
                application=NAMESPACE["application"],
                environment_class=NAMESPACE["environment_class"],
                tenant=NAMESPACE["tenant"],
            )
            plan = learning_plan()
            run_dir = initialize_run_layout(workspace, plan["run_id"])["run_dir"]
            session, _ = initialize_run_learning(
                workspace,
                run_dir,
                plan["run_id"],
                as_of="2026-09-02T15:00:00Z",
            )
            source = observations(
                plan, message="ResizeObserver loop limit exceeded."
            )
            plan_path = run_dir / "plan.json"
            source_path = run_dir / "observations" / "console" / "functional-a.json"
            qh.atomic_write_json(plan_path, plan)
            qh.atomic_write_json(source_path, source)
            code, output, errors = run_cli(
                "learning-console-annotations",
                "--run-dir", str(run_dir),
                "--plan", str(plan_path),
                "--observations", str(source_path),
                "--evaluated-at", "2026-09-02T15:11:00Z",
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            annotation = json.loads(
                Path(output[-1]["output"]).read_text(encoding="utf-8")
            )
            handoff, receipts = peer_authority(plan)
            peer = qh.build_peer_insights(
                plan,
                session,
                "regression-a",
                [("functional.json", handoff)],
                receipts,
                evaluated_at="2026-09-02T15:11:00Z",
                memory_selection=None,
                console_authorities=[(source, annotation)],
            )
            qh.atomic_write_json(
                run_dir / "learning" / "peer-insights" / "regression-a.json",
                peer,
            )

            healthy = diagnose_memory(workspace, run_id=plan["run_id"])
            self.assertTrue(healthy["ok"])
            lifecycle = next(
                row for row in healthy["checks"] if row["check_id"] == "lifecycle"
            )
            self.assertEqual("disabled", lifecycle["status"])

            for relative in (
                "plan-query.json",
                "feedback.json",
                "candidates.json",
                "promotion.json",
            ):
                with self.subTest(relative=relative):
                    forbidden = run_dir / "learning" / relative
                    qh.atomic_write_json(
                        forbidden,
                        qh.seal_artifact(
                            {
                                "schema_version": qh.MEMORY_SCHEMA_VERSION,
                                "kind": "forbidden-cross-run-state",
                                "run_id": plan["run_id"],
                            }
                        ),
                    )
                    diagnosis = diagnose_memory(workspace, run_id=plan["run_id"])
                    lifecycle = next(
                        row
                        for row in diagnosis["checks"]
                        if row["check_id"] == "lifecycle"
                    )
                    self.assertEqual("fail", lifecycle["status"])
                    self.assertEqual(
                        "LEARNING_DISABLED_CROSS_RUN_ARTIFACT_PRESENT",
                        lifecycle["code"],
                    )
                    forbidden.unlink()

    def test_network_events_require_terminal_unresolved_triage(self) -> None:
        from scripts.tests.unit.test_observations_action_handoff import (
            decision,
            occurrence,
        )

        plan = learning_plan()
        session = learning_session(plan)
        handoff, receipts = peer_authority(plan)
        observed = occurrence("a-network")
        observed["observed_at"] = "2026-09-02T15:10:00Z"
        observed["symptom_fingerprint"] = qh.network_symptom_fingerprint(observed)
        observations = qh.build_observation_log(plan["run_id"], [observed])
        unresolved_triage = qh.reconcile_observations(
            observations, [decision("a-network")]
        )
        unresolved = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
            runtime_observations=observations,
            observation_triage=unresolved_triage,
        )
        network = next(
            item
            for item in unresolved["insights"]
            if item["signal_kind"] == "unexplained-network"
        )
        self.assertEqual(["ev-a-network"], network["evidence_ids"])

        explained_decision = decision("a-network", "expected-not-defect")
        explained_triage = qh.reconcile_observations(
            observations, [explained_decision]
        )
        explained = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
            runtime_observations=observations,
            observation_triage=explained_triage,
        )
        self.assertNotIn(
            "unexplained-network",
            {item["signal_kind"] for item in explained["insights"]},
        )

        with self.assertRaisesRegex(qh.HarnessError, "observations and terminal triage"):
            qh.build_peer_insights(
                plan,
                session,
                "regression-a",
                [("functional.json", handoff)],
                receipts,
                evaluated_at="2026-09-02T15:11:00Z",
                runtime_observations=observations,
            )

    def test_started_stale_tampered_and_off_authority_fail_closed(self) -> None:
        plan = learning_plan()
        session = learning_session(plan)
        handoff, receipts = peer_authority(plan)
        arguments = (
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
        )
        with self.assertRaisesRegex(qh.HarnessError, "started assignment"):
            qh.build_peer_insights(
                *arguments,
                evaluated_at="2026-09-02T15:11:00Z",
                started_assignment_ids=["regression-a"],
            )

        changed = copy.deepcopy(handoff)
        changed["cleanup"]["notes"] = "Changed after receipt validation."
        with self.assertRaisesRegex(qh.HarnessError, "handoff_digest"):
            qh.build_peer_insights(
                plan,
                session,
                "regression-a",
                [("functional.json", changed)],
                receipts,
                evaluated_at="2026-09-02T15:11:00Z",
            )

        artifact = qh.build_peer_insights(
            *arguments, evaluated_at="2026-09-02T15:11:00Z"
        )
        artifact["insights"][0]["source_event_digest"] = "sha256:" + "f" * 64
        artifact = qh.seal_artifact(artifact)
        with self.assertRaisesRegex(qh.HarnessError, "deterministic authority"):
            qh.validate_peer_insights(
                artifact,
                plan,
                session,
                "regression-a",
                [("functional.json", handoff)],
                receipts,
            )

        off_peer = qh.build_peer_insights(
            plan,
            learning_session(plan, mode="off"),
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
        )
        self.assertEqual(NAMESPACE, off_peer["namespace"])

        unconfigured = build_unconfigured_learning_session(
            plan["run_id"], as_of="2026-09-02T15:00:00Z"
        )
        unconfigured_peer = qh.build_peer_insights(
            plan,
            unconfigured,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
        )
        self.assertIsNone(unconfigured_peer["namespace"])

        with self.assertRaisesRegex(qh.HarnessError, "predates"):
            qh.build_peer_insights(
                plan,
                learning_session(plan, as_of="2026-09-02T15:10:01Z"),
                "regression-a",
                [("functional.json", handoff)],
                receipts,
                evaluated_at="2026-09-02T15:11:00Z",
            )

    def test_clean_predecessor_emits_sealed_zero_insight_proof(self) -> None:
        plan = learning_plan()
        session = learning_session(plan, mode="off")
        handoff = handoff_fixture()
        handoff["executions"][0]["status"] = "pass"
        handoff["executions"][0]["checkpoint_results"][-1]["status"] = "pass"
        last_action = handoff["executions"][0]["checkpoint_results"][-1]["action_results"][-1]
        last_action["expectation_outcome"] = "matched"
        last_action["observed"]["value"] = True
        handoff["findings"] = []
        handoff, receipts = peer_authority(plan, handoff)

        artifact = qh.build_peer_insights(
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
            evaluated_at="2026-09-02T15:11:00Z",
        )

        self.assertEqual([], artifact["insights"])
        self.assertEqual(["functional-a"], artifact["source_assignment_ids"])
        self.assertEqual(
            ["functional-a"],
            [row["source_assignment_id"] for row in artifact["predecessor_authority"]],
        )
        qh.validate_peer_insights(
            artifact,
            plan,
            session,
            "regression-a",
            [("functional.json", handoff)],
            receipts,
        )

        with self.assertRaisesRegex(qh.HarnessError, "explicitly depend"):
            qh.build_peer_insights(
                plan,
                session,
                "functional-a",
                [("functional.json", handoff)],
                receipts,
                evaluated_at="2026-09-02T15:11:00Z",
            )

        fabricated = copy.deepcopy(plan)
        next(
            item
            for item in fabricated["agent_assignments"]
            if item["agent_id"] == "functional-a"
        )["knowledge_depends_on_assignment_ids"] = ["regression-a"]
        with self.assertRaisesRegex(qh.HarnessError, "risk-and-scope projection"):
            qh.validate_plan(fabricated)

    def test_cross_scope_sources_are_rejected(self) -> None:
        plan = learning_plan()
        plan["contract"]["scope"].append(
            {
                "scope_id": "account",
                "kind": "module",
                "critical": False,
                "includes": ["profile"],
                "excludes": [],
            }
        )
        regression_case = next(
            item
            for item in plan["coverage"]
            if item["case_id"] == "checkout.regression.desktop"
        )
        regression_case["scope_id"] = "account"
        plan = qh.project_knowledge_dependencies(plan)
        plan = qh.validate_plan(plan)
        handoff, receipts = peer_authority(plan)
        with self.assertRaisesRegex(qh.HarnessError, "explicitly depend"):
            qh.build_peer_insights(
                plan,
                learning_session(plan),
                "regression-a",
                [("functional.json", handoff)],
                receipts,
                evaluated_at="2026-09-02T15:11:00Z",
            )

    def test_handoff_receipt_binds_optional_peer_delivery_digest(self) -> None:
        plan = learning_plan()
        handoff = handoff_fixture()
        peer_digest = qh.document_digest({"peer": "regression-a"})
        handoff["peer_insights_digest"] = peer_digest
        receipt = qh.build_handoff_validation_receipt(plan, handoff)

        self.assertEqual(peer_digest, receipt["peer_insights_digest"])
        qh.validate_handoff_validation_receipt(receipt, plan, handoff)

        receipt["peer_insights_digest"] = "sha256:" + "f" * 64
        receipt = qh.seal_artifact(receipt)
        with self.assertRaisesRegex(qh.HarnessError, "peer_insights_digest"):
            qh.validate_handoff_validation_receipt(receipt, plan, handoff)

    def test_secret_like_and_oversized_sources_are_rejected(self) -> None:
        plan = learning_plan()
        secret = handoff_fixture()
        secret["executions"][0]["evidence"][1]["summary"] = (
            "Authorization: abcdefghijklmnop"
        )
        with self.assertRaisesRegex(qh.HarnessError, "secret-like"):
            qh.build_handoff_validation_receipt(plan, secret)

        oversized = handoff_fixture()
        oversized_source, oversized_receipts = peer_authority(plan, oversized)
        with patch(
            "qa_harness_lib.memory.peer.SPECIALIST_PACKET_MAX_BYTES", 128
        ):
            with self.assertRaisesRegex(qh.HarnessError, "byte cap"):
                qh.build_peer_insights(
                    plan,
                    learning_session(plan),
                    "regression-a",
                    [("functional.json", oversized_source)],
                    oversized_receipts,
                    evaluated_at="2026-09-02T15:11:00Z",
                )

    def test_agent_authored_learning_signals_are_not_a_handoff_field(self) -> None:
        plan = learning_plan()
        handoff = handoff_fixture()
        handoff["learning_signals"] = [
            {
                "signal_id": "agent-asserted-risk",
                "kind": "contradiction",
                "case_id": "checkout.rapid-submit.desktop",
                "evidence_ids": ["ev-a-console"],
            }
        ]
        with self.assertRaisesRegex(qh.HarnessError, "unknown field"):
            qh.build_handoff_validation_receipt(plan, handoff)


if __name__ == "__main__":
    unittest.main()
