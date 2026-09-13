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
    verify_artifact_seal,
)
from .authority import load_finalization_authority
from ..memory import (
    bind_memory,
    build_memory_query,
    build_plan_memory_query,
    retrieve_memory,
    validate_console_observations,
    validate_memory_artifact,
)
from ..memory.candidates import derive_memory_candidates
from ..memory.configuration import (
    LEARNING_CANDIDATES_RELATIVE_PATH,
    LEARNING_REPORT_RELATIVE_PATH,
    LEARNING_SESSION_RELATIVE_PATH,
    MEMORY_PROMOTION_RELATIVE_PATH,
    MEMORY_REVIEW_QUEUE_RELATIVE_PATH,
    build_memory_review_queue,
    enable_memory,
    load_memory_configuration,
    memory_configuration_path,
    resolve_workspace_from_run_dir,
    validate_learning_session,
)
from ..memory.doctor import diagnose_memory
from ..memory.review import (
    validate_learning_report,
    validate_memory_review_approval,
    validate_memory_review_queue,
)
from ..memory.operations import (
    forget_memory,
    inspect_memory,
    promote_memory,
    prune_memory,
)
from ..memory.review_transaction import (
    REVIEW_OUTPUT_RELATIVE_PATHS,
    REVIEW_TRANSACTION_RELATIVE_PATH,
    build_review_transaction,
    review_output_state,
    validate_review_outputs,
    validate_review_transaction,
)
from ..memory.run_finalization_artifacts import (
    persist_finalization_artifacts,
    read_canonical_finalization_artifact,
)
from ..memory.store import init_memory_store
from ..memory.store import MemoryStore
from ..orchestration.storage import validate_run_layout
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


def _memory_enable(args: Any, emit: Emit) -> int:
    config, catalog = enable_memory(
        args.workspace_root,
        mode=args.mode,
        namespace_id=args.namespace_id,
        application=args.application,
        environment_class=args.environment_class,
        tenant=args.tenant,
        workflow_reuse=getattr(args, "workflow_reuse", False),
    )
    emit(
        {
            "ok": True,
            "command": "memory-enable",
            "config": str(memory_configuration_path(args.workspace_root)),
            "config_digest": config["content_digest"],
            "memory_dir": config["memory"]["memory_dir"],
            "namespace_id": config["memory"]["namespace"]["namespace_id"],
            "mode": config["memory"]["mode"],
            "catalog_digest": None if catalog is None else catalog["content_digest"],
        }
    )
    return EXIT_OK


def _memory_doctor(args: Any, emit: Emit) -> int:
    diagnosis = diagnose_memory(args.workspace_root, run_id=args.run_id)
    emit(diagnosis)
    return EXIT_OK if diagnosis["ok"] else EXIT_GATE


def _review_output_paths(run_dir: Path) -> dict[str, Path]:
    paths = {
        field: run_dir / relative_path
        for field, relative_path in REVIEW_OUTPUT_RELATIVE_PATHS.items()
    }
    learning_dir = run_dir / "learning"
    if learning_dir.is_symlink() or any(path.is_symlink() for path in paths.values()):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_PATH_UNSAFE",
            "memory review paths must not be symlinks",
            path=str(learning_dir),
        )
    return paths


