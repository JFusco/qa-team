"""Catalog promotion, inspection, revocation, and expiry operations."""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any, Mapping, Sequence

from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    document_digest,
    seal_artifact,
)
from .artifacts import validate_memory_artifact, validate_memory_catalog
from .constants import DEFAULT_RETENTION_DAYS, MAX_FLAKY_RUNS, MEMORY_SCHEMA_VERSION
from .records import aggregate_memory_payload
from .security import timestamp_value, validate_timestamp
from .store import MemoryStore


def _approval_map(approvals: Any) -> tuple[set[str], dict[str, dict[str, Any]]]:
    if approvals is None:
        return set(), {}
    if isinstance(approvals, (list, tuple, set)):
        return {str(item) for item in approvals}, {}
    if not isinstance(approvals, Mapping):
        raise HarnessError(EXIT_VALIDATION, "MEMORY_APPROVAL_INVALID", "approvals must be candidate IDs or a candidate metadata mapping")
    if "approved" in approvals:
        approved_values = approvals.get("approved", [])
        detail_values = approvals.get("details", {})
        if (
            not isinstance(approved_values, (list, tuple, set))
            or isinstance(approved_values, (str, bytes))
            or not isinstance(detail_values, Mapping)
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_APPROVAL_INVALID",
                "approved IDs must be an array and approval details must be an object",
            )
        approved = {str(item) for item in approved_values}
        details = {}
        for key, value in detail_values.items():
            if not isinstance(value, Mapping):
                raise HarnessError(
                    EXIT_VALIDATION,
                    "MEMORY_APPROVAL_INVALID",
                    "each approval detail must be an object",
                    details={"candidate_id": str(key)},
                )
            details[str(key)] = dict(value)
        return approved, details
    details = {}
    for key, value in approvals.items():
        if not isinstance(value, Mapping):
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_APPROVAL_INVALID",
                "each approval detail must be an object",
                details={"candidate_id": str(key)},
            )
        details[str(key)] = dict(value)
    return set(details), details


