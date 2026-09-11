"""Receipt-bound specialist memory delivery feedback for learning-loop v2."""
from __future__ import annotations

from typing import Any, Mapping

from ..constants import SKILL_VERSION
from ..core import (
    canonical_json,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from .constants import (
    MEMORY_IMPACT_OUTCOMES,
    MEMORY_SCHEMA_VERSION,
    MEMORY_USE_OUTCOMES,
    MEMORY_VALIDATION_OUTCOMES,
)
from .feedback_comparison import (
    derive_feedback_evaluation,
    require_derived_feedback_evaluation,
)
from .console import console_authority_digest
from .delivery import (
    memory_delivery_bindings,
    memory_delivery_receipts_digest,
)
from .learning_summary import (
    disabled_memory_learning_summary as _disabled_learning_summary,
    finalize_memory_learning_summary,
    summarize_memory_learning,
    validate_mapper_learning_authority,
)
from .security import validate_memory_namespace

__all__ = [
    "build_memory_feedback",
    "finalize_memory_learning_summary",
    "memory_delivery_bindings",
    "memory_delivery_receipts_digest",
    "resolve_memory_learning",
    "summarize_memory_learning",
    "validate_memory_delivery_receipts",
    "validate_memory_feedback",
]

HANDOFF_VALIDATION_SCHEMA_VERSION = "browser-qa-validation/v1"


def validate_memory_delivery_receipts(
    value: Any,
    *,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    packet_index: dict[str, Any],
    path: str = "memory-delivery-receipts",
) -> dict[str, dict[str, Any]]:
    """Validate persisted specialist receipts against ledger and packet authority."""

    from ..orchestration.lineage import validate_execution_proof

    receipts = expect_object(value, path)
    index_by_assignment = {
        entry["assignment_id"]: entry for entry in packet_index["entries"]
    }
    sources_by_lineage: dict[str, dict[str, Any]] = {}
    for source in ledger["sources"]:
        lineage_id = source["attempt_lineage_id"]
        if lineage_id in sources_by_lineage:
            fail("ledger sources must have unique attempt lineages", f"{path}.{lineage_id}")
        sources_by_lineage[lineage_id] = source
    if set(receipts) != set(sources_by_lineage):
        fail(
            "validation receipts must exactly cover accepted ledger sources",
            path,
            details={
                "missing": sorted(set(sources_by_lineage) - set(receipts)),
                "unexpected": sorted(set(receipts) - set(sources_by_lineage)),
            },
        )

    validated: dict[str, dict[str, Any]] = {}
    for lineage_id, source in sorted(sources_by_lineage.items()):
        receipt_path = f"{path}.{lineage_id}"
        receipt = expect_object(receipts[lineage_id], receipt_path)
        expect_keys(
            receipt,
            receipt_path,
            required={
                "schema_version", "ok", "exit_code", "run_id", "assignment_id",
                "attempt_lineage_id", "source_agent_id", "skill_version",
                "plan_digest", "packet_digest", "handoff_digest",
                "execution_proof", "content_digest",
            },
            optional={"peer_insights_digest"},
        )
        if receipt["schema_version"] != HANDOFF_VALIDATION_SCHEMA_VERSION:
            fail("validation receipt schema version mismatch", f"{receipt_path}.schema_version")
        if expect_bool(receipt["ok"], f"{receipt_path}.ok") is not True:
            fail("memory delivery requires a successful validation receipt", f"{receipt_path}.ok")
        if expect_int(receipt["exit_code"], f"{receipt_path}.exit_code", minimum=0) != 0:
            fail("memory delivery requires a zero-exit validation receipt", f"{receipt_path}.exit_code")
        if receipt["skill_version"] != SKILL_VERSION:
            fail("validation receipt skill version mismatch", f"{receipt_path}.skill_version")
        for field in (
            "plan_digest",
            "packet_digest",
            "handoff_digest",
            "content_digest",
            *(("peer_insights_digest",) if "peer_insights_digest" in receipt else ()),
        ):
            expect_digest(receipt[field], f"{receipt_path}.{field}")
        execution_proof = validate_execution_proof(
            receipt["execution_proof"], f"{receipt_path}.execution_proof"
        )
        assignment_id = source["assignment_id"]
        index_entry = index_by_assignment.get(assignment_id)
        if index_entry is None:
            fail(
                "accepted ledger source has no persisted packet index entry",
                f"{receipt_path}.assignment_id",
            )
        expected = {
            "run_id": plan["run_id"],
            "assignment_id": assignment_id,
            "attempt_lineage_id": lineage_id,
            "source_agent_id": source["agent_id"],
            "plan_digest": document_digest(plan),
            "packet_digest": index_entry["packet_digest"],
            "handoff_digest": source["validation"]["handoff_digest"],
            "content_digest": source["validation"]["specialist_receipt_digest"],
        }
        for field, expected_value in expected.items():
            if receipt[field] != expected_value:
                fail(
                    f"validation receipt {field} does not match delivery authority",
                    f"{receipt_path}.{field}",
                )
        if source["validation"]["packet_digest"] != index_entry["packet_digest"]:
            fail(
                "ledger source packet digest does not match persisted delivery",
                f"ledger.sources.{lineage_id}.validation.packet_digest",
            )
        ledger_proof = source.get("execution_proof")
        if ledger_proof is None or canonical_json(ledger_proof) != canonical_json(
            execution_proof
        ):
            fail(
                "validation receipt execution proof does not match the ledger source",
                f"{receipt_path}.execution_proof",
            )
        if source["validation"].get("execution_proof_digest") != execution_proof[
            "content_digest"
        ]:
            fail(
                "ledger source does not consume the validation execution proof",
                f"ledger.sources.{lineage_id}.validation.execution_proof_digest",
            )
        verify_artifact_seal(receipt, receipt_path)
        validated[lineage_id] = receipt
    return validated


def validate_memory_feedback(
    value: Any,
    *,
    plan: dict[str, Any],
    memory_selection: dict[str, Any],
    packet_index: dict[str, Any],
    packets: Any,
    validation_receipts: Mapping[str, dict[str, Any]],
    ledger: dict[str, Any],
    console_authorities: Any = (),
    path: str = "memory-feedback",
) -> dict[str, Any]:
    """Validate exact feedback for every delivered packet case binding."""

    feedback = expect_object(value, path)
    expect_keys(
        feedback,
        path,
        required={
            "schema_version", "kind", "run_id", "namespace", "plan_digest",
            "selection_digest", "packet_index_digest",
            "validation_receipts_digest", "console_authority_digest",
            "entries", "content_digest",
        },
    )
    if (
        feedback["schema_version"] != MEMORY_SCHEMA_VERSION
        or feedback["kind"] != "memory-feedback"
    ):
        fail("expected a learning-loop v2 memory-feedback artifact", path)
    validate_memory_namespace(feedback["namespace"], f"{path}.namespace")
    for field in (
        "plan_digest", "selection_digest", "packet_index_digest",
        "validation_receipts_digest", "content_digest",
        "console_authority_digest",
    ):
        expect_digest(feedback[field], f"{path}.{field}")
    expected_top = {
        "run_id": plan["run_id"],
        "namespace": memory_selection["namespace"],
        "plan_digest": document_digest(plan),
        "selection_digest": memory_selection["content_digest"],
        "packet_index_digest": packet_index["content_digest"],
        "validation_receipts_digest": memory_delivery_receipts_digest(
            validation_receipts
        ),
        "console_authority_digest": console_authority_digest(
            console_authorities
        ),
    }
    for field, expected_value in expected_top.items():
        if canonical_json(feedback[field]) != canonical_json(expected_value):
            fail(
                f"memory feedback {field} does not match delivery authority",
                f"{path}.{field}",
            )

    expected_bindings = memory_delivery_bindings(packet_index, packets)
    expected_by_key = {
        (item["assignment_id"], item["case_id"], item["memory_id"]): item
        for item in expected_bindings
    }
    rows = expect_list(feedback["entries"], f"{path}.entries")
    seen: set[tuple[str, str, str]] = set()
    for index, raw in enumerate(rows):
        item_path = f"{path}.entries[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "assignment_id", "case_id", "memory_id", "record_digest",
                "packet_digest", "effect_id", "use", "validation", "impact",
                "attempt_ids", "checkpoint_ids", "evidence_ids", "comparison",
            },
        )
        assignment_id = expect_stable_id(
            item["assignment_id"], f"{item_path}.assignment_id"
        )
        case_id = expect_stable_id(item["case_id"], f"{item_path}.case_id")
        memory_id = expect_stable_id(item["memory_id"], f"{item_path}.memory_id")
        key = (assignment_id, case_id, memory_id)
        if key in seen:
            fail("memory feedback bindings must be unique", item_path)
        seen.add(key)
        delivered = expected_by_key.get(key)
        if delivered is None:
            fail("memory feedback references an undelivered binding", item_path)
        expect_stable_id(item["effect_id"], f"{item_path}.effect_id")
        for field in ("record_digest", "packet_digest", "effect_id"):
            if field != "effect_id":
                expect_digest(item[field], f"{item_path}.{field}")
            if item[field] != delivered[field]:
                fail(
                    f"memory feedback {field} does not match delivered bytes",
                    f"{item_path}.{field}",
                )
        use = expect_enum(item["use"], f"{item_path}.use", MEMORY_USE_OUTCOMES)
        validation = expect_enum(
            item["validation"],
            f"{item_path}.validation",
            MEMORY_VALIDATION_OUTCOMES,
        )
        impact = expect_enum(
            item["impact"], f"{item_path}.impact", MEMORY_IMPACT_OUTCOMES
        )
        attempt_ids = expect_id_list(item["attempt_ids"], f"{item_path}.attempt_ids")
        checkpoint_ids = expect_id_list(
            item["checkpoint_ids"], f"{item_path}.checkpoint_ids"
        )
        evidence_ids = expect_id_list(item["evidence_ids"], f"{item_path}.evidence_ids")
        for field, values in (
            ("attempt_ids", attempt_ids),
            ("checkpoint_ids", checkpoint_ids),
            ("evidence_ids", evidence_ids),
        ):
            if values != sorted(values):
                fail(f"memory feedback {field} must be sorted", f"{item_path}.{field}")
        if validation in {"confirmed", "contradicted"} and not (
            attempt_ids and checkpoint_ids and evidence_ids
        ):
            fail(
                "confirmed or contradicted feedback requires attempt, checkpoint, and evidence IDs",
                item_path,
            )
        if use == "not-exercised" and (
            validation != "not-evaluated"
            or impact != "none"
            or attempt_ids
            or checkpoint_ids
            or evidence_ids
        ):
            fail(
                "not-exercised feedback must be unevaluated, have no impact, and cite no execution",
                item_path,
            )
        require_derived_feedback_evaluation(
            item,
            plan=plan,
            ledger=ledger,
            packets=packets,
            console_authorities=console_authorities,
            path=item_path,
        )

    expected_keys = set(expected_by_key)
    if seen != expected_keys:
        fail(
            "memory feedback must cover every delivered binding exactly once",
            f"{path}.entries",
            details={
                "missing": [list(key) for key in sorted(expected_keys - seen)],
                "unexpected": [list(key) for key in sorted(seen - expected_keys)],
            },
        )
    if rows != sorted(
        rows,
        key=lambda item: (
            item["assignment_id"], item["case_id"], item["memory_id"]
        ),
    ):
        fail("memory feedback entries must be sorted", f"{path}.entries")
    verify_artifact_seal(feedback, path)
    return feedback


