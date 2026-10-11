"""Short-lived adapter attestations for exact browser-tab attachment."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION
from ..core import (
    RFC3339_RE,
    document_digest,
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
from .bootstrap import LEASE_ATTACHMENT_METHODS, validate_attachment_verification
from .resources import (
    TAB_ID_SOURCES,
    browser_session_alias,
    validate_browser_identity,
)

ATTACHMENT_ATTESTATION_SCOPE = "adapter-reported-live-tab-attachment"
ATTACHMENT_LEASE_SECONDS = 300

__all__ = [
    "ATTACHMENT_ATTESTATION_SCOPE",
    "ATTACHMENT_LEASE_SECONDS",
    "attachment_lease_input_path",
    "attachment_lease_status",
    "attachment_lease_covers_call",
    "append_browser_attachment_lease",
    "next_attachment_lease_sequence",
    "validate_attachment_leases",
    "validate_call_attachment_leases",
]


def _validate_timestamp(value: Any, path: str) -> str:
    timestamp = expect_string(value, path)
    if not RFC3339_RE.fullmatch(timestamp):
        fail("expected an RFC 3339 timestamp", path)
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError:
        fail("invalid RFC 3339 timestamp", path)
    if parsed.tzinfo is None:
        fail("attachment lease timestamps require an explicit timezone", path)
    return timestamp


def _timestamp_value(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).timestamp()


def _same_timestamp_instant(left: str, right: str) -> bool:
    """Compare validated RFC 3339 timestamps by instant, not spelling."""

    return _timestamp_value(left) == _timestamp_value(right)


def _assignment_map(assignments: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {item["assignment_id"]: item for item in assignments}


def _expected_executor(
    assignment: Mapping[str, Any],
    segment: Mapping[str, Any],
    lead: Mapping[str, Any],
) -> dict[str, Any]:
    if segment["role"] == "lead":
        return dict(lead)
    return {
        "agent_id": assignment["assignment_id"],
        "title": assignment["title"],
        "role": assignment["role"],
    }


def _validate_lease_shape(value: Any, path: str) -> dict[str, Any]:
    lease = expect_object(value, path)
    expect_keys(
        lease,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "assignment_id",
            "attempt_lineage_id",
            "task_label",
            "packet_digest",
            "executor",
            "executor_agent_id",
            "executor_role",
            "browser_resource_id",
            "browser_id",
            "browser_identity",
            "session_browser_id",
            "provider_tab_id",
            "tab_id_source",
            "claim_id",
            "claim_event_id",
            "claim_event_digest",
            "lease_generation",
            "lease_sequence",
            "attestation_scope",
            "issued_at",
            "expires_at",
            "attachment_digest",
            "attachment_verification",
            "content_digest",
        },
    )
    if lease["schema_version"] != SCHEMA_VERSION or lease["kind"] != "browser-attachment-lease":
        fail("browser attachment lease must use the current harness schema", path)
    for field in (
        "run_id",
        "assignment_id",
        "attempt_lineage_id",
        "task_label",
        "executor_agent_id",
        "browser_resource_id",
        "claim_id",
        "claim_event_id",
    ):
        expect_stable_id(lease[field], f"{path}.{field}")
    expect_digest(lease["packet_digest"], f"{path}.packet_digest")
    expect_digest(lease["claim_event_digest"], f"{path}.claim_event_digest")
    expect_digest(lease["attachment_digest"], f"{path}.attachment_digest")
    expect_enum(lease["executor_role"], f"{path}.executor_role", {"specialist", "lead"})
    validate_agent_identity(
        lease["executor"],
        f"{path}.executor",
        expected_agent_id=lease["executor_agent_id"],
    )
    expect_string(lease["browser_id"], f"{path}.browser_id")
    lease["browser_identity"] = validate_browser_identity(
        lease["browser_identity"], f"{path}.browser_identity"
    )
    expect_string(lease["session_browser_id"], f"{path}.session_browser_id")
    expect_string(lease["provider_tab_id"], f"{path}.provider_tab_id")
    expect_enum(lease["tab_id_source"], f"{path}.tab_id_source", TAB_ID_SOURCES)
    expect_int(lease["lease_generation"], f"{path}.lease_generation", minimum=1)
    expect_int(lease["lease_sequence"], f"{path}.lease_sequence", minimum=1)
    if lease["attestation_scope"] != ATTACHMENT_ATTESTATION_SCOPE:
        fail(
            "attachment lease may attest only adapter-reported live-tab attachment",
            f"{path}.attestation_scope",
        )
    issued_at = _validate_timestamp(lease["issued_at"], f"{path}.issued_at")
    expires_at = _validate_timestamp(lease["expires_at"], f"{path}.expires_at")
    if _timestamp_value(expires_at) - _timestamp_value(issued_at) != ATTACHMENT_LEASE_SECONDS:
        fail(
            f"browser attachment lease must last exactly {ATTACHMENT_LEASE_SECONDS} seconds",
            f"{path}.expires_at",
        )
    attachment = validate_attachment_verification(
        lease["attachment_verification"],
        f"{path}.attachment_verification",
        specialist_agent_id=lease["executor_agent_id"],
        allowed_methods=LEASE_ATTACHMENT_METHODS,
    )
    if not _same_timestamp_instant(attachment["observed_at"], issued_at):
        fail(
            "attachment probe observed_at must equal lease issued_at",
            f"{path}.attachment_verification.observed_at",
        )
    if document_digest(attachment) != lease["attachment_digest"]:
        fail(
            "attachment_digest does not match the live-tab verification",
            f"{path}.attachment_digest",
        )
    lease["attachment_verification"] = attachment
    verify_artifact_seal(lease, path)
    return lease


def _validate_lease_bindings(
    lease: dict[str, Any],
    *,
    assignment: Mapping[str, Any],
    resource: Mapping[str, Any],
    claim_state: Mapping[str, Any],
    lineage: Mapping[str, Any],
    lead: Mapping[str, Any],
    bootstrap: Mapping[str, Any],
    run_id: str,
    path: str,
) -> None:
    segments = [
        item
        for item in lineage["segments"]
        if item["executor_agent_id"] == lease["executor_agent_id"]
        and item["claim_id"] == lease["claim_id"]
        and item["lease_generation"] == lease["lease_generation"]
        and item["browser_resource_id"] == lease["browser_resource_id"]
    ]
    event = claim_state["events_by_id"].get(lease["claim_event_id"])
    expected_executor = _expected_executor(assignment, segments[0], lead) if len(segments) == 1 else None
    if (
        lease["run_id"] != run_id
        or lease["attempt_lineage_id"] != assignment["attempt_lineage_id"]
        or lease["task_label"] != assignment["task_label"]
        or lease["packet_digest"] != assignment["packet_digest"]
        or lease["browser_resource_id"] != assignment["browser_resource_id"]
        or len(segments) != 1
        or lease["executor_role"] != segments[0]["role"]
        or lease["executor"] != expected_executor
        or event is None
        or event["event_type"] not in {"claim-accepted", "accessibility-verified"}
        or event["content_digest"] != lease["claim_event_digest"]
    ):
        fail("attachment lease differs from its assignment, claim, or executor authority", path)
    for field, expected in {
        "assignment_id": lease["assignment_id"],
        "attempt_lineage_id": lease["attempt_lineage_id"],
        "resource_id": lease["browser_resource_id"],
        "browser_id": resource["browser_id"],
        "tab_id": resource["tab_id"],
        "claim_id": lease["claim_id"],
        "lease_generation": lease["lease_generation"],
        "owner_agent_id": lease["executor_agent_id"],
    }.items():
        if event[field] != expected:
            fail("attachment lease claim event binding is stale", f"{path}.{field}")
    expected_coordinates = {
        "specialist": lease["executor"],
        "browser_resource_id": resource["resource_id"],
        "browser_id": resource["browser_id"],
        "browser_identity": resource["browser_identity"],
        "session_browser_id": browser_session_alias(resource, lease["executor_agent_id"], path),
        "provider_tab_id": resource["tab_id"],
        "tab_id_source": resource["tab_id_source"],
    }
    attachment = lease["attachment_verification"]
    if {key: attachment[key] for key in expected_coordinates} != expected_coordinates:
        fail("attachment lease differs from exact browser setup coordinates", path)
    for field, expected in {
        "browser_id": resource["browser_id"],
        "browser_identity": resource["browser_identity"],
        "session_browser_id": expected_coordinates["session_browser_id"],
        "provider_tab_id": resource["tab_id"],
        "tab_id_source": resource["tab_id_source"],
    }.items():
        if lease[field] != expected:
            fail("attachment lease coordinate projection is stale", f"{path}.{field}")
    if attachment["verification_method"] == "create-browser-tab":
        matches = [
            item
            for item in bootstrap["allocations"]
            if item["specialist_agent_id"] == lease["executor_agent_id"]
            and item["browser_resource_id"] == lease["browser_resource_id"]
            and item["outcome"] == "ready"
            and item["binding_status"] == "live"
            and item["attachment_verification"] == attachment
        ]
        if lease["lease_sequence"] != 1 or len(matches) != 1:
            fail(
                "create-browser-tab lease must be the exact bound run allocation",
                f"{path}.attachment_verification",
            )


def validate_attachment_leases(
    value: Any,
    assignments: list[dict[str, Any]],
    resources: Mapping[str, dict[str, Any]],
    claim_state: Mapping[str, Any],
    lineages: Mapping[str, dict[str, Any]],
    lead: Mapping[str, Any],
    bootstrap: Mapping[str, Any],
    run_id: str,
    path: str = "attachment_leases",
) -> list[dict[str, Any]]:
    """Validate immutable lease history against exact orchestration authority."""

    assignment_by_id = _assignment_map(assignments)
    leases: list[dict[str, Any]] = []
    seen_digests: set[str] = set()
    last_issue_by_claim: dict[tuple[str, str, int], float] = {}
    last_sequence_by_claim: dict[tuple[str, str, int], int] = {}
    for index, raw in enumerate(expect_list(value, path)):
        item_path = f"{path}[{index}]"
        lease = _validate_lease_shape(raw, item_path)
        assignment = assignment_by_id.get(lease["assignment_id"])
        resource = resources.get(lease["browser_resource_id"])
        lineage = lineages.get(lease["attempt_lineage_id"])
        if assignment is None or resource is None or lineage is None:
            fail("attachment lease references unknown orchestration authority", item_path)
        _validate_lease_bindings(
            lease,
            assignment=assignment,
            resource=resource,
            claim_state=claim_state,
            lineage=lineage,
            lead=lead,
            bootstrap=bootstrap,
            run_id=run_id,
            path=item_path,
        )
        issued = _timestamp_value(lease["issued_at"])
        renewal_key = (
            lease["assignment_id"], lease["claim_id"], lease["lease_generation"]
        )
        previous = last_issue_by_claim.get(renewal_key)
        if previous is not None and issued <= previous:
            fail("attachment lease renewals must be strictly chronological", f"{item_path}.issued_at")
        expected_sequence = last_sequence_by_claim.get(renewal_key, 0) + 1
        if lease["lease_sequence"] != expected_sequence:
            fail(
                "attachment lease sequence must increment exactly once per claim generation",
                f"{item_path}.lease_sequence",
            )
        if lease["content_digest"] in seen_digests:
            fail("duplicate browser attachment lease", f"{item_path}.content_digest")
        last_issue_by_claim[renewal_key] = issued
        last_sequence_by_claim[renewal_key] = lease["lease_sequence"]
        seen_digests.add(lease["content_digest"])
        leases.append(lease)
    return leases


def _current_context(state: Mapping[str, Any], assignment_id: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    assignment = next(
        (item for item in state["assignment_locks"] if item["assignment_id"] == assignment_id),
        None,
    )
    lineage = next(
        (item for item in state["attempt_lineages"] if item["assignment_id"] == assignment_id),
        None,
    )
    if assignment is None or lineage is None:
        fail("attachment lease requires an active orchestration assignment", "assignment_id")
    segment = lineage["segments"][-1]
    claim_events = [item for item in state["claim_history"] if item["claim_id"] == segment["claim_id"]]
    if segment["status"] != "active" or not claim_events:
        fail("attachment lease requires one active fenced claim segment", "assignment_id")
    return assignment, segment, claim_events[-1]


def attachment_lease_status(
    state: Mapping[str, Any],
    assignment_id: str,
    *,
    evaluated_at: str,
) -> tuple[str, dict[str, Any] | None]:
    """Return missing, expired, or current for the active claim's latest lease."""

    _validate_timestamp(evaluated_at, "evaluated_at")
    _, segment, _ = _current_context(state, assignment_id)
    matches = [
        item
        for item in state["attachment_leases"]
        if item["assignment_id"] == assignment_id
        and item["claim_id"] == segment["claim_id"]
        and item["lease_generation"] == segment["lease_generation"]
        and item["executor_agent_id"] == segment["executor_agent_id"]
    ]
    if not matches:
        return "missing", None
    lease = matches[-1]
    instant = _timestamp_value(evaluated_at)
    if instant < _timestamp_value(lease["issued_at"]):
        fail("browser call evaluation precedes its attachment attestation", "evaluated_at")
    return ("expired", lease) if instant >= _timestamp_value(lease["expires_at"]) else ("current", lease)


