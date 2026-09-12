"""Ticket target and remediation-boundary validation."""
from __future__ import annotations

import re
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import unquote, urlsplit

from .jira import JIRA_TARGET_FIELDS, validate_jira_target

from ..core import (
    AZURE_NAME_RE,
    AZURE_ORGANIZATION_RE,
    COMMIT_POLICY_SOURCES,
    GITHUB_OWNER_RE,
    GITHUB_REPO_RE,
    GIT_SHA_RE,
    PR_TEMPLATE_VERSION,
    REMEDIATION_MODES,
    SOURCE_PROVIDERS,
    canonical_text,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_int,
    expect_keys,
    expect_object,
    expect_shell_safe_argument,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
)

__all__ = [
    "build_action_context",
    "ticket_url_matches_target",
    "validate_action_context",
    "validate_remediation_contract",
    "validate_source_repository",
    "validate_ticket_target",
]

def validate_ticket_target(value: Any, path: str) -> dict[str, Any]:
    target = expect_object(value, path)
    expect_keys(
        target,
        path,
        required={"target_id", "provider"},
        optional=JIRA_TARGET_FIELDS | {
            "owner",
            "repo",
            "organization",
            "project",
            "work_item_type",
            "visibility",
            "private_route_authorized",
            "private_route_authorization_source",
        },
    )
    expect_stable_id(target["target_id"], f"{path}.target_id")
    provider = expect_enum(target["provider"], f"{path}.provider", {"github", "azure", "jira"})
    if provider == "github":
        for field in ("owner", "repo"):
            if field not in target:
                fail(f"{field} is required for GitHub", path)
            expect_shell_safe_argument(target[field], f"{path}.{field}")
        if not GITHUB_OWNER_RE.fullmatch(target["owner"]):
            fail("invalid GitHub owner", f"{path}.owner")
        if not GITHUB_REPO_RE.fullmatch(target["repo"]):
            fail("invalid GitHub repository name", f"{path}.repo")
        forbidden = {"organization", "project", "work_item_type"} & set(target)
    elif provider == "jira":
        validate_jira_target(target, path)
        forbidden = {"owner", "repo", "organization", "project", "work_item_type"} & set(target)
    else:
        for field in ("organization", "project", "work_item_type"):
            if field not in target:
                fail(f"{field} is required for Azure", path)
            field_value = expect_shell_safe_argument(target[field], f"{path}.{field}")
            if field_value != canonical_text(field_value):
                fail("Azure target values must use canonical whitespace", f"{path}.{field}")
        if not AZURE_ORGANIZATION_RE.fullmatch(target["organization"]):
            fail("invalid Azure organization", f"{path}.organization")
        for field in ("project", "work_item_type"):
            if not AZURE_NAME_RE.fullmatch(target[field]):
                fail("invalid Azure target name", f"{path}.{field}")
        forbidden = {"owner", "repo"} & set(target)
    if provider != "jira":
        forbidden |= JIRA_TARGET_FIELDS & set(target)
    if forbidden:
        fail("provider-incompatible target field(s)", path, details=sorted(forbidden))
    if "visibility" in target:
        expect_enum(target["visibility"], f"{path}.visibility", {"public", "private", "unknown"})
    if "private_route_authorized" in target:
        expect_bool(target["private_route_authorized"], f"{path}.private_route_authorized")
    if "private_route_authorization_source" in target:
        expect_string(target["private_route_authorization_source"], f"{path}.private_route_authorization_source")
    if target.get("private_route_authorized") is True and not target.get("private_route_authorization_source"):
        fail("private_route_authorized requires private_route_authorization_source", path)
    if target.get("private_route_authorization_source") and target.get("private_route_authorized") is not True:
        fail("private_route_authorization_source requires private_route_authorized: true", path)
    return target


