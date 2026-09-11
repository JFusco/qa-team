#!/usr/bin/env python3
"""Focused coverage for browser ownership, recovery, and orchestration reduction."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.constants import SCHEMA_VERSION, SKILL_VERSION
from qa_harness_lib.core import HarnessError, seal_artifact
from qa_harness_lib.orchestration import (
    assess_authorized_intermediate,
    build_orchestration_summary,
    derive_verdicts,
    initialize_run_layout,
    persist_browser_call_after,
    persist_browser_call_before,
    reduce_next_action,
    validate_accessibility_snapshot,
    validate_attempt_lineages,
    validate_browser_call_before,
    validate_browser_call_sidecars,
    validate_browser_resources,
    validate_claim_history,
    validate_orchestration_state,
    validate_orchestration_summary,
    validate_recovery_policy,
    validate_run_layout,
    validate_serialization_locks,
)
from scripts.tests.unit.harness_browser_fixtures import bootstrap_decision_for_setup
RUN_ID = "orchestration-run"
LEAD_ID = "lead"
SPECIALIST_ID = "functional-a"
ASSIGNMENT_ID = "assignment-a"
LINEAGE_ID = "lineage-a"
RESOURCE_ID = "browser-a"
PLAN_DIGEST = "sha256:" + "0" * 64


class OrchestrationFixtures:
    def resource(self, *, resource_id: str = RESOURCE_ID, tab_id: str = "tab-01", auth: str = "auth-a") -> dict:
        return {
            "resource_id": resource_id,
            "browser_id": "chrome",
            "tab_id": tab_id,
            "tab_id_source": "provider-tab-id",
            "browser_identity": {
                "browser_family": "chrome",
                "profile_name": "QA",
                "extension_instance_id": "orchestration-extension",
            },
            "session_aliases": [
                {"agent_id": LEAD_ID, "session_browser_id": "lead-browser"},
                {"agent_id": SPECIALIST_ID, "session_browser_id": "specialist-browser"},
                {"agent_id": ASSIGNMENT_ID, "session_browser_id": "assignment-browser"},
            ],
            "authentication_state_id": auth,
            "allowed_origins": ["https://qa.example.test"],
            "capture_capability": "available",
        }

    def accessibility(
        self, *, surface: str = "document", tab_id: str = "tab-01",
        owner: str = SPECIALIST_ID,
    ) -> dict:
        return {
            "browser_id": "chrome",
            "tab_id": tab_id,
            "session_browser_id": (
                "lead-browser" if owner == LEAD_ID else "specialist-browser"
            ),
            "origin": "https://qa.example.test",
            "surface_kind": surface,
            "readable": True,
            "attributable": True,
            "control_plane_only": True,
            "summary": "The exact claimed tab exposed a readable accessibility tree.",
        }

    def claim_event(
        self,
        event_type: str,
        sequence: int,
        owner: str,
        claim_id: str,
        generation: int,
        *,
        predecessor: str | None = None,
        resource_id: str = RESOURCE_ID,
        tab_id: str = "tab-01",
        accessibility: dict | None = None,
        readiness_call_id: str | None = None,
        readiness_after_digest: str | None = None,
    ) -> dict:
        actor = LEAD_ID if event_type in {"claim-granted", "release-confirmed", "revoked"} else owner
        value = {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-claim-event",
            "run_id": RUN_ID,
            "event_id": f"claim-event-{sequence:02d}",
            "sequence": sequence,
            "event_type": event_type,
            "actor_agent_id": actor,
            "owner_agent_id": owner,
            "assignment_id": ASSIGNMENT_ID,
            "attempt_lineage_id": LINEAGE_ID,
            "resource_id": resource_id,
            "browser_id": "chrome",
            "tab_id": tab_id,
            "session_browser_id": (
                "lead-browser" if owner == LEAD_ID else "specialist-browser"
            ),
            "claim_id": claim_id,
            "lease_generation": generation,
        }
        if predecessor is not None:
            value["predecessor_digest"] = predecessor
        if accessibility is not None:
            value["accessibility"] = accessibility
        if event_type == "accessibility-verified":
            value["readiness_call_id"] = readiness_call_id or f"{owner}-readiness"
            value["readiness_after_digest"] = (
                readiness_after_digest or "sha256:" + "0" * 64
            )
        return seal_artifact(value)

    def claim_history(
        self,
        *,
        with_lead: bool = False,
        specialist_readiness: tuple[str, str] | None = None,
        lead_readiness: tuple[str, str] | None = None,
    ) -> list[dict]:
        events: list[dict] = []
        for event_type in ("claim-requested", "claim-granted", "claim-accepted", "accessibility-verified"):
            events.append(
                self.claim_event(
                    event_type,
                    len(events) + 1,
                    SPECIALIST_ID,
                    "claim-specialist",
                    1,
                    predecessor=events[-1]["content_digest"] if events else None,
                    accessibility=self.accessibility() if event_type == "accessibility-verified" else None,
                    readiness_call_id=(specialist_readiness or (None, None))[0],
                    readiness_after_digest=(specialist_readiness or (None, None))[1],
                )
            )
        if not with_lead:
            return events
        events.append(
            self.claim_event(
                "revoked",
                len(events) + 1,
                SPECIALIST_ID,
                "claim-specialist",
                1,
                predecessor=events[-1]["content_digest"],
            )
        )
        for event_type in ("claim-requested", "claim-granted", "claim-accepted", "accessibility-verified"):
            events.append(
                self.claim_event(
                    event_type,
                    len(events) + 1,
                    LEAD_ID,
                    "claim-lead",
                    2,
                    predecessor=events[-1]["content_digest"],
                    accessibility=self.accessibility(owner=LEAD_ID) if event_type == "accessibility-verified" else None,
                    readiness_call_id=(lead_readiness or (None, None))[0],
                    readiness_after_digest=(lead_readiness or (None, None))[1],
                )
            )
        return events

    def before(
        self,
        call_id: str,
        sequence: int,
        *,
        owner: str = SPECIALIST_ID,
        claim_id: str = "claim-specialist",
        claim_event_id: str = "claim-event-04",
        generation: int = 1,
        operation: str = "Inspect the page",
        operation_kind: str = "read-only",
        mutation: bool = False,
        timeout_ms: int = 30000,
        repeatability: str = "repeat-safe",
        predecessor: str | None = None,
        replay_of: str | None = None,
        reconciles_call_id: str | None = None,
        recovery_steps: list[str] | None = None,
        authorization_id: str | None = None,
        action_id: str | None = None,
    ) -> dict:
        value = {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-call-before",
            "run_id": RUN_ID,
            "call_id": call_id,
            "sequence": sequence,
            "resource_id": RESOURCE_ID,
            "browser_id": "chrome",
            "tab_id": "tab-01",
            "session_browser_id": (
                "lead-browser" if owner == LEAD_ID else "specialist-browser"
            ),
            "claim_id": claim_id,
            "claim_event_id": claim_event_id,
            "lease_generation": generation,
            "owner_agent_id": owner,
            "executor_agent_id": owner,
            "executor_role": "lead" if owner == LEAD_ID else "specialist",
            "executor": {
                "agent_id": owner,
                "name": "Quinn" if owner == LEAD_ID else "Theo",
                "title": "QA Lead" if owner == LEAD_ID else "Functional QA Specialist",
                "role": "lead" if owner == LEAD_ID else "functional",
            },
            "assignment_id": ASSIGNMENT_ID,
            "attempt_lineage_id": LINEAGE_ID,
            "operation": operation,
            "operation_kind": operation_kind,
            "mutation_intent": mutation,
            "timeout_ms": timeout_ms,
            "repeatability": repeatability,
            "intended_effect": "Reach the assigned checkpoint.",
            "expected_state": "The next observable application state.",
        }
        if predecessor is not None:
            value["predecessor_digest"] = predecessor
        if replay_of is not None:
            value["replay_of_call_id"] = replay_of
        if reconciles_call_id is not None:
            value["reconciles_call_id"] = reconciles_call_id
        if operation_kind == "access-recovery":
            value["recovery_steps"] = recovery_steps or [
                "reactivate-existing-tab",
                "read-accessibility-tree",
            ]
        if authorization_id is not None:
            value["authorization_id"] = authorization_id
        if action_id is not None:
            value["action_id"] = action_id
        return seal_artifact(value)

    def bootstrap(self) -> dict:
        return bootstrap_decision_for_setup(
            RUN_ID,
            PLAN_DIGEST,
            {"agent_assignments": []},
            {
                "assignments": [self.assignment()],
                "browser_resources": [self.resource()],
            },
        )

    def after(
        self,
        before: dict,
        *,
        status: str = "completed",
        mutation_outcome: str | None = None,
        state_class: str = "ordinary",
        resulting_state: str = "The expected state was observed.",
        interruption_reason: str | None = None,
        worker_responsive: bool | None = None,
        accessibility: dict | None = None,
        authorized_intermediate: dict | None = None,
        access_recovered: bool | None = None,
        reconciled_mutation_outcome: str | None = None,
    ) -> dict:
        value = {
            "schema_version": SCHEMA_VERSION,
            "kind": "browser-call-after",
            "run_id": RUN_ID,
            "call_id": before["call_id"],
            "sequence": before["sequence"],
            "resource_id": before["resource_id"],
            "browser_id": before["browser_id"],
            "tab_id": before["tab_id"],
            "session_browser_id": before["session_browser_id"],
            "claim_id": before["claim_id"],
            "claim_event_id": before["claim_event_id"],
            "lease_generation": before["lease_generation"],
            "owner_agent_id": before["owner_agent_id"],
            "executor_agent_id": before["executor_agent_id"],
            "executor_role": before["executor_role"],
            "executor": before["executor"],
            "assignment_id": before["assignment_id"],
            "attempt_lineage_id": before["attempt_lineage_id"],
            "before_digest": before["content_digest"],
            "status": status,
            "mutation_outcome": (
                mutation_outcome
                if mutation_outcome is not None
                else "unknown"
                if before["mutation_intent"]
                else "not-applicable"
            ),
            "state_class": state_class,
            "resulting_state": resulting_state,
            "evidence_ids": [],
        }
        optional = {
            "interruption_reason": interruption_reason,
            "worker_responsive": worker_responsive,
            "accessibility": accessibility,
            "authorized_intermediate": authorized_intermediate,
            "access_recovered": access_recovered,
            "reconciled_mutation_outcome": reconciled_mutation_outcome,
        }
        value.update({key: item for key, item in optional.items() if item is not None})
        return seal_artifact(value)

    def assignment(self) -> dict:
        return {
            "assignment_id": ASSIGNMENT_ID,
            "name": "Theo",
            "title": "Functional QA Specialist",
            "roster_slot": 1,
            "task_label": "theo_functional_qa_specialist",
            "role": "functional",
            "attempt_lineage_id": LINEAGE_ID,
            "case_ids": ["case-a"],
            "packet_digest": "sha256:" + "8" * 64,
            "execution_queue_digest": "sha256:" + "9" * 64,
            "browser_resource_id": RESOURCE_ID,
            "authentication_state_id": "auth-a",
            "mutation_keys": ["record-a"],
            "namespace_keys": ["qa-run"],
            "depends_on_assignment_ids": [],
            "execution_wave": 0,
            "knowledge_depends_on_assignment_ids": [],
            "knowledge_wave": 0,
        }

    def lineage(self, *, with_lead: bool = False, specialist_status: str = "completed") -> dict:
        segments = [{
            "segment_id": "segment-specialist",
            "executor_agent_id": SPECIALIST_ID,
            "role": "specialist",
            "browser_resource_id": RESOURCE_ID,
            "claim_id": "claim-specialist",
            "lease_generation": 1,
            "status": specialist_status,
            **({"termination_confirmed": True} if with_lead else {}),
        }]
        if with_lead:
            segments.append({
                "segment_id": "segment-lead",
                "executor_agent_id": LEAD_ID,
                "role": "lead",
                "browser_resource_id": RESOURCE_ID,
                "claim_id": "claim-lead",
                "lease_generation": 2,
                "status": "completed",
            })
        return {
            "attempt_lineage_id": LINEAGE_ID,
            "assignment_id": ASSIGNMENT_ID,
            "specialist_agent_id": SPECIALIST_ID,
            "lead_agent_id": LEAD_ID,
            "browser_resource_id": RESOURCE_ID,
            "knowledge_wave": 0,
            "knowledge_depends_on_assignment_ids": [],
            "segments": segments,
            "handoff_tip_id": "handoff-tip",
            "cleanup_artifact_id": "cleanup-context",
        }

    def authorization(self) -> dict:
        return seal_artifact({
            "run_id": RUN_ID,
            "plan_digest": PLAN_DIGEST,
            "authorization_source": "user-request",
            "authorization_id": "stop-context",
            "authorized_action": "confirm-stop",
            "target": "Context assembly job 42",
            "consequence": "Stop the running context assembly job.",
            "origin": "https://qa.example.test",
            "forbidden_actions": ["delete-context"],
        })

    def intermediate(self) -> dict:
        return {
            "state_class": "authorized-intermediate",
            "surface_kind": "confirmation-dialog",
            "authorization_id": "stop-context",
            "proposed_action": "confirm-stop",
            "displayed_target": "Context assembly job 42",
            "displayed_consequence": "Stop the running context assembly job.",
            "origin": "https://qa.example.test",
            "accessible": True,
            "operable": True,
            "finding_candidate": False,
        }


class ResourceAndStorageTests(unittest.TestCase, OrchestrationFixtures):
    def test_run_layout_has_no_version_folder_and_keeps_versions_in_json(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            paths = initialize_run_layout(temporary, RUN_ID, metadata={"target": "staging"})
            self.assertEqual(Path(temporary).resolve() / ".qa" / "runs" / RUN_ID, paths["run_dir"])
            self.assertNotIn("v9", paths["run_dir"].parts)
            self.assertEqual(paths, validate_run_layout(temporary, RUN_ID))
            record = json.loads(paths["run_record"].read_text(encoding="utf-8"))
            self.assertEqual(SCHEMA_VERSION, record["schema_version"])
            self.assertEqual(SKILL_VERSION, record["skill_version"])
            self.assertEqual(f".qa/runs/{RUN_ID}", record["artifact_root"])
            for directory in ("packets", "orchestration", "observations", "handoffs", "cleanup", "tickets"):
                self.assertTrue(paths[directory].is_dir())
            self.assertTrue(paths["report"].is_file())

    def test_shared_tab_auth_record_or_namespace_requires_a_later_wave(self) -> None:
        resources = [self.resource(), self.resource(resource_id="browser-b", tab_id="tab-02")]
        assignments = [self.assignment(), {
            **self.assignment(),
            "assignment_id": "assignment-b",
            "attempt_lineage_id": "lineage-b",
            "browser_resource_id": "browser-b",
        }]
        with self.assertRaises(HarnessError):
            validate_serialization_locks(assignments, resources)
        assignments[1]["execution_wave"] = 1
        assignments[1]["depends_on_assignment_ids"] = [ASSIGNMENT_ID]
        self.assertEqual(2, len(validate_serialization_locks(assignments, resources)))


class ClaimAndCallTests(unittest.TestCase, OrchestrationFixtures):
    def setUp(self) -> None:
        self.resources = [self.resource()]
        self.claims = validate_claim_history(self.claim_history(), self.resources, LEAD_ID)

    def test_claim_requires_post_acceptance_accessibility_verification(self) -> None:
        premature = self.before("call-premature", 1, claim_event_id="claim-event-03")
        with self.assertRaises(HarnessError):
            validate_browser_call_before(premature, self.claims, self.resources)
        readiness = self.before(
            "call-ready",
            1,
            claim_event_id="claim-event-03",
            operation_kind="accessibility-readiness",
        )
        # Historical readiness is valid at the accepted event; current operational state is owned.
        validate_browser_call_before(
            readiness, self.claims, self.resources, require_current_claim=False
        )
        validate_browser_call_before(self.before("call-owned", 1), self.claims, self.resources)

    def test_accessibility_accepts_product_dialog_but_rejects_lock_wrong_tab_or_origin(self) -> None:
        resource = self.resource()
        validate_accessibility_snapshot(
            self.accessibility(surface="product-dialog"),
            resource,
            executor_agent_id=SPECIALIST_ID,
        )
        locked = self.accessibility(surface="lock-screen")
        with self.assertRaises(HarnessError):
            validate_accessibility_snapshot(
                locked, resource, executor_agent_id=SPECIALIST_ID
            )
        with self.assertRaises(HarnessError):
            validate_accessibility_snapshot(
                self.accessibility(tab_id="other-tab"),
                resource,
                executor_agent_id=SPECIALIST_ID,
            )
        off_origin = {**self.accessibility(), "origin": "https://other.example.test"}
        with self.assertRaises(HarnessError):
            validate_accessibility_snapshot(
                off_origin, resource, executor_agent_id=SPECIALIST_ID
            )

    def test_stale_specialist_claim_is_fenced_after_lead_transfer(self) -> None:
        transferred = validate_claim_history(self.claim_history(with_lead=True), self.resources, LEAD_ID)
        with self.assertRaises(HarnessError):
            validate_browser_call_before(self.before("stale-call", 1), transferred, self.resources)
        validate_browser_call_before(
            self.before(
                "lead-call",
                1,
                owner=LEAD_ID,
                claim_id="claim-lead",
                claim_event_id="claim-event-09",
                generation=2,
            ),
            transferred,
            self.resources,
        )

    def test_release_handshake_closes_ownership(self) -> None:
        events = self.claim_history()
        for event_type in ("release-requested", "release-confirmed"):
            events.append(self.claim_event(
                event_type,
                len(events) + 1,
                SPECIALIST_ID,
                "claim-specialist",
                1,
                predecessor=events[-1]["content_digest"],
            ))
        released = validate_claim_history(events, self.resources, LEAD_ID)
        self.assertEqual("release-confirmed", released["resources"][RESOURCE_ID]["state"])
        with self.assertRaises(HarnessError):
            validate_browser_call_before(self.before("released-call", 1), released, self.resources)

    def test_browser_timeout_is_explicit_and_bounded(self) -> None:
        validate_browser_call_before(self.before("bounded", 1, timeout_ms=30000), self.claims, self.resources)
        with self.assertRaises(HarnessError):
            validate_browser_call_before(self.before("too-long", 1, timeout_ms=30001), self.claims, self.resources)
        recovery = self.before("recovery", 1, operation_kind="access-recovery", timeout_ms=10001)
        with self.assertRaises(HarnessError):
            validate_browser_call_before(recovery, self.claims, self.resources)

    def test_authorized_intermediate_continues_but_mismatch_blocks(self) -> None:
        authorization = self.authorization()
        state = self.intermediate()
        self.assertEqual("continue", assess_authorized_intermediate(state, authorization)["decision"])
        changed = {**state, "displayed_target": "All context assembly jobs"}
        assessment = assess_authorized_intermediate(changed, authorization)
        self.assertEqual(("block", "target-mismatch"), (assessment["decision"], assessment["reason_code"]))
        changed = {**state, "origin": "https://other.example.test"}
        self.assertEqual("off-origin", assess_authorized_intermediate(changed, authorization)["reason_code"])
        forbidden = {**state, "proposed_action": "delete-context"}
        self.assertEqual("forbidden-action", assess_authorized_intermediate(forbidden, authorization)["reason_code"])
        broader = {**state, "displayed_consequence": "Stop and permanently delete the job."}
        self.assertEqual(
            "consequence-mismatch",
            assess_authorized_intermediate(broader, authorization)["reason_code"],
        )
        finding_dialog = {**state, "finding_candidate": True}
        assessment = assess_authorized_intermediate(finding_dialog, authorization)
        self.assertEqual(("continue", True), (assessment["decision"], assessment["finding_candidate"]))

    def test_sidecars_bind_authorized_dialog_and_require_after_record(self) -> None:
        before = self.before(
            "stop-call",
            1,
            operation="Request Stop",
            operation_kind="mutating",
            mutation=True,
            repeatability="inspect-before-retry",
        )
        after = self.after(
            before,
            mutation_outcome="not-applied",
            state_class="authorized-intermediate",
            authorized_intermediate=self.intermediate(),
        )
        pairs = [{"before": before, "after": after}]
        confirmation = self.before(
            "confirm-stop",
            2,
            operation="Confirm the already-authorized Stop action",
            operation_kind="confirmation",
            mutation=True,
            repeatability="inspect-before-retry",
            predecessor=after["content_digest"],
            authorization_id="stop-context",
            action_id="confirm-stop",
        )
        confirmation_after = self.after(
            confirmation,
            mutation_outcome="applied",
            state_class="terminal",
            resulting_state="The context assembly job reached Cancelled.",
        )
        pairs.append({"before": confirmation, "after": confirmation_after})
        validate_browser_call_sidecars(
            pairs,
            self.claims,
            self.resources,
            authorizations={"stop-context": self.authorization()},
        )
        with self.assertRaises(HarnessError):
            validate_browser_call_sidecars([{"before": before}], self.claims, self.resources)
        self.assertIsNone(
            validate_browser_call_sidecars(
                [{"before": before}], self.claims, self.resources, allow_open_final=True
            )[0]["after"]
        )


class RecoveryAndReducerTests(unittest.TestCase, OrchestrationFixtures):
    def setUp(self) -> None:
        self.resources = [self.resource()]
        self.claims = validate_claim_history(self.claim_history(with_lead=True), self.resources, LEAD_ID)
        self.lineages = validate_attempt_lineages([
            self.lineage(with_lead=True, specialist_status="interrupted")
        ])

    def _eligible_and_recovery(self, *, recovered: bool) -> list[dict]:
        first = self.before(
            "specialist-timeout",
            1,
            operation="Start context assembly",
            operation_kind="mutating",
            mutation=True,
            repeatability="inspect-before-retry",
        )
        first_after = self.after(
            first,
            status="timed-out",
            mutation_outcome="unknown",
            state_class="access-interruption",
            interruption_reason="extension-interruption",
            worker_responsive=True,
        )
        recovery = self.before(
            "specialist-recovery",
            2,
            operation="Reactivate the existing tab and read its accessibility tree",
            operation_kind="access-recovery",
            timeout_ms=10000,
            predecessor=first_after["content_digest"],
            reconciles_call_id=first["call_id"],
        )
        recovery_after = self.after(
            recovery,
            status="completed" if recovered else "error",
            state_class="ordinary" if recovered else "access-interruption",
            interruption_reason=None if recovered else "extension-interruption",
            worker_responsive=None if recovered else True,
            access_recovered=recovered,
            accessibility=self.accessibility() if recovered else None,
            reconciled_mutation_outcome="applied" if recovered else None,
        )
        return [
            {"before": first, "after": first_after},
            {"before": recovery, "after": recovery_after},
        ]

    def test_one_same_worker_recovery_retains_lineage_handoff_and_cleanup_identity(self) -> None:
        raw = self._eligible_and_recovery(recovered=True)
        specialist_claims = validate_claim_history(self.claim_history(), self.resources, LEAD_ID)
        calls = validate_browser_call_sidecars(raw, specialist_claims, self.resources)
        recovered_lineages = validate_attempt_lineages([self.lineage()])
        summary = validate_recovery_policy(calls, recovered_lineages)[LINEAGE_ID]
        self.assertTrue(summary["specialist_access_recovery_used"])
        lineage = recovered_lineages[LINEAGE_ID]
        self.assertEqual("handoff-tip", lineage["handoff_tip_id"])
        self.assertEqual("cleanup-context", lineage["cleanup_artifact_id"])
        duplicate = copy.deepcopy(raw[1])
        duplicate["before"] = self.before(
            "second-recovery",
            3,
            operation_kind="access-recovery",
            timeout_ms=10000,
            predecessor=raw[1]["after"]["content_digest"],
            reconciles_call_id=raw[0]["before"]["call_id"],
        )
        duplicate["after"] = self.after(duplicate["before"], access_recovered=False, status="error")
        with self.assertRaises(HarnessError):
            validate_recovery_policy(
                validate_browser_call_sidecars([*raw, duplicate], specialist_claims, self.resources),
                recovered_lineages,
            )

    def test_failed_recovery_transfers_to_lead_with_fresh_readiness(self) -> None:
        raw = self._eligible_and_recovery(recovered=False)
        lead = self.before(
            "lead-readiness",
            3,
            owner=LEAD_ID,
            claim_id="claim-lead",
            claim_event_id="claim-event-08",
            generation=2,
            operation_kind="accessibility-readiness",
            predecessor=raw[-1]["after"]["content_digest"],
        )
        raw.append({
            "before": lead,
            "after": self.after(
                lead, accessibility=self.accessibility(owner=LEAD_ID)
            ),
        })
        calls = validate_browser_call_sidecars(raw, self.claims, self.resources)
        self.assertTrue(validate_recovery_policy(calls, self.lineages)[LINEAGE_ID]["lead_fallback_observed"])

    def test_unknown_mutation_outcome_is_never_replayed(self) -> None:
        original = self.before(
            "unknown-mutation",
            1,
            operation_kind="mutating",
            mutation=True,
            repeatability="repeat-safe",
        )
        original_after = self.after(
            original,
            status="timed-out",
            mutation_outcome="unknown",
            state_class="access-interruption",
            interruption_reason="browser-timeout",
            worker_responsive=True,
        )
        replay = self.before(
            "unsafe-replay",
            2,
            owner=LEAD_ID,
            claim_id="claim-lead",
            claim_event_id="claim-event-09",
            generation=2,
            operation_kind="mutating",
            mutation=True,
            predecessor=original_after["content_digest"],
            replay_of="unknown-mutation",
        )
        with self.assertRaises(HarnessError):
            validate_browser_call_sidecars(
                [
                    {"before": original, "after": original_after},
                    {"before": replay, "after": self.after(replay, mutation_outcome="applied")},
                ],
                self.claims,
                self.resources,
            )

    def reducer_state(self) -> dict:
        return seal_artifact({
            "schema_version": SCHEMA_VERSION,
            "kind": "orchestration-reducer-state",
            "run_id": RUN_ID,
            "plan_digest": PLAN_DIGEST,
            "orchestration_state_digest": "sha256:" + "1" * 64,
            "assignment_id": ASSIGNMENT_ID,
            "attempt_lineage_id": LINEAGE_ID,
            "browser_resource_id": RESOURCE_ID,
            "tab_id": "tab-01",
            "call_id": "specialist-timeout",
            "claim_id": "claim-specialist",
            "lease_generation": 1,
            "current_actor": {"agent_id": SPECIALIST_ID, "role": "specialist"},
            "lead_agent_id": LEAD_ID,
            "integrity": {"ownership": "valid", "fencing": "valid", "chain": "valid"},
            "incident": {
                "kind": "extension-interruption",
                "status": "timed-out",
                "executor_role": "specialist",
                "specialist_recovery_used": False,
                "worker_responsive": True,
                "mutation_outcome": "unknown",
                "repeat_safe": False,
                "lead_retry_used": False,
            },
            "ready_work_ids": [],
            "await_user": None,
            "blockers": [],
            "terminal": False,
        })

    def test_reducer_automates_access_recovery_then_lead_fallback(self) -> None:
        state = self.reducer_state()
        action = reduce_next_action(state)
        self.assertEqual(("retry-once", "access-recovery", 10000), (action["kind"], action["mode"], action["timeout_ms"]))
        state["incident"]["specialist_recovery_used"] = True
        state = seal_artifact(state)
        action = reduce_next_action(state)
        self.assertEqual(("lead-fallback", LEAD_ID, True), (action["kind"], action["actor_agent_id"], action["automatic"]))
        state["integrity"]["fencing"] = "violated"
        state = seal_artifact(state)
        self.assertEqual("close-blocked", reduce_next_action(state)["kind"])

    def test_failed_qa_recovery_is_not_a_product_blocker(self) -> None:
        blocker = {
            "blocker_id": "validator-block",
            "domain": "qa-orchestration",
            "code": "handoff-validation-failed",
            "phase": "handoff",
            "recoverability": "terminal",
            "evidence_ids": [],
        }
        verdicts = derive_verdicts({
            "coverage": [{"case_id": "context-assembly", "critical": True, "status": "blocked"}],
            "findings": [],
            "blockers": [blocker],
            "orchestration_incidents": [{"incident_id": "validator-incident", "status": "unrecovered"}],
        })
        self.assertEqual("not-determined", verdicts["product_verdict"])
        self.assertEqual("qa-orchestration-blocked", verdicts["qa_orchestration_status"])
        self.assertEqual("incomplete", verdicts["completion_status"])


if __name__ == "__main__":
    unittest.main()
