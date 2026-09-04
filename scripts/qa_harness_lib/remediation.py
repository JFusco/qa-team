"""Authorized fix, commit, PR, retest, and resolution contracts."""
from __future__ import annotations

import ipaddress
import re
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable
from urllib.parse import unquote, urlsplit

from .core import DECISION_BLOCKERS, EXIT_MERGE_CONFLICT, EXIT_TICKET_CONFLICT, EXIT_VALIDATION, FIX_STATUS_VALUES, GIT_SHA_RE, HarnessError, PR_STATUS_VALUES, PR_TEMPLATE_VERSION, RETEST_STATUS_VALUES, RFC3339_RE, SCHEMA_VERSION, canonical_json, canonical_text, digest, document_digest, expect_bool, expect_digest, expect_enum, expect_id_list, expect_int, expect_keys, expect_list, expect_object, expect_stable_id, expect_string, expect_string_list, expect_url, fail, has_secret, read_json, seal_artifact, validate_evidence, validate_top, verify_artifact_seal
from .capture import CaptureTargetBinding, canonical_http_origin, validate_capture_index, validate_capture_index_files, validate_evidence_capture_reference
from .handoff import validate_ticket_results
from .ledger import validate_ledger
from .ticketing import validate_manifest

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

def remediation_decision(blocker: str, finding: dict[str, Any], tracking: str) -> dict[str, Any]:
    option_map = {
        "ambiguous-expected-behavior": [
            ("keep-ticket-only", "Keep ticket only", "Preserve the ticket and skip automatic code changes."),
            ("confirm-expectation", "Confirm expectation", "Supply an authoritative expected behavior and resume remediation."),
            ("suppress-finding", "Suppress finding", "Record that this should not proceed as a defect."),
        ],
        "sensitive-finding": [
            ("keep-private-hold", "Keep privately held", "Do not publish or automatically fix the sensitive finding."),
            ("select-private-route", "Select private route", "Use an explicitly approved private tracker and resume review."),
            ("stop-remediation", "Stop remediation", "Stop the remediation stage for this run."),
        ],
        "ticket-not-verified": [
            ("resolve-ticket", "Resolve ticket first", "Repair or verify ticket publication before code work starts."),
            ("keep-ticket-only", "Keep ticket only", "End automatic remediation for this finding."),
        ],
        "architectural-risk": [
            ("keep-ticket-only", "Keep ticket only", "Leave the broader architectural work for planned engineering review."),
            ("authorize-expanded-scope", "Authorize expanded scope", "Explicitly approve the broader remediation boundary."),
            ("hold", "Keep on hold", "Retain the finding without changing its current state."),
        ],
        "destructive-change": [
            ("keep-ticket-only", "Keep ticket only", "Do not automate the destructive or irreversible change."),
            ("authorize-expanded-scope", "Authorize expanded scope", "Explicitly authorize the consequential change boundary."),
            ("stop-remediation", "Stop remediation", "Stop remediation for the affected cluster."),
        ],
        "source-repository-unresolved": [
            ("choose-discovered-repository", "Choose repository", "Select one of the repositories discovered from the workspace."),
            ("keep-ticket-only", "Keep ticket only", "Skip code changes until a repository is resolved."),
        ],
        "commit-policy-blocked": [
            ("keep-draft", "Keep PR draft", "Preserve the change without claiming commit-policy compliance."),
            ("run-repository-validator", "Run repository validator", "Use the repository-defined validator after its dependency is available."),
            ("keep-ticket-only", "Keep ticket only", "Abandon the automatic patch while retaining the ticket."),
        ],
        "pr-template-ambiguous": [
            ("choose-template", "Choose template", "Select one of the repository templates discovered for this change."),
            ("use-built-in-template", "Use QA template", "Use the deterministic qa-fix-pr/v1 template."),
            ("keep-ticket-only", "Keep ticket only", "Skip pull-request delivery."),
        ],
        "verification-target-unavailable": [
            ("keep-draft", "Keep PR draft", "Retain the draft until a browser target becomes available."),
            ("choose-trusted-command", "Choose local command", "Select a trusted repository-defined local startup command."),
            ("keep-ticket-only", "Keep ticket only", "Abandon the automatic patch while retaining the ticket."),
        ],
        "fix-attempts-exhausted": [
            ("keep-draft", "Keep PR draft", "Preserve the failed verification evidence on the draft PR."),
            ("authorize-another-attempt", "Try another fix", "Explicitly authorize one additional fix attempt."),
            ("abandon-patch", "Abandon patch", "Keep the ticket and stop work on the current patch."),
        ],
        "capture-failed": [
            ("retry-capture", "Retry capture", "Retry the Playwright capture or local integrity-verification stage."),
            ("keep-blocked", "Keep blocked", "Keep the finding unfiled until qualifying screenshot evidence is available."),
        ],
        "attachment-verification-failed": [
            ("retry-attachment", "Retry attachment", "Retry the provider upload and remote digest-verification stage."),
            ("keep-blocked", "Keep blocked", "Keep the finding unfinalized without creating a replacement ticket."),
        ],
    }
    options = option_map[blocker]
    decision_id = digest(
        "decision",
        {"finding_key": finding["finding_key"], "tracking_key": tracking, "blocker": blocker},
    )
    evidence = [
        {
            "evidence_id": item["evidence_id"],
            "kind": item["kind"],
            "summary": item.get("summary") or item.get("path") or "Recorded in the QA run.",
        }
        for item in finding.get("evidence", [])
    ]
    return {
        "decision_id": decision_id,
        "finding_key": finding["finding_key"],
        "tracking_key": tracking,
        "blocker": blocker,
        "immediate": blocker == "sensitive-finding",
        "evidence": evidence,
        "rationale": f"Automatic remediation is paused by {blocker} for this finding.",
        "question": f"How should QA Team continue with {finding['title']}?",
        "recommended_option": options[0][0],
        "options": [
            {"option_id": option_id, "label": label, "description": description}
            for option_id, label, description in options
        ],
    }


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
    if artifact.get("schema_version") != SCHEMA_VERSION or artifact.get("kind") != "remediation-plan":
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


