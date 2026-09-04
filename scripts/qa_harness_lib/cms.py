"""Deterministic CMS profile, contract, trace, and certification enforcement."""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .core import (
    RFC3339_RE,
    canonical_json,
    digest,
    document_digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    expect_url,
    fail,
    has_secret,
    seal_artifact,
    verify_artifact_seal,
)

__all__ = [
    "CMS_ACTOR_ROLES",
    "CMS_BLANKET_PUBLISH_AUTHORIZATION",
    "CMS_BLOCKER_KINDS",
    "CMS_CASE_KINDS",
    "CMS_CATALOG_PATH",
    "CMS_CATALOG_VERSION",
    "CMS_CERTIFICATE_SCHEMA_VERSION",
    "build_cms_certificate",
    "cms_legacy_finding_identity",
    "cms_profile_digest",
    "cms_release_certification_report",
    "load_cms_catalog",
    "project_cms_contract",
    "register_cms_certificate",
    "resolve_cms_profile",
    "validate_cms_case",
    "validate_cms_catalog",
    "validate_cms_certificate",
    "validate_cms_cleanup",
    "validate_cms_contract",
    "validate_cms_execution_trace",
]

CMS_CATALOG_VERSION = "cms-catalog/v1"
CMS_CERTIFICATE_SCHEMA_VERSION = "cms-certification/v1"
CMS_CATALOG_PATH = Path(__file__).with_name("cms_catalog.json")
CMS_BLANKET_PUBLISH_AUTHORIZATION = "cms-nonproduction-blanket-publish-grant"

CMS_CASE_KINDS = {
    "field-authoring",
    "constraint-validation",
    "layout-placement",
    "workflow-transition",
    "preview",
    "localization-versioning",
    "publish-propagation",
}
CMS_ACTOR_ROLES = {"author", "reviewer", "publisher"}
CMS_BLOCKER_KINDS = {
    "actor-context-unavailable",
    "browser-or-evidence-unavailable",
    "forbidden-operation-required",
    "identity-ambiguous",
    "other-safety-mismatch",
    "restoration-failure",
    "target-mismatch",
    "terminal-publish-failure",
    "unsupported-version-or-surface",
}
_CMS_ACTOR_ROLE_ORDER = ("author", "reviewer", "publisher")
CMS_IDENTITY_SOURCES = {"user-instruction", "browser-observation", "tenant-metadata"}
CMS_IDENTITY_FIELDS = {"product", "version", "release-marker", "authoring-surface"}
CMS_FORBIDDEN_OPERATIONS = {
    "delete-content",
    "full-republish",
    "scheduled-publish",
    "site-wide-publish",
    "unpublish",
}

_DRAFT_PHASES = [
    "identified",
    "original-captured",
    "draft-mutated",
    "criterion-observed",
    "draft-discarded/original-restored",
    "cleanup-complete",
]
_PUBLISH_PHASES = [
    "identified",
    "original-captured",
    "draft-mutated",
    "optional-review-complete",
    "publish-submitted",
    "publish-complete",
    "changed-render-verified",
    "original-restored",
    "restore-publish-complete",
    "restored-render-verified",
    "cleanup-complete",
]
_PUBLISH_WAIT_POLICY = {
    "mode": "terminal-state",
    "pending_disposition": "wait",
    "continue_status": "succeeded",
    "failure_statuses": ["cancelled", "failed"],
    "submission_phase": "publish-submitted",
    "completion_phase": "publish-complete",
    "restore_completion_phase": "restore-publish-complete",
}


def _coordinate_shape(value: Any, path: str) -> dict[str, list[str]]:
    shape = expect_object(value, path)
    expect_keys(shape, path, required={"required", "optional"})
    required = expect_string_list(shape["required"], f"{path}.required")
    optional = expect_string_list(shape["optional"], f"{path}.optional")
    if set(required) & set(optional):
        fail("required and optional coordinate fields must be disjoint", path)
    return {"required": required, "optional": optional}


