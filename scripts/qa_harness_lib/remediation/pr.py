"""Pull-request manifest, result, and repository-template contracts."""
from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import unquote, urlsplit

from ..core import (
    EXIT_TICKET_CONFLICT,
    EXIT_VALIDATION,
    GIT_SHA_RE,
    HarnessError,
    PR_STATUS_VALUES,
    PR_TEMPLATE_VERSION,
    SCHEMA_VERSION,
    canonical_json,
    canonical_text,
    document_digest,
    digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    fail,
    has_secret,
    seal_artifact,
    validate_top,
    verify_artifact_seal,
)
from .retest import validate_retest_handoff
from .support import latest_fix_handoffs, validate_retry_lifecycle
from .workflow import validate_commit_results, validate_fix_handoff

__all__ = [
    "build_pr_manifest",
    "pr_url_matches_source",
    "record_pr_result",
    "render_pr_body",
    "render_repository_pr_body",
    "validate_pr_manifest",
    "validate_pr_results",
]

def render_pr_body(cluster: dict[str, Any], handoff: dict[str, Any]) -> str:
    ticket_lines = [
        f"- [{ticket['external_id']}]({ticket['url']}) — `{ticket['tracking_key']}`"
        for ticket in cluster["tickets"]
    ]
    change_lines = [f"- `{filename}`" for filename in handoff["changed_files"]]
    test_lines = [
        f"- `{canonical_text(' '.join(test['command_argv']))}` — {test['status']}: {canonical_text(test['evidence'])}"
        for test in handoff["tests"]
    ]
    evidence_lines = [
        f"- Commit policy: {handoff['commit']['policy_source']} ({handoff['commit']['validation_status']}) — {canonical_text(handoff['commit']['evidence'])}",
        f"- Patch digest: `{handoff['patch_digest']}`",
    ]
    regression = "\n".join(f"- `{case_id}`" for case_id in cluster["regression_case_ids"]) or "- No adjacent regression case was identified."
    checklist = "\n".join(
        [
            "- [x] Ticket publication verified",
            "- [x] Commit policy validated",
            "- [x] Repository checks recorded",
            "- [ ] Independent browser retest passed",
            "- [ ] Ticket link and verification summary read back",
        ]
    )
    sections = [
        ("Summary", cluster["title"]),
        ("Root Cause", handoff["root_cause"]),
        ("Changes", "\n".join(change_lines)),
        ("Linked Findings and Tickets", "\n".join(ticket_lines)),
        ("Repository Checks", "\n".join(test_lines)),
        ("Browser Retest", "Pending independent regression-role verification; the pull request must remain draft."),
        ("Evidence", "\n".join(evidence_lines)),
        ("Risk and Regression Scope", regression),
        ("Rollback", "Revert the cluster commit and rerun the affected acceptance criteria and regression cases."),
        ("Checklist", checklist),
    ]
    return "\n\n".join(f"## {heading}\n\n{body}" for heading, body in sections)


def render_repository_pr_body(
    template_text: str,
    generated_body: str,
    required_headings: list[str],
) -> str:
    headings = re.findall(r"^## ([^\n]+)$", template_text, flags=re.MULTILINE)
    if headings != required_headings:
        fail("repository PR template headings do not match the bound contract", "pr-template:$")
    if has_secret(template_text):
        fail("repository PR template contains a secret-like value", "pr-template:$")
    repository_body = template_text.strip()
    divider = "\n\n---\n\n" if repository_body else ""
    return f"{repository_body}{divider}{generated_body}"


