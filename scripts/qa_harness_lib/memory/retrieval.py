"""Deterministic query construction, bounded retrieval, and plan binding."""
from __future__ import annotations

from fnmatch import fnmatchcase
from typing import Any, Mapping

from ..core import canonical_json, document_digest, expect_list, expect_object, expect_stable_id, fail, seal_artifact, verify_artifact_seal
from .artifacts import validate_memory_artifact
from .constants import (
    CONFIDENCE_SCORE,
    CONTEXT_SELECTOR_FIELDS,
    DEFAULT_MAPPER_FALLBACK_LIMIT,
    EXACT_SELECTOR_FIELDS,
    MAPPER_FALLBACK_FIELDS,
    MEMORY_SCHEMA_VERSION,
    SELECTOR_SCORE,
)
from .record_binding import project_memory_selection
from .records import project_memory_record_for_delivery
from .security import (
    empty_selectors,
    normalize_limits,
    normalize_selectors,
    timestamp_value,
    validate_memory_namespace,
    validate_timestamp,
)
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
    *,
    phase: str = "mapper",
    as_of: str | None = None,
    plan_digest: str | None = None,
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
    if phase not in {"mapper", "plan"}:
        fail("memory query phase must be mapper or plan", "phase")
    if as_of is None:
        fail("memory query requires an explicit as_of timestamp", "as_of")
    instant = as_of
    validate_timestamp(instant, "as_of")
    if phase == "plan" and plan_digest is None:
        fail("plan-phase memory query requires a plan digest", "plan_digest")
    if phase == "mapper" and plan_digest is not None:
        fail("mapper-phase memory query cannot carry a plan digest", "plan_digest")
    artifact = seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION,
        "kind": "memory-query",
        "run_id": run_id,
        "namespace": descriptor,
        "phase": phase,
        "as_of": instant,
        "plan_digest": plan_digest,
        "intake_digest": document_digest(intake_value),
        "selectors": global_selectors,
        "case_selectors": case_rows,
        "limits": normalize_limits(limits),
    })
    return validate_memory_artifact(artifact, "memory-query")


def build_plan_memory_query(
    plan: Mapping[str, Any],
    namespace: Mapping[str, Any],
    limits: Mapping[str, Any] | None = None,
    *,
    as_of: str | None = None,
) -> dict[str, Any]:
    """Build the fresh, complete-catalog query used for specialist packets."""
    plan_value = dict(expect_object(plan, "plan:$"))
    if "content_digest" in plan_value:
        verify_artifact_seal(plan_value, "plan:$")
    intake = expect_object(plan_value.get("contract", {}).get("intake"), "plan:$.contract.intake")
    case_rows: list[dict[str, Any]] = []
    for index, raw_case in enumerate(expect_list(plan_value.get("coverage"), "plan:$.coverage")):
        case = expect_object(raw_case, f"plan:$.coverage[{index}]")
        selectors = empty_selectors()
        selectors["case_ids"] = [expect_stable_id(case.get("case_id"), f"plan:$.coverage[{index}].case_id")]
        for source, target in (
            ("scope_id", "scope_ids"),
            ("module_id", "module_ids"),
            ("workflow_id", "workflow_ids"),
        ):
            if case.get(source):
                selectors[target] = [case[source]]
        variants = expect_object(case.get("variants", {}), f"plan:$.coverage[{index}].variants")
        if variants.get("browser_profile"):
            selectors["browser_profiles"] = [variants["browser_profile"]]
        if variants.get("persona"):
            selectors["personas"] = [variants["persona"]]
        selectors["checkpoint_ids"] = sorted({
            checkpoint["checkpoint_id"]
            for checkpoint in expect_list(case.get("checkpoints", []), f"plan:$.coverage[{index}].checkpoints")
        })
        selectors["action_ids"] = sorted({
            checkpoint["workflow_step_id"]
            for checkpoint in case.get("checkpoints", [])
        })
        selectors["state_ids"] = sorted(set(case.get("state_ids", [])))
        selectors["route_patterns"] = sorted(set(case.get("route_patterns", [])))
        selectors["finding_keys"] = sorted(set(case.get("finding_keys", [])))
        case_rows.append({"case_id": case["case_id"], "selectors": selectors})
    return build_memory_query(
        intake,
        namespace,
        {"case_selectors": case_rows},
        limits,
        phase="plan",
        as_of=as_of,
        plan_digest=document_digest(plan_value),
    )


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


