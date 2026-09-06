"""Declarative tracker and remediation result starter documents."""
from __future__ import annotations

from typing import Any

from ..core import (
    CAPTURE_SCHEMA_VERSION,
    CHROMIUM_VERSION,
    PLAYWRIGHT_VERSION,
    SCHEMA_VERSION,
    document_digest,
    finding_key,
)


def build_result_template(kind: str, run_id: str) -> dict[str, Any] | None:
    if kind == "triage":
        example_identity = {
            "scope_id": "example-workflow",
            "module_id": "example-module",
            "workflow_id": "primary-path",
            "route_pattern": "/example",
            "state_id": "submitted",
            "action_id": "submit",
            "failure_code": "completion-not-persisted",
            "expected_invariant_id": "completion-persists",
        }
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "triage",
            "run_id": run_id,
            "decisions": [
                {
                    "finding_key": finding_key(example_identity),
                    "disposition": "validated",
                    "severity": "high",
                    "canonical_title": "Completion state does not persist",
                    "expected_behavior_confirmed": True,
                    "duplicate_resolution": "not-applicable",
                    "ticket_target_id": "replace-target-id",
                    "lead_reviewed": True,
                    "notes": "Replace with the Lead's evidence-backed triage rationale.",
                }
            ],
        }
    if kind == "tracker-scan":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "tracker-scan",
            "run_id": run_id,
            "provider_field_validation": {
                "status": "not-required",
                "required_fields": [],
                "observed_fields": [],
                "evidence": "Replace with target provider-field validation evidence.",
            },
            "searches": [
                {
                    "tracking_key": "qa-v1-000000000000000000000000",
                    "legacy_tracking_key": None,
                    "performed": False,
                    "exact_title": "Replace with scan-plan exact_title",
                    "metadata_validation": "not-required",
                    "matches": [
                        {
                            "url": "REPLACE_WITH_MATCH_URL_OR_REMOVE_THIS_ENTRY",
                            "external_id": "replace-external-id",
                            "state": "unknown",
                            "title": "Replace with observed tracker title",
                            "key_match": False,
                            "legacy_key_match": False,
                            "title_match": False,
                            "observed_tracking_key": None,
                            "key_evidence": None,
                            "screenshot_evidence_validation": "failed",
                            "screenshot_evidence": [],
                            "screenshot_evidence_notes": "Replace with the failed verification reason, or mark passed and add a digest-verified attachment.",
                            "requested_metadata_satisfied": False,
                            "observed_metadata": {"labels": [], "tags": []},
                        }
                    ],
                }
            ],
        }
    if kind == "ticket-results":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": run_id,
            "manifest_digest": "REPLACE_WITH_MANIFEST_DIGEST",
            "results": [
                {
                    "tracking_key": "qa-v1-000000000000000000000000",
                    "ticket_action_digest": "REPLACE_WITH_TICKET_ACTION_DIGEST",
                    "status": "held",
                    "verified": False,
                    "message": "Replace with the exact manifest operation outcome.",
                }
            ],
        }
    if kind == "fix-handoff":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "fix-handoff",
            "run_id": run_id,
            "remediation_plan_digest": "REPLACE_WITH_REMEDIATION_PLAN_DIGEST",
            "cluster_id": "replace-cluster-id",
            "source": {
                "agent_id": "fixer-a",
                "model": "gpt-5.6-terra",
                "reasoning_effort": "medium",
                "roles": ["fixer"],
            },
            "attempt": 1,
            "status": "fixed",
            "base_sha": "0" * 40,
            "worktree": "/absolute/path/to/isolated/worktree",
            "root_cause": "Replace with the evidence-backed root cause.",
            "changed_files": ["src/replace-with-changed-file.ts"],
            "commit": {
                "message": (
                    "fix(example): preserve the expected state\n\n"
                    "Correct the validated behavior without broadening scope.\n\n"
                    "Refs: REPLACE_WITH_TICKET\n"
                    f"QA-Run: {run_id}\n"
                    "Tests: REPLACE_WITH_COMMAND_AND_RESULT"
                ),
                "policy_source": "conventional-commits",
                "validator_argv": [],
                "validation_status": "passed",
                "evidence": "The built-in Conventional Commits policy was validated.",
            },
            "tests": [
                {
                    "command_argv": ["replace-with-project-test-command"],
                    "status": "passed",
                    "evidence": "Replace with direct test evidence.",
                }
            ],
            "patch_digest": "sha256:" + "0" * 64,
            "blockers": [],
        }
    if kind == "pr-results":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "pr-results",
            "run_id": run_id,
            "remediation_plan_digest": "REPLACE_WITH_REMEDIATION_PLAN_DIGEST",
            "results": [],
        }
    if kind == "commit-results":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "commit-results",
            "run_id": run_id,
            "remediation_plan_digest": "REPLACE_WITH_REMEDIATION_PLAN_DIGEST",
            "fix_handoffs_digest": "REPLACE_WITH_FIX_HANDOFFS_DIGEST",
            "results": [
                {
                    "cluster_id": "replace-cluster-id",
                    "attempt": 1,
                    "fix_handoff_digest": "REPLACE_WITH_FIX_HANDOFF_DIGEST",
                    "commit_sha": "0" * 40,
                    "parent_sha": "0" * 40,
                    "message_digest": "sha256:" + "0" * 64,
                    "patch_digest": "sha256:" + "0" * 64,
                    "verification_evidence": "Replace with Lead-owned Git commit read-back evidence.",
                }
            ],
        }
    if kind == "retest-handoff":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "retest-handoff",
            "run_id": run_id,
            "remediation_plan_digest": "REPLACE_WITH_REMEDIATION_PLAN_DIGEST",
            "pr_entry_digest": "REPLACE_WITH_PR_ENTRY_DIGEST",
            "pr_result_digest": "REPLACE_WITH_PR_RESULT_DIGEST",
            "cluster_id": "replace-cluster-id",
            "source": {
                "agent_id": "regression-retest-a",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["independent-retest"],
            },
            "attempt": 1,
            "attempt_id": "replace-retest-attempt",
            "observed_at": "2026-01-01T00:00:00Z",
            "status": "pass",
            "target": {"kind": "preview", "url": "https://preview.example.test"},
            "capture_indexes": [],
            "evidence": [
                {
                    "evidence_id": "replace-retest-ui",
                    "kind": "screenshot",
                    "path": "artifacts/04-retest-passed.png",
                    "redaction_status": "reviewed-safe",
                    "capture": {
                        "capture_index_digest": "sha256:" + "0" * 64,
                        "checkpoint_id": "retest-passed",
                        "sha256": "sha256:" + "0" * 64,
                        "sidecar_path": "artifacts/04-retest-passed.png.json",
                    },
                }
            ],
            "acceptance_criteria": [],
            "adjacent_regression": [],
            "blockers": [],
        }
    if kind == "decision-results":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "decision-results",
            "run_id": run_id,
            "decision_queue_digest": "REPLACE_WITH_DECISION_QUEUE_DIGEST",
            "answers": [],
        }
    if kind == "resolution-results":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "resolution-results",
            "run_id": run_id,
            "remediation_plan_digest": "REPLACE_WITH_REMEDIATION_PLAN_DIGEST",
            "pr_results_digest": "REPLACE_WITH_PR_RESULTS_DIGEST",
            "clusters": [],
        }
    return None
