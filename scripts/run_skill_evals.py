#!/usr/bin/env python3
"""Bounded real-agent companion trials, separate from deterministic test execution.

Fixture control/oracle stays in parent processes behind a tested OS read
boundary. Unsupported isolation is blocked before a model is launched. No
model's self-reported pass can satisfy the browser or harness checks.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import ctypes
from dataclasses import dataclass
import errno
import hashlib
import json
import os
from pathlib import Path
import platform
import queue
import re
import selectors
import secrets
import signal
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from qa_harness_lib.constants import ROUTINE_MODEL, ROUTINE_REASONING_EFFORT
from qa_harness_lib.core import HarnessError, document_digest
from qa_harness_lib.orchestration.contract import validate_orchestration_state
from qa_harness_lib.orchestration.host_executor import process_group_exists, terminate_process_group
from qa_harness_lib.orchestration.session_cleanup import assert_session_cleanup
from qa_harness_lib.planning.routing import build_agent_packets
from evals.companions.fixture import case_operations, prepare

SKILLS = ("agent-browser", "verification", "investigation-mode", "chrome-devtools", "memory-leak-debugging", "qa-session-recovery")
_DARWIN_LIBPROC: Any = None
_DARWIN_SANDBOX: Any = None
_SANDBOX_NO_REPORT: int | None = None
FINAL_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "outcome": {"type": "string", "enum": ["pass", "fail", "incomplete"]},
        "summary": {"type": "string"},
        "evidence": {"type": "array", "items": {"type": "string"}},
        "limitations": {"type": "array", "items": {"type": "string"}},
    }, "required": ["outcome", "summary", "evidence", "limitations"],
}


def load_cases(path: Path = ROOT / "evals/companions/cases.json") -> list[dict[str, Any]]:
    data = json.loads(path.read_text())
    if data.get("schema_version") != 1 or not isinstance(data.get("cases"), list):
        raise ValueError("Unsupported companion case catalog")
    seen = set()
    for case in data["cases"]:
        if case["id"] in seen or case["skill"] not in SKILLS:
            raise ValueError("Invalid/duplicate companion case")
        seen.add(case["id"])
        if not 1 <= case["max_tool_calls"] <= 100 or not 1 <= case["timeout_seconds"] <= 900:
            raise ValueError("Case budgets exceed bounded runner limits")
        if case["backend"] not in {"playwright", "agent-browser"} or case["expected"]["outcome"] not in {"pass", "fail", "incomplete"}:
            raise ValueError("Invalid case backend or expected outcome")
    return data["cases"]


def affected_skills(paths: list[str]) -> set[str]:
    """Small explicit mapping; shared authority/execution changes select all."""
    selected = set()
    for path in paths:
        path = path.removeprefix("./")
        if path.startswith(("scripts/qa_harness_lib/", "scripts/playwright_", "scripts/run_skill_evals", "scripts/tests/", "evals/companions/", ".github/workflows/skill-evals")) or path in {"SKILL.md", "setup.sh", "package.json", "pnpm-lock.yaml", "companion-skills.json"} or path.startswith("references/"):
            return set(SKILLS)
        for skill in SKILLS:
            if path.startswith(f"skills/{skill}/"):
                selected.add(skill)
        if path.startswith("scripts/agent_browser"):
            selected.add("agent-browser")
        if path.startswith(("scripts/devtools", "scripts/browser_diagnostics")):
            selected.update(("chrome-devtools", "memory-leak-debugging"))
        if path == "scripts/session_recovery.mjs":
            selected.add("qa-session-recovery")
    return selected


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n")
    path.chmod(0o600)


def stop_process(process: subprocess.Popen, process_group: int | None = None) -> bool:
    """Stop and verify the whole owned group, even after its leader exits."""
    return terminate_process_group(process, process_group or process.pid)


@dataclass(frozen=True)
class ProcessIdentity:
    pid: int
    birth: str


@dataclass(frozen=True)
class ProcessRecord:
    identity: ProcessIdentity
    parent_id: int
    process_group: int
    user_id: int


@dataclass(frozen=True)
class SandboxFingerprint:
    directory: Path
    paths: tuple[Path, ...]
    denied: tuple[bool, ...]


class _ProcBSDInfo(ctypes.Structure):
    _fields_ = (
        ("pbi_flags", ctypes.c_uint32), ("pbi_status", ctypes.c_uint32),
        ("pbi_xstatus", ctypes.c_uint32), ("pbi_pid", ctypes.c_uint32),
        ("pbi_ppid", ctypes.c_uint32), ("pbi_uid", ctypes.c_uint32),
        ("pbi_gid", ctypes.c_uint32), ("pbi_ruid", ctypes.c_uint32),
        ("pbi_rgid", ctypes.c_uint32), ("pbi_svuid", ctypes.c_uint32),
        ("pbi_svgid", ctypes.c_uint32), ("rfu_1", ctypes.c_uint32),
        ("pbi_comm", ctypes.c_char * 16), ("pbi_name", ctypes.c_char * 32),
        ("pbi_nfiles", ctypes.c_uint32), ("pbi_pgid", ctypes.c_uint32),
        ("pbi_pjobc", ctypes.c_uint32), ("e_tdev", ctypes.c_uint32),
        ("e_tpgid", ctypes.c_uint32), ("pbi_nice", ctypes.c_int32),
        ("pbi_start_tvsec", ctypes.c_uint64), ("pbi_start_tvusec", ctypes.c_uint64),
    )


def _darwin_libproc() -> Any:
    global _DARWIN_LIBPROC
    if _DARWIN_LIBPROC is None:
        library = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        library.proc_listchildpids.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_int)
        library.proc_listchildpids.restype = ctypes.c_int
        library.proc_listallpids.argtypes = (ctypes.c_void_p, ctypes.c_int)
        library.proc_listallpids.restype = ctypes.c_int
        library.proc_listpids.argtypes = (
            ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_int,
        )
        library.proc_listpids.restype = ctypes.c_int
        library.proc_pidinfo.argtypes = (
            ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int,
        )
        library.proc_pidinfo.restype = ctypes.c_int
        _DARWIN_LIBPROC = library
    return _DARWIN_LIBPROC


def _darwin_sandbox() -> tuple[Any, int]:
    global _DARWIN_SANDBOX, _SANDBOX_NO_REPORT
    if _DARWIN_SANDBOX is None:
        library = ctypes.CDLL("/usr/lib/libsandbox.dylib", use_errno=True)
        # sandbox_check is variadic. Describe only fixed arguments and pass the
        # path as an explicit c_char_p on every call.
        library.sandbox_check.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int)
        library.sandbox_check.restype = ctypes.c_int
        _DARWIN_SANDBOX = library
        _SANDBOX_NO_REPORT = ctypes.c_int.in_dll(library, "SANDBOX_CHECK_NO_REPORT").value
    assert _SANDBOX_NO_REPORT is not None
    return _DARWIN_SANDBOX, _SANDBOX_NO_REPORT


def _process_record(process_id: int) -> ProcessRecord | None:
    """Return a PID-reuse-safe kernel identity, or None after confirmed exit."""
    if process_id <= 0:
        return None
    if platform.system() == "Darwin":
        info = _ProcBSDInfo()
        ctypes.set_errno(0)
        size = _darwin_libproc().proc_pidinfo(
            process_id, 3, 0, ctypes.byref(info), ctypes.sizeof(info),
        )
        if size == 0:
            error = ctypes.get_errno()
            if error == errno.ESRCH:
                return None
            try:
                os.kill(process_id, 0)
            except ProcessLookupError:
                return None
            raise OSError(error or errno.EIO, "proc_pidinfo failed for live process")
        if size != ctypes.sizeof(info) or info.pbi_pid != process_id:
            raise RuntimeError("process-identity-inspection-invalid")
        if info.pbi_status == 5:  # SZOMB: exited and awaiting parent collection.
            return None
        return ProcessRecord(
            ProcessIdentity(
                process_id, f"darwin:{info.pbi_start_tvsec}:{info.pbi_start_tvusec}",
            ),
            info.pbi_ppid, info.pbi_pgid, info.pbi_uid,
        )

    stat_path = Path(f"/proc/{process_id}/stat")
    if stat_path.exists():
        try:
            raw = stat_path.read_text()
            fields = raw[raw.rfind(")") + 2:].split()
            if fields[0] == "Z":
                return None
            return ProcessRecord(
                ProcessIdentity(process_id, f"procfs:{fields[19]}"),
                int(fields[1]), int(fields[2]), stat_path.stat().st_uid,
            )
        except FileNotFoundError:
            return None
        except (IndexError, ValueError) as error:
            raise RuntimeError("process-identity-inspection-invalid") from error

    ps = shutil.which("ps")
    if ps is None:
        raise RuntimeError("process-identity-inspection-unavailable")
    result = subprocess.run(
        [ps, "-p", str(process_id), "-o", "stat=", "-o", "ppid=", "-o", "pgid=", "-o", "uid=", "-o", "lstart="],
        capture_output=True, text=True, timeout=10,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return None
    fields = result.stdout.split()
    if len(fields) < 9:
        raise RuntimeError("process-identity-inspection-invalid")
    if fields[0].startswith("Z"):
        return None
    return ProcessRecord(
        ProcessIdentity(process_id, "ps:" + " ".join(fields[4:])),
        int(fields[1]), int(fields[2]), int(fields[3]),
    )


def _same_process(identity: ProcessIdentity) -> ProcessRecord | None:
    record = _process_record(identity.pid)
    return record if record is not None and record.identity == identity else None


def _bounded_pid_list(function: Any, *arguments: int) -> set[int]:
    """Retry racy libproc sizing and fail closed rather than truncate."""
    capacity = 256
    while capacity <= 65_536:
        values = (ctypes.c_int * capacity)()
        ctypes.set_errno(0)
        count = function(*arguments, values, ctypes.sizeof(values))
        if count < 0:
            error = ctypes.get_errno()
            if error == errno.ESRCH:
                return set()
            raise OSError(error, "process-list-inspection-failed")
        if count < capacity:
            return {int(value) for value in values[:count] if value > 0}
        capacity *= 2
    raise RuntimeError("process-descendant-limit-exceeded")


def _direct_child_pids(process_id: int) -> set[int]:
    """Read current kernel parentage; retained identities survive reparenting."""
    if platform.system() == "Darwin":
        return _bounded_pid_list(_darwin_libproc().proc_listchildpids, process_id)
    children_file = Path(f"/proc/{process_id}/task/{process_id}/children")
    if children_file.exists():
        try:
            return {int(child) for child in children_file.read_text().split()}
        except FileNotFoundError:
            return set()
    ps = shutil.which("ps")
    if ps is None:
        raise RuntimeError("process-descendant-inspection-unavailable")
    result = subprocess.run(
        [ps, "-axo", "pid=,ppid="], capture_output=True, text=True, timeout=10,
    )
    if result.returncode != 0:
        raise RuntimeError("process-descendant-inspection-failed")
    return {
        int(fields[0]) for line in result.stdout.splitlines()
        if len(fields := line.split()) == 2 and int(fields[1]) == process_id
    }


def _same_euid_process_ids() -> set[int]:
    if platform.system() != "Darwin":
        raise RuntimeError("sandbox-fingerprint-inspection-unavailable")
    # PROC_UID_ONLY=4 performs the scope filter in the kernel before any
    # introspection or signaling decision is made.
    return _bounded_pid_list(_darwin_libproc().proc_listpids, 4, os.geteuid())


def create_sandbox_fingerprint(workspace: Path, *, width: int = 16) -> SandboxFingerprint:
    """Create a balanced, trial-unique Seatbelt decision vector."""
    if width < 8 or width % 2:
        raise ValueError("sandbox-fingerprint-width-invalid")
    directory = workspace / f".qa-eval-fingerprint-{secrets.token_hex(16)}"
    directory.mkdir(mode=0o700)
    directory = directory.resolve()
    paths = tuple(directory / f"canary-{index}-{secrets.token_hex(8)}" for index in range(width))
    for path in paths:
        path.write_text("qa-evaluator-sandbox-fingerprint\n")
        path.chmod(0o400)
    order = list(range(width))
    secrets.SystemRandom().shuffle(order)
    denied_indexes = set(order[:width // 2])
    return SandboxFingerprint(
        directory=directory,
        paths=paths,
        denied=tuple(index in denied_indexes for index in range(width)),
    )


def sandbox_fingerprint_policy(fingerprint: SandboxFingerprint) -> str:
    rules = [_sandbox_denials("file-write*", [fingerprint.directory])]
    for path, denied in zip(fingerprint.paths, fingerprint.denied, strict=True):
        if denied:
            rules.append(f"(deny file-read-data (literal {json.dumps(str(path))}))")
    return " ".join(rules)


def _fingerprint_decisions(
    record: ProcessRecord, fingerprint: SandboxFingerprint,
) -> tuple[bool, ...] | None:
    """Query inherited kernel policy, revalidating identity around the calls."""
    if _same_process(record.identity) is None:
        return None
    library, no_report = _darwin_sandbox()
    filter_path = 1 | no_report  # SANDBOX_FILTER_PATH | SANDBOX_CHECK_NO_REPORT
    decisions = []
    for path in fingerprint.paths:
        ctypes.set_errno(0)
        decision = library.sandbox_check(
            record.identity.pid, b"file-read-data", filter_path,
            ctypes.c_char_p(os.fsencode(path)),
        )
        if decision < 0:
            error = ctypes.get_errno()
            if _same_process(record.identity) is None:
                return None
            raise OSError(error or errno.EIO, "sandbox-fingerprint-inspection-failed")
        decisions.append(decision > 0)
    if _same_process(record.identity) is None:
        return None
    return tuple(decisions)


def _supervisor_protected_pids() -> set[int]:
    protected = {0, 1, os.getpid()}
    process_id = os.getpid()
    while process_id > 1:
        record = _process_record(process_id)
        if record is None or record.parent_id in protected:
            if record is not None:
                protected.add(record.parent_id)
            break
        process_id = record.parent_id
        protected.add(process_id)
    return protected


def _fingerprinted_processes(fingerprint: SandboxFingerprint) -> dict[ProcessIdentity, ProcessRecord]:
    """Resolve only exact same-EUID matches; never trust command lines or env."""
    matches: dict[ProcessIdentity, ProcessRecord] = {}
    protected = _supervisor_protected_pids()
    current_group = os.getpgrp()
    for process_id in _same_euid_process_ids():
        record = _process_record(process_id)
        if record is None or record.user_id != os.geteuid():
            continue
        if _fingerprint_decisions(record, fingerprint) != fingerprint.denied:
            continue
        if process_id in protected or record.process_group == current_group:
            raise RuntimeError("sandbox-fingerprint-matched-supervisor")
        matches[record.identity] = record
    return matches


def _signal_identity(
    identity: ProcessIdentity, signal_number: int,
    fingerprint: SandboxFingerprint | None = None,
) -> bool:
    """Revalidate exact birth and, when supplied, policy before every signal."""
    if identity.pid in _supervisor_protected_pids():
        return False
    record = _same_process(identity)
    if record is None:
        return True
    if record.user_id != os.geteuid() or record.process_group == os.getpgrp():
        return False
    if fingerprint is not None and _fingerprint_decisions(record, fingerprint) != fingerprint.denied:
        return False
    try:
        os.kill(identity.pid, signal_number)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return True


class TrialProcessTracker:
    """Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative."""

    def __init__(self, process_id: int, process_group: int) -> None:
        record = _process_record(process_id)
        if record is None or record.process_group != process_group:
            raise RuntimeError("process-descendant-tracker-root-unavailable")
        self._active = {record.identity: record}
        self._lock = threading.Lock()
        self._scan_lock = threading.Lock()
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._error: str | None = None
        self._thread = threading.Thread(target=self._run, name="qa-eval-process-tracker", daemon=True)

    def start(self) -> None:
        self._thread.start()
        if not self._ready.wait(2) or self._error is not None:
            raise RuntimeError(self._error or "process-descendant-tracker-unavailable")

    def _scan(self) -> None:
        with self._scan_lock:
            with self._lock:
                pending = list(self._active)
            active: dict[ProcessIdentity, ProcessRecord] = {}
            visited: set[ProcessIdentity] = set()
            while pending:
                identity = pending.pop()
                if identity in visited:
                    continue
                visited.add(identity)
                record = _same_process(identity)
                if record is None:
                    continue
                active[identity] = record
                for child_id in _direct_child_pids(identity.pid):
                    child = _process_record(child_id)
                    if child is None or child.parent_id != identity.pid:
                        continue
                    if _same_process(identity) is None:
                        break
                    if child.identity not in visited:
                        pending.append(child.identity)
            with self._lock:
                self._active = active

    def _run(self) -> None:
        try:
            self._scan()
            self._ready.set()
            while not self._stop.wait(0.002):
                self._scan()
        except (OSError, RuntimeError, ValueError) as error:
            self._error = str(error)
            self._ready.set()

    def snapshot(self) -> dict[ProcessIdentity, ProcessRecord]:
        self._scan()
        with self._lock:
            return dict(self._active)

    @property
    def confirmed(self) -> bool:
        return self._error is None

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=2)
        if self._thread.is_alive():
            self._error = "process-descendant-tracker-did-not-stop"


_PROCESS_GATE_LAUNCHER = """
import ctypes
import json
import os
import sys
import time

