"""JSON-authoritative, CAS-safe catalog storage with a disposable SQLite index."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping

from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    atomic_write_json,
    canonical_json,
    document_digest,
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
        self.index_path = self.directory / "index.sqlite3"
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
            (self.index_path, "index.sqlite3"),
            (self.lock_path, ".catalog.lock"),
            (self.directory / "records", "records"),
            (self.directory / "objects", "objects"),
            (self.directory / "objects" / "sha256", "objects/sha256"),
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
        self._validate_materialized(validated)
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
                self._ensure_storage_tree()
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
            self._ensure_storage_tree()
            self._try_rebuild_index(catalog)
            return catalog

    def _ensure_storage_tree(self) -> None:
        self._assert_storage_tree_safe()
        (self.directory / "records").mkdir(parents=True, exist_ok=True)
        (self.directory / "objects" / "sha256").mkdir(
            parents=True, exist_ok=True
        )
        (self.directory / "promotions").mkdir(parents=True, exist_ok=True)
        self._assert_storage_tree_safe()

    def _validate_materialized(self, catalog: dict[str, Any]) -> None:
        for record in catalog["records"]:
            digest_name = record["content_digest"].split(":", 1)[1]
            revision_path = (
                self.directory / "records" / record["memory_id"]
                / f"{digest_name}.json"
            )
            self._assert_managed_path_safe(
                revision_path,
                f"records/{record['memory_id']}/{digest_name}.json",
            )
            if not revision_path.is_file():
                raise HarnessError(
                    EXIT_VALIDATION, "MEMORY_REVISION_MISSING",
                    f"authoritative memory revision is missing: {record['memory_id']}",
                )
            if canonical_json(read_json(revision_path)) != canonical_json(record):
                raise HarnessError(
                    EXIT_VALIDATION, "MEMORY_REVISION_MISMATCH",
                    f"authoritative memory revision differs: {record['memory_id']}",
                )
            if record["memory_kind"] == "known-console-noise":
                self._validate_console_objects(record)

    def _validate_console_objects(self, record: dict[str, Any]) -> None:
        for observation in record["observations"]:
            payload = observation["payload"]
            object_name = payload["message_digest"].split(":", 1)[1]
            object_path = (
                self.directory / "objects" / "sha256" / f"{object_name}.json"
            )
            self._assert_managed_path_safe(
                object_path, f"objects/sha256/{object_name}.json"
            )
            expected = seal_artifact({
                "schema_version": MEMORY_SCHEMA_VERSION,
                "kind": "console-excerpt",
                "message_template": payload["message_template"],
                "message_digest": payload["message_digest"],
            })
            if not object_path.is_file():
                raise HarnessError(
                    EXIT_VALIDATION, "MEMORY_OBJECT_MISSING",
                    f"authoritative console excerpt is missing: {object_name}",
                )
            if canonical_json(read_json(object_path)) != canonical_json(expected):
                raise HarnessError(
                    EXIT_VALIDATION, "MEMORY_OBJECT_MISMATCH",
                    f"authoritative console excerpt differs: {object_name}",
                )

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
            self._materialize_revisions(after)
            atomic_write_json(self.catalog_path, after)
            self._garbage_collect_materialized(after)
            self._try_rebuild_index(after)
            return after, True

    def _write_immutable(self, path: Path, value: dict[str, Any]) -> None:
        self._assert_managed_path_safe(path, str(path.relative_to(self.directory)))
        if path.exists():
            if canonical_json(read_json(path)) != canonical_json(value):
                raise HarnessError(EXIT_MERGE_CONFLICT, "MEMORY_IMMUTABLE_CONFLICT", f"immutable memory object differs: {path.name}")
            return
        atomic_write_json(path, value)

    def _materialize_revisions(self, catalog: dict[str, Any]) -> None:
        for record in catalog["records"]:
            digest_name = record["content_digest"].split(":", 1)[1]
            self._write_immutable(self.directory / "records" / record["memory_id"] / f"{digest_name}.json", record)
            if record["memory_kind"] == "known-console-noise":
                for observation in record["observations"]:
                    payload = observation["payload"]
                    object_name = payload["message_digest"].split(":", 1)[1]
                    excerpt = seal_artifact({
                        "schema_version": MEMORY_SCHEMA_VERSION, "kind": "console-excerpt",
                        "message_template": payload["message_template"], "message_digest": payload["message_digest"],
                    })
                    self._write_immutable(self.directory / "objects" / "sha256" / f"{object_name}.json", excerpt)

    def _garbage_collect_materialized(self, catalog: dict[str, Any]) -> None:
        current_revisions = {
            record["memory_id"]: record["content_digest"].split(":", 1)[1]
            for record in catalog["records"]
        }
        records_directory = self.directory / "records"
        if records_directory.is_dir():
            for memory_directory in records_directory.iterdir():
                self._assert_managed_path_safe(
                    memory_directory, f"records/{memory_directory.name}"
                )
                if not memory_directory.is_dir():
                    continue
                current_digest = current_revisions.get(memory_directory.name)
                if current_digest is None:
                    shutil.rmtree(memory_directory)
                    continue
                for revision in memory_directory.glob("*.json"):
                    self._assert_managed_path_safe(
                        revision,
                        f"records/{memory_directory.name}/{revision.name}",
                    )
                    if revision.stem != current_digest:
                        revision.unlink()
        live_objects = {
            observation["payload"]["message_digest"].split(":", 1)[1]
            for record in catalog["records"]
            if record["memory_kind"] == "known-console-noise"
            for observation in record["observations"]
        }
        object_directory = self.directory / "objects" / "sha256"
        if object_directory.is_dir():
            for path in object_directory.glob("*.json"):
                self._assert_managed_path_safe(
                    path, f"objects/sha256/{path.name}"
                )
                if path.stem not in live_objects:
                    path.unlink()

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

    def records_for_read(
        self, catalog: dict[str, Any] | None = None,
    ) -> tuple[list[dict[str, Any]], str]:
        snapshot = self.load() if catalog is None else catalog
        try:
            records = self._read_index(snapshot)
            return records, "sqlite"
        except (OSError, sqlite3.Error, ValueError, HarnessError, KeyError, TypeError):
            with self.lock():
                current = self._load_unlocked()
                if current["content_digest"] == snapshot["content_digest"]:
                    self._try_rebuild_index(snapshot)
            return list(snapshot["records"]), "json-fallback"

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

    def rebuild_index(self, catalog: dict[str, Any] | None = None) -> None:
        self._assert_storage_tree_safe()
        value = self.load() if catalog is None else validate_memory_catalog(catalog, namespace=self.expected_namespace)
        self.directory.mkdir(parents=True, exist_ok=True)
        descriptor, temp_name = tempfile.mkstemp(prefix=".index-", suffix=".sqlite3", dir=self.directory)
        os.close(descriptor)
        try:
            connection = sqlite3.connect(temp_name)
            try:
                connection.executescript(
                    "CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);"
                    "CREATE TABLE records (memory_id TEXT PRIMARY KEY, memory_kind TEXT NOT NULL, status TEXT NOT NULL, expires_at TEXT, record_json TEXT NOT NULL);"
                    "CREATE INDEX records_kind_status ON records(memory_kind, status);"
                )
                connection.execute("INSERT INTO metadata VALUES (?, ?)", ("catalog_digest", value["content_digest"]))
                connection.execute("INSERT INTO metadata VALUES (?, ?)", ("schema_version", MEMORY_SCHEMA_VERSION))
                connection.execute(
                    "INSERT INTO metadata VALUES (?, ?)",
                    ("records_digest", document_digest(value["records"])),
                )
                connection.execute(
                    "INSERT INTO metadata VALUES (?, ?)",
                    ("record_count", str(len(value["records"]))),
                )
                connection.executemany(
                    "INSERT INTO records VALUES (?, ?, ?, ?, ?)",
                    [(row["memory_id"], row["memory_kind"], row["status"], row["expires_at"], canonical_json(row)) for row in value["records"]],
                )
                try:
                    connection.execute("CREATE VIRTUAL TABLE records_fts USING fts5(memory_id UNINDEXED, content)")
                    connection.executemany(
                        "INSERT INTO records_fts VALUES (?, ?)",
                        [(row["memory_id"], canonical_json({"selectors": row["selectors"], "payloads": [item["payload"] for item in row["observations"]]})) for row in value["records"]],
                    )
                    connection.execute("INSERT INTO metadata VALUES (?, ?)", ("fts", "fts5"))
                except sqlite3.OperationalError:
                    connection.execute("INSERT INTO metadata VALUES (?, ?)", ("fts", "unavailable"))
                connection.commit()
            finally:
                connection.close()
            os.replace(temp_name, self.index_path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def _try_rebuild_index(self, catalog: dict[str, Any]) -> None:
        try:
            self.rebuild_index(catalog)
        except (OSError, sqlite3.Error):
            pass

    def _read_index(self, catalog: dict[str, Any]) -> list[dict[str, Any]]:
        self._assert_storage_tree_safe()
        connection = sqlite3.connect(self.index_path)
        try:
            row = connection.execute("SELECT value FROM metadata WHERE key='catalog_digest'").fetchone()
            if row is None or row[0] != catalog["content_digest"]:
                raise ValueError("stale memory index")
            records = [json.loads(item[0]) for item in connection.execute("SELECT record_json FROM records ORDER BY memory_kind, memory_id")]
            for index, record in enumerate(records):
                from .records import validate_memory_record
                validate_memory_record(record, f"index.records[{index}]")
            metadata = dict(connection.execute("SELECT key, value FROM metadata"))
            if (
                metadata.get("record_count") != str(len(catalog["records"]))
                or metadata.get("records_digest") != document_digest(records)
                or canonical_json(records) != canonical_json(catalog["records"])
            ):
                raise ValueError("memory index records differ from authoritative catalog")
            return records
        finally:
            connection.close()


def init_memory_store(memory_dir: str | os.PathLike[str], namespace: Mapping[str, Any]) -> dict[str, Any]:
    """Create an empty generation-zero catalog, or verify an exact existing one."""
    return MemoryStore(memory_dir, namespace).initialize()
