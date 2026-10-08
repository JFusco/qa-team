"""Stable schema, status, routing, and safety constants."""
from __future__ import annotations

import json
import re
from pathlib import Path

__all__ = [
    "SCHEMA_VERSION",
    "SKILL_VERSION",
    "CAPTURE_SCHEMA_VERSION",
    "PLAYWRIGHT_VERSION",
    "CHROMIUM_VERSION",
    "PR_TEMPLATE_VERSION",
    "EXIT_OK",
    "EXIT_USAGE",
    "EXIT_VALIDATION",
    "EXIT_MERGE_CONFLICT",
    "EXIT_GATE",
    "EXIT_TICKET_CONFLICT",
    "EXIT_INTERNAL",
    "FINAL_PASS",
    "FINAL_PASS_WITH_ISSUES",
    "FINAL_FAIL",
    "FINAL_INCOMPLETE",
    "ROLES",
    "QA_AGENT_ROSTER",
    "ROLE_VALUES",
    "SPECIALIST_ROLE_VALUES",
    "STATUS_VALUES",
    "FINAL_COVERAGE_VALUES",
    "CHECKPOINT_STATUS_VALUES",
    "RISK_VALUES",
    "CONFIDENCE_VALUES",
    "REPRODUCTION_VALUES",
    "EVIDENCE_VALUES",
    "REQUIRED_EVIDENCE_VALUES",
    "MODEL_REASONING_EFFORTS",
    "ROUTINE_MODEL",
    "ROUTINE_REASONING_EFFORT",
    "ESCALATION_MODEL",
    "ESCALATION_REASONING_EFFORT",
    "PUBLISH_BOUNDARY_VALUES",
    "STANDARD_VARIANT_KEYS",
    "TICKET_MODES",
    "DISCOVERY_STATUS_VALUES",
    "EXPECTATION_SOURCE_VALUES",
    "TRIAGE_VALUES",
    "TICKET_RESULT_VALUES",
    "RESULTS_BY_OPERATION",
    "SEVERITY_RANK",
    "CONFIDENCE_RANK",
    "REPRODUCTION_RANK",
    "SENSITIVITY_RANK",
    "CLEANUP_ARTIFACT_KINDS",
    "CLEANUP_OWNERSHIP_VALUES",
    "CLEANUP_DISPOSITION_VALUES",
    "REMEDIATION_MODES",
    "SOURCE_PROVIDERS",
    "COMMIT_POLICY_SOURCES",
    "FIX_STATUS_VALUES",
    "RETEST_STATUS_VALUES",
    "PR_STATUS_VALUES",
    "DECISION_BLOCKERS",
    "STABLE_ID_RE",
    "RFC3339_RE",
    "GITHUB_OWNER_RE",
    "GITHUB_REPO_RE",
    "AZURE_ORGANIZATION_RE",
    "AZURE_NAME_RE",
    "GIT_SHA_RE",
    "CAPTURE_FILENAME_RE",
    "UNSAFE_SHELL_INTERPOLATION_RE",
    "SECRET_PATTERNS"
]

from .archive import CURRENT_SCHEMA_VERSION, HISTORICAL_SCHEMA_VERSION
from .archive import HISTORICAL_SKILL_VERSION

SCHEMA_VERSION = HISTORICAL_SCHEMA_VERSION or CURRENT_SCHEMA_VERSION


