"""Deterministic handoff validation receipts and Lead acceptance."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, Mapping

from ..constants import SKILL_VERSION
from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    document_digest,
    expect_bool,
    expect_digest,
    expect_int,
    expect_keys,
    expect_object,
    expect_stable_id,
    fail,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from .handoff import validate_handoff
from ..planning.routing import validate_agent_packet
from ..orchestration.lineage import (
    derive_handoff_execution_proof,
    validate_execution_proof,
)

VALIDATION_SCHEMA_VERSION = "browser-qa-validation/v1"

__all__ = [
    "AcceptedHandoffs",
    "build_handoff_validation_receipt",
    "handoff_assignment_id",
    "load_handoff_validation_receipts",
    "validate_handoff_validation_receipt",
    "validated_handoff_tips",
]


class AcceptedHandoffs(list[tuple[str, dict[str, Any]]]):
    """List-compatible authority carrying receipts and orchestration proof."""

    def __init__(
        self,
        values: Iterable[tuple[str, dict[str, Any]]],
        validation_receipts: Mapping[str, dict[str, Any]],
        orchestration_state: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(values)
        self.validation_receipts = dict(validation_receipts)
        self.orchestration_state = orchestration_state
        self.referral_results: list[dict[str, Any]] = []
        self.referral_summary: dict[str, Any] | None = None


def handoff_assignment_id(handoff: dict[str, Any]) -> str:
    """Resolve the planned packet assignment independently of its executor."""

    return handoff.get("execution_authority", {}).get(
        "assignment_id", handoff["source"]["agent_id"]
    )


def load_handoff_validation_receipts(
    run_dir: Path,
    plan: dict[str, Any],
    handoffs: list[tuple[str, dict[str, Any]]],
    orchestration_state: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    """Load packet-bound specialist receipts for the exact handoff tips."""

    receipts_dir = run_dir / "orchestration" / "handoff-validations"
    expected_paths: set[Path] = set()
    receipts: dict[str, dict[str, Any]] = {}
    lineage_ids = [handoff["attempt_lineage_id"] for _, handoff in handoffs]
    duplicate_lineages = sorted(
        {lineage_id for lineage_id in lineage_ids if lineage_ids.count(lineage_id) > 1}
    )
    if duplicate_lineages:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "DUPLICATE_HANDOFF_LINEAGE",
            "merge accepts exactly one effective handoff tip per attempt lineage",
            details=duplicate_lineages,
        )
    for filename, handoff in handoffs:
        lineage_id = handoff["attempt_lineage_id"]
        assignment_id = handoff_assignment_id(handoff)
        packet_path = run_dir / "packets" / assignment_id / "packet.json"
        packet = validate_agent_packet(
            read_json(packet_path),
            plan,
            expected_assignment_id=assignment_id,
            path=f"packet:{assignment_id}:$",
        )
        if packet["content_digest"] != handoff["packet_digest"]:
            fail(
                "handoff packet_digest does not match its physical assignment packet",
                f"{filename}:$.packet_digest",
            )
        if packet["attempt_lineage_id"] != lineage_id:
            fail(
                "handoff attempt lineage does not match its physical assignment packet",
                f"{filename}:$.attempt_lineage_id",
            )
        receipt_path = receipts_dir / f"{lineage_id}.specialist.json"
        expected_paths.add(receipt_path)
        if not receipt_path.is_file():
            raise HarnessError(
                EXIT_VALIDATION,
                "HANDOFF_VALIDATION_RECEIPT_MISSING",
                "specialist handoff validation receipt is missing",
                path=str(receipt_path),
                details={"attempt_lineage_id": lineage_id},
            )
        receipt = validate_handoff_validation_receipt(
            read_json(receipt_path),
            plan,
            handoff,
            f"{receipt_path.name}:$",
            orchestration_state=orchestration_state,
        )
        receipts[lineage_id] = receipt
    if receipts_dir.is_dir():
        actual_paths = {
            path
            for path in receipts_dir.iterdir()
            if path.is_file() and path.name.endswith(".specialist.json")
        }
        unexpected = sorted(path.name for path in actual_paths - expected_paths)
        if unexpected:
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "UNEXPECTED_HANDOFF_VALIDATION_RECEIPT",
                "validation receipts exist for handoffs outside the accepted tip set",
                details=unexpected,
            )
    return receipts


def build_handoff_validation_receipt(
    plan: dict[str, Any],
    handoff: dict[str, Any],
    *,
    orchestration_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build deterministic proof emitted by successful handoff validation."""

    if "execution_authority" in handoff and orchestration_state is None:
        fail(
            "Lead takeover validation requires the bound orchestration state",
            "handoff:$.execution_authority.orchestration_state_digest",
        )
    validated = validate_handoff(
        handoff, plan, "handoff:$", orchestration_state=orchestration_state
    )
    source_agent_id = validated["source"]["agent_id"]
    receipt = {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "ok": True,
        "exit_code": 0,
        "run_id": validated["run_id"],
        "assignment_id": handoff_assignment_id(validated),
        "attempt_lineage_id": validated["attempt_lineage_id"],
        "source_agent_id": source_agent_id,
        "skill_version": SKILL_VERSION,
        "plan_digest": document_digest(plan),
        "packet_digest": validated["packet_digest"],
        "handoff_digest": document_digest(validated),
    }
    if orchestration_state is not None:
        receipt["execution_proof"] = derive_handoff_execution_proof(
            orchestration_state,
            plan,
            attempt_lineage_id=validated["attempt_lineage_id"],
            assignment_id=handoff_assignment_id(validated),
            source_agent_id=source_agent_id,
            path="handoff:$.execution_proof",
        )
    if "peer_insights_digest" in validated:
        receipt["peer_insights_digest"] = validated["peer_insights_digest"]
    return seal_artifact(receipt)


