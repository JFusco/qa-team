"""Deterministic specialist memory delivery projection and validation."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..core import (
    canonical_json,
    document_digest,
    expect_bool,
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
from .artifacts import validate_memory_artifact
from .constants import SELECTOR_FIELDS, SPECIALIST_PACKET_MAX_BYTES
from .effects import (
    MEMORY_EFFECT_FIELDS,
    memory_effect_for_binding,
    validate_memory_effect,
)
from .records import validate_memory_record
from .security import validate_memory_namespace

__all__ = [
    "memory_delivery_bindings",
    "memory_delivery_receipts_digest",
    "packet_rows",
    "project_memory_delivery",
    "validate_packet_memory",
]


def packet_rows(packets: Any, path: str = "packets") -> list[dict[str, Any]]:
    """Normalize the persisted specialist packet set without inventing rows."""

    raw_rows = packets.get("packets") if isinstance(packets, dict) else packets
    return [
        expect_object(row, f"{path}[{index}]")
        for index, row in enumerate(expect_list(raw_rows, path))
    ]


def memory_delivery_bindings(
    packet_index: Mapping[str, Any], packets: Any
) -> list[dict[str, Any]]:
    """Return the exact structured bindings physically carried by packet bytes."""

    packet_digest_by_assignment = {
        entry["assignment_id"]: entry["packet_digest"]
        for entry in packet_index["entries"]
    }
    delivered: list[dict[str, str]] = []
    for packet in packet_rows(packets):
        memory = packet.get("memory")
        if memory is None:
            continue
        record_digest_by_id = {
            row["memory_id"]: row["record"]["content_digest"]
            for row in memory["records"]
        }
        for binding in memory["bindings"]:
            delivered.append(
                {
                    "assignment_id": packet["assignment_id"],
                    "case_id": binding["case_id"],
                    "memory_id": binding["memory_id"],
                    "record_digest": record_digest_by_id[binding["memory_id"]],
                    "packet_digest": packet_digest_by_assignment[
                        packet["assignment_id"]
                    ],
                    "effect_id": binding["effect_id"],
                }
            )
    return sorted(
        delivered,
        key=lambda item: (
            item["assignment_id"], item["case_id"], item["memory_id"]
        ),
    )


def memory_delivery_receipts_digest(
    receipts: Mapping[str, dict[str, Any]],
) -> str:
    """Bind the exact accepted specialist validation-receipt set."""

    return document_digest(
        [
            {
                "attempt_lineage_id": lineage_id,
                "receipt_digest": receipt["content_digest"],
            }
            for lineage_id, receipt in sorted(receipts.items())
        ]
    )


def project_memory_delivery(
    memory_selection: dict[str, Any] | None,
    plan: dict[str, Any],
    case_ids: list[str],
    *,
    execution_queue: Mapping[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Project one assignment's compact, binding-aware memory envelope."""

    if memory_selection is None:
        return None
    selection = validate_memory_artifact(
        dict(memory_selection), "memory-selection", plan=plan
    )
    if selection.get("run_id") != plan["run_id"]:
        fail(
            "memory selection run_id does not match plan",
            "memory-selection:$.run_id",
        )
    if selection.get("plan_digest") != document_digest(plan):
        fail(
            "memory selection is bound to a different plan",
            "memory-selection:$.plan_digest",
        )
    selected_cases = [
        row
        for row in selection.get("selections", [])
        if row.get("case_id") in set(case_ids) and row.get("memories")
    ]

    # Case projections can score the same record differently. Store its sealed
    # body once and keep every case-specific routing fact on the binding.
    records_by_id: dict[str, dict[str, Any]] = {}
    bindings_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for row in selected_cases:
        case_id = row["case_id"]
        for match in row["memories"]:
            record = match["record"]
            memory_id = record["memory_id"]
            previous = records_by_id.get(memory_id)
            if previous is not None and canonical_json(previous) != canonical_json(record):
                fail(
                    "the same memory ID has inconsistent record content",
                    "memory-selection:$.selections",
                    details={"memory_id": memory_id},
                )
            records_by_id[memory_id] = record
            effect = memory_effect_for_binding(
                plan,
                case_id,
                record,
                execution_queue=execution_queue,
            )
            binding = {
                "case_id": case_id,
                "memory_id": memory_id,
                "rank": match["rank"],
                "score": match["score"],
                "qualification": match["qualification"],
                "matched_selectors": match["matched_selectors"],
                **effect,
            }
            key = (case_id, memory_id)
            previous_binding = bindings_by_key.get(key)
            if (
                previous_binding is not None
                and canonical_json(previous_binding) != canonical_json(binding)
            ):
                fail(
                    "the same case and memory ID have inconsistent binding content",
                    "memory-selection:$.selections",
                    details={"case_id": case_id, "memory_id": memory_id},
                )
            bindings_by_key[key] = binding

    bindings_by_record = {
        memory_id: sorted(
            [
                binding
                for (_, bound_memory_id), binding in bindings_by_key.items()
                if bound_memory_id == memory_id
            ],
            key=lambda item: (item["case_id"], item["memory_id"]),
        )
        for memory_id in records_by_id
    }
    rank_by_record = {
        memory_id: min(binding["rank"] for binding in bindings)
        for memory_id, bindings in bindings_by_record.items()
    }
    kept_ids = set(records_by_id)
    omitted_ids: list[str] = []

    def omission_payload(*, digest_only: bool = False) -> dict[str, Any]:
        descriptors = [
            {
                "memory_id": memory_id,
                "rank": rank_by_record[memory_id],
                "binding_count": len(bindings_by_record[memory_id]),
                "bindings_digest": document_digest(bindings_by_record[memory_id]),
            }
            for memory_id in sorted(
                omitted_ids,
                key=lambda item: (rank_by_record[item], item),
            )
        ]
        return {
            "reason": "packet-byte-limit" if descriptors else "none",
            "detail_status": (
                "digest-only" if digest_only and descriptors else "complete"
            ),
            "record_count": len(descriptors),
            "binding_count": sum(item["binding_count"] for item in descriptors),
            "records_digest": document_digest(descriptors),
            "records": [] if digest_only else descriptors,
        }

    def render_projection(*, digest_only_omissions: bool = False) -> dict[str, Any]:
        ordered_ids = sorted(
            kept_ids,
            key=lambda item: (rank_by_record[item], item),
        )
        return {
            "selection_digest": selection["content_digest"],
            "namespace": selection["namespace"],
            "authority": "advisory-only",
            "satisfies_current_run_evidence": False,
            "records": [
                {
                    "memory_id": memory_id,
                    "rank": rank_by_record[memory_id],
                    "record": records_by_id[memory_id],
                }
                for memory_id in ordered_ids
            ],
            "bindings": sorted(
                [
                    binding
                    for memory_id in ordered_ids
                    for binding in bindings_by_record[memory_id]
                ],
                key=lambda item: (item["case_id"], item["memory_id"]),
            ),
            "omissions": omission_payload(digest_only=digest_only_omissions),
        }

    projection = render_projection()
    while (
        len(canonical_json(projection).encode("utf-8"))
        > SPECIALIST_PACKET_MAX_BYTES
        and kept_ids
    ):
        # Rank 1 is strongest. The largest rank is removed first, with a stable
        # memory-ID tiebreak, until the canonical envelope fits.
        removed = max(
            kept_ids,
            key=lambda item: (rank_by_record[item], item),
        )
        kept_ids.remove(removed)
        omitted_ids.append(removed)
        projection = render_projection()

    # This digest-only last resort keeps projection total for future larger
    # selections without losing exact omission counts and the aggregate digest.
    if (
        len(canonical_json(projection).encode("utf-8"))
        > SPECIALIST_PACKET_MAX_BYTES
    ):
        projection = render_projection(digest_only_omissions=True)
    return projection