def attachment_lease_covers_call(
    lease: Mapping[str, Any], *, evaluated_at: str, timeout_ms: int
) -> bool:
    """Require the entire declared call timeout to fit in the validated lease."""

    return (
        _timestamp_value(lease["expires_at"]) - _timestamp_value(evaluated_at)
        >= timeout_ms / 1000
    )


def next_attachment_lease_sequence(
    state: Mapping[str, Any], assignment_id: str
) -> tuple[int, int]:
    """Return the active claim generation and its next append-only lease sequence."""

    _, segment, _ = _current_context(state, assignment_id)
    count = sum(
        item["assignment_id"] == assignment_id
        and item["claim_id"] == segment["claim_id"]
        and item["lease_generation"] == segment["lease_generation"]
        for item in state["attachment_leases"]
    )
    return segment["lease_generation"], count + 1


def attachment_lease_input_path(
    run_dir: Path, state: Mapping[str, Any], assignment_id: str
) -> Path:
    """Project the canonical append-only input path for the next live-tab probe."""

    generation, sequence = next_attachment_lease_sequence(state, assignment_id)
    filename = (
        f"{assignment_id}.g{generation:04d}.r{sequence:04d}.attachment-lease.json"
    )
    return run_dir / "orchestration" / "inputs" / filename