def _qualification(
    matched_fields: list[str], *, phase: str, memory_kind: str
) -> str | None:
    """Apply deterministic relevance rules; scores only order qualified rows."""
    semantic = set(matched_fields) - {"memory_kinds"}
    if semantic & EXACT_SELECTOR_FIELDS:
        return "exact"
    if len(semantic & CONTEXT_SELECTOR_FIELDS) >= 2:
        return "corroborated"
    if (
        phase == "mapper"
        and memory_kind == "workflow"
        and semantic
        and semantic <= MAPPER_FALLBACK_FIELDS
    ):
        return "mapper-fallback"
    return None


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
) -> tuple[dict[str, Any] | None, str]:
    scores: list[tuple[int, list[str], str | None, bool, str]] = []
    global_score, global_fields = _score(record, query["selectors"], as_of_timestamp)
    global_qualification = _qualification(
        global_fields,
        phase=query["phase"],
        memory_kind=record["memory_kind"],
    )
    if global_score and global_qualification:
        scores.append((global_score, global_fields, None, False, global_qualification))
    for row in query["case_selectors"]:
        combined = {field: sorted(set(query["selectors"][field]) | set(row["selectors"][field])) for field in query["selectors"]}
        if not _case_variant_compatible(record, row["case_id"], combined):
            continue
        score, fields = _score(record, combined, as_of_timestamp)
        qualification = _qualification(
            fields,
            phase=query["phase"],
            memory_kind=record["memory_kind"],
        )
        if score and qualification:
            console_fields = {
                "case_ids", "route_patterns", "state_ids", "action_ids",
                "checkpoint_ids", "browser_profiles", "personas",
            }
            exact_console = all(
                combined[field]
                and _overlap(record["selectors"][field], combined[field], field)
                for field in console_fields
            )
            scores.append((score, fields, row["case_id"], exact_console, qualification))
    if not scores:
        any_score, _ = _score(record, query["selectors"], as_of_timestamp)
        for row in query["case_selectors"]:
            combined = {
                field: sorted(
                    set(query["selectors"][field]) | set(row["selectors"][field])
                )
                for field in query["selectors"]
            }
            score, _ = _score(record, combined, as_of_timestamp)
            any_score = max(any_score, score)
        return None, "weak-relevance" if any_score else "incompatible"
    best = max(score for score, _, _, _, _ in scores)
    targets = sorted({
        case_id for score, _, case_id, console_exact, qualification in scores
        if case_id is not None
        and qualification in {"exact", "corroborated"}
        and (record["memory_kind"] != "known-console-noise" or console_exact)
    })
    fields = sorted({
        field for score, names, _, _, _ in scores if score == best for field in names
    })
    qualifications = {
        qualification for score, _, _, _, qualification in scores if score == best
    }
    qualification = (
        "exact"
        if "exact" in qualifications
        else "corroborated"
        if "corroborated" in qualifications
        else "mapper-fallback"
    )
    audience = "specialist" if targets else "lead-only"
    return ({
        "rank": 0,
        "score": best,
        "audience": audience,
        "qualification": qualification,
        "matched_selectors": fields,
        "target_case_ids": targets,
        "record": record,
    }, "matched")


def _results_status(matches: list[dict[str, Any]], diagnostics: dict[str, Any]) -> str:
    omissions = (
        diagnostics["omitted_by_count_cap"]
        + diagnostics["omitted_by_byte_cap"]
    )
    if matches or (diagnostics["eligible_matches"] and omissions):
        return (
            "matched-with-omissions"
            if omissions
            else "matched"
        )
    if diagnostics["catalog_records_considered"] == 0:
        return "empty-catalog"
    active_considered = (
        diagnostics["catalog_records_considered"]
        - diagnostics["excluded_inactive"]
    )
    if active_considered > 0 and diagnostics["excluded_expired"] == active_considered:
        return "expired"
    if diagnostics["excluded_weak_relevance"]:
        return "weak-relevance"
    return "incompatible"


