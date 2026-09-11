#!/usr/bin/env python3
"""Concurrency and fencing tests for the orchestration snapshot store."""
from __future__ import annotations

import multiprocessing
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.constants import SCHEMA_VERSION
from qa_harness_lib.core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    expect_int,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from qa_harness_lib.orchestration.lanes import (
    assignment_lane_authority_digest,
    build_assignment_lanes,
    replace_assignment_lane,
    validate_assignment_lanes,
)
from qa_harness_lib.orchestration import state_store as store_module
from qa_harness_lib.orchestration.state_store import (
    OrchestrationMutation,
    OrchestrationStore,
)


def _assignments() -> list[dict]:
    return [
        {"assignment_id": "functional-a", "attempt_lineage_id": "lineage-functional-a"},
        {"assignment_id": "regression-a", "attempt_lineage_id": "lineage-regression-a"},
    ]


def _validate_test_state(value: dict) -> dict:
    if value.get("schema_version") != SCHEMA_VERSION or value.get("kind") != "orchestration-state":
        raise ValueError("invalid test orchestration state")
    expect_int(value.get("generation"), "generation", minimum=0)
    validate_assignment_lanes(value.get("assignment_lanes"), value.get("assignment_locks"))
    verify_artifact_seal(value, "state")
    return value


def _initial_state() -> dict:
    assignments = _assignments()
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "orchestration-state",
            "generation": 0,
            "plan_digest": "sha256:" + "a" * 64,
            "assignment_locks": assignments,
            "assignment_lanes": build_assignment_lanes(assignments),
            "claim_history": [],
            "attempt_lineages": [],
            "browser_calls": [],
            "attachment_leases": [],
            "browser_bindings": [],
            "blockers": [],
        }
    )


def _reserve_transform(state: dict, lane: dict) -> dict:
    updated = dict(lane)
    updated.pop("content_digest")
    updated.update(
        {
            "revision": lane["revision"] + 1,
            "status": "reserved",
            "execution_mode": "specialist-owned",
            "dispatch_id": f"dispatch-{lane['assignment_id']}-1",
            "last_transition_id": f"reserve-{lane['assignment_id']}-1",
        }
    )
    state["assignment_lanes"] = replace_assignment_lane(
        state["assignment_lanes"], seal_artifact(updated)
    )
    state["generation"] += 1
    return state


def _mutate_worker(
    run_dir: str,
    assignment_id: str,
    revision: int,
    lane_digest: str,
    gate: multiprocessing.synchronize.Event,
    outcomes: multiprocessing.queues.Queue,
) -> None:
    store = OrchestrationStore(run_dir, validator=_validate_test_state)
    gate.wait(timeout=10)
    try:
        state, _ = store.compare_and_swap_lane(
            assignment_id,
            _reserve_transform,
            expected_lane_revision=revision,
            expected_lane_digest=lane_digest,
        )
        outcomes.put(("ok", state["generation"]))
    except HarnessError as exc:
        outcomes.put(("error", exc.error_code))