def _validate_packet_records(
    value: Any, path: str
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    rows = expect_list(value, path)
    records_by_id: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(rows):
        item_path = f"{path}[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"memory_id", "rank", "record"})
        memory_id = expect_stable_id(item["memory_id"], f"{item_path}.memory_id")
        if memory_id in records_by_id:
            fail("packet memory records must be unique", f"{item_path}.memory_id")
        expect_int(item["rank"], f"{item_path}.rank", minimum=1)
        record = validate_memory_record(item["record"], f"{item_path}.record")
        if record["memory_id"] != memory_id:
            fail("packet memory identity does not match its record", item_path)
        records_by_id[memory_id] = item
    if rows != sorted(rows, key=lambda item: (item["rank"], item["memory_id"])):
        fail("packet memory records must preserve deterministic rank order", path)
    return rows, records_by_id


def _validate_packet_bindings(
    value: Any,
    *,
    records_by_id: dict[str, dict[str, Any]],
    case_ids: list[str],
    assignment_id: str | None,
    plan_digest: str | None,
    path: str,
) -> list[dict[str, Any]]:
    rows = expect_list(value, path)
    binding_keys: set[tuple[str, str]] = set()
    for index, raw in enumerate(rows):
        item_path = f"{path}[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "case_id", "memory_id", "rank", "score", "qualification",
                "matched_selectors", *MEMORY_EFFECT_FIELDS,
            },
        )
        case_id = expect_stable_id(item["case_id"], f"{item_path}.case_id")
        memory_id = expect_stable_id(item["memory_id"], f"{item_path}.memory_id")
        key = (case_id, memory_id)
        if key in binding_keys:
            fail("packet memory bindings must be unique", item_path)
        binding_keys.add(key)
        if case_id not in case_ids:
            fail("packet memory binding targets an unassigned case", f"{item_path}.case_id")
        if memory_id not in records_by_id:
            fail(
                "packet memory binding references an undelivered record",
                f"{item_path}.memory_id",
            )
        effect = validate_memory_effect(
            {field: item[field] for field in MEMORY_EFFECT_FIELDS},
            f"{item_path}.effect",
        )
        if effect["case_id"] != case_id or effect["memory_id"] != memory_id:
            fail("packet memory effect targets a different binding", item_path)
        if effect["record_digest"] != records_by_id[memory_id]["record"][
            "content_digest"
        ]:
            fail(
                "packet memory effect record digest differs from delivered bytes",
                f"{item_path}.record_digest",
            )
        if assignment_id is not None and effect["assignment_id"] != assignment_id:
            fail(
                "packet memory effect belongs to a different assignment",
                f"{item_path}.assignment_id",
            )
        if plan_digest is not None and effect["plan_digest"] != plan_digest:
            fail(
                "packet memory effect belongs to a different plan",
                f"{item_path}.plan_digest",
            )
        expect_int(item["rank"], f"{item_path}.rank", minimum=1)
        score = expect_int(item["score"], f"{item_path}.score", minimum=0)
        if score > 10_000:
            fail(
                "packet memory binding score exceeds the canonical maximum",
                f"{item_path}.score",
            )
        expect_enum(
            item["qualification"],
            f"{item_path}.qualification",
            {"exact", "corroborated", "mapper-fallback"},
        )
        matched = expect_list(
            item["matched_selectors"],
            f"{item_path}.matched_selectors",
            nonempty=True,
        )
        for offset, selector in enumerate(matched):
            expect_string(selector, f"{item_path}.matched_selectors[{offset}]")
        if matched != sorted(set(matched)) or any(
            selector not in SELECTOR_FIELDS for selector in matched
        ):
            fail(
                "packet binding matched selectors must be canonical",
                f"{item_path}.matched_selectors",
            )
    if rows != sorted(rows, key=lambda item: (item["case_id"], item["memory_id"])):
        fail("packet memory bindings must be sorted", path)
    if set(records_by_id) != {memory_id for _, memory_id in binding_keys}:
        fail("every packet memory record requires a case binding", path)
    return rows


