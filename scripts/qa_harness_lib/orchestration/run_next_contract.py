"""Sealed public contract for canonical ``run-next`` actions."""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    build_agent_identity,
    validate_assignment_identity,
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
    validate_agent_identity,
    verify_artifact_seal,
)
from ..memory.security import validate_timestamp
from ..planning.execution import validate_execution_action

RUN_NEXT_ACTION_KINDS = {
    "command",
    "input-required",
    "complete",
}

ACTION_REASONS = {
    "intake-required",
    "mapper-packet-generation-required",
    "mapper-discovery-resource-required",
    "mapper-discovery-required",
    "mapper-draft-required",
    "mapper-result-validation-required",
    "plan-required",
    "packet-generation-required",
    "orchestration-setup-required",
    "browser-bootstrap-observation-required",
    "browser-bootstrap-preflight-required",
    "orchestration-init-required",
    "orchestration-schedule-required",
    "browser-binding-open-required",
    "browser-binding-resume-required",
    "browser-binding-revocation-required",
    "lead-fallback-required",
    "claim-request-required",
    "claim-grant-required",
    "claim-accept-required",
    "browser-call-start-required",
    "browser-attachment-lease-required",
    "browser-attachment-lease-renewal-required",
    "browser-call-result-required",
    "release-request-required",
    "release-confirm-required",
    "handoff-required",
    "referral-child-progress-required",
    "handoff-validation-required",
    "observation-triage-required",
    "console-annotation-required",
    "ledger-merge-required",
    "feedback-seal-required",
    "tracker-scan-plan-required",
    "tracker-scan-results-required",
    "manifest-generation-required",
    "developer-action-review-required",
    "developer-action-selection-required",
    "intake-filing-selection-required",
    "ticket-action-required",
    "ticket-results-required",
    "ticket-results-recovery-required",
    "remediation-plan-required",
    "remediation-decision-queue-required",
    "remediation-decision-results-required",
    "remediation-decision-results-recovery-required",
    "fix-handoff-required",
    "commit-results-required",
    "commit-results-recovery-required",
    "pr-manifest-required",
    "pr-results-required",
    "pr-results-recovery-required",
    "retest-handoff-required",
    "resolution-results-required",
    "resolution-results-recovery-required",
    "finalization-required",
    "memory-review-approval-required",
    "memory-review-required",
    "run-complete",
    "run-complete-learning-partial",
    "run-complete-learning-blocked",
}

HARNESS_PATH = str(Path(__file__).resolve().parents[2] / "qa_harness.py")

__all__ = [
    "ACTION_REASONS",
    "HARNESS_PATH",
    "RUN_NEXT_ACTION_KINDS",
    "build_run_next_action",
    "command_argv",
    "input_schema",
    "validate_run_next_action",
]


def authority_row(
    name: str, path: Path, value: Mapping[str, Any]
) -> dict[str, str]:
    return {
        "name": expect_stable_id(name, "authority.name"),
        "path": str(path.resolve()),
        "digest": document_digest(dict(value)),
    }


def input_schema(
    path: Path,
    schema_id: str,
    required_fields: list[str],
) -> dict[str, Any]:
    return {
        "path": str(path.resolve()),
        "schema_id": schema_id,
        "required_fields": sorted(required_fields),
    }


def command_argv(subcommand: str, *arguments: str) -> tuple[str, list[str]]:
    return "python3", [HARNESS_PATH, subcommand, *arguments]