def ticket_url_matches_target(url: str, external_id: str, target: dict[str, Any]) -> bool:
    """Return whether a canonical ticket URL names the exact planned destination and ID."""

    parsed = urlsplit(url)
    try:
        explicit_port = parsed.port
    except ValueError:
        return False
    if (
        parsed.scheme != "https"
        or parsed.username
        or parsed.password
        or explicit_port is not None
        or parsed.query
        or parsed.fragment
        or not parsed.path.startswith("/")
    ):
        return False
    raw_parts = parsed.path[1:].split("/")
    if not raw_parts or any(not part for part in raw_parts):
        return False
    parts = [unquote(part) for part in raw_parts]
    if any(part in {".", ".."} or "/" in part or "\\" in part for part in parts):
        return False
    expected_id = str(external_id)
    if target["provider"] == "jira":
        return (
            (parsed.hostname or "") == urlsplit(target["site_url"]).hostname
            and re.fullmatch(re.escape(target["project_key"]) + r"-[1-9][0-9]*", expected_id, flags=re.ASCII) is not None
            and parts == ["browse", expected_id]
        )
    if re.fullmatch(r"[0-9]+", expected_id, flags=re.ASCII) is None:
        return False
    host = (parsed.hostname or "").casefold()
    if target["provider"] == "github":
        return (
            host == "github.com"
            and len(parts) == 4
            and parts[0].casefold() == target["owner"].casefold()
            and parts[1].casefold() == target["repo"].casefold()
            and parts[2].casefold() == "issues"
            and parts[3] == expected_id
        )
    organization = target["organization"].casefold()
    project = target["project"].casefold()
    if host == "dev.azure.com":
        return (
            len(parts) == 5
            and parts[0].casefold() == organization
            and parts[1].casefold() == project
            and parts[2].casefold() == "_workitems"
            and parts[3].casefold() == "edit"
            and parts[4] == expected_id
        )
    return (
        host == f"{organization}.visualstudio.com"
        and len(parts) == 4
        and parts[0].casefold() == project
        and parts[1].casefold() == "_workitems"
        and parts[2].casefold() == "edit"
        and parts[3] == expected_id
    )


def validate_source_repository(value: Any, path: str) -> dict[str, Any]:
    repository = expect_object(value, path)
    expect_keys(
        repository,
        path,
        required={"provider", "path", "base_branch", "base_sha"},
        optional={"owner", "repo", "organization", "project"},
    )
    provider = expect_enum(repository["provider"], f"{path}.provider", SOURCE_PROVIDERS)
    repository_path = expect_string(repository["path"], f"{path}.path")
    if not Path(repository_path).is_absolute() or repository_path == "/":
        fail("source repository path must be an absolute non-root path", f"{path}.path")
    base_branch = expect_shell_safe_argument(repository["base_branch"], f"{path}.base_branch")
    if not base_branch or base_branch.startswith("-"):
        fail("base branch must be a safe branch name", f"{path}.base_branch")
    base_sha = expect_string(repository["base_sha"], f"{path}.base_sha")
    if not GIT_SHA_RE.fullmatch(base_sha):
        fail("base_sha must be a full lowercase Git commit SHA", f"{path}.base_sha")
    if provider == "github":
        for field in ("owner", "repo"):
            if field not in repository:
                fail(f"{field} is required for GitHub source repositories", path)
            expect_shell_safe_argument(repository[field], f"{path}.{field}")
        if not GITHUB_OWNER_RE.fullmatch(repository["owner"]):
            fail("invalid GitHub owner", f"{path}.owner")
        if not GITHUB_REPO_RE.fullmatch(repository["repo"]):
            fail("invalid GitHub repository name", f"{path}.repo")
        forbidden = {"organization", "project"} & set(repository)
    else:
        for field in ("organization", "project", "repo"):
            if field not in repository:
                fail(f"{field} is required for Azure Repos", path)
            field_value = expect_shell_safe_argument(repository[field], f"{path}.{field}")
            if field_value != canonical_text(field_value):
                fail("Azure source values must use canonical whitespace", f"{path}.{field}")
        if not AZURE_ORGANIZATION_RE.fullmatch(repository["organization"]):
            fail("invalid Azure organization", f"{path}.organization")
        for field in ("project", "repo"):
            if not AZURE_NAME_RE.fullmatch(repository[field]):
                fail("invalid Azure source name", f"{path}.{field}")
        forbidden = {"owner"} & set(repository)
    if forbidden:
        fail("provider-incompatible source repository field(s)", path, details=sorted(forbidden))
    return repository


