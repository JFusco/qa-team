"""Valid empty starter artifacts for the canonical public sidecars."""
from __future__ import annotations

from typing import Any

from ..core import document_digest, expect_stable_id, fail, seal_artifact
from .artifacts import validate_memory_artifact
from .constants import MEMORY_SCHEMA_VERSION, OBSERVATION_SCHEMA_VERSION
from .security import empty_selectors, normalize_limits


def placeholder_namespace() -> dict[str, Any]:
    return {
        "namespace_id": "replace-namespace",
        "application": "Replace with the exact application identity.",
        "environment_class": "test",
        "tenant": None,
    }


def build_memory_template(kind: str, run_id: str) -> dict[str, Any]:
    """Build a sealed template for exactly one canonical artifact kind."""
    expect_stable_id(run_id, "run_id")
    namespace = placeholder_namespace()
    zero = "sha256:" + "0" * 64
    if kind == "console-observations":
        return validate_memory_artifact(seal_artifact({
            "schema_version": OBSERVATION_SCHEMA_VERSION,
            "kind": kind,
            "run_id": run_id,
            "namespace": namespace,
            "source_artifact_digests": {"plan": "sha256:" + "0" * 64},
            "observations": [],
        }), kind)
    bases: dict[str, dict[str, Any]] = {
        "memory-catalog": {
            "schema_version": MEMORY_SCHEMA_VERSION, "kind": kind,
            "namespace": namespace, "generation": 0, "records": [], "tombstones": [],
        },
        "memory-query": {
            "schema_version": MEMORY_SCHEMA_VERSION, "kind": kind, "run_id": run_id,
            "namespace": namespace, "intake_digest": zero, "selectors": empty_selectors(),
            "case_selectors": [], "limits": normalize_limits(None),
        },
        "memory-results": {
            "schema_version": MEMORY_SCHEMA_VERSION, "kind": kind, "run_id": run_id,
            "namespace": namespace, "query_digest": zero, "catalog_digest": zero,
            "intake_digest": zero,
            "status": "no-memory", "matches": [],
        },
        "memory-selection": {
            "schema_version": MEMORY_SCHEMA_VERSION, "kind": kind, "run_id": run_id,
            "namespace": namespace, "plan_digest": zero, "results_digest": zero,
            "query_digest": zero, "catalog_digest": zero, "intake_digest": zero,
            "status": "no-memory",
            "authority": "advisory-only", "satisfies_current_run_evidence": False,
            "selections": [], "lead_only_matches": [],
        },
        "memory-candidates": {
            "schema_version": MEMORY_SCHEMA_VERSION, "kind": kind, "run_id": run_id,
            "namespace": namespace, "plan_digest": zero, "source_digest": document_digest({"plan": zero}),
            "authority_digests": {"plan": zero}, "candidates": [],
        },
        "memory-promotion": {
            "schema_version": MEMORY_SCHEMA_VERSION, "kind": kind, "run_id": run_id,
            "namespace": namespace, "candidates_digest": zero,
            "catalog_before_digest": zero, "catalog_after_digest": zero,
            "generation_before": 0, "generation_after": 0, "status": "noop",
            "promoted": [], "held": [], "noop": [],
        },
    }
    if kind not in bases:
        fail("unsupported memory template kind", "kind", details=sorted([*bases, "console-observations"]))
    return validate_memory_artifact(seal_artifact(bases[kind]), kind)
