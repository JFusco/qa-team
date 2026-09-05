"""Strict validation for catalog records and their safe payloads."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from fnmatch import fnmatchcase
from typing import Any, Mapping

from ..core import (
    CHECKPOINT_STATUS_VALUES,
    CONFIDENCE_VALUES,
    FINAL_COVERAGE_VALUES,
    RISK_VALUES,
    canonical_json,
    canonical_text,
    digest,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    finding_key,
    verify_artifact_seal,
)
from .constants import (
    CONFIDENCE_SCORE,
    DEFAULT_RETENTION_DAYS,
    MAX_FLAKY_RUNS,
    MEMORY_KINDS,
    MEMORY_RECORD_STATUSES,
    SELECTOR_SCORE,
    SPECIALIST_MEMORY_SCORE_THRESHOLD,
)
from .security import (
    CONSOLE_SIGNATURE_RE,
    FINDING_KEY_RE,
    MEMORY_ID_RE,
    OBSERVATION_ID_RE,
    empty_selectors,
    expect_excerpt,
    normalize_selectors,
    reject_forbidden_memory_data,
    timestamp_value,
    validate_route_pattern,
    validate_timestamp,
)


def console_signature(level: str, message_template: str, source: str | None, top_frame: str | None) -> str:
    return digest("qaconsole", {
        "level": canonical_text(level).casefold(), "message_template": canonical_text(message_template),
        "source": canonical_text(source) if source else None,
        "top_frame": canonical_text(top_frame) if top_frame else None,
    })


def _validate_source(value: Any, path: str) -> None:
    source = expect_object(value, path)
    expect_keys(source, path, required={"kind", "reference"})
    expect_enum(source["kind"], f"{path}.kind", {"user-instruction", "requirement", "browser-observation", "unknown"})
    expect_excerpt(source["reference"], f"{path}.reference")


def _validate_identity(value: Any, path: str) -> dict[str, Any]:
    identity = expect_object(value, path)
    fields = {"scope_id", "module_id", "workflow_id", "route_pattern", "state_id", "action_id", "failure_code", "expected_invariant_id"}
    expect_keys(identity, path, required=fields, optional={"cms_adapter_id"})
    for field in fields - {"route_pattern"}:
        expect_stable_id(identity[field], f"{path}.{field}")
    validate_route_pattern(identity["route_pattern"], f"{path}.route_pattern")
    if "cms_adapter_id" in identity:
        expect_stable_id(identity["cms_adapter_id"], f"{path}.cms_adapter_id")
    return identity


def _validate_workflow(payload: dict[str, Any], path: str) -> None:
    expect_keys(
        payload,
        path,
        required={"workflow"},
        optional={"checkpoint_reachability", "case_variants"},
    )
    workflow = expect_object(payload["workflow"], f"{path}.workflow")
    expect_keys(workflow, f"{path}.workflow", required={"workflow_id", "title", "prerequisites", "entry_step_ids", "terminal_step_ids", "steps", "transitions"})
    expect_stable_id(workflow["workflow_id"], f"{path}.workflow.workflow_id")
    expect_excerpt(workflow["title"], f"{path}.workflow.title")
    entry = set(expect_id_list(workflow["entry_step_ids"], f"{path}.workflow.entry_step_ids", nonempty=True))
    terminal = set(expect_id_list(workflow["terminal_step_ids"], f"{path}.workflow.terminal_step_ids", nonempty=True))
    for index, raw in enumerate(expect_list(workflow["prerequisites"], f"{path}.workflow.prerequisites")):
        item_path = f"{path}.workflow.prerequisites[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"prerequisite_id", "statement", "source"})
        expect_stable_id(item["prerequisite_id"], f"{item_path}.prerequisite_id")
        expect_excerpt(item["statement"], f"{item_path}.statement")
        _validate_source(item["source"], f"{item_path}.source")
    reachability = payload.get("checkpoint_reachability", [])
    for index, raw in enumerate(reachability):
        item_path = f"{path}.checkpoint_reachability[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item, item_path,
            required={
                "case_id", "attempt_id", "checkpoint_id", "workflow_step_id",
                "status", "observed", "evidence_ids", "source",
            },
        )
        for field in ("case_id", "attempt_id", "checkpoint_id", "workflow_step_id"):
            expect_stable_id(item[field], f"{item_path}.{field}")
        expect_enum(item["status"], f"{item_path}.status", CHECKPOINT_STATUS_VALUES)
        expect_excerpt(item["observed"], f"{item_path}.observed")
        expect_id_list(item["evidence_ids"], f"{item_path}.evidence_ids")
        _validate_source(item["source"], f"{item_path}.source")
        if item["source"]["kind"] != "browser-observation":
            fail("checkpoint reachability requires browser-observation source", f"{item_path}.source.kind")
    step_ids: set[str] = set()
    for index, raw in enumerate(expect_list(workflow["steps"], f"{path}.workflow.steps", nonempty=True)):
        item_path = f"{path}.workflow.steps[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"step_id", "action", "expected_state", "source"})
        step_id = expect_stable_id(item["step_id"], f"{item_path}.step_id")
        if step_id in step_ids:
            fail("duplicate workflow step", f"{item_path}.step_id")
        step_ids.add(step_id)
        expect_excerpt(item["action"], f"{item_path}.action")
        expect_excerpt(item["expected_state"], f"{item_path}.expected_state")
        _validate_source(item["source"], f"{item_path}.source")
    if (entry | terminal) - step_ids:
        fail("workflow entry/terminal IDs must reference steps", f"{path}.workflow")
    if any(item["workflow_step_id"] not in step_ids for item in reachability):
        fail("checkpoint reachability references an unknown workflow step", f"{path}.checkpoint_reachability")
    expected_reachability = sorted(
        reachability,
        key=lambda item: (item["case_id"], item["attempt_id"], item["checkpoint_id"]),
    )
    if reachability != expected_reachability:
        fail("checkpoint reachability must be sorted", f"{path}.checkpoint_reachability")
    case_variants = payload.get("case_variants", [])
    if bool(reachability) != bool(case_variants):
        fail(
            "observed workflow reachability requires exact case variants",
            path,
        )
    if case_variants:
        _validate_case_variants(case_variants, f"{path}.case_variants")
        if {item["case_id"] for item in case_variants} != {
            item["case_id"] for item in reachability
        }:
            fail(
                "observed workflow variants must cover its reached cases exactly",
                f"{path}.case_variants",
            )
    for index, raw in enumerate(expect_list(workflow["transitions"], f"{path}.workflow.transitions")):
        item_path = f"{path}.workflow.transitions[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"transition_id", "from_step_id", "to_step_id", "condition", "unmet_behavior", "source"})
        expect_stable_id(item["transition_id"], f"{item_path}.transition_id")
        left = expect_stable_id(item["from_step_id"], f"{item_path}.from_step_id")
        right = expect_stable_id(item["to_step_id"], f"{item_path}.to_step_id")
        if left not in step_ids or right not in step_ids or left in terminal:
            fail("invalid workflow transition endpoints", item_path)
        expect_excerpt(item["condition"], f"{item_path}.condition")
        expect_excerpt(item["unmet_behavior"], f"{item_path}.unmet_behavior")
        _validate_source(item["source"], f"{item_path}.source")


def _validate_finding(payload: dict[str, Any], path: str) -> None:
    expect_keys(payload, path, required={"finding_key", "identity", "title", "triage", "occurrence", "case_ids"})
    identity = _validate_identity(payload["identity"], f"{path}.identity")
    key = expect_string(payload["finding_key"], f"{path}.finding_key")
    if not FINDING_KEY_RE.fullmatch(key) or key != finding_key(identity):
        fail("finding key does not match semantic identity", f"{path}.finding_key")
    expect_excerpt(payload["title"], f"{path}.title")
    expect_id_list(payload["case_ids"], f"{path}.case_ids", nonempty=True)
    triage = expect_object(payload["triage"], f"{path}.triage")
    expect_keys(triage, f"{path}.triage", required={"disposition", "severity", "expected_behavior_confirmed", "lead_reviewed"})
    expect_enum(triage["disposition"], f"{path}.triage.disposition", {"validated", "needs-product-decision", "duplicate", "not-a-defect", "sensitive-hold", "insufficient-evidence"})
    expect_enum(triage["severity"], f"{path}.triage.severity", RISK_VALUES)
    expect_bool(triage["expected_behavior_confirmed"], f"{path}.triage.expected_behavior_confirmed")
    expect_bool(triage["lead_reviewed"], f"{path}.triage.lead_reviewed")
    occurrence = expect_object(payload["occurrence"], f"{path}.occurrence")
    expect_keys(occurrence, f"{path}.occurrence", required={"attempts", "observed", "rate"})
    attempts = expect_int(occurrence["attempts"], f"{path}.occurrence.attempts", minimum=0)
    observed = expect_int(occurrence["observed"], f"{path}.occurrence.observed", minimum=0)
    if observed > attempts or occurrence["rate"] != f"{observed}/{attempts}":
        fail("finding occurrence is inconsistent", f"{path}.occurrence")


def _validate_flake(payload: dict[str, Any], path: str) -> None:
    expect_keys(
        payload,
        path,
        required={
            "case_id", "case_variants", "outcome_counts", "attempts",
            "observed_failures", "checkpoint_gaps", "run_ids",
        },
    )
    case_id = expect_stable_id(payload["case_id"], f"{path}.case_id")
    contexts = _validate_case_variants(
        payload["case_variants"], f"{path}.case_variants"
    )
    if [item["case_id"] for item in contexts] != [case_id]:
        fail(
            "flaky-path variants must target exactly its case",
            f"{path}.case_variants",
        )
    counts = expect_object(payload["outcome_counts"], f"{path}.outcome_counts")
    expect_keys(counts, f"{path}.outcome_counts", required=set(FINAL_COVERAGE_VALUES))
    total = sum(expect_int(counts[key], f"{path}.outcome_counts.{key}", minimum=0) for key in FINAL_COVERAGE_VALUES)
    attempts = expect_int(payload["attempts"], f"{path}.attempts", minimum=1)
    if total != attempts or counts["fail"] != payload["observed_failures"]:
        fail("flaky-path totals are inconsistent", path)
    expect_int(payload["observed_failures"], f"{path}.observed_failures", minimum=0)
    expect_id_list(payload["checkpoint_gaps"], f"{path}.checkpoint_gaps")
    runs = expect_id_list(payload["run_ids"], f"{path}.run_ids", nonempty=True)
    if len(runs) > 20:
        fail("flaky-path retains at most 20 runs", f"{path}.run_ids")


def _validate_case_variants(value: Any, path: str) -> list[dict[str, Any]]:
    contexts = expect_list(value, path, nonempty=True)
    case_ids: list[str] = []
    for index, raw in enumerate(contexts):
        item_path = f"{path}[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"case_id", "variants"})
        case_ids.append(expect_stable_id(item["case_id"], f"{item_path}.case_id"))
        variants = expect_object(item["variants"], f"{item_path}.variants")
        if not {"browser_profile", "persona"} <= set(variants):
            fail(
                "case variants require browser_profile and persona",
                f"{item_path}.variants",
            )
        for key, variant in variants.items():
            expect_stable_id(key, f"{item_path}.variants.key")
            expect_stable_id(variant, f"{item_path}.variants.{key}")
    if case_ids != sorted(set(case_ids)):
        fail("case variants must be unique and sorted", path)
    return contexts


def _validate_edge(payload: dict[str, Any], path: str, *, active: bool) -> None:
    expect_keys(
        payload, path,
        required={
            "left_case_id", "right_case_id", "basis", "finding_keys",
            "support_count", "case_variants",
        },
        optional={"joint_failure_run_ids"},
    )
    left = expect_stable_id(payload["left_case_id"], f"{path}.left_case_id")
    right = expect_stable_id(payload["right_case_id"], f"{path}.right_case_id")
    if left >= right:
        fail("regression-edge case IDs must be distinct and sorted", path)
    basis = expect_enum(payload["basis"], f"{path}.basis", {"shared-root-cause", "statistical"})
    keys = expect_string_list(
        payload["finding_keys"], f"{path}.finding_keys",
        nonempty=basis == "shared-root-cause",
    )
    if keys != sorted(set(keys)) or any(not FINDING_KEY_RE.fullmatch(key) for key in keys):
        fail("invalid regression-edge finding keys", f"{path}.finding_keys")
    expect_int(payload["support_count"], f"{path}.support_count", minimum=1)
    joint_runs = expect_id_list(payload.get("joint_failure_run_ids", []), f"{path}.joint_failure_run_ids")
    if active and basis == "statistical" and len(set(joint_runs)) < 3:
        fail("statistical regression edges require three joint-failure runs", f"{path}.joint_failure_run_ids")
    contexts = _validate_case_variants(
        payload["case_variants"], f"{path}.case_variants"
    )
    if [item.get("case_id") for item in contexts] != [left, right]:
        fail("regression edge variant contexts must follow its case pair", f"{path}.case_variants")


def _validate_noise(payload: dict[str, Any], path: str, *, active: bool) -> None:
    expect_keys(
        payload, path,
        required={
            "signature", "level", "message_template", "message_digest", "source",
            "top_frame", "route_pattern", "state_id", "max_occurrences",
            "case_ids", "action_ids", "checkpoint_ids", "correlation",
            "clean_run_ids", "approval",
        },
    )
    level = expect_enum(payload["level"], f"{path}.level", {"debug", "info", "warning", "error"})
    message = expect_excerpt(payload["message_template"], f"{path}.message_template")
    if message != canonical_text(message):
        fail("console message template must use canonical whitespace", f"{path}.message_template")
    if expect_digest(payload["message_digest"], f"{path}.message_digest") != document_digest(message):
        fail("message_digest does not match normalized template", f"{path}.message_digest")
    source = None if payload["source"] is None else expect_excerpt(payload["source"], f"{path}.source")
    top = None if payload["top_frame"] is None else expect_excerpt(payload["top_frame"], f"{path}.top_frame")
    if (source and source != canonical_text(source)) or (top and top != canonical_text(top)):
        fail("console source/frame must use canonical whitespace", path)
    signature = expect_string(payload["signature"], f"{path}.signature")
    if not CONSOLE_SIGNATURE_RE.fullmatch(signature) or signature != console_signature(level, message, source, top):
        fail("invalid console signature", f"{path}.signature")
    validate_route_pattern(payload["route_pattern"], f"{path}.route_pattern")
    expect_stable_id(payload["state_id"], f"{path}.state_id")
    expect_int(payload["max_occurrences"], f"{path}.max_occurrences", minimum=1)
    expect_id_list(payload["case_ids"], f"{path}.case_ids", nonempty=True)
    expect_id_list(payload["action_ids"], f"{path}.action_ids")
    expect_id_list(payload["checkpoint_ids"], f"{path}.checkpoint_ids", nonempty=True)
    if payload["correlation"] != "none":
        fail("known console noise must have no failure correlation", f"{path}.correlation")
    clean_runs = expect_id_list(payload["clean_run_ids"], f"{path}.clean_run_ids")
    if active and len(set(clean_runs)) < 3:
        fail("known console noise requires three distinct clean completed runs", f"{path}.clean_run_ids")
    if payload["approval"] is None:
        if active:
            fail("active known console noise requires explicit approval", f"{path}.approval")
        return
    approval = expect_object(payload["approval"], f"{path}.approval")
    expect_keys(approval, f"{path}.approval", required={"owner", "rationale", "valid_from", "valid_until", "occurrence_range", "context"})
    expect_excerpt(approval["owner"], f"{path}.approval.owner")
    expect_excerpt(approval["rationale"], f"{path}.approval.rationale")
    start = validate_timestamp(approval["valid_from"], f"{path}.approval.valid_from")
    end = validate_timestamp(approval["valid_until"], f"{path}.approval.valid_until")
    if timestamp_value(end) <= timestamp_value(start):
        fail("known-noise approval validity range is empty", f"{path}.approval")
    occurrence_range = expect_object(approval["occurrence_range"], f"{path}.approval.occurrence_range")
    expect_keys(occurrence_range, f"{path}.approval.occurrence_range", required={"minimum", "maximum"})
    minimum = expect_int(occurrence_range["minimum"], f"{path}.approval.occurrence_range.minimum", minimum=0)
    maximum = expect_int(occurrence_range["maximum"], f"{path}.approval.occurrence_range.maximum", minimum=minimum)
    if active and not minimum <= payload["max_occurrences"] <= maximum:
        fail("observed console count is outside approval range", f"{path}.approval.occurrence_range")
    context = expect_object(approval["context"], f"{path}.approval.context")
    expect_keys(context, f"{path}.approval.context", required={"route_pattern", "state_id", "case_ids", "action_ids", "checkpoint_ids", "browser_profiles", "personas"})
    validate_route_pattern(context["route_pattern"], f"{path}.approval.context.route_pattern")
    expect_stable_id(context["state_id"], f"{path}.approval.context.state_id")
    for field in ("case_ids", "action_ids", "checkpoint_ids", "browser_profiles", "personas"):
        expect_id_list(context[field], f"{path}.approval.context.{field}")
    if context["route_pattern"] != payload["route_pattern"] or context["state_id"] != payload["state_id"]:
        fail("known-noise approval route/state context mismatch", f"{path}.approval.context")
    for field in ("case_ids", "action_ids", "checkpoint_ids"):
        if context[field] != payload[field]:
            fail("known-noise approval context mismatch", f"{path}.approval.context.{field}")


def validate_memory_payload(memory_kind: str, value: Any, path: str, *, record_status: str = "active") -> dict[str, Any]:
    payload = expect_object(value, path)
    if memory_kind == "known-console-noise":
        _validate_noise(payload, path, active=record_status == "active")
    else:
        if memory_kind == "regression-edge":
            _validate_edge(payload, path, active=record_status == "active")
        else:
            {"workflow": _validate_workflow, "finding-history": _validate_finding, "flaky-path": _validate_flake}[memory_kind](payload, path)
    reject_forbidden_memory_data(payload, path)
    return payload


def aggregate_memory_payload(
    memory_kind: str, observations: list[dict[str, Any]],
    approval: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Derive the only valid aggregate from provenance-bound observations."""
    chronological = sorted(
        observations,
        key=lambda item: (
            timestamp_value(item["observed_at"]),
            item["observation_id"],
        ),
    )
    payloads = [item["payload"] for item in chronological]
    latest = dict(payloads[-1])
    if memory_kind == "flaky-path":
        latest["outcome_counts"] = {
            key: sum(payload["outcome_counts"][key] for payload in payloads)
            for key in latest["outcome_counts"]
        }
        latest["attempts"] = sum(latest["outcome_counts"].values())
        latest["observed_failures"] = latest["outcome_counts"]["fail"]
        latest["checkpoint_gaps"] = sorted({
            gap for payload in payloads for gap in payload["checkpoint_gaps"]
        })
        latest["run_ids"] = list(
            dict.fromkeys(
                run_id
                for payload in payloads
                for run_id in payload["run_ids"]
            )
        )[-MAX_FLAKY_RUNS:]
    elif memory_kind == "regression-edge":
        latest["finding_keys"] = sorted({
            key for payload in payloads for key in payload["finding_keys"]
        })
        latest["joint_failure_run_ids"] = sorted({
            run_id for payload in payloads
            for run_id in payload.get("joint_failure_run_ids", [])
        })
        latest["support_count"] = max(
            len(latest["joint_failure_run_ids"]),
            *(payload["support_count"] for payload in payloads),
        )
    elif memory_kind == "known-console-noise":
        latest["max_occurrences"] = max(
            payload["max_occurrences"] for payload in payloads
        )
        for field in ("case_ids", "action_ids", "checkpoint_ids"):
            latest[field] = sorted({
                value for payload in payloads for value in payload[field]
            })
        latest["clean_run_ids"] = sorted(
            {
                run_id
                for payload in payloads
                for run_id in payload["clean_run_ids"]
            }
        )
        latest["approval"] = approval
    return latest