def _retained_observations(kind: str, observations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chronological = sorted(
        observations,
        key=lambda item: (timestamp_value(item["observed_at"]), item["observation_id"]),
    )
    if not chronological:
        return []
    newest = datetime.fromisoformat(chronological[-1]["observed_at"].replace("Z", "+00:00"))
    cutoff = (newest - timedelta(days=DEFAULT_RETENTION_DAYS[kind])).timestamp()
    chronological = [
        item for item in chronological if timestamp_value(item["observed_at"]) >= cutoff
    ]
    if kind == "flaky-path":
        recent_runs = list(dict.fromkeys(item["run_id"] for item in chronological))[-MAX_FLAKY_RUNS:]
        chronological = [item for item in chronological if item["run_id"] in recent_runs]
    return sorted(chronological, key=lambda item: item["observation_id"])


def _semantic_payload(kind: str, payload: dict[str, Any]) -> dict[str, Any]:
    if kind == "workflow":
        return {"workflow": payload["workflow"]}
    if kind == "finding-history":
        return {
            "finding_key": payload["finding_key"],
            "identity": payload["identity"],
        }
    return payload


def _merged_record(
    existing: dict[str, Any] | None, incoming: dict[str, Any],
    approval: dict[str, Any] | None,
) -> dict[str, Any]:
    existing_observations = [] if existing is None else existing["observations"]
    incoming_ids = {item["observation_id"] for item in incoming["observations"]}
    existing_ids = {item["observation_id"] for item in existing_observations}
    existing_by_id = {item["observation_id"]: item for item in existing_observations}
    for observation in incoming["observations"]:
        previous = existing_by_id.get(observation["observation_id"])
        if previous is not None and canonical_json(previous) != canonical_json(observation):
            raise HarnessError(
                EXIT_MERGE_CONFLICT, "MEMORY_OBSERVATION_CONFLICT",
                "an observation ID resolves to different content",
            )
        same_run = [
            item for item in existing_observations
            if item["run_id"] == observation["run_id"]
            and item["observation_id"] != observation["observation_id"]
        ]
        if same_run:
            raise HarnessError(
                EXIT_MERGE_CONFLICT, "MEMORY_RUN_OBSERVATION_CONFLICT",
                "one run contributed conflicting revisions of the same memory",
            )
    if existing is not None and incoming_ids <= existing_ids and approval is None:
        return existing
    by_id = {item["observation_id"]: item for item in existing_observations}
    by_id.update({item["observation_id"]: item for item in incoming["observations"]})
    kind = incoming["memory_kind"]
    observations = _retained_observations(kind, list(by_id.values()))
    record = dict(incoming)
    if existing is not None:
        record["selectors"] = {
            field: sorted(set(existing["selectors"][field]) | set(incoming["selectors"][field]))
            for field in incoming["selectors"]
        }
    previous_approval = None
    if existing is not None and existing.get("aggregate_payload"):
        previous_approval = existing["aggregate_payload"].get("approval")
    aggregate = aggregate_memory_payload(
        kind, observations, approval or previous_approval
    )
    times = [item["observed_at"] for item in observations]
    record["observations"] = observations
    record["aggregate_payload"] = aggregate
    record["first_observed_at"] = min(times, key=timestamp_value)
    record["last_observed_at"] = max(times, key=timestamp_value)
    end = datetime.fromisoformat(record["last_observed_at"].replace("Z", "+00:00"))
    end += timedelta(days=DEFAULT_RETENTION_DAYS[kind])
    record["expires_at"] = end.isoformat().replace("+00:00", "Z")
    if existing is not None and kind in {"workflow", "finding-history"}:
        old_payload = existing.get("aggregate_payload") or max(
            existing_observations,
            key=lambda item: (timestamp_value(item["observed_at"]), item["observation_id"]),
        )["payload"]
        if document_digest(_semantic_payload(kind, old_payload)) != document_digest(
            _semantic_payload(kind, aggregate)
        ):
            record["status"] = "quarantined"
    if kind == "flaky-path":
        mixed = sum(bool(value) for value in aggregate["outcome_counts"].values()) >= 2
        record["status"] = "active" if len(set(aggregate["run_ids"])) >= 3 and mixed else "candidate"
    elif kind == "known-console-noise":
        approval_value = aggregate.get("approval")
        within_approved_occurrences = False
        if approval_value:
            occurrence_range = approval_value["occurrence_range"]
            within_approved_occurrences = (
                occurrence_range["minimum"]
                <= aggregate["max_occurrences"]
                <= occurrence_range["maximum"]
            )
        active = (
            len(set(aggregate["clean_run_ids"])) >= 3
            and approval_value
            and within_approved_occurrences
        )
        record["status"] = "active" if active else "candidate"
        if approval_value and timestamp_value(record["expires_at"]) > timestamp_value(
            approval_value["valid_until"]
        ):
            record["expires_at"] = approval_value["valid_until"]
    elif kind == "regression-edge" and aggregate["basis"] == "statistical":
        active = len(set(aggregate["joint_failure_run_ids"])) >= 3
        record["status"] = "active" if active else "candidate"
    return seal_artifact(record)


def plan_memory_promotion(
    candidates: Mapping[str, Any],
    catalog_before: Mapping[str, Any],
    approvals: Any,
    *,
    evaluated_at: str | None = None,
    source_plan: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Purely derive one promotion receipt and its exact catalog-after snapshot."""

    artifact = validate_memory_artifact(
        dict(candidates),
        "memory-candidates",
        **({"plan": dict(source_plan)} if source_plan is not None else {}),
    )
    if source_plan is None and any(
        candidate["promotion_basis"] == "source-backed-workflow"
        for candidate in artifact["candidates"]
    ):
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_PROMOTION_SOURCE_AUTHORITY_REQUIRED",
            "automatic workflow promotion requires the exact source plan authority",
        )
    approved, details = _approval_map(approvals)
    candidate_ids = {
        candidate["candidate_id"] for candidate in artifact["candidates"]
    }
    unknown_approvals = (approved | set(details)) - candidate_ids
    if unknown_approvals:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_APPROVAL_INVALID",
            "approval references a candidate absent from the exact artifact",
            details={"candidate_ids": sorted(unknown_approvals)},
        )
    before = validate_memory_catalog(
        dict(catalog_before), "catalog-before:$", namespace=artifact["namespace"]
    )
    decision_time = (
        artifact["evaluated_at"] if evaluated_at is None else evaluated_at
    )
    validate_timestamp(decision_time, "evaluated_at")
    promotion_now = timestamp_value(decision_time)
    catalog = json.loads(json.dumps(before))
    records = {item["memory_id"]: item for item in catalog["records"]}
    tombstones = {item["memory_id"]: item for item in catalog["tombstones"]}
    outcomes = {
        "activated": [], "updated-active": [], "aggregated-pending": [],
        "quarantined": [], "held": [], "noop": [],
    }
    changed = False
    for candidate in artifact["candidates"]:
        outcome = {
            "candidate_id": candidate["candidate_id"],
            "memory_id": candidate["memory_id"],
            "reason": "",
            "record_digest": None,
        }
        if timestamp_value(candidate["record"]["expires_at"]) <= promotion_now:
            outcome["reason"] = "candidate record is already expired"
            outcomes["held"].append(outcome)
            continue
        approval = details.get(candidate["candidate_id"])
        if candidate["memory_kind"] == "known-console-noise" and approval:
            valid_until = approval.get("valid_until")
            if valid_until is not None:
                validate_timestamp(
                    valid_until,
                    f"approvals.{candidate['candidate_id']}.valid_until",
                )
                if timestamp_value(valid_until) <= promotion_now:
                    outcome["reason"] = "known-console approval is already expired"
                    outcomes["held"].append(outcome)
                    continue
        tombstone = tombstones.get(candidate["memory_id"])
        if tombstone is not None:
            outcome["reason"] = "record is revoked by explicit-forget tombstone"
            outcomes["held"].append(outcome)
            continue
        explicit_ok = candidate["candidate_id"] in approved
        if not candidate["promotion_eligible"] or (
            candidate["review_required"] and not explicit_ok
        ):
            outcome["reason"] = "candidate requires eligibility and exact approval"
            outcomes["held"].append(outcome)
            continue
        previous = records.get(candidate["memory_id"])
        merged = _merged_record(
            previous, candidate["record"], approval if explicit_ok else None
        )
        if (
            candidate["memory_kind"] == "workflow"
            and explicit_ok
            and merged["status"] == "candidate"
        ):
            merged = seal_artifact({**merged, "status": "active"})
        if (
            records.get(candidate["memory_id"], {}).get("content_digest")
            == merged["content_digest"]
        ):
            outcome["reason"] = "candidate observation is already present"
            outcome["record_digest"] = merged["content_digest"]
            outcomes["noop"].append(outcome)
            continue
        records[candidate["memory_id"]] = merged
        if merged["status"] == "quarantined":
            bucket = "quarantined"
            outcome["reason"] = (
                "conflicting durable knowledge quarantined for Lead review"
            )
        elif merged["status"] == "active" and (
            previous is None or previous["status"] != "active"
        ):
            bucket = "activated"
            outcome["reason"] = "candidate activated"
        elif merged["status"] == "active":
            bucket = "updated-active"
            outcome["reason"] = "active record updated with finalized evidence"
        else:
            bucket = "aggregated-pending"
            outcome["reason"] = "support aggregated below activation gate"
        outcome["record_digest"] = merged["content_digest"]
        outcomes[bucket].append(outcome)
        changed = True
    if changed:
        catalog["records"] = sorted(
            records.values(), key=lambda item: (item["memory_kind"], item["memory_id"])
        )
        catalog["tombstones"] = sorted(
            tombstones.values(), key=lambda item: item["memory_id"]
        )
        catalog["generation"] += 1
        catalog.pop("content_digest", None)
        after = seal_artifact(catalog)
        validate_memory_catalog(after, "catalog-after:$", namespace=artifact["namespace"])
    else:
        after = before
    for key in outcomes:
        outcomes[key].sort(key=lambda item: item["candidate_id"])
    status = next(
        (name for name in (
            "quarantined", "activated", "updated-active", "aggregated-pending",
            "held", "noop",
        ) if outcomes[name]),
        "noop",
    )
    receipt = seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-promotion", "run_id": artifact["run_id"],
        "namespace": artifact["namespace"], "candidates_digest": artifact["content_digest"],
        "evaluated_at": decision_time,
        "catalog_before_digest": before["content_digest"],
        "catalog_after_digest": after["content_digest"],
        "generation_before": before["generation"],
        "generation_after": after["generation"],
        "status": status, **outcomes,
    })
    validated = validate_memory_artifact(receipt, "memory-promotion", candidates=artifact)
    return validated, after


def promote_memory(
    candidates: Mapping[str, Any], memory_dir: str, approvals: Any,
    expected_catalog_digest: str | None = None,
    *,
    evaluated_at: str | None = None,
    catalog_before: Mapping[str, Any] | None = None,
    source_plan: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Apply or resume one exact preplanned promotion transition."""

    artifact = validate_memory_artifact(
        dict(candidates),
        "memory-candidates",
        **({"plan": dict(source_plan)} if source_plan is not None else {}),
    )
    store = MemoryStore(memory_dir, artifact["namespace"])
    recovering = catalog_before is not None
    before = (
        store.load()
        if catalog_before is None
        else validate_memory_catalog(
            dict(catalog_before),
            "catalog-before:$",
            namespace=artifact["namespace"],
        )
    )
    if (
        expected_catalog_digest is not None
        and before["content_digest"] != expected_catalog_digest
    ):
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "MEMORY_CATALOG_CONFLICT",
            "catalog snapshot differs from the expected promotion authority",
            details={
                "expected": expected_catalog_digest,
                "actual": before["content_digest"],
            },
        )
    validated, planned_after = plan_memory_promotion(
        artifact,
        before,
        approvals,
        evaluated_at=evaluated_at,
        source_plan=source_plan,
    )
    current = store.load()
    if current["content_digest"] == before["content_digest"]:
        after, _ = store.compare_and_swap(
            lambda _catalog: dict(planned_after),
            before["content_digest"],
        )
    elif (
        recovering
        and current["content_digest"] == planned_after["content_digest"]
    ):
        after = current
    else:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "MEMORY_CATALOG_CONFLICT",
            "catalog is neither the planned before nor after promotion snapshot",
            details={
                "before": before["content_digest"],
                "after": planned_after["content_digest"],
                "actual": current["content_digest"],
            },
        )
    if after["content_digest"] != planned_after["content_digest"]:
        raise HarnessError(
            EXIT_MERGE_CONFLICT,
            "MEMORY_CATALOG_CONFLICT",
            "catalog transition did not produce the planned promotion snapshot",
        )
    store.write_promotion_receipt(artifact["source_digest"], validated)
    return validated


