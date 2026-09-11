#!/usr/bin/env python3
"""Worker-turn tests for overlap, resumability, and fenced recovery."""
from __future__ import annotations

import sys
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.constants import QA_AGENT_ROSTER, SCHEMA_VERSION
from qa_harness_lib.core import document_digest, expect_int, seal_artifact, verify_artifact_seal
from qa_harness_lib.orchestration.browser_bindings import (
    BrowserBindingStore,
    BrowserCapabilityCache,
    validate_browser_binding_records,
)
from qa_harness_lib.orchestration.lanes import (
    build_assignment_lanes,
    reserve_conflict_free_ready_lanes,
    validate_assignment_lanes,
)
from qa_harness_lib.orchestration.state_store import OrchestrationStore
from qa_harness_lib.orchestration.worker_turn import (
    BROWSER_OPEN_DEADLINE_MS,
    BROWSER_PROBE_DEADLINE_MS,
    BROWSER_RECOVERY_DEADLINE_MS,
    WORKER_TURN_BUDGET_NS,
    WorkerTurn,
    WorkerTurnController,
)


DIGEST = document_digest({"worker": "fixture"})


def _resource(suffix: str) -> dict:
    return {
        "resource_id": f"browser-{suffix}",
        "browser_id": "chrome-qa-extension",
        "tab_id": f"tab-{suffix}",
        "tab_id_source": "provider-tab-id",
        "browser_identity": {
            "browser_family": "chrome",
            "profile_name": f"QA-{suffix}",
            "extension_instance_id": f"extension-{suffix}",
        },
        "session_aliases": [
            {"agent_id": "qa-lead", "session_browser_id": f"lead-{suffix}"}
        ],
        "authentication_state_id": f"auth-{suffix}",
        "allowed_origins": ["https://staging.example.test"],
        "capture_capability": "available",
    }


def _assignment(suffix: str, role: str) -> dict:
    return {
        "assignment_id": f"{role}-{suffix}",
        "title": QA_AGENT_ROSTER[role]["title"],
        "roster_slot": 1,
        "task_label": QA_AGENT_ROSTER[role]["task_label"],
        "role": role,
        "attempt_lineage_id": f"lineage-{role}-{suffix}",
        "case_ids": [f"case-{role}-{suffix}"],
        "packet_digest": DIGEST,
        "execution_queue_digest": DIGEST,
        "browser_resource_id": f"browser-{suffix}",
        "authentication_state_id": f"auth-{suffix}",
        "mutation_keys": [f"record-{suffix}"],
        "namespace_keys": [f"namespace-{suffix}"],
        "depends_on_assignment_ids": [],
        "execution_wave": 0,
        "knowledge_depends_on_assignment_ids": [],
        "knowledge_wave": 0,
    }


def _validate_state(value: dict) -> dict:
    if value.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("wrong schema")
    expect_int(value.get("generation"), "generation", minimum=0)
    validate_assignment_lanes(value["assignment_lanes"], value["assignment_locks"])
    validate_browser_binding_records(value["browser_bindings"])
    verify_artifact_seal(value, "state")
    return value


def _state(assignments: list[dict], resources: list[dict]) -> dict:
    modes = {item["assignment_id"]: "specialist-owned" for item in assignments}
    lanes, selected = reserve_conflict_free_ready_lanes(
        assignments,
        resources,
        build_assignment_lanes(assignments),
        execution_modes=modes,
        specialist_capacity=len(assignments),
    )
    if set(selected) != set(modes):
        raise AssertionError("test assignments were not independently schedulable")
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "orchestration-state",
            "run_id": "worker-turn-run",
            "generation": 0,
            "plan_digest": DIGEST,
            "assignment_locks": assignments,
            "assignment_lanes": lanes,
            "browser_resources": resources,
            "browser_bindings": [],
            "claim_history": [],
            "attempt_lineages": [],
            "browser_calls": [],
            "attachment_leases": [],
            "blockers": [],
        }
    )


