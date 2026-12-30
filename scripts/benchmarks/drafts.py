"""Synthetic released runs and the private compact-draft evaluator."""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass
import json
from pathlib import Path
import tempfile

import qa_harness as qh
from qa_harness_lib.execution.handoff_execution import execution_proof_index
from qa_harness_lib.execution.handoff_receipts import validated_handoff_tips
from qa_harness_lib.orchestration.lineage import derive_handoff_execution_proof
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.harness_result_fixtures import (
    handoff_fixture, materialize_handoff_authority_fixture, passing_handoff, supporting_handoffs,
)
from scripts.tests.unit.lead_mid_queue_fixtures import LEASE_EVALUATED_AT, MidQueueFixture
from scripts.tests.unit.test_model_routing_contract import ModelRoutingContractTests
from .paired import encode, fingerprint

CASE = "checkout.rapid-submit.desktop"
CODES = {"duplicate-order-created": "One intended order produced multiple orders",
         "wrong-total": "The reported total differs from the required total"}
COHORTS = {"single": ("clean", "seeded", "interruption"), "multi": ("team", "coalesced")}


class DraftError(ValueError):
    """A benchmark validation failure with a fixed reporting stage."""

    def __init__(self, stage):
        super().__init__(stage)
        self.stage = stage


def _fixture(root, name):
    if name == "interruption":
        f = MidQueueFixture()
        state = f.lead_bound(f.interrupted())
        state = qh.transition_to_lead_fallback(state, f.request(state))
        state = f.complete(state, f.actions[0])
        for action in f.actions[2:]:
            state = qh.start_browser_call(state, f.plan, f.packet, action["action_id"],
                                          evaluated_at=LEASE_EVALUATED_AT)
            state = f.complete(state, action)
        state = f.release(state)
        return f.plan, [("lead.json", f.handoff(state))], state
    plan = plan_fixture(mode="off")
    rows = [("functional.json", handoff_fixture()), *supporting_handoffs()]
    if name == "clean":
        # A second independent observation in one checkpoint exercises queue order.
        actions = plan["workflows"][0]["steps"][1]["execution"]
        actions.append(dict(deepcopy(actions[0]), operation_id="recheck-payment"))
    if name in ("clean", "seeded"):
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = plan["coverage"][:1]
        plan["agent_assignments"] = plan["agent_assignments"][:1]
        refresh_plan_intake(plan)
        rows = rows[:1]
        if name == "clean":
            rows = [("functional.json", passing_handoff("functional", CASE, "a"))]
    elif name == "coalesced":
        plan = ModelRoutingContractTests._coalesced_plan()
        assignment = plan["agent_assignments"][0]
        first, second = [passing_handoff("functional", c, suffix)
                         for c, suffix in zip(assignment["case_ids"], ("first", "second"))]
        first["source"]["agent_id"] = assignment["agent_id"]
        first["executions"].extend(second["executions"])
        first["capture_indexes"].extend(second["capture_indexes"])
        ids = [e["evidence"][0]["evidence_id"] for e in first["executions"]]
        first["referrals"] = [{"requested_role": "cms-authoring", "reason_code": "cms-review",
                                "case_ids": list(assignment["case_ids"]), "evidence_ids": ids}]
        rows = [("functional.json", first), rows[-1]]
    elif name != "team":
        raise ValueError("unknown fixture")
    bound = materialize_handoff_authority_fixture(root, plan, rows)
    return plan, list(bound), bound.orchestration_state


def _proof(state, plan, h):
    return derive_handoff_execution_proof(
        state, plan, attempt_lineage_id=h["attempt_lineage_id"],
        assignment_id=h.get("execution_authority", {}).get("assignment_id", h["source"]["agent_id"]),
        source_agent_id=h["source"]["agent_id"])


def _inventory(root):
    require(not root.is_symlink(), "authority")
    files = {}
    try:
        for p in sorted(root.rglob("*")):
            require(not p.is_symlink(), "authority")
            if p.is_file():
                files[str(p.relative_to(root))] = p.read_bytes()
    except OSError as exc:
        raise DraftError("authority") from exc
    return files


@dataclass(frozen=True)
class Frozen:
    name: str
    root: Path
    authority: tuple[tuple[str, bytes], ...]
    templates: bytes
    references: tuple[str, ...]

    def current(self):
        require(tuple(_inventory(self.root).items()) == self.authority, "authority")
        records = dict(self.authority)
        try:
            plan, state = (json.loads(records[p]) for p in ("plan.json", "state.json"))
            packets = qh.build_agent_packets(qh.validate_plan(plan))
        except (KeyError, ValueError, qh.HarnessError) as exc:
            raise DraftError("authority") from exc
        for packet in packets["packets"]:
            require(records.get(f"packets/{packet['assignment_id']}.json") == encode(packet), "packet")
        rows = json.loads(self.templates)
        try:
            proofs = [_proof(state, plan, h) for _, h in rows]
        except qh.HarnessError as exc:
            raise DraftError("proof") from exc
        refs = tuple(fingerprint([plan, packets, state, h["source"], proof])
                     for (_, h), proof in zip(rows, proofs))
        require(refs == self.references, "proof")
        return plan, state, packets, rows, proofs

    def context(self):
        plan, _, packets, rows, proofs = self.current()
        return {"coverage": plan["coverage"], "workflows": plan["workflows"], "codes": CODES,
                "packets": packets["packets"],
                "facts": [{"observations": proof["action_results"],
                           "evidence": [e["evidence"] for e in h["executions"]],
                           "artifacts": h["cleanup"]["artifacts"], "cleanup_evidence": h["cleanup"]["evidence"]}
                          for (_, h), proof in zip(rows, proofs)]}


