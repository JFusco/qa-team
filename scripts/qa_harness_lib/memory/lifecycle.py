"""Deterministic run-local lifecycle for QA learning memory."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from ..core import (
    EXIT_GATE,
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    expect_digest,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_object,
    expect_stable_id,
    read_json,
    verify_artifact_seal,
)
from .artifacts import validate_memory_artifact
from .configuration import (
    LEARNING_SESSION_RELATIVE_PATH,
    build_learning_session,
    build_unconfigured_learning_session,
    load_memory_configuration,
    memory_configuration_path,
    resolve_learning_mode,
    resolve_workspace_from_run_dir,
    validate_learning_session,
)
from .constants import MEMORY_SCHEMA_VERSION, SPECIALIST_PACKET_MAX_BYTES
from .operations import prune_memory
from .plan_impact import build_memory_plan_impact, validate_memory_plan_impact
from .retrieval import bind_memory, build_memory_query, build_plan_memory_query, retrieve_memory
from .security import validate_memory_namespace, validate_timestamp

MAPPER_QUERY_RELATIVE_PATH = Path("learning/mapper-query.json")
MAPPER_RESULTS_RELATIVE_PATH = Path("learning/mapper-results.json")
PLAN_QUERY_RELATIVE_PATH = Path("learning/plan-query.json")
PLAN_RESULTS_RELATIVE_PATH = Path("learning/plan-results.json")
MEMORY_SELECTION_RELATIVE_PATH = Path("learning/selection.json")
PLAN_IMPACT_RELATIVE_PATH = Path("learning/plan-impact.json")
MAINTENANCE_RELATIVE_PATH = Path("learning/maintenance.json")

_MAPPER_LIMITS = {
    "total": 5,
    "per_kind": 5,
    "max_bytes": SPECIALIST_PACKET_MAX_BYTES,
}

__all__ = [
    "MAINTENANCE_RELATIVE_PATH",
    "MAPPER_QUERY_RELATIVE_PATH",
    "MAPPER_RESULTS_RELATIVE_PATH",
    "MEMORY_SELECTION_RELATIVE_PATH",
    "PLAN_IMPACT_RELATIVE_PATH",
    "PLAN_QUERY_RELATIVE_PATH",
    "PLAN_RESULTS_RELATIVE_PATH",
    "build_memory_plan_impact",
    "initialize_run_learning",
    "load_mapper_memory_recall",
    "load_plan_mapper_memory_recall",
    "load_run_learning_session",
    "recall_mapper_memory",
    "recall_plan_memory",
    "validate_memory_plan_impact",
]


def _encoded_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def _resolve_run(
    run_dir: Path | str, *, expected_run_id: str | None = None
) -> tuple[Path, Path, str]:
    raw = Path(run_dir).expanduser()
    if raw.is_symlink():
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_RUN_PATH_UNSAFE",
            "learning run directory must not be a symlink",
            path=str(raw),
        )
    resolved = raw.resolve()
    workspace, run_id = resolve_workspace_from_run_dir(resolved)
    if expected_run_id is not None and run_id != expect_stable_id(
        expected_run_id, "run_id"
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_RUN_MISMATCH",
            "run directory does not match run_id",
            path=str(resolved),
            details={"expected": expected_run_id, "actual": run_id},
        )
    return workspace, resolved, run_id


def _learning_path(run_dir: Path, relative_path: Path) -> Path:
    path = run_dir / relative_path
    if (
        path.is_symlink()
        or path.parent.is_symlink()
        or path.parent.parent != run_dir
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_ARTIFACT_PATH_UNSAFE",
            "learning artifacts must be direct files under the run learning directory",
            path=str(path),
        )
    return path


def _persist_immutable(
    run_dir: Path,
    artifacts: Sequence[tuple[Path, Mapping[str, Any]]],
) -> None:
    prepared: list[tuple[Path, dict[str, Any], bytes]] = []
    paths: set[Path] = set()
    for relative_path, raw_value in artifacts:
        path = _learning_path(run_dir, relative_path)
        if path in paths:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_ARTIFACT_PATH_DUPLICATE",
                "one lifecycle transition cannot write the same artifact twice",
                path=str(path),
            )
        paths.add(path)
        value = dict(expect_object(dict(raw_value), str(path)))
        encoded = _encoded_json(value)
        if path.exists():
            if not path.is_file():
                raise HarnessError(
                    EXIT_VALIDATION,
                    "LEARNING_ARTIFACT_PATH_UNSAFE",
                    "learning artifact path must be a regular file",
                    path=str(path),
                )
            if path.read_bytes() != encoded:
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "LEARNING_ARTIFACT_CONFLICT",
                    "immutable learning artifact bytes differ",
                    path=str(path),
                    details={"expected_digest": value.get("content_digest")},
                )
        prepared.append((path, value, encoded))
    for path, value, encoded in prepared:
        if not path.exists():
            atomic_write_json(path, value)
            if path.read_bytes() != encoded:
                raise HarnessError(
                    EXIT_VALIDATION,
                    "LEARNING_ARTIFACT_WRITE_INVALID",
                    "learning artifact did not persist with canonical bytes",
                    path=str(path),
                )


def _read_canonical(path: Path) -> dict[str, Any]:
    if (
        path.is_symlink()
        or path.parent.is_symlink()
        or (path.exists() and not path.is_file())
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_ARTIFACT_PATH_UNSAFE",
            "learning artifact path must not be a symlink",
            path=str(path),
        )
    value = expect_object(read_json(path), str(path))
    if path.read_bytes() != _encoded_json(value):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_ARTIFACT_ENCODING_INVALID",
            "learning artifact bytes are not canonical",
            path=str(path),
        )
    return value


def _validate_session_workspace(
    session: dict[str, Any], workspace: Path, path: str
) -> dict[str, Any]:
    if session["effective_mode"] == "off":
        return session
    expected_memory_dir = str((workspace / ".qa" / "memory").resolve())
    if session["memory_dir"] != expected_memory_dir:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_SESSION_WORKSPACE_MISMATCH",
            "learning session memory authority is outside its workspace",
            path=f"{path}.memory_dir",
            details={"expected": expected_memory_dir},
        )
    return session


def load_run_learning_session(run_dir: Path | str) -> dict[str, Any]:
    """Load the immutable authority marker for exactly one current run."""

    workspace, resolved_run, run_id = _resolve_run(run_dir)
    path = _learning_path(resolved_run, LEARNING_SESSION_RELATIVE_PATH)
    session = validate_learning_session(
        _read_canonical(path), run_id=run_id, path=str(path)
    )
    return _validate_session_workspace(session, workspace, str(path))


def _validate_prune_receipt(
    value: Any,
    session: Mapping[str, Any],
    path: str = "maintenance:$",
) -> dict[str, Any]:
    receipt = expect_object(value, path)
    expect_keys(
        receipt,
        path,
        required={
            "schema_version",
            "kind",
            "namespace",
            "as_of",
            "catalog_before_digest",
            "catalog_after_digest",
            "generation_before",
            "generation_after",
            "pruned",
            "content_digest",
        },
    )
    if (
        receipt["schema_version"] != MEMORY_SCHEMA_VERSION
        or receipt["kind"] != "memory-prune"
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAINTENANCE_KIND_INVALID",
            "maintenance must be a memory-prune v3 receipt",
            path=path,
        )
    namespace = validate_memory_namespace(receipt["namespace"], f"{path}.namespace")
    validate_timestamp(receipt["as_of"], f"{path}.as_of")
    for field in ("catalog_before_digest", "catalog_after_digest"):
        expect_digest(receipt[field], f"{path}.{field}")
    before = expect_int(receipt["generation_before"], f"{path}.generation_before", minimum=0)
    after = expect_int(receipt["generation_after"], f"{path}.generation_after", minimum=0)
    pruned = expect_id_list(receipt["pruned"], f"{path}.pruned")
    if pruned != sorted(set(pruned)):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAINTENANCE_ORDER_INVALID",
            "pruned memory IDs must be unique and sorted",
            path=f"{path}.pruned",
        )
    changed = bool(pruned)
    if after != before + (1 if changed else 0):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAINTENANCE_GENERATION_INVALID",
            "maintenance generation does not match its prune outcome",
            path=path,
        )
    if changed == (
        receipt["catalog_before_digest"] == receipt["catalog_after_digest"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAINTENANCE_DIGEST_INVALID",
            "maintenance catalog digests do not match its prune outcome",
            path=path,
        )
    session_value = validate_learning_session(session)
    if session_value["effective_mode"] == "off":
        raise HarnessError(
            EXIT_GATE,
            "LEARNING_MAINTENANCE_DISABLED",
            "disabled learning sessions cannot carry maintenance",
            path=path,
        )
    if (
        receipt["as_of"] != session_value["as_of"]
        or canonical_json(namespace) != canonical_json(session_value["namespace"])
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAINTENANCE_AUTHORITY_MISMATCH",
            "maintenance is not bound to the run learning authority",
            path=path,
        )
    verify_artifact_seal(receipt, path)
    return receipt


def initialize_run_learning(
    workspace_root: Path | str,
    run_dir: Path | str,
    run_id: str,
    *,
    as_of: str,
    requested_mode: str | None = None,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Freeze run authority and execute the one run-start expiry transition."""

    validate_timestamp(as_of, "as_of")
    workspace, resolved_run, stable_run_id = _resolve_run(
        run_dir, expected_run_id=run_id
    )
    supplied_workspace = Path(workspace_root).expanduser().resolve()
    if supplied_workspace != workspace:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_WORKSPACE_MISMATCH",
            "workspace_root does not own the run directory",
            path=str(resolved_run),
            details={"expected": str(workspace), "received": str(supplied_workspace)},
        )
    config_path = memory_configuration_path(workspace)
    if config_path.is_symlink():
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONFIG_PATH_UNSAFE",
            "memory configuration path must not be a symlink",
            path=str(config_path),
        )
    if config_path.exists():
        if not config_path.is_file():
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_CONFIG_PATH_INVALID",
                "memory configuration path must be a regular file",
                path=str(config_path),
            )
        config = load_memory_configuration(workspace)
        session = build_learning_session(
            config,
            stable_run_id,
            as_of=as_of,
            requested_mode=requested_mode,
        )
    else:
        resolve_learning_mode("off", requested_mode)
        session = build_unconfigured_learning_session(stable_run_id, as_of=as_of)
    _persist_immutable(
        resolved_run, [(LEARNING_SESSION_RELATIVE_PATH, session)]
    )
    maintenance_path = _learning_path(resolved_run, MAINTENANCE_RELATIVE_PATH)
    if session["effective_mode"] != "read-write":
        if maintenance_path.exists():
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_MAINTENANCE_UNEXPECTED",
                "non-writing learning session cannot have a maintenance receipt",
                path=str(maintenance_path),
            )
        return session, None
    if maintenance_path.exists():
        receipt = _validate_prune_receipt(
            _read_canonical(maintenance_path), session, str(maintenance_path)
        )
        return session, receipt
    receipt = prune_memory(
        session["memory_dir"],
        session["namespace"],
        as_of=session["as_of"],
    )
    receipt = _validate_prune_receipt(receipt, session)
    _persist_immutable(resolved_run, [(MAINTENANCE_RELATIVE_PATH, receipt)])
    return session, receipt


