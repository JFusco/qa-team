"""Deterministic query construction, bounded retrieval, and plan binding."""
from __future__ import annotations

from datetime import datetime, timezone
from fnmatch import fnmatchcase
from typing import Any, Mapping

from ..core import canonical_json, document_digest, expect_list, expect_object, expect_stable_id, fail, seal_artifact, verify_artifact_seal
from .artifacts import validate_memory_artifact
from .constants import (
    CONFIDENCE_SCORE,
    LEAD_MEMORY_SCORE_THRESHOLD,
    MEMORY_SCHEMA_VERSION,
    SELECTOR_SCORE,
    SPECIALIST_MEMORY_SCORE_THRESHOLD,
)
from .records import project_memory_selection
from .security import empty_selectors, normalize_limits, normalize_selectors, timestamp_value, validate_memory_namespace
from .store import MemoryStore


def _case_selector(raw: Mapping[str, Any]) -> dict[str, Any]:
    case_id = expect_stable_id(raw.get("case_id"), "selectors.case_selectors[].case_id")
    supplied = raw.get("selectors")
    if supplied is None:
        selectors = empty_selectors()
        selectors["case_ids"] = [case_id]
        mapping = {
            "scope_id": "scope_ids", "module_id": "module_ids", "workflow_id": "workflow_ids",
            "browser_profile": "browser_profiles", "persona": "personas",
        }
        for source, target in mapping.items():
            if raw.get(source) is not None:
                selectors[target] = [raw[source]]
        for field in ("finding_keys", "route_patterns", "terms"):
            selectors[field] = list(raw.get(field, []))
    else:
        selectors = dict(expect_object(supplied, "selectors.case_selectors[].selectors"))
        selectors["case_ids"] = [case_id]
    return {"case_id": case_id, "selectors": normalize_selectors(selectors)}