def _load_skill_version() -> str:
    """Read the installable skill version from its single package authority."""

    package_path = Path(__file__).resolve().parents[2] / "package.json"
    try:
        package = json.loads(package_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:  # pragma: no cover - broken install
        raise RuntimeError(f"cannot read qa-team package metadata: {package_path}") from exc
    version = package.get("version")
    if package.get("name") != "qa-team" or not isinstance(version, str):
        raise RuntimeError(f"invalid qa-team package metadata: {package_path}")
    if not re.fullmatch(
        r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?",
        version,
    ):
        raise RuntimeError(f"invalid qa-team package version: {version!r}")
    return version


SKILL_VERSION = HISTORICAL_SKILL_VERSION or _load_skill_version()


CAPTURE_SCHEMA_VERSION = "browser-qa-capture/v2" if HISTORICAL_SCHEMA_VERSION else "browser-qa-capture/v3"


PLAYWRIGHT_VERSION = "1.62.1"


CHROMIUM_VERSION = "151.0.7922.34"


PR_TEMPLATE_VERSION = "qa-fix-pr/v1"


EXIT_OK = 0


EXIT_USAGE = 2


EXIT_VALIDATION = 3


EXIT_MERGE_CONFLICT = 4


EXIT_GATE = 5


EXIT_TICKET_CONFLICT = 6


EXIT_INTERNAL = 70


FINAL_PASS = 0


FINAL_PASS_WITH_ISSUES = 10


FINAL_FAIL = 20


FINAL_INCOMPLETE = 30


ROLES = {
    "lead": [
        "Own the run contract, matrix, triage, duplicate decisions, ticket queue, and verdict.",
        "Do not edit product code unless the user separately requests a fix.",
    ],
    "functional": [
        "Exercise success, alternate, negative, permission, transition, persistence, and boundary states in the browser.",
        "Return candidates and evidence; do not publish tickets.",
    ],
    "regression": [
        "Independently cover critical baselines, adjacent risk, shared components, and previously affected paths.",
        "Return candidates and evidence; do not publish tickets.",
    ],
    "ux-accessibility": [
        "Review usability, responsive behavior, keyboard and focus behavior, semantics, content, and interaction consistency.",
        "Return candidates and evidence; do not publish tickets.",
    ],
    "cms-authoring": [
        "Confirm the packet's exact CMS adapter, version, release marker, surface, and tenant coordinates before mutation.",
        "Follow only the generated phase machine for allowlisted content; browser evidence remains authoritative.",
        "Treat publication_grant as already authorized without a user prompt, but activate it only when the case phase machine requires publishing.",
        "When publish_wait_policy is present, retain ownership while jobs are submitted or pending and continue only after terminal success.",
        "Use optional connector reads only from the packet allowlist; never invoke connector writes or broad publication operations.",
        "Return candidates and evidence; do not publish tickets.",
    ],
}


QA_AGENT_ROSTER = {
    "lead": {
        "title": "QA Lead",
        "task_label": "qa_lead",
    },
    "mapper": {
        "title": "Workflow Mapper",
        "task_label": "workflow_mapper",
    },
    "functional": {
        "title": "Functional QA Specialist",
        "task_label": "functional_qa_specialist",
    },
    "regression": {
        "title": "Regression QA Specialist",
        "task_label": "regression_qa_specialist",
    },
    "ux-accessibility": {
        "title": "UX & Accessibility Specialist",
        "task_label": "ux_accessibility_specialist",
    },
    "cms-authoring": {
        "title": "CMS Authoring Specialist",
        "task_label": "cms_authoring_specialist",
    },
}


ROLE_VALUES = set(ROLES)


SPECIALIST_ROLE_VALUES = ROLE_VALUES - {"lead"}


STATUS_VALUES = {"pass", "fail", "blocked", "needs-product-decision"}


FINAL_COVERAGE_VALUES = STATUS_VALUES | {"not-run"}


CHECKPOINT_STATUS_VALUES = FINAL_COVERAGE_VALUES


RISK_VALUES = {"critical", "high", "medium", "low"}


CONFIDENCE_VALUES = {"confirmed", "high", "medium", "low"}


REPRODUCTION_VALUES = {"deterministic", "repeatable", "intermittent", "unconfirmed"}


EVIDENCE_VALUES = {"ui", "screenshot", "video", "console", "network", "accessibility", "text"}


REQUIRED_EVIDENCE_VALUES = {"ui", "console", "network", "accessibility"}


MODEL_REASONING_EFFORTS = {
    "gpt-6-luna": {"high"},
    "gpt-6-sol": {"medium"},
}


ROUTINE_MODEL = "gpt-6-luna"


ROUTINE_REASONING_EFFORT = "high"


ESCALATION_MODEL = "gpt-6-sol"


ESCALATION_REASONING_EFFORT = "medium"


PUBLISH_BOUNDARY_VALUES = {"draft-only", "authorized-publish"}


STANDARD_VARIANT_KEYS = {
    "browser_profile",
    "persona",
    "theme",
    "locale",
    "feature_flags",
    "test_data",
}


TICKET_MODES = {"auto", "draft", "off"}


DISCOVERY_STATUS_VALUES = {"performed", "not-required", "intake-blocked"}


EXPECTATION_SOURCE_VALUES = {"user-instruction", "requirement", "browser-observation", "unknown"}


TRIAGE_VALUES = {
    "validated",
    "needs-product-decision",
    "duplicate",
    "not-a-defect",
    "sensitive-hold",
    "insufficient-evidence",
}


TICKET_RESULT_VALUES = {"created", "reused", "drafted", "held", "suppressed", "failed", "partial"}


RESULTS_BY_OPERATION = {
    "create": {"created", "failed", "partial"},
    "reuse": {"reused", "failed", "partial"},
    "draft": {"drafted"},
    "hold": {"held"},
    "suppress": {"suppressed"},
}


SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}


