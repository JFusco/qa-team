#!/usr/bin/env python3
"""Shared plan and CMS fixtures for QA harness tests."""

from __future__ import annotations

import copy

import qa_harness as qh
from scripts.tests.unit.deployment_fixtures import deployment_identity


def _bind_workflow_sources(plan: dict, intake: dict) -> dict:
    """Bind workflow source descriptors into the sealed intake authority."""

    descriptors = {
        (item["source"]["kind"], item["source"]["reference"])
        for workflow in plan["workflows"]
        for group in (
            workflow["prerequisites"],
            workflow["steps"],
            workflow["transitions"],
        )
        for item in group
        if item["source"]["kind"] in {"requirement", "user-instruction"}
    }
    value = copy.deepcopy(intake)
    value.pop("content_digest", None)
    value["discovery_boundary"]["target"]["deployment_identity"] = copy.deepcopy(plan["contract"]["target"]["deployment_identity"])
    value["discovery_boundary"]["requirement_sources"] = [
        {"kind": kind, "reference": reference}
        for kind, reference in sorted(descriptors)
    ]
    return qh.seal_artifact(value)


def refresh_plan_knowledge(plan: dict) -> dict:
    """Overwrite fixture knowledge edges with the harness risk/scope projection."""

    by_role: dict[str, list[dict]] = {}
    for assignment in plan["agent_assignments"]:
        roles = assignment.get("roles", [])
        if len(roles) == 1:
            by_role.setdefault(roles[0], []).append(assignment)
    for role, assignments in by_role.items():
        for roster_slot, assignment in enumerate(
            sorted(assignments, key=lambda item: item["agent_id"]), start=1
        ):
            identity = qh.build_assignment_identity(
                assignment["agent_id"], role, roster_slot
            )
            assignment.update(
                {
                    field: identity[field]
                    for field in ("title", "roster_slot", "task_label")
                }
            )
    projected = qh.project_knowledge_dependencies(plan)
    plan["agent_assignments"] = projected["agent_assignments"]
    return plan


def refresh_plan_intake(plan: dict, *, signals: list[str] | None = None) -> dict:
    """Rebind the default no-interview intake after a fixture changes its contract."""

    contract = plan["contract"]
    contract["target"]["deployment_identity"]["url"] = contract["target"]["base_url"]
    intake = qh.build_intake_template(
        plan["run_id"],
        objective=contract["objective"],
        base_url=contract["target"]["base_url"],
        deployment_identity=contract["target"]["deployment_identity"],
        environment=contract["target"]["environment"],
        environment_class=contract["target"]["environment_class"],
        allowed_origins=copy.deepcopy(contract["target"]["allowed_origins"]),
        browser_profile_id=contract["browser_profiles"][0]["profile_id"],
        persona_id=contract["personas"][0]["persona_id"],
        mutation_policy=contract["safety"]["mutation_policy"],
        test_data_namespace=contract["safety"]["test_data_namespace"],
        forbidden_actions=copy.deepcopy(contract["safety"]["forbidden_actions"]),
        cleanup=contract["safety"]["cleanup"],
    )
    intake["complexity"]["signals"] = signals or (
        ["cms"] if "cms_authoring" in contract else ["multi-step"]
    )
    owners = {case["owner"] for case in plan["coverage"]}
    discovery_status = contract["discovery"]["status"]
    for assessment in intake["role_assessments"]:
        role = assessment["role"]
        required = (
            discovery_status in {"performed", "blocked"}
            if role == "mapper"
            else role in owners
        )
        assessment["status"] = "required" if required else "not-needed"
        assessment["reasons"] = [
            "The fixture routes this role." if required else "The fixture does not route this role."
        ]
    contract["intake"] = _bind_workflow_sources(plan, intake)
    return refresh_plan_knowledge(plan)