def validate_record_observation(value: Any, memory_kind: str, path: str, *, record_status: str = "active") -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(item, path, required={"observation_id", "run_id", "observed_at", "authority_digests", "evidence_ids", "payload", "payload_digest", "content_digest"})
    if not OBSERVATION_ID_RE.fullmatch(expect_string(item["observation_id"], f"{path}.observation_id")):
        fail("invalid memory observation ID", f"{path}.observation_id")
    run_id = expect_stable_id(item["run_id"], f"{path}.run_id")
    validate_timestamp(item["observed_at"], f"{path}.observed_at")
    sources = expect_object(item["authority_digests"], f"{path}.authority_digests")
    expect_keys(sources, f"{path}.authority_digests", required={"plan"}, optional={"ledger", "handoffs", "triage", "report", "console_observations"})
    for key, value in sources.items():
        expect_digest(value, f"{path}.authority_digests.{key}")
    expect_id_list(item["evidence_ids"], f"{path}.evidence_ids")
    payload = validate_memory_payload(memory_kind, item["payload"], f"{path}.payload", record_status=record_status)
    if memory_kind == "flaky-path" and payload["run_ids"] != [run_id]:
        fail(
            "a flaky-path observation may claim support only from its own run",
            f"{path}.payload.run_ids",
        )
    if memory_kind == "regression-edge" and payload.get(
        "joint_failure_run_ids", []
    ) not in ([], [run_id]):
        fail(
            "a regression-edge observation may claim support only from its own run",
            f"{path}.payload.joint_failure_run_ids",
        )
    if memory_kind == "known-console-noise":
        if payload["clean_run_ids"] not in ([], [run_id]):
            fail(
                "a console observation may claim clean support only from its own run",
                f"{path}.payload.clean_run_ids",
            )
        if payload["approval"] is not None:
            fail(
                "known-console approval belongs only on the aggregate payload",
                f"{path}.payload.approval",
            )
    if expect_digest(item["payload_digest"], f"{path}.payload_digest") != document_digest(payload):
        fail("payload digest mismatch", f"{path}.payload_digest")
    verify_artifact_seal(item, path)
    return item


