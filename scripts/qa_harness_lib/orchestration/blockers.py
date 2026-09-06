"""Structured QA, product, environment, and provider blockers."""
from __future__ import annotations

from typing import Any

from ..core import (
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
)

__all__ = ["BLOCKER_DOMAINS", "validate_blockers"]


BLOCKER_DOMAINS = {
    "product",
    "qa-orchestration",
    "product-decision",
    "environment",
    "provider",
}
RECOVERABILITY_VALUES = {"automatic", "await-user", "terminal"}


def validate_blockers(value: Any, path: str = "blockers") -> list[dict[str, Any]]:
    """Validate blocker domains without conflating product and harness failures."""

    blockers: list[dict[str, Any]] = []
    blocker_ids: set[str] = set()
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        blocker = expect_object(raw, item_path)
        expect_keys(
            blocker,
            item_path,
            required={
                "blocker_id",
                "domain",
                "code",
                "phase",
                "recoverability",
                "evidence_ids",
            },
            optional={"call_id", "attempt_lineage_id", "segment_id", "details"},
        )
        blocker_id = expect_stable_id(
            blocker["blocker_id"], f"{item_path}.blocker_id"
        )
        if blocker_id in blocker_ids:
            fail("duplicate blocker_id", f"{item_path}.blocker_id")
        blocker_ids.add(blocker_id)
        expect_enum(blocker["domain"], f"{item_path}.domain", BLOCKER_DOMAINS)
        expect_stable_id(blocker["code"], f"{item_path}.code")
        expect_stable_id(blocker["phase"], f"{item_path}.phase")
        expect_enum(
            blocker["recoverability"],
            f"{item_path}.recoverability",
            RECOVERABILITY_VALUES,
        )
        expect_id_list(blocker["evidence_ids"], f"{item_path}.evidence_ids")
        for field in ("call_id", "attempt_lineage_id", "segment_id"):
            if field in blocker:
                expect_stable_id(blocker[field], f"{item_path}.{field}")
        if "details" in blocker:
            expect_string(blocker["details"], f"{item_path}.details")
        blockers.append(blocker)
    return blockers
