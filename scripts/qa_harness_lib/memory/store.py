"""One JSON catalog authority with CAS-safe writes and promotion history."""
from __future__ import annotations

import json
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping

from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    expect_digest,
    expect_stable_id,
    read_json,
    seal_artifact,
)
from .artifacts import validate_memory_artifact, validate_memory_catalog
from .constants import MEMORY_SCHEMA_VERSION
from .security import validate_memory_namespace

try:
    import fcntl
except ImportError:  # pragma: no cover - exercised through an explicit test double.
    fcntl = None


class MemoryStore:
    """One explicitly selected namespace beneath an absolute memory root."""

    def __init__(self, memory_dir: str | os.PathLike[str], namespace: Mapping[str, Any] | str):
        root = Path(memory_dir)
        if not root.is_absolute() or root == Path(root.anchor):
            raise HarnessError(EXIT_VALIDATION, "MEMORY_DIR_INVALID", "memory_dir must be an absolute, non-root path")
        self.root = root.resolve()
        if isinstance(namespace, str):
            self.expected_namespace: dict[str, Any] | None = None
            self.namespace_id = expect_stable_id(namespace, "namespace_id")
        else:
            self.expected_namespace = dict(validate_memory_namespace(dict(namespace), "namespace:$"))
            self.namespace_id = self.expected_namespace["namespace_id"]
        self.directory = self.root / self.namespace_id
        self.catalog_path = self.directory / "catalog.json"
        self.lock_path = self.directory / ".catalog.lock"

    def _assert_managed_path_safe(self, path: Path, label: str) -> None:
        """Reject symlinks anywhere below the selected namespace boundary."""

        try:
            path.relative_to(self.directory)
        except ValueError:
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_STORAGE_UNSAFE",
                f"managed memory path escapes its namespace: {label}",
            )
        current = path
        while current != self.directory:
            if current.is_symlink():
                raise HarnessError(
                    EXIT_VALIDATION,
                    "MEMORY_STORAGE_UNSAFE",
                    f"managed memory path must not be a symlink: {label}",
                )
            current = current.parent

    def _assert_storage_tree_safe(self) -> None:
        if self.directory.is_symlink():
            raise HarnessError(
                EXIT_VALIDATION,
                "MEMORY_STORAGE_UNSAFE",
                "memory namespace directory must not be a symlink",
            )
        for path, label in (
            (self.catalog_path, "catalog.json"),
            (self.lock_path, ".catalog.lock"),
            (self.directory / "promotions", "promotions"),
        ):
            self._assert_managed_path_safe(path, label)

    @contextmanager
    def lock(self, *, required: bool = False) -> Iterator[None]:
        if fcntl is None:
            if required:
                raise HarnessError(
                    EXIT_VALIDATION,
                    "MEMORY_LOCK_UNAVAILABLE",
                    "catalog mutation requires an interprocess file lock",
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
                        "MEMORY_LOCK_UNAVAILABLE",
                        "catalog mutation requires an interprocess file lock",
                    ) from exc
                yield
                return
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)

    def _load_unlocked(self) -> dict[str, Any]:
        self._assert_storage_tree_safe()
        if not self.catalog_path.is_file():
            raise HarnessError(EXIT_VALIDATION, "MEMORY_CATALOG_NOT_FOUND", f"memory namespace is not initialized: {self.namespace_id}")
        catalog = read_json(self.catalog_path)
        expected = self.expected_namespace
        validated = validate_memory_catalog(catalog, namespace=expected)
        if validated["namespace"]["namespace_id"] != self.namespace_id:
            raise HarnessError(EXIT_VALIDATION, "MEMORY_NAMESPACE_MISMATCH", "catalog namespace ID does not match requested path")
        return validated

    def load(self) -> dict[str, Any]:
        with self.lock():
            return self._load_unlocked()

    def initialize(self) -> dict[str, Any]:
        if self.expected_namespace is None:
            raise HarnessError(EXIT_VALIDATION, "MEMORY_NAMESPACE_REQUIRED", "initialization requires the full namespace descriptor")
        with self.lock(required=True):
            if self.catalog_path.exists():
                catalog = self._load_unlocked()
                return catalog
            catalog = seal_artifact({
                "schema_version": MEMORY_SCHEMA_VERSION,
                "kind": "memory-catalog",
                "namespace": self.expected_namespace,
                "generation": 0,
                "records": [],
                "tombstones": [],
            })
            validate_memory_catalog(catalog, namespace=self.expected_namespace)
            atomic_write_json(self.catalog_path, catalog)
            return catalog

    def compare_and_swap(
        self,
        transform: Callable[[dict[str, Any]], dict[str, Any]],
        expected_catalog_digest: str | None = None,
    ) -> tuple[dict[str, Any], bool]:
        with self.lock(required=True):
            before = self._load_unlocked()
            if expected_catalog_digest is not None and before["content_digest"] != expected_catalog_digest:
                raise HarnessError(
                    EXIT_MERGE_CONFLICT, "MEMORY_CATALOG_CONFLICT",
                    "catalog changed since it was inspected",
                    details={"expected": expected_catalog_digest, "actual": before["content_digest"]},
                )
            proposed = transform(json.loads(json.dumps(before)))
            if canonical_json(proposed) == canonical_json(before):
                return before, False
            if proposed.get("generation") != before["generation"] + 1:
                raise HarnessError(EXIT_VALIDATION, "MEMORY_GENERATION_INVALID", "catalog mutation must advance generation exactly once")
            proposed.pop("content_digest", None)
            after = seal_artifact(proposed)
            validate_memory_catalog(after, namespace=before["namespace"])
            atomic_write_json(self.catalog_path, after)
            return after, True

    def _write_immutable(self, path: Path, value: dict[str, Any]) -> None:
        self._assert_managed_path_safe(path, str(path.relative_to(self.directory)))
        if path.exists():
            if canonical_json(read_json(path)) != canonical_json(value):
                raise HarnessError(EXIT_MERGE_CONFLICT, "MEMORY_IMMUTABLE_CONFLICT", f"immutable memory object differs: {path.name}")
            return
        atomic_write_json(path, value)

    def write_promotion_receipt(self, source_digest: str, receipt: dict[str, Any]) -> Path:
        """Persist every distinct receipt as immutable source-keyed history."""
        source_name = source_digest.split(":", 1)[-1]
        receipt_name = receipt["content_digest"].split(":", 1)[-1]
        path = (
            self.directory / "promotions" / source_name
            / f"{receipt_name}.json"
        )
        self._assert_managed_path_safe(
            path, f"promotions/{source_name}/{path.name}"
        )
        self._write_immutable(path, receipt)
        return path

    def inspect_snapshot(
        self, memory_id: str | None = None,
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        """Read catalog and immutable promotion history under one lock."""
        with self.lock():
            catalog = self._load_unlocked()
            history = self._promotion_history_unlocked(memory_id)
        return catalog, history

    def _promotion_history_unlocked(
        self, memory_id: str | None,
    ) -> list[dict[str, Any]]:
        root = self.directory / "promotions"
        history = []
        if not root.is_dir():
            return history
        for source_directory in sorted(root.iterdir(), key=lambda path: path.name):
            if not source_directory.is_dir():
                continue
            self._assert_managed_path_safe(
                source_directory, f"promotions/{source_directory.name}"
            )
            source_digest = expect_digest(
                f"sha256:{source_directory.name}",
                f"promotions/{source_directory.name}",
            )
            for path in sorted(source_directory.glob("*.json")):
                self._assert_managed_path_safe(
                    path, f"promotions/{source_directory.name}/{path.name}"
                )
                receipt = validate_memory_artifact(
                    read_json(path), "memory-promotion"
                )
                receipt_digest = expect_digest(
                    f"sha256:{path.stem}", str(path.relative_to(self.directory))
                )
                if receipt_digest != receipt["content_digest"]:
                    raise HarnessError(
                        EXIT_VALIDATION,
                        "MEMORY_PROMOTION_RECEIPT_MISMATCH",
                        "promotion receipt filename does not match its digest",
                    )
                memory_ids = sorted({
                    item["memory_id"]
                    for name in (
                        "activated",
                        "updated-active",
                        "aggregated-pending",
                        "quarantined",
                        "held",
                        "noop",
                    )
                    for item in receipt[name]
                })
                if memory_id is not None and memory_id not in memory_ids:
                    continue
                history.append({
                    "source_digest": source_digest,
                    "receipt_digest": receipt_digest,
                    "candidates_digest": receipt["candidates_digest"],
                    "run_id": receipt["run_id"],
                    "status": receipt["status"],
                    "memory_ids": memory_ids,
                    "relative_path": path.relative_to(self.directory).as_posix(),
                })
        return history


def init_memory_store(memory_dir: str | os.PathLike[str], namespace: Mapping[str, Any]) -> dict[str, Any]:
    """Create an empty generation-zero catalog, or verify an exact existing one."""
    return MemoryStore(memory_dir, namespace).initialize()