def _require_enabled_session(
    run_dir: Path | str,
) -> tuple[Path, dict[str, Any]] | None:
    _, resolved_run, _ = _resolve_run(run_dir)
    session = load_run_learning_session(resolved_run)
    if session["effective_mode"] == "off":
        return None
    return resolved_run, session


def _validated_mapper_intake(
    intake: Mapping[str, Any], session: Mapping[str, Any]
) -> dict[str, Any]:
    from ..planning.intake_validation import validate_intake_snapshot

    intake_value = validate_intake_snapshot(dict(intake), "intake:$")
    if intake_value["run_id"] != session["run_id"]:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_INTAKE_RUN_MISMATCH",
            "mapper intake does not belong to the learning session run",
            path="intake:$.run_id",
        )
    return intake_value


def _build_mapper_query(
    intake: Mapping[str, Any], session: Mapping[str, Any]
) -> dict[str, Any]:
    return build_memory_query(
        intake,
        session["namespace"],
        {"memory_kinds": ["workflow"]},
        _MAPPER_LIMITS,
        phase="mapper",
        as_of=session["as_of"],
    )


def load_mapper_memory_recall(
    run_dir: Path | str, intake: Mapping[str, Any]
) -> dict[str, dict[str, Any]] | None:
    """Load and validate the complete persisted pre-plan recall lineage."""

    enabled = _require_enabled_session(run_dir)
    if enabled is None:
        return None
    resolved_run, session = enabled
    intake_value = _validated_mapper_intake(intake, session)
    query_path = _learning_path(resolved_run, MAPPER_QUERY_RELATIVE_PATH)
    results_path = _learning_path(resolved_run, MAPPER_RESULTS_RELATIVE_PATH)
    present = {
        "query": query_path.exists() or query_path.is_symlink(),
        "results": results_path.exists() or results_path.is_symlink(),
    }
    if not all(present.values()):
        raise HarnessError(
            EXIT_VALIDATION,
            (
                "LEARNING_MAPPER_RECALL_INCOMPLETE"
                if any(present.values())
                else "LEARNING_MAPPER_RECALL_REQUIRED"
            ),
            "enabled learning requires complete mapper recall before planning",
            path=str(resolved_run / "learning"),
            details={
                "missing": sorted(
                    name for name, exists in present.items() if not exists
                ),
                "present": sorted(
                    name for name, exists in present.items() if exists
                ),
            },
        )
    query = validate_memory_artifact(
        _read_canonical(query_path),
        "memory-query",
        intake=intake_value,
        namespace=session["namespace"],
    )
    expected_query = _build_mapper_query(intake_value, session)
    if canonical_json(query) != canonical_json(expected_query):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAPPER_QUERY_MISMATCH",
            "persisted mapper query is not deterministic for the sealed intake",
            path=str(query_path),
        )
    results = validate_memory_artifact(
        _read_canonical(results_path), "memory-results", query=query
    )
    return {"query": query, "results": results}


