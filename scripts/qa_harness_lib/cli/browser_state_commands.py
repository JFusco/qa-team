"""Concurrency-safe CLI handlers for assignment-local browser state."""
from __future__ import annotations

from typing import Any, Callable

from ..core import (
    EXIT_OK,
    canonical_json,
    expect_object,
    expect_stable_id,
    fail,
    read_json,
    seal_artifact,
)
from ..orchestration import (
    BrowserBindingStore,
    OrchestrationMutation,
    OrchestrationStore,
    advance_browser_claim,
    append_browser_binding_attestation,
    append_browser_binding_revocation,
    assignment_lane_authority_digest,
    attachment_lease_input_path,
    bind_browser_session_alias,
    browser_call_sidecar_path,
    complete_browser_call,
    renew_browser_attachment_lease,
    replace_assignment_lane,
    start_browser_call,
    transition_assignment_to_lead_fallback,
    transition_to_lead_fallback,
    validate_assignment_lane,
    validate_browser_binding_attestation,
    validate_browser_binding_revocation,
    validate_run_layout,
)
from ..orchestration.run_next_authority import (
    attachment_lease_receipt_path,
    bind_persisted_attachment_lease_authority,
    load_orchestration_state,
    load_packet_map,
    read_regular,
)
from ..planning.plan import validate_plan
from .peer_authority import load_claim_peer_authority

Emit = Callable[[Any], None]

__all__ = [
    "advance_claim",
    "attest_browser_binding",
    "bind_browser_alias",
    "complete_call",
    "lead_fallback",
    "renew_attachment_lease",
    "revoke_browser_binding",
    "start_call",
]


def _validated_run_dir(run_dir: Any) -> tuple[Any, str]:
    resolved = run_dir.resolve()
    run_id = resolved.name
    validate_run_layout(resolved.parents[2], run_id)
    return resolved, run_id


def _state_path(run_dir: Any) -> Any:
    return run_dir / "orchestration" / "state.json"


def advance_claim(args: Any, emit: Emit) -> int:
    run_dir, _ = _validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    store = OrchestrationStore(run_dir)
    # Bind the persisted bootstrap/setup authority before deriving CAS guards.
    inspected = load_orchestration_state(run_dir, allow_open_final=True)
    inspected_lane = next(
        (
            lane
            for lane in inspected["assignment_lanes"]
            if lane["assignment_id"] == args.assignment_id
        ),
        None,
    )
    if inspected_lane is None:
        fail("unknown orchestration assignment", "assignment_id")
    expected_revision = (
        inspected_lane["revision"]
        if args.expected_lane_revision is None
        else args.expected_lane_revision
    )
    expected_digest = (
        assignment_lane_authority_digest(inspected, args.assignment_id)
        if args.expected_lane_digest is None
        else args.expected_lane_digest
    )

    def transform(
        current: dict[str, Any], lane: dict[str, Any]
    ) -> dict[str, Any]:
        if lane["status"] not in {
            "reserved",
            "active",
            "fallback-pending",
        }:
            fail(
                "browser claim transition requires a reserved or active lane",
                "assignment_lane.status",
                details=lane["status"],
            )
        peer, peer_digest, state_digest = (
            load_claim_peer_authority(run_dir, current, args.assignment_id)
            if args.event_type == "claim-requested"
            else (None, None, None)
        )
        updated = advance_browser_claim(
            current,
            plan=plan,
            event_type=args.event_type,
            assignment_id=args.assignment_id,
            claim_id=args.claim_id,
            peer_insights=peer,
            accepted_peer_insights_digest=peer_digest,
            accepted_peer_insights_state_digest=state_digest,
        )
        return updated

    state, _ = store.compare_and_swap_lane(
        args.assignment_id,
        transform,
        expected_lane_revision=expected_revision,
        expected_lane_digest=expected_digest,
    )
    state_path = _state_path(run_dir)
    emit(
        {
            "ok": True,
            "command": "browser-claim-event",
            "event_type": args.event_type,
            "claim_id": args.claim_id,
            "state_digest": state["content_digest"],
            "output": str(state_path),
        }
    )
    return EXIT_OK