def validate_memory_record(value: Any, path: str = "$.record") -> dict[str, Any]:
    record = expect_object(value, path)
    expect_keys(
        record, path,
        required={
            "memory_id", "memory_kind", "subject_key", "status", "confidence",
            "selectors", "first_observed_at", "last_observed_at", "expires_at",
            "observations", "content_digest",
        },
        optional={"aggregate_payload"},
    )
    if not MEMORY_ID_RE.fullmatch(expect_string(record["memory_id"], f"{path}.memory_id")):
        fail("invalid memory ID", f"{path}.memory_id")
    kind = expect_enum(record["memory_kind"], f"{path}.memory_kind", MEMORY_KINDS)
    expect_stable_id(record["subject_key"], f"{path}.subject_key")
    status = expect_enum(record["status"], f"{path}.status", MEMORY_RECORD_STATUSES)
    expect_enum(record["confidence"], f"{path}.confidence", CONFIDENCE_VALUES)
    selectors = normalize_selectors(record["selectors"], f"{path}.selectors")
    if selectors != record["selectors"] or selectors["memory_kinds"] != [kind]:
        fail("record selectors must be canonical and contain exactly its kind", f"{path}.selectors")
    first = validate_timestamp(record["first_observed_at"], f"{path}.first_observed_at")
    last = validate_timestamp(record["last_observed_at"], f"{path}.last_observed_at")
    expires = validate_timestamp(record["expires_at"], f"{path}.expires_at")
    observations = expect_list(record["observations"], f"{path}.observations", nonempty=True)
    for index, item in enumerate(observations):
        validate_record_observation(
            item, kind, f"{path}.observations[{index}]", record_status="candidate"
        )
    if observations != sorted(observations, key=lambda item: item["observation_id"]):
        fail("memory observations must be sorted", f"{path}.observations")
    observation_ids = [item["observation_id"] for item in observations]
    run_ids = [item["run_id"] for item in observations]
    if len(observation_ids) != len(set(observation_ids)):
        fail("memory observation IDs must be unique", f"{path}.observations")
    if len(run_ids) != len(set(run_ids)):
        fail(
            "each finalized run may contribute only one memory observation",
            f"{path}.observations",
        )
    times = [item["observed_at"] for item in observations if item["observed_at"] is not None]
    if any(timestamp_value(value) > datetime.now(timezone.utc).timestamp() + 300 for value in times):
        fail("memory observation timestamp is materially in the future", f"{path}.observations")
    if first != (min(times, key=timestamp_value) if times else None) or last != (max(times, key=timestamp_value) if times else None):
        fail("record observation bounds mismatch", path)
    expected_expiry = datetime.fromisoformat(last.replace("Z", "+00:00")) + timedelta(
        days=DEFAULT_RETENTION_DAYS[kind]
    )
    latest_payload = max(
        observations,
        key=lambda item: (timestamp_value(item["observed_at"]), item["observation_id"]),
    )["payload"]
    aggregate = record.get("aggregate_payload", latest_payload)
    if "aggregate_payload" in record:
        validate_memory_payload(kind, aggregate, f"{path}.aggregate_payload", record_status=status)
    aggregate_approval = (
        aggregate.get("approval") if kind == "known-console-noise" else None
    )
    expected_aggregate = aggregate_memory_payload(
        kind, observations, aggregate_approval
    )
    if canonical_json(aggregate) != canonical_json(expected_aggregate):
        fail(
            "aggregate payload must be derived exactly from its observations",
            f"{path}.aggregate_payload",
        )
    if kind == "known-console-noise" and aggregate.get("approval"):
        approval_context = aggregate["approval"]["context"]
        if (
            approval_context["browser_profiles"]
            != selectors["browser_profiles"]
            or approval_context["personas"] != selectors["personas"]
        ):
            fail(
                "known-noise approval browser/persona context mismatch",
                f"{path}.selectors",
            )
        approval_end = datetime.fromisoformat(
            aggregate["approval"]["valid_until"].replace("Z", "+00:00")
        )
        expected_expiry = min(expected_expiry, approval_end)
    if timestamp_value(expires) != expected_expiry.timestamp():
        fail("record expiry does not equal the canonical retention boundary", f"{path}.expires_at")
    if status == "active" and kind == "flaky-path":
        runs = aggregate["run_ids"]
        mixed = sum(1 for value in aggregate["outcome_counts"].values() if value) >= 2
        if len(set(runs)) < 3 or not mixed:
            fail("active flaky-path memory requires mixed outcomes across three finalized runs", path)
    if status == "active" and kind == "known-console-noise":
        approval = aggregate["approval"]
        if expires and timestamp_value(expires) > timestamp_value(approval["valid_until"]):
            fail("known-noise record expiry exceeds approval validity", f"{path}.expires_at")
    verify_artifact_seal(record, path)
    reject_forbidden_memory_data(record, path)
    return record


