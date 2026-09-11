#!/usr/bin/env python3
"""Canonical prepared-run fixtures for memory-v2 finalization tests."""

from __future__ import annotations

import copy
import json
import subprocess
from pathlib import Path
from typing import Any

import qa_harness as qh

from qa_harness_lib.core import atomic_write_json
from qa_harness_lib.memory.configuration import enable_memory
from qa_harness_lib.memory.feedback import build_memory_feedback
from qa_harness_lib.memory.lifecycle import (
    initialize_run_learning,
    recall_mapper_memory,
    recall_plan_memory,
)
from qa_harness_lib.memory.run_finalization import finalize_run_learning
from qa_harness_lib.memory.store import MemoryStore
from qa_harness_lib.orchestration.storage import initialize_run_layout

from scripts.tests.unit.harness_result_fixtures import (
    AuthorityHandoffs,
    handoff_fixture,
    orchestration_state_fixture,
    passing_handoff,
    supporting_handoffs,
    triage_fixture,
)
from scripts.tests.unit.test_memory_delivery_v2 import (
    NAMESPACE,
    _completed_authority,
)


AS_OF = "2026-09-02T15:10:00Z"
EVALUATED_AT = "2026-09-02T15:15:00Z"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def insert_record(store: MemoryStore, record: dict[str, Any]) -> None:
    def transform(catalog: dict[str, Any]) -> dict[str, Any]:
        catalog["records"] = [record]
        catalog["generation"] += 1
        return catalog

    store.compare_and_swap(transform)


def canonical_delivery_authority(
    plan: dict[str, Any],
    selection: dict[str, Any],
    *,
    contradiction: bool,
    triage_absent: bool = False,
) -> dict[str, Any]:
    packet_set = qh.build_agent_packets(plan, selection)
    packet_index = qh.build_agent_packet_index(plan, packet_set)
    packet_by_assignment = {
        packet["assignment_id"]: packet for packet in packet_set["packets"]
    }
    if triage_absent:
        functional = passing_handoff(
            "functional", "checkout.rapid-submit.desktop", "functional"
        )
        functional["executions"][0]["evidence"].extend(
            [
                {
                    "evidence_id": "ev-functional-console",
                    "kind": "console",
                    "summary": "No correlated console exception.",
                    "redaction_status": "reviewed-safe",
                },
                {
                    "evidence_id": "ev-functional-network",
                    "kind": "network",
                    "summary": "The synthetic order request completed once.",
                    "redaction_status": "reviewed-safe",
                },
            ]
        )
        handoffs = [("functional.json", functional), *supporting_handoffs()]
    else:
        handoffs = [("functional.json", handoff_fixture()), *supporting_handoffs()]
    bound = []
    for filename, raw_handoff in handoffs:
        handoff = copy.deepcopy(raw_handoff)
        packet = packet_by_assignment[handoff["source"]["agent_id"]]
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        bound.append((filename, handoff))
    orchestration = orchestration_state_fixture(plan, bound)
    accepted = AuthorityHandoffs(bound, orchestration)
    receipts = {
        handoff["attempt_lineage_id"]: qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=orchestration
        )
        for _, handoff in accepted
    }
    triage = None if triage_absent else triage_fixture()
    ledger = qh.merge_run(
        plan,
        accepted,
        triage,
        receipts,
        orchestration_state=orchestration,
    )
    feedback = build_memory_feedback(
        plan=plan,
        memory_selection=selection,
        packet_index=packet_index,
        packets=packet_set,
        validation_receipts=receipts,
        ledger=ledger,
    )
    return {
        "plan": plan,
        "selection": selection,
        "packet_set": packet_set,
        "packet_index": packet_index,
        "receipts": receipts,
        "ledger": ledger,
        "manifest": qh.build_manifest(plan, ledger, None),
        "feedback_entry": feedback["entries"][0],
        "feedback": feedback,
        "handoffs": accepted,
        "triage": triage,
        "orchestration": orchestration,
    }


