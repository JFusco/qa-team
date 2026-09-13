"""Execute canonical browser work through the shipped exact-tab Playwright host."""
from __future__ import annotations

import json
import os
import selectors
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import urlsplit

from ..core import atomic_write_json, canonical_json, expect_int, fail, has_secret, read_json
from .lanes import assignment_lane_authority_digest
from .host_authority import host_worker_digest, lead_host_input
from .run_next import reduce_run_next
from .run_next_snapshot import load_run_next_snapshot


class HostFailure(RuntimeError):
    """A host failure never authorizes replay of an already-started operation."""


class PlaywrightHost:
    """One concrete JSON-lines process; credentials remain in process memory."""

    def __init__(self) -> None:
        script = Path(__file__).resolve().parents[2] / "playwright_host.mjs"
        self.process = subprocess.Popen(
            ["node", str(script)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, bufsize=1,
            env={**os.environ, "PLAYWRIGHT_BROWSERS_PATH": os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "0")},
        )
        self.sequence = 0

    def call(self, method: str, **payload: Any) -> dict[str, Any]:
        self.sequence += 1
        assert self.process.stdin is not None and self.process.stdout is not None
        try:
            self.process.stdin.write(json.dumps({"id": self.sequence, "method": method, **payload}) + "\n")
            self.process.stdin.flush()
            with selectors.DefaultSelector() as selector:
                selector.register(self.process.stdout, selectors.EVENT_READ)
                if not selector.select(35):
                    raise HostFailure("browser-host-timeout")
            reply = json.loads(self.process.stdout.readline())
        except (BrokenPipeError, ValueError, OSError) as error:
            raise HostFailure("browser-host-unavailable") from error
        if reply.get("id") != self.sequence or reply.get("ok") is not True:
            raise HostFailure("browser-host-operation-failed")
        return reply["result"]

    def close(self) -> None:
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=3)
        for stream in (self.process.stdin, self.process.stdout):
            if stream is not None:
                stream.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def execute_browser_queue(args: Any, emit: Any, *, invoke: Any, complete: Any) -> int:
    """Drive one already-reserved lane until input, mismatch, failure, or budget.

    Agent dispatch and initial browser lease establishment still belong to the
    supported host supervisor. This command does not fabricate those grants.
    """
    from .run_next_authority import load_orchestration_state

    run_dir = Path(args.run_dir).resolve()
    budget = expect_int(args.max_actions, "max_actions", minimum=1)
    if budget > 256:
        fail("max_actions cannot exceed 256", "max_actions")
    completed = 0
    adapter = PlaywrightHost()
    attached = False
    try:
        for _ in range(budget):
            snapshot = load_run_next_snapshot(run_dir, evaluated_at=_now())
            action = reduce_run_next(
                run_dir, evaluated_at=snapshot.evaluated_at,
                assignment_id=args.assignment_id, snapshot=snapshot,
            )
            if snapshot.state is not None:
                existing_lane = next(row for row in snapshot.state["assignment_lanes"] if row["assignment_id"] == args.assignment_id)
                if existing_lane["binding_id"] is not None and existing_lane["worker_ref_digest"] != host_worker_digest(adapter, snapshot.state):
                    emit({"ok": False, "status": "blocked", "reason": "prior-host-binding-requires-reconciliation", "completed_actions": completed, "next_action": action})
                    return 0
            if action["reason_code"] in {
                "claim-request-required", "claim-grant-required", "claim-accept-required",
                "release-request-required", "release-confirm-required",
            }:
                invoke(action)
                if action['reason_code'] == 'release-confirm-required':
                    # A completed lane is no longer selectable by the reducer.
                    # Return its actual release instead of requesting it again.
                    emit({'ok': True, 'status': 'released', 'assignment_id': args.assignment_id,
                          'completed_actions': completed})
                    return 0
                continue
            host_input_reasons = {
                "browser-binding-open-required", "browser-binding-revocation-required",
                "browser-attachment-lease-required", "browser-attachment-lease-renewal-required",
            }
            if action["reason_code"] != "browser-call-start-required" and action["reason_code"] not in host_input_reasons:
                emit({"ok": True, "status": "input-required", "completed_actions": completed, "next_action": action})
                return 0
            state = snapshot.state
            assert state is not None
            lock = next(row for row in state["assignment_locks"] if row["assignment_id"] == args.assignment_id)
            resource = next(row for row in state["browser_resources"] if row["resource_id"] == lock["browser_resource_id"])
            lane = next(row for row in state["assignment_lanes"] if row["assignment_id"] == args.assignment_id)
            if lane["execution_mode"] != "lead-owned-degraded":
                emit({"ok": False, "status": "unsupported", "reason": "cdp-specialist-coordination-unavailable", "next_action": action})
                return 0
            if "cdp_endpoint_id" not in resource["browser_identity"]:
                emit({"ok": False, "status": "unsupported", "reason": "cdp-browser-identity-required", "next_action": action})
                return 0
            if not attached:
                adapter.call("attach", endpoint=args.cdp_endpoint, target_id=resource["tab_id"], allowed_origins=resource["allowed_origins"], expected_cdp_endpoint_id=resource["browser_identity"].get("cdp_endpoint_id"))
                attached = True
            if action["reason_code"] in host_input_reasons:
                value = lead_host_input(run_dir, state, lock, resource, action, adapter)
                atomic_write_json(Path(action["required_input"]["path"]), value)
                invoke(action)
                continue
            execution = action["execution_action"]
            if not adapter.call("preflight", action=execution)["supported"]:
                emit({"ok": False, "status": "unsupported", "completed_actions": completed, "next_action": action})
                return 0
            started = invoke(action)[-1]
            before = read_json(Path(started["before_sidecar"]))
            # Once start is durable, a timeout/crash leaves it open for explicit reconciliation.
            observed = adapter.call("execute", action=execution)
            if has_secret(observed):
                raise HostFailure("browser-evidence-needs-redaction")
            evidence_id = f"host-{before['call_id']}"
            evidence_path = run_dir / "observations" / "host" / f"{evidence_id}.json"
            atomic_write_json(evidence_path, observed)
            result = {
                "call_id": before["call_id"],
                **{key: before[key] for key in ("executor", "executor_agent_id", "executor_role")},
                "status": "completed", "mutation_outcome": observed["mutation_outcome"],
                "observed": observed["observed"], "evidence_ids": [evidence_id],
            }
            if execution["action"] == "accessibility-readiness":
                result["accessibility"] = {
                    "browser_id": resource["browser_id"], "tab_id": observed["target_id"],
                    "session_browser_id": before["session_browser_id"],
                    "origin": f"{urlsplit(observed['url']).scheme}://{urlsplit(observed['url']).netloc}",
                    "surface_kind": "document", "readable": observed["observed"]["value"],
                    "attributable": True, "control_plane_only": True,
                    "summary": "Exact CDP target returned a visible readable accessibility snapshot.",
                }
            input_path = run_dir / "orchestration" / "inputs" / f"{before['call_id']}.result.json"
            atomic_write_json(input_path, result)
            current = load_orchestration_state(run_dir, allow_open_final=True)
            lane = next(row for row in current["assignment_lanes"] if row["assignment_id"] == args.assignment_id)
            complete(SimpleNamespace(
                run_dir=run_dir, input=input_path, expected_lane_revision=lane["revision"],
                expected_lane_digest=assignment_lane_authority_digest(current, args.assignment_id),
            ), lambda _: None)
            completed += 1
            if canonical_json(observed["observed"]) != canonical_json(execution["expected"]):
                emit({"ok": True, "status": "expectation-mismatch", "completed_actions": completed, "evidence_path": str(evidence_path)})
                return 0
        emit({"ok": True, "status": "yield", "completed_actions": completed})
    except HostFailure as error:
        emit({"ok": False, "status": "blocked", "reason": str(error), "completed_actions": completed})
    finally:
        adapter.close()
        if (run_dir / "orchestration" / "state.json").exists():
            final_state = read_json(run_dir / "orchestration" / "state.json")
            final_lane = next((row for row in final_state["assignment_lanes"] if row["assignment_id"] == args.assignment_id), None)
            if final_lane is not None and final_lane["binding_id"] is not None and final_lane["worker_ref_digest"] == host_worker_digest(adapter, final_state):
                atomic_write_json(run_dir / "observations" / "host" / f"exit-{final_lane['binding_id']}.json", {
                    "kind": "host-runtime-exit", "binding_id": final_lane["binding_id"], "binding_generation": final_lane["binding_generation"],
                    "worker_ref_digest": final_lane["worker_ref_digest"], "pid": adapter.process.pid,
                    "exit_code": adapter.process.returncode, "state_digest": final_state["content_digest"],
                    "reconciliation_required": True,
                })
    return 0
