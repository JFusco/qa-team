#!/usr/bin/env python3
"""Boundary tests for exhausted specialist recovery and terminal reduction."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError, seal_artifact
from qa_harness_lib.orchestration import (
    build_orchestration_summary,
    derive_verdicts,
    reduce_next_action,
    validate_attempt_lineages,
    validate_browser_call_sidecars,
    validate_claim_history,
    validate_orchestration_state,
    validate_orchestration_summary,
    validate_recovery_policy,
)
from scripts.tests.unit import test_orchestration_contract as fixtures


class RecoveryFallbackEdgeTests(unittest.TestCase, fixtures.OrchestrationFixtures):
    def setUp(self) -> None:
        self.resources = [self.resource()]
        self.lineages = validate_attempt_lineages([
            self.lineage(with_lead=True, specialist_status="interrupted")
        ])
        self.specialist_claims = validate_claim_history(
            self.claim_history(), self.resources, fixtures.LEAD_ID
        )

    def eligible_and_recovery(self, *, recovered: bool) -> list[dict]:
        return fixtures.RecoveryAndReducerTests._eligible_and_recovery(
            self, recovered=recovered
        )

    def test_failed_or_ineligible_final_interruption_requires_lead_fallback(self) -> None:
        failed_recovery = validate_browser_call_sidecars(
            self.eligible_and_recovery(recovered=False),
            self.specialist_claims,
            self.resources,
        )
        with self.assertRaises(HarnessError):
            validate_recovery_policy(failed_recovery, self.lineages)

        interrupted = self.before("specialist-browser-timeout", 1)
        ineligible = validate_browser_call_sidecars(
            [{
                "before": interrupted,
                "after": self.after(
                    interrupted,
                    status="timed-out",
                    state_class="access-interruption",
                    interruption_reason="browser-timeout",
                    worker_responsive=True,
                ),
            }],
            self.specialist_claims,
            self.resources,
        )
        with self.assertRaises(HarnessError):
            validate_recovery_policy(ineligible, self.lineages)

    def test_state_contract_defers_terminal_fallback_only_for_transitioning_lane(self) -> None:
        readiness = self.before(
            "specialist-readiness",
            1,
            claim_event_id="claim-event-03",
            operation_kind="accessibility-readiness",
        )
        readiness_after = self.after(
            readiness,
            accessibility=self.accessibility(),
        )
        failed_calls = self.eligible_and_recovery(recovered=False)
        failed_calls[0]["before"] = self.before(
            "specialist-timeout",
            2,
            operation="Start context assembly",
            operation_kind="mutating",
            mutation=True,
            repeatability="inspect-before-retry",
            predecessor=readiness_after["content_digest"],
        )
        failed_calls[0]["after"] = self.after(
            failed_calls[0]["before"],
            status="timed-out",
            mutation_outcome="unknown",
            state_class="access-interruption",
            interruption_reason="extension-interruption",
            worker_responsive=True,
        )
        failed_calls[1]["before"] = self.before(
            "specialist-recovery",
            3,
            operation="Reactivate the existing tab and read its accessibility tree",
            operation_kind="access-recovery",
            timeout_ms=10000,
            predecessor=failed_calls[0]["after"]["content_digest"],
            reconciles_call_id=failed_calls[0]["before"]["call_id"],
        )
        failed_calls[1]["after"] = self.after(
            failed_calls[1]["before"],
            status="error",
            state_class="access-interruption",
            interruption_reason="extension-interruption",
            worker_responsive=True,
            access_recovered=False,
        )
        claims = self.claim_history(
            specialist_readiness=(
                readiness["call_id"],
                readiness_after["content_digest"],
            )
        )
        calls = [
            {"before": readiness, "after": readiness_after},
            *failed_calls,
        ]
        lane = seal_artifact({
            "schema_version": fixtures.SCHEMA_VERSION,
            "kind": "orchestration-assignment-lane",
            "assignment_id": fixtures.ASSIGNMENT_ID,
            "revision": 1,
            "status": "fallback-pending",
            "execution_mode": "lead-owned-degraded",
            "dispatch_id": "dispatch-failed-recovery",
            "worker_ref_digest": None,
            "binding_id": None,
            "binding_generation": None,
            "recovery_attempts": 1,
            "open_call_id": None,
            "blocker_id": None,
            "last_transition_id": "transition-failed-recovery",
        })
        document = seal_artifact({
            "schema_version": fixtures.SCHEMA_VERSION,
            "kind": "orchestration-state",
            "run_id": fixtures.RUN_ID,
            "generation": 1,
            "parallel_browser_execution": "auto",
            "plan_digest": fixtures.PLAN_DIGEST,
            "lead_agent_id": fixtures.LEAD_ID,
            "lead": {
                "agent_id": fixtures.LEAD_ID,
                "title": "QA Lead",
                "role": "lead",
            },
            "browser_resources": [self.resource()],
            "browser_bootstrap": self.bootstrap(),
            "assignment_locks": [self.assignment()],
            "assignment_lanes": [lane],
            "authorizations": [],
            "claim_history": claims,
            "attempt_lineages": [
                self.lineage(specialist_status="interrupted")
            ],
            "attachment_leases": [],
            "browser_calls": calls,
            "browser_bindings": [],
            "blockers": [],
        })

        validate_orchestration_state(document)
        validated_calls = validate_browser_call_sidecars(
            calls,
            validate_claim_history(claims, self.resources, fixtures.LEAD_ID),
            self.resources,
        )
        with self.assertRaises(HarnessError):
            validate_recovery_policy(validated_calls, self.lineages)

        reserved = copy.deepcopy(document)
        reserved.pop("content_digest")
        reserved_lane = copy.deepcopy(lane)
        reserved_lane.pop("content_digest")
        reserved_lane.update({
            "status": "reserved",
            "execution_mode": "specialist-owned",
            "recovery_attempts": 0,
            "last_transition_id": "transition-reserved-after-failure",
        })
        reserved["assignment_lanes"] = [seal_artifact(reserved_lane)]
        with self.assertRaisesRegex(HarnessError, "requires Lead fallback"):
            validate_orchestration_state(seal_artifact(reserved))

    def test_second_eligible_interruption_after_recovery_requires_lead_fallback(self) -> None:
        raw = self.eligible_and_recovery(recovered=True)
        second = self.before(
            "second-specialist-interruption",
            3,
            predecessor=raw[-1]["after"]["content_digest"],
        )
        raw.append({
            "before": second,
            "after": self.after(
                second,
                status="timed-out",
                state_class="access-interruption",
                interruption_reason="extension-interruption",
                worker_responsive=True,
            ),
        })
        calls = validate_browser_call_sidecars(
            raw, self.specialist_claims, self.resources
        )
        with self.assertRaises(HarnessError):
            validate_recovery_policy(calls, self.lineages)

    def test_reducer_closes_complete_only_for_a_terminal_state(self) -> None:
        state = fixtures.RecoveryAndReducerTests.reducer_state(self)
        state["incident"] = None
        state = seal_artifact(state)
        self.assertEqual("continue", reduce_next_action(state)["kind"])
        state["terminal"] = True
        state = seal_artifact(state)
        self.assertEqual("close-complete", reduce_next_action(state)["kind"])

    def test_failed_call_cannot_hide_outside_access_interruption(self) -> None:
        before = self.before("hidden-timeout", 1)
        with self.assertRaises(HarnessError):
            validate_browser_call_sidecars(
                [{"before": before, "after": self.after(before, status="timed-out")}],
                self.specialist_claims,
                self.resources,
            )

    def test_recovery_requires_exact_deadline_steps_and_interrupted_call_link(self) -> None:
        first = self.before(
            "interrupted-mutation",
            1,
            operation_kind="mutating",
            mutation=True,
            repeatability="repeat-safe",
        )
        first_after = self.after(
            first,
            status="timed-out",
            mutation_outcome="unknown",
            state_class="access-interruption",
            interruption_reason="extension-interruption",
            worker_responsive=True,
        )
        for override in (
            {"timeout_ms": 9999},
            {"recovery_steps": ["open-new-session", "read-accessibility-tree"]},
            {"reconciles_call_id": "different-call"},
        ):
            with self.subTest(override=override):
                recovery = self.before(
                    "recovery-probe",
                    2,
                    operation_kind="access-recovery",
                    timeout_ms=override.get("timeout_ms", 10000),
                    predecessor=first_after["content_digest"],
                    reconciles_call_id=override.get(
                        "reconciles_call_id", first["call_id"]
                    ),
                    recovery_steps=override.get("recovery_steps"),
                )
                with self.assertRaises(HarnessError):
                    validate_browser_call_sidecars(
                        [
                            {"before": first, "after": first_after},
                            {
                                "before": recovery,
                                "after": self.after(
                                    recovery,
                                    access_recovered=True,
                                    accessibility=self.accessibility(),
                                    reconciled_mutation_outcome="not-applied",
                                ),
                            },
                        ],
                        self.specialist_claims,
                        self.resources,
                    )

    def test_browser_calls_cannot_return_to_revoked_specialist_after_lead(self) -> None:
        claims, raw = AggregateAndFallbackTests.fallback_calls(self)
        stale = self.before(
            "stale-specialist-after-lead",
            6,
            predecessor=raw[-1]["after"]["content_digest"],
        )
        raw.append({"before": stale, "after": self.after(stale)})
        validated_claims = validate_claim_history(
            claims, self.resources, fixtures.LEAD_ID
        )
        calls = validate_browser_call_sidecars(
            raw, validated_claims, self.resources
        )
        with self.assertRaises(HarnessError):
            validate_recovery_policy(calls, self.lineages)


class AggregateAndFallbackTests(
    unittest.TestCase, fixtures.OrchestrationFixtures
):
    def fallback_calls(self) -> tuple[list[dict], list[dict]]:
        specialist_ready = self.before(
            "specialist-readiness",
            1,
            claim_event_id="claim-event-03",
            operation="Read the exact specialist tab accessibility tree",
            operation_kind="accessibility-readiness",
        )
        specialist_ready_after = self.after(
            specialist_ready, accessibility=self.accessibility()
        )
        first = self.before(
            "specialist-timeout",
            2,
            operation="Start context assembly",
            operation_kind="mutating",
            mutation=True,
            repeatability="inspect-before-retry",
            predecessor=specialist_ready_after["content_digest"],
        )
        first_after = self.after(
            first,
            status="timed-out",
            mutation_outcome="unknown",
            state_class="access-interruption",
            interruption_reason="browser-timeout",
            worker_responsive=True,
        )
        lead_ready = self.before(
            "lead-readiness",
            3,
            owner=fixtures.LEAD_ID,
            claim_id="claim-lead",
            claim_event_id="claim-event-08",
            generation=2,
            operation_kind="accessibility-readiness",
            predecessor=first_after["content_digest"],
        )
        lead_ready_after = self.after(
            lead_ready, accessibility=self.accessibility(owner=fixtures.LEAD_ID)
        )
        observed = self.before(
            "lead-context-state",
            4,
            owner=fixtures.LEAD_ID,
            claim_id="claim-lead",
            claim_event_id="claim-event-09",
            generation=2,
            operation="Inspect context assembly status",
            predecessor=lead_ready_after["content_digest"],
        )
        observed_after = self.after(
            observed, resulting_state="Context assembly reached started."
        )
        stop = self.before(
            "lead-stop",
            5,
            owner=fixtures.LEAD_ID,
            claim_id="claim-lead",
            claim_event_id="claim-event-09",
            generation=2,
            operation="Confirm Stop",
            operation_kind="mutating",
            mutation=True,
            repeatability="inspect-before-retry",
            predecessor=observed_after["content_digest"],
        )
        stopped = self.after(
            stop,
            mutation_outcome="applied",
            state_class="terminal",
            resulting_state="Stop reached terminal Cancelled.",
        )
        return self.claim_history(
            with_lead=True,
            specialist_readiness=(
                specialist_ready["call_id"],
                specialist_ready_after["content_digest"],
            ),
            lead_readiness=(
                lead_ready["call_id"], lead_ready_after["content_digest"]
            ),
        ), [
            {"before": specialist_ready, "after": specialist_ready_after},
            {"before": first, "after": first_after},
            {"before": lead_ready, "after": lead_ready_after},
            {"before": observed, "after": observed_after},
            {"before": stop, "after": stopped},
        ]

    def test_current_run_lead_fallback_is_recovered_without_duplicate_lineage(self) -> None:
        claims, calls = self.fallback_calls()
        document = seal_artifact({
            "schema_version": fixtures.SCHEMA_VERSION,
            "kind": "orchestration-state",
            "run_id": fixtures.RUN_ID,
            "generation": 0,
            "parallel_browser_execution": "auto",
            "plan_digest": fixtures.PLAN_DIGEST,
            "lead_agent_id": fixtures.LEAD_ID,
            "lead": {
                "agent_id": fixtures.LEAD_ID,
                "title": "QA Lead",
                "role": "lead",
            },
            "browser_resources": [self.resource()],
            "browser_bootstrap": self.bootstrap(),
            "assignment_locks": [self.assignment()],
            "assignment_lanes": [seal_artifact({
                "schema_version": fixtures.SCHEMA_VERSION,
                "kind": "orchestration-assignment-lane",
                "assignment_id": fixtures.ASSIGNMENT_ID,
                "revision": 1,
                "status": "completed",
                "execution_mode": "lead-owned-degraded",
                "dispatch_id": "dispatch-current-run-fallback",
                "worker_ref_digest": None,
                "binding_id": None,
                "binding_generation": None,
                "recovery_attempts": 1,
                "open_call_id": None,
                "blocker_id": None,
                "last_transition_id": "complete-current-run-fallback",
            })],
            "authorizations": [],
            "claim_history": claims,
            "attempt_lineages": [
                self.lineage(with_lead=True, specialist_status="interrupted")
            ],
            "attachment_leases": [],
            "browser_calls": calls,
            "browser_bindings": [],
            "blockers": [],
        })
        validate_orchestration_state(document)
        self.assertIn(
            "Context assembly reached started",
            calls[3]["after"]["resulting_state"],
        )
        self.assertIn("Cancelled", calls[4]["after"]["resulting_state"])
        verdicts = derive_verdicts({
            "coverage": [
                {"case_id": "context-start", "critical": True, "status": "pass"},
                {"case_id": "context-stop", "critical": True, "status": "pass"},
            ],
            "findings": [],
            "blockers": [],
            "orchestration_incidents": [
                {"incident_id": "worker-timeout", "status": "recovered"}
            ],
        })
        self.assertEqual({
            "product_verdict": "pass",
            "qa_orchestration_status": "recovered",
            "completion_status": "complete",
        }, verdicts)
        lineage = document["attempt_lineages"]
        self.assertEqual(1, len(lineage))
        self.assertEqual(
            1, len({item["cleanup_artifact_id"] for item in lineage})
        )
        self.assertNotIn(
            "model",
            json.dumps({"document": document, "verdicts": verdicts}).lower(),
        )

    def test_observed_coverage_failure_cannot_reduce_to_product_pass(self) -> None:
        base = {
            "findings": [],
            "blockers": [],
            "orchestration_incidents": [],
        }
        noncritical = derive_verdicts({
            **base,
            "coverage": [
                {"case_id": "device-target-create", "critical": False, "status": "fail"}
            ],
        })
        critical = derive_verdicts({
            **base,
            "coverage": [
                {"case_id": "device-target-delete", "critical": True, "status": "fail"}
            ],
        })

        self.assertEqual("pass-with-issues", noncritical["product_verdict"])
        self.assertEqual("complete", noncritical["completion_status"])
        self.assertEqual("fail", critical["product_verdict"])
        self.assertEqual("complete", critical["completion_status"])

    def test_orchestration_summary_is_sealed_and_binds_last_action(self) -> None:
        state = fixtures.RecoveryAndReducerTests.reducer_state(self)
        action = reduce_next_action(state)
        summary = build_orchestration_summary(
            fixtures.RUN_ID,
            [],
            [{"incident_id": "worker-timeout", "status": "recovered"}],
            last_reducer_action=action,
        )
        self.assertEqual(
            summary,
            validate_orchestration_summary(
                summary, expected_run_id=fixtures.RUN_ID
            ),
        )
        forged = copy.deepcopy(summary)
        forged["last_reducer_action"]["reason_code"] = "keep-going"
        forged = seal_artifact({
            key: value
            for key, value in forged.items()
            if key != "content_digest"
        })
        with self.assertRaises(HarnessError):
            validate_orchestration_summary(forged)


if __name__ == "__main__":
    unittest.main()