def _plan_intake_lineage(
    resolved_run: Path, intake: Mapping[str, Any]
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    from ..planning.intake import validate_intake

    current = _validated_mapper_intake(
        intake, load_run_learning_session(resolved_run)
    )
    canonical_path = resolved_run / "intake.json"
    if canonical_path.exists() or canonical_path.is_symlink():
        canonical = _read_canonical(canonical_path)
        if canonical_json(canonical) != canonical_json(current):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_MAPPER_INTAKE_MISMATCH",
                "plan intake differs from the canonical run intake",
                path=str(canonical_path),
            )
    previous_path = resolved_run / "intake.previous.json"
    has_previous = previous_path.exists() or previous_path.is_symlink()
    if current["revision"] == 1:
        if has_previous:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_MAPPER_ANCESTRY_INVALID",
                "revision 1 cannot carry a canonical previous intake",
                path=str(previous_path),
            )
        return validate_intake(current, "intake:$"), None
    if not has_previous:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAPPER_ANCESTRY_REQUIRED",
            "later plan intake requires its canonical immediate predecessor",
            path=str(previous_path),
        )
    previous = _read_canonical(previous_path)
    return (
        validate_intake(
            current, "intake:$", previous_intake=previous
        ),
        previous,
    )


def load_plan_mapper_memory_recall(
    run_dir: Path | str, intake: Mapping[str, Any]
) -> dict[str, Any] | None:
    """Validate the Mapper recall and packet authority preceding a plan."""

    enabled = _require_enabled_session(run_dir)
    if enabled is None:
        return None
    resolved_run, _ = enabled
    current, previous = _plan_intake_lineage(resolved_run, intake)
    mapper_required = next(
        row for row in current["role_assessments"] if row["role"] == "mapper"
    )["status"] == "required"
    packet_path = resolved_run / "mapper-packet.json"
    packet_present = packet_path.exists() or packet_path.is_symlink()
    if not mapper_required:
        if packet_present:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_MAPPER_PACKET_UNEXPECTED",
                "a run whose final intake does not require Mapper cannot use a Mapper packet",
                path=str(packet_path),
            )
        recall = load_mapper_memory_recall(resolved_run, current)
        assert recall is not None
        return {**recall, "packet": None, "source_intake": current}
    if not packet_present:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAPPER_PACKET_REQUIRED",
            "Mapper-required planning requires the persisted Mapper packet",
            path=str(packet_path),
        )
    packet = _read_canonical(packet_path)
    source_by_digest = {
        candidate["content_digest"]: candidate
        for candidate in (current, previous)
        if candidate is not None
    }
    packet_intake_digest = expect_digest(
        packet.get("intake_digest"), "mapper-packet:$.intake_digest"
    )
    source = source_by_digest.get(packet_intake_digest)
    if source is None:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAPPER_PACKET_ANCESTRY_MISMATCH",
            "Mapper packet is not bound to the final intake or its immediate predecessor",
            path=str(packet_path),
        )
    recall = load_mapper_memory_recall(resolved_run, source)
    assert recall is not None
    from ..planning.intake import validate_mapper_packet

    packet = validate_mapper_packet(
        packet,
        source,
        memory_results=recall["results"],
        path="mapper-packet:$",
    )
    return {**recall, "packet": packet, "source_intake": source}


