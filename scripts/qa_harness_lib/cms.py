"""Fail-closed CMS publication and restoration evidence validation."""
from __future__ import annotations

from typing import Any

from .core import expect_bool, expect_enum, expect_id_list, expect_keys, expect_object, expect_string, fail

__all__ = [
    "validate_cms_cleanup",
    "validate_cms_execution_publication",
]


_PUBLICATION_STATES = {
    "original-captured": 0,
    "published": 1,
    "render-verified": 2,
    "restored": 3,
}


def validate_cms_execution_publication(
    execution: dict[str, Any],
    planned_case: dict[str, Any],
    plan: dict[str, Any],
    execution_evidence: dict[str, dict[str, Any]],
    path: str,
) -> dict[str, Any] | None:
    """Validate one optional CMS publication trail and return normalized references."""

    required = planned_case.get("cms_publication_required", False)
    publication = execution.get("cms_publication")
    if not required:
        if publication is not None:
            fail(
                "cms_publication evidence is allowed only for a planned publication case",
                f"{path}.cms_publication",
            )
        return None

    contract = plan["contract"]["cms_authoring"]
    if contract["publish_boundary"] != "authorized-publish":
        if execution["status"] != "blocked":
            fail(
                "CMS publication criteria must be blocked without an authorized publish boundary",
                path,
            )
        if publication is not None:
            fail(
                "draft-only CMS coverage must not claim publication",
                f"{path}.cms_publication",
            )
        return None

    if publication is None:
        if execution["status"] != "blocked":
            fail("authorized CMS publication requires a publication evidence trail", path)
        return None

    publication_path = f"{path}.cms_publication"
    publication = expect_object(publication, publication_path)
    evidence_fields = (
        "original_values_evidence_ids",
        "publication_evidence_ids",
        "rendered_page_evidence_ids",
        "restoration_evidence_ids",
    )
    expect_keys(
        publication,
        publication_path,
        required={
            "content_ref",
            "state",
            *evidence_fields,
            "cleanup_evidence_ids",
            "restored_and_republished",
        },
    )
    content_ref = expect_string(publication["content_ref"], f"{publication_path}.content_ref")
    if content_ref not in contract["allowed_content_refs"]:
        fail("CMS publication used a non-allowlisted content target", f"{publication_path}.content_ref")
    state = expect_enum(publication["state"], f"{publication_path}.state", set(_PUBLICATION_STATES))
    state_rank = _PUBLICATION_STATES[state]
    required_rank = {
        "original_values_evidence_ids": 0,
        "publication_evidence_ids": 1,
        "rendered_page_evidence_ids": 2,
        "restoration_evidence_ids": 3,
    }
    phase_sets: dict[str, set[str]] = {}
    for evidence_field in evidence_fields:
        evidence_ids = expect_id_list(
            publication[evidence_field],
            f"{publication_path}.{evidence_field}",
            nonempty=state_rank >= required_rank[evidence_field],
        )
        if state_rank < required_rank[evidence_field] and evidence_ids:
            fail(
                "CMS publication evidence cannot claim a later phase than its state",
                f"{publication_path}.{evidence_field}",
            )
        unknown = set(evidence_ids) - set(execution_evidence)
        if unknown:
            fail(
                "CMS publication evidence must belong to its execution",
                f"{publication_path}.{evidence_field}",
            )
        phase_sets[evidence_field] = set(evidence_ids)
    flattened = [item for values in phase_sets.values() for item in values]
    if len(flattened) != len(set(flattened)):
        fail(
            "CMS publication phases require distinct evidence records",
            publication_path,
        )
    rendered = phase_sets["rendered_page_evidence_ids"]
    if rendered and not any(
        execution_evidence[evidence_id]["kind"] in {"ui", "screenshot", "video"}
        for evidence_id in rendered
    ):
        fail(
            "rendered-page verification requires direct UI evidence",
            f"{publication_path}.rendered_page_evidence_ids",
        )
    cleanup_evidence_ids = expect_id_list(
        publication["cleanup_evidence_ids"],
        f"{publication_path}.cleanup_evidence_ids",
        nonempty=state == "restored",
    )
    restored = expect_bool(
        publication["restored_and_republished"],
        f"{publication_path}.restored_and_republished",
    )
    if restored != (state == "restored"):
        fail(
            "restored_and_republished must match the CMS publication state",
            publication_path,
        )
    if execution["status"] != "blocked" and state != "restored":
        fail("successful CMS publication must be restored and republished", publication_path)
    return {
        "content_ref": content_ref,
        "state": state,
        "cleanup_evidence_ids": cleanup_evidence_ids,
        "execution_status": execution["status"],
    }


def validate_cms_cleanup(
    publications: list[dict[str, Any]],
    cleanup: dict[str, Any],
    path: str,
) -> None:
    """Bind restored publication trails to the handoff's separate cleanup evidence."""

    cleanup_evidence_ids = {item["evidence_id"] for item in cleanup["evidence"]}
    for publication in publications:
        unknown = set(publication["cleanup_evidence_ids"]) - cleanup_evidence_ids
        if unknown:
            fail(
                "CMS cleanup evidence must belong to handoff cleanup",
                f"{path}.cleanup.evidence",
            )
        if publication["state"] == "restored":
            if cleanup["status"] != "completed":
                fail("restored CMS publication requires completed cleanup", f"{path}.cleanup")
        elif publication["state"] in {"published", "render-verified"}:
            if cleanup["status"] not in {"blocked", "pending"}:
                fail(
                    "an unrestored CMS publication must leave cleanup blocked or pending",
                    f"{path}.cleanup.status",
                )
