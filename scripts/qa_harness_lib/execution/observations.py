"""Run-wide, privacy-safe network anomaly capture and Lead reconciliation.

The observation log starts before a coverage plan necessarily exists, so it uses
its own stable schema and binds only to the run.  Lead triage is a separate,
content-bound artifact.  This keeps raw occurrences immutable while making an
untriaged anomaly impossible to overlook at finalization.
"""
from __future__ import annotations

import re
from typing import Any, Iterable

from ..core import (
    RFC3339_RE,
    canonical_json,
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
    fail,
    has_secret,
    seal_artifact,
    verify_artifact_seal,
)

OBSERVATION_SCHEMA_VERSION = "browser-qa-runtime-observation/v1"
OBSERVATION_TRIAGE_SCHEMA_VERSION = "browser-qa-observation-triage/v1"

OBSERVATION_PHASES = {
    "intake",
    "preflight",
    "discovery",
    "planning",
    "execution",
    "observation-reconciliation",
    "focused-reproduction",
    "triage",
    "initial-cleanup",
    "action-review",
    "ticketing",
    "remediation",
    "retest",
    "final-cleanup",
    "finalization",
}

NETWORK_RESULT_CLASSES = {
    "http-error",
    "blocked",
    "cors",
    "timeout",
    "connection-error",
    "redirect-loop",
    "retry-storm",
    "unexpected-response",
}

NETWORK_RESOURCE_TYPES = {
    "document",
    "fetch",
    "xhr",
    "script",
    "stylesheet",
    "image",
    "font",
    "media",
    "websocket",
    "eventsource",
    "other",
}

OBSERVATION_DISPOSITIONS = {
    "validated-defect",
    "expected-not-defect",
    "environment",
    "provider",
    "test-data",
    "external-service",
    "needs-product-decision",
    "needs-focused-reproduction",
    "sensitive-hold",
    "duplicate-symptom",
    "consequence",
}

_NAMED_CANDIDATE_DISPOSITIONS = {
    "validated-defect",
    "needs-product-decision",
    "needs-focused-reproduction",
    "sensitive-hold",
    "duplicate-symptom",
    "consequence",
}

__all__ = [
    "NETWORK_RESOURCE_TYPES",
    "NETWORK_RESULT_CLASSES",
    "OBSERVATION_DISPOSITIONS",
    "OBSERVATION_PHASES",
    "OBSERVATION_SCHEMA_VERSION",
    "OBSERVATION_TRIAGE_SCHEMA_VERSION",
    "append_network_observation",
    "build_observation_log",
    "network_symptom_fingerprint",
    "observation_decision_id",
    "reconcile_observations",
    "validate_network_occurrence",
    "validate_observation_log",
    "validate_observation_triage",
]


def _validate_route(value: Any, path: str) -> str:
    route = expect_string(value, path)
    if not route.startswith("/") or "://" in route or "?" in route or "#" in route:
        fail(
            "network route must be a sanitized origin-free path without query or fragment",
            path,
        )
    if route != "/" and route.endswith("/"):
        fail("network route must not have a trailing slash", path)
    if "//" in route:
        fail("network route must be canonical", path)
    return route


def network_symptom_fingerprint(value: dict[str, Any]) -> str:
    """Return the correlation-safe fingerprint shared by repeated occurrences."""

    return digest(
        "netobs",
        {
            "route": value["route"],
            "method": value["method"],
            "resource_type": value["resource_type"],
            "result_class": value["result_class"],
            "status_code": value["status_code"],
            "ui_impact": value["ui_impact"],
        },
    )


def observation_decision_id(value: dict[str, Any]) -> str:
    return digest(
        "obsdisp",
        {
            "occurrence_id": value["occurrence_id"],
            "disposition": value["disposition"],
            "finding_key": value["finding_key"],
            "related_occurrence_id": value["related_occurrence_id"],
            "finding_binding": value.get("finding_binding"),
        },
    )


def _validate_finding_binding(
    value: Any, occurrence: dict[str, Any], path: str
) -> dict[str, Any]:
    """Bind a defect disposition to the exact occurrence and later ledger proof."""

    binding = expect_object(value, path)
    expect_keys(
        binding,
        path,
        required={
            "occurrence_digest",
            "symptom_fingerprint",
            "finding_identity_digest",
            "finding_reproduction_digest",
            "correspondence_rationale",
        },
    )
    if expect_digest(binding["occurrence_digest"], f"{path}.occurrence_digest") != document_digest(
        occurrence
    ):
        fail(
            "validated defect binding does not match the recorded network occurrence",
            f"{path}.occurrence_digest",
        )
    if binding["symptom_fingerprint"] != occurrence["symptom_fingerprint"]:
        fail(
            "validated defect binding does not match the occurrence fingerprint",
            f"{path}.symptom_fingerprint",
        )
    expect_digest(binding["finding_identity_digest"], f"{path}.finding_identity_digest")
    expect_digest(
        binding["finding_reproduction_digest"],
        f"{path}.finding_reproduction_digest",
    )
    expect_string(binding["correspondence_rationale"], f"{path}.correspondence_rationale")
    return binding


