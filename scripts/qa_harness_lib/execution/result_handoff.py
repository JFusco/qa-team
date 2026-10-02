"""Deterministic, complete human handoff projected from accepted run artifacts."""
from __future__ import annotations

from collections import Counter
from typing import Any, Literal, TypedDict
import json

from ..core import SEVERITY_RANK, fail
from ..planning.intake import blocking_intake_questions

Readiness = Literal["ready", "needs-info", "not-applicable"]


class FindingDisposition(TypedDict):
    finding_id: str
    title: str
    severity: str
    disposition: str
    actual: list[str]
    expected: list[str]
    reproduction: dict[str, Any]
    evidence: list[dict[str, Any]]
    source_agents: list[str]
    case_ids: list[str]
    ticket_readiness: Readiness
    reason_codes: list[str]
    ticket_draft: dict[str, Any] | None
    delivery: dict[str, Any]


def _coverage(plan: dict[str, Any], ledger: dict[str, Any]) -> dict[str, Any]:
    gates = blocking_intake_questions(plan["contract"]["intake"])
    rows = []
    for entry in sorted(ledger["coverage"], key=lambda row: row["case"]["case_id"]):
        case = entry["case"]
        questions = sorted(set(gates["cases"].get(case["case_id"], []))
                           | set(gates["roles"].get(case["owner"], []))
                           | set(gates["scopes"].get(case["scope_id"], [])))
        reasons = [f"Open intake question: {qid}" for qid in questions]
        reasons += [f"Missing evidence: {kind}" for kind in entry["evidence_gaps"]]
        reasons += [f"Incomplete checkpoint: {key}" for key in entry["checkpoint_gaps"]]
        checkpoints = [result for execution in entry["executions"] for result in execution["checkpoint_results"]]
        reasons += [f"Checkpoint {row['checkpoint_id']}: {row['status']}"
                    for row in checkpoints if row["status"] in {"fail", "blocked", "needs-product-decision"}]
        if not entry["executions"]:
            reasons.append("No accepted execution records")
        rows.append({
            "case_id": case["case_id"], "status": entry["disposition"],
            "tested": bool(entry["executions"]), "reason_codes": sorted(set(reasons)),
            "question_ids": questions,
            "attempt_ids": sorted(row["attempt_id"] for row in entry["executions"]),
            "checkpoint_results": checkpoints,
        })
    counts = Counter(row["status"] for row in rows)
    return {"total": len(rows), "tested": sum(row["tested"] for row in rows),
            "passed": counts["pass"], "failed": counts["fail"],
            "blocked": counts["blocked"] + counts["needs-product-decision"], "omitted": counts["not-run"], "cases": rows}


def build_result_handoff(
    plan: dict[str, Any], ledger: dict[str, Any], readiness: list[dict[str, Any]],
) -> dict[str, Any]:
    """Require a one-to-one disposition for every accepted finding.

    Readiness is derived upstream from canonical manifest/provider metadata, never
    inferred from a title, screenshot, selection, or absence of a delivery error.
    """
    keys = [row["finding_key"] for row in ledger["findings"]]
    readiness_keys = [row["finding_key"] for row in readiness]
    if len(set(keys)) != len(keys) or len(set(readiness_keys)) != len(readiness_keys) or set(keys) != set(readiness_keys):
        fail("every accepted finding requires exactly one readiness disposition", "result-handoff")
    by_key = {row["finding_key"]: row for row in readiness}
    findings: list[FindingDisposition] = []
    for finding in ledger["findings"]:
        row = by_key[finding["finding_key"]]
        status = row["ticket_readiness"]
        if status not in {"ready", "needs-info", "not-applicable"}:
            fail("unknown ticket readiness", "result-handoff.ticket_readiness")
        draft = row.get("ticket_draft")
        reasons = sorted(set(row["reason_codes"]))
        if status == "ready" and (not draft or not draft.get("destination") or not draft.get("body")):
            fail("a ready ticket requires a complete destination-bound draft", "result-handoff.ticket_draft")
        if status != "ready" and not reasons:
            fail("non-ready finding requires an explicit reason", "result-handoff.reason_codes")
        triage = finding.get("triage") or {}
        findings.append({
            "finding_id": finding["finding_key"], "title": finding["title"],
            "severity": triage.get("severity", (finding.get("severity_proposals") or ["unclassified"])[0]),
            "disposition": triage.get("disposition", "unreviewed"),
            "actual": finding["actual_observations"], "expected": finding["expected_observations"],
            "reproduction": finding["primary_reproduction"], "evidence": finding["evidence"],
            "source_agents": finding["source_agents"], "case_ids": finding["case_ids"],
            "ticket_readiness": status, "reason_codes": reasons, "ticket_draft": draft,
            "delivery": row["delivery"],
        })
    findings.sort(key=lambda row: (SEVERITY_RANK.get(row["severity"], 999), row["finding_id"]))
    report: dict[str, Any] = {
        "coverage": _coverage(plan, ledger), "issues_found": findings,
        "tickets_ready_to_cut": [
            row
            for row in findings
            if row["ticket_readiness"] == "ready"
            and row["delivery"]["status"] == "not-created"
        ],
        "findings_not_ready": [row for row in findings if row["ticket_readiness"] != "ready"],
        "ticket_delivery": [{"finding_id": row["finding_id"], **row["delivery"]} for row in findings],
    }
    report["markdown"] = render_result_handoff(report)
    return report


