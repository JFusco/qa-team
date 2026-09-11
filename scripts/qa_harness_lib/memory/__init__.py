"""Deterministic, namespace-scoped QA learning-loop primitives.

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
from .delivery import project_memory_delivery, validate_packet_memory
from .feedback import (
    build_memory_feedback,
    memory_delivery_bindings,
    memory_delivery_receipts_digest,
    resolve_memory_learning,
    summarize_memory_learning,
    validate_memory_delivery_receipts,
    validate_memory_feedback,
)
from .lifecycle import (
    build_memory_plan_impact,
    initialize_run_learning,
    load_mapper_memory_recall,
    load_plan_mapper_memory_recall,
    load_run_learning_session,
    recall_mapper_memory,
    recall_plan_memory,
    validate_memory_plan_impact,
)
from .mapper_receipts import (
    MAPPER_MEMORY_STATUSES,
    build_mapper_memory_probe_result,
    project_mapper_memory_receipts,
    validate_mapper_memory_probe_results,
)
from .records import console_signature, validate_memory_record
from .retrieval import bind_memory, build_memory_query, build_plan_memory_query, retrieve_memory
from .security import (
    empty_selectors,
    normalize_limits,
    normalize_selectors,
    reject_forbidden_memory_data,
    validate_memory_namespace,
)
from .templates import build_memory_template


def build_peer_insights(*args, **kwargs):
    """Load the peer-wave reducer lazily to avoid planning import cycles."""

    from .peer import build_peer_insights as implementation

    return implementation(*args, **kwargs)


def validate_peer_insights(*args, **kwargs):
    """Load the peer-wave validator lazily to avoid planning import cycles."""

    from .peer import validate_peer_insights as implementation

    return implementation(*args, **kwargs)


def build_console_annotations(*args, **kwargs):
    """Load the console reducer lazily to avoid planning import cycles."""

    from .console import build_console_annotations as implementation

    return implementation(*args, **kwargs)


def validate_console_annotations(*args, **kwargs):
    """Load the console validator lazily to avoid planning import cycles."""

    from .console import validate_console_annotations as implementation

    return implementation(*args, **kwargs)


def finalize_run_learning(*args, **kwargs):
    """Load the post-finalization reducer lazily to avoid authority cycles."""

    from .run_finalization import finalize_run_learning as implementation

    return implementation(*args, **kwargs)


def project_final_report_learning(*args, **kwargs):
    """Load the pure final-report projection lazily to avoid authority cycles."""

    from .run_finalization import project_final_report_learning as implementation

    return implementation(*args, **kwargs)

__all__ = [
    *_constant_exports,
    "bind_memory", "build_console_annotations", "build_memory_plan_impact", "build_memory_query",
    "build_memory_feedback",
    "build_mapper_memory_probe_result",
    "build_peer_insights", "build_plan_memory_query", "build_memory_template",
    "console_signature", "empty_selectors",
    "finalize_run_learning", "initialize_run_learning", "load_mapper_memory_recall", "load_plan_mapper_memory_recall", "load_run_learning_session",
    "memory_delivery_bindings", "memory_delivery_receipts_digest",
    "MAPPER_MEMORY_STATUSES",
    "normalize_limits", "normalize_selectors",
    "project_final_report_learning", "project_memory_delivery", "recall_mapper_memory", "recall_plan_memory",
    "project_mapper_memory_receipts",
    "reject_forbidden_memory_data", "resolve_memory_learning",
    "retrieve_memory", "summarize_memory_learning", "validate_console_observations",
    "validate_console_annotations", "validate_memory_artifact",
    "validate_memory_candidate", "validate_memory_catalog", "validate_memory_plan_impact", "validate_peer_insights",
    "validate_memory_delivery_receipts", "validate_memory_feedback",
    "validate_memory_namespace", "validate_memory_record", "validate_packet_memory",
    "validate_mapper_memory_probe_results",
]
