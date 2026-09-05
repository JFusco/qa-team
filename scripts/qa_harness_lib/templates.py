"""Starter artifact templates for human and agent authoring."""
from __future__ import annotations

from typing import Any, Callable, Iterable

from .core import CAPTURE_SCHEMA_VERSION, CHROMIUM_VERSION, EXIT_USAGE, HarnessError, PLAYWRIGHT_VERSION, SCHEMA_VERSION, document_digest, finding_key
from .intake import build_intake_template

__all__ = [
    "build_template",
]

def build_template(kind: str, run_id: str) -> dict[str, Any]:
    """Return a minimal validator-shaped document for agent authoring."""

    if kind == "intake":
        return build_intake_template(run_id)
    if kind == "plan":
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "plan",
            "run_id": run_id,
            "model_capability_blocks": [],
            "contract": {
                "objective": "Replace with the observable QA objective.",
                "intake": build_intake_template(
                    run_id,
                    objective="Replace with the observable QA objective.",
                    base_url="REPLACE_WITH_TARGET_URL",
                    environment="REPLACE_WITH_ENVIRONMENT_NAME",
                    environment_class="staging",
                    allowed_origins=["REPLACE_WITH_ALLOWED_ORIGIN"],
                    browser_profile_id="chrome-desktop",
                    persona_id="default-user",
                    mutation_policy="test-data-only",
                    test_data_namespace="qa-example",
                    forbidden_actions=["real-purchase", "real-recipient-message"],
                    cleanup="required",
                ),
                "completion_tier": "targeted-regression",
                "scope": [
                    {
                        "scope_id": "example-workflow",
                        "kind": "workflow",
                        "critical": True,
                        "includes": ["Replace with an in-scope surface."],
                        "excludes": [],
                    }
                ],
                "target": {
                    "base_url": "REPLACE_WITH_TARGET_URL",
                    "environment": "REPLACE_WITH_ENVIRONMENT_NAME",
                    "environment_class": "staging",
                    "build_ref": "REPLACE_WITH_BUILD_REF_OR_UNKNOWN",
                    "git_sha": "0" * 40,
                    "allowed_origins": ["REPLACE_WITH_ALLOWED_ORIGIN"],
                },
                "browser_profiles": [
                    {
                        "profile_id": "chrome-desktop",
                        "browser": "chromium",
                        "version": CHROMIUM_VERSION,
                        "os": {"platform": "darwin", "arch": "arm64"},
                        "viewport": {"width": 1440, "height": 900},
                        "device_scale_factor": 2,
                        "locale": "en-US",
                        "timezone_id": "America/New_York",
                        "color_scheme": "light",
                    }
                ],
                "personas": [
                    {
                        "persona_id": "default-user",
                        "test_account_ref": "replace-with-sanitized-reference",
                        "storage_state_path": "/replace-with-absolute-authenticated-storage-state.json",
                    }
                ],
                "capture": {
                    "screenshots": "required",
                    "adapter": "playwright",
                    "playwright_version": PLAYWRIGHT_VERSION,
                    "browser_engine": "chromium",
                    "initial_index_path": "capture-index.json",
                    "retest_index_path": "retest-capture-index.json",
                    "repro_specs": [
                        {
                            "spec_id": "example-repro",
                            "assertion_timeout_ms": 10000,
                            "steps": [
                                {"kind": "action", "action": "goto", "url": "/example"},
                                {
                                    "kind": "checkpoint",
                                    "checkpoint_id": "repro-start",
                                    "filename": "01-repro-start.png",
                                    "locator": {"strategy": "css", "value": "main"},
                                    "assertion": {"type": "visible"},
                                    "masks": [],
                                },
                                {
                                    "kind": "action",
                                    "action": "click",
                                    "locator": {
                                        "strategy": "role",
                                        "role": "button",
                                        "value": "Submit",
                                    },
                                },
                                {
                                    "kind": "checkpoint",
                                    "checkpoint_id": "observed-bug",
                                    "filename": "02-observed-bug.png",
                                    "locator": {"strategy": "css", "value": "[role='alert']"},
                                    "assertion": {"type": "visible"},
                                    "masks": [],
                                },
                            ],
                        }
                    ],
                },
                "safety": {
                    "mutation_policy": "test-data-only",
                    "test_data_namespace": "qa-example",
                    "forbidden_actions": ["real-purchase", "real-recipient-message"],
                    "cleanup": "required",
                },
                "discovery": {
                    "policy": "risk-triggered",
                    "status": "not-required",
                    "reasons": ["The example workflow is fully specified by the run request."],
                    "evidence": [],
                    "unknowns": [],
                    "cleanup": {
                        "status": "not-required",
                        "evidence": [],
                        "artifacts": [],
                        "notes": "No discovery browser session was needed.",
                    },
                },
                "ticketing": {
                    "mode": "draft",
                    "required_evidence": ["ui", "console", "network"],
                    "max_new_tickets": 10,
                    "max_write_attempts": 2,
                    "attachment_policy": "required",
                },
                "remediation": {
                    "mode": "off",
                    "delivery": "pr-per-root-cause",
                    "eligibility": "safe-eligible",
                    "max_fix_attempts": 2,
                    "ticket_lifecycle": "link-and-leave-open",
                    "branch_prefix": "codex/qa-fix-",
                },
            },
            "workflows": [
                {
                    "workflow_id": "primary-path",
                    "title": "Example multi-step workflow",
                    "prerequisites": [
                        {
                            "prerequisite_id": "sanitized-account-ready",
                            "statement": "A sanitized test account is ready.",
                            "source": {
                                "kind": "user-instruction",
                                "reference": "replace-with-run-request-reference",
                            },
                        }
                    ],
                    "entry_step_ids": ["open-workflow"],
                    "terminal_step_ids": ["submit"],
                    "steps": [
                        {
                            "step_id": "open-workflow",
                            "action": "Open the planned workflow.",
                            "expected_state": "The first actionable state is visible.",
                            "source": {
                                "kind": "user-instruction",
                                "reference": "replace-with-run-request-reference",
                            },
                        },
                        {
                            "step_id": "complete-input",
                            "action": "Complete the required workflow input.",
                            "expected_state": "The workflow permits progression after valid input.",
                            "source": {
                                "kind": "requirement",
                                "reference": "replace-with-requirement-reference",
                            },
                        },
                        {
                            "step_id": "submit",
                            "action": "Submit the completed workflow.",
                            "expected_state": "The completed state is visible and persists.",
                            "source": {
                                "kind": "requirement",
                                "reference": "completion-persists",
                            },
                        },
                    ],
                    "transitions": [
                        {
                            "transition_id": "open-to-input",
                            "from_step_id": "open-workflow",
                            "to_step_id": "complete-input",
                            "condition": "The workflow is available to the selected persona.",
                            "unmet_behavior": "Access is denied with an actionable explanation.",
                            "source": {
                                "kind": "user-instruction",
                                "reference": "replace-with-run-request-reference",
                            },
                        },
                        {
                            "transition_id": "input-to-submit",
                            "from_step_id": "complete-input",
                            "to_step_id": "submit",
                            "condition": "All required input is valid.",
                            "unmet_behavior": "Progression is blocked and validation identifies the unresolved input.",
                            "source": {
                                "kind": "requirement",
                                "reference": "replace-with-requirement-reference",
                            },
                        },
                    ],
                }
            ],
            "coverage": [
                {
                    "case_id": "example-workflow.primary-path.desktop",
                    "scope_id": "example-workflow",
                    "module_id": "example-module",
                    "workflow_id": "primary-path",
                    "scenario_id": "successful-completion",
                    "title": "Primary path completes and persists",
                    "risk": "critical",
                    "critical": True,
                    "owner": "functional",
                    "variants": {"browser_profile": "chrome-desktop", "persona": "default-user"},
                    "expected_invariants": ["completion-persists"],
                    "required_evidence": ["ui", "console", "network"],
                    "capture_spec_id": "example-repro",
                    "checkpoints": [
                        {"checkpoint_id": "open", "workflow_step_id": "open-workflow"},
                        {
                            "checkpoint_id": "input-complete",
                            "workflow_step_id": "complete-input",
                            "via_transition_id": "open-to-input",
                        },
                        {
                            "checkpoint_id": "submitted",
                            "workflow_step_id": "submit",
                            "via_transition_id": "input-to-submit",
                        },
                    ],
                },
                {
                    "case_id": "example-workflow.regression.desktop",
                    "scope_id": "example-workflow",
                    "module_id": "example-module",
                    "workflow_id": "primary-path",
                    "scenario_id": "critical-baseline-regression",
                    "title": "Critical baseline and adjacent behavior remain intact",
                    "risk": "critical",
                    "critical": True,
                    "owner": "regression",
                    "variants": {"browser_profile": "chrome-desktop", "persona": "default-user"},
                    "expected_invariants": ["baseline-remains-intact"],
                    "required_evidence": ["ui", "console", "network"],
                    "capture_spec_id": "example-repro",
                    "checkpoints": [
                        {"checkpoint_id": "open", "workflow_step_id": "open-workflow"},
                        {
                            "checkpoint_id": "input-complete",
                            "workflow_step_id": "complete-input",
                            "via_transition_id": "open-to-input",
                        },
                        {
                            "checkpoint_id": "submitted",
                            "workflow_step_id": "submit",
                            "via_transition_id": "input-to-submit",
                        },
                    ],
                },
                {
                    "case_id": "example-workflow.ux-keyboard.desktop",
                    "scope_id": "example-workflow",
                    "module_id": "example-module",
                    "workflow_id": "primary-path",
                    "scenario_id": "keyboard-and-responsive-review",
                    "title": "Workflow remains usable with keyboard and at responsive boundaries",
                    "risk": "high",
                    "critical": False,
                    "owner": "ux-accessibility",
                    "variants": {"browser_profile": "chrome-desktop", "persona": "default-user"},
                    "expected_invariants": ["keyboard-workflow-usable"],
                    "required_evidence": ["ui", "console", "network", "accessibility"],
                    "capture_spec_id": "example-repro",
                    "checkpoints": [
                        {"checkpoint_id": "open", "workflow_step_id": "open-workflow"},
                        {
                            "checkpoint_id": "input-complete",
                            "workflow_step_id": "complete-input",
                            "via_transition_id": "open-to-input",
                        },
                        {
                            "checkpoint_id": "submitted",
                            "workflow_step_id": "submit",
                            "via_transition_id": "input-to-submit",
                        },
                    ],
                },
            ],
            "agent_assignments": [
                {
                    "agent_id": "qa-example",
                    "model": "gpt-5.4-mini",
                    "reasoning_effort": "low",
                    "roles": ["functional", "regression", "ux-accessibility"],
                    "case_ids": [
                        "example-workflow.primary-path.desktop",
                        "example-workflow.regression.desktop",
                        "example-workflow.ux-keyboard.desktop",
                    ],
                }
            ],
        }
    if kind == "handoff":
        attempt_id = "functional-example:primary-path:01"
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
            "git_sha": "0" * 40,
            "captures": [
                {
                    "checkpoint_id": "repro-start",
                    "status": "succeeded",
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
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "handoff",
            "run_id": run_id,
            "capture_indexes": [capture_index],
            "source": {
                "agent_id": "qa-example",
                "model": "gpt-5.4-mini",
                "reasoning_effort": "low",
                "roles": ["functional", "regression", "ux-accessibility"],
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
                            "observed": "The first actionable state was visible.",
                            "evidence_ids": ["example-ui-start"],
                        },
                        {
                            "checkpoint_id": "input-complete",
                            "status": "pass",
                            "observed": "Valid input permitted progression.",
                            "evidence_ids": ["example-ui-bug", "example-network"],
                        },
                        {
                            "checkpoint_id": "submitted",
                            "status": "fail",
                            "observed": "The completed state disappeared after submission.",
                            "evidence_ids": ["example-ui-bug", "example-console", "example-network"],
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
    raise HarnessError(EXIT_USAGE, "USAGE_ERROR", f"unsupported template kind: {kind}")
