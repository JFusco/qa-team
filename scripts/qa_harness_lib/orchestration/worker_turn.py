"""Concrete assignment-local worker turns over the external browser runtime."""
from __future__ import annotations

import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from ..core import (
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    canonical_json,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_int,
    expect_object,
    expect_stable_id,
    seal_artifact,
)
from .browser import ELIGIBLE_ACCESS_INTERRUPTION_REASONS
from .browser_bindings import (
    BINDING_LEASE_SECONDS,
    BrowserBindingAdapter,
    BrowserBindingStore,
    BrowserCapabilityCache,
    append_browser_binding_attestation,
    append_browser_binding_revocation,
    browser_capability_cache_key,
    seal_browser_binding_attestation,
    seal_browser_binding_revocation,
    validate_browser_binding_records,
)
from .lanes import (
    assignment_lane_authority_digest,
    replace_assignment_lane,
    transition_assignment_to_lead_fallback,
    validate_assignment_lane,
)
from .state_store import OrchestrationMutation, OrchestrationStore

__all__ = [
    "BROWSER_OPEN_DEADLINE_MS",
    "BROWSER_PROBE_DEADLINE_MS",
    "BROWSER_RECOVERY_DEADLINE_MS",
    "WORKER_TURN_BUDGET_NS",
    "WorkerLoopResult",
    "WorkerRecoveryResult",
    "WorkerTurn",
    "WorkerTurnController",
]


BROWSER_PROBE_DEADLINE_MS = 30_000
BROWSER_OPEN_DEADLINE_MS = 30_000
BROWSER_RECOVERY_DEADLINE_MS = 10_000
WORKER_TURN_BUDGET_NS = 240 * 1_000_000_000


@dataclass(frozen=True)
class WorkerTurn:
    """One durable browser binding used by an assignment-local action loop."""

    assignment_id: str
    binding_id: str
    binding_generation: int
    attestation_sequence: int
    started_monotonic_ns: int
    lane: dict[str, Any]
    attestation: dict[str, Any]

    def should_yield(self, now_monotonic_ns: int | None = None) -> bool:
        now = time.monotonic_ns() if now_monotonic_ns is None else now_monotonic_ns
        return now - self.started_monotonic_ns >= WORKER_TURN_BUDGET_NS


@dataclass(frozen=True)
class WorkerLoopResult:
    results: tuple[Any, ...]
    yielded: bool


@dataclass(frozen=True)
class WorkerRecoveryResult:
    recovered: bool
    turn: WorkerTurn | None
    lane: dict[str, Any]
    revocation: dict[str, Any] | None


