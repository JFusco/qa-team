"""Typed browser actions compiled from plan checkpoints into agent packets.

The execution contract deliberately contains no operator-authored instruction
prose.  Human-readable workflow text may explain intent, but only these sealed
actions authorize browser calls in a canonical run.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..constants import REQUIRED_EVIDENCE_VALUES, SCHEMA_VERSION
from ..archive import HISTORICAL_SCHEMA_VERSION
from .assertions import resolve_url, validate_assertion
from .companions import DIAGNOSTIC_ACTIONS
from ..core import (
    canonical_json,
    digest,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    seal_artifact,
    validate_action_observation,
    verify_artifact_seal,
)

BROWSER_ACTIONS = {
    "accessibility-readiness",
    "navigate",
    "click",
    "fill",
    "select",
    "press",
    "assert-visible",
    "assert-hidden",
    "assert-enabled",
    "assert-text",
    "assert-value",
    "assert-url",
}
SESSION_ACTIONS = {"session-save", "session-restore", "session-forget"}
BROWSER_ACTIONS |= DIAGNOSTIC_ACTIONS | SESSION_ACTIONS
TARGET_KINDS = {"document", "url", "role", "label", "test-id", "text", "css"}
MUTATION_KINDS = {"none", "create", "update", "delete"}
EXPECTED_PREDICATES = {
    "accessible",
    "visible",
    "hidden",
    "enabled",
    "text-equals",
    "value-equals",
    "url-equals",
    "count-equals",
    "mutation-applied",
    "mutation-absent",
    "diagnostic-status",
    "session-status",
}

_ACTION_TARGETS = {
    "accessibility-readiness": {"document"},
    "navigate": {"url"},
    "click": TARGET_KINDS - {"document", "url"},
    "fill": {"role", "label", "test-id", "css"},
    "select": {"role", "label", "test-id", "css"},
    "press": TARGET_KINDS - {"url"},
    "assert-visible": TARGET_KINDS - {"url"},
    "assert-hidden": TARGET_KINDS - {"url"},
    "assert-enabled": TARGET_KINDS - {"url"},
    "assert-text": TARGET_KINDS - {"url"},
    "assert-value": {"role", "label", "test-id", "css"},
    "assert-url": {"url"},
}
_ACTION_TARGETS.update({action: {"document"} for action in DIAGNOSTIC_ACTIONS | SESSION_ACTIONS})

__all__ = [
    "BROWSER_ACTIONS",
    "build_assignment_execution_queue",
    "validate_action_observation",
    "validate_execution_action",
    "validate_execution_queue",
    "validate_step_execution",
]


def _validate_target(value: Any, path: str) -> dict[str, Any]:
    target = expect_object(value, path)
    kind = expect_enum(target.get("kind"), f"{path}.kind", TARGET_KINDS)
    if kind == "document":
        expect_keys(target, path, required={"kind"})
    elif kind == "role":
        expect_keys(target, path, required={"kind", "role", "name", "exact"})
        expect_string(target["role"], f"{path}.role")
        expect_string(target["name"], f"{path}.name")
        expect_bool(target["exact"], f"{path}.exact")
    else:
        expect_keys(
            target,
            path,
            required={"kind", "value"},
            optional={"exact"} if kind in {"label", "text"} else set(),
        )
        expect_string(target["value"], f"{path}.value")
        if "exact" in target:
            expect_bool(target["exact"], f"{path}.exact")
    return target


def _validate_parameters(action: str, value: Any, path: str) -> dict[str, Any]:
    parameters = expect_object(value, path)
    if action in DIAGNOSTIC_ACTIONS:
        fields = {"baseline_id", "target_id", "artifact_id"} if action == "heap-compare" else {"artifact_id"}
        expect_keys(parameters, path, required=fields)
        for field in fields:
            expect_stable_id(parameters[field], f"{path}.{field}")
        return parameters
    if action in SESSION_ACTIONS:
        fields = {"persona_id"} if action == "session-forget" else {"persona_id", "persona_check"}
        expect_keys(parameters, path, required=fields, optional={"tenant_check"} if action != "session-forget" else set())
        expect_stable_id(parameters["persona_id"], f"{path}.persona_id")
        for field in ("persona_check", "tenant_check"):
            if field not in parameters:
                continue
            check = expect_object(parameters[field], f"{path}.{field}")
            expect_keys(check, f"{path}.{field}", required={"target", "value"})
            target = _validate_target(check["target"], f"{path}.{field}.target")
            if target["kind"] not in {"role", "label", "test-id", "text", "css"}:
                fail("persona verification requires a visible identity locator", path)
            expect_string(check["value"], f"{path}.{field}.value")
        return parameters
    fields = {
        "fill": "value",
        "select": "value",
        "press": "key",
        "assert-text": "value",
        "assert-value": "value",
    }
    required = {fields[action]} if action in fields else set()
    expect_keys(parameters, path, required=required, optional={"destination"} if action == "click" else set())
    if action == "click" and "destination" in parameters:
        expect_string(parameters["destination"], f"{path}.destination")
    for field in required:
        expect_string(parameters[field], f"{path}.{field}")
    return parameters


def _validate_expected(action: str, value: Any, path: str) -> dict[str, Any]:
    expected = validate_action_observation(value, path, stored=True)
    if action in DIAGNOSTIC_ACTIONS and expected["predicate"] != "diagnostic-status":
        fail("diagnostic actions require diagnostic-status", path)
    if action in SESSION_ACTIONS and expected["predicate"] != "session-status":
        fail("session actions require session-status", path)
    if action == "assert-enabled" and expected["predicate"] != "enabled":
        fail(
            "assert-enabled requires the enabled predicate",
            f"{path}.predicate",
        )
    return expected


def validate_step_execution(value: Any, path: str, *, stored: bool = False) -> dict[str, Any]:
    """Validate one plan-owned list of typed operations."""

    rows = expect_list(value, path, nonempty=True)
    seen: set[str] = set()
    for index, raw in enumerate(rows):
        item_path = f"{path}[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "operation_id", "action", "target", "parameters", "expected",
                "mutation", "timeout_ms",
            },
        )
        operation_id = expect_stable_id(item["operation_id"], f"{item_path}.operation_id")
        if operation_id in seen:
            fail("duplicate workflow execution operation", f"{item_path}.operation_id")
        seen.add(operation_id)
        action = expect_enum(item["action"], f"{item_path}.action", BROWSER_ACTIONS - {"accessibility-readiness"})
        target = _validate_target(item["target"], f"{item_path}.target")
        if target["kind"] not in _ACTION_TARGETS[action]:
            fail("browser action cannot use this target kind", f"{item_path}.target.kind")
        _validate_parameters(action, item["parameters"], f"{item_path}.parameters")
        _validate_expected(action, item["expected"], f"{item_path}.expected")
        if not stored:
            validate_assertion(item, item_path)
        expect_enum(item["mutation"], f"{item_path}.mutation", MUTATION_KINDS)
        if action in DIAGNOSTIC_ACTIONS | SESSION_ACTIONS and item["mutation"] != "none":
            fail("diagnostics and session recovery cannot authorize application mutations", item_path)
        expect_int(item["timeout_ms"], f"{item_path}.timeout_ms", minimum=1)
        if item["timeout_ms"] > 30000:
            fail("workflow execution timeout must be at most 30000", f"{item_path}.timeout_ms")
    return rows


def _build_action(
    *,
    plan: Mapping[str, Any],
    assignment_id: str,
    sequence: int,
    case: Mapping[str, Any],
    workflow_id: str,
    workflow_step_id: str,
    checkpoint_id: str,
    operation: Mapping[str, Any],
    terminal: bool,
) -> dict[str, Any]:
    mutation = operation["mutation"]
    if operation["action"] in SESSION_ACTIONS and operation["parameters"]["persona_id"] != case["variants"]["persona"]:
        fail("session recovery persona must match the selected case", "execution.persona_id")
    action_kind = "accessibility-readiness" if operation["action"] == "accessibility-readiness" else (
        "mutating" if mutation != "none" else "read-only"
    )
    payload = {
        "schema_version": SCHEMA_VERSION,
        "kind": "execution-action",
        "run_id": plan["run_id"],
        "plan_digest": document_digest(dict(plan)),
        "assignment_id": assignment_id,
        "sequence": sequence,
        "case_id": case["case_id"],
        "scope_id": case["scope_id"],
        "workflow_id": workflow_id,
        "workflow_step_id": workflow_step_id,
        "checkpoint_id": checkpoint_id,
        "operation_id": operation["operation_id"],
        "action": operation["action"],
        "target": dict(operation["target"]),
        "parameters": dict(operation["parameters"]),
        "expected": dict(operation["expected"]),
        "mutation": mutation,
        "operation_kind": action_kind,
        "mutation_intent": mutation != "none",
        "timeout_ms": operation["timeout_ms"],
        "repeatability": "inspect-before-retry" if mutation != "none" else "repeat-safe",
        "required_evidence": sorted(set(case["required_evidence"])),
        "terminal": terminal,
    }
    if not HISTORICAL_SCHEMA_VERSION and operation["action"] == "assert-url":
        url = resolve_url(operation, "execution.assert-url", plan["contract"]["target"])
        payload["target"]["value"] = url
        payload["expected"]["value"] = url
    validate_assertion(payload, "execution")
    payload["action_id"] = digest("qaxa", payload)
    return seal_artifact(payload)


def build_assignment_execution_queue(
    plan: Mapping[str, Any],
    assignment_id: str,
    case_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Compile exact checkpoint actions for one physical assignment."""

    assignment = next(
        item for item in plan["agent_assignments"] if item["agent_id"] == assignment_id
    )
    selected_case_ids = sorted(
        assignment["case_ids"] if case_ids is None else case_ids
    )
    cases = {
        item["case_id"]: item
        for item in plan["coverage"]
        if item["case_id"] in selected_case_ids
    }
    if set(cases) != set(selected_case_ids):
        fail("execution queue references an unknown assignment case", "case_ids")
    workflows = {item["workflow_id"]: item for item in plan["workflows"]}
    rows: list[tuple[dict[str, Any], str, str, str, Mapping[str, Any]]] = []
    for case_id in sorted(cases):
        case = cases[case_id]
        workflow = workflows[case["workflow_id"]]
        steps = {item["step_id"]: item for item in workflow["steps"]}
        for checkpoint in case["checkpoints"]:
            step_id = checkpoint["workflow_step_id"]
            for operation in steps[step_id]["execution"]:
                rows.append((case, workflow["workflow_id"], step_id, checkpoint["checkpoint_id"], operation))
    if not rows:
        fail("executable assignment requires at least one checkpoint action", "plan:$.coverage")

    # Readiness is assignment-scoped but bound to the first executable case so
    # every browser call retains an exact case/checkpoint provenance row.
    first_case = rows[0][0]
    readiness = {
        "operation_id": "accessibility-readiness",
        "action": "accessibility-readiness",
        "target": {"kind": "document"},
        "parameters": {},
        "expected": {"predicate": "accessible", "value": True},
        "mutation": "none",
        "timeout_ms": 30000,
    }
    compiled: list[dict[str, Any]] = []
    all_rows = [
        (first_case, first_case["workflow_id"], "accessibility-readiness", "accessibility-readiness", readiness),
        *rows,
    ]
    for offset, (case, workflow_id, step_id, checkpoint_id, operation) in enumerate(all_rows, start=1):
        compiled.append(
            _build_action(
                plan=plan,
                assignment_id=assignment_id,
                sequence=offset,
                case=case,
                workflow_id=workflow_id,
                workflow_step_id=step_id,
                checkpoint_id=checkpoint_id,
                operation=operation,
                terminal=offset == len(all_rows),
            )
        )
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "execution-queue",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(dict(plan)),
            "assignment_id": assignment_id,
            "case_ids": selected_case_ids,
            "actions": compiled,
        }
    )