def _validate_omissions(
    value: Any,
    *,
    delivered_memory_ids: set[str],
    path: str,
) -> dict[str, Any]:
    omissions = expect_object(value, path)
    expect_keys(
        omissions,
        path,
        required={
            "reason", "detail_status", "record_count", "binding_count",
            "records_digest", "records",
        },
    )
    if omissions["reason"] not in {"none", "packet-byte-limit"}:
        fail("unexpected packet-memory omission reason", f"{path}.reason")
    if omissions["detail_status"] not in {"complete", "digest-only"}:
        fail("unexpected packet-memory omission detail status", f"{path}.detail_status")
    record_count = expect_int(
        omissions["record_count"], f"{path}.record_count", minimum=0
    )
    binding_count = expect_int(
        omissions["binding_count"], f"{path}.binding_count", minimum=0
    )
    expect_digest(omissions["records_digest"], f"{path}.records_digest")
    rows = expect_list(omissions["records"], f"{path}.records")
    omitted_ids: set[str] = set()
    binding_total = 0
    for index, raw in enumerate(rows):
        item_path = f"{path}.records[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"memory_id", "rank", "binding_count", "bindings_digest"},
        )
        memory_id = expect_stable_id(item["memory_id"], f"{item_path}.memory_id")
        if memory_id in omitted_ids or memory_id in delivered_memory_ids:
            fail("omitted memory IDs must be unique and undelivered", f"{item_path}.memory_id")
        omitted_ids.add(memory_id)
        expect_int(item["rank"], f"{item_path}.rank", minimum=1)
        binding_total += expect_int(
            item["binding_count"], f"{item_path}.binding_count", minimum=1
        )
        expect_digest(item["bindings_digest"], f"{item_path}.bindings_digest")
    if rows != sorted(rows, key=lambda item: (item["rank"], item["memory_id"])):
        fail("packet-memory omissions must be sorted", f"{path}.records")
    if omissions["detail_status"] == "complete":
        if len(rows) != record_count or binding_total != binding_count:
            fail("packet-memory omission totals are inconsistent", path)
        if omissions["records_digest"] != document_digest(rows):
            fail("packet-memory omission digest is inconsistent", f"{path}.records_digest")
    elif rows:
        fail("digest-only packet-memory omissions cannot expose partial rows", f"{path}.records")
    if bool(record_count) != (omissions["reason"] == "packet-byte-limit"):
        fail("packet-memory omission reason is inconsistent", f"{path}.reason")
    if record_count == 0 and binding_count != 0:
        fail("packet-memory omission totals are inconsistent", f"{path}.binding_count")
    return omissions


