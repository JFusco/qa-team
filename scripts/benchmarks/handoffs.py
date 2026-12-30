"""Run with python -m scripts.benchmarks.handoffs --offline from the checkout."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from time import monotonic_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import qa_harness as qh
from .drafts import CASE, COHORTS, DraftError, accept, fake_answer, freeze, require
from .paired import AUTHORITY_STAGES, Design, compare, encode, fake_events, fingerprint, live_preflight


def oracle(name):
    """Hand-labelled synthetic checkout facts. Never derive labels from a submitted answer."""
    if name == "readonly-interruption":
        return {CASE: "blocked"}, []
    failing = name in ("seeded", "team")
    cases = {CASE: "fail" if failing else "pass"}
    if name in ("team", "coalesced"):
        cases.update({"checkout.regression.desktop": "pass", "checkout.ux.desktop": "pass"})
    return cases, ([{"case": CASE, "workflow": "place-order", "step": "submit-order",
                     "code": "duplicate-order-created", "severity": ["critical"], "cleanup": "completed",
                     "evidence": ["ev-a-network", "ev-a-ui", "ev-a-console"]}] if failing else [])


def finding_errors(findings, expected, *, merged=False):
    """Match once by case, workflow step and defect type. Candidate IDs carry no credit."""
    errors = []
    remaining = list(expected)
    unmatched = 0
    for f in findings:
        identity = f["identity"]
        matches = [d for d in expected if f["case_ids"] == [d["case"]]
                   and identity["workflow_id"] == d["workflow"] and identity["action_id"] == d["step"]
                   and identity["failure_code"] == d["code"]]
        if not matches:
            unmatched += 1
            continue
        match = matches[0]
        cleanup = f["cleanup_states"] if merged else [f["cleanup"]]
        if cleanup != [match["cleanup"]]:
            errors.append("ledger-cleanup" if merged else "cleanup")
        if match not in remaining:
            errors.append("duplicate")
            continue
        remaining.remove(match)
        severity = f["severity_proposals"] if merged else [f["severity_proposed"]]
        if len(severity) != 1 or severity[0] not in match["severity"]:
            errors.append("severity")
        evidence = [e["evidence_id"] for e in f["evidence"]] if merged else f["evidence_ids"]
        if sorted(evidence) != sorted(match["evidence"]):
            errors.append("evidence")
    misattributed = min(unmatched, len(remaining))
    return errors + ["misattributed"] * misattributed + ["extra"] * (unmatched - misattributed) + ["missing"] * len(remaining)


def submitted(name, rows):
    cases, expected = oracle(name)
    errors = finding_errors([f for _, h in rows for f in h["findings"]], expected)
    executions = [e for _, h in rows for e in h["executions"]]
    if sorted(e["case_id"] for e in executions) != sorted(cases):
        errors.append("coverage")
    for execution in executions:
        status = cases.get(execution["case_id"])
        if execution["status"] != status:
            errors.append("disposition")
        checks = [(r["checkpoint_id"], r["status"]) for r in execution["checkpoint_results"]]
        expected_checks = [("open", "pass"), ("payment-ready", "pass"), ("order-submitted", status)]
        if name == "readonly-interruption":
            expected_checks = [("open", "blocked"), ("payment-ready", "not-run"), ("order-submitted", "not-run")]
        if checks != expected_checks:
            errors.append("checkpoint")
    if any(h["cleanup"]["status"] != "completed" for _, h in rows):
        errors.append("cleanup")
    return errors


def consolidated(name, result):
    cases, expected = oracle(name)
    ledger = result["ledger"]
    errors = finding_errors(ledger["findings"], expected, merged=True)
    actual = [(row["case"]["case_id"], row["disposition"]) for row in ledger["coverage"]]
    if sorted(actual) != sorted(cases.items()):
        errors.append("ledger-coverage")
    if len(ledger["cleanup"]) != len(result["handoffs"]) or any(
        c["status"] != "completed" for c in ledger["cleanup"]
    ):
        errors.append("ledger-cleanup")
    verdict = {"clean": "blocked", "seeded": "fail", "team": "fail",
               "interruption": "pass", "coalesced": "blocked", "readonly-interruption": "blocked"}[name]
    if result["report"]["verdict"] != verdict:
        errors.append("final-verdict")
    return errors


def replay(frozen):
    results = []
    sizes = []
    references = frozen.references
    for compact in (False, True):
        draft = fake_answer(frozen, compact)
        sizes.append(len(encode(draft)))
        result = accept(frozen, draft, compact, references=references if compact else None, judge=submitted)
        require(not result["errors"] and not consolidated(frozen.name, result), "oracle")
        require(encode(result["handoffs"]) == frozen.templates, "fixture")
        results.append(fingerprint(result))
    require(results[0] == results[1], "replay")
    return {"exact": True, "full_bytes": sizes[0], "compact_bytes": sizes[1],
            "verdict": result["report"]["verdict"]}


def evaluate_draft(frozen, context, design, arm):
    start = monotonic_ns()
    observation = {}
    stage = "authority"
    try:
        require(encode(frozen.context()) == encode(context), "context")
        stage = "validation"
        compact = bool(arm)
        references = frozen.references if compact else None
        answer = fake_answer(frozen, compact)
        observation["draft_bytes"] = len(encode(answer))
        observation["events"] = fake_events(design, arm)
        reconstruct_start = monotonic_ns()
        result = accept(frozen, answer, compact, references=references, judge=submitted)
        elapsed = monotonic_ns()
        observation.update(reconstruction_and_validation_ns=elapsed - reconstruct_start, elapsed_ns=elapsed - start)
        submission_errors = result["errors"]
        consolidated_errors = consolidated(frozen.name, result)
    except DraftError as exc:
        return dict(observation, status="authority" if exc.stage in AUTHORITY_STAGES else "validation", failure_stage=exc.stage)
    except (ValueError, qh.HarnessError, KeyError, TypeError, OSError) as exc:
        failure_stage = exc.error_code if isinstance(exc, qh.HarnessError) else stage
        return dict(observation, status=stage, failure_stage=failure_stage)

    errors = submission_errors or consolidated_errors
    if errors:
        observation["failure_stage"] = "submission" if submission_errors else "consolidated"
    return dict(observation, status=errors[0] if errors else "ok",
                submission_errors=submission_errors, consolidated_errors=consolidated_errors)


def offline():
    reports = {}
    mandatory_stop = None
    for cohort, names in COHORTS.items():
        arms, efforts = ("full", "compact"), ("high", "high")
        if mandatory_stop:
            design = Design(cohort, arms, efforts, names, None)
            reports[cohort] = {"replay": {}, "simulation": compare(design, None)}
            continue
        with ExitStack() as stack:
            fixtures = {name: stack.enter_context(freeze(name)) for name in names}
            contexts = {name: f.context() for name, f in fixtures.items()}
            replayed = {name: replay(f) for name, f in fixtures.items()}
            design = Design(cohort, arms, efforts, names, fingerprint([contexts, [oracle(n) for n in names]]))

            def evaluate(name, arm, pair):
                return evaluate_draft(fixtures[name], contexts[name], design, arm)

            simulation = compare(design, evaluate)
            mandatory_stop = simulation["mandatory_stop"]
            reports[cohort] = {"replay": replayed, "simulation": simulation}
    return {"schema": "qa-draft-replay/v1", "cohorts": reports, "live": "unmeasured",
            "recommendation": "retain-full", "units": "canonical UTF-8 draft bytes, fake tokens and local nanoseconds"}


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
