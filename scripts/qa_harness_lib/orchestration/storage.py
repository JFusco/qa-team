"""Version-neutral on-disk layout for QA run artifacts."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..constants import SCHEMA_VERSION, SKILL_VERSION
from ..core import (
    atomic_write_json,
    expect_keys,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    read_json,
    seal_artifact,
    verify_artifact_seal,
)

__all__ = [
    "build_reference_set_paths",
    "build_run_paths",
    "initialize_reference_set_layout",
    "initialize_run_layout",
    "validate_reference_set_layout",
    "validate_run_layout",
]


RUN_DIRECTORY_NAMES = (
    "packets",
    "learning",
    "orchestration",
    "observations",
    "handoffs",
    "cleanup",
    "tickets",
)


def build_reference_set_paths(
    workspace_root: Path | str, reference_set_id: str
) -> dict[str, Path]:
    """Return the canonical paths for one version-neutral reference set."""

    stable_reference_set_id = expect_stable_id(reference_set_id, "reference_set_id")
    workspace = Path(workspace_root).resolve()
    reference_set_dir = workspace / ".qa" / "references" / stable_reference_set_id
    return {
        "workspace": workspace,
        "qa_root": workspace / ".qa",
        "references_root": workspace / ".qa" / "references",
        "reference_set_dir": reference_set_dir,
        "reference_set_record": reference_set_dir / "reference-set.json",
    }


def build_run_paths(workspace_root: Path | str, run_id: str) -> dict[str, Path]:
    """Return canonical paths without creating a version-named directory."""

    stable_run_id = expect_stable_id(run_id, "run_id")
    workspace = Path(workspace_root).resolve()
    run_dir = workspace / ".qa" / "runs" / stable_run_id
    paths = {
        "workspace": workspace,
        "qa_root": workspace / ".qa",
        "references_root": workspace / ".qa" / "references",
        "runs_root": workspace / ".qa" / "runs",
        "run_dir": run_dir,
        "run_record": run_dir / "run.json",
        "report": run_dir / "report.json",
    }
    paths.update({name: run_dir / name for name in RUN_DIRECTORY_NAMES})
    return paths


def _run_record(run_id: str, metadata: dict[str, Any]) -> dict[str, Any]:
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "skill_version": SKILL_VERSION,
            "kind": "qa-run",
            "run_id": run_id,
            "artifact_root": f".qa/runs/{run_id}",
            "metadata": metadata,
        }
    )


def _pending_report(run_id: str) -> dict[str, Any]:
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "skill_version": SKILL_VERSION,
            "kind": "qa-run-report",
            "run_id": run_id,
            "status": "pending",
        }
    )


def _reference_set_record(
    reference_set_id: str, metadata: dict[str, Any]
) -> dict[str, Any]:
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "skill_version": SKILL_VERSION,
            "kind": "qa-reference-set",
            "reference_set_id": reference_set_id,
            "artifact_root": f".qa/references/{reference_set_id}",
            "metadata": metadata,
        }
    )


def initialize_reference_set_layout(
    workspace_root: Path | str,
    reference_set_id: str,
    *,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Path]:
    """Create one stable reference-set directory and its sealed root record."""

    paths = build_reference_set_paths(workspace_root, reference_set_id)
    metadata_value = expect_object(metadata or {}, "metadata")
    expected = _reference_set_record(reference_set_id, metadata_value)
    paths["reference_set_dir"].mkdir(parents=True, exist_ok=True)
    if paths["reference_set_record"].exists():
        existing = read_json(paths["reference_set_record"])
        if existing != expected:
            fail(
                "existing reference-set.json does not match the requested identity or metadata",
                str(paths["reference_set_record"]),
            )
    else:
        atomic_write_json(paths["reference_set_record"], expected)
    validate_reference_set_layout(workspace_root, reference_set_id)
    return paths


def initialize_run_layout(
    workspace_root: Path | str,
    run_id: str,
    *,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Path]:
    """Create the stable run layout idempotently and seal its root record."""

    paths = build_run_paths(workspace_root, run_id)
    metadata_value = expect_object(metadata or {}, "metadata")
    expected = _run_record(run_id, metadata_value)
    paths["run_dir"].mkdir(parents=True, exist_ok=True)
    paths["references_root"].mkdir(parents=True, exist_ok=True)
    for name in RUN_DIRECTORY_NAMES:
        paths[name].mkdir(parents=True, exist_ok=True)
    if paths["run_record"].exists():
        existing = read_json(paths["run_record"])
        if existing != expected:
            fail(
                "existing run.json does not match the requested run identity or metadata",
                str(paths["run_record"]),
            )
    else:
        atomic_write_json(paths["run_record"], expected)
    if not paths["report"].exists():
        atomic_write_json(paths["report"], _pending_report(run_id))
    validate_run_layout(workspace_root, run_id)
    return paths


def _validate_root_record(value: Any, run_id: str, path: str) -> dict[str, Any]:
    record = expect_object(value, path)
    expect_keys(
        record,
        path,
        required={
            "schema_version",
            "skill_version",
            "kind",
            "run_id",
            "artifact_root",
            "metadata",
            "content_digest",
        },
    )
    if record["schema_version"] != SCHEMA_VERSION:
        fail("run schema_version does not match the installed harness", f"{path}.schema_version")
    if record["skill_version"] != SKILL_VERSION:
        fail("run skill_version does not match the installed harness", f"{path}.skill_version")
    if record["kind"] != "qa-run":
        fail("kind must be qa-run", f"{path}.kind")
    if expect_stable_id(record["run_id"], f"{path}.run_id") != run_id:
        fail("run_id does not match the run directory", f"{path}.run_id")
    expected_root = f".qa/runs/{run_id}"
    if expect_string(record["artifact_root"], f"{path}.artifact_root") != expected_root:
        fail("artifact_root must use the version-neutral run layout", f"{path}.artifact_root")
    expect_object(record["metadata"], f"{path}.metadata")
    verify_artifact_seal(record, path)
    return record


def _validate_report(value: Any, run_id: str, path: str) -> dict[str, Any]:
    report = expect_object(value, path)
    if report.get("schema_version") != SCHEMA_VERSION:
        fail("report schema_version does not match the installed harness", f"{path}.schema_version")
    if report.get("run_id") != run_id:
        fail("report run_id does not match the run directory", f"{path}.run_id")
    expect_string(report.get("kind"), f"{path}.kind")
    if "content_digest" in report:
        verify_artifact_seal(report, path)
    return report


def validate_reference_set_layout(
    workspace_root: Path | str, reference_set_id: str
) -> dict[str, Path]:
    """Validate one sealed reference set under the stable `.qa/references` root."""

    paths = build_reference_set_paths(workspace_root, reference_set_id)
    if not paths["reference_set_dir"].is_dir():
        fail("reference-set directory does not exist", str(paths["reference_set_dir"]))
    record_path = str(paths["reference_set_record"])
    record = expect_object(read_json(paths["reference_set_record"]), record_path)
    expect_keys(
        record,
        record_path,
        required={
            "schema_version",
            "skill_version",
            "kind",
            "reference_set_id",
            "artifact_root",
            "metadata",
            "content_digest",
        },
    )
    if record["schema_version"] != SCHEMA_VERSION:
        fail(
            "reference-set schema_version does not match the installed harness",
            f"{record_path}.schema_version",
        )
    if record["skill_version"] != SKILL_VERSION:
        fail(
            "reference-set skill_version does not match the installed harness",
            f"{record_path}.skill_version",
        )
    if record["kind"] != "qa-reference-set":
        fail("kind must be qa-reference-set", f"{record_path}.kind")
    if expect_stable_id(
        record["reference_set_id"], f"{record_path}.reference_set_id"
    ) != expect_stable_id(reference_set_id, "reference_set_id"):
        fail(
            "reference_set_id does not match the reference-set directory",
            f"{record_path}.reference_set_id",
        )
    expected_root = f".qa/references/{reference_set_id}"
    if expect_string(record["artifact_root"], f"{record_path}.artifact_root") != expected_root:
        fail(
            "artifact_root must use the version-neutral reference-set layout",
            f"{record_path}.artifact_root",
        )
    expect_object(record["metadata"], f"{record_path}.metadata")
    verify_artifact_seal(record, record_path)
    return paths


def validate_run_layout(workspace_root: Path | str, run_id: str) -> dict[str, Path]:
    """Reject missing, version-nested, or identity-mismatched run layouts."""

    paths = build_run_paths(workspace_root, run_id)
    if not paths["run_dir"].is_dir():
        fail("run directory does not exist", str(paths["run_dir"]))
    if not paths["references_root"].is_dir():
        fail("stable reference-set root does not exist", str(paths["references_root"]))
    for name in RUN_DIRECTORY_NAMES:
        if not paths[name].is_dir():
            fail("required run artifact directory does not exist", str(paths[name]))
    _validate_root_record(read_json(paths["run_record"]), run_id, str(paths["run_record"]))
    _validate_report(read_json(paths["report"]), run_id, str(paths["report"]))
    return paths
