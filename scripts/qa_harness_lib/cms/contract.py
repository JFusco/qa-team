"""CMS authoring contract and specialist-packet projection."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from ..core import (
    expect_bool,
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
)
from .catalog import (
    CMS_ACTOR_ROLES,
    CMS_BLANKET_PUBLISH_AUTHORIZATION,
    CMS_BLOCKER_KINDS,
    CMS_CASE_KINDS,
    CMS_FORBIDDEN_OPERATIONS,
    _CMS_ACTOR_ROLE_ORDER,
    _phase_machine,
    _validate_exact_coordinates,
    load_cms_catalog,
    resolve_cms_profile,
)

__all__ = [
    "cms_legacy_finding_identity",
    "project_cms_contract",
    "validate_cms_case",
    "validate_cms_contract",
]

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
        target = _validate_exact_coordinates(
            publication["target"],
            required=target_shape["required"],
            optional=target_shape["optional"],
            fixed=target_shape["fixed"],
            path=f"{publication_path}.target",
        )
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

def cms_legacy_finding_identity(identity: dict[str, Any]) -> dict[str, Any]:
    legacy = dict(identity)
    legacy.pop("cms_adapter_id", None)
    return legacy
