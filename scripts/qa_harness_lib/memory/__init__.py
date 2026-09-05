"""Opt-in, namespace-scoped durable QA memory.

The JSON catalog is authoritative.  Retrieval is advisory and never satisfies
current-run evidence.  All mutations use content-bound compare-and-swap.
"""

from .artifacts import (
    validate_console_observations,
    validate_memory_artifact,
    validate_memory_candidate,
    validate_memory_catalog,
)
from .constants import *
from .constants import __all__ as _constant_exports
from .records import console_signature, validate_memory_record
from .retrieval import bind_memory, build_memory_query, retrieve_memory
from .security import (
    empty_selectors,
    normalize_limits,
    normalize_selectors,
    reject_forbidden_memory_data,
    validate_memory_namespace,
)
from .templates import build_memory_template

__all__ = [
    *_constant_exports,
    "bind_memory", "build_memory_query", "build_memory_template",
    "console_signature", "empty_selectors",
    "normalize_limits", "normalize_selectors",
    "reject_forbidden_memory_data", "retrieve_memory", "validate_console_observations",
    "validate_memory_artifact", "validate_memory_candidate", "validate_memory_catalog",
    "validate_memory_namespace", "validate_memory_record",
]