class WorkerTurnController:
    """Own probe/open/resume/recovery while provider credentials stay adapter-local."""

    def __init__(
        self,
        *,
        adapter: BrowserBindingAdapter,
        orchestration_store: OrchestrationStore,
        capability_cache: BrowserCapabilityCache,
        binding_store: BrowserBindingStore,
        runtime_instance_id: str,
        adapter_id: str,
        adapter_version: str,
        collaboration_version: str,
        monotonic_clock: Callable[[], int] = time.monotonic_ns,
        wall_clock: Callable[[], datetime] | None = None,
    ) -> None:
        self.adapter = adapter
        self.orchestration_store = orchestration_store
        self.capability_cache = capability_cache
        self.binding_store = binding_store
        self.runtime_instance_id = expect_stable_id(
            runtime_instance_id, "runtime_instance_id"
        )
        self.adapter_id = expect_stable_id(adapter_id, "adapter_id")
        self.adapter_version = adapter_version
        self.collaboration_version = collaboration_version
        self.monotonic_clock = monotonic_clock
        self.wall_clock = wall_clock or (lambda: datetime.now(timezone.utc))

    @staticmethod
    def _context(
        state: Mapping[str, Any], assignment_id: str
    ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
        stable_id = expect_stable_id(assignment_id, "assignment_id")
        assignments = [
            item
            for item in state.get("assignment_locks", [])
            if item.get("assignment_id") == stable_id
        ]
        lanes = [
            item
            for item in state.get("assignment_lanes", [])
            if item.get("assignment_id") == stable_id
        ]
        if len(assignments) != 1 or len(lanes) != 1:
            raise HarnessError(
                EXIT_VALIDATION,
                "WORKER_ASSIGNMENT_NOT_FOUND",
                "worker turn assignment and lane must each resolve exactly once",
            )
        assignment = assignments[0]
        resources = [
            item
            for item in state.get("browser_resources", [])
            if item.get("resource_id") == assignment.get("browser_resource_id")
        ]
        if len(resources) != 1:
            raise HarnessError(
                EXIT_VALIDATION,
                "WORKER_BROWSER_RESOURCE_NOT_FOUND",
                "worker turn browser resource must resolve exactly once",
            )
        return assignment, resources[0], validate_assignment_lane(lanes[0])

    def probe_capability(self, resource: Mapping[str, Any]) -> dict[str, Any]:
        """Read the runtime-scoped cache or perform one bounded capability probe."""

        browser_identity = expect_object(
            resource.get("browser_identity"), "browser_resource.browser_identity"
        )
        cache_key = self._capability_cache_key(resource)
        observed = self.monotonic_clock()
        cached = self.capability_cache.lookup(
            cache_key,
            runtime_instance_id=self.runtime_instance_id,
            now_monotonic_ns=observed,
        )
        if cached is not None:
            return cached
        try:
            raw = expect_object(
                dict(self.adapter.probe(deadline_ms=BROWSER_PROBE_DEADLINE_MS)),
                "browser_capability_probe",
            )
        except Exception:
            raw = {
                "outcome": "error",
                "coordinate_handoff": False,
                "durable_resume": False,
                "confirmed_revocation": False,
                "collaboration_channel": False,
                "max_concurrent_bindings": 0,
                "reason_code": "adapter-probe-error",
            }
        return self.capability_cache.record(
            runtime_instance_id=self.runtime_instance_id,
            adapter_id=self.adapter_id,
            adapter_version=self.adapter_version,
            collaboration_version=self.collaboration_version,
            browser_identity=browser_identity,
            outcome=expect_enum(
                raw.get("outcome"),
                "browser_capability_probe.outcome",
                {"supported", "unsupported", "timed-out", "error"},
            ),
            coordinate_handoff=expect_bool(
                raw.get("coordinate_handoff"),
                "browser_capability_probe.coordinate_handoff",
            ),
            durable_resume=expect_bool(
                raw.get("durable_resume"),
                "browser_capability_probe.durable_resume",
            ),
            confirmed_revocation=expect_bool(
                raw.get("confirmed_revocation"),
                "browser_capability_probe.confirmed_revocation",
            ),
            collaboration_channel=expect_bool(
                raw.get("collaboration_channel"),
                "browser_capability_probe.collaboration_channel",
            ),
            max_concurrent_bindings=expect_int(
                raw.get("max_concurrent_bindings"),
                "browser_capability_probe.max_concurrent_bindings",
                minimum=0,
            ),
            reason_code=expect_stable_id(
                raw.get("reason_code"), "browser_capability_probe.reason_code"
            ),
            observed_monotonic_ns=observed,
        )

    def _capability_cache_key(self, resource: Mapping[str, Any]) -> str:
        return browser_capability_cache_key(
            runtime_instance_id=self.runtime_instance_id,
            adapter_id=self.adapter_id,
            adapter_version=self.adapter_version,
            collaboration_version=self.collaboration_version,
            browser_identity=expect_object(
                resource.get("browser_identity"),
                "browser_resource.browser_identity",
            ),
        )

    def _invalidate_capability(self, resource: Mapping[str, Any]) -> None:
        self.capability_cache.invalidate(self._capability_cache_key(resource))

    @staticmethod
    def _binding_record(
        state: Mapping[str, Any], lane: Mapping[str, Any]
    ) -> dict[str, Any]:
        records = validate_browser_binding_records(state.get("browser_bindings", []))
        matches = [
            record
            for record in records
            if "revocation" not in record
            and record["attestations"][0]["assignment_id"] == lane["assignment_id"]
            and record["attestations"][0]["binding_id"] == lane["binding_id"]
            and record["attestations"][0]["binding_generation"]
            == lane["binding_generation"]
        ]
        if len(matches) != 1:
            raise HarnessError(
                EXIT_VALIDATION,
                "WORKER_BINDING_NOT_FOUND",
                "active worker binding must resolve exactly once",
            )
        return matches[0]

    def _clock_window(self) -> tuple[str, str]:
        observed = self.wall_clock()
        if observed.tzinfo is None:
            raise HarnessError(
                EXIT_VALIDATION,
                "WORKER_WALL_CLOCK_INVALID",
                "worker wall clock must be timezone-aware",
            )
        observed = observed.astimezone(timezone.utc)
        expires = observed + timedelta(seconds=BINDING_LEASE_SECONDS)

        def render(value: datetime) -> str:
            return value.isoformat(timespec="microseconds").replace("+00:00", "Z")

        return render(observed), render(expires)

    def _attestation(
        self,
        *,
        state: Mapping[str, Any],
        assignment: Mapping[str, Any],
        resource: Mapping[str, Any],
        worker_ref_digest: str,
        observation: Mapping[str, Any],
        sequence: int,
        method: str,
        expected_binding: tuple[str, int] | None = None,
    ) -> dict[str, Any]:
        raw = dict(observation)
        binding_id = expect_stable_id(raw.get("binding_id"), "binding_observation.binding_id")
        generation = expect_int(
            raw.get("binding_generation"),
            "binding_observation.binding_generation",
            minimum=1,
        )
        if expected_binding is not None and (binding_id, generation) != expected_binding:
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "BROWSER_BINDING_FENCE_MISMATCH",
                "resumed browser binding changed its durable coordinates",
            )
        observed_identity = raw.get("browser_identity", resource["browser_identity"])
        if canonical_json(observed_identity) != canonical_json(resource["browser_identity"]):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "BROWSER_BINDING_IDENTITY_MISMATCH",
                "browser binding observation changed browser identity",
            )
        observed_at, lease_expires_at = self._clock_window()
        return seal_browser_binding_attestation(
            {
                "run_id": state["run_id"],
                "assignment_id": assignment["assignment_id"],
                "assignment_role": assignment["role"],
                "assignment_title": assignment["title"],
                "roster_slot": assignment["roster_slot"],
                "executor_role": "specialist",
                "executor_title": assignment["title"],
                "worker_ref_digest": expect_digest(
                    worker_ref_digest, "worker_ref_digest"
                ),
                "binding_id": binding_id,
                "binding_generation": generation,
                "attestation_sequence": sequence,
                "attestation_method": method,
                "status": "attached",
                "browser_resource_id": resource["resource_id"],
                "browser_identity": resource["browser_identity"],
                "provider_tab_id": raw.get("provider_tab_id"),
                "tab_id_source": raw.get("tab_id_source"),
                "readable_probe": raw.get("readable_probe"),
                "provider_attestation_digest": raw.get(
                    "provider_attestation_digest"
                ),
                "evidence_ids": raw.get("evidence_ids"),
                "observed_at": observed_at,
                "lease_expires_at": lease_expires_at,
            }
        )

    @staticmethod
    def _append_attestation(
        records: list[dict[str, Any]], attestation: dict[str, Any]
    ) -> list[dict[str, Any]]:
        return append_browser_binding_attestation(records, attestation)

    def _commit_attestation(
        self,
        state: dict[str, Any],
        lane: dict[str, Any],
        attestation: dict[str, Any],
        *,
        worker_ref_digest: str,
        transition_kind: str,
        started_monotonic_ns: int,
    ) -> WorkerTurn:
        expected_revision = lane["revision"]
        expected_digest = assignment_lane_authority_digest(
            state, lane["assignment_id"]
        )

        def transform(current: dict[str, Any], current_lane: dict[str, Any]) -> OrchestrationMutation:
            updated_lane = dict(current_lane)
            updated_lane.pop("content_digest", None)
            updated_lane.update(
                {
                    "revision": current_lane["revision"] + 1,
                    "status": "active",
                    "worker_ref_digest": worker_ref_digest,
                    "binding_id": attestation["binding_id"],
                    "binding_generation": attestation["binding_generation"],
                    "last_transition_id": (
                        f"{transition_kind}-{lane['assignment_id']}-"
                        f"{current_lane['revision'] + 1}"
                    ),
                }
            )
            current["assignment_lanes"] = replace_assignment_lane(
                current["assignment_lanes"], seal_artifact(updated_lane)
            )
            current["browser_bindings"] = self._append_attestation(
                current.get("browser_bindings", []), attestation
            )
            current["generation"] += 1
            return OrchestrationMutation(
                state=current,
                sidecars=((self.binding_store.attestation_path(attestation), attestation),),
            )

        committed, _ = self.orchestration_store.compare_and_swap_lane(
            lane["assignment_id"],
            transform,
            expected_lane_revision=expected_revision,
            expected_lane_digest=expected_digest,
        )
        committed_lane = self._context(committed, lane["assignment_id"])[2]
        return WorkerTurn(
            assignment_id=lane["assignment_id"],
            binding_id=attestation["binding_id"],
            binding_generation=attestation["binding_generation"],
            attestation_sequence=attestation["attestation_sequence"],
            started_monotonic_ns=started_monotonic_ns,
            lane=committed_lane,
            attestation=attestation,
        )

    def open_turn(self, assignment_id: str, *, worker_ref_digest: str) -> WorkerTurn:
        state = self.orchestration_store.load()
        assignment, resource, lane = self._context(state, assignment_id)
        if lane["status"] != "reserved" or lane["execution_mode"] != "specialist-owned":
            raise HarnessError(
                EXIT_VALIDATION,
                "WORKER_LANE_NOT_RESERVED",
                "specialist worker can open only its reserved lane",
            )
        capability = self.probe_capability(resource)
        if capability["outcome"] != "supported":
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_BINDING_CAPABILITY_UNAVAILABLE",
                "specialist browser ownership is unavailable for this runtime",
                details={"reason_code": capability["reason_code"]},
            )
        started = self.monotonic_clock()
        try:
            observation = self.adapter.open(
                assignment, resource, deadline_ms=BROWSER_OPEN_DEADLINE_MS
            )
            attestation = self._attestation(
                state=state,
                assignment=assignment,
                resource=resource,
                worker_ref_digest=worker_ref_digest,
                observation=observation,
                sequence=1,
                method="open",
            )
        except Exception:
            self._invalidate_capability(resource)
            raise
        return self._commit_attestation(
            state,
            lane,
            attestation,
            worker_ref_digest=worker_ref_digest,
            transition_kind="binding-open",
            started_monotonic_ns=started,
        )

    def _resume_from(
        self,
        state: dict[str, Any],
        assignment: dict[str, Any],
        resource: dict[str, Any],
        lane: dict[str, Any],
        *,
        worker_ref_digest: str,
        transition_kind: str,
    ) -> WorkerTurn:
        record = self._binding_record(state, lane)
        latest = record["attestations"][-1]
        started = self.monotonic_clock()
        try:
            observation = self.adapter.resume(
                lane["binding_id"],
                lane["binding_generation"],
                deadline_ms=BROWSER_RECOVERY_DEADLINE_MS,
            )
            attestation = self._attestation(
                state=state,
                assignment=assignment,
                resource=resource,
                worker_ref_digest=worker_ref_digest,
                observation=observation,
                sequence=latest["attestation_sequence"] + 1,
                method="resume",
                expected_binding=(lane["binding_id"], lane["binding_generation"]),
            )
        except Exception:
            self._invalidate_capability(resource)
            raise
        return self._commit_attestation(
            state,
            lane,
            attestation,
            worker_ref_digest=worker_ref_digest,
            transition_kind=transition_kind,
            started_monotonic_ns=started,
        )

    def resume_turn(self, assignment_id: str, *, worker_ref_digest: str) -> WorkerTurn:
        state = self.orchestration_store.load()
        assignment, resource, lane = self._context(state, assignment_id)
        if lane["status"] != "active":
            raise HarnessError(
                EXIT_VALIDATION,
                "WORKER_LANE_NOT_ACTIVE",
                "worker can resume only an active durable binding",
            )
        return self._resume_from(
            state,
            assignment,
            resource,
            lane,
            worker_ref_digest=worker_ref_digest,
            transition_kind="binding-resume",
        )

    def run_local_actions(
        self,
        turn: WorkerTurn,
        actions: Iterable[Any],
        execute: Callable[[Any], Any],
    ) -> WorkerLoopResult:
        """Execute serial actions in one worker turn, yielding at the 240s budget."""

        results: list[Any] = []
        for action in actions:
            if turn.should_yield(self.monotonic_clock()):
                return WorkerLoopResult(tuple(results), True)
            results.append(execute(action))
        return WorkerLoopResult(tuple(results), False)

    def _mark_recovery(self, state: dict[str, Any], lane: dict[str, Any]) -> dict[str, Any]:
        expected_digest = assignment_lane_authority_digest(state, lane["assignment_id"])

        def transform(current: dict[str, Any], current_lane: dict[str, Any]) -> dict[str, Any]:
            if (
                current_lane["status"] != "active"
                or current_lane["recovery_attempts"] != 0
                or current_lane["open_call_id"] is not None
            ):
                raise HarnessError(
                    EXIT_MERGE_CONFLICT,
                    "BROWSER_RECOVERY_ALREADY_USED",
                    "recovery requires one unused lane with its interrupted call sealed",
                )
            updated = dict(current_lane)
            updated.pop("content_digest", None)
            updated.update(
                {
                    "revision": current_lane["revision"] + 1,
                    "status": "active",
                    "recovery_attempts": 1,
                    "last_transition_id": (
                        f"recovery-fence-{lane['assignment_id']}-"
                        f"{current_lane['revision'] + 1}"
                    ),
                }
            )
            current["assignment_lanes"] = replace_assignment_lane(
                current["assignment_lanes"], seal_artifact(updated)
            )
            current["generation"] += 1
            return current

        committed, _ = self.orchestration_store.compare_and_swap_lane(
            lane["assignment_id"],
            transform,
            expected_lane_revision=lane["revision"],
            expected_lane_digest=expected_digest,
        )
        return committed

    def begin_recovery(
        self,
        assignment_id: str,
        *,
        interruption_reason: str,
        worker_responsive: bool,
    ) -> dict[str, Any]:
        """Fence the one recovery attempt before run-next requests a resume."""

        state = self.orchestration_store.load()
        _, _, lane = self._context(state, assignment_id)
        if (
            interruption_reason not in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
            or not worker_responsive
        ):
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_RECOVERY_INELIGIBLE",
                "same-binding recovery requires an eligible responsive specialist",
            )
        committed = self._mark_recovery(state, lane)
        return self._context(committed, assignment_id)[2]

    def _revoke_and_fallback(
        self, state: dict[str, Any], lane: dict[str, Any], *, reason: str
    ) -> WorkerRecoveryResult:
        record = self._binding_record(state, lane)
        latest = record["attestations"][-1]
        try:
            raw = expect_object(
                dict(
                    self.adapter.revoke(
                        lane["binding_id"],
                        lane["binding_generation"],
                        reason,
                        deadline_ms=BROWSER_RECOVERY_DEADLINE_MS,
                    )
                ),
                "browser_binding_revocation",
            )
            if raw.get("status") != "revoked":
                raise ValueError("provider did not confirm revocation")
        except Exception as exc:
            raise HarnessError(
                EXIT_VALIDATION,
                "BROWSER_BINDING_REVOCATION_UNCONFIRMED",
                "Lead fallback is fenced until the provider confirms revocation",
            ) from exc
        observed_at, _ = self._clock_window()
        revocation = seal_browser_binding_revocation(
            {
                "run_id": latest["run_id"],
                "assignment_id": lane["assignment_id"],
                "binding_id": lane["binding_id"],
                "binding_generation": lane["binding_generation"],
                "status": "revoked",
                "reason": reason,
                "provider_attestation_digest": raw.get(
                    "provider_attestation_digest"
                ),
                "evidence_ids": raw.get("evidence_ids"),
                "observed_at": observed_at,
            }
        )
        expected_digest = assignment_lane_authority_digest(state, lane["assignment_id"])

        def transform(current: dict[str, Any], current_lane: dict[str, Any]) -> OrchestrationMutation:
            current["browser_bindings"] = append_browser_binding_revocation(
                current["browser_bindings"], revocation
            )
            fallback = transition_assignment_to_lead_fallback(
                current_lane,
                revocation,
                transition_id=(
                    f"fallback-{lane['assignment_id']}-{current_lane['revision'] + 1}"
                ),
            )
            current["assignment_lanes"] = replace_assignment_lane(
                current["assignment_lanes"], fallback
            )
            current["generation"] += 1
            return OrchestrationMutation(
                state=current,
                sidecars=((self.binding_store.revocation_path(revocation), revocation),),
            )

        committed, _ = self.orchestration_store.compare_and_swap_lane(
            lane["assignment_id"],
            transform,
            expected_lane_revision=lane["revision"],
            expected_lane_digest=expected_digest,
        )
        committed_lane = self._context(committed, lane["assignment_id"])[2]
        return WorkerRecoveryResult(False, None, committed_lane, revocation)

    def recover_or_fallback(
        self,
        assignment_id: str,
        *,
        worker_ref_digest: str,
        interruption_reason: str,
        worker_responsive: bool,
    ) -> WorkerRecoveryResult:
        """Use one fenced 10s recovery; otherwise revoke before assignment fallback."""

        state = self.orchestration_store.load()
        assignment, resource, lane = self._context(state, assignment_id)
        eligible = interruption_reason in ELIGIBLE_ACCESS_INTERRUPTION_REASONS
        if eligible and worker_responsive and lane["recovery_attempts"] == 0:
            self.begin_recovery(
                assignment_id,
                interruption_reason=interruption_reason,
                worker_responsive=worker_responsive,
            )
            fenced = self.orchestration_store.load()
            assignment, resource, recovery_lane = self._context(fenced, assignment_id)
            try:
                turn = self._resume_from(
                    fenced,
                    assignment,
                    resource,
                    recovery_lane,
                    worker_ref_digest=worker_ref_digest,
                    transition_kind="binding-recovered",
                )
            except Exception:
                latest = self.orchestration_store.load()
                latest_lane = self._context(latest, assignment_id)[2]
                return self._revoke_and_fallback(
                    latest, latest_lane, reason="fallback"
                )
            return WorkerRecoveryResult(True, turn, turn.lane, None)
        reason = "worker-unresponsive" if not worker_responsive else "fallback"
        return self._revoke_and_fallback(state, lane, reason=reason)
