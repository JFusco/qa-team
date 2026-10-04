"""Pre-plan discovery action selection; no assignment lane or browser lease."""
from __future__ import annotations

from pathlib import Path

from ..core import SCHEMA_VERSION, build_agent_identity
from .mapper_discovery import (RESOURCE, ROOT, load_resource, load_rounds, physical_path,
                              read_native, round_path)
from .run_next_contract import build_run_next_action, command_argv, input_schema


def discovery_action(run_dir: Path, run_id: str, evaluated_at: str, packet: dict, authorities: dict) -> dict:
    resource_path = physical_path(run_dir, RESOURCE)
    if not resource_path.exists():
        path = run_dir / ROOT / "resource-input.json"
        command, argv = command_argv("validate", "--kind", "mapper-discovery-resource",
            "--run-dir", str(run_dir), "--input", str(path), "--receipt-out", str(resource_path))
        return build_run_next_action(run_id=run_id, evaluated_at=evaluated_at,
            action_kind="input-required", reason_code="mapper-discovery-resource-required",
            command=command, argv=argv, paths={"discovery-resource": resource_path, "input": path},
            authorities=authorities, required_actor=build_agent_identity(packet["agent_id"], "mapper"),
            required_input=input_schema(path, f"{SCHEMA_VERSION}#mapper-discovery-resource",
                ["run_id", "endpoint", "endpoint_id", "target_id", "allowed_origins"]))
    resource = load_resource(run_dir)
    authorities["discovery-resource"] = (resource_path, resource)
    for number in range(1, 4):
        directory = round_path(number)
        actions_path = physical_path(run_dir, directory / "actions.json")
        if not actions_path.exists() and number != 1:
            from ..core import fail
            fail("missing authorized discovery round", str(actions_path))
        if actions_path.exists():
            authorities[f"discovery-actions-{number}"] = (actions_path, read_native(run_dir, directory / "actions.json"))
        receipt_path = physical_path(run_dir, directory / "receipt.json")
        if not receipt_path.exists():
            command, argv = command_argv("execute-mapper-discovery", "--run-dir", str(run_dir),
                "--round", str(number), "--cdp-endpoint", resource["endpoint"], "--max-actions", "4")
            return build_run_next_action(run_id=run_id, evaluated_at=evaluated_at,
                action_kind="command", reason_code="mapper-discovery-required", command=command, argv=argv,
                paths={"discovery-resource": resource_path, "actions": actions_path, "receipt": receipt_path},
                authorities=authorities, required_actor=build_agent_identity(packet["agent_id"], "mapper"))
        _, receipts, _ = load_rounds(run_dir, through=number)
        authorities[f"discovery-receipt-{number}"] = (receipt_path, receipts[-1])
        draft_path = physical_path(run_dir, directory / "draft.json")
        has_next = number < 3 and physical_path(run_dir, round_path(number + 1) / "actions.json").exists()
        if not has_next:
            command, argv = command_argv("apply-mapper-draft", "--run-dir", str(run_dir), "--round", str(number), "--input", str(draft_path))
            return build_run_next_action(run_id=run_id, evaluated_at=evaluated_at,
                action_kind="input-required", reason_code="mapper-draft-required", command=command, argv=argv,
                paths={"discovery-resource": resource_path, "receipt": receipt_path, "input": draft_path},
                authorities=authorities, required_actor=build_agent_identity(packet["agent_id"], "mapper"),
                required_input=input_schema(draft_path, f"{SCHEMA_VERSION}#mapper-draft",
                    ["round", "authority_digest", "disposition", "operations", "workflows", "reasons", "unknowns"]))
    raise AssertionError("bounded discovery reducer exhausted")