def latest_fix_handoffs(
    fix_handoffs: list[tuple[str, dict[str, Any]]],
) -> dict[str, dict[str, Any]]:
    grouped: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for filename, handoff in fix_handoffs:
        grouped.setdefault(handoff["cluster_id"], []).append((filename, handoff))
    latest: dict[str, dict[str, Any]] = {}
    for cluster_id, attempts in grouped.items():
        attempts.sort(key=lambda item: (item[1]["attempt"], item[0]))
        numbers = [item[1]["attempt"] for item in attempts]
        if numbers != list(range(1, len(numbers) + 1)):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "FIX_ATTEMPT_SEQUENCE_INVALID",
                f"fix attempts for {cluster_id} must be unique and contiguous from 1",
            )
        latest[cluster_id] = attempts[-1][1]
    return latest


def validate_retry_lifecycle(
    remediation_plan: dict[str, Any],
    fix_handoffs: list[tuple[str, dict[str, Any]]],
    retest_handoffs: Iterable[dict[str, Any]] = (),
    path: str = "$",
) -> None:
    """Require one contiguous initial fix plus, only after failure, one retry."""

    latest_fix_handoffs(fix_handoffs)
    fixes = {(item["cluster_id"], item["attempt"]): item for _, item in fix_handoffs}
    if len(fixes) != len(fix_handoffs):
        raise HarnessError(EXIT_MERGE_CONFLICT, "FIX_ATTEMPT_SEQUENCE_INVALID", "fix attempts must be unique")
    retests: dict[tuple[str, int], dict[str, Any]] = {}
    for item in retest_handoffs:
        key = (item["cluster_id"], item["attempt"])
        if key in retests:
            raise HarnessError(EXIT_MERGE_CONFLICT, "DUPLICATE_RETEST_HANDOFF", f"duplicate retest for {key[0]} attempt {key[1]}")
        retests[key] = item
        if key not in fixes or fixes[key]["status"] != "fixed":
            fail("retest requires a fixed handoff from the same attempt", path, details={"cluster_id": key[0], "attempt": key[1]})
    maximums = {item["cluster_id"]: item["max_fix_attempts"] for item in remediation_plan["clusters"]}
    for (cluster_id, attempt), item in sorted(fixes.items()):
        if attempt > maximums[cluster_id]:
            fail("fix attempt exceeds the authorized maximum", path)
        if attempt == 1:
            continue
        prior = fixes[(cluster_id, attempt - 1)]
        prior_retest = retests.get((cluster_id, attempt - 1))
        if prior["status"] != "failed" and not (
            prior["status"] == "fixed" and prior_retest and prior_retest["status"] == "fail"
        ):
            fail("retry requires the prior fix or same-attempt independent retest to fail", path, details={"cluster_id": cluster_id, "attempt": attempt})
    for (cluster_id, attempt), retest in retests.items():
        if retest["status"] == "pass" and any(key[0] == cluster_id and key[1] > attempt for key in fixes):
            fail("fix attempts cannot continue after a passing retest", path, details={"cluster_id": cluster_id, "attempt": attempt})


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