def build_pr_manifest(
    plan: dict[str, Any],
    remediation_plan: dict[str, Any],
    fix_handoffs: list[tuple[str, dict[str, Any]]],
    commit_results: dict[str, Any],
    *,
    retest_handoffs: Iterable[dict[str, Any]] = (),
    pr_results: dict[str, Any] | None = None,
    artifacts_root: Path | None = None,
) -> dict[str, Any]:
    retest_handoffs = tuple(retest_handoffs)
    source = plan["contract"]["remediation"].get("source_repository")
    pr_contract = plan["contract"]["remediation"]["pull_request"]
    repository_template: str | None = None
    if pr_contract["template_source"] == "repository":
        template_file = Path(source["path"]) / pr_contract["template_path"]
        try:
            repository_template = template_file.read_text(encoding="utf-8")
        except OSError as exc:
            raise HarnessError(
                EXIT_VALIDATION,
                "PR_TEMPLATE_UNAVAILABLE",
                f"cannot read repository PR template: {template_file}: {exc}",
            ) from exc
        if document_digest(repository_template) != pr_contract["template_digest"]:
            fail("repository PR template digest does not match the run contract", "pr-template:$")
    for filename, handoff in fix_handoffs:
        validate_fix_handoff(handoff, plan, remediation_plan, f"{filename}:$")
    validate_commit_results(
        commit_results, plan, remediation_plan, fix_handoffs, "commit-results:$",
        retest_handoffs=retest_handoffs,
    )
    commit_map = {
        (item["cluster_id"], item["attempt"]): item
        for item in commit_results["results"]
    }
    entries = []
    for cluster in remediation_plan["clusters"]:
        fixed_attempts = sorted(
            (item for _, item in fix_handoffs if item["cluster_id"] == cluster["cluster_id"] and item["status"] == "fixed"),
            key=lambda item: item["attempt"],
        )
        for fixed_index, handoff in enumerate(fixed_attempts):
            key = (cluster["cluster_id"], handoff["attempt"])
            committed = commit_map[key]
            title = handoff["commit"]["message"].splitlines()[0]
            body = render_pr_body(cluster, handoff)
            if repository_template is not None:
                body = render_repository_pr_body(repository_template, body, pr_contract["required_sections"])
            entries.append({
                "cluster_id": cluster["cluster_id"],
                "attempt": handoff["attempt"],
                "operation": "create-draft" if fixed_index == 0 else "update-draft",
                "provider": source["provider"],
                "source_repository": source,
                "base_sha": cluster["base_sha"],
                "base_branch": source["base_branch"],
                "head_branch": cluster["branch"],
                "title": title,
                "body": body,
                "template_version": pr_contract["template_version"],
                "template_source": pr_contract["template_source"],
                "template_digest": (
                    pr_contract["template_digest"]
                    if repository_template is not None
                    else document_digest(
                        {
                            "version": PR_TEMPLATE_VERSION,
                            "sections": pr_contract["required_sections"],
                        }
                    )
                ),
                "tracking_keys": cluster["tracking_keys"],
                "fixer_agent_id": handoff["source"]["agent_id"],
                "fix_handoff_digest": document_digest(handoff),
                "commit_result_digest": document_digest(committed),
                "commit_sha": committed["commit_sha"],
                "commit_message_digest": document_digest(handoff["commit"]["message"]),
                "patch_digest": handoff["patch_digest"],
            })
    entries.sort(key=lambda item: (item["cluster_id"], item["attempt"]))
    manifest = seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "pr-manifest",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "remediation_plan_digest": document_digest(remediation_plan),
            "fix_handoffs_digest": document_digest([value for _, value in sorted(fix_handoffs)]),
            "commit_results_digest": document_digest(commit_results),
            "entries": entries,
        }
    )
    if retest_handoffs:
        if pr_results is None:
            fail("retry after a retest failure requires the bound PR results", "pr-results:$")
        validate_pr_results(pr_results, plan, manifest, "pr-results:$")
        for index, retest in enumerate(retest_handoffs):
            validate_retest_handoff(
                retest, plan, remediation_plan, manifest, pr_results,
                f"retest-handoffs[{index}]:$", artifacts_root=artifacts_root,
            )
    return manifest


def validate_pr_manifest(
    value: Any,
    plan: dict[str, Any],
    remediation_plan: dict[str, Any],
    fix_handoffs: list[tuple[str, dict[str, Any]]],
    commit_results: dict[str, Any],
    path: str = "$",
    *,
    retest_handoffs: Iterable[dict[str, Any]] = (),
    pr_results: dict[str, Any] | None = None,
    artifacts_root: Path | None = None,
) -> dict[str, Any]:
    manifest = expect_object(value, path)
    expect_keys(
        manifest,
        path,
        required={
            "schema_version", "kind", "run_id", "plan_digest", "remediation_plan_digest",
            "fix_handoffs_digest", "commit_results_digest", "entries", "content_digest",
        },
    )
    verify_artifact_seal(manifest, path)
    expected = build_pr_manifest(
        plan, remediation_plan, fix_handoffs, commit_results,
        retest_handoffs=retest_handoffs, pr_results=pr_results, artifacts_root=artifacts_root,
    )
    if canonical_json(manifest) != canonical_json(expected):
        fail("PR manifest does not match its bound remediation artifacts", path)
    required_headings = plan["contract"]["remediation"]["pull_request"]["required_sections"]
    for index, entry in enumerate(manifest["entries"]):
        headings = re.findall(r"^## ([^\n]+)$", entry["body"], flags=re.MULTILINE)
        expected_headings = (
            required_headings
            if entry["template_source"] == "built-in"
            else required_headings + [
                "Summary", "Root Cause", "Changes", "Linked Findings and Tickets",
                "Repository Checks", "Browser Retest", "Evidence", "Risk and Regression Scope",
                "Rollback", "Checklist",
            ]
        )
        if headings != expected_headings:
            fail("PR body does not match the deterministic section order", f"{path}.entries[{index}].body")
        if entry["template_source"] == "built-in" and any(
            token in entry["body"] for token in ("TODO", "REPLACE_WITH", "<placeholder>")
        ):
            fail("PR body contains unresolved placeholder text", f"{path}.entries[{index}].body")
    return manifest