def _validate_catalog_profile(value: Any, path: str, source_ids: set[str]) -> dict[str, Any]:
    profile = expect_object(value, path)
    expect_keys(
        profile,
        path,
        required={
            "adapter_id",
            "product_ids",
            "version_family",
            "version_pattern",
            "surfaces",
            "identity_coordinates",
            "content_coordinates",
            "publish_target",
            "bundle_modes",
            "connectors",
            "source_ids",
        },
        optional={"deprecated_surfaces", "surface_version_patterns"},
    )
    expect_stable_id(profile["adapter_id"], f"{path}.adapter_id")
    expect_id_list(profile["product_ids"], f"{path}.product_ids", nonempty=True)
    expect_string(profile["version_family"], f"{path}.version_family")
    pattern = expect_string(profile["version_pattern"], f"{path}.version_pattern")
    try:
        re.compile(pattern)
    except re.error as exc:
        fail("invalid version regular expression", f"{path}.version_pattern", details=str(exc))
    surfaces = expect_id_list(profile["surfaces"], f"{path}.surfaces", nonempty=True)
    identity_coordinates = expect_object(profile["identity_coordinates"], f"{path}.identity_coordinates")
    if not identity_coordinates:
        fail("CMS profile requires identity coordinates", f"{path}.identity_coordinates")
    for name, allowed in identity_coordinates.items():
        expect_stable_id(name, f"{path}.identity_coordinates")
        if allowed is not None:
            expect_string_list(allowed, f"{path}.identity_coordinates.{name}", nonempty=True)
    _coordinate_shape(profile["content_coordinates"], f"{path}.content_coordinates")
    publish_target = expect_object(profile["publish_target"], f"{path}.publish_target")
    expect_keys(publish_target, f"{path}.publish_target", required={"required", "optional", "fixed"})
    target_shape = _coordinate_shape(
        {"required": publish_target["required"], "optional": publish_target["optional"]},
        f"{path}.publish_target",
    )
    fixed = expect_object(publish_target["fixed"], f"{path}.publish_target.fixed")
    if set(fixed) - set(target_shape["required"]):
        fail("fixed publish-target fields must also be required", f"{path}.publish_target.fixed")
    for key, fixed_value in fixed.items():
        expect_string(fixed_value, f"{path}.publish_target.fixed.{key}")
    bundle_modes = set(expect_string_list(profile["bundle_modes"], f"{path}.bundle_modes", nonempty=True))
    if "single-content" not in bundle_modes or bundle_modes - {"single-content", "explicit-bundle"}:
        fail("CMS profile declares an invalid bundle mode", f"{path}.bundle_modes")
    connector_ids: set[str] = set()
    for connector_index, raw_connector in enumerate(expect_list(profile["connectors"], f"{path}.connectors")):
        connector_path = f"{path}.connectors[{connector_index}]"
        connector = expect_object(raw_connector, connector_path)
        expect_keys(
            connector,
            connector_path,
            required={
                "connector_id",
                "allowed_read_operations",
                "scoping_mechanisms",
                "write_exclusion_modes",
            },
        )
        connector_id = expect_stable_id(connector["connector_id"], f"{connector_path}.connector_id")
        if connector_id in connector_ids:
            fail("duplicate connector_id", f"{connector_path}.connector_id")
        connector_ids.add(connector_id)
        expect_string_list(connector["allowed_read_operations"], f"{connector_path}.allowed_read_operations", nonempty=True)
        expect_id_list(connector["scoping_mechanisms"], f"{connector_path}.scoping_mechanisms", nonempty=True)
        expect_id_list(connector["write_exclusion_modes"], f"{connector_path}.write_exclusion_modes", nonempty=True)
    declared_sources = set(expect_id_list(profile["source_ids"], f"{path}.source_ids", nonempty=True))
    unknown_sources = sorted(declared_sources - source_ids)
    if unknown_sources:
        fail("CMS profile references unknown provenance", f"{path}.source_ids", details=unknown_sources)
    deprecated = expect_object(profile.get("deprecated_surfaces", {}), f"{path}.deprecated_surfaces")
    if set(deprecated) & set(surfaces):
        fail("deprecated CMS surfaces cannot also be selectable", f"{path}.deprecated_surfaces")
    for surface, raw_rule in deprecated.items():
        expect_stable_id(surface, f"{path}.deprecated_surfaces")
        rule_path = f"{path}.deprecated_surfaces.{surface}"
        rule = expect_object(raw_rule, rule_path)
        expect_keys(rule, rule_path, required={"replacement", "retirement_date"})
        if expect_stable_id(rule["replacement"], f"{rule_path}.replacement") not in surfaces:
            fail("deprecated surface replacement must be selectable", f"{rule_path}.replacement")
        retirement = expect_string(rule["retirement_date"], f"{rule_path}.retirement_date")
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", retirement):
            fail("retirement_date must use YYYY-MM-DD", f"{rule_path}.retirement_date")
    surface_patterns = expect_object(profile.get("surface_version_patterns", {}), f"{path}.surface_version_patterns")
    for surface, surface_pattern in surface_patterns.items():
        if surface not in surfaces:
            fail("surface version rule references an unknown surface", f"{path}.surface_version_patterns")
        try:
            re.compile(expect_string(surface_pattern, f"{path}.surface_version_patterns.{surface}"))
        except re.error as exc:
            fail("invalid surface version regular expression", f"{path}.surface_version_patterns.{surface}", details=str(exc))
    return profile


def validate_cms_catalog(value: Any, path: str = "cms-catalog:$") -> dict[str, Any]:
    catalog = expect_object(value, path)
    expect_keys(
        catalog,
        path,
        required={
            "catalog_version",
            "certification_policy",
            "certifications",
            "forbidden_operations",
            "phase_machines",
            "publish_wait_policy",
            "profiles",
            "source_provenance",
        },
    )
    if catalog["catalog_version"] != CMS_CATALOG_VERSION:
        fail(f"catalog_version must be {CMS_CATALOG_VERSION}", f"{path}.catalog_version")
    policy = expect_object(catalog["certification_policy"], f"{path}.certification_policy")
    expect_keys(policy, f"{path}.certification_policy", required={"certificate_schema", "require_all_profiles_for_release"})
    if policy["certificate_schema"] != CMS_CERTIFICATE_SCHEMA_VERSION:
        fail(f"certificate_schema must be {CMS_CERTIFICATE_SCHEMA_VERSION}", f"{path}.certification_policy.certificate_schema")
    expect_bool(policy["require_all_profiles_for_release"], f"{path}.certification_policy.require_all_profiles_for_release")
    if set(expect_id_list(catalog["forbidden_operations"], f"{path}.forbidden_operations")) != CMS_FORBIDDEN_OPERATIONS:
        fail("CMS catalog must declare the complete destructive-operation denylist", f"{path}.forbidden_operations", details=sorted(CMS_FORBIDDEN_OPERATIONS))
    machines = expect_object(catalog["phase_machines"], f"{path}.phase_machines")
    expect_keys(machines, f"{path}.phase_machines", required={"draft-only", "authorized-publish"})
    if machines["draft-only"] != _DRAFT_PHASES or machines["authorized-publish"] != _PUBLISH_PHASES:
        fail("CMS phase machines do not match the v7 safety protocol", f"{path}.phase_machines")
    if catalog["publish_wait_policy"] != _PUBLISH_WAIT_POLICY:
        fail("CMS publish wait policy does not match the v7 terminal-state protocol", f"{path}.publish_wait_policy")

    source_ids: set[str] = set()
    for source_index, raw_source in enumerate(expect_list(catalog["source_provenance"], f"{path}.source_provenance", nonempty=True)):
        source_path = f"{path}.source_provenance[{source_index}]"
        source = expect_object(raw_source, source_path)
        expect_keys(source, source_path, required={"source_id", "vendor", "url"})
        source_id = expect_stable_id(source["source_id"], f"{source_path}.source_id")
        if source_id in source_ids:
            fail("duplicate source_id", f"{source_path}.source_id")
        source_ids.add(source_id)
        expect_stable_id(source["vendor"], f"{source_path}.vendor")
        expect_url(source["url"], f"{source_path}.url")

    adapter_ids: set[str] = set()
    profiles = expect_list(catalog["profiles"], f"{path}.profiles", nonempty=True)
    for profile_index, raw_profile in enumerate(profiles):
        profile_path = f"{path}.profiles[{profile_index}]"
        profile = _validate_catalog_profile(raw_profile, profile_path, source_ids)
        adapter_id = profile["adapter_id"]
        if adapter_id in adapter_ids:
            fail("duplicate adapter_id", f"{profile_path}.adapter_id")
        adapter_ids.add(adapter_id)
    for certificate_index, raw_certificate in enumerate(expect_list(catalog["certifications"], f"{path}.certifications")):
        validate_cms_certificate(raw_certificate, catalog, f"{path}.certifications[{certificate_index}]")
    if has_secret(catalog):
        fail("CMS catalog contains a secret-like value", path)
    return catalog