def bind_browser_alias(args: Any, emit: Emit) -> int:
    run_dir, _ = _validated_run_dir(args.run_dir)
    inspected = load_orchestration_state(run_dir, allow_open_final=True)
    observation = read_json(args.input)
    state, _ = OrchestrationStore(run_dir).compare_and_swap(
        lambda current: bind_browser_session_alias(current, observation),
        expected_state_digest=(
            inspected["content_digest"]
            if args.expected_state_digest is None
            else args.expected_state_digest
        ),
    )
    state_path = _state_path(run_dir)
    emit(
        {
            "ok": True,
            "command": "browser-alias-bind",
            "state_digest": state["content_digest"],
            "output": str(state_path),
        }
    )
    return EXIT_OK

def _binding_lane_guard(
    state: dict[str, Any], assignment_id: str, args: Any
) -> tuple[dict[str, Any], int, str]:
    lane = next(
        (
            candidate
            for candidate in state["assignment_lanes"]
            if candidate["assignment_id"] == assignment_id
        ),
        None,
    )
    if lane is None:
        fail("unknown orchestration assignment", "assignment_id", details=assignment_id)
    revision = (
        lane["revision"]
        if args.expected_lane_revision is None
        else args.expected_lane_revision
    )
    lane_digest = (
        assignment_lane_authority_digest(state, assignment_id)
        if args.expected_lane_digest is None
        else args.expected_lane_digest
    )
    return lane, revision, lane_digest


def attest_browser_binding(args: Any, emit: Emit) -> int:
    """Append one provider attestation and activate its exact assignment lane."""

    run_dir, _ = _validated_run_dir(args.run_dir)
    inspected = load_orchestration_state(run_dir, allow_open_final=True)
    attestation = validate_browser_binding_attestation(
        read_regular(args.input), expected_run_id=inspected["run_id"]
    )
    assignment_id = attestation["assignment_id"]
    _, expected_revision, expected_digest = _binding_lane_guard(
        inspected, assignment_id, args
    )
    receipt_store = BrowserBindingStore(run_dir)
    receipt_path = receipt_store.attestation_path(attestation)

    def transform(
        current: dict[str, Any], lane: dict[str, Any]
    ) -> OrchestrationMutation:
        if lane["open_call_id"] is not None:
            fail(
                "browser binding cannot be attested while its assignment call is open",
                "assignment_lane.open_call_id",
            )
        expected_executor = (
            "specialist"
            if lane["execution_mode"] == "specialist-owned"
            else "lead"
            if lane["execution_mode"] == "lead-owned-degraded"
            else None
        )
        if expected_executor is None or attestation["executor_role"] != expected_executor:
            fail(
                "binding executor role does not match assignment lane mode",
                "browser_binding_attestation.executor_role",
                details={
                    "lane_mode": lane["execution_mode"],
                    "executor_role": attestation["executor_role"],
                },
            )
        opening = attestation["attestation_sequence"] == 1
        if opening:
            if lane["status"] not in {"reserved", "fallback-pending"}:
                fail(
                    "new binding attestation requires a reserved assignment lane",
                    "assignment_lane.status",
                )
            if lane["binding_id"] is not None:
                fail(
                    "new binding attestation requires an unbound assignment lane",
                    "assignment_lane.binding_id",
                )
        else:
            if lane["status"] != "active":
                fail(
                    "resume attestation requires an active assignment lane",
                    "assignment_lane.status",
                )
            if (
                lane["binding_id"],
                lane["binding_generation"],
            ) != (
                attestation["binding_id"],
                attestation["binding_generation"],
            ):
                fail(
                    "resume attestation does not match the lane binding fence",
                    "browser_binding_attestation.binding_id",
                )
        bindings = append_browser_binding_attestation(
            current["browser_bindings"], attestation
        )
        next_lane = dict(lane)
        next_lane.pop("content_digest", None)
        next_lane.update(
            {
                "revision": lane["revision"] + 1,
                "status": "active",
                "worker_ref_digest": attestation["worker_ref_digest"],
                "binding_id": attestation["binding_id"],
                "binding_generation": attestation["binding_generation"],
                "last_transition_id": (
                    f"binding-attest-{assignment_id}-"
                    f"{attestation['binding_generation']}-"
                    f"{attestation['attestation_sequence']}"
                ),
            }
        )
        current["assignment_lanes"] = replace_assignment_lane(
            current["assignment_lanes"],
            validate_assignment_lane(seal_artifact(next_lane)),
        )
        current["browser_bindings"] = bindings
        current["generation"] += 1
        return OrchestrationMutation(
            state=current,
            sidecars=((receipt_path, attestation),),
        )

    state, _ = OrchestrationStore(run_dir).compare_and_swap_lane(
        assignment_id,
        transform,
        expected_lane_revision=expected_revision,
        expected_lane_digest=expected_digest,
    )
    emit(
        {
            "ok": True,
            "command": "browser-binding-attest",
            "assignment_id": assignment_id,
            "binding_id": attestation["binding_id"],
            "binding_generation": attestation["binding_generation"],
            "attestation_sequence": attestation["attestation_sequence"],
            "receipt": str(receipt_path),
            "state_digest": state["content_digest"],
            "output": str(_state_path(run_dir)),
        }
    )
    return EXIT_OK


