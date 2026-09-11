#!/usr/bin/env python3
"""Coordination-gate coverage for the canonical run-next reducer."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.run_next_test_fixtures import (
    RunNextCliTestCase,
    finish_ux_assignment,
)
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_run_next import materialize_peer_run


class CanonicalRunNextCoordinationTests(RunNextCliTestCase):
    def test_missing_peer_is_built_before_dependent_claim_is_emitted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, peer_path, _ = materialize_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            qh.atomic_write_json(state_path, finish_ux_assignment(state, plan))
            peer_path.unlink()
            self._reserve_ready_assignments(run_dir)

            binding = self._run_next_for(run_dir, "regression-a")
            self.assertTrue(peer_path.is_file())
            peer_bytes = peer_path.read_bytes()
            peer = json.loads(peer_bytes)
            qh.verify_artifact_seal(peer, "peer-insights:$")
            self.assertEqual("peer-insights", peer["kind"])
            self.assertEqual("regression-a", peer["target_assignment_id"])
            self.assertEqual(
                "browser-binding-open-required", binding["reason_code"]
            )
            self._execute_binding_open(run_dir, "regression-a", binding)
            first = self._run_next_for(run_dir, "regression-a")
            self.assertEqual("regression-a", first["assignment"]["assignment_id"])
            self.assertEqual(1, first["assignment"]["knowledge_wave"])
            self.assertEqual("claim-request-required", first["reason_code"])
            peer_authority = next(
                item
                for item in first["authority_digests"]
                if item["name"] == "peer-insights-regression-a"
            )
            self.assertEqual(str(peer_path), peer_authority["path"])
            self.assertEqual(qh.document_digest(peer), peer_authority["digest"])

            second = self._run_next_for(run_dir, "regression-a")
            self.assertEqual(peer_bytes, peer_path.read_bytes())
            self.assertEqual(first, second)

    def test_untriaged_network_blocks_later_wave_before_peer_projection(self) -> None:
        from scripts.tests.unit.test_observations_action_handoff import occurrence

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, peer_path, _ = materialize_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            qh.atomic_write_json(state_path, finish_ux_assignment(state, plan))
            peer_path.unlink()
            observed = occurrence("a-network")
            qh.atomic_write_json(
                run_dir / "observations" / "runtime-observations.json",
                qh.build_observation_log("checkout-run-001", [observed]),
            )
            self._reserve_ready_assignments(run_dir)

            action = self._run_next_for(run_dir, "regression-a")

            self.assertEqual("input-required", action["action_kind"])
            self.assertEqual("observation-triage-required", action["reason_code"])
            self.assertEqual(
                str(run_dir / "observations" / "triage-decisions.json"),
                action["required_input"]["path"],
            )
            self.assertFalse(peer_path.exists())

    def test_console_annotation_is_a_canonical_driver_action(self) -> None:
        from scripts.tests.unit.test_console_learning_v2 import observations

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, plan, peer_path, _ = materialize_peer_run(Path(temporary))
            state_path = run_dir / "orchestration" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            qh.atomic_write_json(state_path, finish_ux_assignment(state, plan))
            peer_path.unlink()
            source_path = run_dir / "observations" / "console" / "source.json"
            source = observations(plan)
            source.pop("content_digest")
            source["namespace"] = json.loads(
                (run_dir / "learning" / "session.json").read_text(
                    encoding="utf-8"
                )
            )["namespace"]
            qh.atomic_write_json(source_path, qh.seal_artifact(source))
            self._reserve_ready_assignments(run_dir)

            annotation_action = self._run_next_for(run_dir, "regression-a")

            self.assertEqual("command", annotation_action["action_kind"])
            self.assertEqual(
                "console-annotation-required", annotation_action["reason_code"]
            )
            self.assertEqual(
                str(source_path), annotation_action["paths"]["observations"]
            )
            code, _, errors = run_cli(*annotation_action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)

            self._execute_binding_open(run_dir, "regression-a")
            claim_action = self._run_next_for(run_dir, "regression-a")
            self.assertEqual("claim-request-required", claim_action["reason_code"])
            self.assertTrue(peer_path.is_file())


if __name__ == "__main__":
    unittest.main()
