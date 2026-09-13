"""Case-specific delivery projection for validated cross-run memory records."""
from __future__ import annotations

from fnmatch import fnmatchcase
from typing import Any, Mapping

from ..core import canonical_json
from .constants import (
    CONFIDENCE_SCORE,
    CONTEXT_SELECTOR_FIELDS,
    EXACT_SELECTOR_FIELDS,
    SELECTOR_SCORE,
)
from .records import memory_record_source_run_ids
from .security import empty_selectors, normalize_selectors, timestamp_value

__all__ = ["project_memory_selection"]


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
    distinct_runs = len(memory_record_source_run_ids(record))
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
    semantic = set(fields) - {"memory_kinds"}
    qualification = (
        "exact"
        if semantic & EXACT_SELECTOR_FIELDS
        else "corroborated"
        if len(semantic & CONTEXT_SELECTOR_FIELDS) >= 2
        else None
    )
    if qualification is None:
        return None
    if record["memory_kind"] == "known-console-noise" and not _binding_console_safe(
        match, case, selectors
    ):
        return None
    return {
        **match, "score": score, "audience": "specialist",
        "qualification": qualification,
        "matched_selectors": fields, "target_case_ids": [case["case_id"]],
    }


def project_memory_selection(
    plan: Mapping[str, Any], results: Mapping[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Deterministically re-rank recalled records for exact planned cases."""
    matches = list(results["matches"])
    ranking_as_of = timestamp_value(results["evaluated_at"])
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
