"""Amortize CLI startup across canonical, local Lead bookkeeping commands.

Every transition is reduced again from current artifacts. No input, browser
operation, provider write, review decision, or execution permission is cached
or manufactured here. The ordinary one-batch reducer remains available.
"""
from __future__ import annotations

from copy import copy
from pathlib import Path
from typing import Any

from ..core import EXIT_OK, fail
from ..memory.effort import clock, record_command
from ..orchestration.run_next_contract import HARNESS_PATH
from .orchestration_commands import validated_run_dir

MAX_ADVANCE_COMMANDS = 32
LOCAL_COMMANDS = {
    "packet-generation-required": "agent-packets",
    "browser-bootstrap-preflight-required": "browser-bootstrap-preflight",
    "orchestration-init-required": "orchestration-init",
    "orchestration-schedule-required": "orchestration-schedule-ready",
    "handoff-validation-required": "validate",
    "ledger-merge-required": "merge",
    "feedback-seal-required": "learning-feedback",
    "manifest-generation-required": "manifest",
    "finalization-required": "finalize",
}


def _local_arguments(action: dict, run_dir: Path, parser: Any) -> Any | None:
    """Allow only native-emitted local commands, with all paths in this run."""
    command = LOCAL_COMMANDS.get(action["reason_code"])
    if (
        command is None
        or action["action_kind"] != "command"
        or action["required_actor"]["role"] != "lead"
        or action["required_input"] is not None
        or action["command"] != "python3"
        or action["argv"][:2] != [HARNESS_PATH, command]
    ):
        return None
    parsed = parser.parse_args(action["argv"][1:])
    paths = [*action["paths"].values()]
    paths.extend(row["path"] for row in action["authority_digests"])
    paths.extend(value for value in vars(parsed).values() if isinstance(value, Path))
    paths.extend(value for value in action["argv"][2:] if Path(value).is_absolute())
    for raw in paths:
        path = Path(raw)
        if not path.is_absolute() or not path.resolve().is_relative_to(run_dir):
            fail("automatic local command path escapes the current run", str(path))
    return parsed


def advance_run(args: Any, emit: Any) -> int:
    from .commands import dispatch
    from .parser import build_parser

    if args.assignment_id is not None:
        fail("run-next --advance is Lead-only and cannot scope an assignment", "assignment_id")
    run_dir, _ = validated_run_dir(args.run_dir)
    parser = build_parser()
    seen: set[str] = set()

    def invoke(command_args: Any, output: Any) -> int:
        start = clock()
        succeeded = False
        try:
            result = dispatch(command_args, output)
            succeeded = result in {0, 10, 11, 12}
            return result
        finally:
            # Count each logical command once, including commands whose CLI
            # uses --plan instead of --run-dir. Never time the enclosing loop
            # as another overlapping command span.
            telemetry_args = copy(command_args)
            telemetry_args.run_dir = run_dir
            record_command(telemetry_args, start, succeeded)

    for index in range(MAX_ADVANCE_COMMANDS + 1):
        output: list[dict] = []
        result = invoke(args, output.append)
        if result != EXIT_OK:
            return result
        batch = output[0]
        selected = None
        if batch["disposition"] == "actions" and index < MAX_ADVANCE_COMMANDS:
            for action in batch["actions"]:
                if action["action_id"] not in seen:
                    parsed = _local_arguments(action, run_dir, parser)
                    if parsed is not None:
                        selected = (action, parsed)
                        break
        if selected is None:
            emit(batch)
            return EXIT_OK
        action, command_args = selected
        seen.add(action["action_id"])
        command_output: list[dict] = []
        result = invoke(command_args, command_output.append)
        if result != EXIT_OK:
            for row in command_output:
                emit(row)
            return result
    raise AssertionError("bounded advancement must return its final batch")