def validate_tombstone(value: Any, path: str) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(
        item, path,
        required={"memory_id", "record_digest", "generation", "reason", "content_digest"},
    )
    if not MEMORY_ID_RE.fullmatch(expect_string(item["memory_id"], f"{path}.memory_id")):
        fail("invalid tombstone memory ID", f"{path}.memory_id")
    expect_digest(item["record_digest"], f"{path}.record_digest")
    expect_int(item["generation"], f"{path}.generation", minimum=1)
    expect_enum(item["reason"], f"{path}.reason", {"explicit-forget"})
    verify_artifact_seal(item, path)
    return item


def record_selectors(memory_kind: str, **values: Any) -> dict[str, list[str]]:
    selectors = empty_selectors()
    selectors["memory_kinds"] = [memory_kind]
    for key, value in values.items():
        if key in selectors:
            selectors[key] = sorted(set(value or []))
    return normalize_selectors(selectors)


def _binding_overlap(
    record_values: list[str], case_values: list[str], field: str,
) -> bool:
    if field == "route_patterns":
        return any(
            fnmatchcase(left, right) or fnmatchcase(right, left)
            for left in record_values for right in case_values
        )
    return bool(set(record_values) & set(case_values))


def _binding_case_selectors(
    case: Mapping[str, Any],
) -> dict[str, list[str]]:
    selectors = empty_selectors()
    direct = {
        "case_id": "case_ids", "scope_id": "scope_ids",
        "module_id": "module_ids", "workflow_id": "workflow_ids",
        "route_pattern": "route_patterns", "state_id": "state_ids",
        "action_id": "action_ids", "checkpoint_id": "checkpoint_ids",
    }
    for source, target in direct.items():
        if case.get(source) is not None:
            selectors[target].append(case[source])
    for field in (
        "route_patterns", "state_ids", "action_ids", "checkpoint_ids",
    ):
        selectors[field].extend(case.get(field, []))
    variants = case.get("variants", {})
    if variants.get("browser_profile") is not None:
        selectors["browser_profiles"].append(variants["browser_profile"])
    if variants.get("persona") is not None:
        selectors["personas"].append(variants["persona"])
    for checkpoint in case.get("checkpoints", []):
        selectors["checkpoint_ids"].append(checkpoint["checkpoint_id"])
        selectors["action_ids"].append(checkpoint["workflow_step_id"])
        if checkpoint.get("state_id") is not None:
            selectors["state_ids"].append(checkpoint["state_id"])
        if checkpoint.get("route_pattern") is not None:
            selectors["route_patterns"].append(checkpoint["route_pattern"])
    return normalize_selectors(selectors)