def pr_url_matches_source(url: str, external_id: str, source: dict[str, Any]) -> bool:
    parsed = urlsplit(url)
    try:
        port = parsed.port
    except ValueError:
        return False
    if parsed.scheme != "https" or parsed.username or parsed.password or port is not None or parsed.query or parsed.fragment:
        return False
    if not parsed.path.startswith("/") or parsed.path.endswith("/") or "//" in parsed.path:
        return False
    raw_parts = parsed.path[1:].split("/")
    if not raw_parts or any(not part for part in raw_parts):
        return False
    parts = [unquote(part) for part in raw_parts]
    if any(part in {".", ".."} or "/" in part or "\\" in part for part in parts):
        return False
    if not re.fullmatch(r"[0-9]+", str(external_id), flags=re.ASCII):
        return False
    host = (parsed.hostname or "").casefold()
    if source["provider"] == "github":
        return (
            host == "github.com"
            and len(parts) == 4
            and parts[0].casefold() == source["owner"].casefold()
            and parts[1].casefold() == source["repo"].casefold()
            and parts[2] == "pull"
            and parts[3] == str(external_id)
        )
    return (
        host == "dev.azure.com"
        and len(parts) == 6
        and parts[0].casefold() == source["organization"].casefold()
        and parts[1].casefold() == source["project"].casefold()
        and parts[2].casefold() == "_git"
        and parts[3].casefold() == source["repo"].casefold()
        and parts[4].casefold() == "pullrequest"
        and parts[5] == str(external_id)
    )