def validate_retest_capture_files(
    handoff: dict[str, Any],
    plan: dict[str, Any],
    artifacts_root: Path,
    path: str = "$",
) -> None:
    """Re-read every retest PNG and sidecar from its evidence-bound output directory."""

    root = artifacts_root.resolve()
    if not root.is_dir():
        fail("retest artifacts root is not a directory", str(artifacts_root))
    capture_indexes = {
        item["content_digest"]: item for item in handoff.get("capture_indexes", [])
    }
    output_directories: dict[str, set[PurePosixPath]] = {}
    for evidence_index, evidence in enumerate(handoff["evidence"]):
        if evidence["kind"] != "screenshot":
            continue
        evidence_path = f"{path}.evidence[{evidence_index}]"
        image_relative = PurePosixPath(evidence["path"])
        sidecar_relative = PurePosixPath(evidence["capture"]["sidecar_path"])
        if image_relative.parent != sidecar_relative.parent:
            fail(
                "retest screenshot and sidecar must share one capture output directory",
                evidence_path,
            )
        output_directories.setdefault(
            evidence["capture"]["capture_index_digest"], set()
        ).add(image_relative.parent)

    for capture_digest, capture_index in capture_indexes.items():
        successful = [
            capture for capture in capture_index["captures"] if capture["status"] == "succeeded"
        ]
        if not successful:
            continue
        directories = output_directories.get(capture_digest, set())
        if len(directories) != 1:
            fail(
                "one retest capture index must resolve to exactly one immutable output directory",
                f"{path}.capture_indexes",
                details={
                    "capture_index_digest": capture_digest,
                    "directories": sorted(str(item) for item in directories),
                },
            )
        relative_directory = next(iter(directories))
        output_root = (root / Path(*relative_directory.parts)).resolve()
        if output_root != root and root not in output_root.parents:
            fail("retest capture output directory escaped the artifacts root", f"{path}.evidence")
        validate_capture_index_files(
            capture_index,
            output_root,
            f"{path}.capture_indexes[{capture_digest}]",
            plan=plan,
        )