def _text(value: Any) -> str:
    if isinstance(value, (dict, list)):
        value = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "\\|").replace("\n", " ")


def _screenshot_delivery(deliveries: list[dict[str, Any]]) -> list[str]:
    lines = []
    for delivery in deliveries:
        selected = delivery.get("requested_screenshots", [])
        if not selected:
            continue
        receipts = {
            row["evidence_id"]: row for row in
            delivery.get("github_attachment_receipts", []) + delivery.get("jira_attachment_receipts", [])
        }
        lines += ["", f"Screenshots for {_text(delivery['finding_id'])}:", "",
                  "| Evidence | Filename | Caption | SHA-256 | Verification | Saved image |",
                  "| --- | --- | --- | --- | --- | --- |"]
        for image in selected:
            receipt = receipts.get(image["evidence_id"], {})
            saved = receipt.get("asset_url") or receipt.get("attachment_id", "Not verified")
            values = [image[key] for key in ("evidence_id", "filename", "caption", "sha256")]
            values += [receipt.get("verification", "Missing or unverified"), saved]
            lines.append("| " + " | ".join(_text(value) for value in values) + " |")
    return lines


def render_result_handoff(report: dict[str, Any]) -> str:
    coverage = report["coverage"]
    lines = ["## Coverage", "", ", ".join(f"{name}: {coverage[name]}" for name in
             ("tested", "passed", "failed", "blocked", "omitted")), "", "| Case | Outcome | Reasons |", "| --- | --- | --- |"]
    for row in coverage["cases"]:
        lines.append(f"| {_text((row.get('source_run_id', '') + '/' if row.get('source_run_id') else '') + row['case_id'])} | {_text(row['status'])} | {_text('; '.join(row['reason_codes']) or 'Accepted execution')} |")
    lines += ["", "## Issues found", ""]
    if not report["issues_found"]:
        lines.append("No issues found in accepted results.")
    for row in report["issues_found"]:
        lines += [f"### {_text(row['finding_id'])}: {_text(row['title'])}", "",
                  f"Severity: {_text(row['severity'])}; disposition: {_text(row['disposition'])}.", "",
                  f"Actual: {_text('; '.join(row['actual']))}", "", f"Expected: {_text('; '.join(row['expected']))}", "",
                  f"Preconditions: {_text('; '.join(row['reproduction']['preconditions']))}", ""]
        lines += [f"{index}. {_text(step.get('action', step) if isinstance(step, dict) else step)}" for index, step in enumerate(row["reproduction"]["steps"], 1)]
        lines += ["", "Evidence:", ""]
        for evidence in row["evidence"]:
            lines.append(f"- {_text(evidence['evidence_id'])} ({_text(evidence['kind'])}): "
                         f"{_text(evidence.get('summary', evidence.get('path', 'Accepted artifact reference')))}")
        lines.append("")
    lines += ["## Tickets ready to cut", ""]
    if not report["tickets_ready_to_cut"]:
        lines.append("No tickets ready to cut. " + ("See the reasons below." if report["findings_not_ready"] else "No undelivered ready findings require tickets; see Ticket delivery."))
    for row in report["tickets_ready_to_cut"]:
        draft = row["ticket_draft"]
        lines += [f"### {_text(row['finding_id'])}", "", f"Destination: {_text(draft['destination'])}", "",
                  f"Title: {_text(draft.get('title', row['title']))}", "",
                  "Metadata: " + _text(json.dumps({k: draft[k] for k in ('labels', 'fields', 'metadata') if k in draft}, sort_keys=True)), "",
                  str(draft["body"]), ""]
    lines += ["## Findings not ready", ""]
    lines += [f"- {_text(row['finding_id'])}: {_text(row['ticket_readiness'])} — {_text('; '.join(row['reason_codes']))}"
              for row in report["findings_not_ready"]] or ["None."]
    lines += ["", "## Ticket delivery", ""]
    for row in report["ticket_delivery"]:
        detail = (
            f" — {_text(row['external_id'])}: {_text(row['url'])}"
            if row.get("url")
            else ""
        )
        if row.get("message"):
            detail += f" — {_text(row['message'])}"
        provider_status = row.get("provider_status")
        if provider_status and provider_status != row["status"]:
            detail += f" — provider outcome: {_text(provider_status)}"
        lines.append(
            f"- {_text(row['finding_id'])}: {_text(row['status'])}{detail}"
        )
    if not report["ticket_delivery"]:
        lines.append("No tickets created.")
    lines += _screenshot_delivery(report["ticket_delivery"])
    return "\n".join(lines) + "\n"


def render_final_report(report: dict[str, Any]) -> str:
    """Project the sealed run outcome and existing five-section handoff for people."""
    lines = [
        "# QA final report", "",
        f"Run: `{report['run_id']}`",
        f"Verdict: **{report['verdict']}**",
        f"Completion: **{report['completion_status']}**",
        f"Product: {report['product_verdict']}",
        f"QA orchestration: {report['qa_orchestration_status']}",
    ]
    reasons = report.get("incomplete_reasons") or []
    if reasons:
        lines += ["", "Incomplete reasons:"]
        lines += [f"- {_text(reason)}" for reason in reasons]
    return "\n".join(lines) + "\n\n" + report["result_handoff"]["markdown"]
