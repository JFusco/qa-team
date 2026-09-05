"""Public constants for browser-QA memory v1."""

MEMORY_SCHEMA_VERSION = "browser-qa-memory/v1"
OBSERVATION_SCHEMA_VERSION = "browser-qa-observation/v1"

ARTIFACT_KINDS = {
    "memory-catalog",
    "memory-query",
    "memory-results",
    "memory-selection",
    "memory-candidates",
    "memory-promotion",
    "console-observations",
}
MEMORY_KINDS = {
    "workflow",
    "finding-history",
    "flaky-path",
    "regression-edge",
    "known-console-noise",
}
MEMORY_RECORD_STATUSES = {"active", "candidate", "quarantined", "superseded"}
MEMORY_RESULT_STATUSES = {"matched", "no-memory"}
MEMORY_AUDIENCES = {"specialist", "lead-only"}
MEMORY_PROMOTION_STATUSES = {"promoted", "held", "noop"}
PROMOTION_POLICIES = {"auto", "explicit"}
ENVIRONMENT_CLASSES = {"local", "development", "test", "staging", "production"}

SPECIALIST_MEMORY_SCORE_THRESHOLD = 7500
LEAD_MEMORY_SCORE_THRESHOLD = 5500
DEFAULT_MEMORY_LIMIT = 40
DEFAULT_MEMORY_PER_KIND_LIMIT = 10
DEFAULT_MEMORY_MAX_BYTES = 65_536
MIN_MEMORY_MAX_BYTES = 2_048
MAX_MEMORY_PER_KIND_LIMIT = 10
MAX_MEMORY_LIMIT = 40
MAX_MEMORY_BYTES = 65_536
MAX_NAMESPACE_LABEL_BYTES = 160
MAX_EXCERPT_LENGTH = 240
MAX_FLAKY_RUNS = 20

DEFAULT_RETENTION_DAYS = {
    "workflow": 180,
    "finding-history": 365,
    "flaky-path": 90,
    "regression-edge": 180,
    "known-console-noise": 30,
}

SELECTOR_FIELDS = (
    "memory_kinds",
    "case_ids",
    "scope_ids",
    "module_ids",
    "workflow_ids",
    "finding_keys",
    "route_patterns",
    "browser_profiles",
    "personas",
    "state_ids",
    "action_ids",
    "checkpoint_ids",
    "terms",
)

CONFIDENCE_SCORE = {"confirmed": 800, "high": 600, "medium": 300, "low": 0}
SELECTOR_SCORE = {
    "finding_keys": 7500,
    "case_ids": 7000,
    "workflow_ids": 6000,
    "module_ids": 3000,
    "route_patterns": 2500,
    "scope_ids": 5000,
    "browser_profiles": 400,
    "personas": 300,
    "state_ids": 5000,
    "action_ids": 7000,
    "checkpoint_ids": 7500,
    "memory_kinds": 100,
}

__all__ = [name for name in globals() if name.isupper()]