def validate_packet_memory(
    value: Any,
    *,
    case_ids: list[str],
    path: str,
    assignment_id: str | None = None,
    plan_digest: str | None = None,
) -> dict[str, Any]:
    """Validate one specialist's normalized, byte-bounded memory envelope."""

    memory = expect_object(value, path)
    expect_keys(
        memory,
        path,
        required={
            "selection_digest", "namespace", "authority",
            "satisfies_current_run_evidence", "records", "bindings", "omissions",
        },
    )
    expect_digest(memory["selection_digest"], f"{path}.selection_digest")
    validate_memory_namespace(memory["namespace"], f"{path}.namespace")
    if memory["authority"] != "advisory-only":
        fail("packet memory must remain advisory", f"{path}.authority")
    if expect_bool(
        memory["satisfies_current_run_evidence"],
        f"{path}.satisfies_current_run_evidence",
    ):
        fail(
            "packet memory cannot satisfy current-run evidence",
            f"{path}.satisfies_current_run_evidence",
        )
    record_rows, records_by_id = _validate_packet_records(
        memory["records"], f"{path}.records"
    )
    binding_rows = _validate_packet_bindings(
        memory["bindings"],
        records_by_id=records_by_id,
        case_ids=case_ids,
        assignment_id=assignment_id,
        plan_digest=plan_digest,
        path=f"{path}.bindings",
    )
    binding_ranks: dict[str, list[int]] = {}
    for binding in binding_rows:
        binding_ranks.setdefault(binding["memory_id"], []).append(binding["rank"])
    for index, record_row in enumerate(record_rows):
        if record_row["rank"] != min(binding_ranks[record_row["memory_id"]]):
            fail(
                "packet memory record rank must equal its strongest binding rank",
                f"{path}.records[{index}].rank",
            )
    _validate_omissions(
        memory["omissions"],
        delivered_memory_ids=set(records_by_id),
        path=f"{path}.omissions",
    )
    projection_bytes = len(canonical_json(memory).encode("utf-8"))
    if projection_bytes > SPECIALIST_PACKET_MAX_BYTES:
        fail(
            "packet memory exceeds the specialist byte limit",
            path,
            details={
                "limit": SPECIALIST_PACKET_MAX_BYTES,
                "received": projection_bytes,
            },
        )
    return memory