def validate_action_context(
    value: Any,
    actions: list[str],
    ticket_readiness: str,
    path: str,
) -> dict[str, Any] | None:
    """Validate the exact user-visible authority attached to one board row."""

    if value is None:
        if actions:
            fail("actionable review rows require visible authority context", path)
        return None
    if not actions:
        fail("non-actionable review rows must not expose action authority", path)
    context = expect_object(value, path)
    expect_keys(
        context,
        path,
        required={
            "ticket_target",
            "requested_labels",
            "requested_tags",
            "existing_ticket",
            "fix_source_repository",
        },
    )
    target = context["ticket_target"]
    if target is not None:
        target = validate_ticket_target(target, f"{path}.ticket_target")
    elif "FILE" in actions:
        fail("FILE requires an exact ticket destination", f"{path}.ticket_target")
    expect_string_list(context["requested_labels"], f"{path}.requested_labels")
    expect_string_list(context["requested_tags"], f"{path}.requested_tags")
    existing = context["existing_ticket"]
    if existing is not None:
        existing = expect_object(existing, f"{path}.existing_ticket")
        expect_keys(existing, f"{path}.existing_ticket", required={"external_id", "url"})
        external_id = expect_string(existing["external_id"], f"{path}.existing_ticket.external_id")
        url = expect_string(existing["url"], f"{path}.existing_ticket.url")
        if target is None or not ticket_url_matches_target(url, external_id, target):
            fail("existing ticket does not match the visible destination", f"{path}.existing_ticket")
    if (ticket_readiness == "existing-ticket") != (existing is not None):
        fail("existing-ticket readiness requires its exact ID and URL", f"{path}.existing_ticket")
    source = context["fix_source_repository"]
    if source is not None:
        validate_source_repository(source, f"{path}.fix_source_repository")
    if ("FIX" in actions) != (source is not None):
        fail("FIX availability requires its exact source repository authority", f"{path}.fix_source_repository")
    return context


def build_action_context(
    ticket_target: dict[str, Any] | None,
    requested_labels: list[str],
    requested_tags: list[str],
    dedupe: dict[str, Any],
    fix_source_repository: dict[str, Any] | None,
    actions: list[str],
    ticket_readiness: str,
) -> dict[str, Any] | None:
    """Project sealed ticket and FIX authority into one concise review context."""

    if not actions:
        return None
    matched_id = dedupe.get("matched_external_id")
    matched_url = dedupe.get("matched_url")
    context = {
        "ticket_target": ticket_target,
        "requested_labels": requested_labels,
        "requested_tags": requested_tags,
        "existing_ticket": (
            {"external_id": matched_id, "url": matched_url}
            if matched_id and matched_url
            else None
        ),
        "fix_source_repository": fix_source_repository,
    }
    return validate_action_context(context, actions, ticket_readiness, "action-context:$")