def retrieve_memory(query: Mapping[str, Any], memory_dir: str) -> dict[str, Any]:
    """Retrieve active, unexpired records under count and byte caps."""
    query_value = validate_memory_artifact(dict(query), "memory-query")
    store = MemoryStore(memory_dir, query_value["namespace"])
    catalog = store.load()
    records = catalog["records"]
    evaluated_at = query_value["as_of"]
    now = timestamp_value(evaluated_at)
    ranking_as_of = now
    diagnostics = {
        "catalog_records_considered": len(records),
        "excluded_inactive": 0,
        "excluded_expired": 0,
        "excluded_incompatible": 0,
        "excluded_weak_relevance": 0,
        "eligible_matches": 0,
        "omitted_by_count_cap": 0,
        "omitted_by_byte_cap": 0,
        "backend": "json",
    }
    matches = []
    for record in records:
        if record["status"] != "active":
            diagnostics["excluded_inactive"] += 1
            continue
        if record["expires_at"] and timestamp_value(record["expires_at"]) <= now:
            diagnostics["excluded_expired"] += 1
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
            if (
                approval is None
                or timestamp_value(approval["valid_from"]) > now
                or timestamp_value(approval["valid_until"]) <= now
            ):
                diagnostics["excluded_incompatible"] += 1
                continue
        match, reason = _candidate_match(record, query_value, ranking_as_of)
        if match is not None:
            matches.append(match)
        elif reason == "weak-relevance":
            diagnostics["excluded_weak_relevance"] += 1
        else:
            diagnostics["excluded_incompatible"] += 1
    diagnostics["eligible_matches"] = len(matches)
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
            diagnostics["omitted_by_count_cap"] += 1
            continue
        if (
            query_value["phase"] == "mapper"
            and match["qualification"] == "mapper-fallback"
            and sum(
                row["qualification"] == "mapper-fallback" for row in selected
            ) >= DEFAULT_MAPPER_FALLBACK_LIMIT
        ):
            diagnostics["omitted_by_count_cap"] += 1
            continue
        trial = {**match, "rank": len(selected) + 1}
        selected.append(trial)
        per_kind[kind] = per_kind.get(kind, 0) + 1
    def build_result(matches: list[dict[str, Any]] = selected) -> dict[str, Any]:
        return seal_artifact({
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-results",
            "run_id": query_value["run_id"],
            "namespace": query_value["namespace"],
            "phase": query_value["phase"],
            "evaluated_at": evaluated_at,
            "plan_digest": query_value["plan_digest"],
            "query_digest": query_value["content_digest"],
            "catalog_digest": catalog["content_digest"],
            "catalog_generation": catalog["generation"],
            "intake_digest": query_value["intake_digest"],
            "status": _results_status(matches, diagnostics),
            "diagnostics": diagnostics,
            "matches": matches,
        })

    result = build_result()
    while selected and len(canonical_json(result).encode("utf-8")) > query_value["limits"]["max_bytes"]:
        projectable = [
            item for item in selected
            if len(item["record"]["observations"]) > 1
            and item["record"].get("delivery_projection") is None
        ]
        if projectable:
            largest = max(
                projectable,
                key=lambda item: (
                    len(canonical_json(item["record"]).encode("utf-8")),
                    item["record"]["memory_id"],
                ),
            )
            largest["record"] = project_memory_record_for_delivery(
                largest["record"]
            )
        else:
            oversized = [
                item
                for item in selected
                if len(canonical_json(build_result([item])).encode("utf-8"))
                > query_value["limits"]["max_bytes"]
            ]
            if oversized:
                largest = max(
                    oversized,
                    key=lambda item: (
                        len(canonical_json(item["record"]).encode("utf-8")),
                        item["rank"],
                        item["record"]["memory_id"],
                    ),
                )
                selected.remove(largest)
            else:
                selected.pop()
            diagnostics["omitted_by_byte_cap"] += 1
        for index, item in enumerate(selected):
            item["rank"] = index + 1
        result = build_result()
    if len(canonical_json(result).encode("utf-8")) > query_value["limits"]["max_bytes"]:
        fail("memory result metadata exceeds query byte cap", "$.limits.max_bytes")
    return validate_memory_artifact(result, "memory-results", query=query_value)


def bind_memory(plan: Mapping[str, Any], results: Mapping[str, Any]) -> dict[str, Any]:
    """Re-rank recalled records against exact planned cases and bind safely."""
    plan_value = dict(expect_object(plan, "plan:$"))
    if "content_digest" in plan_value:
        verify_artifact_seal(plan_value, "plan:$")
    results_value = validate_memory_artifact(dict(results), "memory-results")
    if results_value["phase"] != "plan" or results_value["plan_digest"] != document_digest(plan_value):
        fail("memory binding requires fresh results from this exact plan", "results:$")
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
        "evaluated_at": results_value["evaluated_at"],
        "status": "matched" if any(row["memories"] for row in selections) or lead else "no-memory",
        "authority": "advisory-only", "satisfies_current_run_evidence": False,
        "selections": selections, "lead_only_matches": lead,
    })
    return validate_memory_artifact(artifact, "memory-selection", plan=plan_value, results=results_value)