def validate_retest_handoff(
    value: Any,
    plan: dict[str, Any],
    remediation_plan: dict[str, Any],
    pr_manifest: dict[str, Any],
    pr_results: dict[str, Any],
    path: str = "$",
    *,
    artifacts_root: Path | None = None,
) -> dict[str, Any]:
    handoff = validate_top(
        value,
        "retest-handoff",
        path,
        required={
            "remediation_plan_digest", "pr_entry_digest", "pr_result_digest", "cluster_id",
            "source", "attempt", "attempt_id", "observed_at", "status", "target", "evidence",
            "acceptance_criteria", "adjacent_regression", "blockers",
        },
        optional={"capture_indexes"},
    )
    if handoff["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    if handoff["remediation_plan_digest"] != document_digest(remediation_plan):
        fail("remediation_plan_digest does not match the bound artifact", f"{path}.remediation_plan_digest")
    cluster_map = {item["cluster_id"]: item for item in remediation_plan["clusters"]}
    cluster_id = expect_stable_id(handoff["cluster_id"], f"{path}.cluster_id")
    if cluster_id not in cluster_map:
        fail("unknown remediation cluster", f"{path}.cluster_id")
    attempt = expect_int(handoff["attempt"], f"{path}.attempt", minimum=1)
    if attempt > cluster_map[cluster_id]["max_fix_attempts"]:
        fail("retest attempt exceeds the authorized fix/retest maximum", f"{path}.attempt")
    entries = [item for item in pr_manifest["entries"] if item["cluster_id"] == cluster_id and item["attempt"] == attempt]
    pr_records = [item for item in pr_results["results"] if item["cluster_id"] == cluster_id and item["attempt"] == attempt]
    if len(entries) != 1 or len(pr_records) != 1:
        fail("retest requires exactly one same-attempt PR entry and result", f"{path}.attempt")
    pr_entry, pr_result = entries[0], pr_records[0]
    if handoff["pr_entry_digest"] != document_digest(pr_entry) or handoff["pr_result_digest"] != document_digest(pr_result):
        fail("retest does not match its immutable same-attempt PR entry/result", path)
    if pr_result["pr_entry_digest"] != document_digest(pr_entry):
        fail("bound PR result does not match the same-attempt manifest entry", f"{path}.pr_result_digest")
    if pr_result["status"] not in {"created", "updated"} or not pr_result["verified"]:
        fail("retest requires a verified draft PR", f"{path}.cluster_id")
    cluster = cluster_map[cluster_id]
    source = expect_object(handoff["source"], f"{path}.source")
    expect_keys(
        source,
        f"{path}.source",
        required={"agent_id", "model", "reasoning_effort", "roles"},
    )
    expect_stable_id(source["agent_id"], f"{path}.source.agent_id")
    if source["roles"] != ["independent-retest"]:
        fail(
            "retest handoff source roles must contain only independent-retest",
            f"{path}.source.roles",
        )
    if source["model"] != "gpt-5.4-mini" or source["reasoning_effort"] != "low":
        fail(
            "independent retest requires gpt-5.4-mini with low reasoning",
            f"{path}.source",
        )
    if source["agent_id"] == pr_entry["fixer_agent_id"]:
        fail("independent retest agent must differ from the Fixer", f"{path}.source.agent_id")
    expect_stable_id(handoff["attempt_id"], f"{path}.attempt_id")
    observed_at = expect_string(handoff["observed_at"], f"{path}.observed_at")
    if not RFC3339_RE.fullmatch(observed_at):
        fail("expected an RFC 3339 timestamp", f"{path}.observed_at")
    status = expect_enum(handoff["status"], f"{path}.status", RETEST_STATUS_VALUES)
    target = expect_object(handoff["target"], f"{path}.target")
    expect_keys(
        target,
        f"{path}.target",
        required={"kind", "url"},
        optional={"command_source", "command_argv"},
    )
    target_kind = expect_enum(target["kind"], f"{path}.target.kind", {"preview", "local"})
    target_url = expect_url(target["url"], f"{path}.target.url")
    target_origin = canonical_http_origin(target_url, f"{path}.target.url")
    parsed_target = urlsplit(target_url)
    target_host = (parsed_target.hostname or "").casefold()
    try:
        target_is_loopback = ipaddress.ip_address(target_host).is_loopback
    except ValueError:
        target_is_loopback = target_host == "localhost"
    verification = plan["contract"]["remediation"]["verification"]
    if target_kind == "local":
        if not target_is_loopback:
            fail("local retest targets must use a loopback origin", f"{path}.target.url")
        if "command_source" not in target or "command_argv" not in target:
            fail("local retest targets require trusted command source and argv", f"{path}.target")
        expect_string(target["command_source"], f"{path}.target.command_source")
        expect_string_list(target["command_argv"], f"{path}.target.command_argv", nonempty=True)
        if (
            target["command_source"] != verification.get("trusted_start_source")
            or target["command_argv"] != verification.get("trusted_start_argv")
        ):
            fail("local retest command does not match the trusted run contract", f"{path}.target")
    else:
        if parsed_target.scheme.casefold() != "https":
            fail("preview retest targets must use HTTPS", f"{path}.target.url")
        if target_is_loopback:
            fail("preview retest targets must not use a loopback origin", f"{path}.target.url")
        if "command_source" in target or "command_argv" in target:
            fail("preview retest targets must not include a local command", f"{path}.target")
    capture_target_binding = CaptureTargetBinding(
        phase="retest",
        git_sha=pr_result["commit_sha"],
        allowed_origins=frozenset({target_origin}),
    )
    capture_mode = plan["contract"]["capture"]["screenshots"]
    capture_indexes: dict[str, dict[str, Any]] = {}
    for index, raw_capture_index in enumerate(
        expect_list(
            handoff.get("capture_indexes", []),
            f"{path}.capture_indexes",
            nonempty=capture_mode == "required",
        )
    ):
        capture_path = f"{path}.capture_indexes[{index}]"
        capture_index = validate_capture_index(
            raw_capture_index,
            capture_path,
            plan=plan,
            expected_phase="retest",
            target_binding=capture_target_binding,
        )
        if capture_index["case_id"] not in set(cluster["regression_case_ids"]):
            fail(
                "retest capture case must belong to the cluster regression scope",
                f"{capture_path}.case_id",
            )
        capture_digest = capture_index["content_digest"]
        if capture_digest in capture_indexes:
            fail("duplicate retest capture index", f"{capture_path}.content_digest")
        capture_indexes[capture_digest] = capture_index

    evidence = expect_list(handoff["evidence"], f"{path}.evidence", nonempty=True)
    evidence_ids = set()
    observed_capture_refs: set[tuple[str, str]] = set()
    for index, item in enumerate(evidence):
        evidence_path = f"{path}.evidence[{index}]"
        validated = validate_evidence(item, evidence_path)
        if validated["evidence_id"] in evidence_ids:
            fail("duplicate retest evidence", f"{path}.evidence[{index}].evidence_id")
        evidence_ids.add(validated["evidence_id"])
        capture_ref = validate_evidence_capture_reference(
            validated,
            capture_indexes,
            set(capture_indexes),
            evidence_path,
        )
        if capture_ref is not None:
            if capture_ref in observed_capture_refs:
                fail("a Playwright checkpoint may be bound to only one retest evidence record", evidence_path)
            observed_capture_refs.add(capture_ref)
    expected_capture_refs = {
        (capture_digest, capture["checkpoint_id"])
        for capture_digest, capture_index in capture_indexes.items()
        for capture in capture_index["captures"]
        if capture["status"] == "succeeded"
    }
    if observed_capture_refs != expected_capture_refs:
        fail(
            "retest screenshot evidence must bind every successful Playwright checkpoint",
            f"{path}.evidence",
        )
    if capture_mode == "required" and not expected_capture_refs and status != "blocked":
        fail("a screenshot-required retest without a successful capture must be blocked", path)
    expected_criteria = {item["criterion_ref"] for item in cluster["acceptance_criteria"]}
    seen_criteria = set()
    criterion_statuses = []
    for index, raw in enumerate(expect_list(handoff["acceptance_criteria"], f"{path}.acceptance_criteria")):
        item_path = f"{path}.acceptance_criteria[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"criterion_ref", "status", "observed", "evidence_ids"})
        criterion_ref = expect_string(item["criterion_ref"], f"{item_path}.criterion_ref")
        if criterion_ref in seen_criteria:
            fail("duplicate acceptance criterion result", f"{item_path}.criterion_ref")
        seen_criteria.add(criterion_ref)
        criterion_statuses.append(expect_enum(item["status"], f"{item_path}.status", RETEST_STATUS_VALUES))
        expect_string(item["observed"], f"{item_path}.observed")
        item_evidence = expect_id_list(item["evidence_ids"], f"{item_path}.evidence_ids", nonempty=True)
        if set(item_evidence) - evidence_ids:
            fail("acceptance criterion references unknown retest evidence", f"{item_path}.evidence_ids")
    if seen_criteria != expected_criteria:
        fail("retest must cover every cluster acceptance criterion exactly once", f"{path}.acceptance_criteria")
    adjacent_ids = set()
    adjacent_statuses = []
    for index, raw in enumerate(expect_list(handoff["adjacent_regression"], f"{path}.adjacent_regression")):
        item_path = f"{path}.adjacent_regression[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(item, item_path, required={"case_id", "status", "observed", "evidence_ids"})
        case_id = expect_stable_id(item["case_id"], f"{item_path}.case_id")
        if case_id in adjacent_ids:
            fail("duplicate adjacent regression result", f"{item_path}.case_id")
        adjacent_ids.add(case_id)
        adjacent_statuses.append(expect_enum(item["status"], f"{item_path}.status", RETEST_STATUS_VALUES))
        expect_string(item["observed"], f"{item_path}.observed")
        item_evidence = expect_id_list(item["evidence_ids"], f"{item_path}.evidence_ids", nonempty=True)
        if set(item_evidence) - evidence_ids:
            fail("adjacent regression references unknown retest evidence", f"{item_path}.evidence_ids")
    if adjacent_ids != set(cluster["regression_case_ids"]):
        fail("retest must cover every planned adjacent regression case", f"{path}.adjacent_regression")
    derived = "fail" if "fail" in criterion_statuses + adjacent_statuses else (
        "blocked" if "blocked" in criterion_statuses + adjacent_statuses else "pass"
    )
    if status != derived:
        fail("retest status does not match acceptance and regression results", f"{path}.status")
    blockers = expect_string_list(handoff["blockers"], f"{path}.blockers")
    if status == "pass" and blockers:
        fail("passing retests must not contain blockers", f"{path}.blockers")
    if status == "blocked" and not blockers:
        fail("blocked retests require blockers", f"{path}.blockers")
    artifact_files_required = bool(expected_capture_refs) or (
        capture_mode == "required" and status != "blocked"
    )
    if artifact_files_required and artifacts_root is None:
        fail(
            "retest screenshot evidence requires an artifacts root for PNG and sidecar verification",
            path,
        )
    if artifacts_root is not None:
        validate_retest_capture_files(handoff, plan, artifacts_root, path)
    if has_secret(handoff):
        fail("retest handoff contains a secret-like value", path)
    return handoff


def load_retest_handoffs(
    directory: Path,
    plan: dict[str, Any],
    remediation_plan: dict[str, Any],
    pr_manifest: dict[str, Any],
    pr_results: dict[str, Any],
    *,
    artifacts_root: Path | None = None,
    fix_handoffs: list[tuple[str, dict[str, Any]]] | None = None,
) -> list[dict[str, Any]]:
    if not directory.is_dir():
        raise HarnessError(
            EXIT_VALIDATION,
            "RETEST_HANDOFF_DIRECTORY_MISSING",
            f"not a directory: {directory}",
        )
    values = []
    resolved_artifacts_root = artifacts_root if artifacts_root is not None else directory.parent
    seen: set[tuple[str, int]] = set()
    for path in sorted(directory.glob("*.json")):
        handoff = validate_retest_handoff(
            read_json(path),
            plan,
            remediation_plan,
            pr_manifest,
            pr_results,
            f"{path.name}:$",
            artifacts_root=resolved_artifacts_root,
        )
        attempt_key = (handoff["cluster_id"], handoff["attempt"])
        if attempt_key in seen:
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "DUPLICATE_RETEST_HANDOFF",
                f"multiple retest handoffs for {handoff['cluster_id']} attempt {handoff['attempt']}",
            )
        seen.add(attempt_key)
        values.append(handoff)
    values.sort(key=lambda item: (item["cluster_id"], item["attempt"]))
    for cluster_id in sorted({item["cluster_id"] for item in values}):
        attempts = [item for item in values if item["cluster_id"] == cluster_id]
        if any(item["status"] == "pass" for item in attempts[:-1]):
            raise HarnessError(
                EXIT_MERGE_CONFLICT,
                "RETEST_AFTER_SUCCESS",
                f"retest attempts for {cluster_id} continued after a pass",
            )
    if fix_handoffs is not None:
        validate_retry_lifecycle(remediation_plan, fix_handoffs, values, "retest-handoffs:$")
    elif any(item["attempt"] > 1 for item in values):
        fail("retry retests require fix handoff history", "retest-handoffs:$")
    return values


