"""Authorized fix, commit, PR, retest, and resolution contracts."""
from __future__ import annotations

import re
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable
from urllib.parse import unquote, urlsplit

from .core import EXIT_TICKET_CONFLICT, EXIT_VALIDATION, FIX_STATUS_VALUES, GIT_SHA_RE, HarnessError, PR_STATUS_VALUES, PR_TEMPLATE_VERSION, SCHEMA_VERSION, canonical_json, canonical_text, digest, document_digest, expect_bool, expect_digest, expect_enum, expect_int, expect_keys, expect_list, expect_object, expect_stable_id, expect_string, expect_string_list, fail, has_secret, read_json, seal_artifact, validate_top, verify_artifact_seal
from .ledger import validate_ledger
from .remediation_support import latest_fix_handoffs, remediation_decision, validate_retry_lifecycle
from .remediation_retest import build_decision_queue, load_retest_handoffs, validate_decision_results, validate_resolution_results, validate_retest_handoff
from .ticketing import validate_manifest
from .tracking import validate_ticket_results

__all__ = [
    "build_decision_queue",
    "build_pr_manifest",
    "build_remediation_plan",
    "latest_fix_handoffs",
    "load_fix_handoffs",
    "load_retest_handoffs",
    "pr_url_matches_source",
    "record_pr_result",
    "remediation_decision",
    "render_pr_body",
    "render_repository_pr_body",
    "validate_commit_results",
    "validate_decision_results",
    "validate_fix_handoff",
    "validate_pr_manifest",
    "validate_pr_results",
    "validate_remediation_plan",
    "validate_resolution_results",
    "validate_retest_handoff",
    "validate_retry_lifecycle",
]