class OrchestrationStateStoreTests(unittest.TestCase):
    def test_independent_lane_compare_and_swap_merges_both_processes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = Path(temporary) / "run"
            store = OrchestrationStore(run_dir, validator=_validate_test_state)
            initialized = store.initialize(_initial_state())
            guards = {
                assignment_id: assignment_lane_authority_digest(initialized, assignment_id)
                for assignment_id in ("functional-a", "regression-a")
            }
            context = multiprocessing.get_context("spawn")
            gate = context.Event()
            outcomes = context.Queue()
            processes = [
                context.Process(
                    target=_mutate_worker,
                    args=(
                        str(run_dir),
                        assignment_id,
                        0,
                        guards[assignment_id],
                        gate,
                        outcomes,
                    ),
                )
                for assignment_id in ("functional-a", "regression-a")
            ]
            for process in processes:
                process.start()
            gate.set()
            for process in processes:
                process.join(timeout=20)
                self.assertEqual(0, process.exitcode)
            self.assertEqual(["ok", "ok"], sorted(outcomes.get()[0] for _ in processes))

            final = store.load()
            self.assertEqual(2, final["generation"])
            self.assertEqual(
                {"functional-a": "reserved", "regression-a": "reserved"},
                {item["assignment_id"]: item["status"] for item in final["assignment_lanes"]},
            )

    def test_same_lane_race_has_one_typed_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = Path(temporary) / "run"
            store = OrchestrationStore(run_dir, validator=_validate_test_state)
            initialized = store.initialize(_initial_state())
            guard = assignment_lane_authority_digest(initialized, "functional-a")
            context = multiprocessing.get_context("spawn")
            gate = context.Event()
            outcomes = context.Queue()
            processes = [
                context.Process(
                    target=_mutate_worker,
                    args=(str(run_dir), "functional-a", 0, guard, gate, outcomes),
                )
                for _ in range(2)
            ]
            for process in processes:
                process.start()
            gate.set()
            for process in processes:
                process.join(timeout=20)
                self.assertEqual(0, process.exitcode)
            results = sorted(outcomes.get()[0:2] for _ in processes)
            self.assertEqual(["error", "ok"], [item[0] for item in results])
            self.assertEqual(
                "ORCHESTRATION_LANE_CONFLICT",
                next(item[1] for item in results if item[0] == "error"),
            )
            self.assertEqual(1, store.load()["generation"])

    def test_global_cas_materializes_sidecar_before_snapshot_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = Path(temporary) / "run"
            store = OrchestrationStore(run_dir, validator=_validate_test_state)
            initialized = store.initialize(_initial_state())
            sidecar = run_dir / "orchestration" / "transitions" / "global-1.json"

            def transform(state: dict) -> OrchestrationMutation:
                state["generation"] += 1
                return OrchestrationMutation(
                    state=state,
                    sidecars=((sidecar, {"transition_id": "global-1"}),),
                )

            updated, changed = store.compare_and_swap(
                transform, expected_state_digest=initialized["content_digest"]
            )
            self.assertTrue(changed)
            self.assertTrue(sidecar.is_file())
            self.assertEqual(1, updated["generation"])

            with self.assertRaises(HarnessError) as raised:
                store.compare_and_swap(
                    transform, expected_state_digest=initialized["content_digest"]
                )
            self.assertEqual(EXIT_MERGE_CONFLICT, raised.exception.exit_code)
            self.assertEqual("ORCHESTRATION_STATE_CONFLICT", raised.exception.error_code)

    def test_mutation_fails_closed_when_lock_is_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            store = OrchestrationStore(
                Path(temporary) / "run", validator=_validate_test_state
            )
            with mock.patch.object(store_module, "fcntl", None):
                with self.assertRaises(HarnessError) as raised:
                    store.initialize(_initial_state())
            self.assertEqual(EXIT_VALIDATION, raised.exception.exit_code)
            self.assertEqual("ORCHESTRATION_LOCK_UNAVAILABLE", raised.exception.error_code)

    def test_reads_fail_closed_when_lock_is_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            store = OrchestrationStore(
                Path(temporary) / "run", validator=_validate_test_state
            )
            store.initialize(_initial_state())
            with mock.patch.object(store_module, "fcntl", None):
                with self.assertRaises(HarnessError) as raised:
                    store.load()
            self.assertEqual(EXIT_VALIDATION, raised.exception.exit_code)
            self.assertEqual("ORCHESTRATION_LOCK_UNAVAILABLE", raised.exception.error_code)

    def test_exact_retry_reconciles_a_sidecar_left_before_snapshot_replace(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = Path(temporary) / "run"
            store = OrchestrationStore(run_dir, validator=_validate_test_state)
            initialized = store.initialize(_initial_state())
            sidecar = run_dir / "orchestration" / "transitions" / "global-1.json"
            sidecar_value = {"transition_id": "global-1"}
            sidecar.parent.mkdir(parents=True)
            atomic_write_json(sidecar, sidecar_value)

            def transform(state: dict) -> OrchestrationMutation:
                state["generation"] += 1
                return OrchestrationMutation(
                    state=state,
                    sidecars=((sidecar, sidecar_value),),
                )

            updated, changed = store.compare_and_swap(
                transform, expected_state_digest=initialized["content_digest"]
            )
            self.assertTrue(changed)
            self.assertEqual(1, updated["generation"])
            self.assertEqual(sidecar_value, read_json(sidecar))


if __name__ == "__main__":
    unittest.main()