def _build_lease(
    state: dict[str, Any], source: dict[str, Any], evaluated_at: str
) -> dict[str, Any]:
    assignment_id = expect_stable_id(source.get("assignment_id"), "attachment-lease:$.assignment_id")
    assignment, segment, claim_event = _current_context(state, assignment_id)
    if claim_event["event_type"] not in {"claim-accepted", "accessibility-verified"}:
        fail("attachment lease requires an accepted and usable browser claim", "attachment-lease:$.assignment_id")
    expected_input = {
        "task_label": assignment["task_label"],
        "packet_digest": assignment["packet_digest"],
        "attestation_scope": ATTACHMENT_ATTESTATION_SCOPE,
    }
    for field, expected in expected_input.items():
        if source[field] != expected:
            fail("attachment lease input differs from assignment authority", f"attachment-lease:$.{field}")
    issued_at = _validate_timestamp(source["issued_at"], "attachment-lease:$.issued_at")
    expires_at = _validate_timestamp(source["expires_at"], "attachment-lease:$.expires_at")
    command_evaluated_at = _validate_timestamp(evaluated_at, "evaluated_at")
    if not _same_timestamp_instant(issued_at, command_evaluated_at):
        fail("attachment lease issued_at must equal the command evaluated_at", "attachment-lease:$.issued_at")
    if _timestamp_value(expires_at) - _timestamp_value(issued_at) != ATTACHMENT_LEASE_SECONDS:
        fail(f"attachment lease expires_at must be exactly {ATTACHMENT_LEASE_SECONDS} seconds after issued_at", "attachment-lease:$.expires_at")
    resource = next(item for item in state["browser_resources"] if item["resource_id"] == assignment["browser_resource_id"])
    executor = _expected_executor(assignment, segment, state["lead"])
    _, expected_sequence = next_attachment_lease_sequence(state, assignment_id)
    lease_sequence = expect_int(
        source["lease_sequence"], "attachment-lease:$.lease_sequence", minimum=1
    )
    if lease_sequence != expected_sequence:
        fail(
            "attachment lease input is stale or skips the next lease sequence",
            "attachment-lease:$.lease_sequence",
        )
    attachment = validate_attachment_verification(
        source["attachment_verification"],
        "attachment-lease:$.attachment_verification",
        specialist_agent_id=segment["executor_agent_id"],
        allowed_methods=LEASE_ATTACHMENT_METHODS,
    )
    if not _same_timestamp_instant(attachment["observed_at"], issued_at):
        fail(
            "attachment probe observed_at must equal lease issued_at",
            "attachment-lease:$.attachment_verification.observed_at",
        )
    expected_attachment = {
        "specialist": executor,
        "browser_resource_id": resource["resource_id"],
        "browser_id": resource["browser_id"],
        "browser_identity": resource["browser_identity"],
        "session_browser_id": browser_session_alias(resource, segment["executor_agent_id"]),
        "provider_tab_id": resource["tab_id"],
        "tab_id_source": resource["tab_id_source"],
    }
    if {key: attachment[key] for key in expected_attachment} != expected_attachment:
        fail("attachment lease proof differs from active setup coordinates", "attachment-lease:$.attachment_verification")
    if attachment["verification_method"] == "create-browser-tab":
        matches = [
            item
            for item in state["browser_bootstrap"]["allocations"]
            if item["specialist_agent_id"] == segment["executor_agent_id"]
            and item["browser_resource_id"] == resource["resource_id"]
            and item["outcome"] == "ready"
            and item["binding_status"] == "live"
            and item["attachment_verification"] == attachment
        ]
        if lease_sequence != 1 or len(matches) != 1:
            fail(
                "create-browser-tab lease must be the exact bound run allocation",
                "attachment-lease:$.attachment_verification",
            )
    return seal_artifact({
        "schema_version": SCHEMA_VERSION,
        "kind": "browser-attachment-lease",
        "run_id": state["run_id"],
        "assignment_id": assignment_id,
        "attempt_lineage_id": assignment["attempt_lineage_id"],
        "task_label": assignment["task_label"],
        "packet_digest": assignment["packet_digest"],
        "executor": executor,
        "executor_agent_id": segment["executor_agent_id"],
        "executor_role": segment["role"],
        "browser_resource_id": resource["resource_id"],
        "browser_id": resource["browser_id"],
        "browser_identity": resource["browser_identity"],
        "session_browser_id": expected_attachment["session_browser_id"],
        "provider_tab_id": resource["tab_id"],
        "tab_id_source": resource["tab_id_source"],
        "claim_id": segment["claim_id"],
        "claim_event_id": claim_event["event_id"],
        "claim_event_digest": claim_event["content_digest"],
        "lease_generation": segment["lease_generation"],
        "lease_sequence": lease_sequence,
        "attestation_scope": ATTACHMENT_ATTESTATION_SCOPE,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "attachment_digest": document_digest(attachment),
        "attachment_verification": attachment,
    })