def load_cms_catalog(path: Path | None = None) -> dict[str, Any]:
    catalog_path = path or CMS_CATALOG_PATH
    try:
        value = json.loads(catalog_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail("CMS catalog file is missing", str(catalog_path))
    except json.JSONDecodeError as exc:
        fail("CMS catalog is not valid JSON", str(catalog_path), details={"line": exc.lineno, "column": exc.colno})
    return validate_cms_catalog(value, f"cms-catalog:{catalog_path}")


def _runtime_profile(profile: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in profile.items() if key != "source_ids"}


def cms_profile_digest(profile: dict[str, Any]) -> str:
    return digest("cmsprofile", _runtime_profile(profile))


def _validate_exact_coordinates(
    value: Any,
    *,
    required: list[str],
    optional: list[str],
    fixed: dict[str, str] | None,
    path: str,
) -> dict[str, str]:
    coordinates = expect_object(value, path)
    expect_keys(coordinates, path, required=set(required), optional=set(optional))
    for field in sorted(coordinates):
        expect_string(coordinates[field], f"{path}.{field}")
    for field, expected in (fixed or {}).items():
        if coordinates.get(field) != expected:
            fail("coordinate does not match the CMS adapter's fixed value", f"{path}.{field}", details={"expected": expected, "received": coordinates.get(field)})
    return coordinates


def resolve_cms_profile(
    platform: Any,
    path: str = "$.contract.cms_authoring.platform",
    *,
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    catalog = catalog or load_cms_catalog()
    platform = expect_object(platform, path)
    expect_keys(
        platform,
        path,
        required={"product", "version", "release_marker", "authoring_surface", "identity_coordinates", "identity_evidence"},
    )
    product = expect_stable_id(platform["product"], f"{path}.product")
    version = expect_string(platform["version"], f"{path}.version")
    release_marker = expect_string(platform["release_marker"], f"{path}.release_marker")
    surface = expect_stable_id(platform["authoring_surface"], f"{path}.authoring_surface")
    product_profiles = [profile for profile in catalog["profiles"] if product in profile["product_ids"]]
    if not product_profiles:
        fail("unsupported CMS product", f"{path}.product", details={"received": product})
    candidates = [profile for profile in product_profiles if re.fullmatch(profile["version_pattern"], version)]
    if not candidates:
        fail("unsupported or non-exact CMS version", f"{path}.version", details={"product": product, "received": version})
    if len(candidates) != 1:
        fail("CMS platform identity is ambiguous", path, details={"product": product, "version": version, "adapters": sorted(item["adapter_id"] for item in candidates)})
    profile = candidates[0]
    deprecated_rule = profile.get("deprecated_surfaces", {}).get(surface)
    if deprecated_rule:
        fail("deprecated CMS authoring surface is recognized but not selectable for new coverage", f"{path}.authoring_surface", details=deprecated_rule)
    if surface not in profile["surfaces"]:
        fail("unsupported authoring surface for CMS product/version", f"{path}.authoring_surface", details={"allowed": profile["surfaces"], "received": surface})
    surface_pattern = profile.get("surface_version_patterns", {}).get(surface)
    if surface_pattern and not re.fullmatch(surface_pattern, version):
        fail("authoring surface is unsupported for the exact CMS version", f"{path}.authoring_surface", details={"surface": surface, "version": version})
    identity_coordinates = expect_object(platform["identity_coordinates"], f"{path}.identity_coordinates")
    expect_keys(identity_coordinates, f"{path}.identity_coordinates", required=set(profile["identity_coordinates"]))
    for name, allowed_values in profile["identity_coordinates"].items():
        coordinate_value = expect_string(identity_coordinates[name], f"{path}.identity_coordinates.{name}")
        if allowed_values is not None and coordinate_value not in allowed_values:
            fail("identity coordinate is unsupported by the selected adapter", f"{path}.identity_coordinates.{name}", details={"allowed": allowed_values, "received": coordinate_value})
    observed_fields: set[str] = set()
    for evidence_index, raw_evidence in enumerate(expect_list(platform["identity_evidence"], f"{path}.identity_evidence", nonempty=True)):
        evidence_path = f"{path}.identity_evidence[{evidence_index}]"
        evidence = expect_object(raw_evidence, evidence_path)
        expect_keys(evidence, evidence_path, required={"field", "source", "reference"})
        field = expect_enum(evidence["field"], f"{evidence_path}.field", CMS_IDENTITY_FIELDS)
        if field in observed_fields:
            fail("platform identity evidence fields must be unique", f"{evidence_path}.field")
        observed_fields.add(field)
        expect_enum(evidence["source"], f"{evidence_path}.source", CMS_IDENTITY_SOURCES)
        expect_stable_id(evidence["reference"], f"{evidence_path}.reference")
    if observed_fields != CMS_IDENTITY_FIELDS:
        fail("platform identity evidence must cover product, version, release marker, and authoring surface", f"{path}.identity_evidence", details={"missing": sorted(CMS_IDENTITY_FIELDS - observed_fields)})
    return {
        "adapter_id": profile["adapter_id"],
        "canonical_product": profile["product_ids"][0],
        "profile": profile,
        "profile_digest": cms_profile_digest(profile),
        "version": version,
        "version_family": profile["version_family"],
        "release_marker": release_marker,
        "authoring_surface": surface,
        "identity_coordinates": identity_coordinates,
        "identity_evidence": platform["identity_evidence"],
    }


def _validate_actors(value: Any, persona_ids: set[str], path: str) -> dict[str, str | None]:
    actors = expect_object(value, path)
    expect_keys(actors, path, required={"author"}, optional={"reviewer", "publisher"})
    normalized: dict[str, str | None] = {"reviewer": None, "publisher": None}
    normalized["author"] = expect_stable_id(actors["author"], f"{path}.author")
    for role in ("reviewer", "publisher"):
        if role in actors and actors[role] is not None:
            normalized[role] = expect_stable_id(actors[role], f"{path}.{role}")
    unknown = sorted({item for item in normalized.values() if item is not None} - persona_ids)
    if unknown:
        fail("CMS actor references an unknown persona", path, details=unknown)
    return normalized


def _validate_workflow(value: Any, actors: dict[str, str | None], path: str) -> dict[str, Any]:
    workflow = expect_object(value, path)
    mode = expect_enum(workflow.get("mode"), f"{path}.mode", {"none", "configured"})
    if mode == "none":
        expect_keys(workflow, path, required={"mode"})
        return workflow
    expect_keys(workflow, path, required={"mode", "workflow_id", "initial_state", "publishable_state", "reviewer_separation_required"})
    expect_stable_id(workflow["workflow_id"], f"{path}.workflow_id")
    expect_string(workflow["initial_state"], f"{path}.initial_state")
    expect_string(workflow["publishable_state"], f"{path}.publishable_state")
    separation = expect_bool(workflow["reviewer_separation_required"], f"{path}.reviewer_separation_required")
    if separation:
        if actors["reviewer"] is None:
            fail("reviewer separation requires a reviewer persona", f"{path}.reviewer_separation_required")
        if actors["reviewer"] == actors["author"]:
            fail("reviewer separation requires a persona distinct from the author", f"{path}.reviewer_separation_required")
    return workflow


def _validate_corroboration(value: Any, profile: dict[str, Any], path: str) -> dict[str, Any]:
    corroboration = expect_object(value, path)
    mode = expect_enum(corroboration.get("mode"), f"{path}.mode", {"none", "optional-read-only"})
    if mode == "none":
        expect_keys(corroboration, path, required={"mode"})
        return corroboration
    expect_keys(corroboration, path, required={"mode", "connection_ref", "connector_id", "scoping_mechanism", "write_exclusion_mode", "allowed_operations"})
    expect_stable_id(corroboration["connection_ref"], f"{path}.connection_ref")
    connector_id = expect_stable_id(corroboration["connector_id"], f"{path}.connector_id")
    connector = next((item for item in profile["connectors"] if item["connector_id"] == connector_id), None)
    if connector is None:
        fail("connector is unavailable for the selected CMS adapter", f"{path}.connector_id")
    scoping_mechanism = expect_stable_id(corroboration["scoping_mechanism"], f"{path}.scoping_mechanism")
    if scoping_mechanism not in connector["scoping_mechanisms"]:
        fail(
            "connector scoping mechanism is not approved for the selected adapter",
            f"{path}.scoping_mechanism",
            details={"allowed": connector["scoping_mechanisms"]},
        )
    write_exclusion = expect_stable_id(corroboration["write_exclusion_mode"], f"{path}.write_exclusion_mode")
    if write_exclusion not in connector["write_exclusion_modes"]:
        fail("connector write exclusion is not approved for the selected adapter", f"{path}.write_exclusion_mode", details={"allowed": connector["write_exclusion_modes"]})
    operations = expect_string_list(corroboration["allowed_operations"], f"{path}.allowed_operations", nonempty=True)
    unapproved = sorted(set(operations) - set(connector["allowed_read_operations"]))
    if unapproved:
        fail("corroboration allowlist contains a non-approved or write-capable operation", f"{path}.allowed_operations", details=unapproved)
    return corroboration


def _cross_validate_coordinates(resolved: dict[str, Any], references: list[dict[str, Any]], target: dict[str, str] | None, path: str) -> None:
    if target is None:
        return
    adapter_id = resolved["adapter_id"]
    identity = resolved["identity_coordinates"]
    for index, reference in enumerate(references):
        coordinates = reference["coordinates"]
        ref_path = f"{path}.allowed_content_refs[{index}].coordinates"
        comparisons: list[tuple[str, str, str]] = []
        if adapter_id == "optimizely-saas-evergreen":
            comparisons.append(("locale", coordinates["locale"], target["locale"]))
        elif adapter_id.startswith("optimizely-paas-"):
            comparisons.append(("language", coordinates["language"], target["language"]))
        elif adapter_id == "contentstack-evergreen":
            comparisons.extend([("branch", identity["branch"], target["branch"]), ("locale", coordinates["locale"], target["locale"])])
            if "variant" in coordinates or "variant" in target:
                comparisons.append(("variant", coordinates.get("variant", ""), target.get("variant", "")))
        elif adapter_id == "sitecore-onprem-10x":
            comparisons.extend([("database", identity["database"], target["database"]), ("language", coordinates["language"], target["language"])])
        for field, left, right in comparisons:
            if left != right:
                fail("CMS content coordinates do not match the exact publication target", f"{ref_path}.{field}", details={"content": left, "target": right})


def validate_cms_contract(
    value: Any,
    *,
    allowed_origins: set[str],
    persona_ids: set[str],
    safety: dict[str, Any],
    environment_class: str,
    path: str = "$.contract.cms_authoring",
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    catalog = catalog or load_cms_catalog()
    contract = expect_object(value, path)
    expect_keys(contract, path, required={"platform", "cms_base_url", "actors", "workflow", "allowed_content_refs", "publication", "corroboration"})
    resolved = resolve_cms_profile(contract["platform"], f"{path}.platform", catalog=catalog)
    cms_base_url = expect_url(contract["cms_base_url"], f"{path}.cms_base_url")
    parsed_cms = urlsplit(cms_base_url)
    cms_origin = f"{parsed_cms.scheme}://{parsed_cms.netloc}".rstrip("/")
    if cms_origin not in allowed_origins:
        fail("cms_base_url origin must be present in allowed_origins", f"{path}.cms_base_url")
    actors = _validate_actors(contract["actors"], persona_ids, f"{path}.actors")
    workflow = _validate_workflow(contract["workflow"], actors, f"{path}.workflow")

    profile = resolved["profile"]
    content_shape = profile["content_coordinates"]
    references: list[dict[str, Any]] = []
    refs_by_id: dict[str, dict[str, Any]] = {}
    for ref_index, raw_ref in enumerate(expect_list(contract["allowed_content_refs"], f"{path}.allowed_content_refs", nonempty=True)):
        ref_path = f"{path}.allowed_content_refs[{ref_index}]"
        reference = expect_object(raw_ref, ref_path)
        expect_keys(reference, ref_path, required={"ref_id", "coordinates"}, optional={"related_ref_ids"})
        ref_id = expect_stable_id(reference["ref_id"], f"{ref_path}.ref_id")
        if ref_id in refs_by_id:
            fail("duplicate CMS content ref_id", f"{ref_path}.ref_id")
        _validate_exact_coordinates(reference["coordinates"], required=content_shape["required"], optional=content_shape["optional"], fixed=None, path=f"{ref_path}.coordinates")
        expect_id_list(reference.get("related_ref_ids", []), f"{ref_path}.related_ref_ids")
        refs_by_id[ref_id] = reference
        references.append(reference)
    for ref_id, reference in refs_by_id.items():
        related = set(reference.get("related_ref_ids", []))
        if ref_id in related:
            fail("CMS content reference cannot relate to itself", f"{path}.allowed_content_refs")
        unknown_related = sorted(related - set(refs_by_id))
        if unknown_related:
            fail("related CMS content must be explicitly allowlisted", f"{path}.allowed_content_refs", details={"ref_id": ref_id, "unknown": unknown_related})

    publication_path = f"{path}.publication"
    publication = expect_object(contract["publication"], publication_path)
    expect_keys(publication, publication_path, required={"boundary", "mode", "affected_ref_ids", "target", "restore_required"})
    boundary = expect_enum(publication["boundary"], f"{publication_path}.boundary", {"draft-only", "authorized-publish"})
    if environment_class != "production" and boundary != "authorized-publish":
        fail(
            "non-production CMS runs require the deterministic blanket publish-and-restore grant",
            f"{publication_path}.boundary",
        )
    mode = expect_enum(publication["mode"], f"{publication_path}.mode", set(profile["bundle_modes"]))
    affected_ref_ids = expect_id_list(publication["affected_ref_ids"], f"{publication_path}.affected_ref_ids", nonempty=True)
    unknown_affected = sorted(set(affected_ref_ids) - set(refs_by_id))
    if unknown_affected:
        fail("publication references non-allowlisted CMS content", f"{publication_path}.affected_ref_ids", details=unknown_affected)
    expanded_affected = set(affected_ref_ids)
    pending = list(affected_ref_ids)
    while pending:
        current = pending.pop()
        for related_ref in refs_by_id[current].get("related_ref_ids", []):
            if related_ref not in expanded_affected:
                expanded_affected.add(related_ref)
                pending.append(related_ref)
    if expanded_affected != set(affected_ref_ids):
        fail("publication must include every implicitly related CMS record", f"{publication_path}.affected_ref_ids", details={"missing": sorted(expanded_affected - set(affected_ref_ids))})
    if mode == "single-content" and len(affected_ref_ids) != 1:
        fail("single-content publication requires exactly one affected ref", f"{publication_path}.affected_ref_ids")
    if mode == "explicit-bundle" and len(affected_ref_ids) < 2:
        fail("explicit-bundle publication requires at least two affected refs", f"{publication_path}.affected_ref_ids")
    if not expect_bool(publication["restore_required"], f"{publication_path}.restore_required"):
        fail("all v7 CMS mutations require restoration", f"{publication_path}.restore_required")
    target: dict[str, str] | None = None
    if boundary == "draft-only":
        if publication["target"] is not None:
            fail("draft-only CMS coverage must not declare a publication target", f"{publication_path}.target")
    else:
        target_shape = profile["publish_target"]
        target = _validate_exact_coordinates(publication["target"], required=target_shape["required"], optional=target_shape["optional"], fixed=target_shape["fixed"], path=f"{publication_path}.target")
        allowed_hostnames = {
            urlsplit(origin).netloc.lower()
            for origin in allowed_origins
        }
        for hostname_field in ("application_hostname", "site_hostname", "hostname"):
            if hostname_field not in target:
                continue
            hostname = target[hostname_field].lower()
            parsed_hostname = urlsplit(f"//{hostname}")
            if parsed_hostname.netloc != hostname or parsed_hostname.path or hostname not in allowed_hostnames:
                fail(
                    "CMS publication hostname must match an allowed target origin",
                    f"{publication_path}.target.{hostname_field}",
                    details={"allowed": sorted(allowed_hostnames)},
                )
        if safety["mutation_policy"] != "authorized-consequential":
            fail("authorized CMS publication requires consequential mutation authorization", publication_path)
        if safety.get("authorization_source") != CMS_BLANKET_PUBLISH_AUTHORIZATION:
            fail(
                "authorized CMS publication must use the deterministic non-production blanket grant",
                "$.contract.safety.authorization_source",
                details={"expected": CMS_BLANKET_PUBLISH_AUTHORIZATION},
            )
        if environment_class == "production":
            fail("CMS publication coverage is restricted to non-production targets", publication_path)
        if safety["cleanup"] != "required":
            fail("authorized CMS publication requires required cleanup", publication_path)
    missing_forbidden = sorted(CMS_FORBIDDEN_OPERATIONS - set(safety["forbidden_actions"]))
    if missing_forbidden:
        fail("CMS plans must explicitly forbid destructive and broad publication operations", "$.contract.safety.forbidden_actions", details=missing_forbidden)
    corroboration = _validate_corroboration(contract["corroboration"], profile, f"{path}.corroboration")
    _cross_validate_coordinates(resolved, references, target, path)
    if has_secret(contract):
        fail("CMS contract contains a secret-like value", path)
    return {
        **resolved,
        "actors": actors,
        "workflow": workflow,
        "allowed_content_refs": references,
        "allowed_ref_ids": set(refs_by_id),
        "publication": publication,
        "corroboration": corroboration,
    }


def validate_cms_case(case: dict[str, Any], cms: dict[str, Any], *, persona: str, path: str) -> dict[str, Any]:
    case_kind = expect_enum(case.get("cms_case_kind"), f"{path}.cms_case_kind", CMS_CASE_KINDS)
    roles = expect_string_list(case.get("cms_actor_roles"), f"{path}.cms_actor_roles", nonempty=True)
    for index, role in enumerate(roles):
        expect_enum(role, f"{path}.cms_actor_roles[{index}]", CMS_ACTOR_ROLES)
        if role != "author" and cms["actors"].get(role) is None:
            fail("CMS case references an undeclared actor role", f"{path}.cms_actor_roles[{index}]")
    if roles[0] != "author":
        fail("CMS actor order must begin with author", f"{path}.cms_actor_roles")
    expected_role_order = [role for role in _CMS_ACTOR_ROLE_ORDER if role in roles]
    if roles != expected_role_order:
        fail(
            "CMS actor roles must be unique and ordered author, reviewer, publisher",
            f"{path}.cms_actor_roles",
        )
    if persona != cms["actors"]["author"]:
        fail("cms-authoring coverage must use the declared author persona", f"{path}.variants.persona")
    if case_kind == "workflow-transition" and (cms["workflow"]["mode"] != "configured" or "reviewer" not in roles):
        fail("workflow-transition coverage requires configured workflow and reviewer actor", path)
    if case_kind == "publish-propagation":
        if cms["publication"]["boundary"] != "authorized-publish":
            fail("publish-propagation coverage requires an authorized publish boundary", path)
        if "publisher" not in roles:
            fail("publish-propagation coverage requires the publisher actor role", f"{path}.cms_actor_roles")
        if cms["workflow"]["mode"] == "configured" and "reviewer" not in roles:
            fail("configured publish workflow requires the reviewer actor role", f"{path}.cms_actor_roles")
    return {"case_kind": case_kind, "actor_roles": roles}


def _phase_machine(cms: dict[str, Any], case_kind: str, catalog: dict[str, Any]) -> list[str]:
    if case_kind != "publish-propagation":
        return list(catalog["phase_machines"]["draft-only"])
    phases = list(catalog["phase_machines"]["authorized-publish"])
    if cms["workflow"]["mode"] == "none":
        phases.remove("optional-review-complete")
    return phases


def project_cms_contract(
    contract: dict[str, Any],
    case_kinds: list[str],
    actor_roles: list[str],
) -> dict[str, Any]:
    catalog = load_cms_catalog()
    resolved = resolve_cms_profile(contract["platform"], catalog=catalog)
    corroboration = contract["corroboration"]
    projected_corroboration = {"mode": corroboration["mode"]}
    if corroboration["mode"] == "optional-read-only":
        projected_corroboration.update({key: corroboration[key] for key in ("connection_ref", "connector_id", "scoping_mechanism", "write_exclusion_mode", "allowed_operations")})
        projected_corroboration["allowed_operations"] = sorted(projected_corroboration["allowed_operations"])
    cms_for_phases = {"workflow": contract["workflow"]}
    referenced_roles = set(actor_roles)
    projected_actors = {
        role: contract["actors"][role]
        for role in _CMS_ACTOR_ROLE_ORDER
        if role in referenced_roles
    }
    roles_by_persona: dict[str, list[str]] = {}
    for role, persona_id in projected_actors.items():
        roles_by_persona.setdefault(persona_id, []).append(role)
    projection = {
        "adapter_id": resolved["adapter_id"],
        "profile_digest": resolved["profile_digest"],
        "platform": {
            "product": resolved["canonical_product"],
            "version": resolved["version"],
            "version_family": resolved["version_family"],
            "release_marker": resolved["release_marker"],
            "authoring_surface": resolved["authoring_surface"],
            "identity_coordinates": resolved["identity_coordinates"],
            "identity_evidence": resolved["identity_evidence"],
        },
        "cms_base_url": contract["cms_base_url"],
        "actors": projected_actors,
        "browser_context_policy": {
            "mode": "persona-isolated",
            "requires_separate_contexts": len(roles_by_persona) > 1,
            "contexts": [
                {
                    "persona_id": persona_id,
                    "actor_roles": roles_by_persona[persona_id],
                }
                for persona_id in sorted(roles_by_persona)
            ],
        },
        "workflow": contract["workflow"],
        "allowed_content_refs": sorted(contract["allowed_content_refs"], key=lambda item: item["ref_id"]),
        "publication": contract["publication"],
        "corroboration": projected_corroboration,
        "allowed_blocker_kinds": sorted(CMS_BLOCKER_KINDS),
        "forbidden_operations": sorted(catalog["forbidden_operations"]),
        "phase_machine_by_case_kind": {case_kind: _phase_machine(cms_for_phases, case_kind, catalog) for case_kind in sorted(set(case_kinds))},
        "tenant_preflight": {
            "must_match_before_mutation": True,
            "identity_coordinates": resolved["identity_coordinates"],
            "version": resolved["version"],
            "release_marker": resolved["release_marker"],
            "authoring_surface": resolved["authoring_surface"],
        },
    }
    if contract["publication"]["boundary"] == "authorized-publish":
        projection["publication_grant"] = {
            "mode": "blanket-nonproduction-publish-and-restore",
            "authorization_source": CMS_BLANKET_PUBLISH_AUTHORIZATION,
            "prompt_required": False,
            "activation": "case-phase-machine-only",
        }
        projection["publish_wait_policy"] = catalog["publish_wait_policy"]
    return projection


def _parse_timestamp(value: str, path: str) -> datetime:
    if not RFC3339_RE.fullmatch(value):
        fail("expected an RFC 3339 timestamp", path)
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        fail("expected an RFC 3339 timestamp", path)


def _expected_actor_role(phase: str) -> str:
    if phase == "optional-review-complete":
        return "reviewer"
    if phase in {"publish-submitted", "publish-complete", "restore-publish-complete"}:
        return "publisher"
    return "author"


def _actor_persona(cms: dict[str, Any], role: str) -> str:
    persona = cms["actors"].get(role)
    if persona is None and role == "publisher":
        persona = cms["actors"]["author"]
    assert isinstance(persona, str)
    return persona


def _validate_publish_job(
    value: Any,
    *,
    expected_statuses: set[str],
    expected_target: dict[str, str],
    path: str,
) -> dict[str, Any]:
    job = expect_object(value, path)
    expect_keys(job, path, required={"job_id", "status", "target", "mode", "scope"})
    expect_string(job["job_id"], f"{path}.job_id")
    if job["status"] not in expected_statuses:
        fail(
            "publish job status does not match its lifecycle phase",
            f"{path}.status",
            details={"expected": sorted(expected_statuses)},
        )
    if canonical_json(expect_object(job["target"], f"{path}.target")) != canonical_json(expected_target):
        fail("publish job target does not match the exact authorized target", f"{path}.target")
    if expect_stable_id(job["mode"], f"{path}.mode") != "immediate":
        fail("scheduled publishing is forbidden", f"{path}.mode")
    if expect_stable_id(job["scope"], f"{path}.scope") != "content":
        fail("site-wide and full-republish scopes are forbidden", f"{path}.scope")
    return job


def validate_cms_execution_trace(
    execution: dict[str, Any],
    planned_case: dict[str, Any],
    plan: dict[str, Any],
    execution_evidence: dict[str, dict[str, Any]],
    path: str,
) -> dict[str, Any] | None:
    trace = execution.get("cms_trace")
    if planned_case["owner"] != "cms-authoring":
        if trace is not None:
            fail("cms_trace is allowed only for cms-authoring coverage", f"{path}.cms_trace")
        if "cms_blocker_kind" in execution:
            fail("cms_blocker_kind is allowed only for cms-authoring coverage", f"{path}.cms_blocker_kind")
        return None
    blocker_kind = execution.get("cms_blocker_kind")
    if execution["status"] == "blocked":
        if blocker_kind == "publication-authorization-missing":
            fail(
                "publication authorization is already supplied by the non-production blanket grant",
                f"{path}.cms_blocker_kind",
            )
        if blocker_kind == "publish-pending":
            fail("a pending publish is a wait state, not a CMS blocker", f"{path}.cms_blocker_kind")
        blocker_kind = expect_enum(blocker_kind, f"{path}.cms_blocker_kind", CMS_BLOCKER_KINDS)
    elif blocker_kind is not None:
        fail("cms_blocker_kind is allowed only on blocked CMS executions", f"{path}.cms_blocker_kind")
    if trace is None:
        if execution["status"] != "blocked":
            fail("completed CMS execution requires cms_trace", path)
        if blocker_kind in {"terminal-publish-failure", "restoration-failure"}:
            fail("publication and restoration blockers require a truthful cms_trace", f"{path}.cms_trace")
        return None
    catalog = load_cms_catalog()
    contract = plan["contract"]["cms_authoring"]
    resolved = resolve_cms_profile(contract["platform"], catalog=catalog)
    cms = {
        "actors": {role: contract["actors"].get(role) for role in ("author", "reviewer", "publisher")},
        "workflow": contract["workflow"],
        "publication": contract["publication"],
    }
    trace_path = f"{path}.cms_trace"
    trace = expect_object(trace, trace_path)
    expect_keys(trace, trace_path, required={"adapter_id", "refs"})
    if trace["adapter_id"] != resolved["adapter_id"]:
        fail("cms_trace adapter_id does not match the resolved CMS adapter", f"{trace_path}.adapter_id")
    expected_phases = _phase_machine(cms, planned_case["cms_case_kind"], catalog)
    affected_ref_ids = set(contract["publication"]["affected_ref_ids"])
    trace_refs: set[str] = set()
    summaries: list[dict[str, Any]] = []
    for ref_index, raw_ref_trace in enumerate(expect_list(trace["refs"], f"{trace_path}.refs", nonempty=True)):
        ref_path = f"{trace_path}.refs[{ref_index}]"
        ref_trace = expect_object(raw_ref_trace, ref_path)
        expect_keys(ref_trace, ref_path, required={"ref_id", "last_phase", "events"})
        ref_id = expect_stable_id(ref_trace["ref_id"], f"{ref_path}.ref_id")
        if ref_id in trace_refs:
            fail("duplicate CMS trace ref_id", f"{ref_path}.ref_id")
        trace_refs.add(ref_id)
        if ref_id not in affected_ref_ids:
            fail("cms_trace references content outside the publication boundary", f"{ref_path}.ref_id")
        events = expect_list(ref_trace["events"], f"{ref_path}.events", nonempty=True)
        if len(events) > len(expected_phases):
            fail("cms_trace contains more phases than the applicable state machine", f"{ref_path}.events")
        phases: list[str] = []
        timestamps: list[datetime] = []
        event_by_phase: dict[str, dict[str, Any]] = {}
        destructive_evidence: dict[str, set[str]] = {}
        first_publish_job_id: str | None = None
        terminal_failure_phase: str | None = None
        for event_index, raw_event in enumerate(events):
            event_path = f"{ref_path}.events[{event_index}]"
            event = expect_object(raw_event, event_path)
            expect_keys(event, event_path, required={"phase", "actor_role", "persona_id", "occurred_at", "revision_id", "value_digest", "evidence_ids"}, optional={"publish_job"})
            phase = expect_string(event["phase"], f"{event_path}.phase")
            if phase != expected_phases[event_index]:
                fail("cms_trace phases must be a strict prefix of the applicable state machine", f"{event_path}.phase", details={"expected": expected_phases[event_index], "received": phase})
            phases.append(phase)
            event_by_phase[phase] = event
            actor_role = expect_enum(event["actor_role"], f"{event_path}.actor_role", CMS_ACTOR_ROLES)
            expected_role = _expected_actor_role(phase)
            if actor_role != expected_role:
                fail("cms_trace phase uses the wrong actor role", f"{event_path}.actor_role", details={"expected": expected_role})
            if actor_role not in planned_case["cms_actor_roles"]:
                fail("cms_trace uses an actor role absent from planned coverage", f"{event_path}.actor_role")
            persona_id = expect_stable_id(event["persona_id"], f"{event_path}.persona_id")
            if persona_id != _actor_persona(cms, actor_role):
                fail("cms_trace persona does not match the declared actor", f"{event_path}.persona_id")
            timestamps.append(_parse_timestamp(expect_string(event["occurred_at"], f"{event_path}.occurred_at"), f"{event_path}.occurred_at"))
            expect_string(event["revision_id"], f"{event_path}.revision_id")
            expect_digest(event["value_digest"], f"{event_path}.value_digest")
            evidence_ids = expect_id_list(event["evidence_ids"], f"{event_path}.evidence_ids", nonempty=True)
            if phase != "cleanup-complete":
                unknown = sorted(set(evidence_ids) - set(execution_evidence))
                if unknown:
                    fail("CMS phase evidence must belong to its execution", f"{event_path}.evidence_ids", details=unknown)
            if phase in {"criterion-observed", "changed-render-verified", "restored-render-verified"} and not any(
                evidence_id in execution_evidence and execution_evidence[evidence_id]["kind"] in {"ui", "screenshot", "video"}
                for evidence_id in evidence_ids
            ):
                fail("CMS observation phase requires direct browser evidence", f"{event_path}.evidence_ids")
            if phase in {"draft-mutated", "publish-submitted", "original-restored", "restore-publish-complete", "draft-discarded/original-restored"}:
                destructive_evidence[phase] = set(evidence_ids)
            if phase == "publish-submitted":
                job = _validate_publish_job(
                    event.get("publish_job"),
                    expected_statuses={"submitted"},
                    expected_target=contract["publication"]["target"],
                    path=f"{event_path}.publish_job",
                )
                first_publish_job_id = job["job_id"]
            elif phase == "publish-complete":
                allowed_statuses = {catalog["publish_wait_policy"]["continue_status"]}
                if execution["status"] == "blocked":
                    allowed_statuses.update(catalog["publish_wait_policy"]["failure_statuses"])
                job = _validate_publish_job(
                    event.get("publish_job"),
                    expected_statuses=allowed_statuses,
                    expected_target=contract["publication"]["target"],
                    path=f"{event_path}.publish_job",
                )
                if job["job_id"] != first_publish_job_id:
                    fail("publish completion must bind the submitted job", f"{event_path}.publish_job.job_id")
                if job["status"] != catalog["publish_wait_policy"]["continue_status"]:
                    terminal_failure_phase = phase
            elif phase == "restore-publish-complete":
                allowed_statuses = {catalog["publish_wait_policy"]["continue_status"]}
                if execution["status"] == "blocked":
                    allowed_statuses.update(catalog["publish_wait_policy"]["failure_statuses"])
                job = _validate_publish_job(
                    event.get("publish_job"),
                    expected_statuses=allowed_statuses,
                    expected_target=contract["publication"]["target"],
                    path=f"{event_path}.publish_job",
                )
                if job["job_id"] == first_publish_job_id:
                    fail("restore publication requires a distinct publish job", f"{event_path}.publish_job.job_id")
                if job["status"] != catalog["publish_wait_policy"]["continue_status"]:
                    terminal_failure_phase = phase
            elif "publish_job" in event:
                fail("publish_job is allowed only on publication phases", f"{event_path}.publish_job")
        if any(left >= right for left, right in zip(timestamps, timestamps[1:])):
            fail("cms_trace timestamps must be strictly increasing", f"{ref_path}.events")
        last_phase = expect_string(ref_trace["last_phase"], f"{ref_path}.last_phase")
        if last_phase != phases[-1]:
            fail("cms_trace last_phase must equal its final recorded event", f"{ref_path}.last_phase")
        if execution["status"] == "blocked" and last_phase == "publish-submitted":
            fail(
                "a submitted or pending publish is a wait state, not a terminal blocker",
                f"{ref_path}.last_phase",
            )
        if terminal_failure_phase is not None and last_phase != terminal_failure_phase:
            fail(
                "CMS execution cannot continue after a terminal publish failure",
                f"{ref_path}.events",
            )
        for phase, ids in destructive_evidence.items():
            other_ids = set().union(*(values for name, values in destructive_evidence.items() if name != phase))
            reused = sorted(ids & other_ids)
            if reused:
                fail("destructive CMS phases require distinct evidence", f"{ref_path}.events", details=reused)
        original = event_by_phase.get("original-captured")
        changed = event_by_phase.get("draft-mutated")
        if original and changed and original["value_digest"] == changed["value_digest"]:
            fail("CMS changed-value digest must differ from the original", f"{ref_path}.events")
        restored = event_by_phase.get("original-restored") or event_by_phase.get("draft-discarded/original-restored")
        if original and restored and original["value_digest"] != restored["value_digest"]:
            fail("CMS restored-value digest must equal the original", f"{ref_path}.events")
        if original and changed:
            for phase in (
                "draft-mutated",
                "criterion-observed",
                "optional-review-complete",
                "publish-submitted",
                "publish-complete",
                "changed-render-verified",
            ):
                event = event_by_phase.get(phase)
                if event is not None and event["value_digest"] != changed["value_digest"]:
                    fail(
                        "CMS changed-state phases must retain the changed-value digest",
                        f"{ref_path}.events",
                        details={"phase": phase},
                    )
            for phase in (
                "original-restored",
                "draft-discarded/original-restored",
                "restore-publish-complete",
                "restored-render-verified",
                "cleanup-complete",
            ):
                event = event_by_phase.get(phase)
                if event is not None and event["value_digest"] != original["value_digest"]:
                    fail(
                        "CMS restored-state phases must retain the original-value digest",
                        f"{ref_path}.events",
                        details={"phase": phase},
                    )
        complete = phases == expected_phases
        if execution["status"] != "blocked" and not complete:
            fail("successful CMS execution must complete its entire phase machine", ref_path)
        summaries.append({
            "ref_id": ref_id,
            "last_phase": last_phase,
            "complete": complete,
            "mutated": "draft-mutated" in event_by_phase,
            "restored": restored is not None,
            "cleanup_evidence_ids": event_by_phase.get("cleanup-complete", {}).get("evidence_ids", []),
        })
    if trace_refs != affected_ref_ids:
        fail("cms_trace must cover every direct and implicit affected record", f"{trace_path}.refs", details={"expected": sorted(affected_ref_ids), "received": sorted(trace_refs)})
    return {"adapter_id": resolved["adapter_id"], "refs": summaries}


def validate_cms_cleanup(traces: list[dict[str, Any]], cleanup: dict[str, Any], path: str) -> None:
    cleanup_evidence_ids = {item["evidence_id"] for item in cleanup["evidence"]}
    for trace in traces:
        for reference in trace["refs"]:
            unknown = set(reference["cleanup_evidence_ids"]) - cleanup_evidence_ids
            if unknown:
                fail("CMS cleanup evidence must belong to handoff cleanup", f"{path}.cleanup.evidence", details=sorted(unknown))
            if reference["complete"] and cleanup["status"] != "completed":
                fail("complete CMS lifecycle requires completed cleanup", f"{path}.cleanup")
            if not reference["complete"] and reference["mutated"] and not reference["restored"] and cleanup["status"] not in {"blocked", "pending"}:
                fail("an unrestored CMS mutation must leave cleanup blocked or pending", f"{path}.cleanup.status")


def cms_legacy_finding_identity(identity: dict[str, Any]) -> dict[str, Any]:
    legacy = dict(identity)
    legacy.pop("cms_adapter_id", None)
    return legacy


def validate_cms_certificate(value: Any, catalog: dict[str, Any] | None = None, path: str = "cms-certificate:$") -> dict[str, Any]:
    catalog = catalog or load_cms_catalog()
    certificate = expect_object(value, path)
    expect_keys(
        certificate,
        path,
        required={"schema_version", "kind", "adapter_id", "profile_digest", "version_family", "exact_version", "release_marker", "exercised_surfaces", "certified_at", "environment_class", "plan_digest", "handoff_digest", "evidence_digest", "content_digest"},
    )
    if certificate["schema_version"] != CMS_CERTIFICATE_SCHEMA_VERSION:
        fail(f"schema_version must be {CMS_CERTIFICATE_SCHEMA_VERSION}", f"{path}.schema_version")
    if certificate["kind"] != "cms-certification":
        fail("kind must be cms-certification", f"{path}.kind")
    adapter_id = expect_stable_id(certificate["adapter_id"], f"{path}.adapter_id")
    profile = next((item for item in catalog["profiles"] if item["adapter_id"] == adapter_id), None)
    if profile is None:
        fail("certificate references an unknown CMS adapter", f"{path}.adapter_id")
    if certificate["profile_digest"] != cms_profile_digest(profile):
        fail("certificate profile digest is stale or invalid", f"{path}.profile_digest")
    if certificate["version_family"] != profile["version_family"]:
        fail("certificate version family does not match its profile", f"{path}.version_family")
    exact_version = expect_string(certificate["exact_version"], f"{path}.exact_version")
    if not re.fullmatch(profile["version_pattern"], exact_version):
        fail("certificate exact version is unsupported by its profile", f"{path}.exact_version")
    expect_string(certificate["release_marker"], f"{path}.release_marker")
    surfaces = expect_id_list(certificate["exercised_surfaces"], f"{path}.exercised_surfaces", nonempty=True)
    if set(surfaces) - set(profile["surfaces"]):
        fail("certificate contains unsupported authoring surfaces", f"{path}.exercised_surfaces")
    _parse_timestamp(expect_string(certificate["certified_at"], f"{path}.certified_at"), f"{path}.certified_at")
    expect_enum(certificate["environment_class"], f"{path}.environment_class", {"local", "development", "test", "staging"})
    for field in ("plan_digest", "handoff_digest", "evidence_digest"):
        expect_digest(certificate[field], f"{path}.{field}")
    verify_artifact_seal(certificate, path)
    if has_secret(certificate):
        fail("CMS certificate contains a secret-like value", path)
    return certificate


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
