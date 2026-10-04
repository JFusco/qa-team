"""Sealed batch envelope for one or more canonical ``run-next`` actions."""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    expect_digest,
    expect_enum,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    seal_artifact,
    verify_artifact_seal,
)
from ..memory.security import validate_timestamp
from .run_next_contract import validate_run_next_action

__all__ = [
    "RUN_NEXT_BATCH_DISPOSITIONS",
    "build_run_next_batch",
    "validate_run_next_batch",
]


RUN_NEXT_BATCH_DISPOSITIONS = {"actions", "wait", "complete", "blocked"}


def _action_order(action: dict[str, Any]) -> tuple[int, int, str, str]:
    assignment = action["assignment"]
    return (
        -1 if assignment is None else assignment["knowledge_wave"],
        -1 if assignment is None else assignment["execution_wave"],
        "" if assignment is None else assignment["assignment_id"],
        action["action_id"],
    )


def _snapshot_digest(actions: list[dict[str, Any]]) -> str:
    for action in actions:
        for authority in action["authority_digests"]:
            if authority["name"] == "orchestration-state":
                return authority["digest"]
    if not actions:
        fail("an empty run-next batch requires a snapshot digest", "snapshot_digest")
    return actions[0]["content_digest"]


def build_run_next_batch(
    actions: Iterable[dict[str, Any]],
    *,
    disposition: str | None = None,
    run_id: str | None = None,
    evaluated_at: str | None = None,
    snapshot_digest: str | None = None,
    discovery_stop: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Wrap independently sealed actions in one deterministic public envelope."""

    received = [validate_run_next_action(item) for item in actions]
    by_action_id: dict[str, dict[str, Any]] = {}
    for action in received:
        existing = by_action_id.get(action["action_id"])
        if existing is not None and existing != action:
            fail("run-next action ID collision", "actions")
        by_action_id[action["action_id"]] = action
    # Multiple assignment lanes may discover the same shared prerequisite
    # (for example, a predecessor handoff). Execute that sealed action once,
    # then reduce the batch again for every waiting lane.
    validated = list(by_action_id.values())
    if validated:
        first = validated[0]
        resolved_run_id = first["run_id"]
        resolved_evaluated_at = first["evaluated_at"]
        if any(
            item["run_id"] != resolved_run_id
            or item["evaluated_at"] != resolved_evaluated_at
            for item in validated
        ):
            fail("run-next batch actions must share one run and evaluation time", "actions")
        if run_id is not None and run_id != resolved_run_id:
            fail("run-next batch run_id differs from its actions", "run_id")
        if evaluated_at is not None and evaluated_at != resolved_evaluated_at:
            fail("run-next batch evaluated_at differs from its actions", "evaluated_at")
    else:
        if run_id is None or evaluated_at is None:
            fail("an empty run-next batch requires run_id and evaluated_at", "actions")
        resolved_run_id = run_id
        resolved_evaluated_at = evaluated_at

    inferred = (
        "complete"
        if validated and all(item["action_kind"] == "complete" for item in validated)
        else "actions"
        if validated
        else "wait"
    )
    resolved_disposition = disposition or inferred
    payload = {
        "schema_version": SCHEMA_VERSION,
        "kind": "run-next-batch",
        "run_id": resolved_run_id,
        "evaluated_at": resolved_evaluated_at,
        "disposition": resolved_disposition,
        "snapshot_digest": snapshot_digest or _snapshot_digest(validated),
        "actions": sorted(validated, key=_action_order),
    }
    if discovery_stop is not None:
        payload["discovery_stop"] = discovery_stop
    return validate_run_next_batch(seal_artifact(payload))


def validate_run_next_batch(
    value: Any, path: str = "run-next-batch:$"
) -> dict[str, Any]:
    """Validate one exact run-next batch and every nested action."""

    batch = expect_object(value, path)
    expect_keys(
        batch,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "evaluated_at",
            "disposition",
            "snapshot_digest",
            "actions",
            "content_digest",
        },
        optional={"discovery_stop"},
    )
    if batch["schema_version"] != SCHEMA_VERSION or batch["kind"] != "run-next-batch":
        fail("run-next batch must use the current harness schema", path)
    run_id = expect_stable_id(batch["run_id"], f"{path}.run_id")
    evaluated_at = validate_timestamp(batch["evaluated_at"], f"{path}.evaluated_at")
    disposition = expect_enum(
        batch["disposition"],
        f"{path}.disposition",
        RUN_NEXT_BATCH_DISPOSITIONS,
    )
    expect_digest(batch["snapshot_digest"], f"{path}.snapshot_digest")
    actions = [
        validate_run_next_action(item, f"{path}.actions[{index}]")
        for index, item in enumerate(expect_list(batch["actions"], f"{path}.actions"))
    ]
    if actions != sorted(actions, key=_action_order):
        fail("run-next batch actions must use deterministic assignment order", f"{path}.actions")
    if len({item["action_id"] for item in actions}) != len(actions):
        fail("run-next batch action IDs must be unique", f"{path}.actions")
    if any(item["run_id"] != run_id for item in actions):
        fail("run-next batch actions must match run_id", f"{path}.actions")
    if any(item["evaluated_at"] != evaluated_at for item in actions):
        fail("run-next batch actions must match evaluated_at", f"{path}.actions")
    terminal = [item for item in actions if item["action_kind"] == "complete"]
    if disposition == "actions" and (not actions or terminal):
        fail("actions disposition requires non-terminal actions", f"{path}.disposition")
    if disposition == "complete" and actions and len(terminal) != len(actions):
        fail("complete disposition permits only terminal actions", f"{path}.disposition")
    if disposition in {"wait", "blocked"} and actions:
        fail(f"{disposition} disposition cannot carry actions", f"{path}.actions")
    if "discovery_stop" in batch:
        from .mapper_discovery import STOP_REASONS
        stop = expect_object(batch["discovery_stop"], f"{path}.discovery_stop")
        verify_artifact_seal(stop, f"{path}.discovery_stop")
        if disposition != "blocked" or stop.get("reason") not in STOP_REASONS or stop.get("run_id") != run_id:
            fail("discovery stop requires the same run's blocked batch", path)
    verify_artifact_seal(batch, path)
    return batch
