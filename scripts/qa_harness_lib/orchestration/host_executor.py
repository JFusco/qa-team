"""Execute canonical browser work through the shipped exact-tab Playwright host."""
from __future__ import annotations

import json
import os
import re
import selectors
import signal
import subprocess
import time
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


_CREDENTIAL_FIELD = re.compile(r"password|passwd|passphrase|secret|authorization|cookie|token|api.?key", re.IGNORECASE)
_REDACTED_VALUES = {"[redacted]", "[redacted diagnostic message]"}


def process_group_exists(process_group: int) -> bool:
    """Return true until the kernel confirms the whole process group is gone."""
    try:
        os.killpg(process_group, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def terminate_process_group(
    process: subprocess.Popen[Any] | None,
    process_group: int,
    *,
    term_timeout: float = 3,
    kill_timeout: float = 3,
) -> bool:
    """Terminate every member and require an ESRCH-style absence confirmation."""
    if process_group <= 0 or process_group == os.getpgrp():
        return False

    if process is not None:
        process.poll()  # Reap an exited leader before probing descendants.
    if process_group_exists(process_group):
        try:
            os.killpg(process_group, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except PermissionError:
            return False
    deadline = time.monotonic() + term_timeout
    while process_group_exists(process_group) and time.monotonic() < deadline:
        if process is not None:
            process.poll()
        time.sleep(0.02)
    if process_group_exists(process_group):
        try:
            os.killpg(process_group, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except PermissionError:
            return False
    deadline = time.monotonic() + kill_timeout
    while process_group_exists(process_group) and time.monotonic() < deadline:
        if process is not None:
            process.poll()
        time.sleep(0.02)
    if process is not None:
        try:
            process.wait(timeout=0.1)
        except subprocess.TimeoutExpired:
            return False
    return not process_group_exists(process_group)


def _has_unredacted_credential_field(value: Any, *, depth: int = 0) -> bool:
    """Reject residual credential-bearing structures at the persistence boundary."""
    if depth > 32:
        return True
    if isinstance(value, dict):
        for key, item in value.items():
            if _CREDENTIAL_FIELD.search(str(key)):
                if not isinstance(item, str) or item.lower() not in _REDACTED_VALUES:
                    return True
            elif _has_unredacted_credential_field(item, depth=depth + 1):
                return True
        return False
    if isinstance(value, (list, tuple)):
        return any(_has_unredacted_credential_field(item, depth=depth + 1) for item in value)
    if isinstance(value, str):
        # These complete plaintext statuses contain no serialized credential fields.
        if value in {"[HMR] connected", "[Fast Refresh] rebuilding"} or re.fullmatch(
            r"\[Fast Refresh\] done in [0-9]+ms", value
        ):
            return False
        stripped = value.strip()
        if stripped.startswith(("{", "[", '"')):
            try:
                return _has_unredacted_credential_field(json.loads(stripped), depth=depth + 1)
            except (TypeError, ValueError):
                # A malformed serialized value may encode the credential key
                # itself (for example, ``pass\\u0077ord``). The persistence
                # boundary cannot prove such a payload safe, so reject it.
                return True
    return False


class BrowserHost:
    """One concrete JSON-lines process; credentials remain in process memory."""

    backend = "playwright"
    runtime_identity = "playwright-1.62.1"

    def __init__(self) -> None:
        script = Path(__file__).resolve().parents[2] / f"{self.backend.replace('-', '_')}_host.mjs"
        self.process = subprocess.Popen(
            ["node", str(script)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, bufsize=1, start_new_session=True,
            env={**os.environ, "PLAYWRIGHT_BROWSERS_PATH": os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "0")},
        )
        self.process_group = self.process.pid
        self.sequence = 0
        self.teardown_confirmed = False

    def call(self, method: str, **payload: Any) -> dict[str, Any]:
        self.sequence += 1
        assert self.process.stdin is not None and self.process.stdout is not None
        try:
            self.process.stdin.write(json.dumps({"id": self.sequence, "method": method, **payload}) + "\n")
            self.process.stdin.flush()
            with selectors.DefaultSelector() as selector:
                selector.register(self.process.stdout, selectors.EVENT_READ)
                if not selector.select(8 if method == "close" else 35):
                    raise HostFailure("browser-host-timeout")
            reply = json.loads(self.process.stdout.readline())
        except (BrokenPipeError, ValueError, OSError) as error:
            raise HostFailure("browser-host-unavailable") from error
        if reply.get("id") != self.sequence or reply.get("ok") is not True:
            raise HostFailure("browser-host-operation-failed")
        return reply["result"]

    def close(self) -> None:
        protocol_closed = self.teardown_confirmed
        if self.process.poll() is None:
            try:
                protocol_closed = self.call("close").get("closed") is True
            except HostFailure:
                pass
        process_gone = terminate_process_group(self.process, self.process_group)
        self.teardown_confirmed = protocol_closed and process_gone
        for stream in (self.process.stdin, self.process.stdout):
            if stream is not None:
                stream.close()
        if not self.teardown_confirmed:
            raise HostFailure("browser-host-cleanup-not-confirmed")


class PlaywrightHost(BrowserHost):
    """Default pinned Playwright executor."""


class AgentBrowserHost(BrowserHost):
    """Alternative CLI executor with the same authority and observation contract."""

    backend = "agent-browser"
    runtime_identity = "agent-browser-0.38.1+playwright-1.62.1"


def make_browser_host(backend: str) -> BrowserHost:
    if backend == "playwright":
        return PlaywrightHost()
    if backend == "agent-browser":
        return AgentBrowserHost()
    raise HostFailure("unsupported-browser-backend")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def execute_browser_queue(args: Any, emit: Any, *, invoke: Any, complete: Any) -> int:
    """Drive one already-reserved lane until input, mismatch, failure, or budget.

    Agent dispatch and initial browser lease establishment still belong to the
    supported host supervisor. This command does not fabricate those grants.
    """
    from .run_next_authority import load_orchestration_state
    from ..archive import require_current_execution
    require_current_execution()

    run_dir = Path(args.run_dir).resolve()
    budget = expect_int(args.max_actions, "max_actions", minimum=1)
    if budget > 256:
        fail("max_actions cannot exceed 256", "max_actions")
    completed = 0
    initial = load_run_next_snapshot(run_dir, evaluated_at=_now())
    backend = (initial.plan or {}).get("contract", {}).get("browser_backend", "playwright")
    requested_backend = getattr(args, "browser_backend", None)
    if requested_backend is not None and requested_backend != backend:
        fail("browser backend differs from sealed plan", "browser_backend")
    adapter = make_browser_host(backend)
    attached = False
    terminal_mismatch = None
    reported_host_failure = None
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
            if terminal_mismatch is not None and action["reason_code"] not in {
                "release-request-required", "browser-binding-revocation-required", "release-confirm-required",
            }:
                emit(terminal_mismatch)
                return 0
            if action["reason_code"] in {
                "claim-request-required", "claim-grant-required", "claim-accept-required",
                "release-request-required", "release-confirm-required",
            }:
                invoke(action)
                if action['reason_code'] == 'release-confirm-required':
                    # A completed lane is no longer selectable by the reducer.
                    # Return its actual release instead of requesting it again.
                    emit(terminal_mismatch or {'ok': True, 'status': 'released', 'assignment_id': args.assignment_id,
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
                adapter.call("attach", endpoint=args.cdp_endpoint, target_id=resource["tab_id"], allowed_origins=resource["allowed_origins"], expected_cdp_endpoint_id=resource["browser_identity"].get("cdp_endpoint_id"),
                    diagnostic_root=str(run_dir / "diagnostics" / args.assignment_id), run_dir=str(run_dir), run_id=state["run_id"])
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
            if has_secret(observed) or _has_unredacted_credential_field(observed):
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
                mismatch = {"ok": True, "status": "expectation-mismatch", "completed_actions": completed,
                            "evidence_path": str(evidence_path)}
                if not execution["terminal"]:
                    emit(mismatch)
                    return 0
                # Only this host can revoke its binding. Finish the normal release
                # before exit, without executing another browser action.
                terminal_mismatch = mismatch
        emit(terminal_mismatch or {"ok": True, "status": "yield", "completed_actions": completed})
    except HostFailure as error:
        reported_host_failure = str(error)
        emit({"ok": False, "status": "blocked", "reason": str(error), "completed_actions": completed})
    finally:
        try:
            adapter.close()
        except HostFailure as error:
            if str(error) != reported_host_failure:
                emit({"ok": False, "status": "blocked", "reason": str(error), "completed_actions": completed})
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