def build_memory_feedback(
    *,
    plan: dict[str, Any],
    memory_selection: dict[str, Any],
    packet_index: dict[str, Any],
    packets: Any,
    validation_receipts: Mapping[str, dict[str, Any]],
    ledger: dict[str, Any],
    console_authorities: Any = (),
) -> dict[str, Any]:
    """Derive every feedback field from persisted delivery and run authority."""

    validated_receipts = validate_memory_delivery_receipts(
        validation_receipts,
        plan=plan,
        ledger=ledger,
        packet_index=packet_index,
    )
    completed_entries = []
    for binding in memory_delivery_bindings(packet_index, packets):
        expected = derive_feedback_evaluation(
            plan=plan,
            ledger=ledger,
            packets=packets,
            assignment_id=binding["assignment_id"],
            case_id=binding["case_id"],
            memory_id=binding["memory_id"],
            console_authorities=console_authorities,
        )
        completed_entries.append({**binding, **expected})
    feedback = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-feedback",
            "run_id": plan["run_id"],
            "namespace": memory_selection["namespace"],
            "plan_digest": document_digest(plan),
            "selection_digest": memory_selection["content_digest"],
            "packet_index_digest": packet_index["content_digest"],
            "validation_receipts_digest": memory_delivery_receipts_digest(
                validated_receipts
            ),
            "console_authority_digest": console_authority_digest(
                console_authorities
            ),
            "entries": sorted(
                completed_entries,
                key=lambda item: (
                    item["assignment_id"], item["case_id"], item["memory_id"]
                ),
            ),
        }
    )
    return validate_memory_feedback(
        feedback,
        plan=plan,
        memory_selection=memory_selection,
        packet_index=packet_index,
        packets=packets,
        validation_receipts=validated_receipts,
        ledger=ledger,
        console_authorities=console_authorities,
    )