def revoke_browser_binding(args: Any, emit: Emit) -> int:
    """Confirm provider revocation before clearing one assignment binding fence."""

    run_dir, _ = _validated_run_dir(args.run_dir)
    inspected = load_orchestration_state(run_dir, allow_open_final=True)
    revocation = validate_browser_binding_revocation(read_regular(args.input))
    assignment_id = revocation["assignment_id"]
    if revocation["run_id"] != inspected["run_id"]:
        fail(
            "browser binding revocation belongs to another run",
            "browser_binding_revocation.run_id",
        )
    if revocation["reason"] not in {
        "assignment-complete",
        "fallback",
        "run-cancelled",
    }:
        fail(
            "public binding revocation requires assignment-complete, fallback, or run-cancelled",
            "browser_binding_revocation.reason",
        )
    _, expected_revision, expected_digest = _binding_lane_guard(
        inspected, assignment_id, args
    )
    receipt_store = BrowserBindingStore(run_dir)
    receipt_path = receipt_store.revocation_path(revocation)

    def transform(
        current: dict[str, Any], lane: dict[str, Any]
    ) -> OrchestrationMutation:
        if lane["status"] != "active":
            fail(
                "binding revocation requires an active assignment lane",
                "assignment_lane.status",
            )
        if lane["open_call_id"] is not None:
            fail(
                "binding revocation requires the assignment call to close first",
                "assignment_lane.open_call_id",
            )
        if (
            lane["binding_id"],
            lane["binding_generation"],
        ) != (revocation["binding_id"], revocation["binding_generation"]):
            fail(
                "binding revocation does not match the lane binding fence",
                "browser_binding_revocation.binding_id",
            )
        bindings = append_browser_binding_revocation(
            current["browser_bindings"], revocation
        )
        if revocation["reason"] == "fallback":
            next_lane = transition_assignment_to_lead_fallback(
                lane,
                revocation,
                transition_id=(
                    f"binding-revoke-fallback-{assignment_id}-"
                    f"{lane['revision'] + 1}"
                ),
            )
        elif revocation["reason"] == "run-cancelled":
            blocker_id = f"run-cancelled-{assignment_id}"
            if any(
                item["blocker_id"] == blocker_id for item in current["blockers"]
            ):
                fail(
                    "run cancellation blocker already exists",
                    "browser_binding_revocation.reason",
                )
            current["blockers"].append(
                {
                    "blocker_id": blocker_id,
                    "domain": "qa-orchestration",
                    "code": "run-cancelled",
                    "phase": "browser-execution",
                    "recoverability": "terminal",
                    "evidence_ids": revocation["evidence_ids"],
                    "attempt_lineage_id": next(
                        item["attempt_lineage_id"]
                        for item in current["assignment_locks"]
                        if item["assignment_id"] == assignment_id
                    ),
                    "details": (
                        "The provider confirmed revocation after the run stopped. "
                        "This assignment remains blocked and cannot be reused."
                    ),
                }
            )
            next_lane = dict(lane)
            next_lane.pop("content_digest", None)
            next_lane.update(
                {
                    "revision": lane["revision"] + 1,
                    "status": "blocked",
                    "worker_ref_digest": None,
                    "binding_id": None,
                    "binding_generation": None,
                    "recovery_attempts": 0,
                    "blocker_id": blocker_id,
                    "last_transition_id": (
                        f"binding-revoke-cancelled-{assignment_id}-"
                        f"{lane['revision'] + 1}"
                    ),
                }
            )
            next_lane = validate_assignment_lane(seal_artifact(next_lane))
        else:
            next_lane = dict(lane)
            next_lane.pop("content_digest", None)
            next_lane.update(
                {
                    "revision": lane["revision"] + 1,
                    "status": "reserved",
                    "worker_ref_digest": None,
                    "binding_id": None,
                    "binding_generation": None,
                    "recovery_attempts": 0,
                    "last_transition_id": (
                        f"binding-revoke-complete-{assignment_id}-"
                        f"{lane['revision'] + 1}"
                    ),
                }
            )
            next_lane = validate_assignment_lane(seal_artifact(next_lane))
        current["assignment_lanes"] = replace_assignment_lane(
            current["assignment_lanes"], next_lane
        )
        current["browser_bindings"] = bindings
        current["generation"] += 1
        return OrchestrationMutation(
            state=current,
            sidecars=((receipt_path, revocation),),
        )

    state, _ = OrchestrationStore(run_dir).compare_and_swap_lane(
        assignment_id,
        transform,
        expected_lane_revision=expected_revision,
        expected_lane_digest=expected_digest,
    )
    lane = next(
        candidate
        for candidate in state["assignment_lanes"]
        if candidate["assignment_id"] == assignment_id
    )
    emit(
        {
            "ok": True,
            "command": "browser-binding-revoke",
            "assignment_id": assignment_id,
            "binding_id": revocation["binding_id"],
            "binding_generation": revocation["binding_generation"],
            "reason": revocation["reason"],
            "lane_status": lane["status"],
            "receipt": str(receipt_path),
            "state_digest": state["content_digest"],
            "output": str(_state_path(run_dir)),
        }
    )
    return EXIT_OK