def validate_remediation_contract(value: Any, ticketing: dict[str, Any], path: str) -> dict[str, Any]:
    remediation = expect_object(value, path)
    expect_keys(
        remediation,
        path,
        required={
            "mode",
            "delivery",
            "eligibility",
            "max_fix_attempts",
            "ticket_lifecycle",
            "branch_prefix",
        },
        optional={
            "authorization_source",
            "source_repository",
            "commit_policy",
            "pull_request",
            "verification",
        },
    )
    mode = expect_enum(remediation["mode"], f"{path}.mode", REMEDIATION_MODES)
    expect_enum(remediation["delivery"], f"{path}.delivery", {"pr-per-root-cause"})
    expect_enum(remediation["eligibility"], f"{path}.eligibility", {"safe-eligible"})
    attempts = expect_int(remediation["max_fix_attempts"], f"{path}.max_fix_attempts", minimum=1)
    if attempts > 2:
        fail("max_fix_attempts cannot exceed one initial fix plus one retry", f"{path}.max_fix_attempts")
    expect_enum(
        remediation["ticket_lifecycle"],
        f"{path}.ticket_lifecycle",
        {"link-and-leave-open"},
    )
    branch_prefix = expect_string(remediation["branch_prefix"], f"{path}.branch_prefix")
    if branch_prefix != "codex/qa-fix-":
        fail("branch_prefix must be codex/qa-fix-", f"{path}.branch_prefix")
    if mode == "off":
        forbidden = {
            "authorization_source",
            "source_repository",
            "commit_policy",
            "pull_request",
            "verification",
        } & set(remediation)
        if forbidden:
            fail("remediation off must not contain execution authority or delivery configuration", path, details=sorted(forbidden))
        return remediation

    for field in ("authorization_source", "source_repository", "commit_policy", "pull_request", "verification"):
        if field not in remediation:
            fail(f"automatic remediation requires {field}", path)
    expect_string(remediation["authorization_source"], f"{path}.authorization_source")
    validate_source_repository(remediation["source_repository"], f"{path}.source_repository")

    commit_policy = expect_object(remediation["commit_policy"], f"{path}.commit_policy")
    expect_keys(commit_policy, f"{path}.commit_policy", required={"source", "validator_argv", "subject_max_length"})
    policy_source = expect_enum(
        commit_policy["source"], f"{path}.commit_policy.source", COMMIT_POLICY_SOURCES
    )
    validator_argv = expect_string_list(commit_policy["validator_argv"], f"{path}.commit_policy.validator_argv")
    if policy_source != "conventional-commits" and not validator_argv:
        fail("repository commit policies require a validator argv", f"{path}.commit_policy.validator_argv")
    if policy_source == "conventional-commits" and validator_argv:
        fail("the built-in Conventional Commits fallback has no external validator", f"{path}.commit_policy.validator_argv")
    subject_limit = expect_int(commit_policy["subject_max_length"], f"{path}.commit_policy.subject_max_length", minimum=50)
    if subject_limit > 100:
        fail("subject_max_length must not exceed 100", f"{path}.commit_policy.subject_max_length")

    pull_request = expect_object(remediation["pull_request"], f"{path}.pull_request")
    expect_keys(
        pull_request,
        f"{path}.pull_request",
        required={"template_version", "template_source", "required_sections", "draft_first"},
        optional={"template_path", "template_digest"},
    )
    template_source = expect_enum(
        pull_request["template_source"], f"{path}.pull_request.template_source", {"repository", "built-in"}
    )
    template_version = expect_string(
        pull_request["template_version"], f"{path}.pull_request.template_version"
    )
    sections = expect_string_list(
        pull_request["required_sections"],
        f"{path}.pull_request.required_sections",
        nonempty=template_source == "built-in",
    )
    required_sections = [
        "Summary",
        "Root Cause",
        "Changes",
        "Linked Findings and Tickets",
        "Repository Checks",
        "Browser Retest",
        "Evidence",
        "Risk and Regression Scope",
        "Rollback",
        "Checklist",
    ]
    if template_source == "built-in" and sections != required_sections:
        fail("pull request sections must match the deterministic QA fix template", f"{path}.pull_request.required_sections")
    if expect_bool(pull_request["draft_first"], f"{path}.pull_request.draft_first") is not True:
        fail("automatic remediation pull requests must start as drafts", f"{path}.pull_request.draft_first")
    if template_source == "repository" and not pull_request.get("template_path"):
        fail("repository PR templates require template_path", f"{path}.pull_request.template_path")
    if template_source == "repository" and not pull_request.get("template_digest"):
        fail("repository PR templates require template_digest", f"{path}.pull_request.template_digest")
    if template_source == "built-in" and pull_request.get("template_path"):
        fail("built-in PR templates must not set template_path", f"{path}.pull_request.template_path")
    if template_source == "built-in" and pull_request.get("template_digest"):
        fail("built-in PR templates must not set template_digest", f"{path}.pull_request.template_digest")
    if template_source == "built-in" and template_version != PR_TEMPLATE_VERSION:
        fail("built-in PR templates must use qa-fix-pr/v1", f"{path}.pull_request.template_version")
    if "template_path" in pull_request:
        template_path = expect_string(pull_request["template_path"], f"{path}.pull_request.template_path")
        if PurePosixPath(template_path).is_absolute() or ".." in PurePosixPath(template_path).parts:
            fail("template_path must stay inside the source repository", f"{path}.pull_request.template_path")
    if "template_digest" in pull_request:
        expect_digest(pull_request["template_digest"], f"{path}.pull_request.template_digest")

    verification = expect_object(remediation["verification"], f"{path}.verification")
    expect_keys(
        verification,
        f"{path}.verification",
        required={"preview_policy", "local_fallback"},
        optional={"trusted_start_argv", "trusted_start_source"},
    )
    expect_enum(verification["preview_policy"], f"{path}.verification.preview_policy", {"preferred"})
    expect_enum(
        verification["local_fallback"],
        f"{path}.verification.local_fallback",
        {"trusted-project-command"},
    )
    trusted_fields = {"trusted_start_argv", "trusted_start_source"} & set(verification)
    if trusted_fields and trusted_fields != {"trusted_start_argv", "trusted_start_source"}:
        fail(
            "trusted local verification requires both argv and repository source",
            f"{path}.verification",
        )
    if trusted_fields:
        expect_string_list(
            verification["trusted_start_argv"],
            f"{path}.verification.trusted_start_argv",
            nonempty=True,
        )
        source_path = expect_string(
            verification["trusted_start_source"],
            f"{path}.verification.trusted_start_source",
        )
        parsed_source = PurePosixPath(source_path.split("#", 1)[0])
        if parsed_source.is_absolute() or ".." in parsed_source.parts:
            fail(
                "trusted local command source must stay inside the source repository",
                f"{path}.verification.trusted_start_source",
            )
    return remediation
