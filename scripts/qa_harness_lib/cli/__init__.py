"""Stable command-line entry points."""

import json
import sys
from typing import Any

from . import authority as _authority
from . import parser as _parser
from .authority import *
from .commands import dispatch
from .parser import add_common_input, build_parser
from .validation import validate_generated_envelope
from ..core import EXIT_INTERNAL, HarnessError

__all__ = [
    *_parser.__all__,
    *_authority.__all__,
    "main",
    "print_json",
    "validate_generated_envelope",
]


def print_json(value: Any, *, stream: Any = sys.stdout) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True), file=stream)


def main(argv: list[str] | None = None) -> int:
    from ..memory.effort import clock, record_command
    args = None
    succeeded = False
    start = clock()
    try:
        args = build_parser().parse_args(argv)
        from ..archive import require_current_execution
        if args.command != "validate" or args.receipt_out is not None:
            require_current_execution()
        if args.command == "run-next" and args.advance:
            from .advance import advance_run
            result = advance_run(args, print_json)
        else:
            result = dispatch(args, print_json)
        succeeded = result in {0, 10, 11, 12}
        return result
    except HarnessError as exc:
        print_json(exc.diagnostic(), stream=sys.stderr)
        return exc.exit_code
    except OSError as exc:
        error = HarnessError(EXIT_INTERNAL, "IO_ERROR", str(exc))
        print_json(error.diagnostic(), stream=sys.stderr)
        return error.exit_code
    except Exception as exc:  # pragma: no cover - defensive CLI boundary
        error = HarnessError(EXIT_INTERNAL, "INTERNAL_ERROR", f"{type(exc).__name__}: {exc}")
        print_json(error.diagnostic(), stream=sys.stderr)
        return error.exit_code

    finally:
        from ..archive import HISTORICAL_SCHEMA_VERSION
        if HISTORICAL_SCHEMA_VERSION is None and args is not None and not (args.command == "run-next" and args.advance):
            record_command(args, start, succeeded)
