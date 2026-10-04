"""One admitted discovery round, with durable starts and teardown before success."""
from __future__ import annotations

import time
import signal
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..core import HarnessError, SCHEMA_VERSION, document_digest, fail, has_secret, seal_artifact, verify_artifact_seal
from .mapper_discovery import (MAX_ACTIONS, ROOT, load_resource, load_rounds, normalize_url,
                              origin, physical_path, read_native, round_path, seed_actions,
                              validate_operations, write_native)
from .host_executor import HostFailure, _has_unredacted_credential_field, make_browser_host


def now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def stop_discovery(run_dir: Path, reason: str, *, number: int, reasons: list[str], unknowns: list[str], cleanup: str) -> dict:
    resource = load_resource(run_dir)
    value = seal_artifact({"schema_version": SCHEMA_VERSION, "kind": "mapper-discovery-stop",
        "run_id": run_dir.name, "resource_digest": document_digest(resource), "round": number,
        "reason": reason, "reasons": reasons, "unknowns": unknowns, "cleanup": cleanup})
    if has_secret(value):
        fail("discovery stop contains secret-like content", "mapper-discovery-stop")
    write_native(run_dir, ROOT / "stop.json", value)
    return {"ok": False, "status": "blocked", **value}


def execute_mapper_discovery(args: Any, emit: Any) -> int:
    run = Path(args.run_dir)
    resource = load_resource(run)
    number = args.round
    directory = round_path(number)
    if args.cdp_endpoint != resource["endpoint"] or args.max_actions != MAX_ACTIONS:
        fail("discovery execution differs from sealed resource or operation bound", "mapper-discovery")
    if physical_path(run, ROOT / "stop.json").exists():
        emit({"ok": False, "status": "blocked", **read_native(run, ROOT / "stop.json")})
        return 0
    if physical_path(run, directory / "receipt.json").exists():
        _, receipts, _ = load_rounds(run, through=number)
        emit({"ok": True, "status": "completed", "receipt": receipts[-1], "reused": True})
        return 0
    if number == 1:
        write_native(run, directory / "actions.json", seed_actions(resource))
    actions = read_native(run, directory / "actions.json")
    verify_artifact_seal(actions, "discovery-actions")
    observations: list[dict] = []
    prior = None
    if number > 1:
        _, receipts, observations = load_rounds(run, through=number - 1)
        prior = document_digest(receipts[-1])
        draft = read_native(run, round_path(number - 1) / "draft.json")
        if draft["disposition"] != "probe" or draft["operations"] != actions["operations"]:
            fail("discovery round differs from approved prior draft", "discovery-actions")
    if (actions["round"] != number or actions["run_id"] != run.name
            or actions["schema_version"] != SCHEMA_VERSION or actions["kind"] != "mapper-discovery-actions"
            or actions["resource_digest"] != document_digest(resource) or actions["previous_receipt_digest"] != prior):
        fail("discovery action authority is stale", "discovery-actions")
    validate_operations(actions["operations"], resource, observations)
    if number == 1 and actions != seed_actions(resource):
        fail("seed navigation and inspection are required", "discovery-actions")
    starts = physical_path(run, directory / "starts")
    if starts.exists() and any(starts.iterdir()):
        emit(stop_discovery(run, "mapper-discovery-reconciliation-required", number=number,
            reasons=["An admitted browser attempt has no confirmed round receipt."], unknowns=["Browser completion and teardown are unproven."], cleanup="pending"))
        return 0
    adapter = None
    cleanup = "pending"
    reason = None
    evidence: list[dict] = []
    started_at = time.monotonic()
    def cancel(_signal, _frame):
        raise HostFailure("discovery-cancelled")
    previous_signals = {sig: signal.signal(sig, cancel) for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        # Admission itself is durable before creating any adapter or attaching.
        if not write_native(run, directory / "starts" / "attempt.json", {"actions_digest": document_digest(actions)}):
            reason = "mapper-discovery-reconciliation-required"
            raise HostFailure("discovery-admission-already-recorded")
        adapter = make_browser_host(resource["browser_backend"])
        adapter.call("attach", endpoint=resource["endpoint"], target_id=resource["target_id"],
                     allowed_origins=resource["allowed_origins"], expected_cdp_endpoint_id=resource["endpoint_id"],
                     discovery=True, run_dir=str(run), run_id=run.name)
        for index, operation in enumerate(actions["operations"], 1):
            # Revalidate immutable current lineage before every browser call.
            if load_resource(run) != resource:
                raise HostFailure("discovery-authority-changed")
            if not adapter.call("preflight", action=operation)["supported"]:
                raise HostFailure("unsupported-discovery-operation")
            write_native(run, directory / "starts" / f"{index:04d}.json", {"actions_digest": document_digest(actions), "operation": index})
            observed = adapter.call("execute", action=operation)
            if (has_secret(observed) or _has_unredacted_credential_field(observed)
                    or observed.get("target_id") != resource["target_id"]
                    or observed.get("cdp_endpoint_id") != resource["endpoint_id"]
                    or origin(normalize_url(observed["url"])) not in resource["allowed_origins"]):
                raise HostFailure("browser-evidence-needs-redaction-or-identity-reconciliation")
            evidence_id = f"mapper-r{number:04d}-o{index:04d}"
            relative = directory / "observations" / f"{index:04d}.json"
            observation = {**observed, "evidence_id": evidence_id, "operation": operation}
            # Destinations are attributed to this exact inspection, never to model prose.
            for link in observation.get("links", []):
                link["evidence_id"] = evidence_id
            write_native(run, relative, observation)
            descriptor = {"evidence_id": evidence_id, "kind": "ui", "redaction_status": "reviewed-safe", "path": relative.as_posix()}
            evidence.append({"descriptor": descriptor, "descriptor_digest": document_digest(descriptor), "observation_digest": document_digest(observation)})
    except (HostFailure, HarnessError, OSError):
        reason = reason or "mapper-discovery-blocked"
    finally:
        for sig, previous in previous_signals.items():
            signal.signal(sig, previous)
        if adapter is not None:
            try:
                adapter.close()
                if adapter.teardown_confirmed:
                    cleanup = "confirmed"
            except HostFailure:
                reason = "mapper-discovery-reconciliation-required"
    if reason or cleanup != "confirmed":
        emit(stop_discovery(run, reason or "mapper-discovery-reconciliation-required", number=number,
             reasons=["The native browser discovery attempt could not complete safely."],
             unknowns=[] if cleanup == "confirmed" else ["Host teardown is unproven."], cleanup=cleanup))
    else:
        receipt = seal_artifact({"schema_version": SCHEMA_VERSION, "kind": "mapper-discovery-receipt",
            "run_id": run.name, "round": number, "resource_digest": document_digest(resource),
            "actions_digest": document_digest(actions), "executor": "worker-host-for-mapper",
            "observed_at": now(), "duration_ms": round((time.monotonic() - started_at) * 1000),
            "cleanup": cleanup, "evidence": evidence})
        write_native(run, directory / "receipt.json", receipt)
        emit({"ok": True, "status": "completed", "receipt": receipt, "reused": False})
    return 0
