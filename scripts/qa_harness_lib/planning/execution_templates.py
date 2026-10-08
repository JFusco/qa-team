"""Declarative specialist-handoff starter document."""
from __future__ import annotations

from typing import Any

from ..deployment import unverified_template

from ..core import (
    CAPTURE_SCHEMA_VERSION,
    CHROMIUM_VERSION,
    PLAYWRIGHT_VERSION,
    SCHEMA_VERSION,
    document_digest,
)


def _capture_index_template(run_id: str) -> dict[str, Any]:
    capture_index = {
        "schema_version": CAPTURE_SCHEMA_VERSION,
        "kind": "capture-index",
        "run_id": run_id,
        "phase": "initial",
        "case_id": "example-workflow.primary-path.desktop",
        "browser_profile_id": "chrome-desktop",
        "repro_spec_id": "example-repro",
        "status": "completed",
        "adapter": "playwright",
        "playwright_version": PLAYWRIGHT_VERSION,
        "browser_engine": "chromium",
        "browser_version": CHROMIUM_VERSION,
        "os": {"platform": "darwin", "arch": "arm64", "release": "replace-with-runtime-release"},
        "viewport": {"width": 1440, "height": 900},
        "device_scale_factor": 2,
        "locale": "en-US",
        "timezone_id": "America/New_York",
        "color_scheme": "light",
        "persona_id": "default-user",
        "git_sha": None,
        "deployment_identity": unverified_template("https://staging.example.test/example"),
        "captures": [
            {
                "checkpoint_id": "repro-start",
                "status": "succeeded",
                "locator": {"strategy": "css", "value": "main"},
                "filename": "01-repro-start.png",
                "image_path": "01-repro-start.png",
                "sidecar_path": "01-repro-start.png.json",
                "sha256": f"sha256:{'1' * 64}",
                "sidecar_digest": f"sha256:{'2' * 64}",
                "url": "https://staging.example.test/example",
                "local_integrity_verified": True,
            },
            {
                "checkpoint_id": "observed-bug",
                "status": "succeeded",
                "locator": {"strategy": "css", "value": "[role='alert']"},
                "filename": "02-observed-bug.png",
                "image_path": "02-observed-bug.png",
                "sidecar_path": "02-observed-bug.png.json",
                "sha256": f"sha256:{'3' * 64}",
                "sidecar_digest": f"sha256:{'4' * 64}",
                "url": "https://staging.example.test/example",
                "local_integrity_verified": True,
            },
        ],
        "failure": None,
    }
    capture_index["content_digest"] = document_digest(capture_index)
    return capture_index