def recall_mapper_memory(
    run_dir: Path | str, intake: Mapping[str, Any]
) -> dict[str, Any] | None:
    """Recall the bounded workflow-only mapper context for this run."""

    enabled = _require_enabled_session(run_dir)
    if enabled is None:
        return None
    resolved_run, session = enabled
    intake_value = _validated_mapper_intake(intake, session)
    query_path = _learning_path(resolved_run, MAPPER_QUERY_RELATIVE_PATH)
    results_path = _learning_path(resolved_run, MAPPER_RESULTS_RELATIVE_PATH)
    if any(
        path.exists() or path.is_symlink()
        for path in (query_path, results_path)
    ):
        persisted = load_mapper_memory_recall(resolved_run, intake_value)
        assert persisted is not None
        from .reuse import materialize_reuse_catalog
        materialize_reuse_catalog(resolved_run, session, intake_value, persisted["results"])
        return persisted["results"]
    plan_path = resolved_run / "plan.json"
    if plan_path.exists() or plan_path.is_symlink():
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_MAPPER_RECALL_LATE",
            "enabled mapper recall must be sealed before plan materialization",
            path=str(plan_path),
        )
    query = _build_mapper_query(intake_value, session)
    results = retrieve_memory(query, session["memory_dir"])
    _persist_immutable(
        resolved_run,
        [
            (MAPPER_QUERY_RELATIVE_PATH, query),
            (MAPPER_RESULTS_RELATIVE_PATH, results),
        ],
    )
    from .reuse import materialize_reuse_catalog
    materialize_reuse_catalog(resolved_run, session, intake_value, results)
    return results


