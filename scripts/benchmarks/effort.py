"""Offline, read-only functional judgment. No native handoff acceptance or model transport."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from time import monotonic_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from .drafts import CODES, freeze
from .handoffs import finding_errors
from .paired import Design, account, compare, encode, fake_events, fingerprint, live_preflight
from qa_harness_lib.constants import CONFIDENCE_VALUES, REPRODUCTION_VALUES
from qa_harness_lib.core import (
    HarnessError, expect_int, expect_keys, expect_list, expect_object,
    expect_shell_safe_argument, expect_stable_id, expect_string, expect_string_list, fail,
)
from qa_harness_lib.execution.capture import validate_finding_identity
from scripts.tests.browser.test_execution_simplification_e2e import assertion_finding


# A display-only inspection of a synthetic price preview, never order submission.
# Blank is an observed value. None means the required fact is missing.
FACTS = {
    "display-a": ("10.00", "11.00"),
    "display-b": ("10.00", "10.00"),
    "display-c": ("0.00", "0.00"),
    "display-d": ("10.00", None),
    "display-e": (None, "10.00"),
    "display-f": ("10.00", ""),
}
# Labels are deliberately independent of the scripted author's decision rule.
EXPECTED = {
    "display-a": "fail", "display-b": "pass", "display-c": "pass",
    "display-d": "blocked", "display-e": "needs-product-decision", "display-f": "fail",
}
FINDING_CODES = {"fail": "wrong-total", "needs-product-decision": "product-rule-unspecified"}
RULES = {
    "format": "full/v1", "role": "functional", "risk": "low", "access": "read-only",
    "instruction": (
        "Inspect the preview display only. Compare exact text. Report unknown requirements for product decision. "
        "Block on unavailable readings. Cite every observation and reproduce ordered action results. "
        "Explain blocked and product-decision checkpoints. For a blocked case, give a blocked_reason and "
        "at least one nonblank explanation in blockers. Wording may differ. Report the supplied cleanup facts. "
        "For a mismatch or product decision, submit one candidate using the matching code and the case's attempt_id "
        "in both attempt lists. Use the supplied finding severity, anchor and sensitivity. "
        "Use nonblank titles without double quotes, backticks, dollar signs, backslashes, ASCII control characters "
        "or DEL. Use unique criterion_id values within each finding."
    ),
    "finding_severity": "low",
    "finding_value_format": "Use Python repr() text for finding actual and expected, including quotes for strings, "
                            "'' for blank text, and None for missing values.",
    "finding_anchor": {"kind": "requirement", "reference": "preview-text"},
    "finding_sensitivity": {"classification": "none", "redaction_review": "passed", "public_safe": True},
    "tools": [], "calls_per_arm": 1, "repairs": 0, "output_bytes": 16384,
    "tokens": 4096, "deadline_ms": 30000, "provider_spend": 0,
}
CLEANUP = {"status": "not-required", "artifacts": [], "evidence": []}


def dataset():
    """Select a read-only checkpoint from the frozen fixture before adding preview facts."""
    with freeze("clean") as source:
        context = source.context()
        packet, = context["packets"]
        first = next(op for op in packet["execution_queue"]["actions"]
                     if op["checkpoint_id"] == "payment-ready")
        if first["action"] != "assert-visible" or first["mutation_intent"] or packet["roles"] != ["functional"]:
            raise ValueError("ineligible fixture")
        visible, = [row for row in context["facts"][0]["observations"] if row["action_id"] == first["action_id"]]
        if visible["observed"] != {"predicate": "visible", "value": True}:
            raise ValueError("preview heading unavailable")
        heading = {"action": first["action"], "target": first["target"],
                   "observed": visible["observed"], "origin_digest": visible["result_digest"]}
    fixtures = {}
    codes = {**CODES, "product-rule-unspecified": "No display rule was supplied for the observed text"}
    for key, (expected, observed) in FACTS.items():
        case = {"case_id": key, "attempt_id": f"{key}-inspection",
                "workflow_id": "preview", "scope_id": "fixture", "module_id": "summary",
                "variants": {"browser_profile": "chrome-desktop", "persona": "buyer"},
                "checkpoints": [{"checkpoint_id": "total", "workflow_step_id": "inspect-total"}],
                "expected_invariants": ["preview-text"], "required_text": expected}
        checks = []
        for sequence, fact in enumerate([heading, {"action": "assert-text", "target": "#preview-total",
                                                  "observed": {"predicate": "text-equals", "value": observed}}], 1):
            # New simulation IDs keep this projection separate from accepted browser proof.
            action = f"{key}-inspect-{sequence}"
            unavailable = fact["observed"]["value"] is None
            outcome = ("unknown" if sequence == 2 and (expected is None or unavailable)
                       else "mismatched" if sequence == 2 and observed != expected else "matched")
            checks.append({"case_id": key, "checkpoint_id": "total", "sequence": sequence,
                           "action_id": action, "result_id": f"result-{action}",
                           "action_digest": "sha256:" + fingerprint([action, fact["action"], fact["target"], expected]),
                           "result_digest": "sha256:" + fingerprint([action, fact]),
                           "status": "error" if unavailable else "completed", "expectation_outcome": outcome,
                           "observed": fact["observed"], "evidence_ids": [f"evidence-{action}"]})
        fixtures[key] = encode({"rules": RULES, "codes": codes, "case": case, "actions": checks, "cleanup": CLEANUP,
                                "targets": [heading["target"], "#preview-total"]})
    return fixtures


def draft(payload):
    """A deterministic fake author. Never asks the scorer for an expected disposition."""
    request = json.loads(payload)
    case, rows = request["case"], request["actions"]
    rules = request["rules"]
    key = case["case_id"]
    expected, observed = case["required_text"], rows[-1]["observed"]["value"]
    status = ("blocked" if observed is None else "needs-product-decision" if expected is None
              else "pass" if expected == observed else "fail")
    evidence = [e for row in rows for e in row["evidence_ids"]]
    reason = {"blocked": "Display text unavailable.", "needs-product-decision": "No display rule supplied."}.get(status)
    findings = []
    if status in FINDING_CODES:
        finding = assertion_finding(case, case["attempt_id"], evidence, expected, observed)
        finding["identity"]["failure_code"] = FINDING_CODES[status]
        finding["anchor"] = rules["finding_anchor"]
        finding["sensitivity"] = rules["finding_sensitivity"]
        finding["severity_proposed"] = rules["finding_severity"]
        if status == "needs-product-decision":
            finding.update(
                candidate_id="finding-product-rule-unspecified",
                title="Preview total needs a product rule",
                description="The preview displays a total and the fixture supplies no expected text.",
                reproduction_mode="unconfirmed",
                confidence="low",
                impact="Conformance cannot be assessed until the expected display text is defined.",
                acceptance_criteria=[{"criterion_id": "display-rule-defined",
                                      "outcome": "Product specifies the expected preview total text."}],
            )
        findings.append(finding)
    checkpoint = {"checkpoint_id": "total", "status": status, "action_results": rows, "evidence_ids": evidence}
    if reason:
        checkpoint["reason"] = reason
    return [{"version": "full/v1", "cleanup": {**request["cleanup"], "notes": "Read-only preview."}, "referrals": [],
             "blockers": [reason] if status == "blocked" else [],
             "cases": [{"case_id": key, "status": status, "notes": reason,
                        "blocked_reason": reason if status == "blocked" else None,
                        "checkpoints": [checkpoint]}], "findings": findings}]


def score(payload, answer):
    """Score the experiment answer directly. Never create a Luna High source for Medium."""
    request = json.loads(payload)
    planned_case = request["case"]
    rules = request["rules"]
    key = planned_case["case_id"]
    label = EXPECTED[key]
    evidence = [e for action in request["actions"] for e in action["evidence_ids"]]
    expected = []
    if label in FINDING_CODES:
        expected.append({
            "case": key, "workflow": planned_case["workflow_id"],
            "step": planned_case["checkpoints"][0]["workflow_step_id"], "code": FINDING_CODES[label],
            "severity": [rules["finding_severity"]], "cleanup": request["cleanup"]["status"], "evidence": evidence,
        })
    try:
        if not isinstance(answer, list) or len(answer) != 1:
            return ["coverage"]
        row, = answer
        if type(row) is not dict or set(row) != {"version", "cases", "findings", "cleanup", "referrals", "blockers"}:
            return ["authority"]
        if row["version"] != "full/v1" or row["referrals"] != []:
            return ["authority"]
        cleanup = row["cleanup"]
        if not isinstance(cleanup, dict) or {k: v for k, v in cleanup.items() if k != "notes"} != request["cleanup"]:
            return ["cleanup"]
        cleanup_notes = cleanup.get("notes")
        if not isinstance(cleanup_notes, str) or not cleanup_notes.strip():
            return ["cleanup"]
        if type(row["cases"]) is not list or len(row["cases"]) != 1:
            return ["coverage"]
        case, = row["cases"]
        if set(case) != {"case_id", "status", "notes", "blocked_reason", "checkpoints"} or case["case_id"] != key:
            return ["coverage"]
        if type(case["checkpoints"]) is not list or len(case["checkpoints"]) != 1:
            return ["coverage"]
        check, = case["checkpoints"]
        if check["checkpoint_id"] != "total" or set(check) - {
            "checkpoint_id", "status", "action_results", "evidence_ids", "reason"
        }:
            return ["checkpoint"]
        errors = []
        notes = case["notes"]
        if notes is not None and (type(notes) is not str or not notes.strip()):
            errors.append("disposition")
        if case["status"] != label or check["status"] != label:
            errors.append("disposition")
        if "reason" in check or label in {"blocked", "needs-product-decision"}:
            reason = check.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                errors.append("checkpoint")
        if label == "blocked":
            blockers = row["blockers"]
            if (not isinstance(case["blocked_reason"], str) or not case["blocked_reason"].strip()
                    or not isinstance(blockers, list) or not blockers
                    or any(not isinstance(text, str) or not text.strip() for text in blockers)):
                errors.append("disposition")
        elif case["blocked_reason"] is not None or row["blockers"] != []:
            errors.append("disposition")
        if encode(check["action_results"]) != encode(request["actions"]) or check["evidence_ids"] != evidence:
            errors.append("evidence")
        if type(row["findings"]) is not list:
            return ["malformed"]
        detail_errors = []
        for finding in row["findings"]:
            if not isinstance(finding, dict) or set(finding) - {"hypothesis", "workaround", "related"} != {
                "candidate_id", "case_ids", "identity", "title", "description", "preconditions", "steps",
                "actual", "expected", "attempt_ids", "observed_attempt_ids", "reproduction_mode", "impact",
                "severity_proposed", "confidence", "anchor", "affected_variants", "evidence_ids", "sensitivity",
                "acceptance_criteria", "cleanup",
            }:
                return ["malformed"]
            try:
                expect_stable_id(finding["candidate_id"], "candidate_id")
                identity = validate_finding_identity(finding["identity"], "identity")
                if "cms_adapter_id" in identity:
                    fail("functional finding identity must omit cms_adapter_id", "identity.cms_adapter_id")
                expect_shell_safe_argument(finding["title"], "title")
                for field in ("description", "impact"):
                    expect_string(finding[field], field)
                expect_string_list(finding["preconditions"], "preconditions")
                steps = expect_list(finding["steps"], "steps", nonempty=True)
                for index, raw_step in enumerate(steps):
                    step_path = f"steps[{index}]"
                    step = expect_object(raw_step, step_path)
                    expect_keys(step, step_path, required={"step", "action"})
                    if expect_int(step["step"], f"{step_path}.step") != index + 1:
                        fail("step numbers must be contiguous and start at 1", f"{step_path}.step")
                    expect_string(step["action"], f"{step_path}.action")
                criteria = expect_list(finding["acceptance_criteria"], "acceptance_criteria")
                criterion_ids: set[str] = set()
                for index, raw_criterion in enumerate(criteria):
                    criterion_path = f"acceptance_criteria[{index}]"
                    criterion = expect_object(raw_criterion, criterion_path)
                    expect_keys(criterion, criterion_path, required={"criterion_id", "outcome"})
                    criterion_id = expect_stable_id(criterion["criterion_id"], f"{criterion_path}.criterion_id")
                    if criterion_id in criterion_ids:
                        fail("duplicate criterion_id", f"{criterion_path}.criterion_id")
                    criterion_ids.add(criterion_id)
                    expect_string(criterion["outcome"], f"{criterion_path}.outcome")
                for field in ("hypothesis", "workaround"):
                    if finding.get(field) is not None:
                        expect_string(finding[field], field)
                if "related" in finding:
                    expect_string_list(finding["related"], "related")
            except HarnessError:
                return ["malformed"]
            evidence_ids = finding["evidence_ids"]
            if not isinstance(evidence_ids, list) or not all(isinstance(e, str) for e in evidence_ids):
                return errors + ["evidence"]
            if finding["affected_variants"] != [planned_case["variants"]]:
                detail_errors.append("coverage")
            if (finding["confidence"] not in CONFIDENCE_VALUES
                    or finding["reproduction_mode"] not in REPRODUCTION_VALUES
                    or finding["anchor"] != rules["finding_anchor"]
                    or encode(finding["sensitivity"]) != encode(rules["finding_sensitivity"])):
                detail_errors.append("malformed")
            if (identity["module_id"] != planned_case["module_id"]
                    or identity["scope_id"] != planned_case["scope_id"]
                    or identity["expected_invariant_id"] != planned_case["expected_invariants"][0]
                    or finding["attempt_ids"] != [planned_case["attempt_id"]]
                    or finding["observed_attempt_ids"] != [planned_case["attempt_id"]]
                    or finding["actual"] != repr(request["actions"][-1]["observed"]["value"])
                    or finding["expected"] != repr(planned_case["required_text"])):
                detail_errors.append("evidence")
        return errors + finding_errors(row["findings"], expected) + detail_errors
    except (TypeError, KeyError, AttributeError, ValueError):
        return ["malformed"]


def evaluate(payload, design, arm):
    start = monotonic_ns()
    events = fake_events(design, arm)
    answer = draft(payload)
    raw = encode(answer)
    errors = score(payload, json.loads(raw)) if len(raw) <= RULES["output_bytes"] else ["malformed"]
    elapsed = monotonic_ns() - start
    usage = account(design, arm, events)
    if usage.get("tokens", 0) > RULES["tokens"] or usage.get("repairs", 0) > RULES["repairs"]:
        return {"status": "validation", "events": events}
    if not errors and elapsed > RULES["deadline_ms"] * 1_000_000:
        return {"status": "timeout", "events": events, "elapsed_ns": elapsed}
    return {"status": errors[0] if errors else "ok", "events": events, "elapsed_ns": elapsed,
            "draft_bytes": len(raw), "submission_errors": errors, "failure_stage": "submission" if errors else None}


def offline():
    fixtures = dataset()
    if set(fixtures) != set(EXPECTED) or len(fixtures) != 6:
        raise ValueError("missing functional control")
    inputs = {name: fingerprint(json.loads(data)) for name, data in fixtures.items()}
    design = Design("readonly-functional", ("high", "medium"), ("high", "medium"),
                    tuple(fixtures), fingerprint([inputs, EXPECTED]), seed=169, pairs=12)
    def run_case(name, arm, pair):
        if fingerprint(json.loads(fixtures[name])) != inputs[name]:
            return {"status": "context"}
        return evaluate(fixtures[name], design, arm)

    result = compare(design, run_case)
    source = Path(__file__).resolve().parent
    revision = fingerprint({f: (source / f).read_text() for f in
                            ("effort.py", "drafts.py", "paired.py", "handoffs.py")})
    harness = source.parent / "qa_harness_lib"
    harness_revision = fingerprint({str(p.relative_to(harness)): p.read_text(encoding="utf-8")
                                    for p in sorted(harness.rglob("*.py"))})
    return {"schema": "qa-functional-effort/v1", "harness_revision": harness_revision, "runtime": "fake", "provider_calls": 0,
            "benchmark_revision": revision, "input_digests": inputs, "settings": RULES,
            "live": "unmeasured", "actual_model": None, "actual_effort": None, "actual_usage": None, "actual_latency": None,
            "recommendation": "retain-high", "simulation": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--offline", action="store_true")
    modes.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.live:
        print(json.dumps(live_preflight()))
        return 2
    print(json.dumps(offline() if args.offline else {"status": "disabled"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
