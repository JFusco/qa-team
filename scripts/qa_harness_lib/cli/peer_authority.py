"""Canonical classifier authority loading for peer-wave reducers."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import read_json, fail
from ..execution.observations import (
    validate_observation_log,
    validate_observation_triage,
)
from ..memory.console import validate_console_annotations

__all__ = ["load_peer_classification_authority"]


def _regular_json_files(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    if directory.is_symlink() or not directory.is_dir():
        fail("peer authority directory must be a regular directory", str(directory))
    paths = sorted(directory.glob("*.json"))
    unsafe = [str(path) for path in paths if path.is_symlink() or not path.is_file()]
    if unsafe:
        fail("peer authority files must be regular non-symlink JSON", str(directory), details=unsafe)
    return paths


def load_peer_classification_authority(
    run_dir: Path,
    plan: dict[str, Any],
    session: dict[str, Any],
    selection: dict[str, Any] | None,
) -> dict[str, Any]:
    """Load exact console annotations and terminal network triage from a run."""

    source_paths = _regular_json_files(run_dir / "observations" / "console")
    annotation_dir = run_dir / "learning" / "console-annotations"
    annotation_paths = _regular_json_files(annotation_dir)
    expected_annotation_paths: set[Path] = set()
    console: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for source_path in source_paths:
        observations = read_json(source_path)
        source_digest = observations.get("content_digest")
        if not isinstance(source_digest, str) or not source_digest.startswith("sha256:"):
            fail("console observations must be sealed", str(source_path))
        annotation_path = annotation_dir / f"{source_digest.split(':', 1)[1]}.json"
        if annotation_path.is_symlink() or not annotation_path.is_file():
            fail(
                "console observations require canonical machine annotations before peer delivery",
                str(annotation_path),
                details={"next_action": "learning-console-annotations"},
            )
        annotations = validate_console_annotations(
            read_json(annotation_path),
            plan,
            session,
            observations,
            selection,
            path=f"{annotation_path}:$",
        )
        expected_annotation_paths.add(annotation_path)
        console.append((observations, annotations))
    if set(annotation_paths) != expected_annotation_paths:
        fail(
            "console annotation files must exactly match canonical console observations",
            str(annotation_dir),
            details={
                "unexpected": sorted(
                    str(path) for path in set(annotation_paths) - expected_annotation_paths
                )
            },
        )

    observation_path = run_dir / "observations" / "runtime-observations.json"
    triage_path = run_dir / "observations" / "triage.json"
    if observation_path.is_symlink() or not observation_path.is_file():
        fail("canonical runtime observations are missing", str(observation_path))
    runtime = validate_observation_log(
        read_json(observation_path), plan["run_id"], f"{observation_path}:$"
    )
    triage = None
    if triage_path.exists() or triage_path.is_symlink():
        if triage_path.is_symlink() or not triage_path.is_file():
            fail("canonical observation triage must be a regular file", str(triage_path))
        triage = validate_observation_triage(
            read_json(triage_path), runtime, f"{triage_path}:$"
        )
    elif runtime["occurrences"]:
        fail(
            "network observations require terminal triage before peer delivery",
            str(triage_path),
            details={"next_action": "reconcile-observations"},
        )

    return {
        "console_authorities": console,
        "runtime_observations": runtime if triage is not None else None,
        "observation_triage": triage,
    }
