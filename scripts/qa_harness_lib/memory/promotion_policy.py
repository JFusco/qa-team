"""Deterministic guarded-hybrid candidate promotion classifications."""
from __future__ import annotations

from typing import Any, Mapping


PROMOTION_BASES = frozenset(
    {
        "source-backed-workflow",
        "browser-observed-workflow",
        "unverified-workflow",
        "source-backed-fact",
        "safe-aggregate",
        "known-console-rule",
        "contradicted-delivery",
    }
)
REVIEW_REQUIRED_PROMOTION_BASES = frozenset(
    {
        "browser-observed-workflow",
        "unverified-workflow",
        "known-console-rule",
        "contradicted-delivery",
    }
)
PROMOTION_BASES_BY_MEMORY_KIND = {
    "workflow": frozenset(
        {
            "source-backed-workflow",
            "browser-observed-workflow",
            "unverified-workflow",
            "contradicted-delivery",
        }
    ),
    "finding-history": frozenset(
        {"source-backed-fact", "contradicted-delivery"}
    ),
    "flaky-path": frozenset({"safe-aggregate", "contradicted-delivery"}),
    "regression-edge": frozenset({"safe-aggregate", "contradicted-delivery"}),
    "known-console-noise": frozenset(
        {"known-console-rule", "contradicted-delivery"}
    ),
}


def workflow_source_descriptors(
    workflow: Mapping[str, Any],
) -> tuple[tuple[str, str], ...]:
    """Return every workflow fact source as one canonical, duplicate-free set."""

    return tuple(
        sorted(
            {
                (str(item.get("source", {}).get("kind", "")),
                 str(item.get("source", {}).get("reference", "")))
                for group_name in ("prerequisites", "steps", "transitions")
                for item in workflow.get(group_name, [])
            }
        )
    )


def workflow_promotion_basis(
    plan: Mapping[str, Any],
    workflow: Mapping[str, Any],
    *,
    browser_observed: bool,
) -> str:
    """Classify workflow authority from exact sealed-intake source membership."""

    if browser_observed:
        return "browser-observed-workflow"
    descriptors = workflow_source_descriptors(workflow)
    allowed_kinds = {"requirement", "user-instruction"}
    declared = {
        (str(item.get("kind", "")), str(item.get("reference", "")))
        for item in (
            plan.get("contract", {})
            .get("intake", {})
            .get("discovery_boundary", {})
            .get("requirement_sources", [])
        )
    }
    if (
        descriptors
        and all(kind in allowed_kinds and reference for kind, reference in descriptors)
        and set(descriptors) <= declared
    ):
        return "source-backed-workflow"
    return "unverified-workflow"


def promotion_basis_requires_review(basis: str) -> bool:
    """Return the exact review gate for one structured promotion basis."""

    return basis in REVIEW_REQUIRED_PROMOTION_BASES


__all__ = [
    "PROMOTION_BASES",
    "PROMOTION_BASES_BY_MEMORY_KIND",
    "REVIEW_REQUIRED_PROMOTION_BASES",
    "promotion_basis_requires_review",
    "workflow_promotion_basis",
    "workflow_source_descriptors",
]