def append_browser_attachment_lease(
    state: dict[str, Any], observation: Any, *, evaluated_at: str
) -> dict[str, Any]:
    """Seal a state update after a fresh exact live-tab attachment probe."""

    source = expect_object(observation, "attachment-lease:$")
    expect_keys(
        source,
        "attachment-lease:$",
        required={
            "assignment_id",
            "task_label",
            "packet_digest",
            "attestation_scope",
            "issued_at",
            "expires_at",
            "lease_sequence",
            "attachment_verification",
        },
    )
    assignment_id = expect_stable_id(
        source["assignment_id"], "attachment-lease:$.assignment_id"
    )
    if any(
        "after" not in pair
        and pair["before"]["assignment_id"] == assignment_id
        for pair in state["browser_calls"]
    ):
        fail(
            "attachment lease cannot be renewed while its assignment call is open",
            "browser_calls",
        )
    lease = _build_lease(state, source, evaluated_at)
    status, prior = attachment_lease_status(state, lease["assignment_id"], evaluated_at=evaluated_at)
    if status == "current" and prior is not None:
        fail("a current attachment lease must not be replaced before expiry", "attachment-lease:$.issued_at")
    updated = {**state, "attachment_leases": [*state["attachment_leases"], lease]}
    updated.pop("content_digest", None)
    return seal_artifact(updated)


