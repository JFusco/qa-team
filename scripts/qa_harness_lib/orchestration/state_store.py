"""Locked compare-and-swap storage for the authoritative orchestration snapshot."""
from __future__ import annotations

import copy
import os
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    expect_digest,
    expect_int,
    expect_stable_id,
    read_json,
    seal_artifact,
)
from .contract import validate_orchestration_state
from .lanes import (
    assignment_lane_authority_digest,
    validate_assignment_lane,
)

try:
    import fcntl
except ImportError:  # pragma: no cover - exercised through an explicit test double.
    fcntl = None

__all__ = ["OrchestrationMutation", "OrchestrationStore"]


StateValidator = Callable[[Any], dict[str, Any]]


@dataclass(frozen=True)
class OrchestrationMutation:
    """One proposed snapshot plus immutable materializations written before it."""

    state: dict[str, Any]
    sidecars: tuple[tuple[Path, dict[str, Any]], ...] = ()


class OrchestrationStore:
    """Authoritative run-local state protected by mandatory interprocess locking."""

    _LANE_DYNAMIC_FIELDS = {
        "assignment_lanes",
        "claim_history",
        "attempt_lineages",
        "browser_calls",
        "attachment_leases",
        "browser_bindings",
        "blockers",
    }

    def __init__(
        self,
        run_dir: str | os.PathLike[str],
        *,
        validator: StateValidator | None = None,
    ) -> None:
        root = Path(run_dir)
        if not root.is_absolute() or root == Path(root.anchor):
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_RUN_DIR_INVALID",
                "run_dir must be an absolute, non-root path",
            )
        if root.is_symlink():
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_STORAGE_UNSAFE",
                "run directory must not be a symlink",
            )
        self.requested_run_dir = root
        self.run_dir = root.resolve()
        self.directory = self.run_dir / "orchestration"
        self.state_path = self.directory / "state.json"
        self.lock_path = self.directory / ".state.lock"
        self.validator = validator or (
            lambda value: validate_orchestration_state(value, allow_open_final=True)
        )

    def _assert_managed_path_safe(self, path: Path, label: str) -> None:
        try:
            path.relative_to(self.run_dir)
        except ValueError as exc:
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_STORAGE_UNSAFE",
                f"managed orchestration path escapes its run: {label}",
            ) from exc
        current = path
        while current != self.run_dir:
            if current.is_symlink():
                raise HarnessError(
                    EXIT_VALIDATION,
                    "ORCHESTRATION_STORAGE_UNSAFE",
                    f"managed orchestration path must not be a symlink: {label}",
                )
            current = current.parent
        if self.run_dir.is_symlink():
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_STORAGE_UNSAFE",
                "run directory must not be a symlink",
            )

    def _assert_storage_tree_safe(self) -> None:
        for path, label in (
            (self.directory, "orchestration"),
            (self.state_path, "orchestration/state.json"),
            (self.lock_path, "orchestration/.state.lock"),
        ):
            self._assert_managed_path_safe(path, label)

    @contextmanager
    def lock(self, *, required: bool = False) -> Iterator[None]:
        if fcntl is None:
            if required:
                raise HarnessError(
                    EXIT_VALIDATION,
                    "ORCHESTRATION_LOCK_UNAVAILABLE",
                    "orchestration mutation requires an interprocess file lock",
                )
            yield
            return
        self._assert_storage_tree_safe()
        self.directory.mkdir(parents=True, exist_ok=True)
        self._assert_storage_tree_safe()
        with self.lock_path.open("a+b") as handle:
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            except (AttributeError, OSError) as exc:
                if required:
                    raise HarnessError(
                        EXIT_VALIDATION,
                        "ORCHESTRATION_LOCK_UNAVAILABLE",
                        "orchestration mutation requires an interprocess file lock",
                    ) from exc
                yield
                return
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)

    def _load_unlocked(self) -> dict[str, Any]:
        self._assert_storage_tree_safe()
        if not self.state_path.is_file() or self.state_path.is_symlink():
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_STATE_NOT_FOUND",
                f"orchestration state is not initialized: {self.state_path}",
            )
        return self.validator(read_json(self.state_path))

    def load(self) -> dict[str, Any]:
        with self.lock(required=True):
            return self._load_unlocked()

    def initialize(self, state: Mapping[str, Any]) -> dict[str, Any]:
        """Create generation-zero state exactly once under the mutation lock."""

        with self.lock(required=True):
            if self.state_path.exists() or self.state_path.is_symlink():
                current = self._load_unlocked()
                candidate = self.validator(dict(state))
                if canonical_json(current) != canonical_json(candidate):
                    raise HarnessError(
                        EXIT_MERGE_CONFLICT,
                        "ORCHESTRATION_STATE_EXISTS",
                        "orchestration state is already initialized with different bytes",
                    )
                return current
            candidate = dict(state)
            if expect_int(candidate.get("generation"), "generation", minimum=0) != 0:
                raise HarnessError(
                    EXIT_VALIDATION,
                    "ORCHESTRATION_GENERATION_INVALID",
                    "initial orchestration generation must be zero",
                )
            validated = self.validator(candidate)
            atomic_write_json(self.state_path, validated)
            return validated

    def _write_immutable(self, path: Path, value: dict[str, Any]) -> None:
        absolute = path if path.is_absolute() else self.run_dir / path
        boundary = self.run_dir
        try:
            absolute.relative_to(boundary)
        except ValueError:
            boundary = self.requested_run_dir
            try:
                absolute.relative_to(boundary)
            except ValueError:
                boundary = Path(absolute.anchor)
        if boundary == Path(absolute.anchor):
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_STORAGE_UNSAFE",
                f"managed orchestration path escapes its run: {absolute}",
            )
        current = absolute
        while current != boundary:
            if current.is_symlink():
                raise HarnessError(
                    EXIT_VALIDATION,
                    "ORCHESTRATION_STORAGE_UNSAFE",
                    f"managed orchestration path must not be a symlink: {absolute}",
                )
            current = current.parent
        absolute = absolute.resolve(strict=False)
        self._assert_managed_path_safe(absolute, str(absolute))
        if absolute in {self.state_path, self.lock_path}:
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_SIDECAR_PATH_INVALID",
                "a mutation sidecar cannot replace orchestration state or its lock",
            )
        if absolute.exists() or absolute.is_symlink():
            if absolute.is_symlink() or canonical_json(read_json(absolute)) != canonical_json(value):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "ORCHESTRATION_IMMUTABLE_CONFLICT",
                    f"immutable orchestration sidecar differs: {absolute}",
                )
            return
        atomic_write_json(absolute, value)

    @staticmethod
    def _normalize_mutation(
        value: dict[str, Any] | OrchestrationMutation,
    ) -> OrchestrationMutation:
        if isinstance(value, OrchestrationMutation):
            return value
        return OrchestrationMutation(state=value)

    def _prepare_after(
        self,
        before: dict[str, Any],
        mutation: OrchestrationMutation,
    ) -> tuple[dict[str, Any], bool]:
        proposed = copy.deepcopy(mutation.state)
        if canonical_json(proposed) == canonical_json(before):
            return before, False
        if proposed.get("generation") != before.get("generation") + 1:
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_GENERATION_INVALID",
                "orchestration mutation must advance generation exactly once",
            )
        proposed.pop("content_digest", None)
        after = self.validator(seal_artifact(proposed))
        return after, True

    def _commit(
        self,
        before: dict[str, Any],
        mutation: OrchestrationMutation,
    ) -> tuple[dict[str, Any], bool]:
        after, changed = self._prepare_after(before, mutation)
        for path, value in mutation.sidecars:
            self._write_immutable(path, value)
        if changed:
            atomic_write_json(self.state_path, after)
        return after, changed

    def compare_and_swap(
        self,
        transform: Callable[
            [dict[str, Any]], dict[str, Any] | OrchestrationMutation
        ],
        *,
        expected_state_digest: str,
    ) -> tuple[dict[str, Any], bool]:
        """Apply a global transition if the complete inspected snapshot is current."""

        expected = expect_digest(expected_state_digest, "expected_state_digest")
        with self.lock(required=True):
            before = self._load_unlocked()
            if before["content_digest"] != expected:
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "ORCHESTRATION_STATE_CONFLICT",
                    "orchestration state changed since it was inspected",
                    details={"expected": expected, "actual": before["content_digest"]},
                )
            mutation = self._normalize_mutation(transform(copy.deepcopy(before)))
            return self._commit(before, mutation)

    @staticmethod
    def _lane(state: Mapping[str, Any], assignment_id: str) -> dict[str, Any]:
        matches = [
            item
            for item in state.get("assignment_lanes", [])
            if item.get("assignment_id") == assignment_id
        ]
        if len(matches) != 1:
            raise HarnessError(
                EXIT_VALIDATION,
                "ORCHESTRATION_LANE_NOT_FOUND",
                f"assignment lane does not resolve exactly once: {assignment_id}",
            )
        return validate_assignment_lane(matches[0], expected_assignment_id=assignment_id)

    @classmethod
    def _state_without_lane(
        cls, state: Mapping[str, Any], assignment_id: str
    ) -> dict[str, Any]:
        """Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority."""

        assignment = next(
            item
            for item in state["assignment_locks"]
            if item["assignment_id"] == assignment_id
        )
        lineage_id = assignment["attempt_lineage_id"]

        def belongs(item: Any) -> bool:
            if not isinstance(item, dict):
                return False
            if item.get("assignment_id") == assignment_id:
                return True
            if item.get("attempt_lineage_id") == lineage_id:
                return True
            before = item.get("before")
            if isinstance(before, dict) and (
                before.get("assignment_id") == assignment_id
                or before.get("attempt_lineage_id") == lineage_id
            ):
                return True
            attestations = item.get("attestations")
            return bool(
                isinstance(attestations, list)
                and attestations
                and isinstance(attestations[0], dict)
                and attestations[0].get("assignment_id") == assignment_id
            )

        result = copy.deepcopy(dict(state))
        result.pop("content_digest", None)
        result.pop("generation", None)
        result["assignment_lanes"] = [
            item
            for item in result.get("assignment_lanes", [])
            if item.get("assignment_id") != assignment_id
        ]
        for name in cls._LANE_DYNAMIC_FIELDS - {"assignment_lanes"}:
            result[name] = [
                item for item in result.get(name, []) if not belongs(item)
            ]
        return result

    def compare_and_swap_lane(
        self,
        assignment_id: str,
        transform: Callable[
            [dict[str, Any], dict[str, Any]],
            dict[str, Any] | OrchestrationMutation,
        ],
        *,
        expected_lane_revision: int,
        expected_lane_digest: str,
    ) -> tuple[dict[str, Any], bool]:
        """Merge one lane transition while accepting unrelated lane progress."""

        stable_id = expect_stable_id(assignment_id, "assignment_id")
        expected_revision = expect_int(
            expected_lane_revision, "expected_lane_revision", minimum=0
        )
        expected_digest = expect_digest(expected_lane_digest, "expected_lane_digest")
        with self.lock(required=True):
            before = self._load_unlocked()
            lane_before = self._lane(before, stable_id)
            actual_digest = assignment_lane_authority_digest(before, stable_id)
            if (
                lane_before["revision"] != expected_revision
                or actual_digest != expected_digest
            ):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "ORCHESTRATION_LANE_CONFLICT",
                    "assignment lane changed since it was inspected",
                    details={
                        "assignment_id": stable_id,
                        "expected_revision": expected_revision,
                        "actual_revision": lane_before["revision"],
                        "expected_digest": expected_digest,
                        "actual_digest": actual_digest,
                    },
                )
            mutation = self._normalize_mutation(
                transform(copy.deepcopy(before), copy.deepcopy(lane_before))
            )
            after, changed = self._prepare_after(before, mutation)
            if changed:
                lane_after = self._lane(after, stable_id)
                if lane_after["revision"] != lane_before["revision"] + 1:
                    raise HarnessError(
                        EXIT_VALIDATION,
                        "ORCHESTRATION_LANE_REVISION_INVALID",
                        "lane mutation must advance its revision exactly once",
                    )
                if canonical_json(self._state_without_lane(before, stable_id)) != canonical_json(
                    self._state_without_lane(after, stable_id)
                ):
                    raise HarnessError(
                        EXIT_VALIDATION,
                        "ORCHESTRATION_LANE_SCOPE_VIOLATION",
                        "lane mutation changed another lane or global authority",
                    )
            for path, value in mutation.sidecars:
                self._write_immutable(path, value)
            if changed:
                atomic_write_json(self.state_path, after)
            return after, changed