def resolve_memory_learning(
    *,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    memory_selection: dict[str, Any] | None,
    agent_packet_index: dict[str, Any] | None,
    agent_packets: Any | None,
    handoff_validation_receipts: dict[str, dict[str, Any]] | None,
    memory_feedback: dict[str, Any] | None,
    mapper_execution_authority: Mapping[str, Any] | None = None,
    console_authorities: Any = (),
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Validate persisted learning authority and return its exact summary."""

    if memory_selection is None:
        return _disabled_learning_summary(), None
    required_delivery = {
        "agent-packet-index": agent_packet_index,
        "agent-packets": agent_packets,
        "handoff-validation-receipts": handoff_validation_receipts,
        "memory-feedback": memory_feedback,
    }
    missing_delivery = [
        name for name, value in required_delivery.items() if value is None
    ]
    if missing_delivery:
        fail(
            "memory-enabled finalization requires persisted delivery and feedback authority",
            "learning:$",
            details=missing_delivery,
        )
    assert agent_packet_index is not None
    assert agent_packets is not None
    assert handoff_validation_receipts is not None
    assert memory_feedback is not None

    # Keep the planning dependency lazy so public memory imports remain acyclic.
    from ..planning.routing import validate_persisted_agent_packets

    persisted_packet_set = validate_persisted_agent_packets(
        plan,
        agent_packet_index,
        agent_packets,
        memory_selection=memory_selection,
    )
    validated_receipts = validate_memory_delivery_receipts(
        handoff_validation_receipts,
        plan=plan,
        ledger=ledger,
        packet_index=agent_packet_index,
    )
    validated_feedback = validate_memory_feedback(
        memory_feedback,
        plan=plan,
        memory_selection=memory_selection,
        packet_index=agent_packet_index,
        packets=persisted_packet_set,
        validation_receipts=validated_receipts,
        ledger=ledger,
        console_authorities=console_authorities,
    )
    mapper_validation = validate_mapper_learning_authority(
        mapper_execution_authority,
        plan=plan,
    )
    learning = summarize_memory_learning(
        memory_selection=memory_selection,
        packet_index=agent_packet_index,
        packets=persisted_packet_set,
        validation_receipts=validated_receipts,
        feedback=validated_feedback,
        mapper_validation=mapper_validation,
    )
    return learning, persisted_packet_set
