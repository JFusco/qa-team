#!/usr/bin/env python3
"""Contract tests for deterministic multi-action run-next envelopes."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


SCRIPTS_ROOT = Path(__file__).resolve().parents[2]
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

from qa_harness_lib.core import HarnessError, seal_artifact  # noqa: E402
from qa_harness_lib.orchestration.run_next_batch import (  # noqa: E402
    build_run_next_batch,
    validate_run_next_batch,
)
from qa_harness_lib.orchestration.run_next_contract import (  # noqa: E402
    build_run_next_action,
)


EVALUATED_AT = "2026-09-11T12:00:00Z"


def action(*, terminal: bool = False, assignment: dict | None = None) -> dict:
    return build_run_next_action(
        run_id="batch-run",
        evaluated_at=EVALUATED_AT,
        action_kind="complete" if terminal else "command",
        reason_code="run-complete" if terminal else "intake-required",
        command=None if terminal else "python3",
        argv=[] if terminal else ["harness.py", "template"],
        paths={},
        authorities={},
        assignment=assignment,
    )


def assignment(
    assignment_id: str, *, knowledge_wave: int, execution_wave: int
) -> dict:
    return {
        "assignment_id": assignment_id,
        "attempt_lineage_id": f"lineage-{assignment_id}",
        "execution_wave": execution_wave,
        "knowledge_wave": knowledge_wave,
        "packet_digest": "sha256:" + "1" * 64,
        "title": "Functional QA Specialist",
        "roster_slot": 1,
        "task_label": "functional_qa_specialist",
        "role": "functional",
    }


class RunNextBatchTests(unittest.TestCase):
    def test_wraps_one_independently_sealed_action(self) -> None:
        nested = action()
        batch = build_run_next_batch([nested])
        self.assertEqual("run-next-batch", batch["kind"])
        self.assertEqual("actions", batch["disposition"])
        self.assertEqual(nested["content_digest"], batch["snapshot_digest"])
        self.assertEqual([nested], batch["actions"])

    def test_terminal_action_sets_complete_disposition(self) -> None:
        batch = build_run_next_batch([action(terminal=True)])
        self.assertEqual("complete", batch["disposition"])

    def test_rejects_tampered_nested_action(self) -> None:
        batch = build_run_next_batch([action()])
        tampered = copy.deepcopy(batch)
        tampered.pop("content_digest")
        tampered["actions"][0]["reason_code"] = "plan-required"
        with self.assertRaises(HarnessError):
            validate_run_next_batch(seal_artifact(tampered))

    def test_wait_batch_requires_no_actions_and_explicit_snapshot(self) -> None:
        batch = build_run_next_batch(
            [],
            run_id="batch-run",
            evaluated_at=EVALUATED_AT,
            snapshot_digest="sha256:" + "0" * 64,
        )
        self.assertEqual("wait", batch["disposition"])
        self.assertEqual([], batch["actions"])

    def test_orders_actions_by_knowledge_execution_and_assignment(self) -> None:
        actions = [
            action(assignment=assignment("z-worker", knowledge_wave=0, execution_wave=1)),
            action(assignment=assignment("b-worker", knowledge_wave=0, execution_wave=0)),
            action(assignment=assignment("a-worker", knowledge_wave=0, execution_wave=0)),
            action(assignment=assignment("first-worker", knowledge_wave=1, execution_wave=0)),
        ]
        batch = build_run_next_batch(actions)
        self.assertEqual(
            ["a-worker", "b-worker", "z-worker", "first-worker"],
            [item["assignment"]["assignment_id"] for item in batch["actions"]],
        )


if __name__ == "__main__":
    unittest.main()