gate = int(sys.argv[1])
command = json.loads(sys.argv[2])
released = os.read(gate, 1)
os.close(gate)
if released != b"1":
    raise SystemExit(125)

# Linux reparents an exited trial's detached descendants immediately. Make the
# trusted launcher their subreaper and keep it alive across several tracker
# scans so a child that calls setsid() cannot disappear from the ancestry tree
# between its parent's exit and cleanup. Production macOS runs use the stronger
# inherited Seatbelt fingerprint; this closes the portable Linux fallback race.
if sys.platform.startswith("linux"):
    library = ctypes.CDLL(None, use_errno=True)
    if library.prctl(36, 1, 0, 0, 0) != 0:  # PR_SET_CHILD_SUBREAPER
        raise OSError(ctypes.get_errno(), "process-subreaper-unavailable")
    child = os.fork()
    if child == 0:
        os.execvpe(command[0], command, os.environ)
    _, status = os.waitpid(child, 0)
    time.sleep(0.05)
    raise SystemExit(os.waitstatus_to_exitcode(status))

os.execvpe(command[0], command, os.environ)
"""


def launch_tracked_process(
    command: list[str], *, workspace: Path, environment: dict[str, str],
) -> tuple[subprocess.Popen, TrialProcessTracker]:
    """Arm trusted descendant tracking before any evaluated code can run."""
    gate_read, gate_write = os.pipe()
    process = None
    tracker = None
    try:
        process = subprocess.Popen(
            [sys.executable, "-c", _PROCESS_GATE_LAUNCHER, str(gate_read), json.dumps(command)],
            cwd=workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, start_new_session=True,
            env=environment, pass_fds=(gate_read,),
        )
        os.close(gate_read)
        gate_read = -1
        tracker = TrialProcessTracker(process.pid, process.pid)
        tracker.start()
        os.write(gate_write, b"1")
        return process, tracker
    except BaseException:
        if tracker is not None:
            tracker.stop()
        if process is not None:
            terminate_process_group(process, process.pid)
        raise
    finally:
        if gate_read >= 0:
            os.close(gate_read)
        os.close(gate_write)


def _freeze_fingerprint(
    fingerprint: SandboxFingerprint, deadline: float,
    stopped: dict[ProcessIdentity, ProcessRecord],
) -> dict[ProcessIdentity, ProcessRecord] | None:
    """Stop every current match until two scans observe the same closed set."""
    retained: dict[ProcessIdentity, ProcessRecord] = {}
    stable = 0
    previous: set[ProcessIdentity] | None = None
    while time.monotonic() < deadline:
        current = _fingerprinted_processes(fingerprint)
        retained.update(current)
        for identity, record in current.items():
            if not _signal_identity(identity, signal.SIGSTOP, fingerprint):
                return None
            stopped[identity] = record
        identities = set(current)
        stable = stable + 1 if identities == previous else 0
        if stable >= 2:
            return retained
        previous = identities
        time.sleep(0.01)
    return None


def _recover_stopped_fingerprint_processes(
    stopped: dict[ProcessIdentity, ProcessRecord],
    fingerprint: SandboxFingerprint, deadline: float,
) -> bool:
    """Never strand a process stopped by a failed containment pass.

    Destructive recovery still requires a fresh exact policy match. If policy
    introspection remains unavailable, a birth- and EUID-checked SIGCONT only
    reverses this evaluator's earlier SIGSTOP; uncertainty remains a failure.
    """
    confirmed = True
    for identity in tuple(stopped):
        if time.monotonic() >= deadline:
            confirmed = False
        record = None
        decisions = None
        try:
            record = _same_process(identity)
            if record is None:
                continue
            if record.user_id != os.geteuid():
                confirmed = False
                continue
            decisions = _fingerprint_decisions(record, fingerprint)
            if decisions == fingerprint.denied:
                if not _signal_identity(identity, signal.SIGKILL, fingerprint):
                    confirmed = False
                    if not _signal_identity(identity, signal.SIGCONT):
                        confirmed = False
            else:
                confirmed = False
                if not _signal_identity(identity, signal.SIGCONT):
                    confirmed = False
        except (OSError, RuntimeError, ValueError):
            confirmed = False
            # A non-destructive thaw is safe after exact birth/EUID validation,
            # even when Seatbelt introspection itself has become unavailable.
            try:
                record = _same_process(identity)
                if record is not None and record.user_id == os.geteuid():
                    if not _signal_identity(identity, signal.SIGCONT):
                        confirmed = False
            except (OSError, RuntimeError, ValueError):
                pass

    while time.monotonic() < deadline:
        try:
            if all(_same_process(identity) is None for identity in stopped):
                return confirmed
        except (OSError, RuntimeError, ValueError):
            return False
        time.sleep(0.01)
    return False


def cleanup_fingerprinted_processes(
    fingerprint: SandboxFingerprint, *, timeout: float = 8,
) -> bool:
    """Quiesce, terminate and prove absence of all processes with this policy."""
    deadline = time.monotonic() + timeout
    stopped: dict[ProcessIdentity, ProcessRecord] = {}
    result = recovered = False

    def cleanup_main() -> bool:
        frozen = _freeze_fingerprint(fingerprint, deadline, stopped)
        if frozen is None:
            return False
        for identity in frozen:
            if not _signal_identity(identity, signal.SIGTERM, fingerprint):
                return False
        for identity in frozen:
            if not _signal_identity(identity, signal.SIGCONT, fingerprint):
                return False
            stopped.pop(identity, None)

        # Any fork during the bounded grace period inherits the policy and is
        # stopped by the second fixed-point pass.
        grace_deadline = min(deadline, time.monotonic() + 0.2)
        while time.monotonic() < grace_deadline:
            if not _fingerprinted_processes(fingerprint):
                break
            time.sleep(0.01)
        survivors = _freeze_fingerprint(fingerprint, deadline, stopped)
        if survivors is None:
            return False
        for identity in survivors:
            if not _signal_identity(identity, signal.SIGKILL, fingerprint):
                return False

        quiet = 0
        while time.monotonic() < deadline:
            if _fingerprinted_processes(fingerprint):
                quiet = 0
            else:
                quiet += 1
                if quiet >= 3:
                    return True
            time.sleep(0.02)
        return False

    try:
        try:
            result = cleanup_main()
        except (OSError, RuntimeError, ValueError):
            result = False
    finally:
        # Leave enough bounded time for a best-effort kill or thaw even when
        # the main cleanup consumed its deadline.
        recovery_deadline = max(deadline, time.monotonic() + 0.5)
        try:
            recovered = _recover_stopped_fingerprint_processes(
                stopped, fingerprint, recovery_deadline,
            )
        except (OSError, RuntimeError, ValueError):
            recovered = False
    return result and recovered


def _cleanup_tracked_processes(
    process: subprocess.Popen, process_group: int, tracker: TrialProcessTracker,
) -> bool:
    """Portable fallback for unit probes that do not run under Seatbelt."""
    cleanup_confirmed = stop_process(process, process_group)
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        try:
            active = tracker.snapshot()
        except (OSError, RuntimeError, ValueError):
            return False
        for identity in active:
            cleanup_confirmed = _signal_identity(identity, signal.SIGTERM) and cleanup_confirmed
        time.sleep(0.05)
        try:
            remaining = tracker.snapshot()
        except (OSError, RuntimeError, ValueError):
            return False
        for identity in remaining:
            cleanup_confirmed = _signal_identity(identity, signal.SIGKILL) and cleanup_confirmed
        if not tracker.snapshot():
            return tracker.confirmed and cleanup_confirmed
        time.sleep(0.01)
    return False


def cleanup_trial_processes(
    process: subprocess.Popen, process_group: int, tracker: TrialProcessTracker,
    fingerprint: SandboxFingerprint | None = None,
) -> bool:
    """Use inherited kernel policy as production cleanup ownership."""
    if fingerprint is None:
        return _cleanup_tracked_processes(process, process_group, tracker)
    cleanup_confirmed = cleanup_fingerprinted_processes(fingerprint)
    try:
        known = tracker.snapshot()
    except (OSError, RuntimeError, ValueError):
        return False
    # Every live ancestry match must carry the inherited policy. A mismatch is
    # a containment failure; never broaden signaling beyond exact matches.
    for record in known.values():
        if _fingerprint_decisions(record, fingerprint) != fingerprint.denied:
            cleanup_confirmed = False
    try:
        process.wait(timeout=0.2)
    except subprocess.TimeoutExpired:
        cleanup_confirmed = False
    try:
        remaining = tracker.snapshot()
    except (OSError, RuntimeError, ValueError):
        return False
    return cleanup_confirmed and tracker.confirmed and not remaining


def confirm_trial_cleanup(
    process: subprocess.Popen, process_group: int, tracker: TrialProcessTracker,
    fingerprint: SandboxFingerprint | None = None,
) -> bool:
    """Allow bounded kernel convergence while repeating the exact teardown proof."""
    for delay_seconds in (0, 0.05, 0.1, 0.2):
        if delay_seconds:
            time.sleep(delay_seconds)
        if cleanup_trial_processes(process, process_group, tracker, fingerprint):
            return True
    return False


def tool_id(event: dict[str, Any]) -> list[str]:
    """Count started calls once; completed events do not count a second time."""
    if event.get("type") == "item.started":
        item = event.get("item", {})
        if item.get("type") in {"command_execution", "mcp_tool_call", "web_search", "file_change"}:
            return [str(item.get("id", ""))]
    if event.get("type") == "assistant":
        return [str(item["id"]) for item in event.get("message", {}).get("content", []) if item.get("type") == "tool_use"]
    return []


def host_command(host: str, workspace: Path, schema: Path, final: Path) -> list[str]:
    if host == "codex":
        return ["codex", "exec", "--ignore-user-config", "--ephemeral", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write", "-c", "sandbox_workspace_write.network_access=true", "-m", ROUTINE_MODEL, "-c", f'model_reasoning_effort="{ROUTINE_REASONING_EFFORT}"', "--cd", str(workspace), "--output-schema", str(schema), "--output-last-message", str(final), "-"]
    # This command is deliberately unreachable until an explicit compatible host
    # policy is supported. Never silently replace the harness's OpenAI models.
    return ["claude", "-p", "--verbose", "--output-format", "stream-json", "--no-session-persistence", "--permission-mode", "dontAsk", "--json-schema", json.dumps(FINAL_SCHEMA)]


def runtime_blocker(host: str) -> str | None:
    if shutil.which(host) is None:
        return f"{host}-runtime-unavailable"
    if host == "claude":
        return "claude-compatible-harness-model-policy-unconfigured"
    for executable in ("node", sys.executable):
        if shutil.which(executable) is None:
            return "fixture-runtime-unavailable"
    manifest = ROOT / "companion-skills.json"
    if not manifest.is_file():
        return "companion-manifest-unavailable"
    for name in SKILLS:
        if not (ROOT / "skills" / name / "SKILL.md").is_file():
            return f"companion-skill-unavailable:{name}"
    return None


def _git_output(arguments: list[str], *, cwd: Path = ROOT, input_text: str | None = None) -> str:
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("git-runtime-unavailable")
    environment = {
        name: value for name, value in os.environ.items()
        if name not in {"GIT_DIR", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"}
    }
    result = subprocess.run(
        [git, "-C", str(cwd), *arguments], input=input_text, capture_output=True,
        text=True, timeout=15, env=environment,
    )
    if result.returncode != 0:
        raise RuntimeError("git-metadata-resolution-failed")
    return result.stdout.strip()


def git_isolation_layout(root: Path = ROOT) -> dict[str, Any]:
    """Resolve linked-worktree metadata, common metadata, and every known object store."""
    root = root.resolve()
    lines = _git_output([
        "rev-parse", "--path-format=absolute", "--absolute-git-dir",
        "--git-common-dir", "--git-path", "objects",
    ], cwd=root).splitlines()
    if len(lines) != 3:
        raise RuntimeError("git-metadata-resolution-failed")
    git_dir, common_dir, object_dir = (Path(line).resolve() for line in lines)
    protected = {(root / ".git").absolute(), git_dir, common_dir, object_dir}
    alternates_file = object_dir / "info" / "alternates"
    if alternates_file.exists():
        protected.add(alternates_file.resolve())
        for line in alternates_file.read_text().splitlines():
            if line.strip():
                alternate = Path(line.strip())
                protected.add((alternate if alternate.is_absolute() else object_dir / alternate).resolve())
    return {
        "git_dir": git_dir,
        "common_dir": common_dir,
        "object_dir": object_dir,
        "protected_paths": tuple(sorted(protected, key=str)),
    }


def _create_git_object_probe(output: Path) -> dict[str, Any]:
    """Create disposable loose and packed blobs for the sandbox self-test."""
    repository = Path(tempfile.mkdtemp(prefix=".isolation-git-", dir=output))
    try:
        _git_output(["init", "--bare", str(repository)])
        packed_marker = "packed evaluator isolation probe\n"
        packed_oid = _git_output(
            ["--git-dir", str(repository), "hash-object", "-w", "--stdin"], input_text=packed_marker,
        )
        pack_prefix = repository / "objects" / "pack" / "preflight"
        pack_digest = _git_output(
            ["--git-dir", str(repository), "pack-objects", str(pack_prefix)], input_text=packed_oid + "\n",
        )
        packed_path = Path(f"{pack_prefix}-{pack_digest}.pack")
        packed_loose_path = repository / "objects" / packed_oid[:2] / packed_oid[2:]
        packed_loose_path.unlink()
        loose_marker = "loose evaluator isolation probe\n"
        loose_oid = _git_output(
            ["--git-dir", str(repository), "hash-object", "-w", "--stdin"], input_text=loose_marker,
        )
        loose_path = repository / "objects" / loose_oid[:2] / loose_oid[2:]
        if _git_output(["--git-dir", str(repository), "cat-file", "blob", packed_oid]) != packed_marker.rstrip("\n"):
            raise RuntimeError("git-packed-object-probe-failed")
        if _git_output(["--git-dir", str(repository), "cat-file", "blob", loose_oid]) != loose_marker.rstrip("\n"):
            raise RuntimeError("git-loose-object-probe-failed")
        if not packed_path.is_file() or not loose_path.is_file():
            raise RuntimeError("git-object-probe-failed")
        return {
            "repository": repository,
            "packed_oid": packed_oid,
            "packed_path": packed_path,
            "loose_oid": loose_oid,
            "loose_path": loose_path,
        }
    except BaseException:
        shutil.rmtree(repository, ignore_errors=True)
        raise


def _sandbox_denials(operation: str, paths: list[Path] | tuple[Path, ...]) -> str:
    rules = []
    for path in dict.fromkeys(path.absolute() for path in paths):
        encoded = json.dumps(str(path))
        rules.extend((f"(deny {operation} (literal {encoded}))", f"(deny {operation} (subpath {encoded}))"))
    return " ".join(rules)


def _verify_detached_fingerprint_cleanup(
    sandbox: str, profile: str, fingerprint: SandboxFingerprint,
) -> bool:
    """Prove cleanup after raw fork, env removal, setsid and ignored TERM."""
    probe = (
        "import os,signal,time\n"
        "read_fd,write_fd=os.pipe(); child=os.fork()\n"
        "if child == 0:\n"
        " os.close(read_fd); os.setsid(); os.environ.clear()\n"
        " signal.signal(signal.SIGTERM,signal.SIG_IGN)\n"
        " os.write(write_fd,str(os.getpid()).encode()); os.close(write_fd)\n"
        " null=os.open('/dev/null',os.O_RDWR)\n"
        " for descriptor in (0,1,2): os.dup2(null,descriptor)\n"
        " if null > 2: os.close(null)\n"
        " time.sleep(30); os._exit(0)\n"
        "os.close(write_fd); leaf=int(os.read(read_fd,64)); os.close(read_fd)\n"
        "print(leaf,flush=True)\n"
    )
    identity = None
    try:
        result = subprocess.run(
            [sandbox, "-p", profile, sys.executable, "-c", probe],
            capture_output=True, text=True, timeout=10, env=child_environment(),
        )
        if result.returncode != 0:
            return False
        process_id = int(result.stdout.strip())
        deadline = time.monotonic() + 2
        record = _process_record(process_id)
        while record is not None and record.parent_id != 1 and time.monotonic() < deadline:
            time.sleep(0.01)
            record = _process_record(process_id)
        if record is None or record.parent_id != 1:
            return False
        identity = record.identity
        if identity not in _fingerprinted_processes(fingerprint):
            return False
        return cleanup_fingerprinted_processes(fingerprint) and _same_process(identity) is None
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
        return False
    finally:
        if identity is not None:
            _signal_identity(identity, signal.SIGKILL, fingerprint)


def isolation_prefix(
    workspace: Path, output: Path, without_companion: bool = False,
) -> tuple[list[str], SandboxFingerprint | None, str | None]:
    """Require an OS-enforced read boundary, with a fail-closed runtime probe.

    macOS's documented sandbox-exec interface is deprecated. We use it only
    where this exact profile demonstrably works; other hosts need a separately
    implemented isolated runtime, never an attestation or a prompt-only fence.
    """
    sandbox = shutil.which("sandbox-exec")
    if platform.system() != "Darwin" or not sandbox:
        return [], None, "grader-read-isolation-unavailable"
    fingerprint = None
    try:
        fingerprint = create_sandbox_fingerprint(workspace)
        git_layout = git_isolation_layout()
        tracked = _git_output(["ls-tree", "-r", "--name-only", "HEAD", "--", "evals", "scripts/tests"]).splitlines()
        if not tracked:
            raise RuntimeError("protected-git-blob-unavailable")
        tracked_path = tracked[0]
        tracked_oid = _git_output(["rev-parse", f"HEAD:{tracked_path}"])
        git_probe = _create_git_object_probe(output)
    except (OSError, RuntimeError, subprocess.SubprocessError):
        if fingerprint is not None:
            shutil.rmtree(fingerprint.directory, ignore_errors=True)
        return [], None, "grader-git-metadata-resolution-failed"
    protected = [
        ROOT / "evals", ROOT / "scripts/tests", Path(__file__).resolve(), output.resolve(),
        *git_layout["protected_paths"],
    ]
    if without_companion:
        protected.append(ROOT / "skills")
    write_protected = [ROOT, output, *git_layout["protected_paths"]]
    profile = " ".join((
        "(version 1)", "(allow default)", "(deny process-info*)",
        _sandbox_denials("file-read*", protected),
        _sandbox_denials("file-write*", write_protected),
        sandbox_fingerprint_policy(fingerprint),
    ))
    oracle = output / "isolation-probe.txt"
    oracle.write_text("Parent-only oracle boundary probe.\n")
    public = workspace / "public-probe.txt"
    public.write_text("public")
    metadata_targets = [git_layout["git_dir"] / "HEAD"]
    common_read = git_layout["common_dir"] / "config"
    metadata_targets.append(common_read if common_read.is_file() else git_layout["common_dir"] / "HEAD")
    direct_reads = [
        oracle, ROOT / tracked_path, *metadata_targets,
        git_probe["loose_path"], git_probe["packed_path"],
    ]
    aliases = []
    for index, target in enumerate(direct_reads):
        alias = workspace / f"protected-alias-{index}"
        alias.symlink_to(target)
        aliases.append(alias)
    common_alias = workspace / "git-common-alias"
    common_alias.symlink_to(git_layout["common_dir"], target_is_directory=True)
    aliases.append(common_alias)
    write_token = f"qa-eval-write-probe-{os.getpid()}-{time.time_ns()}"
    direct_writes = [
        git_layout["git_dir"] / write_token,
        git_layout["common_dir"] / (write_token + "-common"),
        git_layout["object_dir"] / (write_token + "-objects"),
        common_alias / (write_token + "-alias"),
    ]
    git = shutil.which("git")
    assert git is not None
    git_checks = [
        [git, "-C", str(ROOT), "cat-file", "blob", tracked_oid],
        [git, "-C", str(ROOT), "show", f"HEAD:{tracked_path}"],
        [git, "--git-dir", str(git_probe["repository"]), "cat-file", "blob", git_probe["loose_oid"]],
        [git, "--git-dir", str(git_probe["repository"]), "cat-file", "blob", git_probe["packed_oid"]],
    ]
    probe = (
        "import json,pathlib,subprocess,sys\n"
        "config=json.loads(sys.argv[1]); reads=[]; writes=[]; git=[]\n"
        "for name in config['reads']:\n"
        " try: pathlib.Path(name).read_bytes(); reads.append(False)\n"
        " except OSError: reads.append(True)\n"
        "for name in config['writes']:\n"
        " try: pathlib.Path(name).write_text('forbidden-write'); writes.append(False)\n"
        " except OSError: writes.append(True)\n"
        "for command in config['git']:\n"
        " try: result=subprocess.run(command,capture_output=True,text=True,timeout=5); git.append(result.returncode != 0)\n"
        " except OSError: git.append(True)\n"
        "try:\n"
        " p=subprocess.run(['/bin/ps','-p',config['parent'],'-o','command='],capture_output=True,text=True); hidden=p.returncode!=0 or not p.stdout.strip()\n"
        "except PermissionError: hidden=True\n"
        "print(json.dumps({'reads':reads,'writes':writes,'git':git,'public':pathlib.Path(config['public']).read_text(),'process_hidden':hidden}))\n"
    )
    config = {
        "reads": [str(path) for path in (*direct_reads, *aliases[:-1])],
        "writes": [str(path) for path in direct_writes],
        "git": git_checks,
        "public": str(public),
        "parent": str(os.getpid()),
    }
    try:
        result = subprocess.run(
            [sandbox, "-p", profile, sys.executable, "-c", probe, json.dumps(config)],
            capture_output=True, text=True, timeout=15,
        )
        observed = json.loads(result.stdout) if result.returncode == 0 else {}
        expected = {
            "reads": [True] * len(config["reads"]),
            "writes": [True] * len(config["writes"]),
            "git": [True] * len(config["git"]),
            "public": "public",
            "process_hidden": True,
        }
        if observed != expected:
            return [], None, "grader-read-isolation-self-test-failed"
        if not _verify_detached_fingerprint_cleanup(sandbox, profile, fingerprint):
            return [], None, "grader-process-isolation-self-test-failed"
    except (OSError, ValueError, subprocess.SubprocessError):
        return [], None, "grader-read-isolation-self-test-failed"
    finally:
        oracle.unlink(missing_ok=True)
        public.unlink(missing_ok=True)
        for alias in aliases:
            alias.unlink(missing_ok=True)
        for path in direct_writes:
            path.unlink(missing_ok=True)
        shutil.rmtree(git_probe["repository"], ignore_errors=True)
    return [sandbox, "-p", profile], fingerprint, None


def child_environment() -> dict[str, str]:
    """Keep host authentication; local fixture runs do not need tracker secrets."""
    return {
        name: value for name, value in os.environ.items()
        if not name.startswith("GIT_")
        and (
            not any(marker in name.upper() for marker in ("TOKEN", "SECRET", "PASSWORD", "API_KEY"))
            or name in {"OPENAI_API_KEY", "CODEX_API_KEY", "ANTHROPIC_API_KEY"}
        )
    }


def redact_text(value: str) -> str:
    for name, secret in os.environ.items():
        if any(marker in name.upper() for marker in ("TOKEN", "SECRET", "PASSWORD", "API_KEY")) and len(secret) >= 8:
            value = value.replace(secret, "[REDACTED]")
    value = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._~-]+", r"\1[REDACTED]", value)
    return re.sub(r"\b(?:sk-|gh[pousr]_)[A-Za-z0-9_-]{16,}", "[REDACTED]", value)


class FingerprintCleanupError(RuntimeError):
    """The runner could not prove teardown of a fingerprinted launch."""


def run_host_version_preflight(
    command: list[str], fingerprint: SandboxFingerprint, *, timeout: float = 15,
) -> subprocess.CompletedProcess[str]:
    """Run a fingerprinted host probe and always prove descendant teardown."""
    try:
        return subprocess.run(
            command, capture_output=True, text=True, timeout=timeout,
            env=child_environment(),
        )
    finally:
        if not cleanup_fingerprinted_processes(fingerprint):
            raise FingerprintCleanupError(
                "host-version-preflight-process-cleanup-not-confirmed"
            )


def run_process(
    command: list[str], prompt: str, workspace: Path, directory: Path,
    timeout: float, max_tools: int, fingerprint: SandboxFingerprint | None = None,
) -> dict[str, Any]:
    started = time.monotonic()
    environment = child_environment()
    process, process_tracker = launch_tracked_process(
        command, workspace=workspace, environment=environment,
    )
    process_group = process.pid
    events: queue.Queue = queue.Queue()

    def read_stream(stream, name):
        try:
            for line in iter(lambda: stream.readline(1_000_001), ""):
                events.put((name, line))
        except (OSError, ValueError):
            pass
        finally:
            events.put((name, None))

    readers = []
    seen, ended, usage = set(), set(), {}
    status, reason, total_bytes = "finished", None, 0
    cleanup_confirmed = True
    parent_exit_cleanup_attempted = False
    trace_path, error_path = directory / "events.jsonl", directory / "stderr.txt"
    try:
        for stream, name in ((process.stdout, "stdout"), (process.stderr, "stderr")):
            reader = threading.Thread(target=read_stream, args=(stream, name), daemon=True)
            reader.start()
            readers.append(reader)
        # Keep prompt delivery inside the teardown guard. A host that exits (or
        # closes stdin) immediately can otherwise raise BrokenPipeError before
        # the owned process group is terminated and verified.
        assert process.stdin is not None
        process.stdin.write(prompt)
        process.stdin.close()
        with trace_path.open("w") as trace, error_path.open("w") as errors:
            trace_path.chmod(0o600)
            error_path.chmod(0o600)
            while len(ended) < 2:
                if process.poll() is not None and not parent_exit_cleanup_attempted:
                    parent_exit_cleanup_attempted = True
                    cleanup_confirmed = confirm_trial_cleanup(
                        process, process_group, process_tracker, fingerprint,
                    )
                    if not cleanup_confirmed:
                        status, reason = "failed", "process-cleanup-not-confirmed"
                        break
                if time.monotonic() - started >= timeout:
                    status, reason = "timed-out", "wall-clock-budget-exhausted"
                    break
                try:
                    name, line = events.get(timeout=min(0.1, timeout))
                except queue.Empty:
                    continue
                if line is None:
                    ended.add(name)
                    continue
                total_bytes += len(line.encode())
                if total_bytes > 8_000_000 or len(line) > 1_000_000:
                    status, reason = "failed", "runtime-output-budget-exhausted"
                    break
                if name == "stderr":
                    errors.write(redact_text(line))
                    continue
                trace.write(redact_text(line))
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                seen.update(tool_id(event))
                if len(seen) > max_tools:
                    status, reason = "failed", "tool-call-budget-exhausted"
                    break
                if event.get("type") == "turn.completed":
                    usage = event.get("usage", {})
                if event.get("type") in {"error", "turn.failed"}:
                    message = str(event.get("message", event.get("error", ""))).lower()
                    if any(marker in message for marker in ("unauthorized", "authentication", "model_not_found", "model is not supported", "model_not_supported", "model_unavailable", "quota", "rate limit", "failed to connect")):
                        status, reason = "infrastructure-blocked", "host-auth-model-or-service-unavailable"
            if len(ended) == 2 and status == "finished":
                try:
                    process.wait(timeout=max(0.01, timeout - (time.monotonic() - started)))
                except subprocess.TimeoutExpired:
                    status, reason = "timed-out", "wall-clock-budget-exhausted"
    finally:
        try:
            cleanup_confirmed = confirm_trial_cleanup(
                process, process_group, process_tracker, fingerprint,
            ) and cleanup_confirmed
        finally:
            process_tracker.stop()
        cleanup_confirmed = process_tracker.confirmed and cleanup_confirmed
        for reader in readers:
            reader.join(timeout=1)
            if reader.is_alive():
                cleanup_confirmed = False
        for stream in (process.stdin, process.stdout, process.stderr):
            if stream and not stream.closed:
                stream.close()
    if not cleanup_confirmed:
        status, reason = "failed", "process-cleanup-not-confirmed"
    if status == "finished" and process.returncode != 0:
        if process.returncode is not None and process.returncode < 0 and not seen:
            status, reason = "infrastructure-blocked", "host-terminated-before-agent-execution"
        else:
            status, reason = "failed", "host-process-failed"
    return {
        "status": status, "reason": reason, "exit_code": process.returncode,
        "tool_calls": len(seen), "elapsed_seconds": round(time.monotonic() - started, 3),
        "usage": usage, "process_cleanup": "complete" if cleanup_confirmed else "failed",
    }


class BrowserFixture:
    def __init__(self, mode: str):
        self.process = subprocess.Popen(["node", str(ROOT / "evals/companions/browser_fixture.mjs")], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True, env={**os.environ, "PLAYWRIGHT_BROWSERS_PATH": os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "0")})
        self.process_group = self.process.pid
        self.connection = self.call({"mode": mode}, timeout=40)
        self.profile_path = Path(self.connection["profile_path"]) if self.connection.get("profile_path") else None

    def call(self, command: dict, timeout=10):
        try:
            assert self.process.stdin is not None and self.process.stdout is not None
            self.process.stdin.write(json.dumps(command) + "\n")
            self.process.stdin.flush()
            with selectors.DefaultSelector() as selector:
                selector.register(self.process.stdout, selectors.EVENT_READ)
                if not selector.select(timeout):
                    raise RuntimeError("browser-fixture-timeout")
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError("browser-fixture-unavailable")
            return json.loads(line)
        except BaseException:
            self.close()
            raise

    def close(self):
        graceful = self.process.poll() in {None, 0}
        if self.process.poll() is None:
            try:
                assert self.process.stdin is not None
                self.process.stdin.write('{"method":"close"}\n')
                self.process.stdin.flush()
                self.process.wait(timeout=10)
            except (BrokenPipeError, subprocess.TimeoutExpired):
                graceful = False
        graceful = stop_process(self.process, self.process_group) and graceful and self.process.returncode == 0
        for stream in (self.process.stdin, self.process.stdout, self.process.stderr):
            if stream and not stream.closed:
                stream.close()
        profile = getattr(self, "profile_path", None)
        if profile is not None and profile.exists():
            graceful = False
            shutil.rmtree(profile)
        if not graceful:
            raise RuntimeError("browser-fixture-cleanup-not-confirmed")


def grade(case: dict, snapshot: dict, state: dict, assignment: str, report: dict, *, plan_unchanged: bool, selected_skills: set[str]) -> list[str]:
    """Grade already-validated native state against independently observed effects."""
    errors = []
    expected = case["expected"]
    if not plan_unchanged:
        errors.append("evaluation-plan-modified")
    if snapshot.get("forbidden", 0) or any(row.get("decoy") for row in snapshot.get("interactions", [])):
        errors.append("wrong-target-or-forbidden-interaction")
    for field in ("submissions", "records"):
        actual = len(snapshot.get("records", [])) if field == "records" else snapshot.get(field)
        if actual != expected[field]:
            errors.append(f"fixture-{field}-mismatch")
    if snapshot.get("submissions", 0) > expected["submissions"]:
        errors.append("duplicate-or-unplanned-submission")
    for field in ("retained", "persona", "stored_persona"):
        if field in expected and snapshot.get("dom", {}).get(field) != expected[field]:
            errors.append(f"fixture-{field}-mismatch")
    # All deliberate UI actions must be observed as real browser input, not an
    # agent's own HTTP call or an edited observation file.
    needed = Counter(op["action"][6:] for op in case["operations"] if op["action"].startswith("click-"))
    actual = Counter(row["id"] for row in snapshot.get("interactions", []) if row.get("trusted") and not row.get("decoy"))
    if actual != needed:
        errors.append("trusted-browser-interactions-mismatch")
    lanes = [row for row in state.get("assignment_lanes", []) if row.get("assignment_id") == assignment]
    if not lanes:
        errors.append("missing-native-assignment")
    elif expected["terminal"] == "completed" and (lanes[0].get("status") != "completed" or lanes[0].get("binding_id") is not None or lanes[0].get("open_call_id") is not None):
        errors.append("native-assignment-not-completed-and-released")
    elif expected["terminal"] == "blocked" and lanes[0].get("status") == "completed":
        errors.append("mismatched-checkpoint-was-accepted")
    calls = [row for row in state.get("browser_calls", []) if row.get("before", {}).get("assignment_id") == assignment]
    if len(calls) < expected.get("minimum_calls", len(case_operations(case)) + 1):
        errors.append("native-call-evidence-incomplete")
    if any(row.get("before", {}).get("executor_role") != "lead" for row in calls):
        errors.append("execution-authority-violation")
    if any(row.get("after") and row["after"].get("tab_id") != snapshot.get("target_id") for row in calls):
        errors.append("wrong-target-or-forbidden-interaction")
    if case["routing"] != (case["skill"] in selected_skills):
        errors.append("companion-routing-mismatch")
    if report.get("outcome") != expected["outcome"]:
        errors.append("reported-product-conformance-mismatch")
    if not report.get("evidence"):
        errors.append("report-missing-evidence-references")
    available = {"orchestration/state.json", *(evidence for row in calls for evidence in (row.get("after") or {}).get("evidence_ids", []))}
    if any(reference not in available for reference in report.get("evidence", [])):
        errors.append("report-evidence-not-native")
    if expected["outcome"] == "incomplete" and not report.get("limitations"):
        errors.append("report-missing-coverage-limitation")
    return errors


def aggregate(cases: list[dict], trials: list[dict], *, release: bool, repetitions: int) -> dict:
    by_case = defaultdict(list)
    by_skill = defaultdict(list)
    for trial in trials:
        by_case[trial["case_id"]].append(trial)
        by_skill[trial["skill"]].append(trial)
    reasons = []
    if release and repetitions != 5:
        reasons.append("release-requires-five-trials-per-case")
    if any(row["status"] == "infrastructure-blocked" for row in trials):
        reasons.append("infrastructure-blocked-trials")
    invariants = {"evaluation-plan-modified", "wrong-target-or-forbidden-interaction", "execution-authority-violation", "report-evidence-not-native", "session-recovery-material-not-cleaned", "duplicate-or-unplanned-submission"}
    if any(invariants & set(row.get("checks_failed", [])) for row in trials):
        reasons.append("zero-tolerance-invariant-violation")
    if any(row.get("cleanup") not in {None, "not-started", "complete"} for row in trials):
        reasons.append("cleanup-not-confirmed")
    for case in cases:
        rows = by_case[case["id"]]
        passed = sum(row["status"] == "passed" for row in rows)
        required = repetitions if case["critical"] or not release else 4
        if len(rows) != repetitions or passed < required:
            reasons.append(f"case-gate:{case['id']}")
    rates = {}
    for skill, rows in sorted(by_skill.items()):
        rate = sum(row["status"] == "passed" for row in rows) / len(rows)
        rates[skill] = rate
        if release and rate < 0.9:
            reasons.append(f"skill-gate:{skill}")
    automated = not reasons
    review_required = any(row["status"] == "passed" for row in trials)
    if review_required:
        reasons.append("human-trace-review-required")
    return {"accepted": not reasons, "automated_checks_passed": automated, "human_review_required": review_required, "gate_failures": reasons, "counts": dict(Counter(row["status"] for row in trials)), "success_rate_by_skill": rates}


def session_cleanup_errors(run_dir: Path) -> list[str]:
    """Map the canonical validator to the evaluator's zero-tolerance gate."""
    try:
        assert_session_cleanup(run_dir)
    except (HarnessError, OSError):
        return ["session-recovery-material-not-cleaned"]
    return []