def _initial_review_lineage(
    run_dir: Path,
    session: dict[str, Any],
    candidates: dict[str, Any],
    queue: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    promotion_path = run_dir / MEMORY_PROMOTION_RELATIVE_PATH
    report_path = run_dir / LEARNING_REPORT_RELATIVE_PATH
    promotion = validate_memory_artifact(
        read_canonical_finalization_artifact(promotion_path),
        "memory-promotion",
        candidates=candidates,
    )
    report = validate_learning_report(
        read_canonical_finalization_artifact(report_path)
    )
    expected_queue = validate_memory_review_queue(
        build_memory_review_queue(session, candidates, promotion),
        session=session,
        candidates=candidates,
    )
    expected_report = {
        "run_id": queue["run_id"],
        "session_digest": session["content_digest"],
        "candidates_digest": candidates["content_digest"],
        "review_queue_digest": queue["content_digest"],
        "review_receipt_digest": None,
        "promotion_digest": promotion["content_digest"],
        "evaluated_at": promotion["evaluated_at"],
        "status": "partial",
        "next_action": "memory-review",
    }
    actual_report = {key: report[key] for key in expected_report}
    if (
        canonical_json(expected_queue) != canonical_json(queue)
        or canonical_json(actual_report) != canonical_json(expected_report)
        or report["catalog_health"]["catalog_digest"] != queue["catalog_digest"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_INITIAL_LINEAGE_MISMATCH",
            "initial promotion, review queue, and learning report do not share exact lineage",
            path=str(run_dir / "learning"),
        )
    return promotion, report


def _emit_review(
    receipt: dict[str, Any], paths: dict[str, Path], emit: Emit
) -> int:
    decisions = receipt["decisions"]
    emit(
        {
            "ok": True,
            "command": "memory-review",
            "receipt": str(paths["receipt"]),
            "receipt_digest": receipt["content_digest"],
            "promotion": str(paths["promotion"]),
            "report": str(paths["report"]),
            "status": receipt["status"],
            "approved": len(decisions["approve"]),
            "rejected": len(decisions["reject"]),
            "held": len(decisions["hold"]),
            "terminal_held": len(receipt["terminal_held"]),
            "next_action": receipt["next_action"],
        }
    )
    return EXIT_OK


def _memory_review(args: Any, emit: Emit) -> int:
    workspace, run_id = resolve_workspace_from_run_dir(args.run_dir)
    run_dir = Path(args.run_dir).expanduser().resolve()
    validate_run_layout(workspace, run_id)
    config = load_memory_configuration(workspace)
    session = validate_learning_session(
        read_canonical_finalization_artifact(
            run_dir / LEARNING_SESSION_RELATIVE_PATH
        ),
        config=config,
        run_id=run_id,
    )
    if session["effective_mode"] != "read-write":
        raise HarnessError(
            EXIT_GATE,
            "MEMORY_REVIEW_AUTHORITY_DENIED",
            "memory review requires effective read-write authority",
            path=str(run_dir / LEARNING_SESSION_RELATIVE_PATH),
            details={
                "effective_mode": session["effective_mode"],
                "next_action": "none",
            },
        )
    final_report = expect_object(
        read_canonical_finalization_artifact(run_dir / "report.json"),
        "report:$",
    )
    if final_report.get("completion_status") != "complete" or "content_digest" not in final_report:
        raise HarnessError(
            EXIT_GATE,
            "MEMORY_REVIEW_FINALIZED_RUN_REQUIRED",
            "memory review requires a sealed complete final report",
            path=str(run_dir / "report.json"),
            details={"next_action": "finalize"},
        )
    verify_artifact_seal(final_report, "report:$")
    candidates_path = run_dir / LEARNING_CANDIDATES_RELATIVE_PATH
    candidates = validate_memory_artifact(
        read_canonical_finalization_artifact(candidates_path),
        "memory-candidates",
    )
    if (
        candidates["run_id"] != run_id
        or candidates["authority_digests"].get("report")
        != document_digest(final_report)
        or canonical_json(candidates["namespace"])
        != canonical_json(session["namespace"])
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_FINAL_AUTHORITY_MISMATCH",
            "memory candidates are not bound to the exact finalized run",
            path=str(candidates_path),
        )
    queue_path = run_dir / MEMORY_REVIEW_QUEUE_RELATIVE_PATH
    queue = validate_memory_review_queue(
        read_canonical_finalization_artifact(queue_path),
        session=session,
        candidates=candidates,
    )
    if queue["status"] != "pending":
        raise HarnessError(
            EXIT_GATE,
            "MEMORY_REVIEW_NOT_PENDING",
            "memory review queue has no pending candidates",
            path=str(queue_path),
            details={"next_action": "none"},
        )
    approval = validate_memory_review_approval(
        read_canonical_finalization_artifact(
            Path(args.approval_file).expanduser().resolve()
        ),
        queue=queue,
        session=session,
        candidates=candidates,
    )
    paths = _review_output_paths(run_dir)
    initial_promotion, initial_report = _initial_review_lineage(
        run_dir, session, candidates, queue
    )
    transaction_path = run_dir / REVIEW_TRANSACTION_RELATIVE_PATH
    any_outputs, _ = review_output_state(paths)
    store = MemoryStore(
        config["memory"]["memory_dir"], config["memory"]["namespace"]
    )
    if transaction_path.exists() or transaction_path.is_symlink():
        transaction = validate_review_transaction(
            read_canonical_finalization_artifact(transaction_path),
            session=session,
            candidates=candidates,
            queue=queue,
            approval=approval,
            initial_promotion=initial_promotion,
            initial_report=initial_report,
            path=transaction_path,
        )
    else:
        if any_outputs:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_PARTIAL_STATE",
                "review outputs without a recovery transaction are unsafe",
                path=str(paths["receipt"].parent),
                details={"next_action": "memory-doctor"},
            )
        transaction = build_review_transaction(
            session=session,
            candidates=candidates,
            queue=queue,
            approval=approval,
            initial_promotion=initial_promotion,
            initial_report=initial_report,
            catalog_before=store.load(),
        )
        persist_finalization_artifacts(
            run_dir, [(REVIEW_TRANSACTION_RELATIVE_PATH, transaction)]
        )

    _, complete = validate_review_outputs(paths, transaction)
    receipt = transaction["outputs"]["receipt"]
    if complete:
        current = store.load()
        if current["content_digest"] != transaction["catalog_after_digest"]:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_REVIEW_RECOVERY_CONFLICT",
                "completed review outputs do not match the live catalog",
                path=str(transaction_path),
                details={
                    "expected": transaction["catalog_after_digest"],
                    "actual": current["content_digest"],
                },
            )
        return _emit_review(receipt, paths, emit)

    promotion = promote_memory(
        transaction["approved_candidates"],
        config["memory"]["memory_dir"],
        {
            "approved": [
                item["candidate_id"]
                for item in approval["decisions"]
                if item["decision"] == "approve"
            ],
            "details": {
                item["candidate_id"]: item["details"]
                for item in approval["decisions"]
                if item["decision"] == "approve"
            },
        },
        expected_catalog_digest=approval["expected_catalog_digest"],
        evaluated_at=approval["evaluated_at"],
        catalog_before=transaction["catalog_before"],
    )
    if canonical_json(promotion) != canonical_json(
        transaction["outputs"]["promotion"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_REVIEW_RECOVERY_CONFLICT",
            "promotion recovery differs from the sealed review transaction",
            path=str(transaction_path),
        )
    persist_finalization_artifacts(
        run_dir,
        [
            (relative_path, transaction["outputs"][field])
            for field, relative_path in REVIEW_OUTPUT_RELATIVE_PATHS.items()
        ],
    )
    return _emit_review(receipt, paths, emit)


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
    namespace = _catalog_namespace(args.memory_dir, args.namespace_id)
    limits = {
        "per_kind": args.per_kind_limit,
        "total": args.total_limit,
        "max_bytes": args.max_bytes,
    }
    expected_phase = "plan" if args.plan is not None else "mapper"
    if args.phase is not None and args.phase != expected_phase:
        raise HarnessError(
            EXIT_USAGE,
            "USAGE_ERROR",
            "--phase must match the selected --intake or --plan source",
            path="--phase",
            details={"expected": expected_phase, "received": args.phase},
        )
    if args.plan is not None:
        if args.selector:
            raise HarnessError(
                EXIT_USAGE,
                "USAGE_ERROR",
                "plan-phase queries derive selectors from the sealed plan",
                path="--selector",
            )
        plan = validate_plan(read_json(args.plan), "plan:$")
        query = build_plan_memory_query(
            plan, namespace, limits, as_of=args.as_of
        )
    else:
        intake = validate_intake(read_json(args.intake), "intake:$")
        query = build_memory_query(
            intake,
            namespace,
            _parse_selectors(args.selector),
            limits,
            phase="mapper",
            as_of=args.as_of,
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
        evaluated_at=args.evaluated_at,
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
        evaluated_at=args.evaluated_at,
        source_plan=validate_plan(read_json(args.plan), "plan:$"),
    )
    atomic_write_json(args.out, receipt)
    emit(
        {
            "ok": True,
            "command": "memory-promote",
            "output": str(args.out),
            "activated": len(receipt.get("activated", [])),
            "updated_active": len(receipt.get("updated-active", [])),
            "aggregated_pending": len(receipt.get("aggregated-pending", [])),
            "quarantined": len(receipt.get("quarantined", [])),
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
    "memory-enable": _memory_enable,
    "memory-doctor": _memory_doctor,
    "memory-review": _memory_review,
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