def plan_fixture(*, mode: str = "auto") -> dict:
    ticketing: dict = {
        "mode": mode,
        "required_evidence": ["ui", "console", "network"],
        "max_new_tickets": 10,
        "max_write_attempts": 2,
    }
    if mode == "auto":
        ticketing.update(
            {
                "authorization_source": "user-request",
                "target": {
                    "target_id": "github-main",
                    "provider": "github",
                    "owner": "Example",
                    "repo": "Web-App",
                    "visibility": "private",
                    "private_route_authorized": False,
                },
            }
        )
    plan = {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "plan",
        "run_id": "checkout-run-001",
        "contract": {
            "objective": "Validate checkout persistence.",
            "intake": qh.build_intake_template(
                "checkout-run-001",
                objective="Validate checkout persistence.",
                base_url="https://staging.example.test",
                environment="staging",
                environment_class="staging",
                allowed_origins=["https://staging.example.test"],
                browser_profile_id="chrome-desktop",
                persona_id="buyer",
                mutation_policy="test-data-only",
                test_data_namespace="qa-checkout",
                forbidden_actions=["real-purchase"],
                cleanup="required",
            ),
            "completion_tier": "targeted-regression",
            "scope": [
                {
                    "scope_id": "checkout",
                    "kind": "workflow",
                    "critical": True,
                    "includes": ["cart", "payment"],
                    "excludes": [],
                }
            ],
            "target": {
                "base_url": "https://staging.example.test",
                "environment": "staging",
                "environment_class": "staging",
                "build_ref": "git:abc123",
                "git_sha": "a" * 40,
                "deployment_identity": deployment_identity(),
                "allowed_origins": ["https://staging.example.test"],
            },
            "browser_profiles": [
                {
                    "profile_id": "chrome-desktop",
                    "browser": "chromium",
                    "version": qh.CHROMIUM_VERSION,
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
                    "persona_id": "buyer",
                    "test_account_ref": "qa-buyer-a",
                    "storage_state_path": "/tmp/qa-buyer-storage-state.json",
                }
            ],
            "capture": {
                "screenshots": "required",
                "adapter": "playwright",
                "playwright_version": qh.PLAYWRIGHT_VERSION,
                "browser_engine": "chromium",
                "initial_index_path": "capture-index.json",
                "retest_index_path": "retest-capture-index.json",
                "repro_specs": [
                    {
                        "spec_id": "checkout-repro",
                        "assertion_timeout_ms": 10000,
                        "steps": [
                            {"kind": "action", "action": "goto", "url": "/checkout"},
                            {
                                "kind": "checkpoint",
                                "checkpoint_id": "observed-bug",
                                "filename": "02-observed-bug.png",
                                "locator": {"strategy": "css", "value": "main"},
                                "assertion": {"type": "visible"},
                                "masks": [],
                            },
                        ],
                    }
                ],
            },
            "safety": {
                "mutation_policy": "test-data-only",
                "test_data_namespace": "qa-checkout",
                "forbidden_actions": ["real-purchase"],
                "cleanup": "required",
            },
            "discovery": {
                "policy": "risk-triggered",
                "status": "not-required",
                "reasons": ["The checkout workflow is defined by the test requirement."],
                "evidence": [],
                "unknowns": [],
                "cleanup": {
                    "status": "not-required",
                    "evidence": [],
                    "artifacts": [],
                    "notes": "No discovery session was needed.",
                },
            },
            "ticketing": ticketing,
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
                "workflow_id": "place-order",
                "title": "Place an order",
                "prerequisites": [
                    {
                        "prerequisite_id": "cart-has-item",
                        "statement": "The buyer has one synthetic item in the cart.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    }
                ],
                "entry_step_ids": ["open-checkout"],
                "terminal_step_ids": ["submit-order"],
                "steps": [
                    {
                        "step_id": "open-checkout",
                        "action": "Open checkout.",
                        "expected_state": "Checkout displays the synthetic cart.",
                        "execution": [
                            {
                                "operation_id": "open-checkout-page",
                                "action": "navigate",
                                "target": {"kind": "url", "value": "/checkout"},
                                "parameters": {},
                                "expected": {"predicate": "url-equals", "value": "/checkout"},
                                "mutation": "none",
                                "timeout_ms": 30000,
                            }
                        ],
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                    {
                        "step_id": "review-payment",
                        "action": "Review the payment step.",
                        "expected_state": "A valid synthetic payment can proceed.",
                        "execution": [
                            {
                                "operation_id": "inspect-payment-step",
                                "action": "assert-visible",
                                "target": {"kind": "role", "role": "heading", "name": "Payment", "exact": True},
                                "parameters": {},
                                "expected": {"predicate": "visible", "value": True},
                                "mutation": "none",
                                "timeout_ms": 10000,
                            }
                        ],
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                    {
                        "step_id": "submit-order",
                        "action": "Submit the order.",
                        "expected_state": "Exactly one synthetic order is created.",
                        "execution": [
                            {
                                "operation_id": "submit-synthetic-order",
                                "action": "click",
                                "target": {"kind": "role", "role": "button", "name": "Place order", "exact": True},
                                "parameters": {},
                                "expected": {"predicate": "mutation-applied", "value": True},
                                "mutation": "create",
                                "timeout_ms": 30000,
                            }
                        ],
                        "source": {"kind": "requirement", "reference": "one-order-per-submit"},
                    },
                ],
                "transitions": [
                    {
                        "transition_id": "checkout-to-payment",
                        "from_step_id": "open-checkout",
                        "to_step_id": "review-payment",
                        "condition": "Required checkout inputs are valid.",
                        "unmet_behavior": "Progression is blocked with field-level validation.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                    {
                        "transition_id": "payment-to-submit",
                        "from_step_id": "review-payment",
                        "to_step_id": "submit-order",
                        "condition": "Synthetic payment details are accepted.",
                        "unmet_behavior": "Submission remains blocked with a recoverable error.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                ],
            }
        ],
        "coverage": [
            {
                "case_id": "checkout.rapid-submit.desktop",
                "scope_id": "checkout",
                "module_id": "payment",
                "workflow_id": "place-order",
                "scenario_id": "rapid-submit",
                "title": "Rapid submit creates one order",
                "risk": "critical",
                "critical": True,
                "owner": "functional",
                "variants": {"browser_profile": "chrome-desktop", "persona": "buyer"},
                "expected_invariants": ["one-order-per-submit"],
                "required_evidence": ["ui", "console", "network"],
                "capture_spec_id": "checkout-repro",
                "checkpoints": [
                    {"checkpoint_id": "open", "workflow_step_id": "open-checkout"},
                    {
                        "checkpoint_id": "payment-ready",
                        "workflow_step_id": "review-payment",
                        "via_transition_id": "checkout-to-payment",
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "workflow_step_id": "submit-order",
                        "via_transition_id": "payment-to-submit",
                    },
                ],
            },
            {
                "case_id": "checkout.regression.desktop",
                "scope_id": "checkout",
                "module_id": "payment",
                "workflow_id": "place-order",
                "scenario_id": "adjacent-regression",
                "title": "Adjacent checkout baseline remains intact",
                "risk": "low",
                "critical": False,
                "owner": "regression",
                "variants": {"browser_profile": "chrome-desktop", "persona": "buyer"},
                "expected_invariants": ["checkout-baseline-intact"],
                "required_evidence": ["ui"],
                "capture_spec_id": "checkout-repro",
                "checkpoints": [
                    {"checkpoint_id": "open", "workflow_step_id": "open-checkout"},
                    {
                        "checkpoint_id": "payment-ready",
                        "workflow_step_id": "review-payment",
                        "via_transition_id": "checkout-to-payment",
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "workflow_step_id": "submit-order",
                        "via_transition_id": "payment-to-submit",
                    },
                ],
            },
            {
                "case_id": "checkout.ux.desktop",
                "scope_id": "checkout",
                "module_id": "payment",
                "workflow_id": "place-order",
                "scenario_id": "keyboard-usability",
                "title": "Checkout remains keyboard usable",
                "risk": "low",
                "critical": False,
                "owner": "ux-accessibility",
                "variants": {"browser_profile": "chrome-desktop", "persona": "buyer"},
                "expected_invariants": ["checkout-keyboard-usable"],
                "required_evidence": ["ui", "accessibility"],
                "capture_spec_id": "checkout-repro",
                "checkpoints": [
                    {"checkpoint_id": "open", "workflow_step_id": "open-checkout"},
                    {
                        "checkpoint_id": "payment-ready",
                        "workflow_step_id": "review-payment",
                        "via_transition_id": "checkout-to-payment",
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "workflow_step_id": "submit-order",
                        "via_transition_id": "payment-to-submit",
                    },
                ],
            },
        ],
        "agent_assignments": [
            {
                "agent_id": "functional-a",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["functional"],
                "case_ids": ["checkout.rapid-submit.desktop"],
            },
            {
                "agent_id": "regression-a",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["regression"],
                "case_ids": ["checkout.regression.desktop"],
            },
            {
                "agent_id": "ux-accessibility-a",
                "model": "gpt-6-luna",
                "reasoning_effort": "high",
                "roles": ["ux-accessibility"],
                "case_ids": ["checkout.ux.desktop"],
            },
        ],
    }
    plan["contract"]["intake"] = _bind_workflow_sources(
        plan, plan["contract"]["intake"]
    )
    return refresh_plan_knowledge(plan)

def remediation_plan_fixture() -> dict:
    plan = plan_fixture()
    plan["contract"]["remediation"] = {
        "mode": "auto",
        "authorization_source": "user-request",
        "delivery": "pr-per-root-cause",
        "eligibility": "safe-eligible",
        "max_fix_attempts": 2,
        "ticket_lifecycle": "link-and-leave-open",
        "branch_prefix": "codex/qa-fix-",
        "source_repository": {
            "provider": "github",
            "path": "/tmp/example-web-app",
            "base_branch": "main",
            "base_sha": "a" * 40,
            "owner": "Example",
            "repo": "Web-App",
        },
        "commit_policy": {
            "source": "conventional-commits",
            "validator_argv": [],
            "subject_max_length": 72,
        },
        "pull_request": {
            "template_version": qh.PR_TEMPLATE_VERSION,
            "template_source": "built-in",
            "required_sections": [
                "Summary",
                "Root Cause",
                "Changes",
                "Linked Findings and Tickets",
                "Repository Checks",
                "Browser Retest",
                "Evidence",
                "Risk and Regression Scope",
                "Rollback",
                "Checklist",
            ],
            "draft_first": True,
        },
        "verification": {
            "preview_policy": "preferred",
            "local_fallback": "trusted-project-command",
        },
    }
    return plan

def cms_plan_fixture(*, publish_boundary: str = "draft-only") -> dict:
    plan = plan_fixture(mode="draft")
    plan["contract"]["completion_tier"] = "focused"
    plan["coverage"] = [plan["coverage"][0]]
    case = plan["coverage"][0]
    case.update(
        {
            "owner": "cms-authoring",
            "scenario_id": "cms-setting-authoring",
            "title": "CMS settings can be authored and restored",
            "cms_case_kind": (
                "publish-propagation"
                if publish_boundary == "authorized-publish"
                else "field-authoring"
            ),
            "cms_actor_roles": (
                ["author", "publisher"]
                if publish_boundary == "authorized-publish"
                else ["author"]
            ),
        }
    )
    plan["agent_assignments"] = [
        {
            "agent_id": "cms-author-a",
            "model": "gpt-6-luna",
            "reasoning_effort": "high",
            "roles": ["cms-authoring"],
            "case_ids": [case["case_id"]],
        }
    ]
    plan["contract"]["cms_authoring"] = {
        "platform": {
            "product": "optimizely-paas",
            "version": "12.22.3",
            "release_marker": "cms-12.22.3",
            "authoring_surface": "all-properties",
            "identity_coordinates": {
                "site": "staging-site",
                "draft_context": "primary-draft",
            },
            "identity_evidence": [
                {
                    "field": field,
                    "source": "user-instruction",
                    "reference": f"cms-platform-{field}",
                }
                for field in (
                    "product",
                    "version",
                    "release-marker",
                    "authoring-surface",
                )
            ],
        },
        "cms_base_url": "https://staging.example.test/episerver/cms",
        "actors": {"author": "buyer", "publisher": "buyer"},
        "workflow": {"mode": "none"},
        "allowed_content_refs": [
            {
                "ref_id": "announcement-bar",
                "coordinates": {
                    "content_link": "42_123",
                    "version": "7",
                    "language": "en-US",
                },
            }
        ],
        "publication": {
            "boundary": publish_boundary,
            "mode": "single-content",
            "affected_ref_ids": ["announcement-bar"],
            "target": (
                {"site_hostname": "staging.example.test", "language": "en-US"}
                if publish_boundary == "authorized-publish"
                else None
            ),
            "restore_required": True,
        },
        "corroboration": {"mode": "none"},
    }
    plan["contract"]["safety"]["forbidden_actions"] += [
        "delete-content",
        "full-republish",
        "scheduled-publish",
        "site-wide-publish",
        "unpublish",
    ]
    if publish_boundary == "authorized-publish":
        plan["contract"]["safety"].update(
            {
                "mutation_policy": "authorized-consequential",
                "authorization_source": "cms-nonproduction-blanket-publish-grant",
                "cleanup": "required",
            }
        )
    refresh_plan_intake(plan, signals=["cms", "multi-step"])
    return plan

def cms_publish_trace_fixture(plan: dict, *, cleanup_evidence_id: str = "ev-a-cleanup") -> tuple[dict, list[dict]]:
    phases = [
        "identified",
        "original-captured",
        "draft-mutated",
        "publish-submitted",
        "publish-complete",
        "changed-render-verified",
        "original-restored",
        "restore-publish-complete",
        "restored-render-verified",
        "cleanup-complete",
    ]
    original_digest = "sha256:" + "1" * 64
    changed_digest = "sha256:" + "2" * 64
    evidence: list[dict] = []
    events: list[dict] = []
    target = plan["contract"]["cms_authoring"]["publication"]["target"]
    for index, phase in enumerate(phases):
        evidence_id = cleanup_evidence_id if phase == "cleanup-complete" else f"ev-cms-{index:02d}"
        if phase != "cleanup-complete":
            evidence.append(
                {
                    "evidence_id": evidence_id,
                    "kind": "network" if phase in {"publish-submitted", "publish-complete", "restore-publish-complete"} else "ui",
                    "summary": f"Observed CMS lifecycle phase {phase}.",
                    "redaction_status": "reviewed-safe",
                }
            )
        restored_phase = phase in {
            "original-restored",
            "restore-publish-complete",
            "restored-render-verified",
            "cleanup-complete",
        }
        event = {
            "phase": phase,
            "actor_role": (
                "publisher"
                if phase in {"publish-submitted", "publish-complete", "restore-publish-complete"}
                else "author"
            ),
            "persona_id": "buyer",
            "occurred_at": f"2026-09-04T16:{index:02d}:00Z",
            "revision_id": f"revision-{index}",
            "value_digest": original_digest if restored_phase or index < 2 else changed_digest,
            "evidence_ids": [evidence_id],
        }
        if phase in {"publish-submitted", "publish-complete", "restore-publish-complete"}:
            event["publish_job"] = {
                "job_id": "publish-job" if phase != "restore-publish-complete" else "restore-job",
                "status": "submitted" if phase == "publish-submitted" else "succeeded",
                "target": copy.deepcopy(target),
                "mode": "immediate",
                "scope": "content",
            }
        events.append(event)
    return (
        {
            "adapter_id": "optimizely-paas-cms12",
            "refs": [
                {
                    "ref_id": "announcement-bar",
                    "last_phase": "cleanup-complete",
                    "events": events,
                }
            ],
        },
        evidence,
    )
