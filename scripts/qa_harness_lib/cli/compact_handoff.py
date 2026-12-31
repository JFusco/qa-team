"""Expand a Luna specialist draft before the normal handoff receipt boundary."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from typing import Any, Callable

from ..constants import ROUTINE_MODEL, ROUTINE_REASONING_EFFORT
from ..core import (
    EXIT_OK, document_digest, expect_keys, expect_list, expect_object,
    expect_stable_id, fail, read_json,
)
from ..execution.handoff import validate_handoff
from ..execution.handoff_execution import execution_proof_index
from ..memory.lifecycle import load_run_learning_session
from ..orchestration.lineage import derive_handoff_execution_proof
from ..orchestration.run_next_authority import (
    handoffs_by_assignment, load_orchestration_state, load_packets,
)
from ..planning.plan import validate_plan
from .learning_commands import validate_handoff_peer_delivery
from .orchestration_commands import validated_run_dir


def _read_draft(path: Path) -> dict[str, Any]:
    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        if len(dict(pairs)) != len(pairs):
            fail("duplicate compact draft key", "compact")
        return dict(pairs)

    if path.is_symlink() or not path.is_file():
        fail("expected a regular compact draft", str(path))
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
        # Reject non-finite numbers and invalid Unicode before hashing or publishing.
        json.dumps(value, allow_nan=False, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError):
        fail("invalid compact draft JSON", "compact")
    draft = expect_object(value, "compact")
    expect_keys(draft, "compact", required={"version", "binding", "handoff"})
    return draft


def _publish(path: Path, handoff: dict[str, Any]) -> None:
    """Make the complete canonical file visible once, without replacing another writer."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".compact-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(handoff, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(tmp, path)
        except FileExistsError:
            fail("handoff already exists", str(path))
    finally:
        os.unlink(tmp)


def compact_handoff(args: Any, emit: Callable[[Any], None]) -> int:
    if len(args.run_dir.resolve().parents) < 3:
        fail("expected canonical run directory", str(args.run_dir))
    root, run_id = validated_run_dir(args.run_dir)
    if root != root.parents[2] / ".qa" / "runs" / run_id:
        fail("expected canonical run directory", str(root))
    key = expect_stable_id(args.assignment_id, "assignment_id")
    for directory in ("packets", "orchestration", "handoffs", f"packets/{key}"):
        if (root / directory).is_symlink():
            fail("symlinked compact handoff directory", directory)
    if (root / "orchestration/state.json").is_symlink() or (root / "plan.json").is_symlink():
        fail("symlinked compact handoff authority", str(root))
    plan = validate_plan(read_json(root / "plan.json"), "plan:$")
    if plan["run_id"] != run_id:
        fail("plan run mismatch", "plan:$.run_id")
    assignment = next((a for a in plan["agent_assignments"] if a["agent_id"] == key), None)
    if assignment is None or (
        assignment["model"], assignment["reasoning_effort"]
    ) != (ROUTINE_MODEL, ROUTINE_REASONING_EFFORT):
        fail("compact drafts require a planned Luna High specialist", "assignment_id")
    if (
        len(plan["agent_assignments"]) != 1 or assignment["roles"] != ["functional"]
        or len(assignment["case_ids"]) != 1
    ):
        fail("use full handoffs outside single-case functional runs", "assignment_id")
    packets = load_packets(root, plan, load_run_learning_session(root), {})
    if packets is None or key not in packets[2]:
        fail("missing assignment packet", "assignment_id")
    packet = packets[2][key]
    lineage = packet["attempt_lineage_id"]
    state = load_orchestration_state(root)
    proof = derive_handoff_execution_proof(
        state, plan, attempt_lineage_id=lineage, assignment_id=key, source_agent_id=key,
    )
    binding = document_digest({"packet": packet["content_digest"], "proof": proof["content_digest"]})
    target = root / "handoffs" / f"{key}.json"
    receipt = root / "orchestration" / "handoff-validations" / f"{lineage}.specialist.json"
    if receipt.exists() or receipt.is_symlink():
        fail("a receipt already exists for this lineage", str(receipt))
    if key in handoffs_by_assignment(root, plan, state) or target.exists() or target.is_symlink():
        fail("handoff already exists", str(target))
    if args.input is None:
        emit({"version": "compact/v1", "binding": binding, "assignment_id": key})
        return EXIT_OK

    draft = _read_draft(args.input)
    if draft["version"] != "compact/v1" or draft["binding"] != binding:
        fail("stale compact draft or unsupported format", "compact.binding")
    handoff = expect_object(draft["handoff"], "handoff")
    source = expect_object(handoff.get("source"), "handoff.source")
    if (
        "execution_authority" in handoff or source.get("agent_id") != key
        or handoff.get("packet_digest") != packet["content_digest"]
        or handoff.get("attempt_lineage_id") != lineage
    ):
        fail("compact draft must match its released specialist packet", "handoff")
    expect_list(handoff.get("referrals"), "handoff.referrals")
    by_checkpoint, _ = execution_proof_index(proof)
    for i, raw in enumerate(expect_list(handoff.get("executions"), "handoff.executions")):
        path = f"handoff.executions[{i}]"
        execution = expect_object(raw, path)
        case = expect_stable_id(execution.get("case_id"), f"{path}.case_id")
        checks = expect_list(execution.get("checkpoint_results"), f"{path}.checkpoint_results")
        for j, item in enumerate(checks):
            loc = f"{path}.checkpoint_results[{j}]"
            check = expect_object(item, loc)
            if "action_results" in check:
                fail("compact drafts must omit action_results", loc)
            checkpoint = expect_stable_id(check.get("checkpoint_id"), f"{loc}.checkpoint_id")
            check["action_results"] = by_checkpoint.get((case, checkpoint), [])

    validate_handoff(handoff, plan, "handoff:$", orchestration_state=state)
    if validate_handoff_peer_delivery(root, plan, handoff) != state:
        fail("orchestration changed during expansion", "compact.binding")
    _publish(target, handoff)
    emit({"ok": True, "handoff": str(target), "handoff_digest": document_digest(handoff)})
    return EXIT_OK
