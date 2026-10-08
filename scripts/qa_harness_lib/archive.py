"""Explicit process-scoped historical validation; never an execution adapter.

Readers start a fresh interpreter with QA_HARNESS_READ_SCHEMA=browser-qa/v16.
The dialect is frozen at import time, so nested validators and pure report
reconstruction retain the original schema and seals. Normal execution never
selects a dialect from untrusted artifact content.
"""
from __future__ import annotations

import os

CURRENT_SCHEMA_VERSION = "browser-qa/v17"
HISTORICAL_SCHEMA_VERSION = os.environ.get("QA_HARNESS_READ_SCHEMA")
if HISTORICAL_SCHEMA_VERSION not in {None, "browser-qa/v16"}:
    raise ValueError("unsupported historical QA schema")
# The admitted archival dialect is the exact release consumed before v17.
# Schema and runtime version are one read-only binding, never artifact-selected.
HISTORICAL_SKILL_VERSION = "6.0.1" if HISTORICAL_SCHEMA_VERSION else None


def require_current_execution() -> None:
    if HISTORICAL_SCHEMA_VERSION is not None:
        from .core import fail
        fail("historical QA evidence is read-only; prepare a fresh current-schema run", "archive:$")