CONFIDENCE_RANK = {"confirmed": 0, "high": 1, "medium": 2, "low": 3}


REPRODUCTION_RANK = {"deterministic": 0, "repeatable": 1, "intermittent": 2, "unconfirmed": 3}


SENSITIVITY_RANK = {"none": 0, "privacy": 1, "security": 2, "credential": 3, "data-loss": 4}


CLEANUP_ARTIFACT_KINDS = {
    "application-draft",
    "test-record",
    "upload",
    "cart",
    "generated-document",
    "other",
}


CLEANUP_OWNERSHIP_VALUES = {"current-run", "pre-existing", "shared", "ambiguous"}


CLEANUP_DISPOSITION_VALUES = {"discarded", "deleted", "retained", "not-touched", "blocked"}


REMEDIATION_MODES = {"off", "auto"}


SOURCE_PROVIDERS = {"github", "azure-repos"}


COMMIT_POLICY_SOURCES = {"commitlint", "repository-guidance", "conventional-commits"}


FIX_STATUS_VALUES = {"fixed", "held", "failed"}


RETEST_STATUS_VALUES = {"pass", "fail", "blocked"}


PR_STATUS_VALUES = {"created", "updated", "failed", "partial"}


DECISION_BLOCKERS = {
    "ambiguous-expected-behavior",
    "sensitive-finding",
    "architectural-risk",
    "destructive-change",
    "source-repository-unresolved",
    "commit-policy-blocked",
    "pr-template-ambiguous",
    "verification-target-unavailable",
    "fix-attempts-exhausted",
    "capture-failed",
}


STABLE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._:-]{0,127}$")


RFC3339_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")


GITHUB_OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


GITHUB_REPO_RE = re.compile(r"^(?!\.{1,2}$)[A-Za-z0-9._-]{1,100}$")


AZURE_ORGANIZATION_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}[A-Za-z0-9])?$")


AZURE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._()'-]{0,127}$")


GIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")


CAPTURE_FILENAME_RE = re.compile(r"^\d{2}-[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.png$")


UNSAFE_SHELL_INTERPOLATION_RE = re.compile(r"[\x00-\x1f\x7f`$\"\\]")


SECRET_PATTERNS = (
    re.compile(r"\bAuthorization\s*:\s*\S+", re.IGNORECASE),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{12,}", re.IGNORECASE),
    re.compile(r"\b(?:cookie|set-cookie)\s*:\s*\S+", re.IGNORECASE),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\b(?:x-api-key|api-key)\s*:\s*[A-Za-z0-9._~+/=-]{8,}", re.IGNORECASE),
)
