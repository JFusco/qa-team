"""Plan-bound checkpoint validation for canonical execution ledgers."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    CHECKPOINT_STATUS_VALUES,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_string,
    fail,
)
from .handoff_execution import (
    execution_proof_index,
    validate_checkpoint_execution_projection,
)

__all__ = ["validate_execution_checkpoints"]


def validate_execution_checkpoints(
    plan: Mapping[str, Any],
    case: Mapping[str, Any],
    execution: Mapping[str, Any],
    source: Mapping[str, Any],
    path: str,
) -> None:
    """Validate one execution's ordered checkpoint and browser-proof projection."""

    checkpoint_results = expect_list(
        execution.get("checkpoint_results"), f"{path}.checkpoint_results"
    )
    if len(checkpoint_results) != len(case["checkpoints"]):
        fail(
            "ledger execution checkpoint count does not match its planned case",
            f"{path}.checkpoint_results",
        )
    execution_proof = source.get("execution_proof")
    proof_by_checkpoint, _ = execution_proof_index(execution_proof)
    workflow = next(
        item
        for item in plan["workflows"]
        if item["workflow_id"] == case["workflow_id"]
    )
    workflow_steps = {item["step_id"]: item for item in workflow["steps"]}
    projected_action_results: list[dict[str, Any]] = []
    for checkpoint_index, raw_result in enumerate(checkpoint_results):
        result_path = f"{path}.checkpoint_results[{checkpoint_index}]"
        result = expect_object(raw_result, result_path)
        expect_keys(
            result,
            result_path,
            required={
                "checkpoint_id",
                "status",
                "action_results",
                "evidence_ids",
            },
            optional={"reason"},
        )
        expected_checkpoint = case["checkpoints"][checkpoint_index]
        expected_checkpoint_id = expected_checkpoint["checkpoint_id"]
        if result.get("checkpoint_id") != expected_checkpoint_id:
            fail(
                "ledger checkpoint order does not match its planned case",
                f"{result_path}.checkpoint_id",
            )
        checkpoint_status = expect_enum(
            result.get("status"),
            f"{result_path}.status",
            CHECKPOINT_STATUS_VALUES,
        )
        evidence_ids = expect_id_list(
            result["evidence_ids"],
            f"{result_path}.evidence_ids",
            nonempty=checkpoint_status != "not-run",
        )
        if checkpoint_status in {"blocked", "not-run"} and not result.get("reason"):
            fail(
                f"{checkpoint_status} checkpoint requires reason",
                f"{result_path}.reason",
            )
        if "reason" in result:
            expect_string(result["reason"], f"{result_path}.reason")
        projected_action_results.extend(
            validate_checkpoint_execution_projection(
                execution_proof,
                proof_by_checkpoint,
                case_id=case["case_id"],
                checkpoint_id=expected_checkpoint_id,
                checkpoint_status=checkpoint_status,
                action_results=result["action_results"],
                evidence_ids=evidence_ids,
                source_kind=workflow_steps[
                    expected_checkpoint["workflow_step_id"]
                ]["source"]["kind"],
                path=result_path,
            )
        )
    projected_sequences = [row["sequence"] for row in projected_action_results]
    projected_action_ids = [row["action_id"] for row in projected_action_results]
    projected_result_ids = [row["result_id"] for row in projected_action_results]
    if (
        projected_sequences != sorted(projected_sequences)
        or len(projected_sequences) != len(set(projected_sequences))
        or len(projected_action_ids) != len(set(projected_action_ids))
        or len(projected_result_ids) != len(set(projected_result_ids))
    ):
        fail(
            "ledger checkpoint action results must preserve one unique browser queue order",
            f"{path}.checkpoint_results",
        )