def build_memory_query(
    intake: Mapping[str, Any],
    namespace: Mapping[str, Any],
    selectors: Mapping[str, Any] | None,
    limits: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Bind a canonical query to one sealed intake and explicit namespace."""
    intake_value = dict(expect_object(intake, "intake:$"))
    if "content_digest" in intake_value:
        verify_artifact_seal(intake_value, "intake:$")
    run_id = expect_stable_id(intake_value.get("run_id"), "intake:$.run_id")
    raw = dict(selectors or {})
    case_values = raw.pop("case_selectors", raw.pop("cases", []))
    boundary = intake_value.get("discovery_boundary", {})
    if not raw.get("browser_profiles") and boundary.get("browser_profile_id"):
        raw["browser_profiles"] = [boundary["browser_profile_id"]]
    if not raw.get("personas") and boundary.get("persona_id"):
        raw["personas"] = [boundary["persona_id"]]
    global_selectors = normalize_selectors(raw)
    case_rows = [_case_selector(expect_object(item, f"selectors.case_selectors[{index}]")) for index, item in enumerate(expect_list(case_values, "selectors.case_selectors"))]
    for case_id in global_selectors["case_ids"]:
        if not any(row["case_id"] == case_id for row in case_rows):
            local = empty_selectors()
            local["case_ids"] = [case_id]
            case_rows.append({"case_id": case_id, "selectors": local})
    case_rows.sort(key=lambda row: row["case_id"])
    if len({row["case_id"] for row in case_rows}) != len(case_rows):
        fail("duplicate case selector", "selectors.case_selectors")
    descriptor = validate_memory_namespace(dict(namespace), "namespace:$")
    target_environment = boundary.get("target", {}).get("environment_class")
    if target_environment is None or descriptor["environment_class"] != target_environment:
        fail(
            "memory namespace environment_class does not match sealed intake target",
            "namespace:$.environment_class",
        )
    artifact = seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION,
        "kind": "memory-query",
        "run_id": run_id,
        "namespace": descriptor,
        "intake_digest": document_digest(intake_value),
        "selectors": global_selectors,
        "case_selectors": case_rows,
        "limits": normalize_limits(limits),
    })
    return validate_memory_artifact(artifact, "memory-query")


def _overlap(record_values: list[str], query_values: list[str], field: str) -> list[str]:
    if field == "route_patterns":
        return sorted({left for left in record_values for right in query_values if fnmatchcase(left, right) or fnmatchcase(right, left)})
    return sorted(set(record_values) & set(query_values))


def _score(
    record: dict[str, Any], selectors: dict[str, list[str]], as_of_timestamp: float,
) -> tuple[int, list[str]]:
    requested_kinds = selectors["memory_kinds"]
    if requested_kinds and record["memory_kind"] not in requested_kinds:
        return 0, []
    for compatibility_field in ("browser_profiles", "personas"):
        if selectors[compatibility_field] and record["selectors"][compatibility_field] and not _overlap(record["selectors"][compatibility_field], selectors[compatibility_field], compatibility_field):
            return 0, []
    matched: list[str] = []
    score = CONFIDENCE_SCORE.get(record["confidence"], 0)
    for field, weight in SELECTOR_SCORE.items():
        if selectors[field] and _overlap(record["selectors"][field], selectors[field], field):
            matched.append(field)
            score += weight
    terms = selectors["terms"]
    if terms:
        haystack = canonical_json(record).casefold()
        term_count = sum(1 for term in terms if term in haystack)
        if term_count:
            matched.append("terms")
            score += min(500, term_count * 100)
    semantic = [field for field in matched if field != "memory_kinds"]
    distinct_runs = len({item["run_id"] for item in record["observations"]})
    score += min(250, max(0, distinct_runs - 1) * 50)
    if record["last_observed_at"]:
        age_days = max(
            0, (as_of_timestamp - timestamp_value(record["last_observed_at"])) / 86400
        )
        score += 200 if age_days <= 30 else 100 if age_days <= 90 else 0
    return (min(10_000, score), sorted(matched)) if semantic else (0, [])


def _case_variant_compatible(
    record: dict[str, Any], case_id: str, selectors: dict[str, list[str]],
) -> bool:
    if record["memory_kind"] != "regression-edge":
        return True
    payload = record.get("aggregate_payload")
    if payload is None:
        latest = max(
            record["observations"],
            key=lambda item: (timestamp_value(item["observed_at"]), item["observation_id"]),
        )
        payload = latest["payload"]
    context = next(
        (item for item in payload["case_variants"] if item["case_id"] == case_id),
        None,
    )
    if context is None:
        return False
    variants = context["variants"]
    return (
        not selectors["browser_profiles"]
        or variants["browser_profile"] in selectors["browser_profiles"]
    ) and (
        not selectors["personas"] or variants["persona"] in selectors["personas"]
    )


def _candidate_match(
    record: dict[str, Any], query: dict[str, Any], as_of_timestamp: float,
) -> dict[str, Any] | None:
    scores: list[tuple[int, list[str], str | None, bool]] = []
    global_score, global_fields = _score(record, query["selectors"], as_of_timestamp)
    if global_score:
        scores.append((global_score, global_fields, None, False))
    for row in query["case_selectors"]:
        combined = {field: sorted(set(query["selectors"][field]) | set(row["selectors"][field])) for field in query["selectors"]}
        if not _case_variant_compatible(record, row["case_id"], combined):
            continue
        score, fields = _score(record, combined, as_of_timestamp)
        if score:
            console_fields = {
                "case_ids", "route_patterns", "state_ids", "action_ids",
                "checkpoint_ids", "browser_profiles", "personas",
            }
            exact_console = all(
                combined[field]
                and _overlap(record["selectors"][field], combined[field], field)
                for field in console_fields
            )
            scores.append((score, fields, row["case_id"], exact_console))
    if not scores:
        return None
    best = max(score for score, _, _, _ in scores)
    if best < LEAD_MEMORY_SCORE_THRESHOLD:
        return None
    targets = sorted({
        case_id for score, _, case_id, console_exact in scores
        if case_id is not None
        and score >= SPECIALIST_MEMORY_SCORE_THRESHOLD
        and (record["memory_kind"] != "known-console-noise" or console_exact)
    })
    fields = sorted({field for score, names, _, _ in scores if score == best for field in names})
    audience = "specialist" if best >= SPECIALIST_MEMORY_SCORE_THRESHOLD and targets else "lead-only"
    if audience == "lead-only" and best >= SPECIALIST_MEMORY_SCORE_THRESHOLD:
        best = SPECIALIST_MEMORY_SCORE_THRESHOLD - 1
    return {"rank": 0, "score": best, "audience": audience, "matched_selectors": fields, "target_case_ids": targets, "record": record}


def retrieve_memory(query: Mapping[str, Any], memory_dir: str) -> dict[str, Any]:
    """Retrieve active, unexpired records under count and byte caps."""
    query_value = validate_memory_artifact(dict(query), "memory-query")
    store = MemoryStore(memory_dir, query_value["namespace"])
    catalog = store.load()
    records, _backend = store.records_for_read(catalog)
    now = datetime.now(timezone.utc).timestamp()
    ranking_as_of = max(
        (timestamp_value(record["last_observed_at"]) for record in records),
        default=now,
    )
    matches = []
    for record in records:
        if record["status"] != "active" or (record["expires_at"] and timestamp_value(record["expires_at"]) <= now):
            continue
        if record["memory_kind"] == "known-console-noise":
            payload = record.get("aggregate_payload")
            if payload is None:
                payload = max(
                    record["observations"],
                    key=lambda item: (
                        timestamp_value(item["observed_at"]),
                        item["observation_id"],
                    ),
                )["payload"]
            approval = payload.get("approval")
            if approval is None or timestamp_value(approval["valid_from"]) > now:
                continue
        match = _candidate_match(record, query_value, ranking_as_of)
        if match is not None:
            matches.append(match)
    matches.sort(
        key=lambda item: (
            -item["score"],
            -timestamp_value(item["record"]["last_observed_at"]),
            item["record"]["memory_id"],
        )
    )
    selected: list[dict[str, Any]] = []
    per_kind: dict[str, int] = {}
    for match in matches:
        kind = match["record"]["memory_kind"]
        if len(selected) >= query_value["limits"]["total"] or per_kind.get(kind, 0) >= query_value["limits"]["per_kind"]:
            continue
        trial = {**match, "rank": len(selected) + 1}
        trial_artifact = seal_artifact({
            "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-results", "run_id": query_value["run_id"],
            "namespace": query_value["namespace"], "query_digest": query_value["content_digest"],
            "catalog_digest": catalog["content_digest"],
            "intake_digest": query_value["intake_digest"],
            "status": "matched", "matches": selected + [trial],
        })
        if len(canonical_json(trial_artifact).encode("utf-8")) > query_value["limits"]["max_bytes"]:
            continue
        selected.append(trial)
        per_kind[kind] = per_kind.get(kind, 0) + 1
    result = seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-results",
        "run_id": query_value["run_id"], "namespace": query_value["namespace"],
        "query_digest": query_value["content_digest"], "catalog_digest": catalog["content_digest"],
        "intake_digest": query_value["intake_digest"],
        "status": "matched" if selected else "no-memory", "matches": selected,
    })
    return validate_memory_artifact(result, "memory-results", query=query_value)


def bind_memory(plan: Mapping[str, Any], results: Mapping[str, Any]) -> dict[str, Any]:
    """Re-rank recalled records against exact planned cases and bind safely."""
    plan_value = dict(expect_object(plan, "plan:$"))
    if "content_digest" in plan_value:
        verify_artifact_seal(plan_value, "plan:$")
    results_value = validate_memory_artifact(dict(results), "memory-results")
    run_id = expect_stable_id(plan_value.get("run_id"), "plan:$.run_id")
    if results_value["run_id"] != run_id:
        fail("memory results run_id does not match plan", "results:$.run_id")
    expect_list(plan_value.get("coverage"), "plan:$.coverage")
    selections, lead = project_memory_selection(plan_value, results_value)
    artifact = seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-selection",
        "run_id": run_id, "namespace": results_value["namespace"],
        "plan_digest": document_digest(plan_value), "results_digest": results_value["content_digest"],
        "query_digest": results_value["query_digest"], "catalog_digest": results_value["catalog_digest"],
        "intake_digest": results_value["intake_digest"],
        "status": "matched" if any(row["memories"] for row in selections) or lead else "no-memory",
        "authority": "advisory-only", "satisfies_current_run_evidence": False,
        "selections": selections, "lead_only_matches": lead,
    })
    return validate_memory_artifact(artifact, "memory-selection", plan=plan_value, results=results_value)
