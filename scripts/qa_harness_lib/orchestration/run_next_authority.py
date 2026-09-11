"""Canonical authority loaders and peer projection for ``run-next``."""
from __future__ import annotations

from collections.abc import Mapping
import json
from pathlib import Path
from typing import Any

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    document_digest,
    expect_list,
    expect_object,
    fail,
    read_json,
    verify_artifact_seal,
)
from ..execution.handoff import validate_handoff
from ..execution.handoff_receipts import (
    handoff_assignment_id,
    validate_handoff_validation_receipt,
)
from ..execution.observations import (
    validate_observation_log,
    validate_observation_triage,
)
from ..memory.console import validate_console_annotations
from ..memory.artifacts import validate_console_observations
from ..memory.peer import build_peer_insights, validate_peer_insights
from ..memory.run_finalization_artifacts import load_finalization_recall
from ..planning.plan import validate_plan
from ..planning.routing import validate_agent_packet, validate_persisted_agent_packets
from .bootstrap import validate_browser_bootstrap_authority
from .attachment_lease import attachment_lease_status

__all__ = [
    "bind_persisted_bootstrap_authority",
    "bind_persisted_attachment_lease_authority",
    "attachment_lease_receipt_path",
    "ensure_peer",
    "handoffs_by_assignment",
    "load_network_authority",
    "load_orchestration_state",
    "load_packet_map",
    "load_packets",
    "read_regular",
    "require_exact_final_report",
    "validation_receipt",
]


def attachment_lease_receipt_path(
    run_dir: Path, assignment_id: str, lease_digest: str
) -> Path:
    token = lease_digest.split(":", 1)[1]
    return run_dir / "orchestration" / "attachment-leases" / assignment_id / f"{token}.json"