@contextmanager
def freeze(name):
    # Neither caller nor author supplies a run path. Only a private snapshot is consumed.
    with tempfile.TemporaryDirectory(prefix="qa-drafts-") as scratch:
        root = Path(scratch)
        plan, rows, state = _fixture(root / "producer", name)
        yield snapshot(root, name, plan, rows, state)


def snapshot(root, name, plan, rows, state):
    """Copy a repository-owned test fixture to new scratch. No real run as a target."""
    packets = qh.build_agent_packets(plan)
    target = root / "snapshot"
    (target / "packets").mkdir(parents=True)
    for packet in packets["packets"]:
        (target / "packets" / (packet["assignment_id"] + ".json")).write_bytes(encode(packet))
    (target / "plan.json").write_bytes(encode(plan))
    (target / "state.json").write_bytes(encode(state))
    refs = tuple(fingerprint([plan, packets, state, h["source"], _proof(state, plan, h)]) for _, h in rows)
    return Frozen(name, target, tuple(_inventory(target).items()), encode(rows), refs)


def fake_answer(frozen, compact):
    """Replay author-owned fields only. A real author never receives the answer key."""
    drafts = []
    for _, h in json.loads(frozen.templates):
        cases = []
        for e in h["executions"]:
            checks = e["checkpoint_results"]
            if compact:
                for check in checks:
                    del check["action_results"]
            cases.append({"blocked_reason": e.get("blocked_reason"), "notes": e.get("notes"), "case_id": e["case_id"], "status": e["status"], "checkpoints": checks})
        drafts.append({"version": "compact/v1" if compact else "full/v1", "cases": cases,
                       "findings": h["findings"], "cleanup": h["cleanup"], "referrals": h.get("referrals", []),
                       "blockers": h.get("blockers", [])})
    return drafts


def require(condition, stage):
    if not condition:
        raise DraftError(stage)


def reconstruct(frozen, drafts, compact, *, references=None):
    plan, state, packets, rows, proofs = frozen.current()
    if compact:
        # The wrapper carries one originating reference per assignment outside author JSON.
        require(references == frozen.references, "proof")
    require(isinstance(drafts, list) and len(rows) == len(drafts), "inventory")
    for (_, h), proof, draft in zip(rows, proofs, drafts):
        require(type(draft) is dict and set(draft) == {"version", "cases", "findings", "cleanup",
                                                       "referrals", "blockers"}, "draft")
        require(draft["version"] == ("compact/v1" if compact else "full/v1"), "version")
        cleanup = draft["cleanup"]
        require(type(cleanup) is dict and all(
            key in cleanup and encode(cleanup[key]) == encode(h["cleanup"][key])
            for key in ("evidence", "artifacts")
        ), "cleanup")
        require(draft["blockers"] == h.get("blockers", []), "blockers")
        require(type(draft["cases"]) is list and len(h["executions"]) == len(draft["cases"]), "coverage")
        index, _ = execution_proof_index(proof)
        for e, case in zip(h["executions"], draft["cases"]):
            require(type(case) is dict and set(case) == {"case_id", "status", "checkpoints", "blocked_reason", "notes"}
                    and case["case_id"] == e["case_id"], "case")
            e["status"] = case["status"]
            for optional in ("blocked_reason", "notes"):
                if case[optional] is not None or optional in e:
                    e[optional] = case[optional]
            checks = case["checkpoints"]
            require(type(checks) is list and len(checks) == len(e["checkpoint_results"]), "coverage")
            for expected, supplied in zip(e["checkpoint_results"], checks):
                require(type(supplied) is dict and supplied.get("checkpoint_id") == expected["checkpoint_id"]
                        and ("action_results" in supplied) != compact, "checkpoint")
                key = (case["case_id"], expected["checkpoint_id"])
                require(key[1] != "accessibility-readiness", "readiness")
                canonical = index.get(key, [])
                if not compact:
                    require(encode(supplied["action_results"]) == encode(canonical), "results")
                else:
                    supplied["action_results"] = deepcopy(canonical)
                require("evidence_ids" in supplied and encode(supplied["evidence_ids"]) == encode(expected["evidence_ids"]), "evidence")
            e["checkpoint_results"] = checks
        require(type(draft["referrals"]) is list
                and encode(draft["referrals"]) == encode(h.get("referrals", [])), "referrals")
        h["findings"] = draft["findings"]
        h["cleanup"] = draft["cleanup"]
        if "referrals" in h or draft["referrals"] != []:
            h["referrals"] = draft["referrals"]
    return plan, state, packets, rows


def accept(frozen, answer, compact, *, references=None, judge=None):
    plan, state, packets, rows = reconstruct(frozen, deepcopy(answer), compact, references=references)
    receipts = {h["attempt_lineage_id"]: qh.build_handoff_validation_receipt(plan, h, orchestration_state=state)
                for _, h in rows}
    tips = validated_handoff_tips(plan, rows, receipts, state)
    errors = judge(frozen.name, tips[0]) if judge else []
    ledger = qh.merge_run(plan, rows, None, receipts, orchestration_state=state)
    qh.validate_ledger(ledger, plan)
    report, code = qh.finalize_run(
        plan, ledger, qh.build_manifest(plan, ledger, None), None, learning_effective_mode="off",
        agent_packet_index=qh.build_agent_packet_index(plan, packets), agent_packets=packets["packets"],
        handoff_validation_receipts=receipts)
    require(tuple(_inventory(frozen.root).items()) == frozen.authority, "authority")
    return {"errors": errors, "handoffs": rows, "receipts": receipts, "tips": tips, "ledger": ledger, "report": report, "exit": code}