def renew_attachment_lease(args: Any, emit: Emit) -> int:
    run_dir, _ = _validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    source = expect_object(read_regular(args.input), "attachment-lease:$")
    assignment_id = expect_stable_id(
        source.get("assignment_id"), "attachment-lease:$.assignment_id"
    )
    packet = load_packet_map(run_dir, plan).get(assignment_id)
    if packet is None:
        fail("attachment lease assignment has no canonical packet", "attachment-lease:$.assignment_id")
    current = load_orchestration_state(run_dir, allow_open_final=True)
    _, expected_revision, expected_digest = _binding_lane_guard(
        current, assignment_id, args
    )
    expected_input = attachment_lease_input_path(
        run_dir, current, assignment_id
    )
    if args.input.resolve() != expected_input:
        fail(
            "attachment lease observation must occupy the exact append-only run-next input path",
            str(args.input),
        )
    lock = next(
        item
        for item in current["assignment_locks"]
        if item["assignment_id"] == assignment_id
    )
    if packet["content_digest"] != lock["packet_digest"]:
        fail("attachment lease packet authority differs from state", "attachment-lease:$.packet_digest")
    committed_lease: dict[str, Any] | None = None
    receipt_path: Any = None

    def transform(
        latest: dict[str, Any], lane: dict[str, Any]
    ) -> OrchestrationMutation:
        nonlocal committed_lease, receipt_path
        expected_latest_input = attachment_lease_input_path(
            run_dir, latest, assignment_id
        )
        if args.input.resolve() != expected_latest_input:
            fail(
                "attachment lease observation became stale before commit",
                str(args.input),
            )
        updated = renew_browser_attachment_lease(
            latest, source, evaluated_at=args.evaluated_at
        )
        committed_lease = updated["attachment_leases"][-1]
        receipt_path = attachment_lease_receipt_path(
            run_dir,
            assignment_id,
            committed_lease["content_digest"],
        )
        return OrchestrationMutation(
            state=updated,
            sidecars=((receipt_path, committed_lease),),
        )

    state, _ = OrchestrationStore(run_dir).compare_and_swap_lane(
        assignment_id,
        transform,
        expected_lane_revision=expected_revision,
        expected_lane_digest=expected_digest,
    )
    if committed_lease is None or receipt_path is None:
        fail("attachment lease transition did not commit", "attachment-lease:$")
    lease = committed_lease
    state_path = _state_path(run_dir)
    emit({
        "ok": True,
        "command": "browser-attachment-lease",
        "assignment_id": assignment_id,
        "lease_digest": lease["content_digest"],
        "expires_at": lease["expires_at"],
        "receipt": str(receipt_path),
        "state_digest": state["content_digest"],
        "output": str(state_path),
    })
    return EXIT_OK


