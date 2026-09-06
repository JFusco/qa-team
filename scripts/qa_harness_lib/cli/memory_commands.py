"""CLI handlers for the opt-in cross-run QA memory sidecars."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

from ..core import (
    EXIT_GATE,
    EXIT_OK,
    EXIT_USAGE,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    document_digest,
    expect_object,
    expect_stable_id,
    expect_string,
    read_json,
)
from .authority import load_finalization_authority
from ..memory import (
    bind_memory,
    build_memory_query,
    retrieve_memory,
    validate_console_observations,
    validate_memory_artifact,
)
from ..memory.candidates import derive_memory_candidates
from ..memory.operations import (
    forget_memory,
    inspect_memory,
    promote_memory,
    prune_memory,
)
from ..memory.store import init_memory_store
from ..planning.intake import validate_intake
from ..planning.plan import validate_plan

Emit = Callable[[Any], None]

_SELECTOR_ALIASES = {
    "memory_kind": "memory_kinds",
    "memory_kinds": "memory_kinds",
    "case_id": "case_ids",
    "scope_id": "scope_ids",
    "module_id": "module_ids",
    "workflow_id": "workflow_ids",
    "finding_key": "finding_keys",
    "route_pattern": "route_patterns",
    "state_id": "state_ids",
    "action_id": "action_ids",
    "checkpoint_id": "checkpoint_ids",
    "browser_profile": "browser_profiles",
    "persona": "personas",
    "term": "terms",
}


def _namespace(namespace_id: str, application: str, environment_class: str, tenant: str | None) -> dict[str, Any]:
    return {
        "namespace_id": expect_stable_id(namespace_id, "--namespace-id"),
        "application": expect_string(application, "--application"),
        "environment_class": environment_class,
        "tenant": tenant,
    }


def _parse_selectors(values: list[str]) -> dict[str, list[str]]:
    selectors: dict[str, list[str]] = {}
    for index, raw in enumerate(values):
        if "=" not in raw:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "--selector must use KEY=VALUE",
                path=f"--selector[{index}]",
            )
        key, value = raw.split("=", 1)
        canonical_key = _SELECTOR_ALIASES.get(key.strip(), key.strip())
        if canonical_key not in set(_SELECTOR_ALIASES.values()):
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "unsupported memory selector",
                path=f"--selector[{index}]",
                details={"allowed": sorted(_SELECTOR_ALIASES)},
            )
        selector = expect_string(value, f"--selector[{index}]")
        selectors.setdefault(canonical_key, []).append(selector)
    return {key: sorted(set(items)) for key, items in sorted(selectors.items())}


def _memory_init(args: Any, emit: Emit) -> int:
    namespace = _namespace(
        args.namespace_id,
        args.application,
        args.environment_class,
        args.tenant,
    )
    catalog = init_memory_store(args.memory_dir, namespace)
    emit(
        {
            "ok": True,
            "command": "memory-init",
            "namespace_id": namespace["namespace_id"],
            "catalog": str(args.memory_dir / namespace["namespace_id"] / "catalog.json"),
            "catalog_digest": catalog["content_digest"],
        }
    )
    return EXIT_OK


def _memory_query(args: Any, emit: Emit) -> int:
    intake = validate_intake(read_json(args.intake), "intake:$")
    namespace = _catalog_namespace(args.memory_dir, args.namespace_id)
    query = build_memory_query(
        intake,
        namespace,
        _parse_selectors(args.selector),
        {
            "per_kind": args.per_kind_limit,
            "total": args.total_limit,
            "max_bytes": args.max_bytes,
        },
    )
    atomic_write_json(args.out, query)
    emit(
        {
            "ok": True,
            "command": "memory-query",
            "output": str(args.out),
            "query_digest": query["content_digest"],
        }
    )
    return EXIT_OK


def _memory_retrieve(args: Any, emit: Emit) -> int:
    query = validate_memory_artifact(read_json(args.query), "memory-query")
    results = retrieve_memory(query, args.memory_dir)
    atomic_write_json(args.out, results)
    emit(
        {
            "ok": True,
            "command": "memory-retrieve",
            "output": str(args.out),
            "status": results["status"],
            "matches": len(results.get("matches", [])),
        }
    )
    return EXIT_OK


def _memory_bind(args: Any, emit: Emit) -> int:
    plan = validate_plan(read_json(args.plan), "plan:$")
    results = validate_memory_artifact(read_json(args.results), "memory-results")
    selection = bind_memory(plan, results)
    atomic_write_json(args.out, selection)
    emit(
        {
            "ok": True,
            "command": "memory-bind",
            "output": str(args.out),
            "selected": sum(
                len(item.get("memories", []))
                for item in selection.get("selections", [])
            ),
            "lead_only": len(selection.get("lead_only_matches", [])),
        }
    )
    return EXIT_OK


def _validate_exact_final_report(
    report: Any, expected: dict[str, Any]
) -> dict[str, Any]:
    value = expect_object(report, "report:$")
    if canonical_json(value) != canonical_json(expected):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_FINAL_REPORT_MISMATCH",
            "final report does not equal the canonical report rederived from its authority inputs",
            path="report:$",
            details={
                "expected": document_digest(expected),
                "received": document_digest(value),
            },
        )
    if expected["completion_status"] != "complete":
        raise HarnessError(
            EXIT_GATE,
            "MEMORY_SOURCE_INCOMPLETE",
            "only completed canonical current-schema runs may contribute memory",
            path="report:$.completion_status",
        )
    return expected


def _load_observations(directory: Path | None, plan: dict[str, Any]) -> list[dict[str, Any]]:
    if directory is None:
        return []
    if not directory.is_dir():
        raise HarnessError(EXIT_VALIDATION, "FILE_NOT_FOUND", f"directory does not exist: {directory}", path=str(directory))
    return [
        validate_console_observations(read_json(path), plan=plan)
        for path in sorted(directory.glob("*.json"))
    ]


def _catalog_namespace(memory_dir: Path, namespace_id: str) -> dict[str, Any]:
    inspected = inspect_memory(memory_dir, namespace_id)
    catalog = inspected.get("catalog", inspected)
    namespace = catalog.get("namespace")
    if namespace is None:
        namespace = {
            key: catalog.get(key)
            for key in ("namespace_id", "application", "environment_class", "tenant")
        }
    return namespace


def _derive_candidates_from_sources(
    args: Any, namespace: dict[str, Any]
) -> dict[str, Any]:
    authority = load_finalization_authority(args)
    plan = authority["plan"]
    report = _validate_exact_final_report(read_json(args.report), authority["report"])
    return derive_memory_candidates(
        plan,
        ledger=authority["ledger"],
        handoffs=authority["handoffs"],
        triage=authority["triage"],
        report=report,
        observations=_load_observations(args.observations_dir, plan),
        namespace=namespace,
    )


def _memory_candidates(args: Any, emit: Emit) -> int:
    candidates = _derive_candidates_from_sources(
        args,
        _catalog_namespace(args.memory_dir, args.namespace_id),
    )
    atomic_write_json(args.out, candidates)
    emit(
        {
            "ok": True,
            "command": "memory-candidates",
            "output": str(args.out),
            "candidates": len(candidates.get("candidates", [])),
            "source_digest": candidates.get("source_digest"),
        }
    )
    return EXIT_OK


def _promotion_approvals(args: Any) -> Any:
    approved = set(args.approve)
    if args.approval_file is None:
        return sorted(approved)
    value = expect_object(read_json(args.approval_file), "approval-file:$")
    if "approved" not in value:
        details = {
            key: dict(expect_object(item, f"approval-file:$.{key}"))
            for key, item in value.items()
        }
        approved.update(details)
        return {"approved": sorted(approved), "details": details}
    unexpected = set(value) - {"approved", "details"}
    if unexpected:
        raise HarnessError(
            EXIT_VALIDATION,
            "VALIDATION_ERROR",
            "approval file contains an unknown field",
            path="approval-file:$",
            details={"unknown": sorted(unexpected)},
        )
    rows = value.get("approved")
    if not isinstance(rows, list):
        raise HarnessError(
            EXIT_VALIDATION,
            "VALIDATION_ERROR",
            "approval-file approved must be an array",
            path="approval-file:$.approved",
        )
    approved.update(
        expect_string(item, f"approval-file:$.approved[{index}]")
        for index, item in enumerate(rows)
    )
    raw_details = expect_object(value.get("details", {}), "approval-file:$.details")
    details = {
        key: dict(expect_object(item, f"approval-file:$.details.{key}"))
        for key, item in raw_details.items()
    }
    approved.update(details)
    return {"approved": sorted(approved), "details": details}


def _memory_promote(args: Any, emit: Emit) -> int:
    candidates = validate_memory_artifact(
        read_json(args.candidates), "memory-candidates"
    )
    namespace = _catalog_namespace(
        args.memory_dir, candidates["namespace"]["namespace_id"]
    )
    rederived = _derive_candidates_from_sources(args, namespace)
    if canonical_json(rederived) != canonical_json(candidates):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_CANDIDATES_SOURCE_MISMATCH",
            "memory candidates do not match their canonical source artifacts",
            path="candidates:$",
            details={
                "expected": rederived["content_digest"],
                "received": candidates["content_digest"],
            },
        )
    receipt = promote_memory(
        candidates,
        args.memory_dir,
        _promotion_approvals(args),
        expected_catalog_digest=args.expected_catalog_digest,
    )
    atomic_write_json(args.out, receipt)
    emit(
        {
            "ok": True,
            "command": "memory-promote",
            "output": str(args.out),
            "promoted": len(receipt.get("promoted", [])),
            "held": len(receipt.get("held", [])),
            "noop": len(receipt.get("noop", [])),
        }
    )
    return EXIT_OK


def _write_or_emit(args: Any, value: dict[str, Any], emit: Emit, command: str) -> int:
    if args.out:
        atomic_write_json(args.out, value)
        emit({"ok": True, "command": command, "output": str(args.out)})
    else:
        print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))
    return EXIT_OK


def _memory_inspect(args: Any, emit: Emit) -> int:
    value = inspect_memory(args.memory_dir, args.namespace_id, args.memory_id)
    return _write_or_emit(args, value, emit, "memory-inspect")


def _memory_forget(args: Any, emit: Emit) -> int:
    receipt = forget_memory(
        args.memory_dir,
        args.namespace_id,
        args.memory_id,
        args.expected_digest,
        expected_catalog_digest=args.expected_catalog_digest,
    )
    atomic_write_json(args.out, receipt)
    emit({"ok": True, "command": "memory-forget", "output": str(args.out), "memory_id": args.memory_id})
    return EXIT_OK


def _memory_prune(args: Any, emit: Emit) -> int:
    receipt = prune_memory(
        args.memory_dir,
        args.namespace_id,
        as_of=args.as_of,
        expected_catalog_digest=args.expected_catalog_digest,
    )
    atomic_write_json(args.out, receipt)
    emit(
        {
            "ok": True,
            "command": "memory-prune",
            "output": str(args.out),
            "pruned": len(receipt.get("pruned", [])),
        }
    )
    return EXIT_OK


MEMORY_COMMANDS: dict[str, Callable[[Any, Emit], int]] = {
    "memory-init": _memory_init,
    "memory-query": _memory_query,
    "memory-retrieve": _memory_retrieve,
    "memory-bind": _memory_bind,
    "memory-candidates": _memory_candidates,
    "memory-promote": _memory_promote,
    "memory-inspect": _memory_inspect,
    "memory-forget": _memory_forget,
    "memory-prune": _memory_prune,
}

__all__ = ["MEMORY_COMMANDS"]