def recall_plan_memory(
    run_dir: Path | str, plan: Mapping[str, Any]
) -> dict[str, Any] | None:
    """Recall and bind fresh complete-catalog memory for one sealed plan."""

    enabled = _require_enabled_session(run_dir)
    if enabled is None:
        return None
    resolved_run, session = enabled
    from ..planning.plan import validate_plan

    plan_value = validate_plan(dict(plan), "plan:$")
    if plan_value["run_id"] != session["run_id"]:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_PLAN_RUN_MISMATCH",
            "plan does not belong to the learning session run",
            path="plan:$.run_id",
        )
    load_plan_mapper_memory_recall(
        resolved_run, plan_value["contract"]["intake"]
    )
    query = build_plan_memory_query(
        plan_value,
        session["namespace"],
        as_of=session["as_of"],
    )
    results = retrieve_memory(query, session["memory_dir"])
    selection = bind_memory(plan_value, results)
    impact = build_memory_plan_impact(
        session, plan_value, query, results, selection
    )
    _persist_immutable(
        resolved_run,
        [
            (PLAN_QUERY_RELATIVE_PATH, query),
            (PLAN_RESULTS_RELATIVE_PATH, results),
            (MEMORY_SELECTION_RELATIVE_PATH, selection),
            (PLAN_IMPACT_RELATIVE_PATH, impact),
        ],
    )
    return selection
