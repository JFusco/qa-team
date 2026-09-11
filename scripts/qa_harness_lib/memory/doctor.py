"""Actionable health diagnostics for configured QA learning memory."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    expect_digest,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from ..execution.ledger import load_handoffs, validate_canonical_ledger
from ..tickets.tracking import validate_triage
from .configuration import (
    LEARNING_SESSION_RELATIVE_PATH,
    _workspace_root,
    memory_configuration_path,
    qa_gitignore_health,
    validate_learning_session,
    validate_memory_configuration,
)
from .feedback import validate_memory_feedback
from .console import load_console_authorities
from .constants import MEMORY_SCHEMA_VERSION
from .doctor_retention import diagnose_retention
from .lifecycle import (
    MEMORY_SELECTION_RELATIVE_PATH,
    PLAN_IMPACT_RELATIVE_PATH,
    PLAN_QUERY_RELATIVE_PATH,
    PLAN_RESULTS_RELATIVE_PATH,
)
from .run_finalization_artifacts import load_finalization_recall
from .security import validate_memory_namespace

__all__ = ["diagnose_memory"]


def _doctor_check(
    check_id: str, status: str, code: str, next_action: str
) -> dict[str, str]:
    return {
        "check_id": check_id,
        "status": status,
        "code": code,
        "next_action": next_action,
    }


_RECALL_PATHS = (
    PLAN_QUERY_RELATIVE_PATH,
    PLAN_RESULTS_RELATIVE_PATH,
    MEMORY_SELECTION_RELATIVE_PATH,
    PLAN_IMPACT_RELATIVE_PATH,
)


def _encoded_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def _canonical_read(path: Path) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_ARTIFACT_PATH_UNSAFE",
            "learning artifact must be a regular non-symlink file",
            path=str(path),
        )
    value = expect_object(read_json(path), str(path))
    if path.read_bytes() != _encoded_json(value):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_ARTIFACT_ENCODING_INVALID",
            "learning artifact bytes must use canonical encoding",
            path=str(path),
        )
    return value


def _presence(paths: tuple[Path, ...]) -> str:
    present = [path.exists() or path.is_symlink() for path in paths]
    if not any(present):
        return "absent"
    return "complete" if all(present) else "partial"


def _recall_state(
    run_dir: Path, session: dict[str, Any]
) -> tuple[dict[str, str], dict[str, Any] | None, dict[str, Any] | None]:
    from ..planning.plan import validate_plan

    paths = tuple(run_dir / path for path in _RECALL_PATHS)
    state = _presence(paths)
    if state == "absent":
        return (
            _doctor_check(
                "recall", "pending", "LEARNING_RECALL_PENDING", "agent-packets"
            ),
            None,
            None,
        )
    if state == "partial":
        return (
            _doctor_check(
                "recall", "fail", "LEARNING_RECALL_PARTIAL", "start-new-run"
            ),
            None,
            None,
        )
    try:
        plan = validate_plan(_canonical_read(run_dir / "plan.json"), "plan:$")
        recall = load_finalization_recall(run_dir, session, plan)
        selection = recall["selection"]
    except HarnessError as exc:
        return _doctor_check("recall", "fail", exc.error_code, "start-new-run"), None, None
    return (
        _doctor_check("recall", "pass", "LEARNING_RECALL_VALID", "none"),
        plan,
        selection,
    )


def _packet_state(
    run_dir: Path,
    plan: dict[str, Any] | None,
    selection: dict[str, Any] | None,
) -> tuple[dict[str, str], dict[str, Any] | None, dict[str, Any] | None]:
    from ..planning.routing import validate_persisted_agent_packets

    index_path = run_dir / "packets" / "index.json"
    packet_paths = tuple(sorted((run_dir / "packets").glob("*/packet.json")))
    if not index_path.exists() and not packet_paths:
        return _doctor_check(
            "packets", "pending", "AGENT_PACKETS_PENDING", "agent-packets"
        ), None, None
    if plan is None or selection is None or not index_path.exists():
        return (
            _doctor_check(
                "packets", "fail", "AGENT_PACKETS_PARTIAL", "start-new-run"
            ),
            None,
            None,
        )
    try:
        index = _canonical_read(index_path)
        entries = expect_list(index.get("entries"), "packet-index:$.entries")
        expected_paths = tuple(
            sorted(
                run_dir / "packets" / entry["assignment_id"] / "packet.json"
                for entry in entries
            )
        )
        if packet_paths != expected_paths:
            raise HarnessError(
                EXIT_VALIDATION,
                "AGENT_PACKET_SET_MISMATCH",
                "physical packet files must exactly match the sealed packet index",
                path=str(run_dir / "packets"),
            )
        packets = {"packets": [_canonical_read(path) for path in expected_paths]}
        packet_set = validate_persisted_agent_packets(
            plan,
            index,
            packets,
            memory_selection=selection,
        )
    except (HarnessError, KeyError, TypeError) as exc:
        code = exc.error_code if isinstance(exc, HarnessError) else "AGENT_PACKET_SET_INVALID"
        return _doctor_check("packets", "fail", code, "start-new-run"), None, None
    return (
        _doctor_check("packets", "pass", "AGENT_PACKETS_VALID", "none"),
        index,
        packet_set,
    )


def _feedback_state(
    run_dir: Path,
    session: dict[str, Any],
    plan: dict[str, Any] | None,
    selection: dict[str, Any] | None,
    packet_index: dict[str, Any] | None,
    packets: dict[str, Any] | None,
) -> tuple[dict[str, str], dict[str, Any] | None]:
    path = run_dir / "learning" / "feedback.json"
    if not path.exists() and not path.is_symlink():
        return _doctor_check(
            "feedback", "pending", "LEARNING_FEEDBACK_PENDING", "learning-feedback"
        ), None
    if any(item is None for item in (plan, selection, packet_index, packets)):
        return _doctor_check(
            "feedback", "fail", "LEARNING_FEEDBACK_ORPHANED", "start-new-run"
        ), None
    try:
        handoffs = load_handoffs(
            run_dir / "handoffs", plan, run_dir=run_dir
        )
        triage_path = run_dir / "triage.json"
        triage = (
            validate_triage(_canonical_read(triage_path), plan, "triage:$")
            if triage_path.exists() or triage_path.is_symlink()
            else None
        )
        ledger = validate_canonical_ledger(
            _canonical_read(run_dir / "ledger.json"),
            plan,
            handoffs,
            triage,
            "ledger:$",
            validation_receipts=handoffs.validation_receipts,
            orchestration_state=handoffs.orchestration_state,
        )
        console_authorities, missing_console_source = load_console_authorities(
            run_dir, plan, session, selection
        )
        if missing_console_source is not None:
            fail(
                "memory feedback requires annotations for every console source",
                str(missing_console_source),
            )
        feedback = validate_memory_feedback(
            _canonical_read(path),
            plan=plan,
            memory_selection=selection,
            packet_index=packet_index,
            packets=packets,
            validation_receipts=handoffs.validation_receipts,
            ledger=ledger,
            console_authorities=console_authorities,
        )
    except HarnessError as exc:
        return _doctor_check(
            "feedback", "fail", exc.error_code, "start-new-run"
        ), None
    return _doctor_check(
        "feedback", "pass", "LEARNING_FEEDBACK_VALID", "none"
    ), feedback


def _run_lifecycle_checks(
    run_dir: Path, session: dict[str, Any]
) -> list[dict[str, str]]:
    if session["effective_mode"] == "off":
        learning_dir = run_dir / "learning"
        learning_paths = tuple(
            sorted(
                path
                for path in learning_dir.rglob("*")
                if path.is_file() or path.is_symlink()
                if path != run_dir / LEARNING_SESSION_RELATIVE_PATH
            )
        )
        allowed: list[tuple[Path, str]] = []
        forbidden: list[Path] = []
        for artifact_path in learning_paths:
            relative = artifact_path.relative_to(learning_dir)
            if (
                len(relative.parts) == 2
                and relative.parts[0] == "peer-insights"
                and artifact_path.suffix == ".json"
            ):
                allowed.append((artifact_path, "peer-insights"))
            elif (
                len(relative.parts) == 2
                and relative.parts[0] == "console-annotations"
                and artifact_path.suffix == ".json"
            ):
                allowed.append((artifact_path, "console-annotations"))
            else:
                forbidden.append(artifact_path)
        if forbidden:
            return [
                _doctor_check(
                    "lifecycle",
                    "fail",
                    "LEARNING_DISABLED_CROSS_RUN_ARTIFACT_PRESENT",
                    "start-new-run",
                )
            ]
        try:
            for artifact_path, expected_kind in allowed:
                artifact = _canonical_read(artifact_path)
                namespace_mismatch = (
                    canonical_json(artifact.get("namespace"))
                    != canonical_json(session.get("namespace"))
                )
                if expected_kind == "console-annotations" and session.get("namespace") is None:
                    validate_memory_namespace(
                        artifact.get("namespace"), f"{artifact_path}:$.namespace"
                    )
                    namespace_mismatch = False
                if (
                    artifact.get("schema_version") != MEMORY_SCHEMA_VERSION
                    or artifact.get("kind") != expected_kind
                    or artifact.get("run_id") != session["run_id"]
                    or artifact.get("session_digest") != session["content_digest"]
                    or namespace_mismatch
                ):
                    fail(
                        "disabled-mode runtime artifact has mismatched authority",
                        str(artifact_path),
                    )
                verify_artifact_seal(artifact, str(artifact_path))
                if expected_kind == "peer-insights":
                    target_id = expect_stable_id(
                        artifact.get("target_assignment_id"),
                        f"{artifact_path}:$.target_assignment_id",
                    )
                    if artifact_path.name != f"{target_id}.json":
                        fail(
                            "peer artifact filename must equal its target assignment",
                            str(artifact_path),
                        )
                else:
                    source_digest = expect_digest(
                        artifact.get("source_observations_digest"),
                        f"{artifact_path}:$.source_observations_digest",
                    )
                    if artifact_path.name != f"{source_digest.split(':', 1)[1]}.json":
                        fail(
                            "console annotation filename must equal its source digest",
                            str(artifact_path),
                        )
                    if artifact.get("memory_selection_digest") is not None:
                        fail(
                            "disabled cross-run memory cannot authorize console matches",
                            f"{artifact_path}:$.memory_selection_digest",
                        )
                    for index, raw in enumerate(
                        expect_list(
                            artifact.get("annotations"),
                            f"{artifact_path}:$.annotations",
                        )
                    ):
                        annotation = expect_object(
                            raw, f"{artifact_path}:$.annotations[{index}]"
                        )
                        if (
                            annotation.get("status") != "unexplained-console"
                            or annotation.get("memory_id") is not None
                            or annotation.get("memory_record_digest") is not None
                        ):
                            fail(
                                "disabled cross-run console classification must remain local and unexplained",
                                f"{artifact_path}:$.annotations[{index}]",
                            )
        except HarnessError as exc:
            return [
                _doctor_check(
                    "lifecycle", "fail", exc.error_code, "start-new-run"
                )
            ]
        return [
            _doctor_check(
                "lifecycle",
                "disabled",
                (
                    "LEARNING_SESSION_UNCONFIGURED"
                    if session["reason"] == "memory-not-configured"
                    else "LEARNING_SESSION_DISABLED"
                ),
                (
                    "memory-enable"
                    if session["reason"] == "memory-not-configured"
                    else "none"
                ),
            )
        ]
    recall, plan, selection = _recall_state(run_dir, session)
    packets, packet_index, packet_set = _packet_state(
        run_dir, plan, selection
    )
    feedback, feedback_value = _feedback_state(
        run_dir,
        session,
        plan,
        selection,
        packet_index,
        packet_set,
    )
    retention = diagnose_retention(
        run_dir,
        session,
        plan,
        selection,
        packet_index,
        feedback_value,
    )
    return [recall, packets, feedback, *retention]


def diagnose_memory(
    workspace_root: Path | str, *, run_id: str | None = None
) -> dict[str, Any]:
    """Produce sealed, actionable health for project and optional run memory."""

    from .store import MemoryStore

    workspace = _workspace_root(workspace_root)
    checks: list[dict[str, str]] = []
    ignore = qa_gitignore_health(workspace)
    checks.append(
        _doctor_check(
            "gitignore", ignore["status"], ignore["code"], ignore["next_action"]
        )
    )
    config: dict[str, Any] | None = None
    config_path = memory_configuration_path(workspace)
    if not config_path.is_file():
        checks.append(
            _doctor_check(
                "config", "fail", "MEMORY_CONFIG_MISSING", "memory-enable"
            )
        )
    else:
        try:
            config = validate_memory_configuration(_canonical_read(config_path), workspace)
            checks.append(
                _doctor_check("config", "pass", "MEMORY_CONFIG_VALID", "none")
            )
        except HarnessError as exc:
            checks.append(
                _doctor_check("config", "fail", exc.error_code, "memory-enable")
            )
    if config is None:
        checks.append(
            _doctor_check(
                "catalog", "blocked", "MEMORY_CONFIG_REQUIRED", "memory-enable"
            )
        )
    elif config["memory"]["mode"] == "off":
        checks.append(
            _doctor_check("catalog", "disabled", "MEMORY_MODE_OFF", "none")
        )
    else:
        try:
            MemoryStore(
                config["memory"]["memory_dir"],
                config["memory"]["namespace"],
            ).load()
            checks.append(
                _doctor_check("catalog", "pass", "MEMORY_CATALOG_VALID", "none")
            )
        except HarnessError as exc:
            checks.append(
                _doctor_check("catalog", "fail", exc.error_code, "memory-enable")
            )
    stable_run_id = None
    if run_id is not None:
        stable_run_id = expect_stable_id(run_id, "--run-id")
        run_dir = workspace / ".qa" / "runs" / stable_run_id
        session_path = run_dir / LEARNING_SESSION_RELATIVE_PATH
        if not run_dir.is_dir():
            checks.append(
                _doctor_check("run", "fail", "RUN_DIRECTORY_MISSING", "init-run")
            )
        elif config is None:
            if not session_path.is_file():
                checks.append(
                    _doctor_check(
                        "run",
                        "fail",
                        "LEARNING_SESSION_MISSING",
                        "init-run",
                    )
                )
            else:
                try:
                    session = validate_learning_session(
                        _canonical_read(session_path), run_id=stable_run_id
                    )
                    if session.get("reason") != "memory-not-configured":
                        raise HarnessError(
                            EXIT_VALIDATION,
                            "LEARNING_SESSION_CONFIG_MISMATCH",
                            "configured session requires project config",
                        )
                    checks.append(
                        _doctor_check(
                            "run",
                            "disabled",
                            "LEARNING_SESSION_UNCONFIGURED",
                            "memory-enable",
                        )
                    )
                    checks.extend(_run_lifecycle_checks(run_dir, session))
                except HarnessError as exc:
                    checks.append(
                        _doctor_check("run", "fail", exc.error_code, "init-run")
                    )
        elif not session_path.is_file():
            checks.append(
                _doctor_check(
                    "run",
                    "fail",
                    "LEARNING_SESSION_MISSING",
                    "initialize-learning-session",
                )
            )
        else:
            try:
                session = validate_learning_session(
                    _canonical_read(session_path), config=config, run_id=stable_run_id
                )
                checks.append(
                    _doctor_check(
                        "run",
                        "disabled" if session["effective_mode"] == "off" else "pass",
                        (
                            "LEARNING_SESSION_DISABLED"
                            if session["effective_mode"] == "off"
                            else "LEARNING_SESSION_VALID"
                        ),
                        (
                            "memory-enable"
                            if session.get("reason") == "memory-not-configured"
                            else "none"
                        ),
                    )
                )
                checks.extend(_run_lifecycle_checks(run_dir, session))
            except HarnessError as exc:
                checks.append(
                    _doctor_check(
                        "run", "fail", exc.error_code, "initialize-learning-session"
                    )
                )
    failures = [item for item in checks if item["status"] in {"fail", "blocked"}]
    pending = [item for item in checks if item["status"] in {"pending", "partial"}]
    actionable = failures or pending
    next_action = actionable[0]["next_action"] if actionable else "none"
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "memory-doctor",
            "ok": not failures,
            "command": "memory-doctor",
            "workspace_root": str(workspace),
            "run_id": stable_run_id,
            "status": "unhealthy" if failures else "healthy",
            "checks": checks,
            "next_action": next_action,
        }
    )
