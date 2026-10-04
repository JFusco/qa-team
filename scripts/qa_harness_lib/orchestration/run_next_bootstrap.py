"""Deterministic pre-orchestration bootstrap actions for ``run-next``."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    document_digest,
    expect_keys,
    expect_list,
    expect_object,
)
from .bootstrap import (
    build_browser_bootstrap_decision,
    validate_browser_bootstrap_authority,
    validate_browser_bootstrap_bindings,
)
from .resources import validate_browser_resources
from .run_next_authority import read_regular
from .run_next_contract import (
    build_run_next_action,
    command_argv,
    input_schema,
)
from .workflow import build_initial_orchestration_state

__all__ = ["orchestration_start_action"]


def _present(path: Path) -> bool:
    return path.exists() or path.is_symlink()


def _setup_input_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    authorities: Mapping[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    setup_path = run_dir / "orchestration" / "setup.json"
    # Re-enter the reducer after external setup is authored.  Directly emitting
    # orchestration-init here would let an alias-aware setup skip the preflight
    # decision that can only be selected after the setup bytes exist.
    command, argv = command_argv(
        "run-next",
        "--run-dir",
        str(run_dir),
        "--evaluated-at",
        evaluated_at,
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="input-required",
        reason_code="orchestration-setup-required",
        command=command,
        argv=argv,
        paths={"input": setup_path, "packet-index": run_dir / "packets" / "index.json"},
        authorities=authorities,
        required_input=input_schema(
            setup_path,
            f"{SCHEMA_VERSION}#orchestration-setup",
            ["assignments", "browser_resources", "lead", "lead_agent_id"],
        ),
    )


def _preflight_command(
    run_dir: Path,
    plan_path: Path,
    observation_path: Path,
) -> tuple[str, list[str]]:
    return command_argv(
        "browser-bootstrap-preflight",
        "--plan",
        str(plan_path),
        "--run-dir",
        str(run_dir),
        "--input",
        str(observation_path),
    )


def orchestration_start_action(
    *,
    run_dir: Path,
    run_id: str,
    evaluated_at: str,
    plan: dict[str, Any],
    packets: dict[str, dict[str, Any]],
    authorities: dict[str, tuple[Path, Mapping[str, Any]]],
) -> dict[str, Any]:
    """Return the one exact setup, preflight, or initialization action."""

    setup_path = run_dir / "orchestration" / "setup.json"
    if not _present(setup_path):
        return _setup_input_action(
            run_dir=run_dir,
            run_id=run_id,
            evaluated_at=evaluated_at,
            authorities=authorities,
        )

    setup = expect_object(read_regular(setup_path), "orchestration-setup:$")
    from .mapper_discovery import validate_setup_identity
    validate_setup_identity(run_dir, setup)
    expect_keys(
        setup,
        "orchestration-setup:$",
        required={"lead_agent_id", "lead", "browser_resources", "assignments"},
        optional={"authorizations", "parallel_browser_execution"},
    )
    resources = validate_browser_resources(
        expect_list(
            setup["browser_resources"],
            "orchestration-setup:$.browser_resources",
            nonempty=True,
        ),
        "orchestration-setup:$.browser_resources",
    )
    authorities["orchestration-setup"] = (setup_path, setup)

    plan_path = run_dir / "plan.json"
    observation_path = run_dir / "orchestration" / "bootstrap-observation.json"
    decision_path = run_dir / "orchestration" / "browser-bootstrap.json"
    command, argv = _preflight_command(run_dir, plan_path, observation_path)
    if not _present(observation_path):
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="input-required",
            reason_code="browser-bootstrap-observation-required",
            command=command,
            argv=argv,
            paths={
                "decision": decision_path,
                "input": observation_path,
                "setup": setup_path,
            },
            authorities=authorities,
            required_input=input_schema(
                observation_path,
                f"{SCHEMA_VERSION}#browser-bootstrap-observation",
                ["allocations", "coordination"],
            ),
        )

    observation = expect_object(
        read_regular(observation_path), "browser-bootstrap-observation:$"
    )
    expected = build_browser_bootstrap_decision(
        run_id=run_id,
        plan_digest=document_digest(plan),
        observation=observation,
    )
    assignments = expect_list(
        setup["assignments"],
        "orchestration-setup:$.assignments",
        nonempty=True,
    )
    validate_browser_bootstrap_bindings(
        expected, resources, assignments, "browser-bootstrap:$"
    )
    authorities["browser-bootstrap-observation"] = (observation_path, observation)
    if not _present(decision_path):
        return build_run_next_action(
            run_id=run_id,
            evaluated_at=evaluated_at,
            action_kind="command",
            reason_code="browser-bootstrap-preflight-required",
            command=command,
            argv=argv,
            paths={
                "decision": decision_path,
                "input": observation_path,
                "setup": setup_path,
            },
            authorities=authorities,
        )

    bootstrap = validate_browser_bootstrap_authority(
        read_regular(decision_path),
        observation,
        resources,
        assignments,
        expected_run_id=run_id,
        expected_plan_digest=document_digest(plan),
        path="browser-bootstrap:$",
    )
    authorities["browser-bootstrap-decision"] = (decision_path, bootstrap)

    # Validate every setup/packet/bootstrap relationship before emitting the
    # initializing command.  The command then persists this same projection.
    build_initial_orchestration_state(plan, setup, packets, bootstrap)
    command, argv = command_argv(
        "orchestration-init",
        "--plan",
        str(plan_path),
        "--run-dir",
        str(run_dir),
        "--input",
        str(setup_path),
    )
    return build_run_next_action(
        run_id=run_id,
        evaluated_at=evaluated_at,
        action_kind="command",
        reason_code="orchestration-init-required",
        command=command,
        argv=argv,
        paths={
            "browser-bootstrap": decision_path,
            "input": setup_path,
            "orchestration-state": run_dir / "orchestration" / "state.json",
        },
        authorities=authorities,
    )