def validate_pr_results(value: Any, plan: dict[str, Any], manifest: dict[str, Any], path: str = "$") -> dict[str, Any]:
    results = validate_top(value, "pr-results", path, required={"remediation_plan_digest", "results"})
    if results["run_id"] != plan["run_id"]:
        fail("PR results run_id does not match the plan", f"{path}.run_id")
    if results["remediation_plan_digest"] != manifest.get("remediation_plan_digest"):
        fail("PR results are bound to a different remediation plan", f"{path}.remediation_plan_digest")
    entries = expect_list(manifest["entries"], "pr-manifest:$.entries")
    entry_map = {(entry["cluster_id"], entry["attempt"]): entry for entry in entries}
    if len(entry_map) != len(entries):
        fail("PR manifest entries must have unique attempt keys", "pr-manifest:$.entries")
    raw_results = [expect_object(item, f"{path}.results[{index}]") for index, item in enumerate(expect_list(results["results"], f"{path}.results"))]
    seen: set[tuple[str, int]] = set()
    successful: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_results):
        item_path = f"{path}.results[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={"cluster_id", "attempt", "pr_entry_digest", "status", "verified"},
            optional={
                "provider", "url", "external_id", "base_sha", "head_branch", "commit_sha",
                "draft", "title_digest", "body_digest", "commit_message_digest", "patch_digest",
                "commit_verification_evidence", "message",
            },
        )
        cluster_id = expect_stable_id(item["cluster_id"], f"{item_path}.cluster_id")
        attempt = expect_int(item["attempt"], f"{item_path}.attempt", minimum=1)
        key = (cluster_id, attempt)
        if key in seen or key not in entry_map:
            fail("unknown or duplicate PR result attempt", f"{item_path}.cluster_id")
        seen.add(key)
        entry = entry_map[key]
        if item["pr_entry_digest"] != document_digest(entry):
            fail("PR result does not match its immutable manifest entry", f"{item_path}.pr_entry_digest")
        status = expect_enum(item["status"], f"{item_path}.status", PR_STATUS_VALUES)
        expected_success = "created" if entry["operation"] == "create-draft" else "updated"
        verified = expect_bool(item["verified"], f"{item_path}.verified")
        if status in {"created", "updated"} and status != expected_success:
            fail(
                f"{entry['operation']} cannot record a {status} outcome",
                f"{item_path}.status",
            )
        if verified != (status == expected_success):
            fail(f"{entry['operation']} requires a verified {expected_success} result", f"{item_path}.verified")
        if status in {"created", "updated", "partial"}:
            for field in (
                "provider", "url", "external_id", "base_sha", "head_branch", "commit_sha", "draft",
                "title_digest", "body_digest", "commit_message_digest", "patch_digest",
                "commit_verification_evidence",
            ):
                if field not in item:
                    fail(f"{status} PR results require {field}", item_path)
            if item["provider"] != entry["provider"]:
                fail("PR provider does not match manifest", f"{item_path}.provider")
            if not pr_url_matches_source(item["url"], item["external_id"], entry["source_repository"]):
                fail("PR URL does not match the source repository", f"{item_path}.url")
            if item["base_sha"] != entry["base_sha"] or item["head_branch"] != entry["head_branch"]:
                fail("PR base or head does not match manifest", item_path)
            if not GIT_SHA_RE.fullmatch(item["commit_sha"]):
                fail("commit_sha must be a full lowercase Git SHA", f"{item_path}.commit_sha")
            if item["commit_sha"] != entry["commit_sha"]:
                fail("PR head commit does not match the Lead-verified commit", f"{item_path}.commit_sha")
            if (
                item["commit_message_digest"] != entry["commit_message_digest"]
                or item["patch_digest"] != entry["patch_digest"]
            ):
                fail("PR head commit content does not match the manifest", item_path)
            expect_string(
                item["commit_verification_evidence"],
                f"{item_path}.commit_verification_evidence",
            )
            if item["draft"] is not True:
                fail("new remediation PRs must be verified as drafts", f"{item_path}.draft")
            if item["title_digest"] != document_digest(entry["title"]) or item["body_digest"] != document_digest(entry["body"]):
                fail("PR title/body read-back digest does not match manifest", item_path)
            prior = successful.get(cluster_id)
            if status == "updated":
                if prior is None:
                    fail("updated PR results require an earlier verified creation", item_path)
                immutable_pr = ("provider", "url", "external_id", "base_sha", "head_branch", "draft")
                if any(item[field] != prior[field] for field in immutable_pr):
                    fail("updated PR result must reuse the verified draft PR identity", item_path)
        if verified:
            successful[cluster_id] = item
        if status == "failed" and not item.get("message"):
            fail("failed PR result requires a message", item_path)
        if "message" in item:
            expect_string(item["message"], f"{item_path}.message")
        if has_secret(item):
            fail("PR result contains a secret-like value", item_path)
    return results


def record_pr_result(manifest: dict[str, Any], current: dict[str, Any] | None, record: dict[str, Any], plan: dict[str, Any]) -> tuple[dict[str, Any], str]:
    attempt = expect_int(record.get("attempt"), "record:$.attempt", minimum=1)
    matches = [entry for entry in manifest["entries"] if entry["cluster_id"] == record.get("cluster_id") and entry["attempt"] == attempt]
    if len(matches) != 1:
        fail("record must select exactly one PR manifest attempt", "record:$.attempt")
    normalized = {**record, "attempt": attempt, "pr_entry_digest": document_digest(matches[0])}
    results = current or {
        "schema_version": SCHEMA_VERSION,
        "kind": "pr-results",
        "run_id": plan["run_id"],
        "remediation_plan_digest": manifest["remediation_plan_digest"],
        "results": [],
    }
    validate_pr_results(results, plan, manifest)
    existing = next((item for item in results["results"] if (item["cluster_id"], item["attempt"]) == (normalized["cluster_id"], attempt)), None)
    if existing is not None:
        if canonical_json(existing) != canonical_json(normalized):
            raise HarnessError(EXIT_TICKET_CONFLICT, "PR_RESULT_CONFLICT", "attempt already has a different PR result")
        return results, "unchanged"
    updated = {**results, "results": [*results["results"], normalized]}
    updated["results"].sort(key=lambda item: (item["cluster_id"], item["attempt"]))
    validate_pr_results(updated, plan, manifest)
    return updated, "created"