def start_call(args: Any, emit: Emit) -> int:
    run_dir, _ = _validated_run_dir(args.run_dir)
    plan = validate_plan(read_json(run_dir / "plan.json"), "plan:$")
    packets = load_packet_map(run_dir, plan)
    matches = [
        packet
        for packet in packets.values()
        if any(
            action["action_id"] == args.action_id
            for action in packet["execution_queue"]["actions"]
        )
    ]
    if len(matches) != 1:
        fail(
            "action ID must resolve to one canonical packet execution queue",
            "action_id",
            details=args.action_id,
        )
    current = load_orchestration_state(run_dir, allow_open_final=True)
    assignment_id = matches[0]["assignment_id"]
    _, expected_revision, expected_digest = _binding_lane_guard(
        current, assignment_id, args
    )
    lease_status, _ = bind_persisted_attachment_lease_authority(
        run_dir, current, matches[0]["assignment_id"], args.evaluated_at, {}
    )
    if lease_status != "current":
        fail(
            "browser call requires a current persisted attachment lease",
            "attachment_leases",
            details={"status": lease_status},
        )
    committed_before: dict[str, Any] | None = None
    before_path: Any = None

    def transform(
        latest: dict[str, Any], lane: dict[str, Any]
    ) -> OrchestrationMutation:
        nonlocal committed_before, before_path
        latest_lease_status, _ = bind_persisted_attachment_lease_authority(
            run_dir, latest, assignment_id, args.evaluated_at, {}
        )
        if latest_lease_status != "current":
            fail(
                "browser call requires a current persisted attachment lease",
                "attachment_leases",
                details={"status": latest_lease_status},
            )
        updated = start_browser_call(
            latest,
            plan,
            matches[0],
            args.action_id,
            evaluated_at=args.evaluated_at,
        )
        pair = next(
            item
            for item in updated["browser_calls"]
            if item["before"]["assignment_id"] == assignment_id
            and "after" not in item
        )
        committed_before = pair["before"]
        before_path = browser_call_sidecar_path(
            run_dir, committed_before, "before"
        )
        return OrchestrationMutation(
            state=updated,
            sidecars=((before_path, committed_before),),
        )

    state, _ = OrchestrationStore(run_dir).compare_and_swap_lane(
        assignment_id,
        transform,
        expected_lane_revision=expected_revision,
        expected_lane_digest=expected_digest,
    )
    if committed_before is None or before_path is None:
        fail("browser call start did not commit", "browser_calls")
    call_id = committed_before["call_id"]
    state_path = _state_path(run_dir)
    emit(
        {
            "ok": True,
            "command": "browser-call-start",
            "call_id": call_id,
            "state_digest": state["content_digest"],
            "before_sidecar": str(before_path),
            "output": str(state_path),
        }
    )
    return EXIT_OK


