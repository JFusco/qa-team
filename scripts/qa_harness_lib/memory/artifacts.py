"""Strict run-sidecar and catalog artifact validation."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    canonical_text,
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
    fail,
    verify_artifact_seal,
)
from .constants import (
    ARTIFACT_KINDS,
    CONTEXT_SELECTOR_FIELDS,
    EXACT_SELECTOR_FIELDS,
    MAPPER_FALLBACK_FIELDS,
    MEMORY_AUDIENCES,
    MEMORY_PROMOTION_STATUSES,
    MEMORY_RESULT_STATUSES,
    MEMORY_SELECTION_STATUSES,
    MEMORY_SCHEMA_VERSION,
    OBSERVATION_SCHEMA_VERSION,
    PROMOTION_POLICIES,
    SELECTOR_FIELDS,
)
from .promotion_policy import (
    PROMOTION_BASES,
    PROMOTION_BASES_BY_MEMORY_KIND,
    promotion_basis_requires_review,
    workflow_promotion_basis,
    workflow_source_descriptors,
)
from .records import (
    console_signature,
    validate_memory_record,
    validate_tombstone,
)
from .record_binding import project_memory_selection
from .security import (
    CANDIDATE_ID_RE,
    CONSOLE_SIGNATURE_RE,
    MEMORY_ID_RE,
    OBSERVATION_ID_RE,
    expect_excerpt,
    normalize_limits,
    normalize_selectors,
    reject_forbidden_memory_data,
    timestamp_value,
    validate_memory_namespace,
    validate_route_pattern,
    validate_timestamp,
)


_VALIDATED_ARTIFACT_KEYS: set[tuple[str, str, str]] = set()
_VALIDATED_ARTIFACT_CACHE_LIMIT = 256


def _validation_cache_key(
    kind: str,
    artifact: Mapping[str, Any],
    context: Mapping[str, Any],
) -> tuple[str, str, str]:
    """Bind a process-local validation result to sealed bytes and exact context."""

    context_value = {
        key: value
        for key, value in sorted(context.items())
        if value is not None
    }
    return (
        kind,
        expect_digest(artifact.get("content_digest"), "$.content_digest"),
        document_digest(context_value),
    )


def _remember_validated_artifact(key: tuple[str, str, str]) -> None:
    if len(_VALIDATED_ARTIFACT_KEYS) >= _VALIDATED_ARTIFACT_CACHE_LIMIT:
        _VALIDATED_ARTIFACT_KEYS.clear()
    _VALIDATED_ARTIFACT_KEYS.add(key)


def validate_memory_catalog(value: Any, path: str = "$", *, namespace: Mapping[str, Any] | None = None) -> dict[str, Any]:
    catalog = expect_object(value, path)
    expect_keys(catalog, path, required={"schema_version", "kind", "namespace", "generation", "records", "tombstones", "content_digest"})
    if catalog["schema_version"] != MEMORY_SCHEMA_VERSION or catalog["kind"] != "memory-catalog":
        fail("invalid memory catalog version or kind", path)
    descriptor = validate_memory_namespace(catalog["namespace"], f"{path}.namespace")
    if namespace is not None and canonical_json(descriptor) != canonical_json(validate_memory_namespace(dict(namespace), "namespace:$")):
        fail("memory catalog namespace descriptor mismatch", f"{path}.namespace")
    generation = expect_int(catalog["generation"], f"{path}.generation", minimum=0)
    records = expect_list(catalog["records"], f"{path}.records")
    for index, item in enumerate(records):
        validate_memory_record(item, f"{path}.records[{index}]")
    if records != sorted(records, key=lambda item: (item["memory_kind"], item["memory_id"])) or len({item["memory_id"] for item in records}) != len(records):
        fail("catalog records must be unique and sorted", f"{path}.records")
    tombstones = expect_list(catalog["tombstones"], f"{path}.tombstones")
    for index, item in enumerate(tombstones):
        validate_tombstone(item, f"{path}.tombstones[{index}]")
        if item["generation"] > generation:
            fail("tombstone generation exceeds catalog generation", f"{path}.tombstones[{index}].generation")
    if tombstones != sorted(tombstones, key=lambda item: item["memory_id"]) or len({item["memory_id"] for item in tombstones}) != len(tombstones):
        fail("catalog tombstones must be unique and sorted", f"{path}.tombstones")
    if {item["memory_id"] for item in records} & {item["memory_id"] for item in tombstones}:
        fail("records and tombstones must be disjoint", path)
    verify_artifact_seal(catalog, path)
    reject_forbidden_memory_data(catalog, path)
    return catalog


def validate_case_selector(value: Any, path: str) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(item, path, required={"case_id", "selectors"})
    expect_stable_id(item["case_id"], f"{path}.case_id")
    selectors = normalize_selectors(item["selectors"], f"{path}.selectors")
    if selectors != item["selectors"] or selectors["case_ids"] != [item["case_id"]]:
        fail("case selector must be canonical and target exactly its case", f"{path}.selectors")
    return item


def _validate_query(artifact: dict[str, Any], path: str) -> dict[str, Any]:
    expect_keys(
        artifact,
        path,
        required={
            "schema_version", "kind", "run_id", "namespace", "phase",
            "as_of", "plan_digest", "intake_digest", "selectors",
            "case_selectors", "limits", "content_digest",
        },
    )
    expect_stable_id(artifact["run_id"], f"{path}.run_id")
    validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    phase = expect_enum(artifact["phase"], f"{path}.phase", {"mapper", "plan"})
    validate_timestamp(artifact["as_of"], f"{path}.as_of")
    if phase == "plan":
        expect_digest(artifact["plan_digest"], f"{path}.plan_digest")
    elif artifact["plan_digest"] is not None:
        fail("mapper query cannot carry plan_digest", f"{path}.plan_digest")
    expect_digest(artifact["intake_digest"], f"{path}.intake_digest")
    if normalize_selectors(artifact["selectors"], f"{path}.selectors") != artifact["selectors"]:
        fail("query selectors must be canonical", f"{path}.selectors")
    rows = expect_list(artifact["case_selectors"], f"{path}.case_selectors")
    for index, item in enumerate(rows):
        validate_case_selector(item, f"{path}.case_selectors[{index}]")
    if rows != sorted(rows, key=lambda item: item["case_id"]) or len({item["case_id"] for item in rows}) != len(rows):
        fail("case selectors must be unique and sorted", f"{path}.case_selectors")
    if normalize_limits(artifact["limits"], f"{path}.limits") != artifact["limits"]:
        fail("query limits must be canonical", f"{path}.limits")
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    return artifact


def validate_match(value: Any, path: str) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(item, path, required={"rank", "score", "audience", "qualification", "matched_selectors", "target_case_ids", "record"})
    expect_int(item["rank"], f"{path}.rank", minimum=1)
    score = expect_int(item["score"], f"{path}.score", minimum=0)
    if score > 10_000:
        fail("memory score exceeds the canonical maximum", f"{path}.score")
    audience = expect_enum(item["audience"], f"{path}.audience", MEMORY_AUDIENCES)
    qualification = expect_enum(
        item["qualification"],
        f"{path}.qualification",
        {"exact", "corroborated", "mapper-fallback"},
    )
    matched = expect_list(item["matched_selectors"], f"{path}.matched_selectors", nonempty=True)
    if (
        matched != sorted(set(matched))
        or any(field not in SELECTOR_FIELDS for field in matched)
    ):
        fail("matched selectors must be unique and sorted", f"{path}.matched_selectors")
    targets = expect_id_list(item["target_case_ids"], f"{path}.target_case_ids")
    if targets != sorted(set(targets)):
        fail("target case IDs must be unique and sorted", f"{path}.target_case_ids")
    if audience == "specialist" and not targets:
        fail("specialist memory requires at least one target case", f"{path}.target_case_ids")
    if audience == "lead-only" and targets:
        fail("Lead-only memory cannot target specialist cases", f"{path}.target_case_ids")
    semantic = set(matched) - {"memory_kinds"}
    if qualification == "exact" and not semantic & EXACT_SELECTOR_FIELDS:
        fail("exact qualification requires an exact selector match", f"{path}.qualification")
    if qualification == "corroborated" and len(semantic & CONTEXT_SELECTOR_FIELDS) < 2:
        fail("corroborated qualification requires two context selectors", f"{path}.qualification")
    if qualification == "mapper-fallback" and (
        audience != "lead-only" or not semantic or not semantic <= MAPPER_FALLBACK_FIELDS
    ):
        fail("mapper fallback is Lead-only browser/persona context", f"{path}.qualification")
    if audience == "specialist" and qualification == "mapper-fallback":
        fail("mapper fallback cannot reach specialists", f"{path}.qualification")
    record = validate_memory_record(item["record"], f"{path}.record")
    if qualification == "mapper-fallback" and record["memory_kind"] != "workflow":
        fail("mapper fallback is limited to workflow memory", f"{path}.record.memory_kind")
    if record["status"] != "active":
        fail("retrieved memory records must be active", f"{path}.record.status")
    return item


def _validate_results(artifact: dict[str, Any], path: str) -> dict[str, Any]:
    expect_keys(
        artifact, path,
        required={
            "schema_version", "kind", "run_id", "namespace", "phase",
            "evaluated_at", "plan_digest", "query_digest", "catalog_digest",
            "catalog_generation", "intake_digest", "status", "diagnostics",
            "matches", "content_digest",
        },
    )
    expect_stable_id(artifact["run_id"], f"{path}.run_id")
    validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    phase = expect_enum(artifact["phase"], f"{path}.phase", {"mapper", "plan"})
    validate_timestamp(artifact["evaluated_at"], f"{path}.evaluated_at")
    if phase == "plan":
        expect_digest(artifact["plan_digest"], f"{path}.plan_digest")
    elif artifact["plan_digest"] is not None:
        fail("mapper results cannot carry plan_digest", f"{path}.plan_digest")
    expect_digest(artifact["query_digest"], f"{path}.query_digest")
    expect_digest(artifact["catalog_digest"], f"{path}.catalog_digest")
    expect_int(artifact["catalog_generation"], f"{path}.catalog_generation", minimum=0)
    expect_digest(artifact["intake_digest"], f"{path}.intake_digest")
    status = expect_enum(artifact["status"], f"{path}.status", MEMORY_RESULT_STATUSES)
    diagnostics = expect_object(artifact["diagnostics"], f"{path}.diagnostics")
    diagnostic_counts = {
        "catalog_records_considered",
        "excluded_inactive",
        "excluded_expired",
        "excluded_incompatible",
        "excluded_weak_relevance",
        "eligible_matches",
        "omitted_by_count_cap",
        "omitted_by_byte_cap",
    }
    expect_keys(diagnostics, f"{path}.diagnostics", required=diagnostic_counts | {"backend"})
    for field in diagnostic_counts:
        expect_int(diagnostics[field], f"{path}.diagnostics.{field}", minimum=0)
    expect_enum(diagnostics["backend"], f"{path}.diagnostics.backend", {"json", "sqlite", "json-fallback"})
    matches = expect_list(artifact["matches"], f"{path}.matches")
    for index, item in enumerate(matches):
        validate_match(item, f"{path}.matches[{index}]")
        if item["rank"] != index + 1:
            fail("match ranks must be contiguous", f"{path}.matches[{index}].rank")
    if len({item["record"]["memory_id"] for item in matches}) != len(matches):
        fail("duplicate result memory ID", f"{path}.matches")
    expected_order = sorted(
        matches,
        key=lambda item: (
            -item["score"],
            -timestamp_value(item["record"]["last_observed_at"]),
            item["record"]["memory_id"],
        ),
    )
    if matches != expected_order:
        fail("memory results do not follow deterministic ranking", f"{path}.matches")
    omitted = diagnostics["omitted_by_count_cap"] + diagnostics["omitted_by_byte_cap"]
    if matches and status not in ({"matched-with-omissions"} if omitted else {"matched"}):
        fail("result status does not reflect omissions", f"{path}.status")
    if not matches and omitted and status != "matched-with-omissions":
        fail("fully omitted results must report their eligible match", f"{path}.status")
    if not matches and not omitted and status in {"matched", "matched-with-omissions"}:
        fail("empty results cannot report a match", f"{path}.status")
    if diagnostics["eligible_matches"] != len(matches) + omitted:
        fail("eligible/selected/omitted result counts are inconsistent", f"{path}.diagnostics")
    considered_outcomes = (
        diagnostics["excluded_inactive"]
        + diagnostics["excluded_expired"]
        + diagnostics["excluded_incompatible"]
        + diagnostics["excluded_weak_relevance"]
        + diagnostics["eligible_matches"]
    )
    if considered_outcomes != diagnostics["catalog_records_considered"]:
        fail("retrieval diagnostics must account for every catalog record", f"{path}.diagnostics")
    if status == "empty-catalog" and diagnostics["catalog_records_considered"] != 0:
        fail("empty-catalog status requires an empty catalog", f"{path}.status")
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    return artifact


def _validate_selection(artifact: dict[str, Any], path: str, plan: dict[str, Any] | None) -> dict[str, Any]:
    expect_keys(
        artifact, path,
        required={
            "schema_version", "kind", "run_id", "namespace", "plan_digest",
            "results_digest", "query_digest", "catalog_digest", "intake_digest", "status",
            "evaluated_at",
            "authority", "satisfies_current_run_evidence", "selections",
            "lead_only_matches", "content_digest",
        },
    )
    expect_stable_id(artifact["run_id"], f"{path}.run_id")
    validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    for field in ("plan_digest", "results_digest", "query_digest", "catalog_digest", "intake_digest"):
        expect_digest(artifact[field], f"{path}.{field}")
    validate_timestamp(artifact["evaluated_at"], f"{path}.evaluated_at")
    status = expect_enum(artifact["status"], f"{path}.status", MEMORY_SELECTION_STATUSES)
    if artifact["authority"] != "advisory-only" or expect_bool(artifact["satisfies_current_run_evidence"], f"{path}.satisfies_current_run_evidence"):
        fail("memory selection must be advisory and cannot satisfy current evidence", path)
    selections = expect_list(artifact["selections"], f"{path}.selections")
    specialist = 0
    for index, row in enumerate(selections):
        row_path = f"{path}.selections[{index}]"
        row = expect_object(row, row_path)
        expect_keys(row, row_path, required={"case_id", "memories"})
        case_id = expect_stable_id(row["case_id"], f"{row_path}.case_id")
        memories = expect_list(row["memories"], f"{row_path}.memories")
        for offset, match in enumerate(memories):
            validate_match(match, f"{row_path}.memories[{offset}]")
            if match["audience"] != "specialist" or case_id not in match["target_case_ids"]:
                fail("case selection contains non-specialist or non-targeted memory", f"{row_path}.memories[{offset}]")
            specialist += 1
        if memories != sorted(memories, key=lambda item: item["rank"]):
            fail("case memories must preserve result rank order", f"{row_path}.memories")
        if len({item["record"]["memory_id"] for item in memories}) != len(memories):
            fail("case memory IDs must be unique", f"{row_path}.memories")
    if selections != sorted(selections, key=lambda row: row["case_id"]) or len({row["case_id"] for row in selections}) != len(selections):
        fail("selection rows must be unique and sorted", f"{path}.selections")
    lead = expect_list(artifact["lead_only_matches"], f"{path}.lead_only_matches")
    for index, match in enumerate(lead):
        validate_match(match, f"{path}.lead_only_matches[{index}]")
        if match["audience"] != "lead-only":
            fail("lead_only_matches requires Lead-only audience", f"{path}.lead_only_matches[{index}]")
    if lead != sorted(lead, key=lambda item: item["rank"]):
        fail("Lead-only memory must preserve result rank order", f"{path}.lead_only_matches")
    lead_ids = [item["record"]["memory_id"] for item in lead]
    if len(set(lead_ids)) != len(lead_ids):
        fail("Lead-only memory IDs must be unique", f"{path}.lead_only_matches")
    specialist_ids = {
        match["record"]["memory_id"]
        for row in selections
        for match in row["memories"]
    }
    if specialist_ids & set(lead_ids):
        fail("memory cannot be both specialist and Lead-only", path)
    if status != ("matched" if specialist or lead else "no-memory"):
        fail("selection status mismatch", f"{path}.status")
    if plan is not None:
        if artifact["run_id"] != plan.get("run_id") or artifact["plan_digest"] != document_digest(plan):
            fail("selection is bound to a different plan", path)
        planned = {case["case_id"] for case in plan.get("coverage", [])}
        if {row["case_id"] for row in selections} != planned:
            fail("selection must contain exactly one row per planned case", f"{path}.selections")
        intake = plan.get("contract", {}).get("intake")
        if intake is None or artifact["intake_digest"] != document_digest(intake):
            fail("selection intake digest does not match plan", f"{path}.intake_digest")
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    return artifact


def validate_memory_candidate(
    value: Any,
    path: str = "$.candidate",
    *,
    plan: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(item, path, required={"candidate_id", "memory_id", "memory_kind", "reason", "promotion_eligible", "promotion_policy", "promotion_basis", "review_required", "record", "content_digest"})
    if not CANDIDATE_ID_RE.fullmatch(expect_string(item["candidate_id"], f"{path}.candidate_id")):
        fail("invalid candidate ID", f"{path}.candidate_id")
    record = validate_memory_record(item["record"], f"{path}.record")
    if item["memory_id"] != record["memory_id"] or item["memory_kind"] != record["memory_kind"]:
        fail("candidate identity does not match record", path)
    expect_excerpt(item["reason"], f"{path}.reason")
    eligible = expect_bool(item["promotion_eligible"], f"{path}.promotion_eligible")
    expect_enum(item["promotion_policy"], f"{path}.promotion_policy", PROMOTION_POLICIES)
    promotion_basis = expect_enum(
        item["promotion_basis"], f"{path}.promotion_basis", PROMOTION_BASES
    )
    if promotion_basis not in PROMOTION_BASES_BY_MEMORY_KIND[item["memory_kind"]]:
        fail(
            "candidate promotion basis does not match its memory kind",
            f"{path}.promotion_basis",
        )
    review_required = expect_bool(item["review_required"], f"{path}.review_required")
    expected_review = promotion_basis_requires_review(promotion_basis)
    if review_required != expected_review:
        fail(
            "candidate review gate does not match its deterministic promotion basis",
            f"{path}.review_required",
            details={"promotion_basis": promotion_basis, "expected": expected_review},
        )
    if promotion_basis == "source-backed-workflow":
        payloads = [observation["payload"] for observation in record["observations"]]
        if (
            not eligible
            or record["status"] != "active"
            or any("checkpoint_reachability" in payload for payload in payloads)
            or any(
                not workflow_source_descriptors(payload["workflow"])
                or any(
                    kind not in {"requirement", "user-instruction"} or not reference
                    for kind, reference in workflow_source_descriptors(
                        payload["workflow"]
                    )
                )
                for payload in payloads
            )
        ):
            fail(
                "source-backed workflow basis requires an active, source-only workflow",
                f"{path}.promotion_basis",
            )
    elif promotion_basis == "browser-observed-workflow":
        if record["status"] != "candidate" or not all(
            payload.get("checkpoint_reachability")
            for payload in (
                observation["payload"] for observation in record["observations"]
            )
        ):
            fail(
                "browser-observed workflow basis requires typed checkpoint reachability",
                f"{path}.promotion_basis",
            )
    elif promotion_basis == "unverified-workflow" and (
        record["status"] != "candidate"
        or any(
            "checkpoint_reachability" in observation["payload"]
            for observation in record["observations"]
        )
    ):
        fail(
            "unverified workflow basis requires a non-observational candidate record",
            f"{path}.promotion_basis",
        )
    if plan is not None and item["memory_kind"] == "workflow" and (
        promotion_basis != "contradicted-delivery"
    ):
        plan_workflows = {
            workflow["workflow_id"]: workflow for workflow in plan.get("workflows", [])
        }
        for observation_index, observation in enumerate(record["observations"]):
            payload = observation["payload"]
            workflow = payload["workflow"]
            expected_workflow = plan_workflows.get(workflow["workflow_id"])
            if (
                expected_workflow is None
                or canonical_json(workflow) != canonical_json(expected_workflow)
            ):
                fail(
                    "workflow candidate does not match the exact source plan workflow",
                    f"{path}.record.observations[{observation_index}].payload.workflow",
                )
            expected_basis = workflow_promotion_basis(
                plan,
                workflow,
                browser_observed="checkpoint_reachability" in payload,
            )
            if promotion_basis != expected_basis:
                fail(
                    "workflow candidate promotion basis does not match sealed intake provenance",
                    f"{path}.promotion_basis",
                    details={"expected": expected_basis, "received": promotion_basis},
                )
            if observation["authority_digests"].get("plan") != document_digest(plan):
                fail(
                    "workflow candidate observation is not bound to the source plan",
                    f"{path}.record.observations[{observation_index}].authority_digests.plan",
                )
    verify_artifact_seal(item, path)
    reject_forbidden_memory_data(item, path)
    return item


def _validate_candidates(artifact: dict[str, Any], path: str, plan: dict[str, Any] | None) -> dict[str, Any]:
    expect_keys(artifact, path, required={"schema_version", "kind", "run_id", "namespace", "evaluated_at", "plan_digest", "source_digest", "authority_digests", "candidates", "content_digest"})
    expect_stable_id(artifact["run_id"], f"{path}.run_id")
    validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    validate_timestamp(artifact["evaluated_at"], f"{path}.evaluated_at")
    expect_digest(artifact["plan_digest"], f"{path}.plan_digest")
    sources = expect_object(artifact["authority_digests"], f"{path}.authority_digests")
    expect_keys(sources, f"{path}.authority_digests", required={"plan"}, optional={"ledger", "handoffs", "triage", "report", "console_observations"})
    for key, value in sources.items():
        expect_digest(value, f"{path}.authority_digests.{key}")
    if sources["plan"] != artifact["plan_digest"] or expect_digest(artifact["source_digest"], f"{path}.source_digest") != document_digest(sources):
        fail("candidate authority digests mismatch", path)
    candidates = expect_list(artifact["candidates"], f"{path}.candidates")
    for index, item in enumerate(candidates):
        validate_memory_candidate(
            item, f"{path}.candidates[{index}]", plan=plan
        )
    if candidates != sorted(candidates, key=lambda item: item["candidate_id"]) or len({item["candidate_id"] for item in candidates}) != len(candidates):
        fail("candidates must be unique and sorted", f"{path}.candidates")
    if plan is not None and (artifact["run_id"] != plan.get("run_id") or artifact["plan_digest"] != document_digest(plan)):
        fail("candidates are bound to a different plan", path)
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    return artifact


def _validate_outcome(value: Any, status: str, path: str) -> dict[str, Any]:
    item = expect_object(value, path)
    expect_keys(item, path, required={"candidate_id", "memory_id", "reason", "record_digest"})
    if not CANDIDATE_ID_RE.fullmatch(expect_string(item["candidate_id"], f"{path}.candidate_id")):
        fail("invalid candidate ID", f"{path}.candidate_id")
    if not MEMORY_ID_RE.fullmatch(expect_string(item["memory_id"], f"{path}.memory_id")):
        fail("invalid memory ID", f"{path}.memory_id")
    expect_excerpt(item["reason"], f"{path}.reason")
    if item["record_digest"] is not None:
        expect_digest(item["record_digest"], f"{path}.record_digest")
    return item


def _validate_promotion(artifact: dict[str, Any], path: str) -> dict[str, Any]:
    expect_keys(
        artifact, path,
        required={
            "schema_version", "kind", "run_id", "namespace", "candidates_digest",
            "evaluated_at",
            "catalog_before_digest", "catalog_after_digest", "generation_before",
            "generation_after", "status", "activated", "updated-active",
            "aggregated-pending", "quarantined", "held", "noop",
            "content_digest",
        },
    )
    expect_stable_id(artifact["run_id"], f"{path}.run_id")
    validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    validate_timestamp(artifact["evaluated_at"], f"{path}.evaluated_at")
    for field in ("candidates_digest", "catalog_before_digest", "catalog_after_digest"):
        expect_digest(artifact[field], f"{path}.{field}")
    before = expect_int(artifact["generation_before"], f"{path}.generation_before", minimum=0)
    after = expect_int(artifact["generation_after"], f"{path}.generation_after", minimum=0)
    status = expect_enum(artifact["status"], f"{path}.status", MEMORY_PROMOTION_STATUSES)
    all_ids: list[str] = []
    outcome_names = (
        "activated", "updated-active", "aggregated-pending", "quarantined",
        "held", "noop",
    )
    for name in outcome_names:
        rows = expect_list(artifact[name], f"{path}.{name}")
        for index, item in enumerate(rows):
            _validate_outcome(item, name, f"{path}.{name}[{index}]")
            all_ids.append(item["candidate_id"])
        if rows != sorted(rows, key=lambda item: item["candidate_id"]):
            fail("promotion outcome arrays must be sorted", f"{path}.{name}")
    if len(set(all_ids)) != len(all_ids):
        fail("candidate appears in multiple promotion outcomes", path)
    expected = next(
        (name for name in (
            "quarantined", "activated", "updated-active", "aggregated-pending",
            "held", "noop",
        ) if artifact[name]),
        "noop",
    )
    changed = any(artifact[name] for name in outcome_names[:4])
    if status != expected or after != before + (1 if changed else 0):
        fail("promotion status/generation mismatch", path)
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    return artifact


def validate_memory_artifact(value: Any, kind: str, **context: Any) -> dict[str, Any]:
    """Validate exactly one canonical public memory artifact kind."""
    if kind not in ARTIFACT_KINDS:
        fail("unsupported memory artifact kind", "$.kind", details=sorted(ARTIFACT_KINDS))
    if kind == "console-observations":
        return validate_console_observations(value, plan=context.get("plan"))
    artifact = expect_object(value, "$")
    if artifact.get("schema_version") != MEMORY_SCHEMA_VERSION or artifact.get("kind") != kind:
        fail("memory artifact version/kind mismatch", "$")
    # Re-derive the seal on every call. Cached entries only skip repeated deep
    # structure and prohibited-data checks for identical sealed bytes validated
    # under the exact same context during this process.
    verify_artifact_seal(artifact, "$")
    cache_key = _validation_cache_key(kind, artifact, context)
    if cache_key in _VALIDATED_ARTIFACT_KEYS:
        return artifact
    validators = {
        "memory-catalog": lambda: validate_memory_catalog(artifact, namespace=context.get("namespace")),
        "memory-query": lambda: _validate_query(artifact, "$"),
        "memory-results": lambda: _validate_results(artifact, "$"),
        "memory-selection": lambda: _validate_selection(artifact, "$", context.get("plan")),
        "memory-candidates": lambda: _validate_candidates(artifact, "$", context.get("plan")),
        "memory-promotion": lambda: _validate_promotion(artifact, "$"),
    }
    validated = validators[kind]()
    if kind == "memory-query":
        intake = context.get("intake")
        namespace = context.get("namespace")
        if intake is not None and (validated["run_id"] != intake.get("run_id") or validated["intake_digest"] != document_digest(intake)):
            fail("memory query is bound to a different intake", "$")
        if namespace is not None and canonical_json(validated["namespace"]) != canonical_json(validate_memory_namespace(dict(namespace), "namespace:$")):
            fail("memory query namespace mismatch", "$.namespace")
    elif kind == "memory-results" and context.get("query") is not None:
        query = context["query"]
        if (
            validated["run_id"] != query["run_id"]
            or validated["query_digest"] != query["content_digest"]
            or validated["intake_digest"] != query["intake_digest"]
            or validated["phase"] != query["phase"]
            or validated["evaluated_at"] != query["as_of"]
            or validated["plan_digest"] != query["plan_digest"]
            or canonical_json(validated["namespace"]) != canonical_json(query["namespace"])
        ):
            fail("memory results are bound to a different query", "$")
        limits = query["limits"]
        if (
            len(validated["matches"]) > limits["total"]
            or len(canonical_json(validated).encode("utf-8")) > limits["max_bytes"]
        ):
            fail("memory results exceed query limits", "$.matches")
        per_kind: dict[str, int] = {}
        for match in validated["matches"]:
            memory_kind = match["record"]["memory_kind"]
            per_kind[memory_kind] = per_kind.get(memory_kind, 0) + 1
        if any(count > limits["per_kind"] for count in per_kind.values()):
            fail("memory results exceed per-kind query limit", "$.matches")
    elif kind == "memory-selection" and context.get("results") is not None:
        results = context["results"]
        selection_source_mismatch = (
            validated["run_id"] != results["run_id"]
            or validated["results_digest"] != results["content_digest"]
            or validated["query_digest"] != results["query_digest"]
            or validated["catalog_digest"] != results["catalog_digest"]
            or validated["intake_digest"] != results["intake_digest"]
            or validated["evaluated_at"] != results["evaluated_at"]
            or canonical_json(validated["namespace"]) != canonical_json(results["namespace"])
        )
        if selection_source_mismatch:
            fail("memory selection is bound to different results", "$")
        available = {
            match["record"]["content_digest"]: match
            for match in results["matches"]
        }
        projected = [
            match
            for row in validated["selections"]
            for match in row["memories"]
        ]
        for match in projected:
            source = available.get(match["record"]["content_digest"])
            if (
                source is None
                or source["rank"] != match["rank"]
                or canonical_json(source["record"])
                != canonical_json(match["record"])
            ):
                fail(
                    "memory selection projection is absent from results",
                    "$.selections",
                )
        exact_results = {canonical_json(match) for match in results["matches"]}
        if any(
            canonical_json(match) not in exact_results
            for match in validated["lead_only_matches"]
        ):
            fail(
                "Lead-only memory selection is absent from results",
                "$.lead_only_matches",
            )
        plan = context.get("plan")
        has_derived_projection = any(
            canonical_json(match) not in exact_results for match in projected
        )
        if has_derived_projection and plan is None:
            fail(
                "bind-time memory projections require exact plan context",
                "$.selections",
            )
        if plan is not None:
            expected_selections, expected_lead = project_memory_selection(
                plan, results
            )
            if (
                canonical_json(validated["selections"])
                != canonical_json(expected_selections)
                or canonical_json(validated["lead_only_matches"])
                != canonical_json(expected_lead)
            ):
                fail(
                    "memory selection is not the deterministic plan projection",
                    "$.selections",
                )
    elif kind == "memory-promotion" and context.get("candidates") is not None:
        candidates = context["candidates"]
        promotion_source_mismatch = (
            validated["run_id"] != candidates["run_id"]
            or validated["candidates_digest"] != candidates["content_digest"]
            or canonical_json(validated["namespace"]) != canonical_json(candidates["namespace"])
        )
        if promotion_source_mismatch:
            fail("memory promotion is bound to different candidates", "$")
        candidate_ids = {item["candidate_id"] for item in candidates["candidates"]}
        outcome_ids = {
            item["candidate_id"]
            for name in (
                "activated", "updated-active", "aggregated-pending",
                "quarantined", "held", "noop",
            )
            for item in validated[name]
        }
        if outcome_ids != candidate_ids:
            fail("memory promotion must account for every candidate exactly once", "$")
    _remember_validated_artifact(cache_key)
    return validated


def validate_console_observations(value: Any, plan: dict[str, Any] | None = None, path: str = "$") -> dict[str, Any]:
    artifact = expect_object(value, path)
    expect_keys(
        artifact, path,
        required={
            "schema_version", "kind", "run_id", "namespace",
            "source_artifact_digests", "observations", "content_digest",
        },
    )
    if artifact["schema_version"] != OBSERVATION_SCHEMA_VERSION or artifact["kind"] != "console-observations":
        fail("invalid console observation version or kind", path)
    run_id = expect_stable_id(artifact["run_id"], f"{path}.run_id")
    validate_memory_namespace(artifact["namespace"], f"{path}.namespace")
    sources = expect_object(artifact["source_artifact_digests"], f"{path}.source_artifact_digests")
    expect_keys(
        sources, f"{path}.source_artifact_digests",
        required={"plan"}, optional={"handoff"},
    )
    for key, value_digest in sources.items():
        expect_digest(value_digest, f"{path}.source_artifact_digests.{key}")
    planned = {case["case_id"]: case for case in (plan or {}).get("coverage", [])}
    seen: set[str] = set()
    observations = expect_list(artifact["observations"], f"{path}.observations")
    for index, raw in enumerate(observations):
        item_path = f"{path}.observations[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item, item_path,
            required={
                "observation_id", "case_id", "attempt_id", "action_id",
                "checkpoint_id", "browser_profile", "persona", "observed_at",
                "level", "message_template", "message_digest", "source",
                "top_frame", "route_pattern", "state_id", "occurrence_count",
                "classification", "correlation", "redaction_status",
                "evidence_ids", "signature",
            },
        )
        observation_id = expect_string(item["observation_id"], f"{item_path}.observation_id")
        if not OBSERVATION_ID_RE.fullmatch(observation_id) or observation_id in seen:
            fail("invalid or duplicate observation ID", f"{item_path}.observation_id")
        seen.add(observation_id)
        case_id = expect_stable_id(item["case_id"], f"{item_path}.case_id")
        expect_stable_id(item["attempt_id"], f"{item_path}.attempt_id")
        expect_stable_id(item["action_id"], f"{item_path}.action_id")
        checkpoint_id = expect_stable_id(item["checkpoint_id"], f"{item_path}.checkpoint_id")
        profile = expect_stable_id(item["browser_profile"], f"{item_path}.browser_profile")
        persona = expect_stable_id(item["persona"], f"{item_path}.persona")
        validate_timestamp(item["observed_at"], f"{item_path}.observed_at")
        level = expect_enum(item["level"], f"{item_path}.level", {"debug", "info", "warning", "error"})
        message = expect_excerpt(item["message_template"], f"{item_path}.message_template")
        if message != canonical_text(message):
            fail("console message template must use canonical whitespace", f"{item_path}.message_template")
        if expect_digest(item["message_digest"], f"{item_path}.message_digest") != document_digest(message):
            fail("message digest mismatch", f"{item_path}.message_digest")
        source = None if item["source"] is None else expect_excerpt(item["source"], f"{item_path}.source")
        top = None if item["top_frame"] is None else expect_excerpt(item["top_frame"], f"{item_path}.top_frame")
        if (source and source != canonical_text(source)) or (top and top != canonical_text(top)):
            fail("console source/frame must use canonical whitespace", item_path)
        validate_route_pattern(item["route_pattern"], f"{item_path}.route_pattern")
        expect_stable_id(item["state_id"], f"{item_path}.state_id")
        expect_int(item["occurrence_count"], f"{item_path}.occurrence_count", minimum=1)
        expect_enum(item["classification"], f"{item_path}.classification", {"expected-noise", "unexpected", "unclassified"})
        expect_enum(item["correlation"], f"{item_path}.correlation", {"none", "ui-failure", "network-failure", "unknown"})
        if item["redaction_status"] != "reviewed-safe":
            fail("console observation must be reviewed-safe", f"{item_path}.redaction_status")
        expect_id_list(item["evidence_ids"], f"{item_path}.evidence_ids", nonempty=True)
        if item["signature"] != console_signature(level, message, source, top) or not CONSOLE_SIGNATURE_RE.fullmatch(item["signature"]):
            fail("console signature mismatch", f"{item_path}.signature")
        if plan is not None:
            case = planned.get(case_id)
            if case is None or profile != case["variants"]["browser_profile"] or persona != case["variants"]["persona"]:
                fail("console observation does not match its planned case variant", item_path)
            checkpoint_ids = {entry["checkpoint_id"] for entry in case.get("checkpoints", [])}
            if checkpoint_id not in checkpoint_ids:
                fail("console observation checkpoint is not in its case", f"{item_path}.checkpoint_id")
            checkpoint = next(entry for entry in case["checkpoints"] if entry["checkpoint_id"] == checkpoint_id)
            if item["action_id"] != checkpoint["workflow_step_id"]:
                fail("console action must equal the checkpoint workflow step", f"{item_path}.action_id")
    if observations != sorted(observations, key=lambda item: item["observation_id"]):
        fail("console observations must be sorted", f"{path}.observations")
    if plan is not None and (run_id != plan.get("run_id")):
        fail("console observations run_id mismatch", f"{path}.run_id")
    if plan is not None and sources["plan"] != document_digest(plan):
        fail("console observations are bound to a different plan", f"{path}.source_artifact_digests.plan")
    verify_artifact_seal(artifact, path)
    reject_forbidden_memory_data(artifact, path)
    return artifact
