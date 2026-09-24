#!/usr/bin/env python3
"""Deterministic orchestration gates for plan-owned peer-learning waves."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.cli.learning_commands import validate_handoff_peer_delivery
from qa_harness_lib.orchestration.contract import validate_orchestration_state
from qa_harness_lib.orchestration.workflow import (
    advance_browser_claim,
    build_initial_orchestration_state,
    complete_browser_call,
    start_browser_call,
)
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_result_fixtures import handoff_fixture
from scripts.tests.unit.harness_browser_fixtures import (
    LEASE_EVALUATED_AT,
    attest_fixture_browser_binding,
    bootstrap_decision,
    bootstrap_observation,
    browser_binding_attestation,
    renew_attachment_lease,
    revoke_fixture_browser_binding,
)
from scripts.tests.unit.harness_execution_fixtures import reserve_ready_assignment
from scripts.tests.unit.test_memory_cli import enable_learning_workspace, run_cli


TARGET_ID = "regression-a"
SOURCE_ID = "functional-a"


def learning_plan() -> dict:
    plan = plan_fixture(mode="off")
    plan["contract"]["scope"].append(
        {
            "scope_id": "account",
            "kind": "module",
            "critical": False,
            "includes": ["profile"],
            "excludes": [],
        }
    )
    next(
        item
        for item in plan["coverage"]
        if item["case_id"] == "checkout.ux.desktop"
    )["scope_id"] = "account"
    refresh_plan_intake(plan)
    return qh.validate_plan(plan)


def setup_for(plan: dict) -> dict:
    return {
        "lead_agent_id": "lead",
        "lead": qh.build_agent_identity("lead", "lead"),
        "browser_resources": [
            {
                "resource_id": f"browser-{assignment['agent_id']}",
                "browser_id": "chrome",
                "tab_id": f"tab-{assignment['agent_id']}",
                "tab_id_source": "provider-tab-id",
                "browser_identity": {
                    "browser_family": "chrome",
                    "profile_name": "QA",
                    "extension_instance_id": f"extension-{assignment['agent_id']}",
                },
                "session_aliases": [
                    {
                        "agent_id": assignment["agent_id"],
                        "session_browser_id": assignment["agent_id"],
                    },
                    {
                        "agent_id": "lead",
                        "session_browser_id": f"lead-{assignment['agent_id']}",
                    },
                ],
                "authentication_state_id": f"auth-{assignment['agent_id']}",
                "allowed_origins": ["https://staging.example.test"],
                "capture_capability": "available",
            }
            for assignment in plan["agent_assignments"]
        ],
        "assignments": [
            {
                "assignment_id": assignment["agent_id"],
                "title": assignment["title"],
                "roster_slot": assignment["roster_slot"],
                "task_label": assignment["task_label"],
                "role": assignment["roles"][0],
                "browser_resource_id": f"browser-{assignment['agent_id']}",
                "authentication_state_id": f"auth-{assignment['agent_id']}",
                "mutation_keys": [f"record-{assignment['agent_id']}"],
                "namespace_keys": [f"namespace-{assignment['agent_id']}"],
                "depends_on_assignment_ids": [],
                "execution_wave": 0,
            }
            for assignment in plan["agent_assignments"]
        ],
    }


def initial_state(plan: dict) -> dict:
    packet_set = qh.build_agent_packets(plan)
    packets = packet_set["packets"]
    setup = setup_for(plan)
    return build_initial_orchestration_state(
        plan,
        setup,
        {packet["assignment_id"]: packet for packet in packets},
        bootstrap_decision(plan, setup),
    )


def finish_source(state: dict, plan: dict, handoff: dict | None = None) -> dict:
    state = reserve_ready_assignment(state, SOURCE_ID)
    state = attest_fixture_browser_binding(state, SOURCE_ID)
    for event_type in ("claim-requested", "claim-granted", "claim-accepted"):
        state = advance_browser_claim(
            state,
            event_type=event_type,
            assignment_id=SOURCE_ID,
            claim_id="claim-functional",
        )
    packet = next(
        item
        for item in qh.build_agent_packets(plan)["packets"]
        if item["assignment_id"] == SOURCE_ID
    )
    state = renew_attachment_lease(state, SOURCE_ID)
    for action in packet["execution_queue"]["actions"]:
        state = start_browser_call(
            state, plan, packet, action["action_id"],
            evaluated_at=LEASE_EVALUATED_AT,
        )
        checkpoint = next(
            (
                result
                for execution in (handoff or {}).get("executions", [])
                if execution["case_id"] == action["case_id"]
                for result in execution["checkpoint_results"]
                if result["checkpoint_id"] == action["checkpoint_id"]
            ),
            None,
        )
        observed = action["expected"]
        if checkpoint is not None:
            checkpoint["evidence_ids"] = sorted(checkpoint["evidence_ids"])
            if checkpoint["status"] == "fail":
                expected_value = action["expected"]["value"]
                observed = {
                    "predicate": action["expected"]["predicate"],
                    "value": (
                        not expected_value
                        if isinstance(expected_value, bool)
                        else expected_value + 1
                        if isinstance(expected_value, int)
                        else f"{expected_value}-mismatch"
                    ),
                }
        result = {
            "call_id": state["browser_calls"][-1]["before"]["call_id"],
            "executor_agent_id": state["browser_calls"][-1]["before"][
                "executor_agent_id"
            ],
            "executor_role": state["browser_calls"][-1]["before"]["executor_role"],
            "executor": state["browser_calls"][-1]["before"]["executor"],
            "status": "completed",
            "mutation_outcome": "applied" if action["mutation_intent"] else "not-applicable",
            "observed": observed,
            "evidence_ids": (
                []
                if action["checkpoint_id"] == "accessibility-readiness"
                else checkpoint["evidence_ids"] if checkpoint is not None
                else [f"ev-{action['action_id']}"]
            ),
        }
        if action["action"] == "accessibility-readiness":
            result["accessibility"] = {
                "browser_id": "chrome",
                "tab_id": f"tab-{SOURCE_ID}",
                "session_browser_id": SOURCE_ID,
                "origin": "https://staging.example.test",
                "surface_kind": "document",
                "readable": True,
                "attributable": True,
                "control_plane_only": True,
                "summary": "readable",
            }
        state = complete_browser_call(state, result)
    state = advance_browser_claim(
        state,
        plan=plan,
        event_type="release-requested",
        assignment_id=SOURCE_ID,
        claim_id="claim-functional",
    )
    state = revoke_fixture_browser_binding(state, SOURCE_ID)
    state = advance_browser_claim(
        state,
        plan=plan,
        event_type="release-confirmed",
        assignment_id=SOURCE_ID,
        claim_id="claim-functional",
    )
    if handoff is not None:
        attempt_lineage_id = next(
            item["attempt_lineage_id"]
            for item in state["attempt_lineages"]
            if item["assignment_id"] == SOURCE_ID
        )
        proof = qh.derive_handoff_execution_proof(
            state,
            plan,
            attempt_lineage_id=attempt_lineage_id,
            assignment_id=SOURCE_ID,
            source_agent_id=handoff["source"]["agent_id"],
        )
        for execution in handoff["executions"]:
            for checkpoint in execution["checkpoint_results"]:
                checkpoint["action_results"] = [
                    copy.deepcopy(row)
                    for row in proof["action_results"]
                    if row["case_id"] == execution["case_id"]
                    and row["checkpoint_id"] == checkpoint["checkpoint_id"]
                ]
    return state


def peer_artifact(plan: dict, state: dict) -> dict:
    digest_value = "sha256:" + "1" * 64
    return qh.seal_artifact(
        {
            "schema_version": qh.MEMORY_SCHEMA_VERSION,
            "kind": "peer-insights",
            "run_id": plan["run_id"],
            "namespace": {
                "namespace_id": "checkout-staging",
                "application": "storefront",
                "environment_class": "staging",
                "tenant": None,
            },
            "session_digest": "sha256:" + "2" * 64,
            "plan_digest": state["plan_digest"],
            "target_assignment_id": TARGET_ID,
            "target_case_ids": ["checkout.regression.desktop"],
            "target_wave": 1,
            "source_assignment_ids": [SOURCE_ID],
            "predecessor_authority": [
                {
                    "source_assignment_id": SOURCE_ID,
                    "source_wave": 0,
                    "attempt_lineage_id": "lineage-functional",
                    "source_packet_digest": digest_value,
                    "source_handoff_digest": digest_value,
                    "validation_receipt_digest": digest_value,
                    "observed_at": "2026-09-10T14:00:00Z",
                }
            ],
            "classification_authority": {
                "console": [],
                "runtime_observations_digest": None,
                "observation_triage_digest": None,
            },
            "as_of": "2026-09-10T14:00:00Z",
            "evaluated_at": "2026-09-10T14:01:00Z",
            "authority": "advisory-only",
            "satisfies_current_run_evidence": False,
            "insights": [
                {
                    "insight_id": "insight-functional-regression",
                    "signal_kind": "validated-finding",
                    "source_event_id": "finding-functional",
                    "source_assignment_id": SOURCE_ID,
                    "source_wave": 0,
                    "target_assignment_id": TARGET_ID,
                    "target_wave": 1,
                    "source_case_ids": ["checkout.rapid-submit.desktop"],
                    "target_case_ids": ["checkout.regression.desktop"],
                    "scope_ids": ["checkout"],
                    "action_ids": ["submit-order"],
                    "checkpoint_ids": ["order-submitted"],
                    "evidence_ids": ["evidence-functional"],
                    "source_attempt_ids": ["attempt-functional"],
                    "finding_key": None,
                    "source_packet_digest": digest_value,
                    "source_handoff_digest": digest_value,
                    "validation_receipt_digest": digest_value,
                    "source_event_digest": digest_value,
                }
            ],
        }
    )


def learning_session(plan: dict, memory_dir: Path) -> dict:
    return qh.seal_artifact(
        {
            "schema_version": qh.MEMORY_SCHEMA_VERSION,
            "kind": "learning-session",
            "run_id": plan["run_id"],
            "as_of": "2026-09-01T00:00:00Z",
            "config_digest": "sha256:" + "3" * 64,
            "configured_mode": "read-only",
            "effective_mode": "read-only",
            "memory_dir": str(memory_dir.resolve()),
            "namespace": {
                "namespace_id": "checkout-staging",
                "application": "storefront",
                "environment_class": "staging",
                "tenant": None,
            },
            "promotion_policy": "guarded-hybrid",
            "expiry_policy": "on-run-start",
        }
    )


def materialize_cli_peer_run(workspace: Path) -> tuple[Path, dict, Path, Path]:
    plan = learning_plan()
    enable_learning_workspace(workspace, mode="read-only")
    plan_path = workspace / "source-plan.json"
    qh.atomic_write_json(plan_path, plan)
    init_code, _, init_errors = run_cli(
        "init-run",
        "--workspace-root",
        str(workspace),
        "--run-id",
        plan["run_id"],
        "--as-of",
        "2026-09-01T00:00:00Z",
    )
    if init_code != 0:
        raise AssertionError(init_errors)
    run_dir = workspace.resolve() / ".qa" / "runs" / plan["run_id"]
    qh.recall_mapper_memory(run_dir, plan["contract"]["intake"])
    packet_code, _, packet_errors = run_cli(
        "agent-packets",
        "--plan",
        str(plan_path),
        "--run-dir",
        str(run_dir),
    )
    if packet_code != 0:
        raise AssertionError(packet_errors)
    session = json.loads(
        (run_dir / "learning" / "session.json").read_text(encoding="utf-8")
    )
    packet_index = json.loads(
        (run_dir / "packets" / "index.json").read_text(encoding="utf-8")
    )
    packets = [
        json.loads(
            (run_dir / "packets" / row["packet_path"]).read_text(encoding="utf-8")
        )
        for row in packet_index["entries"]
    ]
    packet_by_id = {item["assignment_id"]: item for item in packets}
    if json.loads((run_dir / "plan.json").read_text(encoding="utf-8")) != plan:
        raise AssertionError("agent-packets did not persist the canonical plan")
    handoff = handoff_fixture()
    setup = setup_for(plan)
    observation = bootstrap_observation(plan, setup)
    decision = bootstrap_decision(plan, setup)
    state = finish_source(initial_state(plan), plan, handoff)
    qh.atomic_write_json(run_dir / "orchestration" / "setup.json", setup)
    qh.atomic_write_json(
        run_dir / "orchestration" / "bootstrap-observation.json", observation
    )
    qh.atomic_write_json(
        run_dir / "orchestration" / "browser-bootstrap.json", decision
    )
    qh.atomic_write_json(run_dir / "orchestration" / "state.json", state)
    source_packet = packet_by_id[SOURCE_ID]
    source_lineage = next(
        item for item in state["attempt_lineages"] if item["assignment_id"] == SOURCE_ID
    )
    handoff["packet_digest"] = source_packet["content_digest"]
    handoff["attempt_lineage_id"] = source_packet["attempt_lineage_id"]
    handoff["cleanup"]["artifacts"][0]["artifact_id"] = source_lineage[
        "cleanup_artifact_id"
    ]
    handoff_path = run_dir / "handoffs" / "functional.json"
    qh.atomic_write_json(handoff_path, handoff)
    receipt = qh.build_handoff_validation_receipt(
        plan, handoff, orchestration_state=state
    )
    receipt_path = (
        run_dir
        / "orchestration"
        / "handoff-validations"
        / f"{handoff['attempt_lineage_id']}.specialist.json"
    )
    qh.atomic_write_json(receipt_path, receipt)
    peer = qh.build_peer_insights(
        plan,
        session,
        TARGET_ID,
        [(handoff_path.name, handoff)],
        {handoff["attempt_lineage_id"]: receipt},
        evaluated_at="2026-09-10T14:10:00Z",
        orchestration_state=state,
    )
    peer_path = run_dir / "learning" / "peer-insights" / f"{TARGET_ID}.json"
    qh.atomic_write_json(peer_path, peer)
    return run_dir, plan, peer_path, handoff_path


class OrchestrationKnowledgeGateTests(unittest.TestCase):
    def test_initial_state_rederives_knowledge_dag_separately_from_resource_locks(self) -> None:
        plan = learning_plan()
        setup = setup_for(plan)
        packets = qh.build_agent_packets(plan)["packets"]
        state = build_initial_orchestration_state(
            plan,
            setup,
            {item["assignment_id"]: item for item in packets},
            bootstrap_decision(plan, setup),
        )
        locks = {item["assignment_id"]: item for item in state["assignment_locks"]}
        self.assertEqual([], locks[TARGET_ID]["depends_on_assignment_ids"])
        self.assertEqual(0, locks[TARGET_ID]["execution_wave"])
        self.assertEqual(
            [SOURCE_ID], locks[TARGET_ID]["knowledge_depends_on_assignment_ids"]
        )
        self.assertEqual(1, locks[TARGET_ID]["knowledge_wave"])

        injected = setup_for(plan)
        injected["assignments"][0]["knowledge_wave"] = 99
        with self.assertRaisesRegex(qh.HarnessError, "unknown field"):
            build_initial_orchestration_state(
                plan,
                injected,
                {item["assignment_id"]: item for item in packets},
                bootstrap_decision(plan, setup),
            )

    def test_dependent_claim_requires_exact_fresh_accepted_peer_projection(self) -> None:
        plan = learning_plan()
        before_source = initial_state(plan)
        state = finish_source(before_source, plan)
        state = reserve_ready_assignment(state, TARGET_ID)
        state = attest_fixture_browser_binding(state, TARGET_ID)
        peer = peer_artifact(plan, state)
        arguments = {
            "event_type": "claim-requested",
            "assignment_id": TARGET_ID,
            "claim_id": "claim-regression",
        }
        with self.assertRaisesRegex(qh.HarnessError, "requires peer insights"):
            advance_browser_claim(state, **arguments)
        with self.assertRaisesRegex(qh.HarnessError, "stale"):
            advance_browser_claim(
                state,
                **arguments,
                peer_insights=peer,
                accepted_peer_insights_digest=peer["content_digest"],
                accepted_peer_insights_state_digest=before_source["content_digest"],
            )
        with self.assertRaisesRegex(qh.HarnessError, "accepted peer-insights digest"):
            advance_browser_claim(
                state,
                **arguments,
                peer_insights=peer,
                accepted_peer_insights_digest="sha256:" + "f" * 64,
                accepted_peer_insights_state_digest=state["content_digest"],
            )

        updated = advance_browser_claim(
            state,
            **arguments,
            peer_insights=peer,
            accepted_peer_insights_digest=peer["content_digest"],
            accepted_peer_insights_state_digest=state["content_digest"],
        )
        lineage = next(
            item
            for item in updated["attempt_lineages"]
            if item["assignment_id"] == TARGET_ID
        )
        event = updated["claim_history"][-1]
        self.assertEqual(peer["content_digest"], lineage["peer_insights_digest"])
        self.assertEqual(peer["content_digest"], event["peer_insights_digest"])
        self.assertEqual(
            state["content_digest"], lineage["peer_insights_accepted_state_digest"]
        )
        validate_orchestration_state(updated)

    def test_same_wave_unexpected_and_unfinished_peer_inputs_fail_closed(self) -> None:
        plan = learning_plan()
        unfinished = initial_state(plan)
        peer = peer_artifact(plan, unfinished)
        with self.assertRaisesRegex(qh.HarnessError, "active binding fence"):
            advance_browser_claim(
                unfinished,
                event_type="claim-requested",
                assignment_id=TARGET_ID,
                claim_id="claim-regression",
                peer_insights=peer,
                accepted_peer_insights_digest=peer["content_digest"],
                accepted_peer_insights_state_digest=unfinished["content_digest"],
            )

        state = finish_source(unfinished, plan)
        state = reserve_ready_assignment(state, TARGET_ID)
        state = attest_fixture_browser_binding(state, TARGET_ID)
        state = reserve_ready_assignment(state, "ux-accessibility-a")
        state = attest_fixture_browser_binding(state, "ux-accessibility-a")
        peer = peer_artifact(plan, state)
        same_wave = copy.deepcopy(peer)
        same_wave["insights"][0]["source_wave"] = 1
        same_wave = qh.seal_artifact(same_wave)
        with self.assertRaisesRegex(qh.HarnessError, "source wave"):
            advance_browser_claim(
                state,
                event_type="claim-requested",
                assignment_id=TARGET_ID,
                claim_id="claim-regression",
                peer_insights=same_wave,
                accepted_peer_insights_digest=same_wave["content_digest"],
                accepted_peer_insights_state_digest=state["content_digest"],
            )
        with self.assertRaisesRegex(qh.HarnessError, "unexpected"):
            advance_browser_claim(
                state,
                event_type="claim-requested",
                assignment_id="ux-accessibility-a",
                claim_id="claim-ux",
                peer_insights=peer,
                accepted_peer_insights_digest=peer["content_digest"],
                accepted_peer_insights_state_digest=state["content_digest"],
            )

    def test_state_validator_rejects_resealed_wave_or_lineage_binding_tampering(self) -> None:
        plan = learning_plan()
        state = finish_source(initial_state(plan), plan)
        state = reserve_ready_assignment(state, TARGET_ID)
        state = attest_fixture_browser_binding(state, TARGET_ID)
        peer = peer_artifact(plan, state)
        updated = advance_browser_claim(
            state,
            event_type="claim-requested",
            assignment_id=TARGET_ID,
            claim_id="claim-regression",
            peer_insights=peer,
            accepted_peer_insights_digest=peer["content_digest"],
            accepted_peer_insights_state_digest=state["content_digest"],
        )

        tampered = copy.deepcopy(updated)
        target_lock = next(
            item
            for item in tampered["assignment_locks"]
            if item["assignment_id"] == TARGET_ID
        )
        target_lock["knowledge_wave"] = 2
        with self.assertRaisesRegex(qh.HarnessError, "deterministic dependency wave"):
            validate_orchestration_state(qh.seal_artifact(tampered))

        tampered = copy.deepcopy(updated)
        target_lineage = next(
            item
            for item in tampered["attempt_lineages"]
            if item["assignment_id"] == TARGET_ID
        )
        target_lineage["peer_insights_digest"] = "sha256:" + "e" * 64
        with self.assertRaisesRegex(qh.HarnessError, "claim request does not match"):
            validate_orchestration_state(qh.seal_artifact(tampered))


class OrchestrationKnowledgeGateCliTests(unittest.TestCase):
    def _prepare_target(self, run_dir: Path) -> None:
        state_path = run_dir / "orchestration" / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        code, _, errors = run_cli(
            "orchestration-schedule-ready",
            "--run-dir", str(run_dir),
            "--expected-state-digest", state["content_digest"],
        )
        self.assertEqual(0, code, errors)
        state = json.loads(state_path.read_text(encoding="utf-8"))
        input_path = (
            run_dir / "orchestration" / "inputs"
            / f"{TARGET_ID}.browser-binding-attestation.json"
        )
        qh.atomic_write_json(
            input_path,
            browser_binding_attestation(state, TARGET_ID),
        )
        code, _, errors = run_cli(
            "browser-binding-attest",
            "--run-dir", str(run_dir),
            "--input", str(input_path),
        )
        self.assertEqual(0, code, errors)

    def _claim(self, run_dir: Path) -> tuple[int, list[dict], list[dict]]:
        return run_cli(
            "browser-claim-event",
            "--run-dir",
            str(run_dir),
            "--event-type",
            "claim-requested",
            "--assignment-id",
            TARGET_ID,
            "--claim-id",
            "claim-regression",
        )

    def test_cli_claim_accepts_only_the_canonical_fully_validated_peer_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _, peer_path, _ = materialize_cli_peer_run(Path(temporary))
            expected_peer_digest = json.loads(
                peer_path.read_text(encoding="utf-8")
            )["content_digest"]
            self._prepare_target(run_dir)
            code, output, errors = self._claim(run_dir)
            self.assertEqual(0, code, errors)
            state = validate_orchestration_state(
                json.loads(
                    (run_dir / "orchestration" / "state.json").read_text(
                        encoding="utf-8"
                    )
                )
            )
            lineage = next(
                item
                for item in state["attempt_lineages"]
                if item["assignment_id"] == TARGET_ID
            )
            self.assertEqual(expected_peer_digest, lineage["peer_insights_digest"])
            self.assertEqual(state["content_digest"], output[0]["state_digest"])

    def test_handoff_rejects_valid_resealed_peer_swap_after_claim(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, peer_path, _ = materialize_cli_peer_run(Path(temporary))
            self._prepare_target(run_dir)
            code, _, errors = self._claim(run_dir)
            self.assertEqual(0, code, errors)
            state = validate_orchestration_state(
                json.loads(
                    (run_dir / "orchestration" / "state.json").read_text(
                        encoding="utf-8"
                    )
                ),
                expected_plan=plan,
            )
            lineage = next(
                item
                for item in state["attempt_lineages"]
                if item["assignment_id"] == TARGET_ID
            )
            peer = json.loads(peer_path.read_text(encoding="utf-8"))
            handoff = {
                "source": {"agent_id": TARGET_ID},
                "attempt_lineage_id": lineage["attempt_lineage_id"],
                "peer_insights_digest": peer["content_digest"],
            }
            validate_handoff_peer_delivery(run_dir, plan, handoff)

            replacement = {
                key: value
                for key, value in peer.items()
                if key != "content_digest"
            }
            replacement["evaluated_at"] = "2026-09-10T14:11:00Z"
            replacement = qh.seal_artifact(replacement)
            qh.atomic_write_json(peer_path, replacement)
            handoff["peer_insights_digest"] = replacement["content_digest"]

            with self.assertRaisesRegex(
                qh.HarnessError, "accepted orchestration lineage"
            ):
                validate_handoff_peer_delivery(run_dir, plan, handoff)

    def test_cli_claim_rejects_missing_or_resealed_tampered_peer_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _, peer_path, _ = materialize_cli_peer_run(Path(temporary))
            before = (run_dir / "orchestration" / "state.json").read_bytes()
            peer_path.unlink()
            code, _, _ = self._claim(run_dir)
            self.assertEqual(3, code)
            self.assertEqual(
                before, (run_dir / "orchestration" / "state.json").read_bytes()
            )

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _, peer_path, _ = materialize_cli_peer_run(Path(temporary))
            before = (run_dir / "orchestration" / "state.json").read_bytes()
            peer = json.loads(peer_path.read_text(encoding="utf-8"))
            peer["insights"][0]["source_event_digest"] = "sha256:" + "f" * 64
            qh.atomic_write_json(peer_path, qh.seal_artifact(peer))
            code, _, _ = self._claim(run_dir)
            self.assertEqual(3, code)
            self.assertEqual(
                before, (run_dir / "orchestration" / "state.json").read_bytes()
            )

    def test_cli_claim_rejects_peer_artifact_stale_against_new_source_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, _, handoff_path = materialize_cli_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = validate_orchestration_state(
                json.loads(state_path.read_text(encoding="utf-8"))
            )
            before = state_path.read_bytes()
            handoff = json.loads(handoff_path.read_text(encoding="utf-8"))
            handoff["cleanup"]["notes"] = "updated-after-peer-projection"
            qh.atomic_write_json(handoff_path, handoff)
            replacement_receipt = qh.build_handoff_validation_receipt(
                plan, handoff, orchestration_state=state
            )
            receipt_path = (
                run_dir
                / "orchestration"
                / "handoff-validations"
                / f"{handoff['attempt_lineage_id']}.specialist.json"
            )
            qh.atomic_write_json(receipt_path, replacement_receipt)

            code, _, _ = self._claim(run_dir)
            self.assertEqual(3, code)
            self.assertEqual(before, state_path.read_bytes())

    def test_cli_rejects_resealed_simultaneous_dependency_and_wave_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _, _, _ = materialize_cli_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            target = next(
                item
                for item in state["assignment_locks"]
                if item["assignment_id"] == TARGET_ID
            )
            target["knowledge_depends_on_assignment_ids"] = []
            target["knowledge_wave"] = 0
            tampered = qh.seal_artifact(state)
            validate_orchestration_state(tampered)
            qh.atomic_write_json(state_path, tampered)
            before = state_path.read_bytes()

            code, _, errors = self._claim(run_dir)
            self.assertEqual(3, code)
            self.assertIn("canonical plan", errors[0]["error"]["message"])
            self.assertEqual(before, state_path.read_bytes())


if __name__ == "__main__":
    unittest.main()