def complete_call(args: Any, emit: Emit) -> int:
    run_dir, _ = _validated_run_dir(args.run_dir)
    source = read_json(args.input)
    call_id = expect_stable_id(
        expect_object(source, "browser-call-result:$").get("call_id"),
        "browser-call-result:$.call_id",
    )
    inspected = load_orchestration_state(run_dir, allow_open_final=True)
    matches = [
        pair
        for pair in inspected["browser_calls"]
        if pair["before"]["call_id"] == call_id and "after" not in pair
    ]
    if len(matches) != 1:
        fail(
            "browser call result must match one open assignment-local call",
            "browser-call-result:$.call_id",
        )
    assignment_id = matches[0]["before"]["assignment_id"]
    _, expected_revision, expected_digest = _binding_lane_guard(
        inspected, assignment_id, args
    )
    committed_after: dict[str, Any] | None = None
    after_path: Any = None

    def transform(
        latest: dict[str, Any], lane: dict[str, Any]
    ) -> OrchestrationMutation:
        nonlocal committed_after, after_path
        updated = complete_browser_call(latest, source)
        pair = next(
            item
            for item in updated["browser_calls"]
            if item["before"]["call_id"] == call_id
        )
        before_path = browser_call_sidecar_path(
            run_dir, pair["before"], "before"
        )
        if (
            not before_path.is_file()
            or before_path.is_symlink()
            or canonical_json(read_json(before_path))
            != canonical_json(pair["before"])
        ):
            fail(
                "browser-call after sidecar requires its exact immutable before sidecar",
                str(before_path),
            )
        committed_after = pair["after"]
        after_path = browser_call_sidecar_path(
            run_dir, pair["before"], "after"
        )
        return OrchestrationMutation(
            state=updated,
            sidecars=((after_path, committed_after),),
        )

    state, _ = OrchestrationStore(run_dir).compare_and_swap_lane(
        assignment_id,
        transform,
        expected_lane_revision=expected_revision,
        expected_lane_digest=expected_digest,
    )
    if committed_after is None or after_path is None:
        fail("browser call completion did not commit", "browser_calls")
    state_path = _state_path(run_dir)
    emit(
        {
            "ok": True,
            "command": "browser-call-complete",
            "call_id": call_id,
            "state_digest": state["content_digest"],
            "after_sidecar": str(after_path),
            "output": str(state_path),
        }
    )
    return EXIT_OK


def lead_fallback(args: Any, emit: Emit) -> int:
    """Transfer a closed specialist interruption into a freshly bound Lead lane."""

    run_dir, _ = _validated_run_dir(args.run_dir)
    source = read_json(args.input)
    assignment_id = expect_stable_id(
        expect_object(source, "browser-lead-fallback:$.input").get("assignment_id"),
        "browser-lead-fallback:$.assignment_id",
    )
    inspected = load_orchestration_state(run_dir, allow_open_final=True)
    _, expected_revision, expected_digest = _binding_lane_guard(
        inspected, assignment_id, args
    )
    failed_call_id = source["failed_call_id"]
    lead_call_id = source["lead_readiness_call_id"]
    lease_path: Any = None
    after_path: Any = None
    before_path: Any = None

    def transform(
        latest: dict[str, Any], lane: dict[str, Any]
    ) -> OrchestrationMutation:
        nonlocal lease_path, after_path, before_path
        updated = transition_to_lead_fallback(latest, source)
        failed_pair = next(
            pair
            for pair in updated["browser_calls"]
            if pair["before"]["call_id"] == failed_call_id
        )
        lead_pair = next(
            pair
            for pair in updated["browser_calls"]
            if pair["before"]["call_id"] == lead_call_id
        )
        after_path = browser_call_sidecar_path(
            run_dir, failed_pair["before"], "after"
        )
        if (
            not after_path.is_file()
            or after_path.is_symlink()
            or canonical_json(read_json(after_path))
            != canonical_json(failed_pair["after"])
        ):
            fail(
                "Lead fallback requires the exact persisted specialist after sidecar",
                str(after_path),
            )
        lease = updated["attachment_leases"][-1]
        lease_path = attachment_lease_receipt_path(
            run_dir, assignment_id, lease["content_digest"]
        )
        before_path = browser_call_sidecar_path(
            run_dir, lead_pair["before"], "before"
        )
        return OrchestrationMutation(
            state=updated,
            sidecars=(
                (lease_path, lease),
                (before_path, lead_pair["before"]),
            ),
        )

    state, _ = OrchestrationStore(run_dir).compare_and_swap_lane(
        assignment_id,
        transform,
        expected_lane_revision=expected_revision,
        expected_lane_digest=expected_digest,
    )
    if lease_path is None or after_path is None or before_path is None:
        fail("Lead fallback transition did not commit", "browser-lead-fallback:$")
    state_path = _state_path(run_dir)
    emit(
        {
            "ok": True,
            "command": "browser-lead-fallback",
            "failed_call_id": failed_call_id,
            "lead_readiness_call_id": lead_call_id,
            "state_digest": state["content_digest"],
            "specialist_after_sidecar": str(after_path),
            "lead_before_sidecar": str(before_path),
            "attachment_lease_receipt": str(lease_path),
            "output": str(state_path),
        }
    )
    return EXIT_OK
