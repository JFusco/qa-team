"""Starter artifact template dispatch."""
from __future__ import annotations

from typing import Any

from ..core import EXIT_USAGE, HarnessError
from ..memory import build_memory_template
from .execution_templates import build_handoff_template
from .intake import build_intake_template
from .plan_templates import build_plan_input_template, build_plan_template
from .result_templates import build_result_template

__all__ = ["build_template"]


def build_template(kind: str, run_id: str) -> dict[str, Any]:
    """Return a minimal validator-shaped document for agent authoring."""

    if kind == "intake":
        return build_intake_template(run_id)
    if kind == "plan-input":
        return build_plan_input_template(run_id)
    if kind == "plan":
        return build_plan_template(run_id)
    if kind == "handoff":
        return build_handoff_template(run_id)
    if kind.startswith("memory-") or kind == "console-observations":
        return build_memory_template(kind, run_id)
    result = build_result_template(kind, run_id)
    if result is not None:
        return result
    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"unsupported template kind: {kind}")
