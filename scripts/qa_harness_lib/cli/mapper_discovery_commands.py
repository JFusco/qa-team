"""Native resource sealing and deterministic application of worker Mapper drafts."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..core import document_digest, expect_keys, expect_object, expect_string_list, fail, seal_artifact
from ..orchestration.mapper_discovery import (MAX_ROUNDS, RESOURCE, ROOT, build_actions, discovery_projection,
    load_rounds, packet_context, physical_path, read_native, round_path,
    seed_actions, validate_operations, validate_read_only_workflows, validate_resource, write_native)
from ..orchestration.mapper_discovery_executor import stop_discovery
from ..orchestration.mapper_execution import build_mapper_result
from ..orchestration.storage import validate_run_layout


def validate_discovery_resource_command(args: Any, emit: Any) -> int:
    run = Path(args.run_dir)
    validate_run_layout(run.parents[2], run.name)
    if Path(args.input) != physical_path(run, ROOT / "resource-input.json") or Path(args.receipt_out) != physical_path(run, RESOURCE):
        fail("resource validation requires canonical physical run paths", "mapper-discovery-resource")
    value = validate_resource(read_native(run, ROOT / "resource-input.json"), run, sealed=False)
    resource = seal_artifact(value)
    write_native(run, RESOURCE, resource)
    write_native(run, round_path(1) / "actions.json", seed_actions(resource))
    emit(resource)
    return 0


def apply_mapper_draft(args: Any, emit: Any) -> int:
    run = Path(args.run_dir)
    directory = round_path(args.round)
    if Path(args.input) != physical_path(run, directory / "draft.json"):
        fail("Mapper draft requires its canonical physical round path", "mapper-draft")
    if physical_path(run, ROOT / "stop.json").exists():
        emit({"ok": False, "status": "blocked", **read_native(run, ROOT / "stop.json")})
        return 0
    resource, receipts, observations = load_rounds(run, through=args.round)
    receipt = receipts[-1]
    draft = expect_object(read_native(run, directory / "draft.json"), "mapper-draft")
    expect_keys(draft, "mapper-draft", required={"round", "authority_digest", "disposition", "operations", "workflows", "reasons", "unknowns"})
    if draft["round"] != args.round or draft["authority_digest"] != document_digest(receipt):
        fail("stale Mapper draft authority", "mapper-draft")
    expect_string_list(draft["reasons"], "mapper-draft.reasons", nonempty=True)
    expect_string_list(draft["unknowns"], "mapper-draft.unknowns")
    if draft["disposition"] not in {"probe", "complete", "blocked"}:
        fail("unsupported Mapper draft disposition", "mapper-draft")
    if draft["disposition"] == "probe":
        if draft["workflows"] != []:
            fail("probe draft cannot supply workflows", "mapper-draft")
        if args.round == MAX_ROUNDS:
            emit(stop_discovery(run, "mapper-discovery-limit-reached", number=args.round,
                 reasons=draft["reasons"], unknowns=draft["unknowns"], cleanup="confirmed"))
            return 0
        operations = validate_operations(draft["operations"], resource, observations)
        write_native(run, round_path(args.round + 1) / "actions.json",
            build_actions(resource, args.round + 1, operations, previous_receipt=document_digest(receipt)))
        emit({"ok": True, "status": "probe", "round": args.round + 1})
        return 0
    if draft["operations"] != []:
        fail("completed or blocked draft cannot request operations", "mapper-draft")
    if draft["disposition"] == "blocked":
        if draft["workflows"] != []:
            fail("blocked draft cannot fabricate workflows", "mapper-draft")
        emit(stop_discovery(run, "mapper-discovery-blocked", number=args.round,
             reasons=draft["reasons"], unknowns=draft["unknowns"], cleanup="confirmed"))
        return 0
    context = packet_context(run)
    validate_read_only_workflows(draft["workflows"], resource, observations, context["packet"])
    discovery, _ = discovery_projection(run)
    result = build_mapper_result(context["packet"], context["source_intake"], discovery,
                                 draft["workflows"], run_dir=run)
    write_native(run, "mapper-result.json", result)
    emit({"ok": True, "status": "complete", "mapper_result_digest": document_digest(result)})
    return 0
