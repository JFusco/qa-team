"""CMS adapter catalog, identity resolution, and certification validation."""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from ..core import (
    RFC3339_RE,
    digest,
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
    "cms_profile_digest",
    "load_cms_catalog",
    "resolve_cms_profile",
    "validate_cms_catalog",
    "validate_cms_certificate",
]

CMS_CATALOG_VERSION = "cms-catalog/v1"
CMS_CERTIFICATE_SCHEMA_VERSION = "cms-certification/v1"
CMS_CATALOG_PATH = Path(__file__).with_name("catalog.json")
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
        fail(
            "platform identity evidence must cover product, version, release marker, and authoring surface",
            f"{path}.identity_evidence",
            details={"missing": sorted(CMS_IDENTITY_FIELDS - observed_fields)},
        )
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

def _phase_machine(cms: dict[str, Any], case_kind: str, catalog: dict[str, Any]) -> list[str]:
    if case_kind != "publish-propagation":
        return list(catalog["phase_machines"]["draft-only"])
    phases = list(catalog["phase_machines"]["authorized-publish"])
    if cms["workflow"]["mode"] == "none":
        phases.remove("optional-review-complete")
    return phases

def _parse_timestamp(value: str, path: str) -> datetime:
    if not RFC3339_RE.fullmatch(value):
        fail("expected an RFC 3339 timestamp", path)
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        fail("expected an RFC 3339 timestamp", path)

def validate_cms_certificate(value: Any, catalog: dict[str, Any] | None = None, path: str = "cms-certificate:$") -> dict[str, Any]:
    catalog = catalog or load_cms_catalog()
    certificate = expect_object(value, path)
    expect_keys(
        certificate,
        path,
        required={
            "schema_version",
            "kind",
            "adapter_id",
            "profile_digest",
            "version_family",
            "exact_version",
            "release_marker",
            "exercised_surfaces",
            "certified_at",
            "environment_class",
            "plan_digest",
            "handoff_digest",
            "evidence_digest",
            "content_digest",
        },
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