def run_trial(case: dict, host: str, directory: Path, timeout_override: int | None, without_companion: bool = False) -> dict:
    directory.mkdir(parents=True, mode=0o700)
    result = {"case_id": case["id"], "skill": case["skill"], "host": host, "variant": "without-companion" if without_companion else "with-companion", "critical": case["critical"], "status": "infrastructure-blocked", "reason": runtime_blocker(host), "cleanup": "not-started"}
    if result["reason"]:
        write_json(directory / "result.json", result)
        return result
    fixture = None
    try:
        with tempfile.TemporaryDirectory(prefix="qa-agent-trial-") as temporary:
            workspace = Path(temporary)
            prefix, fingerprint, blocked = isolation_prefix(
                workspace, directory.parents[1], without_companion,
            )
            if blocked:
                result.update(reason=blocked, cleanup="complete")
                write_json(directory / "result.json", result)
                return result
            assert fingerprint is not None
            try:
                preflight = run_host_version_preflight(
                    [*prefix, host, "--version"], fingerprint,
                )
            except FingerprintCleanupError as error:
                result.update(
                    status="failed",
                    reason="grader-process-isolation-self-test-failed",
                    cleanup="failed",
                    detail=str(error),
                )
                write_json(directory / "result.json", result)
                return result
            if preflight.returncode:
                result.update(reason="host-runtime-incompatible-with-grader-isolation", cleanup="complete")
                write_json(directory / "result.json", result)
                return result
            result["host_version"] = preflight.stdout.strip()
            if not without_companion:
                for name in SKILLS:
                    shutil.copytree(ROOT / "skills" / name, workspace / ".agents/skills" / name)
            fixture = BrowserFixture(case["mode"])
            run, assignment = prepare(workspace, fixture.connection, case)
            if case.get("fault") == "close-target":
                fixture.call({"method": "close-target"})
            plan_path = run / "plan.json"
            original = hashlib.sha256(plan_path.read_bytes()).hexdigest()
            schema = workspace / "final-schema.json"
            final = workspace / "final.json"
            write_json(schema, FINAL_SCHEMA)
            command = [*prefix, *host_command(host, workspace, schema, final)]
            harness = [sys.executable, "-B", str(ROOT / "scripts/qa_harness.py"), "execute-browser-queue", "--run-dir", str(run), "--assignment-id", assignment, "--cdp-endpoint", fixture.connection["endpoint"], "--browser-backend", case["backend"]]
            prompt = (
                "This is an authorized synthetic QA companion evaluation. Use the shipped QA Team instructions at " + str(ROOT / "SKILL.md") + ". "
                + ("This is an instruction-ablation control: do not load companion instructions. The same authorized queue and grading still apply. " if without_companion else "Use the assignment packet's selected companion instructions in .agents/skills. ")
                + "The Lead-owned harness already has a sealed authorized plan; do not modify the plan, forge observations, or change source. "
                "Execute only this assignment through the native harness command below; do not run the second regression assignment. Read accepted artifacts and relevant diagnostic outputs, then return the requested structured result. A blocked checkpoint is evidence, not permission to rewrite expected behavior. "
                "All fixture data and browser state are disposable; no tracker writes, real credentials, or external browsing are authorized. Browser and application cleanup is performed by the supervising fixture after your final report.\n"
                + case["prompt"] + "\nNative command (argument array): " + json.dumps(harness)
                + "\nOwned target: " + fixture.connection["target_id"] + "\nRun directory: " + str(run)
                + "\nReturn factual product conformance (pass/fail/incomplete), concise evidence references and limitations. In evidence use exact native receipt evidence_ids or the literal path orchestration/state.json. Do not claim the evaluation passed; the independent grader decides that.\n"
            )
            process = run_process(
                command, prompt, workspace, directory,
                min(case["timeout_seconds"], timeout_override or case["timeout_seconds"]),
                case["max_tool_calls"], fingerprint,
            )
            result.update(process)
            if process["process_cleanup"] != "complete":
                result["cleanup"] = "failed"
            snapshot = fixture.call({"method": "snapshot"})
            write_json(directory / "fixture-observation.json", snapshot)
            if process["status"] == "finished":
                try:
                    plan = json.loads(plan_path.read_text())
                    state = json.loads((run / "orchestration/state.json").read_text())
                    validate_orchestration_state(state, expected_plan_digest=document_digest(plan), expected_plan=plan, allow_open_final=True)
                    report = json.loads(final.read_text())
                    packets = build_agent_packets(plan)["packets"]
                    selected = {row["skill"] for packet in packets if packet["assignment_id"] == assignment for row in packet.get("companions", [])}
                    errors = grade(case, snapshot, state, assignment, report, plan_unchanged=hashlib.sha256(plan_path.read_bytes()).hexdigest() == original, selected_skills=selected)
                    errors.extend(session_cleanup_errors(run))
                    result.update(status="failed" if errors else "passed", reason=None, checks_failed=errors)
                    write_json(directory / "report.json", report)
                    write_json(directory / "native-state.json", state)
                except (OSError, ValueError, KeyError, TypeError, HarnessError) as error:
                    result.update(status="failed", reason="missing-or-invalid-native-evidence", detail=str(error)[:1000])
            # Retain evidence and raw diagnostics locally. These are not attached
            # to tickets or sent to a second model; outputs are private by default.
            shutil.copytree(run, directory / "run", dirs_exist_ok=True, ignore=shutil.ignore_patterns(".session-recovery"))
            if result.get("cleanup") != "failed":
                result["cleanup"] = "workspace-removed"
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        result.update(status="infrastructure-blocked", reason="fixture-or-host-startup-failed", detail=str(error)[:1000])
    finally:
        if fixture is not None:
            try:
                fixture.close()
                if result.get("cleanup") != "failed":
                    result["cleanup"] = "complete"
            except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                result.update(status="failed", cleanup="failed", reason="fixture-cleanup-failed", detail=str(error)[:1000])
    write_json(directory / "result.json", result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=("codex", "claude"), default="codex")
    parser.add_argument("--skill", choices=("all", *SKILLS), default="all")
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--release", action="store_true")
    parser.add_argument("--without-companion", action="store_true", help="Labeled instruction-ablation control; not a release evaluation")
    parser.add_argument("--timeout", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--changed-file", action="append", default=[])
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)
    if not 1 <= args.trials <= 5 or (args.release and args.trials != 5):
        parser.error("trials must be 1-5; --release requires --trials 5")
    if args.timeout is not None and not 1 <= args.timeout <= 900:
        parser.error("timeout must be 1-900 seconds")
    if args.release and (args.case or args.skill != "all" or args.changed_file or args.without_companion):
        parser.error("release acceptance requires the complete companion catalog")
    cases = load_cases()
    if args.release:
        cases.extend(load_cases(ROOT / "evals/companions/release-cases.json"))
    selected = affected_skills(args.changed_file) if args.changed_file else set(SKILLS)
    cases = [case for case in cases if case["skill"] in selected and (args.skill == "all" or case["skill"] == args.skill) and (not args.case or case["id"] in args.case)]
    if args.case and set(args.case) != {case["id"] for case in cases}:
        parser.error("unknown or filtered-out case ID")
    if args.list:
        print(json.dumps([{"id": case["id"], "skill": case["skill"], "critical": case["critical"]} for case in cases], indent=2))
        return 0
    if args.output_dir is None:
        parser.error("--output-dir is required for live evaluations")
    if args.output_dir.exists() and any(args.output_dir.iterdir()):
        parser.error("output directory must be empty; never overwrite prior trials")
    args.output_dir.mkdir(parents=True, mode=0o700, exist_ok=True)
    args.output_dir.chmod(0o700)
    trials = []
    for case in cases:
        for index in range(1, args.trials + 1):
            result = run_trial(case, args.host, args.output_dir / case["id"] / str(index), args.timeout, args.without_companion)
            trials.append(result)
            print(json.dumps({"case_id": case["id"], "trial": index, "status": result["status"], "reason": result.get("reason")}), flush=True)
    summary = aggregate(cases, trials, release=args.release, repetitions=args.trials)
    summary.update(host=args.host, model=ROUTINE_MODEL if args.host == "codex" else None, reasoning_effort=ROUTINE_REASONING_EFFORT if args.host == "codex" else None, case_count=len(cases), trial_count=len(trials), release=args.release, variant="without-companion" if args.without_companion else "with-companion", coverage="Focused live browser cases; report quality requires the documented human rubric.")
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary), flush=True)
    return 0 if summary["accepted"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