class FakeAdapter:
    def __init__(self, barrier: threading.Barrier | None = None) -> None:
        self.barrier = barrier
        self.probe_deadlines: list[int] = []
        self.open_deadlines: list[int] = []
        self.resume_deadlines: list[int] = []
        self.revoke_deadlines: list[int] = []
        self._lock = threading.Lock()
        self._open_now = 0
        self.max_open_now = 0

    def probe(self, *, deadline_ms: int = 30_000) -> dict:
        self.probe_deadlines.append(deadline_ms)
        return {
            "outcome": "supported",
            "coordinate_handoff": True,
            "durable_resume": True,
            "confirmed_revocation": True,
            "collaboration_channel": True,
            "max_concurrent_bindings": 4,
            "reason_code": "all-required-capabilities-present",
            "resume_token": "probe-secret-must-not-persist",
        }

    @staticmethod
    def _observation(binding_id: str, generation: int) -> dict:
        suffix = binding_id.removeprefix("binding-")
        return {
            "binding_id": binding_id,
            "binding_generation": generation,
            "provider_tab_id": f"provider-tab-{suffix}",
            "tab_id_source": "provider-tab-id",
            "readable_probe": {
                "method": "accessibility-tree",
                "status": "readable",
                "mutation": "none",
            },
            "provider_attestation_digest": DIGEST,
            "evidence_ids": [f"readable-{suffix}"],
            "resume_token": "adapter-secret-must-not-persist",
        }

    def open(self, assignment: dict, resource: dict, *, deadline_ms: int = 30_000) -> dict:
        self.open_deadlines.append(deadline_ms)
        with self._lock:
            self._open_now += 1
            self.max_open_now = max(self.max_open_now, self._open_now)
        try:
            if self.barrier is not None:
                self.barrier.wait(timeout=5)
            return self._observation(f"binding-{assignment['assignment_id']}", 1)
        finally:
            with self._lock:
                self._open_now -= 1

    def resume(self, binding_id: str, binding_generation: int, *, deadline_ms: int = 10_000) -> dict:
        self.resume_deadlines.append(deadline_ms)
        return self._observation(binding_id, binding_generation)

    def revoke(
        self,
        binding_id: str,
        binding_generation: int,
        reason: str,
        *,
        deadline_ms: int = 10_000,
    ) -> dict:
        self.revoke_deadlines.append(deadline_ms)
        return {
            "status": "revoked",
            "provider_attestation_digest": DIGEST,
            "evidence_ids": [f"revoked-{binding_id}"],
            "resume_token": "revocation-secret-must-not-persist",
        }


class UnsupportedAdapter(FakeAdapter):
    def probe(self, *, deadline_ms: int = 30_000) -> dict:
        self.probe_deadlines.append(deadline_ms)
        return {
            "outcome": "unsupported",
            "coordinate_handoff": False,
            "durable_resume": False,
            "confirmed_revocation": False,
            "collaboration_channel": True,
            "max_concurrent_bindings": 0,
            "reason_code": "durable-resume-unavailable",
        }


class FailingOpenAdapter(FakeAdapter):
    def open(self, assignment: dict, resource: dict, *, deadline_ms: int = 30_000) -> dict:
        self.open_deadlines.append(deadline_ms)
        raise RuntimeError("open failed")


class FailingResumeAdapter(FakeAdapter):
    def resume(self, binding_id: str, binding_generation: int, *, deadline_ms: int = 10_000) -> dict:
        self.resume_deadlines.append(deadline_ms)
        raise RuntimeError("resume failed")


def _controller(temporary: str, adapter: FakeAdapter) -> WorkerTurnController:
    root = Path(temporary)
    run_dir = root / "run"
    return WorkerTurnController(
        adapter=adapter,
        orchestration_store=OrchestrationStore(run_dir, validator=_validate_state),
        capability_cache=BrowserCapabilityCache(root),
        binding_store=BrowserBindingStore(run_dir),
        runtime_instance_id="runtime-worker-tests",
        adapter_id="fake-cua",
        adapter_version="1.0",
        collaboration_version="1.0",
        wall_clock=lambda: datetime(2026, 9, 11, 14, 0, tzinfo=timezone.utc),
    )