def validate_network_occurrence(value: Any, path: str = "$") -> dict[str, Any]:
    occurrence = expect_object(value, path)
    expect_keys(
        occurrence,
        path,
        required={
            "occurrence_id",
            "phase",
            "actor_id",
            "browser_resource_id",
            "action",
            "state",
            "route",
            "method",
            "resource_type",
            "result_class",
            "status_code",
            "redirects",
            "retries",
            "duration_ms",
            "correlation_id",
            "user_visible",
            "unexpected",
            "recovered",
            "ui_impact",
            "evidence_ids",
            "symptom_fingerprint",
            "observed_at",
            "redaction_status",
        },
    )
    expect_stable_id(occurrence["occurrence_id"], f"{path}.occurrence_id")
    expect_enum(occurrence["phase"], f"{path}.phase", OBSERVATION_PHASES)
    expect_stable_id(occurrence["actor_id"], f"{path}.actor_id")
    expect_stable_id(
        occurrence["browser_resource_id"], f"{path}.browser_resource_id"
    )
    expect_string(occurrence["action"], f"{path}.action")
    expect_string(occurrence["state"], f"{path}.state")
    _validate_route(occurrence["route"], f"{path}.route")
    method = expect_string(occurrence["method"], f"{path}.method")
    if not re.fullmatch(r"[A-Z][A-Z-]{0,31}", method):
        fail("network method must be an uppercase token", f"{path}.method")
    expect_enum(
        occurrence["resource_type"],
        f"{path}.resource_type",
        NETWORK_RESOURCE_TYPES,
    )
    result_class = expect_enum(
        occurrence["result_class"],
        f"{path}.result_class",
        NETWORK_RESULT_CLASSES,
    )
    status_code = occurrence["status_code"]
    if status_code is not None:
        status_code = expect_int(status_code, f"{path}.status_code", minimum=100)
        if status_code > 599:
            fail("HTTP status_code must not exceed 599", f"{path}.status_code")
    if result_class == "http-error" and (
        status_code is None or status_code < 400
    ):
        fail("http-error observations require a 4xx or 5xx status", f"{path}.status_code")
    expect_int(occurrence["redirects"], f"{path}.redirects", minimum=0)
    expect_int(occurrence["retries"], f"{path}.retries", minimum=0)
    expect_int(occurrence["duration_ms"], f"{path}.duration_ms", minimum=0)
    correlation_id = occurrence["correlation_id"]
    if correlation_id is not None:
        expect_stable_id(correlation_id, f"{path}.correlation_id")
    expect_bool(occurrence["user_visible"], f"{path}.user_visible")
    expect_bool(occurrence["unexpected"], f"{path}.unexpected")
    expect_bool(occurrence["recovered"], f"{path}.recovered")
    expect_string(occurrence["ui_impact"], f"{path}.ui_impact")
    expect_id_list(occurrence["evidence_ids"], f"{path}.evidence_ids", nonempty=True)
    if occurrence["symptom_fingerprint"] != network_symptom_fingerprint(occurrence):
        fail(
            "symptom_fingerprint is not derived from the sanitized network symptom",
            f"{path}.symptom_fingerprint",
        )
    observed_at = expect_string(occurrence["observed_at"], f"{path}.observed_at")
    if not RFC3339_RE.fullmatch(observed_at):
        fail("observed_at must be an RFC 3339 timestamp", f"{path}.observed_at")
    expect_enum(
        occurrence["redaction_status"],
        f"{path}.redaction_status",
        {"reviewed-safe", "blocked"},
    )
    if has_secret(occurrence):
        fail(
            "network occurrence contains secret-like data; retain only sanitized metadata",
            path,
        )
    return occurrence


