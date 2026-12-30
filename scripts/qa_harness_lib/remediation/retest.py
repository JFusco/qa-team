"""Remediation retest, decision, and resolution contracts."""
from __future__ import annotations

import ipaddress
from pathlib import Path, PurePosixPath
from typing import Any

from ..planning.model_policy import model_for_role, validate_source_runtime
from urllib.parse import urlsplit

from ..execution.capture import (
    CaptureTargetBinding,
    canonical_http_origin,
    validate_capture_index,
    validate_capture_index_files,
    validate_evidence_capture_reference,
)
from ..core import (
    DECISION_BLOCKERS,
    EXIT_MERGE_CONFLICT,
    EXIT_VALIDATION,
    HarnessError,
    RETEST_STATUS_VALUES,
    RFC3339_RE,
    SCHEMA_VERSION,
    document_digest,
    expect_bool,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    expect_url,
    fail,
    has_secret,
    read_json,
    seal_artifact,
    validate_evidence,
    validate_top,
)
from .support import latest_fix_handoffs, remediation_decision, validate_retry_lifecycle

__all__ = [
    "build_decision_queue",
    "load_retest_handoffs",
    "validate_decision_results",
    "validate_resolution_results",
    "validate_retest_capture_files",
    "validate_retest_handoff",
]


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
        optional={"runtime"},
    )
    expect_stable_id(source["agent_id"], f"{path}.source.agent_id")
    if source["roles"] != ["independent-retest"]:
        fail(
            "retest handoff source roles must contain only independent-retest",
            f"{path}.source.roles",
        )
    if source["model"] != "gpt-6-luna" or source["reasoning_effort"] != "high":
        fail(
            "independent retest requires gpt-6-luna with high reasoning",
            f"{path}.source",
        )
    if source["agent_id"] == pr_entry["fixer_agent_id"]:
        fail("independent retest agent must differ from the Fixer", f"{path}.source.agent_id")
    validate_source_runtime(source, f"{path}.source", model_for_role("retest"))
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
                "provider_readback_evidence", "verification_summary",
            },
            optional={"pr_url", "tracker_links_verified", "ticket_state"},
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
        cluster = next(row for row in remediation_plan["clusters"] if row["cluster_id"] == cluster_id)
        linked_tickets = bool(cluster.get("tickets"))
        links_verified = expect_bool(item.get("tracker_links_verified", not linked_tickets), f"{item_path}.tracker_links_verified")
        if "ticket_state" in item:
            expect_enum(item["ticket_state"], f"{item_path}.ticket_state", {"open", "not-applicable"})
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
                or (linked_tickets and not links_verified)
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