def bind_persisted_attachment_lease_authority(
    run_dir: Path,
    state: dict[str, Any],
    assignment_id: str,
    evaluated_at: str,
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> tuple[str, dict[str, Any] | None]:
    """Bind the active claim lease in state to its untouched CLI receipt."""

    status, lease = attachment_lease_status(
        state, assignment_id, evaluated_at=evaluated_at
    )
    if lease is None:
        return status, None
    path = attachment_lease_receipt_path(
        run_dir, assignment_id, lease["content_digest"]
    )
    persisted = expect_object(read_regular(path), "browser-attachment-lease:$")
    if persisted != lease:
        fail(
            "orchestration state attachment lease differs from its persisted receipt",
            "orchestration-state:$.attachment_leases",
        )
    authorities[f"browser-attachment-lease-{assignment_id}"] = (path, lease)
    return status, lease


def read_regular(path: Path) -> Any:
    if path.is_symlink() or not path.is_file():
        raise HarnessError(
            EXIT_VALIDATION,
            "RUN_NEXT_AUTHORITY_PATH_INVALID",
            "canonical authority must be a regular non-symlink file",
            path=str(path),
        )
    value = read_json(path)
    expected = (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    if path.read_bytes() != expected:
        raise HarnessError(
            EXIT_VALIDATION,
            "RUN_NEXT_AUTHORITY_ENCODING_INVALID",
            "canonical authority bytes do not match the harness encoding",
            path=str(path),
        )
    return value


def bind_persisted_bootstrap_authority(
    run_dir: Path,
    plan: dict[str, Any],
    state: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> None:
    """Bind state to the untouched setup, observation, and preflight receipt."""

    setup_path = run_dir / "orchestration" / "setup.json"
    observation_path = run_dir / "orchestration" / "bootstrap-observation.json"
    decision_path = run_dir / "orchestration" / "browser-bootstrap.json"
    setup = expect_object(read_regular(setup_path), "orchestration-setup:$")
    observation = expect_object(
        read_regular(observation_path), "browser-bootstrap-observation:$"
    )
    authoritative = validate_browser_bootstrap_authority(
        read_regular(decision_path),
        observation,
        expect_list(
            setup.get("browser_resources"),
            "orchestration-setup:$.browser_resources",
            nonempty=True,
        ),
        expect_list(
            setup.get("assignments"),
            "orchestration-setup:$.assignments",
            nonempty=True,
        ),
        expected_run_id=state["run_id"],
        expected_plan_digest=document_digest(plan),
        path="browser-bootstrap:$",
    )
    if state["browser_bootstrap"] != authoritative:
        fail(
            "orchestration state bootstrap differs from persisted bootstrap authority",
            "orchestration-state:$.browser_bootstrap",
        )
    authorities["orchestration-setup"] = (setup_path, setup)
    authorities["browser-bootstrap-observation"] = (
        observation_path,
        observation,
    )
    authorities["browser-bootstrap-decision"] = (decision_path, authoritative)


def load_orchestration_state(
    run_dir: Path, *, allow_open_final: bool = False
) -> dict[str, Any]:
    """Load state only after rebinding its persisted plan and bootstrap authority."""

    from .contract import validate_orchestration_state

    plan_path = run_dir / "plan.json"
    if plan_path.is_symlink():
        fail("canonical run plan must not be a symlink", str(plan_path))
    plan = validate_plan(read_json(plan_path), "plan:$")
    state = validate_orchestration_state(
        read_json(run_dir / "orchestration" / "state.json"),
        allow_open_final=allow_open_final,
        expected_plan=plan,
    )
    setup_path = run_dir / "orchestration" / "setup.json"
    observation_path = run_dir / "orchestration" / "bootstrap-observation.json"
    decision_path = run_dir / "orchestration" / "browser-bootstrap.json"
    for authority_path in (setup_path, observation_path, decision_path):
        if not authority_path.is_file() or authority_path.is_symlink():
            fail(
                "browser orchestration requires persisted bootstrap authority",
                str(authority_path),
            )
    setup = expect_object(read_json(setup_path), "orchestration-setup:$")
    authoritative = validate_browser_bootstrap_authority(
        read_json(decision_path),
        read_json(observation_path),
        expect_list(
            setup.get("browser_resources"),
            "orchestration-setup:$.browser_resources",
            nonempty=True,
        ),
        expect_list(
            setup.get("assignments"),
            "orchestration-setup:$.assignments",
            nonempty=True,
        ),
        expected_run_id=state["run_id"],
        expected_plan_digest=document_digest(plan),
        path="browser-bootstrap:$",
    )
    if canonical_json(state["browser_bootstrap"]) != canonical_json(authoritative):
        fail(
            "orchestration state bootstrap differs from persisted bootstrap authority",
            "orchestration-state:$.browser_bootstrap",
        )
    return state


def load_packet_map(
    run_dir: Path, plan: dict[str, Any]
) -> dict[str, dict[str, Any]]:
    """Load the exact packet-index membership as an assignment-keyed map."""

    index_path = run_dir / "packets" / "index.json"
    index = read_json(index_path)
    verify_artifact_seal(index, "packet-index:$")
    if (
        index.get("kind") != "agent-packet-index"
        or index.get("run_id") != plan["run_id"]
        or index.get("plan_digest") != document_digest(plan)
    ):
        fail("packet index is not bound to the current plan", "packet-index:$")
    packets: dict[str, dict[str, Any]] = {}
    for entry in index["entries"]:
        assignment_id = entry["assignment_id"]
        packet = validate_agent_packet(
            read_json(run_dir / "packets" / assignment_id / "packet.json"),
            plan,
            expected_assignment_id=assignment_id,
            path=f"packet:{assignment_id}",
        )
        if packet["content_digest"] != entry["packet_digest"]:
            fail(
                "packet index digest does not match packet bytes",
                f"packet:{assignment_id}",
            )
        packets[assignment_id] = packet
    return packets


def require_exact_final_report(
    path: Path,
    actual: Mapping[str, Any],
    expected: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Require canonical byte identity with a harness-rederived final report."""

    if expected is None:
        raise HarnessError(
            EXIT_VALIDATION,
            "RUN_NEXT_FINAL_REPORT_AUTHORITY_REQUIRED",
            "run-next requires a harness-rederived final report before terminal reduction",
            path=str(path),
        )
    actual_value = expect_object(dict(actual), "final-report:$")
    expected_value = expect_object(dict(expected), "expected-final-report:$")
    verify_artifact_seal(actual_value, "final-report:$")
    verify_artifact_seal(expected_value, "expected-final-report:$")
    encoded_expected = (
        json.dumps(expected_value, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n"
    ).encode("utf-8")
    if path.read_bytes() != encoded_expected:
        raise HarnessError(
            EXIT_VALIDATION,
            "RUN_NEXT_FINAL_REPORT_MISMATCH",
            "final report bytes differ from the report rederived from canonical run authority",
            path=str(path),
            details={
                "expected": expected_value["content_digest"],
                "received": actual_value["content_digest"],
            },
        )
    return actual_value


def load_packets(
    run_dir: Path,
    plan: dict[str, Any],
    session: dict[str, Any],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, dict[str, Any]]] | None:
    index_path = run_dir / "packets" / "index.json"
    packet_paths = sorted((run_dir / "packets").glob("*/packet.json"))
    if not index_path.exists() and not packet_paths:
        return None
    if index_path.is_symlink() or not index_path.is_file():
        fail("packet index must be a regular canonical file", str(index_path))
    selection = None
    if session["effective_mode"] != "off":
        selection = load_finalization_recall(run_dir, session, plan)["selection"]
        selection_path = run_dir / "learning" / "selection.json"
        authorities["memory-selection"] = (selection_path, selection)
    index = expect_object(read_regular(index_path), "packet-index:$")
    entries = expect_list(index.get("entries"), "packet-index:$.entries")
    expected_paths = sorted(
        run_dir / "packets" / row["assignment_id"] / "packet.json"
        for row in entries
    )
    if packet_paths != expected_paths:
        fail("physical packets must exactly match the packet index", str(run_dir / "packets"))
    packet_values = [read_regular(path) for path in expected_paths]
    packet_set = validate_persisted_agent_packets(
        plan,
        index,
        {"packets": packet_values},
        memory_selection=selection,
    )
    packets = {row["assignment_id"]: row for row in packet_set["packets"]}
    authorities["packet-index"] = (index_path, index)
    for path, packet in zip(expected_paths, packet_values, strict=True):
        authorities[f"packet-{packet['assignment_id']}"] = (path, packet)
    return index, packet_set, packets


def handoffs_by_assignment(
    run_dir: Path,
    plan: dict[str, Any],
    state: dict[str, Any],
) -> dict[str, tuple[Path, dict[str, Any]]]:
    values: dict[str, tuple[Path, dict[str, Any]]] = {}
    for path in sorted((run_dir / "handoffs").glob("*.json")):
        handoff = validate_handoff(
            read_regular(path), plan, f"{path.name}:$", orchestration_state=state
        )
        assignment_id = handoff_assignment_id(handoff)
        if assignment_id in values:
            fail("one assignment cannot have multiple canonical handoffs", str(path))
        values[assignment_id] = (path, handoff)
    return values


def validation_receipt(
    run_dir: Path,
    plan: dict[str, Any],
    state: dict[str, Any],
    handoff: dict[str, Any],
) -> tuple[Path, dict[str, Any]] | None:
    path = (
        run_dir
        / "orchestration"
        / "handoff-validations"
        / f"{handoff['attempt_lineage_id']}.specialist.json"
    )
    if not path.exists():
        return None
    receipt = validate_handoff_validation_receipt(
        read_regular(path),
        plan,
        handoff,
        f"{path.name}:$",
        orchestration_state=state,
    )
    return path, receipt


def _console_authorities(
    run_dir: Path,
    plan: dict[str, Any],
    session: dict[str, Any],
    selection: dict[str, Any] | None,
) -> tuple[list[tuple[dict[str, Any], dict[str, Any]]], Path | None]:
    observations_dir = run_dir / "observations" / "console"
    annotation_dir = run_dir / "learning" / "console-annotations"
    observation_paths = sorted(observations_dir.glob("*.json"))
    annotation_paths = sorted(annotation_dir.glob("*.json"))
    if not observation_paths and not annotation_paths:
        return [], None
    observations = [
        validate_console_observations(
            read_regular(path), plan, f"{path}:$"
        )
        for path in observation_paths
    ]
    expected_paths = [
        annotation_dir
        / f"{source['content_digest'].split(':', 1)[1]}.json"
        for source in observations
    ]
    unexpected = sorted(set(annotation_paths) - set(expected_paths))
    if unexpected:
        fail(
            "console annotations must exactly cover canonical observation sources",
            str(annotation_dir),
            details=[str(path) for path in unexpected],
        )
    pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for source_path, source, path in zip(
        observation_paths, observations, expected_paths, strict=True
    ):
        if not path.is_file() or path.is_symlink():
            return pairs, source_path
        annotation = validate_console_annotations(
            read_regular(path), plan, session, source, selection, path=f"{path}:$"
        )
        pairs.append((source, annotation))
    return pairs, None


def load_network_authority(
    run_dir: Path, plan: dict[str, Any]
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    observations_path = run_dir / "observations" / "runtime-observations.json"
    triage_path = run_dir / "observations" / "triage.json"
    if not observations_path.is_file():
        return None, None
    observations = validate_observation_log(
        read_regular(observations_path), plan["run_id"], "runtime-observations:$"
    )
    if not triage_path.is_file():
        return observations, None
    triage = validate_observation_triage(
        read_regular(triage_path), observations, "observation-triage:$"
    )
    return observations, triage


def ensure_peer(
    *,
    run_dir: Path,
    plan: dict[str, Any],
    session: dict[str, Any],
    state: dict[str, Any],
    lock: dict[str, Any],
    handoffs: dict[str, tuple[Path, dict[str, Any]]],
    evaluated_at: str,
    selection: dict[str, Any] | None,
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    dependencies = lock["knowledge_depends_on_assignment_ids"]
    if not dependencies:
        return None, None
    source_handoffs: list[tuple[str, dict[str, Any]]] = []
    receipts: dict[str, dict[str, Any]] = {}
    for dependency_id in dependencies:
        source = handoffs.get(dependency_id)
        if source is None:
            return None, {"assignment_id": dependency_id, "reason": "handoff-required"}
        handoff_path, handoff = source
        receipt_value = validation_receipt(run_dir, plan, state, handoff)
        if receipt_value is None:
            return None, {
                "assignment_id": dependency_id,
                "reason": "handoff-validation-required",
            }
        receipt_path, receipt = receipt_value
        authorities[f"handoff-{dependency_id}"] = (handoff_path, handoff)
        authorities[f"receipt-{dependency_id}"] = (receipt_path, receipt)
        source_handoffs.append((handoff_path.name, handoff))
        receipts[handoff["attempt_lineage_id"]] = receipt
    console, missing_console_source = _console_authorities(
        run_dir, plan, session, selection
    )
    if missing_console_source is not None:
        return None, {
            "reason": "console-annotation-required",
            "observations": str(missing_console_source),
        }
    runtime_observations, observation_triage = load_network_authority(run_dir, plan)
    if (
        runtime_observations is not None
        and runtime_observations["occurrences"]
        and observation_triage is None
    ):
        return None, {"reason": "observation-triage-required"}
    peer_path = run_dir / "learning" / "peer-insights" / f"{lock['assignment_id']}.json"
    common = {
        "orchestration_state": state,
        "memory_selection": selection,
        "console_authorities": console,
        "runtime_observations": (
            runtime_observations if observation_triage is not None else None
        ),
        "observation_triage": observation_triage,
    }
    if peer_path.exists():
        peer = validate_peer_insights(
            read_regular(peer_path),
            plan,
            session,
            lock["assignment_id"],
            source_handoffs,
            receipts,
            path=f"{peer_path}:$",
            **common,
        )
    else:
        peer = build_peer_insights(
            plan,
            session,
            lock["assignment_id"],
            source_handoffs,
            receipts,
            evaluated_at=evaluated_at,
            **common,
        )
        atomic_write_json(peer_path, peer)
    authorities[f"peer-insights-{lock['assignment_id']}"] = (peer_path, peer)
    return peer, None