class WorkerTurnControllerTests(unittest.TestCase):
    def test_open_resume_cache_deadlines_and_tokens_never_persist(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            assignment = _assignment("a", "functional")
            resource = _resource("a")
            adapter = FakeAdapter()
            controller = _controller(temporary, adapter)
            controller.orchestration_store.initialize(_state([assignment], [resource]))

            opened = controller.open_turn(
                assignment["assignment_id"], worker_ref_digest=DIGEST
            )
            resumed = controller.resume_turn(
                assignment["assignment_id"], worker_ref_digest=DIGEST
            )
            self.assertEqual([BROWSER_PROBE_DEADLINE_MS], adapter.probe_deadlines)
            self.assertEqual([BROWSER_OPEN_DEADLINE_MS], adapter.open_deadlines)
            self.assertEqual([BROWSER_RECOVERY_DEADLINE_MS], adapter.resume_deadlines)
            self.assertEqual(1, opened.attestation_sequence)
            self.assertEqual(2, resumed.attestation_sequence)
            self.assertEqual("active", resumed.lane["status"])
            self.assertEqual(
                "2026-09-11T14:05:00.000000Z",
                resumed.attestation["lease_expires_at"],
            )

            serialized = "\n".join(
                path.read_text(encoding="utf-8")
                for path in Path(temporary).rglob("*.json")
            )
            self.assertNotIn("secret-must-not-persist", serialized)

    def test_negative_capability_is_cached_and_fails_before_open(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            assignment = _assignment("a", "functional")
            resource = _resource("a")
            adapter = UnsupportedAdapter()
            controller = _controller(temporary, adapter)
            controller.orchestration_store.initialize(_state([assignment], [resource]))
            first = controller.probe_capability(resource)
            self.assertEqual("unsupported", first["outcome"])
            with self.assertRaisesRegex(Exception, "ownership is unavailable"):
                controller.open_turn(
                    assignment["assignment_id"], worker_ref_digest=DIGEST
                )
            self.assertEqual([BROWSER_PROBE_DEADLINE_MS], adapter.probe_deadlines)
            self.assertEqual([], adapter.open_deadlines)

    def test_open_failure_invalidates_a_positive_capability_cache_entry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            assignment = _assignment("a", "functional")
            resource = _resource("a")
            adapter = FailingOpenAdapter()
            controller = _controller(temporary, adapter)
            controller.orchestration_store.initialize(_state([assignment], [resource]))

            with self.assertRaisesRegex(RuntimeError, "open failed"):
                controller.open_turn(assignment["assignment_id"], worker_ref_digest=DIGEST)
            self.assertEqual([], list((Path(temporary) / ".qa" / "runtime" / "browser-capabilities").glob("*.json")))

    def test_resume_failure_invalidates_a_positive_capability_cache_entry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            assignment = _assignment("a", "functional")
            resource = _resource("a")
            controller = _controller(temporary, FakeAdapter())
            controller.orchestration_store.initialize(_state([assignment], [resource]))
            controller.open_turn(assignment["assignment_id"], worker_ref_digest=DIGEST)

            failing = _controller(temporary, FailingResumeAdapter())
            with self.assertRaisesRegex(RuntimeError, "resume failed"):
                failing.resume_turn(assignment["assignment_id"], worker_ref_digest=DIGEST)
            self.assertEqual([], list((Path(temporary) / ".qa" / "runtime" / "browser-capabilities").glob("*.json")))

    def test_independent_workers_overlap_then_merge_their_lanes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            assignments = [
                _assignment("a", "functional"),
                _assignment("b", "regression"),
            ]
            resources = [_resource("a"), _resource("b")]
            adapter = FakeAdapter(threading.Barrier(2))
            controller = _controller(temporary, adapter)
            controller.orchestration_store.initialize(_state(assignments, resources))
            for resource in resources:
                controller.probe_capability(resource)

            turns: list[WorkerTurn] = []
            errors: list[BaseException] = []

            def run(assignment_id: str) -> None:
                try:
                    turns.append(
                        controller.open_turn(assignment_id, worker_ref_digest=DIGEST)
                    )
                except BaseException as exc:  # surfaced through the parent assertion
                    errors.append(exc)

            threads = [
                threading.Thread(target=run, args=(item["assignment_id"],))
                for item in assignments
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=10)

            self.assertFalse(errors)
            self.assertEqual(2, len(turns))
            self.assertEqual(2, adapter.max_open_now)
            state = controller.orchestration_store.load()
            self.assertEqual(2, state["generation"])
            self.assertEqual(
                {"functional-a": "active", "regression-b": "active"},
                {item["assignment_id"]: item["status"] for item in state["assignment_lanes"]},
            )

    def test_one_recovery_then_exact_revocation_fences_assignment_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            assignment = _assignment("a", "functional")
            adapter = FakeAdapter()
            controller = _controller(temporary, adapter)
            controller.orchestration_store.initialize(
                _state([assignment], [_resource("a")])
            )
            controller.open_turn(assignment["assignment_id"], worker_ref_digest=DIGEST)

            recovering = controller.begin_recovery(
                assignment["assignment_id"],
                interruption_reason="accessibility-tree-loss",
                worker_responsive=True,
            )
            self.assertEqual("active", recovering["status"])
            self.assertEqual(1, recovering["recovery_attempts"])
            recovered = controller.resume_turn(
                assignment["assignment_id"], worker_ref_digest=DIGEST
            )
            self.assertEqual("active", recovered.lane["status"])
            self.assertEqual(1, recovered.lane["recovery_attempts"])

            fallback = controller.recover_or_fallback(
                assignment["assignment_id"],
                worker_ref_digest=DIGEST,
                interruption_reason="accessibility-tree-loss",
                worker_responsive=True,
            )
            self.assertFalse(fallback.recovered)
            self.assertEqual("fallback-pending", fallback.lane["status"])
            self.assertEqual("lead-owned-degraded", fallback.lane["execution_mode"])
            self.assertEqual([BROWSER_RECOVERY_DEADLINE_MS], adapter.resume_deadlines)
            self.assertEqual([BROWSER_RECOVERY_DEADLINE_MS], adapter.revoke_deadlines)

    def test_local_action_loop_yields_at_240_seconds(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            adapter = FakeAdapter()
            controller = _controller(temporary, adapter)
            lane = build_assignment_lanes([_assignment("a", "functional")])[0]
            turn = WorkerTurn(
                assignment_id="functional-a",
                binding_id="binding-functional-a",
                binding_generation=1,
                attestation_sequence=1,
                started_monotonic_ns=100,
                lane=lane,
                attestation={},
            )
            readings = iter(
                [100 + WORKER_TURN_BUDGET_NS - 1, 100 + WORKER_TURN_BUDGET_NS]
            )
            controller.monotonic_clock = lambda: next(readings)
            result = controller.run_local_actions(
                turn, ["first", "second"], lambda action: action.upper()
            )
            self.assertEqual(("FIRST",), result.results)
            self.assertTrue(result.yielded)


if __name__ == "__main__":
    unittest.main()