def inspect_memory(memory_dir: str, namespace: Mapping[str, Any] | str, memory_id: str | None = None) -> dict[str, Any]:
    """Return the authoritative catalog, optionally narrowed to one exact record."""
    catalog, promotions = MemoryStore(memory_dir, namespace).inspect_snapshot(
        memory_id
    )
    if memory_id is None:
        return {"catalog": catalog, "promotions": promotions}
    matches = [item for item in catalog["records"] if item["memory_id"] == memory_id]
    if not matches:
        raise HarnessError(EXIT_VALIDATION, "MEMORY_RECORD_NOT_FOUND", f"memory record not found: {memory_id}")
    return {
        "catalog": catalog, "record": matches[0], "promotions": promotions,
    }


def forget_memory(
    memory_dir: str, namespace: Mapping[str, Any] | str, memory_id: str,
    expected_record_digest: str, expected_catalog_digest: str | None = None,
) -> dict[str, Any]:
    """Revoke one exact record revision and leave a permanent tombstone."""
    store = MemoryStore(memory_dir, namespace)
    holder: dict[str, Any] = {}

    def transform(catalog: dict[str, Any]) -> dict[str, Any]:
        holder["before"] = {"content_digest": catalog["content_digest"], "generation": catalog["generation"]}
        record = next((item for item in catalog["records"] if item["memory_id"] == memory_id), None)
        if record is None:
            raise HarnessError(EXIT_VALIDATION, "MEMORY_RECORD_NOT_FOUND", f"memory record not found: {memory_id}")
        if record["content_digest"] != expected_record_digest:
            raise HarnessError(EXIT_MERGE_CONFLICT, "MEMORY_RECORD_CONFLICT", "record changed since it was inspected")
        next_generation = catalog["generation"] + 1
        catalog["records"] = [item for item in catalog["records"] if item["memory_id"] != memory_id]
        catalog["tombstones"] = sorted([*catalog["tombstones"], seal_artifact({
            "memory_id": memory_id, "record_digest": record["content_digest"],
            "generation": next_generation, "reason": "explicit-forget",
        })], key=lambda item: item["memory_id"])
        catalog["generation"] = next_generation
        return catalog

    after, _ = store.compare_and_swap(transform, expected_catalog_digest)
    before = holder["before"]
    return seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-forget", "namespace": after["namespace"],
        "catalog_before_digest": before["content_digest"], "catalog_after_digest": after["content_digest"],
        "generation_before": before["generation"], "generation_after": after["generation"],
        "forgotten": [memory_id],
    })