def validate_call_attachment_leases(
    calls: list[dict[str, Any]], leases: list[dict[str, Any]], path: str
) -> None:
    """Bind every packet-compiled call to the exact lease consumed at start."""

    by_digest = {item["content_digest"]: item for item in leases}
    for pair in calls:
        before = pair["before"]
        if "execution_action" not in before:
            continue
        lease_digest = expect_digest(
            before.get("attachment_lease_digest"),
            f"{path}.browser_calls.attachment_lease_digest",
        )
        lease = by_digest.get(lease_digest)
        if lease is None:
            fail("compiled browser call references an unknown attachment lease", f"{path}.browser_calls")
        evaluated_at = _timestamp_value(
            _validate_timestamp(
                before.get("evaluated_at"),
                f"{path}.browser_calls.evaluated_at",
            )
        )
        if not (
            _timestamp_value(lease["issued_at"])
            <= evaluated_at
            < _timestamp_value(lease["expires_at"])
        ):
            fail(
                "compiled browser call evaluated_at falls outside its attachment lease",
                f"{path}.browser_calls.evaluated_at",
            )
        expected = {
            "assignment_id": before["assignment_id"],
            "attempt_lineage_id": before["attempt_lineage_id"],
            "browser_resource_id": before["resource_id"],
            "browser_id": before["browser_id"],
            "session_browser_id": before["session_browser_id"],
            "provider_tab_id": before["tab_id"],
            "claim_id": before["claim_id"],
            "lease_generation": before["lease_generation"],
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
        }
        if any(lease[key] != value for key, value in expected.items()):
            fail("compiled browser call escaped its attachment lease", f"{path}.browser_calls")