def build_decision_queue(
    remediation_plan: dict[str, Any],
    fix_handoffs: list[tuple[str, dict[str, Any]]] | None = None,
    retest_handoffs: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    decisions = list(remediation_plan["decisions"])
    cluster_map = {item["cluster_id"]: item for item in remediation_plan["clusters"]}

    def add_cluster_decision(cluster_id: str, blocker: str) -> None:
        cluster = cluster_map[cluster_id]
        finding = {
            "finding_key": cluster["finding_keys"][0],
            "title": cluster["title"],
            "evidence": cluster["evidence"],
        }
        decisions.append(remediation_decision(blocker, finding, cluster["tracking_keys"][0]))

    if fix_handoffs:
        for cluster_id, handoff in latest_fix_handoffs(fix_handoffs).items():
            cluster = cluster_map[cluster_id]
            if handoff["status"] != "fixed" and handoff["attempt"] >= cluster["max_fix_attempts"]:
                add_cluster_decision(cluster_id, "fix-attempts-exhausted")
            elif handoff["status"] == "held":
                recognized = next(
                    (blocker for blocker in handoff["blockers"] if blocker in DECISION_BLOCKERS),
                    "architectural-risk",
                )
                add_cluster_decision(cluster_id, recognized)
    if retest_handoffs:
        latest_retests: dict[str, dict[str, Any]] = {}
        for handoff in sorted(retest_handoffs, key=lambda item: (item["cluster_id"], item["attempt"])):
            latest_retests[handoff["cluster_id"]] = handoff
        for cluster_id, handoff in latest_retests.items():
            cluster = cluster_map[cluster_id]
            if handoff["status"] == "blocked":
                add_cluster_decision(cluster_id, "verification-target-unavailable")
            elif handoff["status"] == "fail" and handoff["attempt"] >= cluster["max_fix_attempts"]:
                add_cluster_decision(cluster_id, "fix-attempts-exhausted")

    decisions = sorted(
        {item["decision_id"]: item for item in decisions}.values(),
        key=lambda item: item["decision_id"],
    )
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "decision-queue",
            "run_id": remediation_plan["run_id"],
            "remediation_plan_digest": document_digest(remediation_plan),
            "fix_handoffs_digest": document_digest([value for _, value in sorted(fix_handoffs or [])]),
            "retest_handoffs_digest": document_digest(retest_handoffs or []),
            "batch_size": 3,
            "decisions": decisions,
        }
    )