def build_remediation_plan(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any] | None,
    scan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(manifest, plan, ledger, scan, "manifest:$")
    remediation = plan["contract"]["remediation"]
    if results is not None:
        validate_ticket_results(
            results,
            plan["run_id"],
            "ticket-results:$",
            expected_manifest_digest=document_digest(manifest),
            manifest=manifest,
        )
    result_map = {item["tracking_key"]: item for item in (results or {}).get("results", [])}
    entry_map = {item["finding_key"]: item for item in manifest["entries"]}
    clusters: dict[str, dict[str, Any]] = {}
    decisions: list[dict[str, Any]] = []
    if remediation["mode"] == "auto":
        for finding in ledger["findings"]:
            entry = entry_map[finding["finding_key"]]
            tracking = entry["tracking_key"]
            result = result_map.get(tracking)
            blockers: list[str] = []
            triage = finding.get("triage") or {}
            if (entry.get("decision_card") or {}).get("blocker") == "capture-failed":
                blockers.append("capture-failed")
            elif (
                entry["operation"] == "create"
                and result is not None
                and result.get("status") == "partial"
                and any(
                    item.get("status") != "attached"
                    or item.get("remote_sha256") != item.get("sha256")
                    for item in result.get("attachments", [])
                )
            ):
                blockers.append("attachment-verification-failed")
            elif (
                entry["operation"] not in {"create", "reuse"}
                or result is None
                or result.get("status") not in {"created", "reused"}
                or result.get("verified") is not True
            ):
                blockers.append("ticket-not-verified")
            if triage.get("disposition") != "validated" or triage.get("expected_behavior_confirmed") is not True:
                blockers.append("ambiguous-expected-behavior")
            sensitivity = finding["sensitivity"]
            if sensitivity["classification"] != "none" or sensitivity.get("public_safe") is not True:
                blockers.append("sensitive-finding")
            root_cause_evidence = triage.get("root_cause_evidence_ids", [])
            finding_evidence_ids = {item["evidence_id"] for item in finding["evidence"]}
            if set(root_cause_evidence) - finding_evidence_ids:
                fail(
                    "root-cause grouping references evidence outside the finding",
                    "remediation-plan:$.clusters",
                    details=sorted(set(root_cause_evidence) - finding_evidence_ids),
                )
            if blockers:
                decisions.extend(remediation_decision(blocker, finding, tracking) for blocker in sorted(set(blockers)))
                continue
            cluster_id = triage.get("root_cause_cluster") or f"finding-{finding['finding_key'].split('-')[-1][:12]}"
            cluster = clusters.setdefault(
                cluster_id,
                {
                    "cluster_id": cluster_id,
                    "title": triage.get("canonical_title", finding["title"]),
                    "finding_keys": [],
                    "tracking_keys": [],
                    "tickets": [],
                    "acceptance_criteria": [],
                    "evidence": [],
                    "root_cause_evidence": [],
                    "regression_case_ids": [],
                    "branch": f"{remediation['branch_prefix']}{cluster_id}",
                    "base_sha": remediation["source_repository"]["base_sha"],
                    "max_fix_attempts": remediation["max_fix_attempts"],
                },
            )
            cluster["finding_keys"].append(finding["finding_key"])
            cluster["tracking_keys"].append(tracking)
            cluster["tickets"].append(
                {
                    "tracking_key": tracking,
                    "status": result["status"],
                    "external_id": result["external_id"],
                    "url": result["url"],
                }
            )
            cluster["acceptance_criteria"].extend(
                {
                    "criterion_ref": f"{finding['finding_key']}:{criterion['criterion_id']}",
                    "finding_key": finding["finding_key"],
                    **criterion,
                }
                for criterion in finding["acceptance_criteria"]
            )
            cluster["evidence"].extend(
                {
                    "evidence_id": item["evidence_id"],
                    "kind": item["kind"],
                    "summary": item.get("summary") or item.get("path") or "Recorded in the QA run.",
                }
                for item in finding["evidence"]
            )
            cluster["root_cause_evidence"].extend(
                {
                    "finding_key": finding["finding_key"],
                    "evidence_id": evidence_id,
                    "rationale": triage.get(
                        "root_cause_rationale",
                        "One-finding cluster; no shared-root-cause grouping was applied.",
                    ),
                }
                for evidence_id in root_cause_evidence
            )
            affected_ids = set(finding["case_ids"])
            cluster["regression_case_ids"].extend(
                case["case_id"]
                for case in plan["coverage"]
                if case["owner"] == "regression"
                and (
                    case["case_id"] in affected_ids
                    or any(
                        selected["scope_id"] == case["scope_id"]
                        or selected["workflow_id"] == case["workflow_id"]
                        or selected["module_id"] == case["module_id"]
                        for selected in plan["coverage"]
                        if selected["case_id"] in affected_ids
                    )
                )
            )
        for cluster in clusters.values():
            for field in ("finding_keys", "tracking_keys", "regression_case_ids"):
                cluster[field] = sorted(set(cluster[field]))
            cluster["tickets"] = sorted(cluster["tickets"], key=lambda item: item["tracking_key"])
            cluster["acceptance_criteria"] = sorted(
                {item["criterion_ref"]: item for item in cluster["acceptance_criteria"]}.values(),
                key=lambda item: item["criterion_ref"],
            )
            cluster["root_cause_evidence"] = sorted(
                cluster["root_cause_evidence"],
                key=lambda item: (item["finding_key"], item["evidence_id"]),
            )
            cluster["evidence"] = sorted(
                {item["evidence_id"]: item for item in cluster["evidence"]}.values(),
                key=lambda item: item["evidence_id"],
            )
            if len(cluster["finding_keys"]) > 1:
                evidenced_findings = {
                    item["finding_key"] for item in cluster["root_cause_evidence"]
                }
                if evidenced_findings != set(cluster["finding_keys"]):
                    fail(
                        "shared root-cause clusters require evidence and rationale for every finding",
                        "remediation-plan:$.clusters",
                    )
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "remediation-plan",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "ledger_digest": document_digest(ledger),
            "ticket_manifest_digest": document_digest(manifest),
            "ticket_results_digest": document_digest(results) if results is not None else None,
            "mode": remediation["mode"],
            "source_repository": remediation.get("source_repository"),
            "clusters": sorted(clusters.values(), key=lambda item: item["cluster_id"]),
            "decisions": sorted(decisions, key=lambda item: item["decision_id"]),
        }
    )


