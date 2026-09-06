"""Authorized fix, commit, PR, retest, and resolution contracts."""
from __future__ import annotations

import re
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable
from urllib.parse import unquote, urlsplit

from ..core import (
    EXIT_TICKET_CONFLICT,
    EXIT_VALIDATION,
    FIX_STATUS_VALUES,
    GIT_SHA_RE,
    HarnessError,
    PR_STATUS_VALUES,
    PR_TEMPLATE_VERSION,
    SCHEMA_VERSION,
    canonical_json,
    canonical_text,
    digest,
    document_digest,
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
    read_json,
    seal_artifact,
    validate_top,
    verify_artifact_seal,
)
from ..execution.ledger import validate_ledger
from .support import latest_fix_handoffs, remediation_decision, validate_retry_lifecycle
from .retest import (
    build_decision_queue,
    load_retest_handoffs,
    validate_decision_results,
    validate_resolution_results,
    validate_retest_handoff,
)
from ..tickets.manifest import validate_manifest
from ..tickets.action_review import (
    selected_actions_by_tracking,
    validate_action_authority,
    validate_selected_ticket_results,
)
from ..tickets.ticket_action import ticket_action_digests_by_tracking
from ..tickets.tracking import effective_ticket_operation, validate_ticket_results

__all__ = [
    "build_remediation_plan",
    "latest_fix_handoffs",
    "load_fix_handoffs",
    "remediation_decision",
    "validate_commit_results",
    "validate_fix_handoff",
    "validate_remediation_plan",
    "validate_retry_lifecycle",
]


def build_remediation_plan(
    plan: dict[str, Any],
    ledger: dict[str, Any],
    manifest: dict[str, Any],
    results: dict[str, Any] | None,
    scan: dict[str, Any] | None = None,
    *,
    action_review: dict[str, Any] | None = None,
    action_selection: dict[str, Any] | None = None,
) -> dict[str, Any]:
    validate_ledger(ledger, plan, "ledger:$")
    validate_manifest(manifest, plan, ledger, scan, "manifest:$")
    validated_review, validated_selection = validate_action_authority(
        action_review,
        action_selection,
        plan=plan,
        ledger=ledger,
        manifest=manifest,
        scan=scan,
        path="remediation-plan:$.action_authority",
    )
    remediation = plan["contract"]["remediation"]
    if remediation["mode"] == "auto" and validated_selection is None:
        fail(
            "authorized remediation requires the current developer action review and selection",
            "remediation-plan:$.action_authority",
        )
    if results is not None:
        validate_ticket_results(
            results, plan["run_id"], "ticket-results:$",
            expected_manifest_digest=document_digest(manifest), manifest=manifest,
            authorized_actions=(
                selected_actions_by_tracking(validated_selection)
                if validated_selection is not None else None
            ),
            authorized_ticket_action_digests=(
                ticket_action_digests_by_tracking(
                    plan, ledger, manifest, validated_review, validated_selection, scan
                )
                if validated_selection is not None else None
            ),
        )
    selected_fix_keys = {
        item["tracking_key"]
        for item in (validated_selection or {}).get("bindings", [])
        if item["action"] == "FIX"
    }
    if remediation["mode"] == "auto" and not selected_fix_keys:
        fail(
            "remediation requires at least one selected FIX action",
            "remediation-plan:$.action_authority",
        )
    if validated_selection is not None:
        validate_selected_ticket_results(validated_selection, results)
    result_map = {item["tracking_key"]: item for item in (results or {}).get("results", [])}
    entry_map = {item["finding_key"]: item for item in manifest["entries"]}
    clusters: dict[str, dict[str, Any]] = {}
    decisions: list[dict[str, Any]] = []
    if remediation["mode"] == "auto":
        for finding in ledger["findings"]:
            entry = entry_map[finding["finding_key"]]
            tracking = entry["tracking_key"]
            if tracking not in selected_fix_keys:
                continue
            result = result_map.get(tracking)
            effective_operation = effective_ticket_operation(
                entry,
                manifest,
                "FIX",
                "remediation-plan:$.clusters",
            )
            blockers: list[str] = []
            triage = finding.get("triage") or {}
            if (entry.get("decision_card") or {}).get("blocker") == "capture-failed":
                blockers.append("capture-failed")
            elif (
                effective_operation == "create"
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
                effective_operation not in {"create", "reuse"}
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
            **(
                {
                    "action_review_digest": document_digest(validated_review),
                    "action_selection_digest": document_digest(validated_selection),
                }
                if validated_selection is not None
                else {}
            ),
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
    *,
    action_review: dict[str, Any] | None = None,
    action_selection: dict[str, Any] | None = None,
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
        optional={"action_review_digest", "action_selection_digest"},
    )
    if artifact.get("schema_version") != SCHEMA_VERSION:
        fail(
            f"schema_version must be {SCHEMA_VERSION}; start new browser QA from the current template",
            f"{path}.schema_version",
        )
    if artifact.get("kind") != "remediation-plan":
        fail(f"expected a {SCHEMA_VERSION} remediation-plan", path)
    if artifact.get("run_id") != plan["run_id"]:
        fail("run_id does not match plan", f"{path}.run_id")
    binding_fields = {"action_review_digest", "action_selection_digest"} & set(artifact)
    if len(binding_fields) == 1:
        fail("remediation action authority digests must be supplied together", path)
    if binding_fields and (action_review is None or action_selection is None):
        fail("action-bound remediation validation requires its review and selection", path)
    verify_artifact_seal(artifact, path)
    expected = build_remediation_plan(
        plan,
        ledger,
        manifest,
        results,
        scan,
        action_review=action_review,
        action_selection=action_selection,
    )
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
