"""Explicit execution dependencies, independent of risk scheduling priority."""
from __future__ import annotations
from typing import Any
from ..core import expect_id_list, fail


def case_dependency_waves(cases: dict[str, dict[str, Any]]) -> dict[str, int]:
    """Reject cycles/unknown cases before grouping; dependencies never come from risk."""
    waves: dict[str, int] = {}
    visiting: set[str] = set()

    def visit(case_id: str) -> int:
        if case_id not in cases:
            fail("execution dependency references an unknown case", "depends_on_case_ids", details=case_id)
        if case_id in visiting:
            fail("case execution dependencies must be acyclic", "depends_on_case_ids")
        if case_id not in waves:
            visiting.add(case_id)
            dependencies = expect_id_list(cases[case_id].get("depends_on_case_ids", []), "depends_on_case_ids")
            waves[case_id] = max((visit(item) + 1 for item in dependencies), default=0)
            visiting.remove(case_id)
        return waves[case_id]

    for case_id in sorted(cases):
        visit(case_id)
    return waves