def _binding_score(
    record: dict[str, Any], selectors: dict[str, list[str]],
    as_of_timestamp: float,
) -> tuple[int, list[str]]:
    for field in ("browser_profiles", "personas"):
        if (
            selectors[field] and record["selectors"][field]
            and not _binding_overlap(record["selectors"][field], selectors[field], field)
        ):
            return 0, []
    matched = []
    score = CONFIDENCE_SCORE.get(record["confidence"], 0)
    for field, weight in SELECTOR_SCORE.items():
        if selectors[field] and _binding_overlap(
            record["selectors"][field], selectors[field], field
        ):
            matched.append(field)
            score += weight
    if not [field for field in matched if field != "memory_kinds"]:
        return 0, []
    distinct_runs = len({item["run_id"] for item in record["observations"]})
    score += min(250, max(0, distinct_runs - 1) * 50)
    age_days = max(
        0,
        (as_of_timestamp - timestamp_value(record["last_observed_at"])) / 86400,
    )
    score += 200 if age_days <= 30 else 100 if age_days <= 90 else 0
    return min(10_000, score), sorted(matched)


def _binding_payload(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("aggregate_payload") is not None:
        return record["aggregate_payload"]
    return max(
        record["observations"],
        key=lambda item: (
            timestamp_value(item["observed_at"]), item["observation_id"]
        ),
    )["payload"]


def _binding_variant_compatible(
    record: dict[str, Any], case: Mapping[str, Any],
) -> bool:
    payload = _binding_payload(record)
    needs_context = (
        record["memory_kind"] in {"flaky-path", "regression-edge"}
        or (
            record["memory_kind"] == "workflow"
            and "checkpoint_reachability" in payload
        )
    )
    if not needs_context:
        return True
    context = next(
        (
            item for item in payload.get("case_variants", [])
            if item["case_id"] == case["case_id"]
        ),
        None,
    )
    return context is not None and canonical_json(context["variants"]) == canonical_json(
        case["variants"]
    )


def _binding_console_safe(
    match: dict[str, Any], case: dict[str, Any],
    selectors: dict[str, list[str]],
) -> bool:
    record_selectors_value = match["record"]["selectors"]
    previously_exact = (
        match["audience"] == "specialist"
        and case["case_id"] in match["target_case_ids"]
    )
    exact_fields = {
        "case_ids", "route_patterns", "state_ids", "action_ids",
        "checkpoint_ids", "browser_profiles", "personas",
    }
    plan_exact = all(
        selectors[field]
        and record_selectors_value[field]
        and _binding_overlap(
            record_selectors_value[field], selectors[field], field
        )
        for field in exact_fields
    )
    if not (previously_exact or plan_exact):
        return False
    if record_selectors_value["case_ids"] != [case["case_id"]]:
        return False
    variants = case["variants"]
    if (
        variants["browser_profile"]
        not in record_selectors_value["browser_profiles"]
        or variants["persona"] not in record_selectors_value["personas"]
    ):
        return False
    if (
        len(record_selectors_value["checkpoint_ids"]) != 1
        or len(record_selectors_value["action_ids"]) != 1
    ):
        return False
    checkpoint_pairs = {
        (checkpoint["checkpoint_id"], checkpoint["workflow_step_id"])
        for checkpoint in case.get("checkpoints", [])
    }
    return (
        record_selectors_value["checkpoint_ids"][0],
        record_selectors_value["action_ids"][0],
    ) in checkpoint_pairs


def _binding_project_match(
    match: dict[str, Any], case: dict[str, Any], as_of_timestamp: float,
) -> dict[str, Any] | None:
    if (
        match["audience"] == "specialist"
        and case["case_id"] not in match["target_case_ids"]
    ):
        return None
    record = match["record"]
    selectors = _binding_case_selectors(case)
    if not _binding_variant_compatible(record, case):
        return None
    score, fields = _binding_score(record, selectors, as_of_timestamp)
    if score < SPECIALIST_MEMORY_SCORE_THRESHOLD:
        return None
    if record["memory_kind"] == "known-console-noise" and not _binding_console_safe(
        match, case, selectors
    ):
        return None
    return {
        **match, "score": score, "audience": "specialist",
        "matched_selectors": fields, "target_case_ids": [case["case_id"]],
    }


def project_memory_selection(
    plan: Mapping[str, Any], results: Mapping[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Deterministically re-rank recalled records for exact planned cases."""
    matches = list(results["matches"])
    ranking_as_of = max(
        (
            timestamp_value(match["record"]["last_observed_at"])
            for match in matches
        ),
        default=0,
    )
    selections = []
    elevated: set[str] = set()
    for case in sorted(plan["coverage"], key=lambda item: item["case_id"]):
        memories = []
        for match in matches:
            projected = _binding_project_match(match, case, ranking_as_of)
            if projected is not None:
                memories.append(projected)
                elevated.add(match["record"]["memory_id"])
        selections.append({"case_id": case["case_id"], "memories": memories})
    lead_only = [
        match for match in matches
        if match["audience"] == "lead-only"
        and match["record"]["memory_id"] not in elevated
    ]
    return selections, lead_only