def prune_memory(
    memory_dir: str, namespace: Mapping[str, Any] | str, as_of: str | None = None,
    expected_catalog_digest: str | None = None,
) -> dict[str, Any]:
    """Remove expired records without permanently revoking their identities."""
    if as_of is None:
        raise HarnessError(
            EXIT_VALIDATION,
            "MEMORY_AS_OF_REQUIRED",
            "memory pruning requires an explicit as_of timestamp",
            path="as_of",
        )
    instant = as_of
    validate_timestamp(instant, "as_of")
    cutoff = timestamp_value(instant)
    store = MemoryStore(memory_dir, namespace)
    holder: dict[str, Any] = {}

    def transform(catalog: dict[str, Any]) -> dict[str, Any]:
        holder["before"] = {"content_digest": catalog["content_digest"], "generation": catalog["generation"]}
        expired = [item for item in catalog["records"] if item["expires_at"] is not None and timestamp_value(item["expires_at"]) <= cutoff]
        holder["expired"] = expired
        if not expired:
            return catalog
        ids = {item["memory_id"] for item in expired}
        generation = catalog["generation"] + 1
        catalog["records"] = [item for item in catalog["records"] if item["memory_id"] not in ids]
        catalog["generation"] = generation
        return catalog

    after, _changed = store.compare_and_swap(transform, expected_catalog_digest)
    before = holder["before"]
    ids = sorted(item["memory_id"] for item in holder.get("expired", []))
    return seal_artifact({
        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "memory-prune", "namespace": after["namespace"],
        "as_of": instant, "catalog_before_digest": before["content_digest"], "catalog_after_digest": after["content_digest"],
        "generation_before": before["generation"], "generation_after": after["generation"], "pruned": ids,
    })