def build_observation_log(
    run_id: str, occurrences: Iterable[dict[str, Any]] = ()
) -> dict[str, Any]:
    expect_stable_id(run_id, "$.run_id")
    validated = [
        validate_network_occurrence(item, f"$.occurrences[{index}]")
        for index, item in enumerate(occurrences)
    ]
    seen: set[str] = set()
    for index, occurrence in enumerate(validated):
        occurrence_id = occurrence["occurrence_id"]
        if occurrence_id in seen:
            fail("duplicate network occurrence_id", f"$.occurrences[{index}].occurrence_id")
        seen.add(occurrence_id)
    ordered = sorted(validated, key=lambda item: (item["observed_at"], item["occurrence_id"]))
    return seal_artifact(
        {
            "schema_version": OBSERVATION_SCHEMA_VERSION,
            "kind": "runtime-observations",
            "run_id": run_id,
            "occurrences": ordered,
        }
    )


def validate_observation_log(
    value: Any, run_id: str | None = None, path: str = "$"
) -> dict[str, Any]:
    log = expect_object(value, path)
    expect_keys(
        log,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "occurrences",
            "content_digest",
        },
    )
    if log["schema_version"] != OBSERVATION_SCHEMA_VERSION:
        fail(
            f"schema_version must be {OBSERVATION_SCHEMA_VERSION}",
            f"{path}.schema_version",
        )
    if log["kind"] != "runtime-observations":
        fail("kind must be runtime-observations", f"{path}.kind")
    observed_run_id = expect_stable_id(log["run_id"], f"{path}.run_id")
    if run_id is not None and observed_run_id != run_id:
        fail("observation run_id does not match", f"{path}.run_id")
    occurrences = expect_list(log["occurrences"], f"{path}.occurrences")
    expected = build_observation_log(observed_run_id, occurrences)
    verify_artifact_seal(log, path)
    if canonical_json(log) != canonical_json(expected):
        fail("observation log is not in canonical occurrence order", path)
    return log


def append_network_observation(
    log: dict[str, Any], occurrence: dict[str, Any]
) -> dict[str, Any]:
    current = validate_observation_log(log)
    validate_network_occurrence(occurrence, "occurrence:$")
    for accepted in current["occurrences"]:
        if accepted["occurrence_id"] == occurrence["occurrence_id"]:
            if canonical_json(accepted) != canonical_json(occurrence):
                fail("accepted occurrence cannot be replaced by different evidence", "occurrence:$.occurrence_id")
            return current
    return build_observation_log(
        current["run_id"], [*current["occurrences"], occurrence]
    )


def _validate_observation_decision(
    value: Any,
    occurrence: dict[str, Any],
    occurrence_ids: set[str],
    path: str,
) -> dict[str, Any]:
    decision = expect_object(value, path)
    expect_keys(
        decision,
        path,
        required={
            "decision_id",
            "occurrence_id",
            "disposition",
            "candidate_title",
            "finding_key",
            "related_occurrence_id",
            "rationale",
            "next_action",
            "evidence_ids",
            "lead_reviewed",
        },
        optional={"finding_binding"},
    )
    expect_stable_id(decision["decision_id"], f"{path}.decision_id")
    if decision["occurrence_id"] != occurrence["occurrence_id"]:
        fail("decision occurrence_id does not match its occurrence", f"{path}.occurrence_id")
    disposition = expect_enum(
        decision["disposition"], f"{path}.disposition", OBSERVATION_DISPOSITIONS
    )
    if decision["decision_id"] != observation_decision_id(decision):
        fail("decision_id is not derived from the terminal disposition", f"{path}.decision_id")
    candidate_title = decision["candidate_title"]
    if candidate_title is not None:
        expect_string(candidate_title, f"{path}.candidate_title")
    if disposition in _NAMED_CANDIDATE_DISPOSITIONS and candidate_title is None:
        fail("candidate disposition requires a visible candidate_title", f"{path}.candidate_title")
    finding_key = decision["finding_key"]
    if finding_key is not None:
        finding_key = expect_string(finding_key, f"{path}.finding_key")
        if not re.fullmatch(r"qaf-v1-[0-9a-f]{24}", finding_key):
            fail("invalid finding_key", f"{path}.finding_key")
    if disposition == "validated-defect" and finding_key is None:
        fail("validated-defect requires a canonical finding_key", f"{path}.finding_key")
    if disposition != "validated-defect" and finding_key is not None:
        fail("only validated-defect may bind a finding_key", f"{path}.finding_key")
    related = decision["related_occurrence_id"]
    if related is not None:
        related = expect_stable_id(related, f"{path}.related_occurrence_id")
        if related == occurrence["occurrence_id"] or related not in occurrence_ids:
            fail("related_occurrence_id must name another recorded occurrence", f"{path}.related_occurrence_id")
    if disposition in {"duplicate-symptom", "consequence"} and related is None:
        fail(f"{disposition} requires related_occurrence_id", f"{path}.related_occurrence_id")
    if disposition not in {"duplicate-symptom", "consequence"} and related is not None:
        fail("related_occurrence_id is allowed only for duplicate or consequence dispositions", f"{path}.related_occurrence_id")
    expect_string(decision["rationale"], f"{path}.rationale")
    expect_string(decision["next_action"], f"{path}.next_action")
    decision_evidence = expect_id_list(
        decision["evidence_ids"], f"{path}.evidence_ids", nonempty=True
    )
    finding_binding = decision.get("finding_binding")
    if disposition == "validated-defect":
        if finding_binding is None:
            fail(
                "validated-defect requires an occurrence and finding binding",
                f"{path}.finding_binding",
            )
        _validate_finding_binding(finding_binding, occurrence, f"{path}.finding_binding")
        if set(decision_evidence) != set(occurrence["evidence_ids"]):
            fail(
                "validated-defect evidence must exactly bind the recorded occurrence evidence",
                f"{path}.evidence_ids",
            )
    elif finding_binding is not None:
        fail(
            "finding_binding is allowed only for validated-defect",
            f"{path}.finding_binding",
        )
    if expect_bool(decision["lead_reviewed"], f"{path}.lead_reviewed") is not True:
        fail("terminal observation disposition requires Lead review", f"{path}.lead_reviewed")
    if (
        occurrence["status_code"] == 404
        and occurrence["user_visible"]
        and occurrence["unexpected"]
    ):
        if candidate_title is None:
            fail(
                "a user-visible unexpected 404 must retain a candidate title",
                f"{path}.candidate_title",
            )
    if has_secret(decision):
        fail("observation disposition contains secret-like data", path)
    return decision