def validate_handoff_validation_receipt(
    value: Any,
    plan: dict[str, Any],
    handoff: dict[str, Any],
    path: str = "$",
    *,
    orchestration_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Verify specialist proof against the exact handoff and current authority."""

    if "execution_authority" in handoff and orchestration_state is None:
        fail(
            "Lead takeover receipt verification requires the bound orchestration state",
            f"{path}.handoff_digest",
        )
    receipt = expect_object(value, path)
    expect_keys(
        receipt,
        path,
        required={
            "schema_version", "ok", "exit_code", "run_id", "assignment_id",
            "attempt_lineage_id", "source_agent_id", "skill_version",
            "plan_digest", "packet_digest", "handoff_digest", "content_digest",
        },
        optional={"peer_insights_digest", "execution_proof"},
    )
    if receipt["schema_version"] != VALIDATION_SCHEMA_VERSION:
        fail(f"schema_version must be {VALIDATION_SCHEMA_VERSION}", f"{path}.schema_version")
    if expect_bool(receipt["ok"], f"{path}.ok") is not True:
        fail("successful validation receipt requires ok: true", f"{path}.ok")
    if expect_int(receipt["exit_code"], f"{path}.exit_code", minimum=0) != 0:
        fail("successful validation receipt requires exit_code: 0", f"{path}.exit_code")
    validated = validate_handoff(
        handoff, plan, "handoff:$", orchestration_state=orchestration_state
    )
    expected = {
        "run_id": validated["run_id"],
        "assignment_id": handoff_assignment_id(validated),
        "attempt_lineage_id": validated["attempt_lineage_id"],
        "source_agent_id": validated["source"]["agent_id"],
        "skill_version": SKILL_VERSION,
        "plan_digest": document_digest(plan),
        "packet_digest": validated["packet_digest"],
        "handoff_digest": document_digest(validated),
    }
    proof = None
    if "execution_proof" in receipt:
        proof = validate_execution_proof(
            receipt["execution_proof"], f"{path}.execution_proof"
        )
        proof_bindings = {
            "run_id": validated["run_id"],
            "plan_digest": document_digest(plan),
            "assignment_id": handoff_assignment_id(validated),
            "attempt_lineage_id": validated["attempt_lineage_id"],
            "executor_agent_id": validated["source"]["agent_id"],
        }
        for field, expected_value in proof_bindings.items():
            if proof[field] != expected_value:
                fail(
                    f"execution proof {field} does not match handoff authority",
                    f"{path}.execution_proof.{field}",
                )
    if orchestration_state is not None:
        if proof is None:
            fail(
                "orchestration-bound validation receipt requires execution proof",
                f"{path}.execution_proof",
            )
        derived_proof = derive_handoff_execution_proof(
            orchestration_state,
            plan,
            attempt_lineage_id=validated["attempt_lineage_id"],
            assignment_id=handoff_assignment_id(validated),
            source_agent_id=validated["source"]["agent_id"],
            path=f"{path}.execution_proof",
        )
        if canonical_json(proof) != canonical_json(derived_proof):
            fail(
                "validation receipt execution proof does not match orchestration results",
                f"{path}.execution_proof",
            )
    if "peer_insights_digest" in validated:
        expected["peer_insights_digest"] = validated["peer_insights_digest"]
    elif "peer_insights_digest" in receipt:
        fail(
            "validation receipt cannot claim peer insights absent from its handoff",
            f"{path}.peer_insights_digest",
        )
    for field, expected_value in expected.items():
        if receipt.get(field) != expected_value:
            fail(
                f"validation receipt {field} does not match its authority",
                f"{path}.{field}",
                details={"expected": expected_value, "received": receipt.get(field)},
            )
    for field in ("assignment_id", "attempt_lineage_id", "source_agent_id"):
        expect_stable_id(receipt[field], f"{path}.{field}")
    for field in (
        "plan_digest",
        "packet_digest",
        "handoff_digest",
        *(
            ("peer_insights_digest",)
            if "peer_insights_digest" in receipt
            else ()
        ),
    ):
        expect_digest(receipt[field], f"{path}.{field}")
    verify_artifact_seal(receipt, path)
    return receipt


def validated_handoff_tips(
    plan: dict[str, Any],
    handoffs: list[tuple[str, dict[str, Any]]],
    validation_receipts: Mapping[str, dict[str, Any]],
    orchestration_state: dict[str, Any] | None = None,
) -> tuple[list[tuple[str, dict[str, Any]]], dict[str, dict[str, Any]]]:
    """Revalidate and accept exactly one receipt-bound tip per lineage."""

    if (
        orchestration_state is None
        and any("execution_authority" in handoff for _, handoff in handoffs)
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "TAKEOVER_ORCHESTRATION_STATE_REQUIRED",
            "Lead merge requires the orchestration state bound by the takeover handoff",
        )
    lineage_ids = [handoff["attempt_lineage_id"] for _, handoff in handoffs]
    duplicates = sorted({item for item in lineage_ids if lineage_ids.count(item) > 1})
    if duplicates:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "DUPLICATE_HANDOFF_LINEAGE",
            "merge accepts exactly one effective handoff tip per attempt lineage",
            details=duplicates,
        )
    validated: list[tuple[str, dict[str, Any]]] = []
    acceptance_by_file: dict[str, dict[str, Any]] = {}
    for filename, raw_handoff in handoffs:
        handoff = validate_handoff(
            raw_handoff, plan, f"{filename}:$", orchestration_state=orchestration_state
        )
        lineage_id = handoff["attempt_lineage_id"]
        raw_receipt = validation_receipts.get(lineage_id)
        if raw_receipt is None:
            raise HarnessError(
                EXIT_VALIDATION,
                "HANDOFF_VALIDATION_RECEIPT_MISSING",
                "Lead merge requires the specialist validator receipt",
                details={"attempt_lineage_id": lineage_id},
            )
        receipt = validate_handoff_validation_receipt(
            raw_receipt,
            plan,
            handoff,
            f"receipt:{lineage_id}:$",
            orchestration_state=orchestration_state,
        )
        validated.append((filename, handoff))
        acceptance_by_file[filename] = {
            "handoff_digest": document_digest(handoff),
            "packet_digest": handoff["packet_digest"],
            "specialist_receipt_digest": receipt["content_digest"],
            "lead_status": "passed",
            **(
                {
                    "execution_proof_digest": receipt["execution_proof"][
                        "content_digest"
                    ]
                }
                if "execution_proof" in receipt
                else {}
            ),
        }
    unexpected = sorted(set(validation_receipts) - set(lineage_ids))
    if unexpected:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "UNEXPECTED_HANDOFF_VALIDATION_RECEIPT",
            "validation receipts exist for handoffs outside the accepted tip set",
            details=unexpected,
        )
    return validated, acceptance_by_file
