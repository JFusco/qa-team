"""Public constants for the browser-QA learning-loop v3 contract."""

MEMORY_SCHEMA_VERSION = "browser-qa-memory/v3"
# Console observations now participate in the same clean-break learning contract.
OBSERVATION_SCHEMA_VERSION = MEMORY_SCHEMA_VERSION

ARTIFACT_KINDS = {
    "memory-catalog",
    "memory-query",
    "memory-results",
    "memory-selection",
    "memory-candidates",
    "memory-promotion",
    "console-observations",
}
LEARNING_ARTIFACT_KINDS = {
    "learning-session",
    "memory-plan-impact",
    "memory-feedback",
    "peer-insights",
    "console-annotations",
    "memory-review-queue",
    "memory-review-approval",
    "memory-review-receipt",
    "learning-report",
}
MEMORY_KINDS = {
    "workflow",
    "finding-history",
    "flaky-path",
    "regression-edge",
    "known-console-noise",
}
# Console rules always require an exact Lead decision. Workflow review is
# determined by the structured promotion basis: only an exact source binding
# to the sealed intake can bypass review; observed or unverified workflows hold.
REVIEW_REQUIRED_MEMORY_KINDS = frozenset({"known-console-noise"})
MEMORY_RECORD_STATUSES = {"active", "candidate", "quarantined", "superseded"}
MEMORY_RESULT_STATUSES = {
    "matched",
    "matched-with-omissions",
    "empty-catalog",
    "incompatible",
    "expired",
    "weak-relevance",
}
MEMORY_SELECTION_STATUSES = {"matched", "no-memory"}
MEMORY_AUDIENCES = {"specialist", "lead-only"}
MEMORY_PROMOTION_STATUSES = {
    "activated",
    "updated-active",
    "aggregated-pending",
    "quarantined",
    "held",
    "noop",
}
PROMOTION_POLICIES = {"guarded-hybrid"}
ENVIRONMENT_CLASSES = {"local", "development", "test", "staging", "production"}
LEARNING_MODES = {"off", "read-only", "read-write"}
LEARNING_STATUSES = {"disabled", "complete", "partial", "blocked"}
# Retain legacy receipt values while distinguishing delivery from exercise.
MEMORY_USE_OUTCOMES = {"applied", "consulted-no-change", "not-exercised", "delivered", "exercised"}
MEMORY_VALIDATION_OUTCOMES = {"confirmed", "contradicted", "not-evaluated"}
MEMORY_IMPACT_OUTCOMES = {
    "added-case",
    "raised-risk",
    "prioritized-order",
    "focused-retest",
    "annotation-only",
    "none",
}

DEFAULT_MEMORY_LIMIT = 40
DEFAULT_MEMORY_PER_KIND_LIMIT = 10
DEFAULT_MEMORY_MAX_BYTES = 65_536
DEFAULT_MAPPER_FALLBACK_LIMIT = 5
SPECIALIST_PACKET_MAX_BYTES = 24_576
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

EXACT_SELECTOR_FIELDS = frozenset({
    "finding_keys",
    "case_ids",
    "checkpoint_ids",
    "action_ids",
    "workflow_ids",
    "scope_ids",
    "state_ids",
})
CONTEXT_SELECTOR_FIELDS = frozenset({"module_ids", "route_patterns", "terms"})
MAPPER_FALLBACK_FIELDS = frozenset({"browser_profiles", "personas"})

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
