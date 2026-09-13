"""Project configuration and run-local authority for QA learning memory."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any, Mapping

from ..constants import SCHEMA_VERSION
from ..core import (
    EXIT_GATE,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    canonical_text,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_keys,
    expect_object,
    expect_stable_id,
    expect_string,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)
from .constants import (
    ENVIRONMENT_CLASSES,
    LEARNING_MODES,
    MEMORY_SCHEMA_VERSION,
    PROMOTION_POLICIES,
)
from .security import validate_memory_namespace, validate_timestamp

CONFIG_KIND = "qa-config"
CONFIG_RELATIVE_PATH = Path(".qa/config.json")
MEMORY_RELATIVE_PATH = Path(".qa/memory")
LEARNING_SESSION_RELATIVE_PATH = Path("learning/session.json")
LEARNING_CANDIDATES_RELATIVE_PATH = Path("learning/candidates.json")
MEMORY_REVIEW_QUEUE_RELATIVE_PATH = Path("learning/review-queue.json")
MEMORY_REVIEW_RECEIPT_RELATIVE_PATH = Path("learning/review-receipt.json")
MEMORY_PROMOTION_RELATIVE_PATH = Path("learning/promotion.json")
LEARNING_REPORT_RELATIVE_PATH = Path("learning/report.json")
MEMORY_REVIEW_PROMOTION_RELATIVE_PATH = Path("learning/review-promotion.json")
LEARNING_REVIEWED_REPORT_RELATIVE_PATH = Path("learning/reviewed-report.json")
EXPIRY_POLICY = "on-run-start"

_MODE_RANK = {"off": 0, "read-only": 1, "read-write": 2}

__all__ = [
    "CONFIG_KIND",
    "CONFIG_RELATIVE_PATH",
    "EXPIRY_POLICY",
    "LEARNING_CANDIDATES_RELATIVE_PATH",
    "LEARNING_REPORT_RELATIVE_PATH",
    "LEARNING_REVIEWED_REPORT_RELATIVE_PATH",
    "LEARNING_SESSION_RELATIVE_PATH",
    "MEMORY_RELATIVE_PATH",
    "MEMORY_PROMOTION_RELATIVE_PATH",
    "MEMORY_REVIEW_QUEUE_RELATIVE_PATH",
    "MEMORY_REVIEW_PROMOTION_RELATIVE_PATH",
    "MEMORY_REVIEW_RECEIPT_RELATIVE_PATH",
    "build_learning_session",
    "build_unconfigured_learning_session",
    "build_memory_configuration",
    "build_memory_review_queue",
    "enable_memory",
    "load_memory_configuration",
    "memory_configuration_path",
    "memory_directory",
    "qa_gitignore_health",
    "require_qa_gitignored",
    "resolve_learning_mode",
    "resolve_workspace_from_run_dir",
    "validate_learning_session",
    "validate_memory_configuration",
    "write_learning_session",
]


def _workspace_root(value: Path | str, *, must_exist: bool = True) -> Path:
    raw = Path(value).expanduser()
    workspace = raw.resolve()
    if must_exist and not workspace.is_dir():
        raise HarnessError(
            EXIT_VALIDATION,
            "WORKSPACE_ROOT_INVALID",
            "workspace root must be an existing directory",
            path=str(raw),
        )
    return workspace


def memory_configuration_path(workspace_root: Path | str) -> Path:
    return _workspace_root(workspace_root, must_exist=False) / CONFIG_RELATIVE_PATH


def memory_directory(workspace_root: Path | str) -> Path:
    return _workspace_root(workspace_root, must_exist=False) / MEMORY_RELATIVE_PATH


def _git(workspace: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", "-C", str(workspace), *arguments],
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise HarnessError(
            EXIT_GATE,
            "MEMORY_GITIGNORE_UNVERIFIABLE",
            "unable to verify the .qa ignore boundary",
            path=str(workspace),
            details={"cause": type(exc).__name__},
        ) from exc


def qa_gitignore_health(workspace_root: Path | str) -> dict[str, Any]:
    """Return a deterministic result for the mandatory `.qa` ignore boundary."""

    workspace = _workspace_root(workspace_root)
    repository = _git(workspace, "rev-parse", "--is-inside-work-tree")
    if repository.returncode != 0 or repository.stdout.strip() != "true":
        return {
            "status": "fail",
            "code": "NOT_GIT_WORKTREE",
            "next_action": "initialize-git-worktree",
        }
    tracked = _git(workspace, "ls-files", "--", ".qa")
    if tracked.returncode != 0:
        return {
            "status": "fail",
            "code": "GIT_INDEX_UNREADABLE",
            "next_action": "repair-git-index",
        }
    if tracked.stdout.strip():
        return {
            "status": "fail",
            "code": "QA_PATH_TRACKED",
            "next_action": "untrack-.qa",
        }
    # Check the directory boundary itself before representative leaves.  Leaf-only
    # rules can otherwise make configuration and catalog probes look safe while
    # leaving run-local learning artifacts trackable.
    for relative in (
        ".qa/",
        ".qa/config.json",
        ".qa/memory/.ignore-check",
        ".qa/runs/.ignore-check",
    ):
        ignored = _git(
            workspace,
            "check-ignore",
            "--quiet",
            "--no-index",
            "--",
            relative,
        )
        if ignored.returncode != 0:
            return {
                "status": "fail",
                "code": "QA_PATH_NOT_IGNORED",
                "next_action": "ignore-.qa",
            }
    return {"status": "pass", "code": "QA_PATH_IGNORED", "next_action": "none"}


def require_qa_gitignored(workspace_root: Path | str) -> None:
    health = qa_gitignore_health(workspace_root)
    if health["status"] != "pass":
        raise HarnessError(
            EXIT_GATE,
            "MEMORY_GITIGNORE_REQUIRED",
            ".qa must be untracked and gitignored before memory can be enabled",
            path=str(memory_configuration_path(workspace_root).parent),
            details=health,
        )


def _canonical_memory_path(value: Any, path: str) -> Path:
    text = expect_string(value, path)
    candidate = Path(text)
    if not candidate.is_absolute() or candidate.name != "memory" or candidate.parent.name != ".qa":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONFIG_PATH_INVALID",
            "memory_dir must be an absolute .qa/memory path",
            path=path,
        )
    resolved = candidate.resolve()
    if str(candidate) != str(resolved):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONFIG_PATH_INVALID",
            "memory_dir must be canonical and must not traverse a symlink",
            path=path,
        )
    return candidate


def build_memory_configuration(
    workspace_root: Path | str,
    *,
    mode: str,
    namespace_id: str,
    application: str,
    environment_class: str,
    tenant: str | None = None,
    workflow_reuse: bool = False,
) -> dict[str, Any]:
    workspace = _workspace_root(workspace_root)
    stable_mode = expect_enum(mode, "mode", LEARNING_MODES)
    namespace = validate_memory_namespace(
        {
            "namespace_id": expect_stable_id(namespace_id, "namespace_id"),
            "application": canonical_text(expect_string(application, "application")),
            "environment_class": expect_enum(
                environment_class, "environment_class", ENVIRONMENT_CLASSES
            ),
            "tenant": (
                None
                if tenant is None
                else canonical_text(expect_string(tenant, "tenant"))
            ),
        },
        "namespace",
    )
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": CONFIG_KIND,
            "memory": {
                "schema_version": MEMORY_SCHEMA_VERSION,
                "mode": stable_mode,
                "memory_dir": str(memory_directory(workspace)),
                "namespace": namespace,
                "promotion_policy": "guarded-hybrid",
                "expiry_policy": EXPIRY_POLICY,
                **({"workflow_reuse": True} if expect_bool(workflow_reuse, "workflow_reuse") else {}),
            },
        }
    )


def validate_memory_configuration(
    value: Any,
    workspace_root: Path | str | None = None,
    path: str = "config:$",
) -> dict[str, Any]:
    config = expect_object(value, path)
    expect_keys(
        config,
        path,
        required={"schema_version", "kind", "memory", "content_digest"},
    )
    if config["schema_version"] != SCHEMA_VERSION:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONFIG_SCHEMA_INCOMPATIBLE",
            "config schema does not match the installed harness",
            path=f"{path}.schema_version",
            details={"expected": SCHEMA_VERSION, "received": config["schema_version"]},
        )
    if config["kind"] != CONFIG_KIND:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONFIG_KIND_INVALID",
            "config kind must be qa-config",
            path=f"{path}.kind",
        )
    memory = expect_object(config["memory"], f"{path}.memory")
    expect_keys(
        memory,
        f"{path}.memory",
        required={
            "schema_version",
            "mode",
            "memory_dir",
            "namespace",
            "promotion_policy",
            "expiry_policy",
        },
        optional={"workflow_reuse"},
    )
    if "workflow_reuse" in memory:
        expect_bool(memory["workflow_reuse"], f"{path}.memory.workflow_reuse")
    if memory["schema_version"] != MEMORY_SCHEMA_VERSION:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_SCHEMA_INCOMPATIBLE",
            "memory schema does not match the installed harness",
            path=f"{path}.memory.schema_version",
            details={
                "expected": MEMORY_SCHEMA_VERSION,
                "received": memory["schema_version"],
            },
        )
    expect_enum(memory["mode"], f"{path}.memory.mode", LEARNING_MODES)
    configured_directory = _canonical_memory_path(
        memory["memory_dir"], f"{path}.memory.memory_dir"
    )
    inferred_workspace = configured_directory.parent.parent
    workspace = (
        inferred_workspace
        if workspace_root is None
        else _workspace_root(workspace_root)
    )
    if configured_directory != memory_directory(workspace):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CONFIG_WORKSPACE_MISMATCH",
            "memory_dir does not match this workspace",
            path=f"{path}.memory.memory_dir",
            details={"expected": str(memory_directory(workspace))},
        )
    validate_memory_namespace(memory["namespace"], f"{path}.memory.namespace")
    expect_enum(
        memory["promotion_policy"],
        f"{path}.memory.promotion_policy",
        PROMOTION_POLICIES,
    )
    if memory["promotion_policy"] != "guarded-hybrid":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PROMOTION_POLICY_INVALID",
            "promotion_policy must be guarded-hybrid",
            path=f"{path}.memory.promotion_policy",
        )
    if memory["expiry_policy"] != EXPIRY_POLICY:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_EXPIRY_POLICY_INVALID",
            "expiry_policy must be on-run-start",
            path=f"{path}.memory.expiry_policy",
        )
    verify_artifact_seal(config, path)
    return config


def load_memory_configuration(
    workspace_root: Path | str, *, require_ignored: bool = True
) -> dict[str, Any]:
    workspace = _workspace_root(workspace_root)
    if require_ignored:
        require_qa_gitignored(workspace)
    return validate_memory_configuration(
        read_json(memory_configuration_path(workspace)), workspace
    )


def enable_memory(
    workspace_root: Path | str,
    *,
    mode: str,
    namespace_id: str,
    application: str,
    environment_class: str,
    tenant: str | None = None,
    workflow_reuse: bool = False,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    from .store import init_memory_store

    workspace = _workspace_root(workspace_root)
    require_qa_gitignored(workspace)
    config_path = memory_configuration_path(workspace)
    if config_path.exists():
        validate_memory_configuration(read_json(config_path), workspace)
    config = build_memory_configuration(
        workspace,
        mode=mode,
        namespace_id=namespace_id,
        application=application,
        environment_class=environment_class,
        tenant=tenant,
        workflow_reuse=workflow_reuse,
    )
    catalog = None
    if mode != "off":
        catalog = init_memory_store(
            Path(config["memory"]["memory_dir"]), config["memory"]["namespace"]
        )
    atomic_write_json(config_path, config)
    return config, catalog


def resolve_learning_mode(configured_mode: str, requested_mode: str | None) -> str:
    configured = expect_enum(configured_mode, "configured_mode", LEARNING_MODES)
    requested = (
        configured
        if requested_mode is None
        else expect_enum(requested_mode, "requested_mode", LEARNING_MODES)
    )
    if _MODE_RANK[requested] > _MODE_RANK[configured]:
        raise HarnessError(
            EXIT_GATE,
            "MEMORY_MODE_ESCALATION",
            "per-run learning authority may only narrow project authority",
            path="requested_mode",
            details={"configured": configured, "requested": requested},
        )
    return requested


def build_learning_session(
    config: Mapping[str, Any],
    run_id: str,
    *,
    as_of: str,
    requested_mode: str | None = None,
) -> dict[str, Any]:
    validated = validate_memory_configuration(dict(config))
    stable_run_id = expect_stable_id(run_id, "run_id")
    memory = validated["memory"]
    effective_mode = resolve_learning_mode(memory["mode"], requested_mode)
    validate_timestamp(as_of, "as_of")
    value: dict[str, Any] = {
        "schema_version": MEMORY_SCHEMA_VERSION,
        "kind": "learning-session",
        "run_id": stable_run_id,
        "as_of": as_of,
        "config_digest": validated["content_digest"],
        "configured_mode": memory["mode"],
        "effective_mode": effective_mode,
        "memory_dir": memory["memory_dir"],
        "namespace": memory["namespace"],
        "promotion_policy": memory["promotion_policy"],
        "expiry_policy": memory["expiry_policy"],
    }
    if memory.get("workflow_reuse") and effective_mode != "off":
        value["workflow_reuse"] = True
    if effective_mode == "off":
        value["reason"] = "effective-mode-off"
    return seal_artifact(value)


def build_unconfigured_learning_session(
    run_id: str, *, as_of: str
) -> dict[str, Any]:
    stable_run_id = expect_stable_id(run_id, "run_id")
    validate_timestamp(as_of, "as_of")
    return seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "learning-session",
            "run_id": stable_run_id,
            "as_of": as_of,
            "configured_mode": "off",
            "effective_mode": "off",
            "reason": "memory-not-configured",
        }
    )


def validate_learning_session(
    value: Any,
    *,
    config: Mapping[str, Any] | None = None,
    run_id: str | None = None,
    path: str = "learning-session:$",
) -> dict[str, Any]:
    session = expect_object(value, path)
    expect_keys(
        session,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "as_of",
            "configured_mode",
            "effective_mode",
            "content_digest",
        },
        optional={
            "config_digest",
            "memory_dir",
            "namespace",
            "promotion_policy",
            "expiry_policy",
            "reason",
            "workflow_reuse",
        },
    )
    if session["schema_version"] != MEMORY_SCHEMA_VERSION:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_SCHEMA_INCOMPATIBLE",
            "learning session schema does not match the installed harness",
            path=f"{path}.schema_version",
        )
    if session["kind"] != "learning-session":
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_SESSION_KIND_INVALID",
            "kind must be learning-session",
            path=f"{path}.kind",
        )
    stable_run_id = expect_stable_id(session["run_id"], f"{path}.run_id")
    validate_timestamp(session["as_of"], f"{path}.as_of")
    if run_id is not None and stable_run_id != expect_stable_id(run_id, "run_id"):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_SESSION_RUN_MISMATCH",
            "learning session run_id does not match the run directory",
            path=f"{path}.run_id",
        )
    configured = expect_enum(
        session["configured_mode"], f"{path}.configured_mode", LEARNING_MODES
    )
    effective = expect_enum(
        session["effective_mode"], f"{path}.effective_mode", LEARNING_MODES
    )
    resolve_learning_mode(configured, effective)
    if "workflow_reuse" in session:
        expect_bool(session["workflow_reuse"], f"{path}.workflow_reuse")
        if effective == "off" and session["workflow_reuse"]:
            raise HarnessError(EXIT_VALIDATION, "REUSE_DISABLED", "Learning off cannot enable workflow reuse")
    authority_fields = {
        "config_digest",
        "memory_dir",
        "namespace",
        "promotion_policy",
        "expiry_policy",
    }
    unconfigured = session.get("reason") == "memory-not-configured"
    if unconfigured:
        if authority_fields & set(session) or configured != "off" or effective != "off":
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_SESSION_UNCONFIGURED_INVALID",
                "unconfigured sessions require mode off without config or namespace authority",
                path=path,
            )
    else:
        missing_authority = sorted(authority_fields - set(session))
        if missing_authority:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_SESSION_AUTHORITY_MISSING",
                "configured learning session is missing authority",
                path=path,
                details=missing_authority,
            )
        expect_digest(session["config_digest"], f"{path}.config_digest")
        _canonical_memory_path(session["memory_dir"], f"{path}.memory_dir")
        validate_memory_namespace(session["namespace"], f"{path}.namespace")
        if session["promotion_policy"] != "guarded-hybrid":
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_PROMOTION_POLICY_INVALID",
                "promotion_policy must be guarded-hybrid",
                path=f"{path}.promotion_policy",
            )
        if session["expiry_policy"] != EXPIRY_POLICY:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_EXPIRY_POLICY_INVALID",
                "expiry_policy must be on-run-start",
                path=f"{path}.expiry_policy",
            )
    if effective == "off" and session.get("reason") not in {
        "effective-mode-off",
        "memory-not-configured",
    }:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_SESSION_DISABLED_INVALID",
            "off sessions require an exact disabled reason",
            path=path,
        )
    if effective != "off" and "reason" in session:
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_SESSION_ENABLED_REASON_INVALID",
            "enabled sessions cannot claim a disabled reason",
            path=f"{path}.reason",
        )
    if "reason" in session:
        reason = expect_string(session["reason"], f"{path}.reason")
        if reason != canonical_text(reason):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_SESSION_REASON_INVALID",
                "reason must use canonical text",
                path=f"{path}.reason",
            )
    if config is not None:
        if unconfigured:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_SESSION_CONFIG_MISMATCH",
                "unconfigured session cannot bind configured project authority",
                path=path,
            )
        validated_config = validate_memory_configuration(dict(config))
        config_memory = validated_config["memory"]
        if session["config_digest"] != validated_config["content_digest"]:
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_SESSION_CONFIG_MISMATCH",
                "learning session is not bound to the current project config",
                path=f"{path}.config_digest",
            )
        if session.get("workflow_reuse", False) != (config_memory.get("workflow_reuse", False) and effective != "off"):
            raise HarnessError(EXIT_VALIDATION, "REUSE_CONFIG_MISMATCH", "Workflow reuse policy differs from configuration")
        expected_fields = {
            "configured_mode": config_memory["mode"],
            "memory_dir": config_memory["memory_dir"],
            "namespace": config_memory["namespace"],
            "promotion_policy": config_memory["promotion_policy"],
            "expiry_policy": config_memory["expiry_policy"],
        }
        for field, expected in expected_fields.items():
            if canonical_json(session[field]) != canonical_json(expected):
                raise HarnessError(
                    EXIT_VALIDATION,
                    "LEARNING_SESSION_CONFIG_MISMATCH",
                    "learning session authority differs from project config",
                    path=f"{path}.{field}",
                )
    verify_artifact_seal(session, path)
    return session


def resolve_workspace_from_run_dir(run_dir: Path | str) -> tuple[Path, str]:
    resolved = Path(run_dir).expanduser().resolve()
    if (
        not resolved.is_dir()
        or resolved.parent.name != "runs"
        or resolved.parent.parent.name != ".qa"
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "RUN_DIRECTORY_INVALID",
            "run directory must be an existing .qa/runs/<run-id> directory",
            path=str(run_dir),
        )
    return resolved.parents[2], expect_stable_id(resolved.name, "run_id")


def write_learning_session(
    run_dir: Path | str,
    config: Mapping[str, Any] | None,
    *,
    as_of: str,
    requested_mode: str | None = None,
) -> tuple[Path, dict[str, Any]]:
    resolved_run = Path(run_dir).expanduser().resolve()
    workspace, stable_run_id = resolve_workspace_from_run_dir(resolved_run)
    validated_config = (
        None
        if config is None
        else validate_memory_configuration(dict(config), workspace)
    )
    if validated_config is None:
        if requested_mode not in {None, "off"}:
            raise HarnessError(
                EXIT_GATE,
                "MEMORY_MODE_ESCALATION",
                "unconfigured learning sessions can only run with mode off",
                path="requested_mode",
            )
        session = build_unconfigured_learning_session(stable_run_id, as_of=as_of)
    else:
        session = build_learning_session(
            validated_config,
            stable_run_id,
            as_of=as_of,
            requested_mode=requested_mode,
        )
    output = resolved_run / LEARNING_SESSION_RELATIVE_PATH
    if output.is_symlink() or output.parent.is_symlink():
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_SESSION_PATH_UNSAFE",
            "learning session path must not be a symlink",
            path=str(output),
        )
    if output.exists():
        existing = validate_learning_session(
            read_json(output), config=validated_config, run_id=stable_run_id
        )
        if canonical_json(existing) != canonical_json(session):
            raise HarnessError(
                EXIT_VALIDATION,
                "LEARNING_SESSION_CONFLICT",
                "existing learning session has different authority",
                path=str(output),
            )
        return output, existing
    atomic_write_json(output, session)
    return output, session

def build_memory_review_queue(
    session: Mapping[str, Any],
    candidates: Mapping[str, Any],
    promotion: Mapping[str, Any],
) -> dict[str, Any]:
    """Bind review-required held outcomes to exact post-promotion authority."""

    from .artifacts import validate_memory_artifact

    session_value = validate_learning_session(session)
    candidate_value = validate_memory_artifact(dict(candidates), "memory-candidates")
    promotion_value = validate_memory_artifact(
        dict(promotion), "memory-promotion", candidates=candidate_value
    )
    if session_value["effective_mode"] != "read-write":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_AUTHORITY_INVALID",
            "review queues require effective read-write authority",
            path="learning-session:$.effective_mode",
        )
    authority = (session_value["run_id"], canonical_json(session_value["namespace"]))
    if any(
        (value["run_id"], canonical_json(value["namespace"])) != authority
        for value in (candidate_value, promotion_value)
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_AUTHORITY_MISMATCH",
            "session, candidates, and promotion authority differ",
            path="memory-review-queue:$",
        )
    candidates_by_id = {
        item["candidate_id"]: item for item in candidate_value["candidates"]
    }
    held = []
    for outcome in promotion_value["held"]:
        candidate = candidates_by_id[outcome["candidate_id"]]
        if candidate["promotion_eligible"] and candidate["review_required"]:
            held.append(
                {
                    "candidate_id": candidate["candidate_id"],
                    "candidate_digest": candidate["content_digest"],
                    "memory_id": candidate["memory_id"],
                    "memory_kind": candidate["memory_kind"],
                    "trigger": "review-required",
                    "reason": outcome["reason"],
                }
            )
    for outcome in promotion_value["quarantined"]:
        candidate = candidates_by_id[outcome["candidate_id"]]
        held.append(
            {
                "candidate_id": candidate["candidate_id"],
                "candidate_digest": candidate["content_digest"],
                "memory_id": candidate["memory_id"],
                "memory_kind": candidate["memory_kind"],
                "trigger": "quarantined",
                "reason": outcome["reason"],
            }
        )
    held.sort(key=lambda item: item["candidate_id"])
    queue = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-review-queue",
            "run_id": session_value["run_id"],
            "session_digest": session_value["content_digest"],
            "namespace": session_value["namespace"],
            "candidates_digest": candidate_value["content_digest"],
            "catalog_digest": promotion_value["catalog_after_digest"],
            "status": "pending" if held else "complete",
            "held": held,
            "next_action": "memory-review" if held else "none",
        }
    )
    return queue
