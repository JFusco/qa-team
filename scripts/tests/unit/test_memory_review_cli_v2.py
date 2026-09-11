#!/usr/bin/env python3
"""Deterministic second-phase Lead review CLI coverage."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
import qa_harness_lib.cli.memory_commands as memory_commands_module
import qa_harness_lib.memory.review_transaction as review_transaction_module
from qa_harness_lib.core import (
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    seal_artifact,
)
from qa_harness_lib.memory.configuration import (
    LEARNING_CANDIDATES_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
    LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
    LEARNING_SESSION_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
)
from qa_harness_lib.memory.constants import MEMORY_SCHEMA_VERSION
from qa_harness_lib.memory.doctor import diagnose_memory
from qa_harness_lib.memory.review import validate_memory_review_receipt
from qa_harness_lib.memory.review_transaction import (
    REVIEW_TRANSACTION_RELATIVE_PATH,
    build_review_transaction,
)

from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_memory_run_finalization_v2 import _prepared, _reduce
from scripts.tests.unit.run_next_test_fixtures import single_run_next_action

REVIEWED_AT = "2026-09-02T15:20:00Z"

_INITIAL_REVIEW_AUTHORITY_PATHS = (
    LEARNING_SESSION_RELATIVE_PATH,
    Path("report.json"),
    LEARNING_CANDIDATES_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
)

_REVIEW_MUTATION_PATHS = (
    REVIEW_TRANSACTION_RELATIVE_PATH,
    MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
    LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
)


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _review_ready(
    root: Path,
    *,
    canonical_lifecycle: bool = True,
    triage_absent: bool = False,
) -> dict[str, Any]:
    value = _prepared(
        root,
        contradiction=True,
        canonical_lifecycle=canonical_lifecycle,
        triage_absent=triage_absent,
    )
    learning = _reduce(value)
    if learning is None or learning["next_action"] != "memory-review":
        raise AssertionError("fixture did not produce a pending review")
    return value


def _approval(
    value: dict[str, Any],
    *,
    rationale: str = "Reviewed finalized evidence.",
    expected_catalog_digest: str | None = None,
    decision_by_candidate: dict[str, str] | None = None,
) -> dict[str, Any]:
    run_dir = value["run_dir"]
    queue = _read(run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH)
    decisions = [
        {
            "candidate_id": item["candidate_id"],
            "candidate_digest": item["candidate_digest"],
            "decision": (decision_by_candidate or {}).get(
                item["candidate_id"], "approve"
            ),
            "details": {
                "owner": "qa-lead",
                "rationale": rationale,
            },
        }
        for item in queue["held"]
    ]
    return seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-review-approval",
            "run_id": queue["run_id"],
            "session_digest": value["session"]["content_digest"],
            "review_queue_digest": queue["content_digest"],
            "candidates_digest": queue["candidates_digest"],
            "expected_catalog_digest": (
                expected_catalog_digest or queue["catalog_digest"]
            ),
            "evaluated_at": REVIEWED_AT,
            "decisions": decisions,
        }
    )


def _invoke(value: dict[str, Any], approval: dict[str, Any]) -> tuple[Any, ...]:
    path = value["run_dir"] / "approval.json"
    atomic_write_json(path, approval)
    return run_cli(
        "memory-review",
        "--run-dir",
        str(value["run_dir"]),
        "--approval-file",
        str(path),
    )


def _review_mutation_bytes(
    value: dict[str, Any],
) -> tuple[bytes, dict[Path, bytes | None]]:
    run_dir = value["run_dir"]
    return (
        value["store"].catalog_path.read_bytes(),
        {
            relative: (run_dir / relative).read_bytes()
            if (run_dir / relative).is_file()
            else None
            for relative in _REVIEW_MUTATION_PATHS
        },
    )


class MemoryReviewCliV2Tests(unittest.TestCase):
    def test_review_rejects_symlinked_initial_authority_without_mutation(self) -> None:
        for relative in _INITIAL_REVIEW_AUTHORITY_PATHS:
            with (
                self.subTest(relative=str(relative)),
                tempfile.TemporaryDirectory() as temporary,
            ):
                value = _review_ready(Path(temporary))
                run_dir = value["run_dir"]
                authority_path = run_dir / relative
                target = run_dir / f".{authority_path.name}.symlink-target"
                target.write_bytes(authority_path.read_bytes())
                authority_path.unlink()
                authority_path.symlink_to(target)
                before = _review_mutation_bytes(value)

                code, _output, errors = _invoke(value, _approval(value))

                self.assertEqual(qh.EXIT_VALIDATION, code)
                self.assertEqual(
                    "LEARNING_FINALIZATION_PATH_UNSAFE",
                    errors[-1]["error"]["code"],
                )
                self.assertEqual(before, _review_mutation_bytes(value))

    def test_review_rejects_reformatted_initial_authority_without_mutation(self) -> None:
        for relative in _INITIAL_REVIEW_AUTHORITY_PATHS:
            with (
                self.subTest(relative=str(relative)),
                tempfile.TemporaryDirectory() as temporary,
            ):
                value = _review_ready(Path(temporary))
                authority_path = value["run_dir"] / relative
                authority_path.write_text(
                    json.dumps(_read(authority_path), ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
                before = _review_mutation_bytes(value)

                code, _output, errors = _invoke(value, _approval(value))

                self.assertEqual(qh.EXIT_VALIDATION, code)
                self.assertEqual(
                    "LEARNING_FINALIZATION_ENCODING_INVALID",
                    errors[-1]["error"]["code"],
                )
                self.assertEqual(before, _review_mutation_bytes(value))

    def test_review_quarantine_is_terminally_held_without_another_round(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            run_dir = value["run_dir"]
            candidates = _read(run_dir / LEARNING_CANDIDATES_RELATIVE_PATH)
            queue = _read(run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH)
            approval = _approval(value)
            original = review_transaction_module.plan_memory_promotion

            def quarantine(*args: Any, **kwargs: Any) -> tuple[dict[str, Any], dict[str, Any]]:
                promotion, catalog = original(*args, **kwargs)
                source = next(name for name in (
                    "activated", "updated-active", "aggregated-pending", "noop"
                ) if promotion[name])
                item = {**promotion[source][0], "reason": "requires another review"}
                unsealed = {
                    key: item for key, item in promotion.items()
                    if key != "content_digest"
                }
                unsealed[source] = promotion[source][1:]
                unsealed["quarantined"] = [*promotion["quarantined"], item]
                unsealed["status"] = "quarantined"
                return seal_artifact(unsealed), catalog

            with patch.object(
                review_transaction_module, "plan_memory_promotion", side_effect=quarantine
            ):
                transaction = build_review_transaction(
                    session=value["session"],
                    candidates=candidates,
                    queue=queue,
                    approval=approval,
                    initial_promotion=_read(run_dir / MEMORY_PROMOTION_RELATIVE_PATH),
                    initial_report=_read(run_dir / LEARNING_REPORT_RELATIVE_PATH),
                    catalog_before=value["store"].load(),
                )

            self.assertEqual("held", transaction["outputs"]["receipt"]["status"])
            self.assertEqual(
                "none", transaction["outputs"]["report"]["next_action"]
            )
            receipt = transaction["outputs"]["receipt"]
            forged = {
                key: item for key, item in receipt.items()
                if key != "content_digest"
            }
            forged.update(
                {"terminal_held": [], "status": "complete", "next_action": "none"}
            )
            with self.assertRaises(HarnessError) as raised:
                validate_memory_review_receipt(seal_artifact(forged))
            self.assertEqual(
                "MEMORY_REVIEW_RECEIPT_INVALID", raised.exception.error_code
            )

    def test_partial_decision_set_is_rejected_before_any_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            approval = _approval(value)
            self.assertTrue(approval["decisions"])
            partial = {
                key: item
                for key, item in approval.items()
                if key != "content_digest"
            }
            partial["decisions"] = partial["decisions"][:-1]
            partial = seal_artifact(partial)
            before = _review_mutation_bytes(value)

            code, _output, errors = _invoke(value, partial)

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_REVIEW_DECISIONS_INCOMPLETE",
                errors[-1]["error"]["code"],
            )
            self.assertEqual(before, _review_mutation_bytes(value))

    def test_run_next_validates_and_binds_the_exhaustive_decision_file(self) -> None:
        from scripts.tests.unit.test_run_next import materialize_finalized_run

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _report = materialize_finalized_run(Path(temporary))
            value = {
                "run_dir": run_dir,
                "session": _read(run_dir / LEARNING_SESSION_RELATIVE_PATH),
            }
            approval = _approval(value)
            partial = {
                key: item
                for key, item in approval.items()
                if key != "content_digest"
            }
            partial["decisions"] = partial["decisions"][:-1]
            approval_path = run_dir / "learning" / "review-approval.json"
            atomic_write_json(approval_path, seal_artifact(partial))

            rejected = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                REVIEWED_AT,
            )

            self.assertEqual(qh.EXIT_VALIDATION, rejected[0])
            self.assertEqual(
                "MEMORY_REVIEW_DECISIONS_INCOMPLETE",
                rejected[2][-1]["error"]["code"],
            )

            atomic_write_json(approval_path, approval)
            accepted = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                REVIEWED_AT,
            )

            self.assertEqual(qh.EXIT_OK, accepted[0], accepted[2])
            action = single_run_next_action(accepted[1])
            self.assertEqual("command", action["action_kind"])
            self.assertEqual("memory-review-required", action["reason_code"])
            approval_authority = next(
                item
                for item in action["authority_digests"]
                if item["name"] == "memory-review-approval"
            )
            self.assertEqual(
                qh.document_digest(approval), approval_authority["digest"]
            )

    def test_explicit_hold_is_terminal_and_run_next_cannot_loop(self) -> None:
        from scripts.tests.unit.test_run_next import materialize_finalized_run

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _report = materialize_finalized_run(Path(temporary))
            value = {
                "run_dir": run_dir,
                "session": _read(run_dir / LEARNING_SESSION_RELATIVE_PATH),
            }
            queue = _read(run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH)
            candidate_ids = [item["candidate_id"] for item in queue["held"]]
            decisions = {
                candidate_id: ("hold" if index == 0 else "reject")
                for index, candidate_id in enumerate(candidate_ids)
            }
            approval = _approval(value, decision_by_candidate=decisions)

            code, output, errors = _invoke(value, approval)

            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertEqual("held", output[-1]["status"])
            self.assertEqual("none", output[-1]["next_action"])
            receipt = _read(run_dir / MEMORY_REVIEW_RECEIPT_RELATIVE_PATH)
            self.assertEqual(candidate_ids[:1], receipt["decisions"]["hold"])
            self.assertEqual(candidate_ids[1:], receipt["decisions"]["reject"])
            self.assertEqual([], receipt["decisions"]["approve"])
            self.assertEqual(candidate_ids[:1], receipt["terminal_held"])
            reviewed = _read(run_dir / LEARNING_REVIEWED_REPORT_RELATIVE_PATH)
            self.assertEqual("partial", reviewed["status"])
            self.assertEqual("none", reviewed["next_action"])

            reduced = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                REVIEWED_AT,
            )

            self.assertEqual(qh.EXIT_OK, reduced[0], reduced[2])
            action = single_run_next_action(reduced[1])
            self.assertEqual("complete", action["action_kind"])
            self.assertEqual(
                "run-complete-learning-partial",
                action["reason_code"],
            )
            diagnosis = diagnose_memory(
                run_dir.parents[2], run_id=queue["run_id"]
            )
            review = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "review"
            )
            self.assertEqual(
                {
                    "check_id": "review",
                    "status": "partial",
                    "code": "MEMORY_REVIEW_HELD",
                    "next_action": "none",
                },
                review,
            )
            self.assertEqual("none", diagnosis["next_action"])
            self.assertEqual(reduced, run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                REVIEWED_AT,
            ))

    def test_rejecting_every_candidate_completes_without_catalog_write(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            run_dir = value["run_dir"]
            queue = _read(run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH)
            candidate_ids = [item["candidate_id"] for item in queue["held"]]
            approval = _approval(
                value,
                decision_by_candidate={
                    candidate_id: "reject" for candidate_id in candidate_ids
                },
            )
            catalog_before = value["store"].load()

            code, output, errors = _invoke(value, approval)

            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertEqual("complete", output[-1]["status"])
            self.assertEqual(catalog_before, value["store"].load())
            receipt = _read(run_dir / MEMORY_REVIEW_RECEIPT_RELATIVE_PATH)
            self.assertEqual(candidate_ids, receipt["decisions"]["reject"])
            self.assertEqual([], receipt["terminal_held"])
            self.assertEqual("none", receipt["next_action"])

    def test_retry_recovers_crash_after_catalog_transition_before_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary), canonical_lifecycle=True)
            run_dir = value["run_dir"]
            approval = _approval(value)
            before = value["store"].load()
            original_promote = memory_commands_module.promote_memory

            def crash_after_promotion(*args: Any, **kwargs: Any) -> dict[str, Any]:
                original_promote(*args, **kwargs)
                raise HarnessError(
                    EXIT_VALIDATION,
                    "INJECTED_REVIEW_CRASH",
                    "injected after catalog CAS and before review artifact writes",
                )

            with patch.object(
                memory_commands_module,
                "promote_memory",
                side_effect=crash_after_promotion,
            ):
                code, _output, errors = _invoke(value, approval)

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual("INJECTED_REVIEW_CRASH", errors[-1]["error"]["code"])
            self.assertTrue(
                (run_dir / "learning" / "review-transaction.json").is_file()
            )
            transaction_path = run_dir / "learning" / "review-transaction.json"
            transaction = _read(transaction_path)
            tampered = copy.deepcopy(transaction)
            tampered_approval = {
                key: item
                for key, item in tampered["approval"].items()
                if key != "content_digest"
            }
            tampered_approval["decisions"][0]["details"]["rationale"] = (
                "A resealed decision that does not match copied outputs."
            )
            tampered["approval"] = seal_artifact(tampered_approval)
            tampered["authority_digests"]["approval"] = tampered["approval"][
                "content_digest"
            ]
            tampered = seal_artifact(
                {
                    key: item
                    for key, item in tampered.items()
                    if key != "content_digest"
                }
            )
            atomic_write_json(transaction_path, tampered)
            rejected = diagnose_memory(
                run_dir.parents[2], run_id=value["plan"]["run_id"]
            )
            rejected_retention = next(
                item
                for item in rejected["checks"]
                if item["check_id"] == "retention"
            )
            self.assertEqual("fail", rejected_retention["status"])
            self.assertNotEqual(
                "MEMORY_REVIEW_RECOVERY_PENDING",
                rejected_retention["code"],
            )
            atomic_write_json(transaction_path, transaction)
            after_crash = value["store"].load()
            self.assertNotEqual(before["content_digest"], after_crash["content_digest"])
            for relative in (
                MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
                MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
                LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
            ):
                self.assertFalse((run_dir / relative).exists())
            diagnosis = diagnose_memory(
                run_dir.parents[2], run_id=value["plan"]["run_id"]
            )
            review = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "review"
            )
            self.assertEqual(
                {
                    "check_id": "review",
                    "status": "pending",
                    "code": "MEMORY_REVIEW_RECOVERY_PENDING",
                    "next_action": "memory-review",
                },
                review,
            )
            self.assertEqual("memory-review", diagnosis["next_action"])

            recovered = _invoke(value, approval)

            self.assertEqual(qh.EXIT_OK, recovered[0], recovered[2])
            self.assertEqual(after_crash, value["store"].load())
            self.assertEqual(recovered, _invoke(value, approval))

    def test_first_review_preserves_initial_outputs_trace_and_exact_retry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            run_dir = value["run_dir"]
            approval = _approval(value)
            initial_promotion = (run_dir / MEMORY_PROMOTION_RELATIVE_PATH).read_bytes()
            initial_report = (run_dir / LEARNING_REPORT_RELATIVE_PATH).read_bytes()

            first = _invoke(value, approval)
            catalog = value["store"].load()
            reviewed_bytes = {
                path: (run_dir / path).read_bytes()
                for path in (
                    MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
                    MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
                    LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
                )
            }
            repeated = _invoke(value, approval)

            self.assertEqual(qh.EXIT_OK, first[0], first[2])
            self.assertEqual(first, repeated)
            self.assertEqual(catalog, value["store"].load())
            self.assertEqual(
                initial_promotion,
                (run_dir / MEMORY_PROMOTION_RELATIVE_PATH).read_bytes(),
            )
            self.assertEqual(
                initial_report,
                (run_dir / LEARNING_REPORT_RELATIVE_PATH).read_bytes(),
            )
            self.assertEqual(
                reviewed_bytes,
                {path: (run_dir / path).read_bytes() for path in reviewed_bytes},
            )
            reviewed = _read(run_dir / LEARNING_REVIEWED_REPORT_RELATIVE_PATH)
            self.assertEqual(
                _read(run_dir / LEARNING_REPORT_RELATIVE_PATH)["trace"],
                reviewed["trace"],
            )
            self.assertEqual("complete", reviewed["status"])
            diagnosis = diagnose_memory(
                run_dir.parents[2], run_id=value["plan"]["run_id"]
            )
            review = next(
                item
                for item in diagnosis["checks"]
                if item["check_id"] == "review"
            )
            self.assertEqual(
                {
                    "check_id": "review",
                    "status": "pass",
                    "code": "MEMORY_REVIEW_COMPLETE",
                    "next_action": "none",
                },
                review,
            )

    def test_run_next_rejects_resealed_review_report_outside_transaction(self) -> None:
        from scripts.tests.unit.test_run_next import materialize_finalized_run

        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _ = materialize_finalized_run(Path(temporary))
            value = {
                "run_dir": run_dir,
                "session": _read(run_dir / LEARNING_SESSION_RELATIVE_PATH),
            }
            code, _output, errors = _invoke(value, _approval(value))
            self.assertEqual(qh.EXIT_OK, code, errors)

            reviewed_path = run_dir / LEARNING_REVIEWED_REPORT_RELATIVE_PATH
            reviewed = _read(reviewed_path)
            reviewed.pop("content_digest")
            reviewed["promotion_digest"] = "sha256:" + "0" * 64
            atomic_write_json(reviewed_path, seal_artifact(reviewed))

            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                REVIEWED_AT,
            )

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual([], output)
            self.assertEqual(
                "MEMORY_REVIEW_ARTIFACT_CONFLICT",
                errors[-1]["error"]["code"],
            )

    def test_completed_review_retry_rejects_a_live_catalog_advance(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            approval = _approval(value)
            self.assertEqual(qh.EXIT_OK, _invoke(value, approval)[0])

            def advance(catalog: dict[str, Any]) -> dict[str, Any]:
                catalog["generation"] += 1
                return catalog

            advanced, _ = value["store"].compare_and_swap(advance)
            code, _output, errors = _invoke(value, approval)

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_REVIEW_RECOVERY_CONFLICT",
                errors[-1]["error"]["code"],
            )
            self.assertEqual(advanced, value["store"].load())

    def test_resealed_review_transaction_cannot_replace_catalog_before(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            approval = _approval(value)
            self.assertEqual(qh.EXIT_OK, _invoke(value, approval)[0])
            catalog = value["store"].load()
            path = value["run_dir"] / "learning" / "review-transaction.json"
            transaction = _read(path)
            self.assertNotEqual(
                transaction["catalog_before"]["content_digest"],
                catalog["content_digest"],
            )
            tampered = {
                key: item
                for key, item in transaction.items()
                if key != "content_digest"
            }
            tampered["catalog_before"] = catalog
            atomic_write_json(path, seal_artifact(tampered))

            code, _output, errors = _invoke(value, approval)

            self.assertNotEqual(qh.EXIT_OK, code)
            self.assertEqual(
                "MEMORY_CATALOG_CONFLICT",
                errors[-1]["error"]["code"],
            )
            self.assertEqual(catalog, value["store"].load())

    def test_retry_rejects_a_different_or_stale_approval(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            self.assertEqual(qh.EXIT_OK, _invoke(value, _approval(value))[0])

            code, _output, errors = _invoke(
                value, _approval(value, rationale="A different decision.")
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual("MEMORY_REVIEW_CONFLICT", errors[-1]["error"]["code"])

        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            stale = "sha256:" + "0" * 64
            code, _output, errors = _invoke(
                value, _approval(value, expected_catalog_digest=stale)
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_REVIEW_APPROVAL_BINDING_MISMATCH",
                errors[-1]["error"]["code"],
            )

    def test_partial_review_outputs_fail_before_catalog_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            run_dir = value["run_dir"]
            before = value["store"].load()
            atomic_write_json(
                run_dir / MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
                {"partial": True},
            )

            code, _output, errors = _invoke(value, _approval(value))

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_REVIEW_PARTIAL_STATE", errors[-1]["error"]["code"]
            )
            self.assertEqual(before, value["store"].load())
            self.assertFalse(
                (run_dir / MEMORY_REVIEW_RECEIPT_RELATIVE_PATH).exists()
            )
            self.assertFalse(
                (run_dir / LEARNING_REVIEWED_REPORT_RELATIVE_PATH).exists()
            )

    def test_catalog_compare_and_swap_rejects_stale_queue(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _review_ready(Path(temporary))
            run_dir = value["run_dir"]
            approval = _approval(value)

            def advance(catalog: dict[str, Any]) -> dict[str, Any]:
                catalog["generation"] += 1
                return catalog

            value["store"].compare_and_swap(advance)
            before_review = value["store"].load()
            code, _output, errors = _invoke(value, approval)

            self.assertEqual(qh.EXIT_MERGE_CONFLICT, code)
            self.assertEqual("MEMORY_CATALOG_CONFLICT", errors[-1]["error"]["code"])
            self.assertEqual(before_review, value["store"].load())
            for path in (
                MEMORY_REVIEW_PROMOTION_RELATIVE_PATH,
                MEMORY_REVIEW_RECEIPT_RELATIVE_PATH,
                LEARNING_REVIEWED_REPORT_RELATIVE_PATH,
            ):
                self.assertFalse((run_dir / path).exists())


if __name__ == "__main__":
    unittest.main()