def validate_remediation_plan(
    value: Any,
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any] | None,
    scan: dict[str, Any] | None = None,
    path: str = "$",
) -> dict[str, Any]:
    artifact = expect_object(value, path)
    expect_keys(
        artifact,
        path,
        required={
            "schema_version", "kind", "run_id", "plan_digest", "ledger_digest",
            "ticket_manifest_digest", "ticket_results_digest", "mode", "source_repository",
            "clusters", "decisions", "content_digest",
        },
    )
    if artifact.get("schema_version") != SCHEMA_VERSION:
        fail(
            f"schema_version must be {SCHEMA_VERSION}; restart unfinished browser QA from a fresh v8 template",
            f"{path}.schema_version",
        )
    if artifact.get("kind") != "remediation-plan":
        fail(f"expected a {SCHEMA_VERSION} remediation-plan", path)
    if artifact.get("run_id") != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    verify_artifact_seal(artifact, path)
    expected = build_remediation_plan(plan, ledger, manifest, results, scan)
    if canonical_json(artifact) != canonical_json(expected):
        fail("remediation plan does not match its bound QA and ticket artifacts", path)
    return artifact


def validate_fix_handoff(value: Any, plan: dict[str, Any], remediation_plan: dict[str, Any], path: str = "$") -> dict[str, Any]:
    handoff = validate_top(
        value,
        "fix-handoff",
        path,
        required={
            "remediation_plan_digest", "cluster_id", "source", "attempt", "status",
            "base_sha", "worktree", "root_cause", "changed_files", "commit",
            "tests", "patch_digest", "blockers",
        },
        optional={"notes"},
    )
    if handoff["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    if handoff["remediation_plan_digest"] != document_digest(remediation_plan):
        fail("fix handoff is bound to a different remediation plan", f"{path}.remediation_plan_digest")
    cluster_map = {item["cluster_id"]: item for item in remediation_plan["clusters"]}
    cluster_id = expect_stable_id(handoff["cluster_id"], f"{path}.cluster_id")
    if cluster_id not in cluster_map:
        fail("unknown remediation cluster", f"{path}.cluster_id")
    cluster = cluster_map[cluster_id]
    source = expect_object(handoff["source"], f"{path}.source")
    expect_keys(
        source,
        f"{path}.source",
        required={"agent_id", "model", "reasoning_effort", "roles"},
    )
    expect_stable_id(source["agent_id"], f"{path}.source.agent_id")
    if source["roles"] != ["fixer"]:
        fail("fix handoff source roles must contain only fixer", f"{path}.source.roles")
    if source["model"] != "gpt-5.6-terra" or source["reasoning_effort"] != "medium":
        fail(
            "fixer assignments require gpt-5.6-terra with medium reasoning",
            f"{path}.source",
        )
    attempt = expect_int(handoff["attempt"], f"{path}.attempt", minimum=1)
    if attempt > cluster["max_fix_attempts"]:
        fail("fix attempt exceeds the authorized maximum", f"{path}.attempt")
    status = expect_enum(handoff["status"], f"{path}.status", FIX_STATUS_VALUES)
    if handoff["base_sha"] != cluster["base_sha"]:
        fail("fix handoff base_sha does not match the cluster", f"{path}.base_sha")
    worktree = expect_string(handoff["worktree"], f"{path}.worktree")
    if not Path(worktree).is_absolute() or worktree == "/":
        fail("worktree must be an absolute non-root path", f"{path}.worktree")
    expect_string(handoff["root_cause"], f"{path}.root_cause")
    changed_files = expect_string_list(handoff["changed_files"], f"{path}.changed_files")
    for index, filename in enumerate(changed_files):
        parsed = PurePosixPath(filename)
        if parsed.is_absolute() or ".." in parsed.parts:
            fail("changed file must stay inside the source repository", f"{path}.changed_files[{index}]")
    commit = expect_object(handoff["commit"], f"{path}.commit")
    expect_keys(
        commit,
        f"{path}.commit",
        required={"message", "policy_source", "validator_argv", "validation_status", "evidence"},
    )
    message = expect_string(commit["message"], f"{path}.commit.message")
    policy = plan["contract"]["remediation"]["commit_policy"]
    if commit["policy_source"] != policy["source"]:
        fail("commit policy source does not match the run contract", f"{path}.commit.policy_source")
    if commit["validator_argv"] != policy["validator_argv"]:
        fail("commit validator argv does not match the run contract", f"{path}.commit.validator_argv")
    validation_status = expect_enum(
        commit["validation_status"], f"{path}.commit.validation_status", {"passed", "blocked", "not-required"}
    )
    expect_string(commit["evidence"], f"{path}.commit.evidence")
    subject = message.splitlines()[0]
    if len(subject) > policy["subject_max_length"]:
        fail("commit subject exceeds the configured maximum", f"{path}.commit.message")
    if policy["source"] == "conventional-commits" and not re.fullmatch(r"fix(?:\([a-z0-9._-]+\))?!?: .+", subject):
        fail("fallback commit subject must use Conventional Commits fix syntax", f"{path}.commit.message")
    message_lines = message.splitlines()
    for trailer in ("Refs:", "QA-Run:", "Tests:"):
        if not any(line.startswith(f"{trailer} ") and line.removeprefix(trailer).strip() for line in message_lines):
            fail(f"commit message requires a nonempty {trailer} trailer", f"{path}.commit.message")
    if f"QA-Run: {plan['run_id']}" not in message_lines:
        fail("commit QA-Run trailer must match the run", f"{path}.commit.message")
    missing_ticket_refs = [
        ticket["external_id"]
        for ticket in cluster["tickets"]
        if ticket["external_id"] not in message
    ]
    if missing_ticket_refs:
        fail(
            "commit message must reference every cluster ticket",
            f"{path}.commit.message",
            details=missing_ticket_refs,
        )
    tests = expect_list(handoff["tests"], f"{path}.tests")
    for index, raw_test in enumerate(tests):
        test_path = f"{path}.tests[{index}]"
        test = expect_object(raw_test, test_path)
        expect_keys(test, test_path, required={"command_argv", "status", "evidence"})
        expect_string_list(test["command_argv"], f"{test_path}.command_argv", nonempty=True)
        expect_enum(test["status"], f"{test_path}.status", {"passed", "failed", "blocked"})
        expect_string(test["evidence"], f"{test_path}.evidence")
    blockers = expect_string_list(handoff["blockers"], f"{path}.blockers")
    patch_digest = handoff["patch_digest"]
    if patch_digest is not None:
        expect_digest(patch_digest, f"{path}.patch_digest")
    if status == "fixed":
        if not changed_files or not tests or validation_status not in {"passed", "not-required"} or patch_digest is None or blockers:
            fail("fixed handoffs require changed files, tests, valid commit evidence, patch digest, and no blockers", path)
    elif not blockers:
        fail("held or failed fix handoffs require blockers", f"{path}.blockers")
    if has_secret(handoff):
        fail("fix handoff contains a secret-like value", path)
    return handoff


def load_fix_handoffs(directory: Path, plan: dict[str, Any], remediation_plan: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    if not directory.is_dir():
        raise HarnessError(EXIT_VALIDATION, "FIX_HANDOFF_DIRECTORY_MISSING", f"not a directory: {directory}")
    values = []
    for path in sorted(directory.glob("*.json")):
        values.append((path.name, validate_fix_handoff(read_json(path), plan, remediation_plan, f"{path.name}:$")))
    return values


def validate_commit_results(
    value: Any,
    plan: dict[str, Any],
    remediation_plan: dict[str, Any],
    fix_handoffs: list[tuple[str, dict[str, Any]]],
    path: str = "$",
    *,
    retest_handoffs: Iterable[dict[str, Any]] = (),
) -> dict[str, Any]:
    results = validate_top(
        value,
        "commit-results",
        path,
        required={"remediation_plan_digest", "fix_handoffs_digest", "results"},
    )
    if results["run_id"] != plan["run_id"]:
        fail("commit results run_id does not match the plan", f"{path}.run_id")
    if results["remediation_plan_digest"] != document_digest(remediation_plan):
        fail("commit results are bound to a different remediation plan", f"{path}.remediation_plan_digest")
    expected_fix_digest = document_digest([item for _, item in sorted(fix_handoffs)])
    if results["fix_handoffs_digest"] != expected_fix_digest:
        fail("commit results are bound to different fix handoffs", f"{path}.fix_handoffs_digest")
    validate_retry_lifecycle(remediation_plan, fix_handoffs, retest_handoffs, path)
    cluster_map = {item["cluster_id"]: item for item in remediation_plan["clusters"]}
    fixed = {
        (handoff["cluster_id"], handoff["attempt"]): handoff
        for _, handoff in fix_handoffs if handoff["status"] == "fixed"
    }
    records = [expect_object(item, f"{path}.results[{index}]") for index, item in enumerate(expect_list(results["results"], f"{path}.results"))]
    normalized_records: list[tuple[str, dict[str, Any], tuple[str, int]]] = []
    commit_map: dict[tuple[str, int], dict[str, Any]] = {}
    for index, raw in enumerate(records):
        item_path = f"{path}.results[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "cluster_id", "attempt", "fix_handoff_digest", "commit_sha", "parent_sha",
                "message_digest", "patch_digest", "verification_evidence",
            },
        )
        cluster_id = expect_stable_id(item["cluster_id"], f"{item_path}.cluster_id")
        attempt = expect_int(item.get("attempt", 1), f"{item_path}.attempt", minimum=1)
        key = (cluster_id, attempt)
        if key in commit_map:
            fail("duplicate committed fix attempt", f"{item_path}.cluster_id")
        commit_map[key] = item
        normalized_records.append((item_path, item, key))
    if set(commit_map) != set(fixed):
        fail("commit results must cover every fixed attempt", f"{path}.results")
    for item_path, item, key in normalized_records:
        cluster_id, attempt = key
        for field in ("commit_sha", "parent_sha"):
            if not GIT_SHA_RE.fullmatch(expect_string(item[field], f"{item_path}.{field}")):
                fail(f"{field} must be a full lowercase Git SHA", f"{item_path}.{field}")
        handoff = fixed[key]
        if item["fix_handoff_digest"] != document_digest(handoff):
            fail("commit result does not match its immutable fix attempt", f"{item_path}.fix_handoff_digest")
        prior_fixed = [key for key in fixed if key[0] == cluster_id and key[1] < attempt]
        expected_parent = commit_map[max(prior_fixed, key=lambda key: key[1])]["commit_sha"] if prior_fixed else cluster_map[cluster_id]["base_sha"]
        if item["parent_sha"] != expected_parent:
            fail("committed fix parent must match the prior committed attempt or cluster base", f"{item_path}.parent_sha")
        if item["message_digest"] != document_digest(handoff["commit"]["message"]):
            fail("committed message does not match the validated fix handoff", f"{item_path}.message_digest")
        if item["patch_digest"] != handoff["patch_digest"]:
            fail("committed patch does not match the validated fix handoff", f"{item_path}.patch_digest")
        expect_string(item["verification_evidence"], f"{item_path}.verification_evidence")
        if has_secret(item):
            fail("commit result contains a secret-like value", item_path)
    return results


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