def validate_execution_action(value: Any, path: str = "execution-action:$") -> dict[str, Any]:
    action = expect_object(value, path)
    expect_keys(
        action,
        path,
        required={
            "schema_version", "kind", "run_id", "plan_digest", "assignment_id",
            "sequence", "case_id", "scope_id", "workflow_id", "workflow_step_id",
            "checkpoint_id", "operation_id", "action_id", "action", "target",
            "parameters", "expected", "mutation", "operation_kind",
            "mutation_intent", "timeout_ms", "repeatability", "required_evidence",
            "terminal", "content_digest",
        },
    )
    if action["schema_version"] != SCHEMA_VERSION or action["kind"] != "execution-action":
        fail("execution action must use the current harness schema", path)
    for field in (
        "run_id", "assignment_id", "case_id", "scope_id", "workflow_id",
        "workflow_step_id", "checkpoint_id", "operation_id", "action_id",
    ):
        expect_stable_id(action[field], f"{path}.{field}")
    expect_digest(action["plan_digest"], f"{path}.plan_digest")
    expect_int(action["sequence"], f"{path}.sequence", minimum=1)
    browser_action = expect_enum(action["action"], f"{path}.action", BROWSER_ACTIONS)
    target = _validate_target(action["target"], f"{path}.target")
    if target["kind"] not in _ACTION_TARGETS[browser_action]:
        fail("browser action cannot use this target kind", f"{path}.target.kind")
    _validate_parameters(browser_action, action["parameters"], f"{path}.parameters")
    _validate_expected(browser_action, action["expected"], f"{path}.expected")
    validate_assertion(action, path, compiled=True)
    mutation = expect_enum(action["mutation"], f"{path}.mutation", MUTATION_KINDS)
    expected_kind = "accessibility-readiness" if browser_action == "accessibility-readiness" else (
        "mutating" if mutation != "none" else "read-only"
    )
    if action["operation_kind"] != expected_kind:
        fail("execution operation kind is not derived", f"{path}.operation_kind")
    if expect_bool(action["mutation_intent"], f"{path}.mutation_intent") != (mutation != "none"):
        fail("execution mutation intent is not derived", f"{path}.mutation_intent")
    expect_int(action["timeout_ms"], f"{path}.timeout_ms", minimum=1)
    expect_enum(action["repeatability"], f"{path}.repeatability", {"repeat-safe", "inspect-before-retry"})
    evidence = expect_list(action["required_evidence"], f"{path}.required_evidence")
    if evidence != sorted(set(evidence)):
        fail("execution evidence requirements must be unique and sorted", f"{path}.required_evidence")
    for index, item in enumerate(evidence):
        expect_enum(
            item,
            f"{path}.required_evidence[{index}]",
            REQUIRED_EVIDENCE_VALUES,
        )
    expect_bool(action["terminal"], f"{path}.terminal")
    supplied_id = action["action_id"]
    unsigned = dict(action)
    unsigned.pop("content_digest")
    unsigned.pop("action_id")
    if supplied_id != digest("qaxa", unsigned):
        fail("execution action ID is not derived from its payload", f"{path}.action_id")
    verify_artifact_seal(action, path)
    return action


