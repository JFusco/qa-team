"""Immutable persistence boundary for browser-call before/after sidecars."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import atomic_write_json, canonical_json, expect_stable_id, fail, read_json
from .browser import validate_browser_call_before
from .claims import validate_claim_history
from .contract import validate_orchestration_state
from .resources import validate_browser_resources

__all__ = [
    "browser_call_sidecar_path",
    "persist_browser_call_after",
    "persist_browser_call_before",
]


def browser_call_sidecar_path(
    run_dir: Path, before: dict[str, Any], phase: str
) -> Path:
    """Return the canonical, lineage-scoped path for one call sidecar."""

    if phase not in {"before", "after"}:
        fail("browser-call sidecar phase must be before or after", "phase")
    return (
        run_dir
        / "orchestration"
        / "browser-calls"
        / before["attempt_lineage_id"]
        / f"{before['sequence']:06d}-{before['call_id']}.{phase}.json"
    )


def _write_immutable(path: Path, value: dict[str, Any]) -> None:
    if path.exists():
        if canonical_json(read_json(path)) != canonical_json(value):
            fail("browser-call sidecar is immutable", str(path))
        return
    atomic_write_json(path, value)


def _call_pair(
    run_dir: Path,
    state: dict[str, Any],
    call_id: str,
    *,
    allow_open_final: bool,
) -> tuple[dict[str, Any], dict[str, Any]]:
    validated = validate_orchestration_state(
        state, allow_open_final=allow_open_final
    )
    stable_call_id = expect_stable_id(call_id, "call_id")
    if run_dir.name != validated["run_id"]:
        fail("run directory does not match orchestration run_id", str(run_dir))
    if run_dir.parent.name != "runs" or run_dir.parent.parent.name != ".qa":
        fail("browser-call sidecars require the .qa/runs/<run-id> layout", str(run_dir))
    matches = [
        pair
        for pair in validated["browser_calls"]
        if pair["before"]["call_id"] == stable_call_id
    ]
    if len(matches) != 1:
        fail("call_id must resolve to exactly one browser call", "call_id")
    return validated, matches[0]


def persist_browser_call_before(
    run_dir: Path, state: dict[str, Any], call_id: str
) -> Path:
    """Persist a validated open call immediately before browser execution."""

    validated, pair = _call_pair(
        run_dir, state, call_id, allow_open_final=True
    )
    if pair.get("after") is not None:
        fail("before persistence requires the current open browser call", "browser_calls")
    resources = validate_browser_resources(validated["browser_resources"])
    claims = validate_claim_history(
        validated["claim_history"], resources, validated["lead_agent_id"]
    )
    validate_browser_call_before(
        pair["before"], claims, resources, require_current_claim=True
    )
    path = browser_call_sidecar_path(run_dir, pair["before"], "before")
    _write_immutable(path, pair["before"])
    return path


def persist_browser_call_after(
    run_dir: Path,
    state: dict[str, Any],
    call_id: str,
    *,
    allow_open_final: bool = False,
) -> Path:
    """Persist a validated result immediately after browser execution."""

    _, pair = _call_pair(
        run_dir, state, call_id, allow_open_final=allow_open_final
    )
    if pair.get("after") is None:
        fail("after persistence requires a completed browser-call result", "browser_calls")
    before_path = browser_call_sidecar_path(run_dir, pair["before"], "before")
    if not before_path.is_file():
        fail("browser-call after sidecar requires its immutable before sidecar", str(before_path))
    if canonical_json(read_json(before_path)) != canonical_json(pair["before"]):
        fail("browser-call before sidecar no longer matches the validated call", str(before_path))
    path = browser_call_sidecar_path(run_dir, pair["before"], "after")
    _write_immutable(path, pair["after"])
    return path
