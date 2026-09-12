"""Child outcomes and nested coverage remain visible in the parent handoff."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from qa_harness_lib.core import FINAL_FAIL, FINAL_INCOMPLETE, FINAL_PASS, FINAL_PASS_WITH_ISSUES
from qa_harness_lib.execution.referral_report import append_referral_coverage, merge_referral_outcomes, referral_gaps
from scripts.tests.unit.test_result_handoff import inputs
from qa_harness_lib.execution.result_handoff import build_result_handoff


def completed_child(verdict="pass", *, run_id="child-1", cases=None):
    incomplete = verdict in {"not-determined", "product-blocked"}
    return {"referral_id": "referral-" + run_id, "child_run_id": run_id, "status": "completed", "report": {
        "product_verdict": verdict, "known_test_outcome": "pass" if incomplete else verdict,
        "completion_status": "incomplete" if incomplete else "complete",
        "incomplete_reasons": ["required checkpoint unresolved"] if incomplete else [],
        "cleanup_status": "complete", "result_handoff": {"coverage": {"cases": cases or []}},
    }}


class ReferralReportTests(unittest.TestCase):
    def test_required_child_uncertainty_cannot_become_parent_product_pass(self):
        for child_verdict in ("not-determined", "product-blocked"):
            with self.subTest(child_verdict=child_verdict):
                summary = {"entries": [completed_child(child_verdict)]}
                gaps, cleanup = referral_gaps(summary)
                self.assertEqual(["referral-child-1: required checkpoint unresolved"], gaps)
                self.assertEqual([], cleanup)
                outcome = merge_referral_outcomes("pass", "pass", "blocked", FINAL_INCOMPLETE,
                    completion_status="incomplete", summary=summary)
                self.assertEqual((child_verdict, "pass", "blocked", FINAL_INCOMPLETE), outcome)

    def test_no_child_preserves_parent_not_a_defect_outcome(self):
        original = ("pass-with-issues", "pass", "pass", FINAL_PASS)
        for summary in (None, {"entries": []}, {"entries": [{"status": "blocked"}]}):
            self.assertEqual(original, merge_referral_outcomes(*original,
                completion_status="complete", summary=summary))

    def test_child_not_a_defect_does_not_reintroduce_suppressed_issue_verdict(self):
        child = completed_child("pass-with-issues")
        child["report"]["known_test_outcome"] = "pass"
        outcome = merge_referral_outcomes("pass", "pass", "pass", FINAL_PASS,
            completion_status="complete", summary={"entries": [child]})
        self.assertEqual(("pass-with-issues", "pass", "pass", FINAL_PASS), outcome)

    def test_child_noncritical_failure_changes_complete_parent_outcome(self):
        outcome = merge_referral_outcomes("pass", "pass", "pass", FINAL_PASS,
            completion_status="complete", summary={"entries": [completed_child("pass-with-issues")]})
        self.assertEqual(("pass-with-issues", "pass-with-issues", "pass-with-issues", FINAL_PASS_WITH_ISSUES), outcome)

    def test_confirmed_failure_wins_over_other_child_uncertainty(self):
        children = [completed_child("not-determined"), completed_child("fail", run_id="child-2")]
        for entries in (children, list(reversed(children))):
            outcome = merge_referral_outcomes("pass", "pass", "blocked", FINAL_INCOMPLETE,
                completion_status="incomplete", summary={"entries": entries})
            self.assertEqual(("fail", "fail", "fail", FINAL_INCOMPLETE), outcome)
        self.assertEqual(("fail", "fail", "fail", FINAL_FAIL), merge_referral_outcomes(
            "fail", "fail", "fail", FINAL_FAIL, completion_status="complete", summary=None))

    def test_open_scope_question_only_annotates_affected_coverage(self):
        plan, ledger, readiness = inputs()
        plan["contract"]["intake"] = {
            "questions": [{"question_id": "checkout-policy", "status": "open",
                           "gates": {"mapper": False, "ticketing": False, "roles": [], "case_ids": []}}],
            "blocked_work": [{"question_ids": ["checkout-policy"], "role_ids": [], "case_ids": [], "scope_ids": ["checkout"]}],
        }
        independent = copy.deepcopy(ledger["coverage"][0])
        independent["case"].update(case_id="account-case", scope_id="account")
        ledger["coverage"].append(independent)
        report = build_result_handoff(plan, ledger, readiness)
        by_case = {row["case_id"]: row for row in report["coverage"]["cases"]}
        self.assertEqual(["checkout-policy"], by_case["case-1"]["question_ids"])
        self.assertEqual([], by_case["account-case"]["question_ids"])

    def test_nested_coverage_is_counted_once_per_source_run_and_case(self):
        handoff = build_result_handoff(*inputs())
        case = copy.deepcopy(handoff["coverage"]["cases"][0])
        nested = {**case, "source_run_id": "grandchild"}
        children = [completed_child(cases=[case, nested]), completed_child(run_id="child-2", cases=[case, nested])]
        append_referral_coverage(handoff, {"entries": children})
        self.assertEqual(4, handoff["coverage"]["total"])
        self.assertEqual(4, handoff["coverage"]["tested"])
        self.assertEqual(4, handoff["coverage"]["failed"])
        self.assertEqual(["", "child-1", "child-2", "grandchild"],
                         [row.get("source_run_id", "") for row in handoff["coverage"]["cases"]])
        self.assertEqual(1, len(handoff["issues_found"]))