def validate_execution_queue(
    value: Any,
    *,
    plan: Mapping[str, Any] | None = None,
    assignment_id: str | None = None,
    path: str = "execution-queue:$",
) -> dict[str, Any]:
    queue = expect_object(value, path)
    expect_keys(
        queue,
        path,
        required={
            "schema_version", "kind", "run_id", "plan_digest", "assignment_id",
            "case_ids", "actions", "content_digest",
        },
    )
    if queue["schema_version"] != SCHEMA_VERSION or queue["kind"] != "execution-queue":
        fail("execution queue must use the current harness schema", path)
    expect_stable_id(queue["run_id"], f"{path}.run_id")
    expect_stable_id(queue["assignment_id"], f"{path}.assignment_id")
    case_ids = [
        expect_stable_id(item, f"{path}.case_ids[{index}]")
        for index, item in enumerate(expect_list(queue["case_ids"], f"{path}.case_ids", nonempty=True))
    ]
    if case_ids != sorted(set(case_ids)):
        fail("execution queue case IDs must be unique and sorted", f"{path}.case_ids")
    actions = [
        validate_execution_action(item, f"{path}.actions[{index}]")
        for index, item in enumerate(expect_list(queue["actions"], f"{path}.actions", nonempty=True))
    ]
    if [item["sequence"] for item in actions] != list(range(1, len(actions) + 1)):
        fail("execution queue sequence must be contiguous", f"{path}.actions")
    if sum(bool(item["terminal"]) for item in actions) != 1 or not actions[-1]["terminal"]:
        fail("only the final execution action may be terminal", f"{path}.actions")
    if any(item["assignment_id"] != queue["assignment_id"] for item in actions):
        fail("execution actions must match their queue assignment", f"{path}.actions")
    if assignment_id is not None and queue["assignment_id"] != assignment_id:
        fail("execution queue assignment mismatch", f"{path}.assignment_id")
    if plan is not None:
        if queue["run_id"] != plan["run_id"] or queue["plan_digest"] != document_digest(dict(plan)):
            fail("execution queue is bound to a different plan", path)
        expected = build_assignment_execution_queue(
            plan, queue["assignment_id"], case_ids
        )
        if canonical_json(queue) != canonical_json(expected):
            fail("execution queue does not match canonical plan compilation", path)
    verify_artifact_seal(queue, path)
    return queue
