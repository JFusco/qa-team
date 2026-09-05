"""CMS release-certificate construction and catalog registration."""
from __future__ import annotations

from typing import Any

from ..core import document_digest, fail, seal_artifact
from .catalog import (
    CMS_CERTIFICATE_SCHEMA_VERSION,
    _parse_timestamp,
    load_cms_catalog,
    resolve_cms_profile,
    validate_cms_catalog,
    validate_cms_certificate,
)

__all__ = [
    "build_cms_certificate",
    "cms_release_certification_report",
    "register_cms_certificate",
]

def build_cms_certificate(
    plan: dict[str, Any],
    handoff: dict[str, Any],
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    catalog = catalog or load_cms_catalog()
    contract = plan["contract"].get("cms_authoring")
    if contract is None:
        fail("CMS certification requires a CMS plan", "plan:$.contract.cms_authoring")
    resolved = resolve_cms_profile(contract["platform"], catalog=catalog)
    if contract["publication"]["boundary"] != "authorized-publish":
        fail("CMS certification requires authorized publish/restore coverage", "plan:$.contract.cms_authoring.publication.boundary")
    publish_case_ids = {case["case_id"] for case in plan["coverage"] if case["owner"] == "cms-authoring" and case["cms_case_kind"] == "publish-propagation"}
    executions = [item for item in handoff["executions"] if item["case_id"] in publish_case_ids]
    if not executions or any(item["status"] != "pass" or "cms_trace" not in item for item in executions):
        fail("CMS certification requires a passing publish-propagation execution", "handoff:$.executions")
    event_times = [event["occurred_at"] for execution in executions for reference in execution["cms_trace"]["refs"] for event in reference["events"]]
    certified_at = max(event_times, key=lambda item: _parse_timestamp(item, "handoff:$.executions.cms_trace"))
    evidence_view = {
        "executions": [{"case_id": item["case_id"], "cms_trace": item["cms_trace"]} for item in sorted(executions, key=lambda item: item["attempt_id"])],
        "cleanup": {"status": handoff["cleanup"]["status"], "evidence_ids": sorted(item["evidence_id"] for item in handoff["cleanup"]["evidence"])},
    }
    certificate = seal_artifact({
        "schema_version": CMS_CERTIFICATE_SCHEMA_VERSION,
        "kind": "cms-certification",
        "adapter_id": resolved["adapter_id"],
        "profile_digest": resolved["profile_digest"],
        "version_family": resolved["version_family"],
        "exact_version": resolved["version"],
        "release_marker": resolved["release_marker"],
        "exercised_surfaces": [resolved["authoring_surface"]],
        "certified_at": certified_at,
        "environment_class": plan["contract"]["target"]["environment_class"],
        "plan_digest": document_digest(plan),
        "handoff_digest": document_digest(handoff),
        "evidence_digest": document_digest(evidence_view),
    })
    return validate_cms_certificate(certificate, catalog)


def register_cms_certificate(catalog: dict[str, Any], certificate: dict[str, Any]) -> dict[str, Any]:
    catalog = validate_cms_catalog(catalog)
    certificate = validate_cms_certificate(certificate, catalog)
    replacement_key = (certificate["adapter_id"], certificate["exact_version"], tuple(certificate["exercised_surfaces"]))
    records = [item for item in catalog["certifications"] if (item["adapter_id"], item["exact_version"], tuple(item["exercised_surfaces"])) != replacement_key]
    records.append(certificate)
    updated = {**catalog, "certifications": sorted(records, key=lambda item: (item["adapter_id"], item["exact_version"], item["certified_at"]))}
    return validate_cms_catalog(updated)


def cms_release_certification_report(catalog: dict[str, Any] | None = None) -> dict[str, Any]:
    catalog = validate_cms_catalog(catalog) if catalog is not None else load_cms_catalog()
    certified = {item["adapter_id"] for item in catalog["certifications"]}
    required = {item["adapter_id"] for item in catalog["profiles"]}
    missing = sorted(required - certified)
    enforcement_enabled = bool(catalog["certification_policy"]["require_all_profiles_for_release"])
    return {
        "certifications_complete": not missing,
        "enforcement_enabled": enforcement_enabled,
        "catalog_version": catalog["catalog_version"],
        "required_adapters": sorted(required),
        "certified_adapters": sorted(certified),
        "missing_adapters": missing,
    }
