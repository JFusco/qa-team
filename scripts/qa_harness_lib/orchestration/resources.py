"""Browser resource identity and deterministic assignment serialization."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from ..core import (
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
)

__all__ = [
    "derive_assignment_lock_keys",
    "validate_browser_resources",
    "validate_serialization_locks",
]


def _validate_origin(value: str, path: str) -> str:
    origin = expect_string(value, path).rstrip("/")
    parsed = urlsplit(origin)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.netloc
        or parsed.path
        or parsed.query
        or parsed.fragment
        or parsed.username
        or parsed.password
    ):
        fail("expected an http(s) origin without credentials, path, query, or fragment", path)
    return origin


def validate_browser_resources(
    value: Any, path: str = "browser_resources"
) -> dict[str, dict[str, Any]]:
    """Validate stable resource IDs and exact browser/tab coordinates."""

    resources: dict[str, dict[str, Any]] = {}
    coordinates: set[tuple[str, str]] = set()
    for index, raw in enumerate(expect_list(value, path, nonempty=True)):
        item_path = f"{path}[{index}]"
        resource = expect_object(raw, item_path)
        expect_keys(
            resource,
            item_path,
            required={
                "resource_id",
                "browser_id",
                "tab_id",
                "authentication_state_id",
                "allowed_origins",
                "capture_capability",
            },
        )
        resource_id = expect_stable_id(resource["resource_id"], f"{item_path}.resource_id")
        if resource_id in resources:
            fail("duplicate browser resource_id", f"{item_path}.resource_id")
        browser_id = expect_string(resource["browser_id"], f"{item_path}.browser_id")
        tab_id = expect_string(resource["tab_id"], f"{item_path}.tab_id")
        coordinate = (browser_id, tab_id)
        if coordinate in coordinates:
            fail("browser_id and tab_id must identify exactly one resource", item_path)
        coordinates.add(coordinate)
        expect_stable_id(
            resource["authentication_state_id"],
            f"{item_path}.authentication_state_id",
        )
        origins = expect_string_list(
            resource["allowed_origins"], f"{item_path}.allowed_origins", nonempty=True
        )
        normalized = [
            _validate_origin(origin, f"{item_path}.allowed_origins[{origin_index}]")
            for origin_index, origin in enumerate(origins)
        ]
        if len(set(normalized)) != len(normalized):
            fail("allowed origins must be unique after normalization", f"{item_path}.allowed_origins")
        expect_enum(
            resource["capture_capability"],
            f"{item_path}.capture_capability",
            {"available", "unavailable", "unknown"},
        )
        resources[resource_id] = resource
    return resources


def derive_assignment_lock_keys(
    assignment: dict[str, Any], resources: dict[str, dict[str, Any]]
) -> tuple[str, ...]:
    """Return canonical lock keys for one validated assignment binding."""

    resource = resources[assignment["browser_resource_id"]]
    keys = {
        f"tab:{resource['browser_id']}:{resource['tab_id']}",
        f"authenticated-state:{assignment['authentication_state_id']}",
        *(f"mutable-record:{key}" for key in assignment["mutation_keys"]),
        *(f"namespace:{key}" for key in assignment["namespace_keys"]),
    }
    return tuple(sorted(keys))


def _validate_assignment(
    raw: Any,
    resources: dict[str, dict[str, Any]],
    path: str,
) -> dict[str, Any]:
    assignment = expect_object(raw, path)
    expect_keys(
        assignment,
        path,
        required={
            "assignment_id",
            "attempt_lineage_id",
            "browser_resource_id",
            "authentication_state_id",
            "mutation_keys",
            "namespace_keys",
            "depends_on_assignment_ids",
            "execution_wave",
        },
    )
    expect_stable_id(assignment["assignment_id"], f"{path}.assignment_id")
    expect_stable_id(assignment["attempt_lineage_id"], f"{path}.attempt_lineage_id")
    resource_id = expect_stable_id(
        assignment["browser_resource_id"], f"{path}.browser_resource_id"
    )
    resource = resources.get(resource_id)
    if resource is None:
        fail("assignment references an unknown browser resource", f"{path}.browser_resource_id")
    authentication_state_id = expect_stable_id(
        assignment["authentication_state_id"], f"{path}.authentication_state_id"
    )
    if authentication_state_id != resource["authentication_state_id"]:
        fail(
            "assignment authentication state must match its browser resource",
            f"{path}.authentication_state_id",
        )
    expect_id_list(assignment["mutation_keys"], f"{path}.mutation_keys")
    expect_id_list(assignment["namespace_keys"], f"{path}.namespace_keys")
    expect_id_list(
        assignment["depends_on_assignment_ids"], f"{path}.depends_on_assignment_ids"
    )
    expect_int(assignment["execution_wave"], f"{path}.execution_wave", minimum=0)
    return assignment


def validate_serialization_locks(
    value: Any,
    resources: dict[str, dict[str, Any]] | list[dict[str, Any]],
    path: str = "assignment_locks",
) -> list[dict[str, Any]]:
    """Reject concurrent assignments that share tab, auth, record, or namespace state."""

    resource_map = (
        resources
        if isinstance(resources, dict)
        else validate_browser_resources(resources, "browser_resources")
    )
    assignments = [
        _validate_assignment(raw, resource_map, f"{path}[{index}]")
        for index, raw in enumerate(expect_list(value, path, nonempty=True))
    ]
    by_id: dict[str, dict[str, Any]] = {}
    lineages: set[str] = set()
    for index, assignment in enumerate(assignments):
        assignment_id = assignment["assignment_id"]
        if assignment_id in by_id:
            fail("duplicate assignment_id", f"{path}[{index}].assignment_id")
        lineage_id = assignment["attempt_lineage_id"]
        if lineage_id in lineages:
            fail("each assignment requires one unique attempt lineage", f"{path}[{index}].attempt_lineage_id")
        lineages.add(lineage_id)
        by_id[assignment_id] = assignment
    for assignment in assignments:
        for dependency_id in assignment["depends_on_assignment_ids"]:
            dependency = by_id.get(dependency_id)
            if dependency is None:
                fail(
                    "dependency references an unknown assignment",
                    f"{path}.{assignment['assignment_id']}.depends_on_assignment_ids",
                )
            if dependency["execution_wave"] >= assignment["execution_wave"]:
                fail(
                    "dependent assignments must run in a later execution wave",
                    f"{path}.{assignment['assignment_id']}.execution_wave",
                )
    held_by_wave: dict[int, dict[str, str]] = {}
    for assignment in sorted(assignments, key=lambda item: (item["execution_wave"], item["assignment_id"])):
        wave = assignment["execution_wave"]
        held = held_by_wave.setdefault(wave, {})
        for lock_key in derive_assignment_lock_keys(assignment, resource_map):
            conflicting = held.get(lock_key)
            if conflicting is not None:
                fail(
                    "assignments sharing browser or mutable state must be serialized",
                    f"{path}.{assignment['assignment_id']}.execution_wave",
                    details={"lock_key": lock_key, "conflicting_assignment_id": conflicting},
                )
            held[lock_key] = assignment["assignment_id"]
    return assignments
