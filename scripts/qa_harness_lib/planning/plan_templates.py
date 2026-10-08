"""Declarative intake and plan starter documents."""
from __future__ import annotations

from typing import Any

from ..deployment import unverified_template

from ..core import (
    CHROMIUM_VERSION,
    PLAYWRIGHT_VERSION,
    SCHEMA_VERSION,
)
from .intake import build_intake_template
from .plan import project_knowledge_dependencies


def build_plan_template(run_id: str) -> dict[str, Any]:
    return project_knowledge_dependencies({
        "schema_version": SCHEMA_VERSION,
        "kind": "plan",
        "run_id": run_id,
        "model_capability_blocks": [],
        "contract": {
            "browser_backend": "playwright",
            "companion_requests": [],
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
                "git_sha": None,
                "deployment_identity": unverified_template("REPLACE_WITH_TARGET_URL"),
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
                "screenshots": "best-effort",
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
                "mode": "off",
                "required_evidence": ["ui", "console", "network"],
                "max_new_tickets": 0,
                "max_write_attempts": 2,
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
                        "execution": [
                            {
                                "operation_id": "open-workflow-page",
                                "action": "navigate",
                                "target": {"kind": "url", "value": "/replace-with-path"},
                                "parameters": {},
                                "expected": {"predicate": "url-equals", "value": "/replace-with-path"},
                                "mutation": "none",
                                "timeout_ms": 30000,
                            }
                        ],
                        "source": {
                            "kind": "user-instruction",
                            "reference": "replace-with-run-request-reference",
                        },
                    },
                    {
                        "step_id": "complete-input",
                        "action": "Complete the required workflow input.",
                        "expected_state": "The workflow permits progression after valid input.",
                        "execution": [
                            {
                                "operation_id": "complete-primary-input",
                                "action": "fill",
                                "target": {"kind": "label", "value": "replace-with-field-label", "exact": True},
                                "parameters": {"value": "replace-with-synthetic-value"},
                                "expected": {"predicate": "value-equals", "value": "replace-with-synthetic-value"},
                                "mutation": "none",
                                "timeout_ms": 10000,
                            }
                        ],
                        "source": {
                            "kind": "requirement",
                            "reference": "replace-with-requirement-reference",
                        },
                    },
                    {
                        "step_id": "submit",
                        "action": "Submit the completed workflow.",
                        "expected_state": "The completed state is visible and persists.",
                        "execution": [
                            {
                                "operation_id": "submit-workflow",
                                "action": "click",
                                "target": {"kind": "role", "role": "button", "name": "replace-with-submit-name", "exact": True},
                                "parameters": {},
                                "expected": {"predicate": "mutation-applied", "value": True},
                                "mutation": "create",
                                "timeout_ms": 30000,
                            }
                        ],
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
                "agent_id": "functional-example",
                "title": "Functional QA Specialist",
                "roster_slot": 1,
                "task_label": "functional_qa_specialist",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["functional"],
                "case_ids": ["example-workflow.primary-path.desktop"],
            },
            {
                "agent_id": "regression-example",
                "title": "Regression QA Specialist",
                "roster_slot": 1,
                "task_label": "regression_qa_specialist",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["regression"],
                "case_ids": ["example-workflow.regression.desktop"],
            },
            {
                "agent_id": "ux-accessibility-example",
                "title": "UX & Accessibility Specialist",
                "roster_slot": 1,
                "task_label": "ux_accessibility_specialist",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["ux-accessibility"],
                "case_ids": ["example-workflow.ux-keyboard.desktop"],
            }
        ],
    })


def build_plan_input_template(run_id: str) -> dict[str, Any]:
    """New-run coverage intent: physical workers and waits are compiler outputs."""
    value = build_plan_template(run_id)
    value.pop("agent_assignments")
    value.pop("model_capability_blocks", None)
    value["knowledge_policy"] = "explicit"
    return value
