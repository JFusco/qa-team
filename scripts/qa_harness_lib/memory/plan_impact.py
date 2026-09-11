"""Deterministic plan-memory impact projection and validation."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ..core import (
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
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
    seal_artifact,
    verify_artifact_seal,
)
from .artifacts import validate_memory_artifact
from .configuration import validate_learning_session
from .constants import MEMORY_SCHEMA_VERSION, MEMORY_SELECTION_STATUSES
from .effects import derive_memory_effects, validate_memory_effect
from .security import validate_memory_namespace, validate_timestamp

__all__ = ["build_memory_plan_impact", "validate_memory_plan_impact"]


def _memory_ids(matches: Sequence[Mapping[str, Any]]) -> list[str]:
    return [expect_object(item, "match")["record"]["memory_id"] for item in matches]


def build_memory_plan_impact(
    session: Mapping[str, Any],
    plan: Mapping[str, Any],
    query: Mapping[str, Any],
    results: Mapping[str, Any],
    selection: Mapping[str, Any],
) -> dict[str, Any]:
    """Project one plan selection into a compact deterministic lineage artifact."""

    from ..planning.plan import validate_plan

    session_value = validate_learning_session(session)
    plan_value = validate_plan(dict(plan), "plan:$")
    query_value = validate_memory_artifact(
        dict(query),
        "memory-query",
        intake=plan_value["contract"]["intake"],
        namespace=session_value["namespace"],
    )
    results_value = validate_memory_artifact(
        dict(results), "memory-results", query=query_value
    )
    selection_value = validate_memory_artifact(
        dict(selection),
        "memory-selection",
        plan=plan_value,
        results=results_value,
    )
    if (
        session_value["effective_mode"] == "off"
        or session_value["run_id"] != plan_value["run_id"]
        or session_value["as_of"] != query_value["as_of"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "LEARNING_PLAN_AUTHORITY_MISMATCH",
            "plan memory artifacts do not match the enabled learning session",
            path="plan-impact:$",
        )
    case_bindings = [
        {
            "case_id": row["case_id"],
            "memory_ids": _memory_ids(row["memories"]),
        }
        for row in selection_value["selections"]
    ]
    effects = derive_memory_effects(plan_value, selection_value)
    effect_ids_by_case: dict[str, list[str]] = {}
    for effect in effects:
        effect_ids_by_case.setdefault(effect["case_id"], []).append(
            effect["effect_id"]
        )
    case_bindings = [
        {
            **row,
            "effect_ids": sorted(effect_ids_by_case.get(row["case_id"], [])),
        }
        for row in case_bindings
    ]
    lead_only_ids = _memory_ids(selection_value["lead_only_matches"])
    selected_ids = sorted(
        {
            memory_id
            for row in case_bindings
            for memory_id in row["memory_ids"]
        }
        | set(lead_only_ids)
    )
    impact = seal_artifact(
        {
            "schema_version": MEMORY_SCHEMA_VERSION,
            "kind": "memory-plan-impact",
            "run_id": session_value["run_id"],
            "evaluated_at": session_value["as_of"],
            "namespace": session_value["namespace"],
            "session_digest": session_value["content_digest"],
            "plan_digest": document_digest(plan_value),
            "query_digest": query_value["content_digest"],
            "results_digest": results_value["content_digest"],
            "selection_digest": selection_value["content_digest"],
            "catalog_digest": results_value["catalog_digest"],
            "catalog_generation": results_value["catalog_generation"],
            "status": selection_value["status"],
            "authority": "advisory-only",
            "satisfies_current_run_evidence": False,
            "case_bindings": case_bindings,
            "effects": effects,
            "lead_only_memory_ids": lead_only_ids,
            "selected_memory_ids": selected_ids,
            "counts": {
                "case_count": len(case_bindings),
                "cases_with_memory": sum(
                    bool(row["memory_ids"]) for row in case_bindings
                ),
                "specialist_binding_count": sum(
                    len(row["memory_ids"]) for row in case_bindings
                ),
                "effect_count": len(effects),
                "focused_retest_effect_count": sum(
                    item["planned_impact"] == "focused-retest"
                    for item in effects
                ),
                "lead_only_record_count": len(lead_only_ids),
                "unique_record_count": len(selected_ids),
            },
            "next_action": "build-agent-packets",
        }
    )
    return validate_memory_plan_impact(
        impact,
        session=session_value,
        plan=plan_value,
        query=query_value,
        results=results_value,
        selection=selection_value,
    )


def validate_memory_plan_impact(
    value: Any,
    *,
    session: Mapping[str, Any] | None = None,
    plan: Mapping[str, Any] | None = None,
    query: Mapping[str, Any] | None = None,
    results: Mapping[str, Any] | None = None,
    selection: Mapping[str, Any] | None = None,
    path: str = "plan-impact:$",
) -> dict[str, Any]:
    """Validate plan-memory lineage and optionally its exact source artifacts."""

    impact = expect_object(value, path)
    expect_keys(
        impact,
        path,
        required={
            "schema_version",
            "kind",
            "run_id",
            "evaluated_at",
            "namespace",
            "session_digest",
            "plan_digest",
            "query_digest",
            "results_digest",
            "selection_digest",
            "catalog_digest",
            "catalog_generation",
            "status",
            "authority",
            "satisfies_current_run_evidence",
            "case_bindings",
            "effects",
            "lead_only_memory_ids",
            "selected_memory_ids",
            "counts",
            "next_action",
            "content_digest",
        },
    )
    if (
        impact["schema_version"] != MEMORY_SCHEMA_VERSION
        or impact["kind"] != "memory-plan-impact"
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_KIND_INVALID",
            "plan impact must use the v3 memory-plan-impact contract",
            path=path,
        )
    expect_stable_id(impact["run_id"], f"{path}.run_id")
    validate_timestamp(impact["evaluated_at"], f"{path}.evaluated_at")
    validate_memory_namespace(impact["namespace"], f"{path}.namespace")
    for field in (
        "session_digest",
        "plan_digest",
        "query_digest",
        "results_digest",
        "selection_digest",
        "catalog_digest",
    ):
        expect_digest(impact[field], f"{path}.{field}")
    expect_int(
        impact["catalog_generation"], f"{path}.catalog_generation", minimum=0
    )
    status = expect_enum(
        impact["status"], f"{path}.status", MEMORY_SELECTION_STATUSES
    )
    if (
        impact["authority"] != "advisory-only"
        or expect_bool(
            impact["satisfies_current_run_evidence"],
            f"{path}.satisfies_current_run_evidence",
        )
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_AUTHORITY_INVALID",
            "plan impact must remain advisory-only",
            path=path,
        )
    bindings = expect_list(impact["case_bindings"], f"{path}.case_bindings")
    all_bound_ids: list[str] = []
    all_effect_ids: list[str] = []
    for index, raw_row in enumerate(bindings):
        row_path = f"{path}.case_bindings[{index}]"
        row = expect_object(raw_row, row_path)
        expect_keys(
            row, row_path, required={"case_id", "memory_ids", "effect_ids"}
        )
        expect_stable_id(row["case_id"], f"{row_path}.case_id")
        memory_ids = expect_id_list(row["memory_ids"], f"{row_path}.memory_ids")
        if len(memory_ids) != len(set(memory_ids)):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_PLAN_IMPACT_BINDING_INVALID",
                "case memory bindings must be unique",
                path=f"{row_path}.memory_ids",
            )
        all_bound_ids.extend(memory_ids)
        effect_ids = expect_id_list(
            row["effect_ids"], f"{row_path}.effect_ids"
        )
        if effect_ids != sorted(set(effect_ids)):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_PLAN_IMPACT_EFFECT_BINDING_INVALID",
                "case effect bindings must be unique and sorted",
                path=f"{row_path}.effect_ids",
            )
        all_effect_ids.extend(effect_ids)
    if bindings != sorted(bindings, key=lambda row: row["case_id"]) or len(
        {row["case_id"] for row in bindings}
    ) != len(bindings):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_ORDER_INVALID",
            "case bindings must be unique and sorted",
            path=f"{path}.case_bindings",
        )
    lead_ids = expect_id_list(
        impact["lead_only_memory_ids"], f"{path}.lead_only_memory_ids"
    )
    if len(lead_ids) != len(set(lead_ids)):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_LEAD_INVALID",
            "Lead-only memory IDs must be unique",
            path=f"{path}.lead_only_memory_ids",
        )
    effects = [
        validate_memory_effect(raw, f"{path}.effects[{index}]")
        for index, raw in enumerate(expect_list(impact["effects"], f"{path}.effects"))
    ]
    if effects != sorted(
        effects,
        key=lambda item: (
            item["assignment_id"], item["case_id"], item["memory_id"]
        ),
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_EFFECT_ORDER_INVALID",
            "memory effects must be sorted deterministically",
            path=f"{path}.effects",
        )
    if len({item["effect_id"] for item in effects}) != len(effects):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_EFFECT_DUPLICATE",
            "memory effects must be unique",
            path=f"{path}.effects",
        )
    if set(all_effect_ids) != {item["effect_id"] for item in effects}:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_EFFECT_BINDING_INVALID",
            "case bindings must reference every exact memory effect once",
            path=f"{path}.case_bindings",
        )
    effects_by_case = {
        case_id: {
            item["effect_id"] for item in effects if item["case_id"] == case_id
        }
        for case_id in {row["case_id"] for row in bindings}
    }
    for row in bindings:
        if set(row["effect_ids"]) != effects_by_case[row["case_id"]]:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_PLAN_IMPACT_EFFECT_BINDING_INVALID",
                "case effect IDs do not match their case",
                path=f"{path}.case_bindings",
            )
    selected_ids = expect_id_list(
        impact["selected_memory_ids"], f"{path}.selected_memory_ids"
    )
    if selected_ids != sorted(set(selected_ids)) or set(selected_ids) != (
        set(all_bound_ids) | set(lead_ids)
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_SELECTION_INVALID",
            "selected memory IDs must be the sorted binding union",
            path=f"{path}.selected_memory_ids",
        )
    counts = expect_object(impact["counts"], f"{path}.counts")
    count_fields = {
        "case_count",
        "cases_with_memory",
        "specialist_binding_count",
        "effect_count",
        "focused_retest_effect_count",
        "lead_only_record_count",
        "unique_record_count",
    }
    expect_keys(counts, f"{path}.counts", required=count_fields)
    expected_counts = {
        "case_count": len(bindings),
        "cases_with_memory": sum(bool(row["memory_ids"]) for row in bindings),
        "specialist_binding_count": len(all_bound_ids),
        "effect_count": len(effects),
        "focused_retest_effect_count": sum(
            item["planned_impact"] == "focused-retest" for item in effects
        ),
        "lead_only_record_count": len(lead_ids),
        "unique_record_count": len(selected_ids),
    }
    for field, expected in expected_counts.items():
        if expect_int(counts[field], f"{path}.counts.{field}", minimum=0) != expected:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_PLAN_IMPACT_COUNT_INVALID",
                "plan impact count does not match its bindings",
                path=f"{path}.counts.{field}",
                details={"expected": expected},
            )
    if status != ("matched" if selected_ids else "no-memory"):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_STATUS_INVALID",
            "plan impact status does not match selected memory",
            path=f"{path}.status",
        )
    if expect_string(impact["next_action"], f"{path}.next_action") != "build-agent-packets":
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PLAN_IMPACT_ACTION_INVALID",
            "plan impact next action must be build-agent-packets",
            path=f"{path}.next_action",
        )
    verify_artifact_seal(impact, path)
    _validate_plan_impact_sources(
        impact,
        session=session,
        plan=plan,
        query=query,
        results=results,
        selection=selection,
        path=path,
    )
    return impact


def _validate_plan_impact_sources(
    impact: dict[str, Any],
    *,
    session: Mapping[str, Any] | None,
    plan: Mapping[str, Any] | None,
    query: Mapping[str, Any] | None,
    results: Mapping[str, Any] | None,
    selection: Mapping[str, Any] | None,
    path: str,
) -> None:
    expected = {
        "session_digest": None if session is None else session.get("content_digest"),
        "plan_digest": None if plan is None else document_digest(dict(plan)),
        "query_digest": None if query is None else query.get("content_digest"),
        "results_digest": None if results is None else results.get("content_digest"),
        "selection_digest": (
            None if selection is None else selection.get("content_digest")
        ),
        "catalog_digest": None if results is None else results.get("catalog_digest"),
        "catalog_generation": (
            None if results is None else results.get("catalog_generation")
        ),
    }
    for field, expected_value in expected.items():
        if expected_value is not None and impact[field] != expected_value:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_PLAN_IMPACT_SOURCE_MISMATCH",
                "plan impact is not bound to its exact source artifacts",
                path=f"{path}.{field}",
                details={"expected": expected_value},
            )
    if plan is not None and selection is not None:
        expected_effects = derive_memory_effects(plan, selection)
        if canonical_json(impact["effects"]) != canonical_json(expected_effects):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_PLAN_IMPACT_EFFECT_MISMATCH",
                "plan effects do not match the exact plan and selection",
                path=f"{path}.effects",
            )