def validate_decision_results(value: Any, decision_queue: dict[str, Any], path: str = "$") -> dict[str, Any]:
    results = validate_top(value, "decision-results", path, required={"decision_queue_digest", "answers"})
    if results["run_id"] != decision_queue["run_id"] or results["decision_queue_digest"] != document_digest(decision_queue):
        fail("decision results are bound to a different queue", f"{path}.decision_queue_digest")
    decision_map = {item["decision_id"]: item for item in decision_queue["decisions"]}
    seen = set()
    for index, raw in enumerate(expect_list(results["answers"], f"{path}.answers")):
        item_path = f"{path}.answers[{index}]"
        answer = expect_object(raw, item_path)
        expect_keys(answer, item_path, required={"decision_id", "selected_option"})
        decision_id = expect_string(answer["decision_id"], f"{item_path}.decision_id")
        if decision_id in seen or decision_id not in decision_map:
            fail("unknown or duplicate decision answer", f"{item_path}.decision_id")
        seen.add(decision_id)
        selected = expect_string(answer["selected_option"], f"{item_path}.selected_option")
        allowed = {option["option_id"] for option in decision_map[decision_id]["options"]}
        if selected not in allowed:
            fail("selected option is not available for this decision", f"{item_path}.selected_option")
    return results


def validate_resolution_results(
    value: Any,
    plan: dict[str, Any],
    remediation_plan: dict[str, Any],
    pr_results: dict[str, Any],
    retest_handoffs: list[dict[str, Any]],
    path: str = "$",
) -> dict[str, Any]:
    results = validate_top(
        value,
        "resolution-results",
        path,
        required={"remediation_plan_digest", "pr_results_digest", "clusters"},
    )
    if results["run_id"] != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    if results["remediation_plan_digest"] != document_digest(remediation_plan) or results["pr_results_digest"] != document_digest(pr_results):
        fail("resolution results are bound to different remediation artifacts", path)
    retest_map: dict[str, dict[str, Any]] = {}
    for handoff in sorted(retest_handoffs, key=lambda item: (item["cluster_id"], item["attempt"])):
        retest_map[handoff["cluster_id"]] = handoff
    pr_map: dict[str, dict[str, Any]] = {}
    for item in sorted(pr_results["results"], key=lambda row: (row["cluster_id"], row["attempt"])):
        pr_map[item["cluster_id"]] = item
    expected_clusters = {item["cluster_id"] for item in remediation_plan["clusters"]}
    seen = set()
    for index, raw in enumerate(expect_list(results["clusters"], f"{path}.clusters")):
        item_path = f"{path}.clusters[{index}]"
        item = expect_object(raw, item_path)
        expect_keys(
            item,
            item_path,
            required={
                "cluster_id", "status", "pr_ready", "provider_state", "provider_state_verified",
                "tracker_links_verified",
                "ticket_state", "provider_readback_evidence", "verification_summary",
            },
            optional={"pr_url"},
        )
        cluster_id = expect_stable_id(item["cluster_id"], f"{item_path}.cluster_id")
        if cluster_id in seen or cluster_id not in expected_clusters:
            fail("unknown or duplicate resolution cluster", f"{item_path}.cluster_id")
        seen.add(cluster_id)
        status = expect_enum(item["status"], f"{item_path}.status", {"ready-for-review", "draft", "held", "failed"})
        pr_ready = expect_bool(item["pr_ready"], f"{item_path}.pr_ready")
        provider_state = expect_enum(
            item["provider_state"], f"{item_path}.provider_state", {"draft", "ready", "none"}
        )
        provider_state_verified = expect_bool(
            item["provider_state_verified"], f"{item_path}.provider_state_verified"
        )
        if provider_state_verified != (provider_state in {"draft", "ready"}):
            fail("provider PR state verification is inconsistent", f"{item_path}.provider_state_verified")
        if pr_ready != (provider_state == "ready" and provider_state_verified):
            fail("pr_ready requires verified provider state ready", f"{item_path}.pr_ready")
        links_verified = expect_bool(item["tracker_links_verified"], f"{item_path}.tracker_links_verified")
        expect_enum(item["ticket_state"], f"{item_path}.ticket_state", {"open"})
        expect_string(item["provider_readback_evidence"], f"{item_path}.provider_readback_evidence")
        expect_string(item["verification_summary"], f"{item_path}.verification_summary")
        recorded_pr_url = (pr_map.get(cluster_id) or {}).get("url")
        if "pr_url" in item:
            expect_url(item["pr_url"], f"{item_path}.pr_url")
            if item["pr_url"] != recorded_pr_url:
                fail("resolution PR URL does not match recorded PR result", f"{item_path}.pr_url")
        elif status in {"ready-for-review", "draft"} or recorded_pr_url:
            fail("a resolution with a recorded PR requires its exact URL", f"{item_path}.pr_url")
        if status == "ready-for-review":
            pr_result = pr_map.get(cluster_id) or {}
            if (
                not pr_ready
                or not links_verified
                or pr_result.get("status") not in {"created", "updated"}
                or pr_result.get("verified") is not True
                or (retest_map.get(cluster_id) or {}).get("status") != "pass"
            ):
                fail("ready resolution requires PR readiness, verified ticket links, and passing browser retest", item_path)
        elif pr_ready:
            fail("only ready-for-review resolutions may mark a PR ready", f"{item_path}.pr_ready")
        elif status == "draft" and (provider_state != "draft" or not provider_state_verified):
            fail("draft resolutions require verified provider draft state", item_path)
    if seen != expected_clusters:
        fail("resolution results must contain every remediation cluster", f"{path}.clusters")
    return results
