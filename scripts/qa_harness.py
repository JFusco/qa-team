#!/usr/bin/env python3
"""Thin public entry point for the modular browser-QA harness."""

if __package__:
    from .qa_harness_lib import *  # noqa: F401,F403 - public v7 Python API
else:
    from qa_harness_lib import *  # noqa: F401,F403 - direct script execution


if __name__ == "__main__":
    raise SystemExit(main())