def prepared_finalization_run(
    root: Path,
    *,
    contradiction: bool = False,
    requested_mode: str | None = None,
    canonical_lifecycle: bool = True,
    triage_absent: bool = False,
) -> dict[str, Any]:
    subprocess.run(
        ["git", "init", "--quiet", str(root)],
        check=True,
        capture_output=True,
        text=True,
    )
    (root / ".gitignore").write_text(".qa/\n", encoding="utf-8")
    enable_memory(
        root,
        mode="read-write",
        namespace_id=NAMESPACE["namespace_id"],
        application=NAMESPACE["application"],
        environment_class=NAMESPACE["environment_class"],
        tenant=NAMESPACE["tenant"],
    )
    authority = _completed_authority(
        memory_kind="workflow" if contradiction else "finding-history"
    )
    run_id = authority["plan"]["run_id"]
    run_dir = initialize_run_layout(root, run_id)["run_dir"]
    session, _ = initialize_run_learning(
        root,
        run_dir,
        run_id,
        as_of=AS_OF,
        requested_mode=requested_mode,
    )
    selection = authority["selection"]
    record = selection["selections"][0]["memories"][0]["record"]
    store = MemoryStore(session["memory_dir"], session["namespace"])
    insert_record(store, record)
    recall_mapper_memory(run_dir, authority["plan"]["contract"]["intake"])
    if canonical_lifecycle:
        atomic_write_json(run_dir / "plan.json", authority["plan"])
        selection = recall_plan_memory(run_dir, authority["plan"])
        if selection is None:
            raise AssertionError("canonical lifecycle fixture did not recall memory")
        authority = canonical_delivery_authority(
            authority["plan"],
            selection,
            contradiction=contradiction,
            triage_absent=triage_absent,
        )
    atomic_write_json(run_dir / "learning" / "selection.json", selection)
    atomic_write_json(run_dir / "packets" / "index.json", authority["packet_index"])
    for packet in authority["packet_set"]["packets"]:
        atomic_write_json(
            run_dir / "packets" / packet["assignment_id"] / "packet.json",
            packet,
        )
    feedback = authority["feedback"]
    if canonical_lifecycle:
        atomic_write_json(run_dir / "learning" / "feedback.json", feedback)
        atomic_write_json(
            run_dir / "orchestration" / "state.json",
            authority["orchestration"],
        )
        for filename, handoff in authority["handoffs"]:
            atomic_write_json(run_dir / "handoffs" / filename, handoff)
        for lineage_id, receipt in authority["receipts"].items():
            atomic_write_json(
                run_dir
                / "orchestration"
                / "handoff-validations"
                / f"{lineage_id}.specialist.json",
                receipt,
            )
        if authority["triage"] is not None:
            atomic_write_json(run_dir / "triage.json", authority["triage"])
        atomic_write_json(run_dir / "ledger.json", authority["ledger"])
    report, _ = qh.finalize_run(
        authority["plan"],
        authority["ledger"],
        authority["manifest"],
        None,
        memory_selection=selection,
        agent_packet_index=authority["packet_index"],
        agent_packets=authority["packet_set"],
        handoff_validation_receipts=authority["receipts"],
        memory_feedback=feedback,
    )
    atomic_write_json(run_dir / "report.json", report)
    return {
        **authority,
        "run_dir": run_dir,
        "session": session,
        "record": record,
        "store": store,
        "feedback": feedback,
        "report": report,
        "handoffs": authority.get("handoffs", []),
        "triage": authority.get("triage", triage_fixture()),
    }


def finalize_prepared_run(value: dict[str, Any]) -> dict[str, Any] | None:
    return finalize_run_learning(
        value["run_dir"],
        value["session"],
        value["plan"],
        value["ledger"],
        value["handoffs"],
        value["triage"],
        value["report"],
        value["feedback"],
        [],
        evaluated_at=EVALUATED_AT,
    )
