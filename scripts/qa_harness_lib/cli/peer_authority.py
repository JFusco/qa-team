"""Canonical classifier authority loading for peer-wave reducers."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import document_digest, fail, read_json
from ..execution.handoff_receipts import (
    handoff_assignment_id,
    load_handoff_validation_receipts,
)
from ..execution.ledger import load_handoffs
from ..memory import validate_peer_insights
from ..execution.observations import (
    validate_observation_log,
    validate_observation_triage,
)
from ..memory.console import validate_console_annotations
from ..memory.lifecycle import load_run_learning_session
from ..memory.run_finalization_artifacts import load_finalization_recall
from ..planning.plan import validate_plan

__all__ = [
    "load_claim_peer_authority",
    "load_peer_classification_authority",
]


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


def load_claim_peer_authority(
    run_dir: Path,
    state: dict[str, Any],
    assignment_id: str,
) -> tuple[dict[str, Any] | None, str | None, str | None]:
    """Load the exact predecessor evidence required to claim one knowledge lane."""

    assignment = next(
        (
            item
            for item in state["assignment_locks"]
            if item["assignment_id"] == assignment_id
        ),
        None,
    )
    if assignment is None:
        fail("unknown orchestration assignment", "assignment_id", details=assignment_id)
    path = run_dir / "learning" / "peer-insights" / f"{assignment_id}.json"
    dependencies = set(assignment["knowledge_depends_on_assignment_ids"])
    if not dependencies:
        if path.exists() or path.is_symlink():
            fail("independent assignment cannot have peer insights", str(path))
        return None, None, None
    if not path.is_file() or path.is_symlink():
        fail("knowledge-dependent claim requires a canonical peer artifact", str(path))
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    if document_digest(plan) != state["plan_digest"]:
        fail("orchestration state is bound to a different plan", "plan:$")
    session = load_run_learning_session(run_dir)
    selection = (
        None
        if session["effective_mode"] == "off"
        else load_finalization_recall(run_dir, session, plan)["selection"]
    )
    classifiers = load_peer_classification_authority(
        run_dir, plan, session, selection
    )
    handoffs = load_handoffs(run_dir / "handoffs", plan)
    receipts = load_handoff_validation_receipts(run_dir, plan, handoffs, state)
    predecessor_handoffs = [
        row for row in handoffs if handoff_assignment_id(row[1]) in dependencies
    ]
    predecessor_lineages = {
        handoff["attempt_lineage_id"] for _, handoff in predecessor_handoffs
    }
    predecessor_receipts = {
        lineage_id: receipt
        for lineage_id, receipt in receipts.items()
        if lineage_id in predecessor_lineages
    }
    peer = validate_peer_insights(
        read_json(path),
        plan,
        session,
        assignment_id,
        predecessor_handoffs,
        predecessor_receipts,
        orchestration_state=state,
        memory_selection=selection,
        **classifiers,
        path=f"{path}:$",
    )
    return peer, peer["content_digest"], state["content_digest"]