def build_handoff_template(run_id: str) -> dict[str, Any]:
    attempt_id = "functional-example:primary-path:01"
    capture_index = _capture_index_template(run_id)
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "handoff",
        "run_id": run_id,
        "attempt_lineage_id": "lineage-functional-example-primary-path",
        "packet_digest": f"sha256:{'0' * 64}",
        "capture_indexes": [capture_index],
        "source": {
            "agent_id": "functional-example",
            "model": "gpt-6-luna",
            "reasoning_effort": "high",
            "roles": ["functional"],
        },
        "executions": [
            {
                "attempt_id": attempt_id,
                "case_id": "example-workflow.primary-path.desktop",
                "status": "fail",
                "observed_at": "2026-01-01T00:00:00Z",
                "browser_profile": "chrome-desktop",
                "persona": "default-user",
                "capture_index_digests": [capture_index["content_digest"]],
                "evidence": [
                    {
                        "evidence_id": "example-ui-start",
                        "kind": "screenshot",
                        "path": "artifacts/01-repro-start.png",
                        "redaction_status": "reviewed-safe",
                        "capture": {
                            "capture_index_digest": capture_index["content_digest"],
                            "checkpoint_id": "repro-start",
                            "sha256": f"sha256:{'1' * 64}",
                            "sidecar_path": "artifacts/01-repro-start.png.json",
                        },
                    },
                    {
                        "evidence_id": "example-ui-bug",
                        "kind": "screenshot",
                        "path": "artifacts/02-observed-bug.png",
                        "redaction_status": "reviewed-safe",
                        "capture": {
                            "capture_index_digest": capture_index["content_digest"],
                            "checkpoint_id": "observed-bug",
                            "sha256": f"sha256:{'3' * 64}",
                            "sidecar_path": "artifacts/02-observed-bug.png.json",
                        },
                    },
                    {
                        "evidence_id": "example-console",
                        "kind": "console",
                        "summary": "No correlated console error was observed.",
                        "redaction_status": "reviewed-safe",
                    },
                    {
                        "evidence_id": "example-network",
                        "kind": "network",
                        "summary": "The expected request completed but the UI state did not persist.",
                        "redaction_status": "reviewed-safe",
                    },
                ],
                "checkpoint_results": [
                    {
                        "checkpoint_id": "open",
                        "status": "pass",
                        "action_results": [
                            {
                                "sequence": 2,
                                "case_id": "example-workflow.primary-path.desktop",
                                "checkpoint_id": "open",
                                "action_id": "replace-with-open-action-id",
                                "action_digest": f"sha256:{'5' * 64}",
                                "result_id": "replace-with-open-result-id",
                                "result_digest": f"sha256:{'6' * 64}",
                                "status": "completed",
                                "expectation_outcome": "matched",
                                "observed": {
                                    "predicate": "url-equals",
                                    "value": "/replace-with-path",
                                },
                                "evidence_ids": ["example-ui-start"],
                            }
                        ],
                        "evidence_ids": ["example-ui-start"],
                    },
                    {
                        "checkpoint_id": "input-complete",
                        "status": "pass",
                        "action_results": [
                            {
                                "sequence": 3,
                                "case_id": "example-workflow.primary-path.desktop",
                                "checkpoint_id": "input-complete",
                                "action_id": "replace-with-input-action-id",
                                "action_digest": f"sha256:{'7' * 64}",
                                "result_id": "replace-with-input-result-id",
                                "result_digest": f"sha256:{'8' * 64}",
                                "status": "completed",
                                "expectation_outcome": "matched",
                                "observed": {
                                    "predicate": "value-equals",
                                    "value": "replace-with-synthetic-value",
                                },
                                "evidence_ids": ["example-network", "example-ui-bug"],
                            }
                        ],
                        "evidence_ids": ["example-network", "example-ui-bug"],
                    },
                    {
                        "checkpoint_id": "submitted",
                        "status": "fail",
                        "action_results": [
                            {
                                "sequence": 4,
                                "case_id": "example-workflow.primary-path.desktop",
                                "checkpoint_id": "submitted",
                                "action_id": "replace-with-submit-action-id",
                                "action_digest": f"sha256:{'9' * 64}",
                                "result_id": "replace-with-submit-result-id",
                                "result_digest": f"sha256:{'a' * 64}",
                                "status": "completed",
                                "expectation_outcome": "mismatched",
                                "observed": {
                                    "predicate": "mutation-applied",
                                    "value": False,
                                },
                                "evidence_ids": [
                                    "example-console",
                                    "example-network",
                                    "example-ui-bug",
                                ],
                            }
                        ],
                        "evidence_ids": ["example-console", "example-network", "example-ui-bug"],
                    },
                ],
                "notes": "Replace this example with the observed browser execution.",
            }
        ],
        "findings": [
            {
                "candidate_id": "example-persistence-failure",
                "case_ids": ["example-workflow.primary-path.desktop"],
                "identity": {
                    "scope_id": "example-workflow",
                    "module_id": "example-module",
                    "workflow_id": "primary-path",
                    "route_pattern": "/example",
                    "state_id": "submitted",
                    "action_id": "submit",
                    "failure_code": "completion-not-persisted",
                    "expected_invariant_id": "completion-persists",
                },
                "title": "Completion state does not persist",
                "description": (
                    "Submitting the completed workflow reports success, but the resulting completed "
                    "state disappears immediately and remains absent after reload."
                ),
                "preconditions": ["A sanitized test account is ready."],
                "steps": [
                    {"step": 1, "action": "Open the planned workflow."},
                    {"step": 2, "action": "Complete and submit the primary action."},
                ],
                "actual": "The completed state is lost after submission.",
                "expected": "The completed state persists after submission.",
                "attempt_ids": [attempt_id],
                "observed_attempt_ids": [attempt_id],
                "reproduction_mode": "deterministic",
                "impact": "A user cannot rely on the completed state.",
                "severity_proposed": "high",
                "confidence": "confirmed",
                "anchor": {"kind": "requirement", "reference": "completion-persists"},
                "affected_variants": [
                    {"browser_profile": "chrome-desktop", "persona": "default-user"}
                ],
                "evidence_ids": ["example-ui-bug", "example-console", "example-network"],
                "sensitivity": {
                    "classification": "none",
                    "redaction_review": "passed",
                    "public_safe": True,
                },
                "acceptance_criteria": [
                    {
                        "criterion_id": "completion-persists-after-submit",
                        "outcome": "The completed state remains visible after submission and reload.",
                    }
                ],
                "cleanup": "completed",
                "hypothesis": "Not recorded",
            }
        ],
        "cleanup": {
            "status": "completed",
            "evidence": [
                {
                    "evidence_id": "example-cleanup",
                    "kind": "ui",
                    "summary": "Synthetic test data was removed.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "artifacts": [
                {
                    "artifact_id": "example-generated-draft",
                    "kind": "application-draft",
                    "ownership": "current-run",
                    "disposition": "discarded",
                    "evidence_ids": ["example-cleanup"],
                }
            ],
            "notes": "Replace with direct cleanup evidence for this run.",
        },
    }
