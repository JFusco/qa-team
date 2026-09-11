"""Validation of canonical ledger source and takeover attribution."""
from __future__ import annotations

from typing import Any

from ..core import (
    MODEL_REASONING_EFFORTS,
    expect_digest,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
)
from ..orchestration.lineage import (
    validate_execution_proof,
    validate_lead_takeover_authority,
)

__all__ = ["validate_ledger_sources"]


def validate_ledger_sources(
    raw_sources: Any,
    assignments_by_agent: dict[str, dict[str, Any]],
    path: str,
) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Validate packet assignment separately from the actual handoff executor."""

    validated: dict[tuple[str, str, str], dict[str, Any]] = {}
    for source_index, raw_source in enumerate(expect_list(raw_sources, f"{path}.sources")):
        source_path = f"{path}.sources[{source_index}]"
        source = expect_object(raw_source, source_path)
        expect_keys(
            source,
            source_path,
            required={
                "file", "agent_id", "assignment_id", "attempt_lineage_id",
                "model", "reasoning_effort", "roles", "validation",
            },
            optional={
                "execution_authority",
                "lineage_authority",
                "execution_proof",
            },
        )
        expect_string(source["file"], f"{source_path}.file")
        agent_id = expect_stable_id(source["agent_id"], f"{source_path}.agent_id")
        assignment_id = expect_stable_id(
            source["assignment_id"], f"{source_path}.assignment_id"
        )
        lineage_id = expect_stable_id(
            source["attempt_lineage_id"], f"{source_path}.attempt_lineage_id"
        )
        assignment = assignments_by_agent.get(assignment_id)
        if assignment is None or source["roles"] != assignment["roles"]:
            fail("ledger source does not match a planned assignment", source_path)
        takeover = source.get("execution_authority")
        if agent_id == assignment_id:
            if takeover is not None or any(
                source[field] != assignment[field]
                for field in ("model", "reasoning_effort")
            ):
                fail("planned specialist ledger source has invalid authority", source_path)
        else:
            if takeover is None:
                fail("unplanned handoff executor requires Lead takeover authority", source_path)
            validate_lead_takeover_authority(
                takeover,
                run_id="ledger-validation",
                attempt_lineage_id=lineage_id,
                source_agent_id=agent_id,
                path=f"{source_path}.execution_authority",
            )
            if takeover["assignment_id"] != assignment_id:
                fail("Lead takeover authority names a different assignment", source_path)
            model = expect_enum(
                source["model"], f"{source_path}.model", set(MODEL_REASONING_EFFORTS)
            )
            effort = expect_string(
                source["reasoning_effort"], f"{source_path}.reasoning_effort"
            )
            if effort not in MODEL_REASONING_EFFORTS[model]:
                fail("Lead takeover source model and reasoning effort are incompatible", source_path)
        proof = expect_object(source["validation"], f"{source_path}.validation")
        expect_keys(
            proof,
            f"{source_path}.validation",
            required={
                "handoff_digest", "packet_digest", "specialist_receipt_digest",
                "lead_status",
            },
            optional={"execution_proof_digest"},
        )
        for field in ("handoff_digest", "packet_digest", "specialist_receipt_digest"):
            expect_digest(proof[field], f"{source_path}.validation.{field}")
        if proof["lead_status"] != "passed":
            fail("ledger sources require passed Lead validation", f"{source_path}.validation.lead_status")
        execution_proof = source.get("execution_proof")
        if (execution_proof is None) != ("execution_proof_digest" not in proof):
            fail(
                "ledger execution proof and validation digest must be present together",
                source_path,
            )
        if execution_proof is not None:
            execution_proof = validate_execution_proof(
                execution_proof, f"{source_path}.execution_proof"
            )
            expect_digest(
                proof["execution_proof_digest"],
                f"{source_path}.validation.execution_proof_digest",
            )
            if proof["execution_proof_digest"] != execution_proof["content_digest"]:
                fail(
                    "ledger validation does not bind its execution proof",
                    f"{source_path}.validation.execution_proof_digest",
                )
            expected_proof_bindings = {
                "assignment_id": assignment_id,
                "attempt_lineage_id": lineage_id,
                "executor_agent_id": agent_id,
            }
            for field, expected in expected_proof_bindings.items():
                if execution_proof[field] != expected:
                    fail(
                        "ledger execution proof does not match its source",
                        f"{source_path}.execution_proof.{field}",
                    )
        lineage_authority = source.get("lineage_authority")
        if lineage_authority is not None and execution_proof is None:
            fail(
                "orchestration-bound ledger source requires execution proof",
                f"{source_path}.execution_proof",
            )
        if lineage_authority is not None:
            authority = expect_object(
                lineage_authority, f"{source_path}.lineage_authority"
            )
            expect_keys(
                authority,
                f"{source_path}.lineage_authority",
                required={
                    "assignment_id", "attempt_lineage_id", "executor_agent_id",
                    "executor_role", "segment_id", "browser_resource_id", "claim_id",
                    "lease_generation", "handoff_tip_id", "cleanup_artifact_id",
                    "orchestration_state_digest",
                },
            )
            for field in (
                "assignment_id", "attempt_lineage_id", "executor_agent_id", "segment_id",
                "browser_resource_id", "claim_id", "handoff_tip_id", "cleanup_artifact_id",
            ):
                expect_stable_id(authority[field], f"{source_path}.lineage_authority.{field}")
            expect_enum(
                authority["executor_role"],
                f"{source_path}.lineage_authority.executor_role",
                {"specialist", "lead"},
            )
            expect_int(
                authority["lease_generation"],
                f"{source_path}.lineage_authority.lease_generation",
                minimum=1,
            )
            expect_digest(
                authority["orchestration_state_digest"],
                f"{source_path}.lineage_authority.orchestration_state_digest",
            )
            expected_authority = {
                "assignment_id": assignment_id,
                "attempt_lineage_id": lineage_id,
                "executor_agent_id": agent_id,
            }
            for field, expected in expected_authority.items():
                if authority[field] != expected:
                    fail(
                        "ledger lineage authority does not match its source",
                        f"{source_path}.lineage_authority.{field}",
                    )
        key = (agent_id, assignment_id, lineage_id)
        if key in validated:
            fail("duplicate ledger source authority", source_path)
        validated[key] = source
    return validated