def build_run_next_action(
    *,
    run_id: str,
    evaluated_at: str,
    action_kind: str,
    reason_code: str,
    command: str | None,
    argv: list[str],
    paths: Mapping[str, Path | str],
    authorities: Mapping[str, tuple[Path, Mapping[str, Any]]],
    assignment: Mapping[str, Any] | None = None,
    required_actor: Mapping[str, Any] | None = None,
    required_input: Mapping[str, Any] | None = None,
    learning_diagnosis: Mapping[str, Any] | None = None,
    execution_action: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    validate_timestamp(evaluated_at, "evaluated_at")
    if action_kind not in RUN_NEXT_ACTION_KINDS:
        fail("unsupported run-next action kind", "action_kind")
    if reason_code not in ACTION_REASONS:
        fail("unsupported run-next reason code", "reason_code")
    assignment_value = None if assignment is None else dict(assignment)
    persisted_lead = next(
        (
            value.get("lead")
            for name, (_, value) in authorities.items()
            if name in {"orchestration-state", "orchestration-setup"}
            and isinstance(value.get("lead"), Mapping)
        ),
        None,
    )
    actor_value = dict(
        required_actor
        if required_actor is not None
        else persisted_lead
        if persisted_lead is not None
        else build_agent_identity(
            assignment_value["assignment_id"] if assignment_value else "lead",
            assignment_value["role"] if assignment_value else "lead",
        )
    )
    payload = {
        "schema_version": SCHEMA_VERSION,
        "kind": "run-next-action",
        "run_id": expect_stable_id(run_id, "run_id"),
        "evaluated_at": evaluated_at,
        "action_kind": action_kind,
        "reason_code": reason_code,
        "automatic": action_kind == "command",
        "command": command,
        "argv": list(argv),
        "paths": {
            key: str(Path(value).resolve())
            for key, value in sorted(paths.items())
        },
        "authority_digests": [
            authority_row(name, path, value)
            for name, (path, value) in sorted(authorities.items())
        ],
        "assignment": assignment_value,
        "required_actor": actor_value,
        "required_input": (
            None if required_input is None else dict(required_input)
        ),
        "learning_diagnosis": (
            None if learning_diagnosis is None else dict(learning_diagnosis)
        ),
        "execution_action": (
            None if execution_action is None else dict(execution_action)
        ),
    }
    payload["action_id"] = digest("qan", payload)
    return validate_run_next_action(seal_artifact(payload))


def _validate_learning_diagnosis(
    value: Any, run_id: str, path: str
) -> dict[str, Any]:
    doctor = expect_object(value, path)
    expect_keys(
        doctor,
        path,
        required={
            "schema_version", "kind", "ok", "command", "workspace_root",
            "run_id", "status", "checks", "next_action", "content_digest",
        },
    )
    if (
        doctor["schema_version"] != SCHEMA_VERSION
        or doctor["kind"] != "memory-doctor"
        or doctor["command"] != "memory-doctor"
        or doctor["run_id"] != run_id
    ):
        fail("learning diagnosis must be the exact run memory-doctor artifact", path)
    workspace = Path(expect_string(doctor["workspace_root"], f"{path}.workspace_root"))
    if not workspace.is_absolute():
        fail("memory-doctor workspace_root must be absolute", f"{path}.workspace_root")
    status = expect_enum(doctor["status"], f"{path}.status", {"healthy", "unhealthy"})
    checks = expect_list(doctor["checks"], f"{path}.checks")
    failures: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []
    for index, raw in enumerate(checks):
        check_path = f"{path}.checks[{index}]"
        check = expect_object(raw, check_path)
        expect_keys(
            check,
            check_path,
            required={"check_id", "status", "code", "next_action"},
        )
        expect_stable_id(check["check_id"], f"{check_path}.check_id")
        check_status = expect_enum(
            check["status"],
            f"{check_path}.status",
            {"pass", "fail", "blocked", "pending", "partial", "disabled"},
        )
        expect_string(check["code"], f"{check_path}.code")
        expect_string(check["next_action"], f"{check_path}.next_action")
        if check_status in {"fail", "blocked"}:
            failures.append(check)
        elif check_status in {"pending", "partial"}:
            pending.append(check)
    expected_next = (failures or pending)[0]["next_action"] if failures or pending else "none"
    if doctor["next_action"] != expected_next:
        fail("memory-doctor next_action does not match its checks", f"{path}.next_action")
    if expect_bool(doctor["ok"], f"{path}.ok") != (not failures):
        fail("memory-doctor ok does not match its checks", f"{path}.ok")
    if status != ("unhealthy" if failures else "healthy"):
        fail("memory-doctor status does not match its checks", f"{path}.status")
    verify_artifact_seal(doctor, path)
    return doctor


def validate_run_next_action(
    value: Any, path: str = "run-next-action:$"
) -> dict[str, Any]:
    action = expect_object(value, path)
    expect_keys(
        action,
        path,
        required={
            "schema_version", "kind", "run_id", "evaluated_at", "action_id",
            "action_kind", "reason_code", "automatic", "command", "argv",
            "paths", "authority_digests", "assignment", "required_input",
            "required_actor",
            "learning_diagnosis",
            "execution_action",
            "content_digest",
        },
    )
    if action["schema_version"] != SCHEMA_VERSION or action["kind"] != "run-next-action":
        fail("run-next action must use the current harness schema", path)
    expect_stable_id(action["run_id"], f"{path}.run_id")
    validate_timestamp(action["evaluated_at"], f"{path}.evaluated_at")
    kind = expect_enum(
        action["action_kind"], f"{path}.action_kind", RUN_NEXT_ACTION_KINDS
    )
    expect_enum(action["reason_code"], f"{path}.reason_code", ACTION_REASONS)
    expected_automatic = kind == "command"
    if expect_bool(action["automatic"], f"{path}.automatic") != expected_automatic:
        fail("run-next automatic flag does not match its action kind", f"{path}.automatic")
    if action["command"] is not None:
        expect_string(action["command"], f"{path}.command")
    argv = expect_list(action["argv"], f"{path}.argv")
    for index, item in enumerate(argv):
        expect_string(item, f"{path}.argv[{index}]")
    if kind in {"command", "input-required"} and not action["command"]:
        fail("executable run-next actions require a command", f"{path}.command")
    if kind == "complete" and (action["command"] is not None or argv):
        fail("complete run-next actions cannot carry a command", path)
    paths = expect_object(action["paths"], f"{path}.paths")
    if list(paths) != sorted(paths):
        fail("run-next paths must be sorted", f"{path}.paths")
    for key, value_path in paths.items():
        expect_stable_id(key, f"{path}.paths.key")
        if not Path(expect_string(value_path, f"{path}.paths.{key}")).is_absolute():
            fail("run-next paths must be absolute", f"{path}.paths.{key}")
    rows = expect_list(action["authority_digests"], f"{path}.authority_digests")
    authority_order: list[tuple[str, str]] = []
    for index, raw in enumerate(rows):
        row_path = f"{path}.authority_digests[{index}]"
        row = expect_object(raw, row_path)
        expect_keys(row, row_path, required={"name", "path", "digest"})
        name = expect_stable_id(row["name"], f"{row_path}.name")
        authority_path = expect_string(row["path"], f"{row_path}.path")
        if not Path(authority_path).is_absolute():
            fail("authority paths must be absolute", f"{row_path}.path")
        expect_digest(row["digest"], f"{row_path}.digest")
        authority_order.append((name, authority_path))
    if authority_order != sorted(set(authority_order)):
        fail("run-next authorities must be unique and sorted", f"{path}.authority_digests")
    if action["assignment"] is not None:
        assignment = expect_object(action["assignment"], f"{path}.assignment")
        expect_keys(
            assignment,
            f"{path}.assignment",
            required={
                "assignment_id", "attempt_lineage_id", "execution_wave",
                "knowledge_wave",
                "packet_digest", "title", "roster_slot", "task_label",
                "role",
            },
        )
        assignment_id = expect_stable_id(
            assignment["assignment_id"], f"{path}.assignment.assignment_id"
        )
        validate_assignment_identity(
            {
                "agent_id": assignment_id,
                "title": assignment["title"],
                "role": assignment["role"],
                "roster_slot": assignment["roster_slot"],
                "task_label": assignment["task_label"],
            },
            f"{path}.assignment.identity",
            expected_agent_id=assignment_id,
            expected_role=assignment["role"],
            expected_roster_slot=assignment["roster_slot"],
        )
        expect_stable_id(
            assignment["attempt_lineage_id"], f"{path}.assignment.attempt_lineage_id"
        )
        expect_int(assignment["execution_wave"], f"{path}.assignment.execution_wave", minimum=0)
        expect_int(assignment["knowledge_wave"], f"{path}.assignment.knowledge_wave", minimum=0)
        expect_digest(assignment["packet_digest"], f"{path}.assignment.packet_digest")
    required_actor = validate_agent_identity(
        action["required_actor"], f"{path}.required_actor"
    )
    if action["assignment"] is not None:
        assignment = action["assignment"]
        assignment_actor = build_agent_identity(
            assignment["assignment_id"], assignment["role"]
        )
        if required_actor != assignment_actor and required_actor["role"] != "lead":
            fail(
                "assignment action requires its roster specialist or the QA Lead",
                f"{path}.required_actor",
            )
    if action["required_input"] is not None:
        required = expect_object(action["required_input"], f"{path}.required_input")
        expect_keys(
            required,
            f"{path}.required_input",
            required={"path", "schema_id", "required_fields"},
        )
        if not Path(expect_string(required["path"], f"{path}.required_input.path")).is_absolute():
            fail("required input path must be absolute", f"{path}.required_input.path")
        expect_string(required["schema_id"], f"{path}.required_input.schema_id")
        fields = expect_list(required["required_fields"], f"{path}.required_input.required_fields")
        for index, field in enumerate(fields):
            expect_stable_id(field, f"{path}.required_input.required_fields[{index}]")
        if fields != sorted(set(fields)):
            fail("required input fields must be unique and sorted", f"{path}.required_input.required_fields")
    if (kind == "input-required") != (action["required_input"] is not None):
        fail("only input-required actions carry an input schema", f"{path}.required_input")
    diagnosis = action["learning_diagnosis"]
    terminal_learning = action["reason_code"] == "run-complete-learning-blocked"
    if terminal_learning != (diagnosis is not None):
        fail(
            "only terminal learning-blocked actions carry a diagnosis",
            f"{path}.learning_diagnosis",
        )
    if terminal_learning:
        if kind != "complete":
            fail("learning-blocked diagnosis must be terminal", path)
        _validate_learning_diagnosis(
            diagnosis, action["run_id"], f"{path}.learning_diagnosis"
        )
    execution = action["execution_action"]
    execution_reason = action["reason_code"] in {
        "browser-call-start-required", "browser-call-result-required",
        "browser-attachment-lease-required",
        "browser-attachment-lease-renewal-required",
    }
    if execution_reason != (execution is not None):
        fail(
            "only compiled browser actions carry execution authority",
            f"{path}.execution_action",
        )
    if execution is not None:
        validated_execution = validate_execution_action(
            execution, f"{path}.execution_action"
        )
        if action["assignment"] is None or (
            validated_execution["assignment_id"]
            != action["assignment"]["assignment_id"]
        ):
            fail(
                "execution action must match the projected assignment",
                f"{path}.execution_action.assignment_id",
            )
    supplied_id = expect_stable_id(action["action_id"], f"{path}.action_id")
    unsealed = {key: item for key, item in action.items() if key != "content_digest"}
    unsealed.pop("action_id")
    if supplied_id != digest("qan", unsealed):
        fail("run-next action ID does not match its deterministic payload", f"{path}.action_id")
    verify_artifact_seal(action, path)
    return action
