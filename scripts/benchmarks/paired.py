"""Offline matched comparisons. No provider client or subprocess transport."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from hashlib import sha256
from statistics import median
from typing import Callable

from qa_harness_lib.benchmark import _derived_seed, _p90, _paired_metric, _regression_check

SCORE_ERRORS = {
    "missing", "duplicate", "extra", "misattributed", "severity", "evidence",
    "coverage", "disposition", "checkpoint", "cleanup", "final-verdict",
    "ledger-coverage", "ledger-cleanup",
}
AUTHORITY_STAGES = {"authority", "context", "packet", "proof"}
FAILURE_STAGES = AUTHORITY_STAGES | {
    "inventory", "draft", "version", "cleanup", "blockers", "coverage", "case",
    "checkpoint", "readiness", "results", "evidence", "referrals", "validation",
    "submission", "consolidated", "VALIDATION_ERROR",
}
MISSING_MEASUREMENTS = {
    "unknown-time", "unknown-usage", "incomplete-events", "unobserved-effort",
    "unobserved-model", "conflicting-model", "conflicting-effort",
}
IMMEDIATE_STOPS = {"authority", "context", "unauthorized-effect"}
COMPLETION_FAILURES = {"timeout", "unavailable", "provider-rejected"}


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True).encode()


def fingerprint(value):
    return sha256(encode(value)).hexdigest()


@dataclass(frozen=True)
class Design:
    cohort: str
    arms: tuple[str, str]
    efforts: tuple[str, str]
    cases: tuple[str, ...]
    dataset: str | None
    seed: int = 167
    pairs: int = 10
    model: str = "gpt-6-luna"

    def schedule(self):
        if self.pairs < max(10, len(self.cases)) or not self.cases or len(set(self.arms)) != 2:
            raise ValueError("incomplete matched design")
        size = len(self.cases)
        rows = [{"pair": 0, "warmup": True, "case": self.cases[-1], "order": [0, 1]}]
        for i in range(1, self.pairs + 1):
            repetition, offset = divmod(i - 1, size)
            # Even-sized blocks start with the same arm, so rotate cases between blocks.
            if size % 2 == 0:
                offset = (offset + repetition % 2) % size
            rows.append({"pair": i, "warmup": False, "case": self.cases[offset],
                         "order": [0, 1] if i % 2 == 0 else [1, 0]})
        return rows


def live_preflight():
    # No approved enforcement backend in this revision. Never probe a paid CLI.
    return {"status": "blocked", "calls": 0, "live": "unmeasured",
            "missing": ["written-budget-and-approval", "pre-dispatch-token-and-cost-limits",
                        "tool-denial", "bounded-stream-and-process-tree", "verified-provider-events"]}


def fake_events(design, arm):
    """Fixed synthetic events independent of answer size. No inferred usage."""
    return [{"type": "request", "model": design.model, "effort": design.efforts[arm]},
            {"type": "turn", "input": 850, "cached": 150, "output": 250, "reasoning": 50,
             "inclusive": True, "repair": False},
            {"type": "end", "turns": 1, "complete": True}]


def account(design, arm, events):
    # Only the fake event dialect is supported. No request fallback for missing observations.
    if not isinstance(events, list):
        return {"error": "incomplete-events"}
    if any(isinstance(e, dict) and e.get("type") in ("tool", "effect") for e in events):
        return {"error": "unauthorized-effect"}
    if not events or not all(isinstance(e, dict) for e in events):
        return {"error": "incomplete-events"}
    identity = events[0]
    if identity.get("type") != "request" or set(identity) - {"type", "model", "effort"}:
        return {"error": "incomplete-events"}
    turns = events[1:-1]
    end = events[-1]
    if (not turns or set(end) != {"type", "turns", "complete"} or end["type"] != "end"
            or end["complete"] is not True or type(end["turns"]) is not int or end["turns"] != len(turns)
            or any(turn.get("type") != "turn" for turn in turns)):
        return {"error": "incomplete-events"}
    for key, expected in (("model", design.model), ("effort", design.efforts[arm])):
        if identity.get(key) is None:
            return {"error": "unobserved-" + key, "completed": True}
        if identity[key] != expected:
            return {"error": "conflicting-" + key, "completed": True}
    keys = ("input", "output", "cached", "reasoning")
    counts = dict.fromkeys(keys, 0)
    for turn in turns:
        if (set(turn) != {"type", *keys, "repair", "inclusive"} or turn.get("inclusive") is not True
                or type(turn.get("repair")) is not bool
                or any(type(turn.get(k)) is not int or turn[k] < 0 for k in keys)
                or turn["cached"] > turn["input"] or turn["reasoning"] > turn["output"]):
            return {"error": "unknown-usage", "completed": True}
        for key in keys:
            counts[key] += turn[key]
    return {**counts, "tokens": counts["input"] + counts["output"], "turns": len(turns),
            "repairs": sum(t["repair"] for t in turns), "model": identity["model"], "effort": identity["effort"],
            "completed": True}


def _arm_result(design, arm, observation):
    status = observation.get("status")
    allowed_statuses = SCORE_ERRORS | IMMEDIATE_STOPS | COMPLETION_FAILURES | {
        "ok", "malformed", "validation", "incorrect", "unknown-time",
    }
    if not isinstance(status, str) or status not in allowed_statuses:
        status = "malformed"
    usage = account(design, arm, observation.get("events")) if "events" in observation or status == "ok" else {}
    usage_error = usage.pop("error", None)
    elapsed = observation.get("elapsed_ns")
    if usage_error == "unauthorized-effect":
        status = usage_error
    elif status == "ok":
        status = usage_error or ("ok" if type(elapsed) is int and elapsed >= 0 else "unknown-time")

    safe = {key: observation[key] for key in ("elapsed_ns", "draft_bytes", "reconstruction_and_validation_ns")
            if type(observation.get(key)) is int and observation[key] >= 0}
    safe.update(usage)
    safe["completed"] = bool(usage.get("completed")) and status not in COMPLETION_FAILURES
    if usage_error:
        safe["measurement_error"] = usage_error
    stage = observation.get("failure_stage")
    if isinstance(stage, str) and stage in FAILURE_STAGES:
        safe["failure_stage"] = stage
    elif status in {"validation", "authority"}:
        safe["failure_stage"] = status
    for key in ("submission_errors", "consolidated_errors"):
        errors = observation.get(key)
        if isinstance(errors, list):
            safe[key] = [error for error in errors if isinstance(error, str) and error in SCORE_ERRORS]
    return dict(safe, status=status)


def compare(design: Design, evaluate: Callable | None):
    """Retain the entire preregistered schedule even after either arm stops."""
    plan = design.schedule()
    rows = []
    stop = False
    mandatory_stop = None
    failures = [[], []]
    for pair in plan:
        row = dict(pair, arms=[{"status": "unrun"}, {"status": "unrun"}])
        rows.append(row)
        if stop or evaluate is None:
            continue
        for arm in pair["order"]:
            observation = evaluate(pair["case"], arm, pair["pair"])
            result = _arm_result(design, arm, observation)
            row["arms"][arm] = result
            status = result["status"]
            if status == "ok":
                continue
            failures[arm].append(status)
            if status in IMMEDIATE_STOPS:
                mandatory_stop = status
                stop = True
                break
            # Finish this synthetic pair to retain the other arm's verdict.
            if status in {"conflicting-model", "conflicting-effort"} or status not in MISSING_MEASUREMENTS | COMPLETION_FAILURES:
                stop = True
    usable = [row["arms"] for row in rows if not row["warmup"]
              and all(a["status"] == "ok" for a in row["arms"])]
    metrics = {}
    gates = {}
    if usable:
        for name in ("tokens", "elapsed_ns"):
            before, after = ([p[i][name] for p in usable] for i in (0, 1))
            metric = _paired_metric(before, after, seed=_derived_seed(design.seed, design.cohort, name),
                                    samples=10_000)
            metrics[name] = metric
            if name == "tokens":
                metric["paired_delta"]["interpretation"] = "negative-is-fewer-tokens"
                gates["tokens"] = metric["paired_delta"]["ci95"]["high"] < 0
            else:
                for key, func in (("median", median), ("p90", _p90)):
                    gates[key] = _regression_check(func(before), func(after))["passed"]
    counts = [sum(r["arms"][i].get("completed", False) for r in rows if not r["warmup"]) for i in range(2)]
    disqualified = bool(set(failures[1]) - MISSING_MEASUREMENTS)
    eligible = len(usable) == design.pairs and not any(failures) and all(gates.values())
    return {"design": asdict(design), "preregistration": fingerprint([asdict(design), plan]) if design.dataset else None,
            "runtime": "fake", "live": "unmeasured", "adoption": False, "rows": rows,
            "matched": len(usable), "excluded": design.pairs - len(usable), "completed": counts,
            "completion_rates": [n / design.pairs for n in counts], "errors": failures,
            "baseline_inconclusive": bool(failures[0]), "candidate_disqualified": disqualified,
            "metrics": metrics, "gates": gates, "mandatory_stop": mandatory_stop,
            "simulation": "unrun" if evaluate is None else "disqualified" if disqualified else "inconclusive" if any(failures)
            else "meets-thresholds" if eligible else "below-thresholds"}
