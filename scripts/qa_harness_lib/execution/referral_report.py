"""Project accepted referral completion without hiding child coverage or cleanup."""
from __future__ import annotations
from copy import deepcopy
from typing import Any

from ..core import FINAL_FAIL, FINAL_INCOMPLETE, FINAL_PASS_WITH_ISSUES


def referral_gaps(summary: dict[str, Any] | None) -> tuple[list[str], list[str]]:
    gaps, cleanup = [], []
    for row in (summary or {}).get("entries", []):
        key = row["referral_id"]
        if row["status"] != "completed":
            gaps.append(f"{key}: {row.get('reason', row['status'])}")
            continue
        report = row["report"]
        if report["completion_status"] != "complete":
            gaps.extend(f"{key}: {reason}" for reason in report["incomplete_reasons"])
            if not report["incomplete_reasons"]:
                gaps.append(f"{key}: child run incomplete")
        if report["cleanup_status"] != "complete":
            cleanup.append(f"{key}: child cleanup incomplete")
    return sorted(set(gaps)), sorted(set(cleanup))


def append_referral_coverage(handoff: dict[str, Any], summary: dict[str, Any] | None) -> None:
    """Parent findings already include child candidates through canonical merge."""
    coverage = handoff["coverage"]
    seen: set[tuple[str, str]] = set()
    for entry in (summary or {}).get("entries", []):
        if entry["status"] != "completed":
            continue
        child = entry["report"].get("result_handoff", {}).get("coverage", {})
        for raw in child.get("cases", []):
            row = deepcopy(raw)
            origin = row.get("source_run_id", entry["child_run_id"])
            identity = (origin, row["case_id"])
            if identity in seen:
                continue
            seen.add(identity)
            row["source_run_id"] = origin
            row["referral_id"] = entry["referral_id"]
            coverage["cases"].append(row)
            coverage["total"] += 1
            coverage["tested"] += int(row["tested"])
            counter = {"pass": "passed", "fail": "failed", "blocked": "blocked",
                       "needs-product-decision": "blocked", "not-run": "omitted"}[row["status"]]
            coverage[counter] += 1
    coverage["cases"].sort(key=lambda row: (row.get("source_run_id", ""), row["case_id"]))


def merge_referral_outcomes(
    product_verdict: str, known_test_outcome: str, verdict: str, exit_code: int,
    *, completion_status: str, summary: dict[str, Any] | None,
) -> tuple[str, str, str, int]:
    """A required child's unresolved or noncritical result cannot become a pass."""
    children = [entry["report"] for entry in (summary or {}).get("entries", [])
                if entry["status"] == "completed"]
    if not children:
        return product_verdict, known_test_outcome, verdict, exit_code
    priorities = {"pass": 0, "pass-with-issues": 1, "not-determined": 2, "product-blocked": 3, "fail": 4}
    product_verdict = max([product_verdict, *(child["product_verdict"] for child in children)],
                          key=priorities.__getitem__)
    # Lead suppression can make a known outcome pass while raw product coverage
    # retains an issue. Preserve that distinction in both parent and child runs.
    known_priority = {"pass": 0, "pass-with-issues": 1, "fail": 2}
    combined_known = max([known_test_outcome, *(child["known_test_outcome"] for child in children)],
                         key=known_priority.__getitem__)
    if combined_known != known_test_outcome:
        known_test_outcome = combined_known
        if known_test_outcome == "fail":
            verdict = "fail"
            exit_code = FINAL_INCOMPLETE if completion_status == "incomplete" else FINAL_FAIL
        elif completion_status == "complete":
            verdict, exit_code = known_test_outcome, FINAL_PASS_WITH_ISSUES
    return product_verdict, known_test_outcome, verdict, exit_code
