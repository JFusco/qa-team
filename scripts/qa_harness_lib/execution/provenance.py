"""Observed Lead runtime provenance, independent of specialist routing policy."""
from __future__ import annotations

from typing import Any

from ..core import expect_string


def validate_lead_runtime_provenance(source: dict[str, Any], path: str) -> tuple[str, str]:
    """Retain reported host values, or explicit ``unreported`` for unavailable fields.

    Callers must first validate Lead execution authority. These descriptive fields
    never select a model or relax the planned specialist model/effort policy.
    """
    model = expect_string(source["model"], f"{path}.model")
    effort = expect_string(source["reasoning_effort"], f"{path}.reasoning_effort")
    return model, effort