def reconcile_observations(
    observation_log: dict[str, Any], decisions: Iterable[dict[str, Any]]
) -> dict[str, Any]:
    observations = validate_observation_log(observation_log)
    raw_decisions = list(decisions)
    occurrence_map = {
        item["occurrence_id"]: item for item in observations["occurrences"]
    }
    supplied: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_decisions):
        item = expect_object(raw, f"$.decisions[{index}]")
        occurrence_id = expect_stable_id(
            item.get("occurrence_id"), f"$.decisions[{index}].occurrence_id"
        )
        if occurrence_id not in occurrence_map:
            fail("decision references an unknown occurrence", f"$.decisions[{index}].occurrence_id")
        if occurrence_id in supplied:
            fail("duplicate observation decision", f"$.decisions[{index}].occurrence_id")
        supplied[occurrence_id] = _validate_observation_decision(
            item,
            occurrence_map[occurrence_id],
            set(occurrence_map),
            f"$.decisions[{index}]",
        )
    missing = sorted(set(occurrence_map) - set(supplied))
    if missing:
        fail(
            "every network anomaly requires one terminal disposition",
            "$.decisions",
            details=missing,
        )
    ordered = [supplied[occurrence_id] for occurrence_id in sorted(supplied)]
    counts = {
        disposition: sum(
            1 for item in ordered if item["disposition"] == disposition
        )
        for disposition in sorted(OBSERVATION_DISPOSITIONS)
    }
    return seal_artifact(
        {
            "schema_version": OBSERVATION_TRIAGE_SCHEMA_VERSION,
            "kind": "observation-triage",
            "run_id": observations["run_id"],
            "observations_digest": document_digest(observations),
            "decisions": ordered,
            "counts": counts,
        }
    )


def validate_observation_triage(
    value: Any,
    observation_log: dict[str, Any],
    path: str = "$",
) -> dict[str, Any]:
    observations = validate_observation_log(observation_log, path="observations:$")
    triage = expect_object(value, path)
    expect_keys(
        triage,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "observations_digest",
            "decisions",
            "counts",
            "content_digest",
        },
    )
    if triage["schema_version"] != OBSERVATION_TRIAGE_SCHEMA_VERSION:
        fail(
            f"schema_version must be {OBSERVATION_TRIAGE_SCHEMA_VERSION}",
            f"{path}.schema_version",
        )
    if triage["kind"] != "observation-triage":
        fail("kind must be observation-triage", f"{path}.kind")
    if triage["run_id"] != observations["run_id"]:
        fail("observation triage run_id does not match", f"{path}.run_id")
    if triage["observations_digest"] != document_digest(observations):
        fail(
            "observation triage is bound to a different observation log",
            f"{path}.observations_digest",
        )
    expected = reconcile_observations(observations, triage["decisions"])
    verify_artifact_seal(triage, path)
    if canonical_json(triage) != canonical_json(expected):
        fail(
            "observation triage is not the canonical reconciliation of the observation log",
            path,
        )
    return triage
