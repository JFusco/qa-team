"""Result delivery invariants without file-layout or narrative assertions."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from qa_harness_lib.core import HarnessError, result_file_lock, atomic_write_json, read_json
from qa_harness_lib.execution.result_handoff import build_result_handoff, render_final_report


def inputs():
    plan = {"contract": {"intake": {"questions": [], "blocked_work": []}}}
    finding = {
        "finding_key": "finding-1", "title": "Repeated activation creates duplicate orders",
        "triage": {"disposition": "validated", "severity": "critical"},
        "actual_observations": ["Two orders"], "expected_observations": ["One order"],
        "primary_reproduction": {"preconditions": ["Buyer session"], "steps": ["Submit twice"]},
        "evidence": [{"evidence_id": "ev-1", "kind": "network", "summary": "Two accepted requests"}],
        "source_agents": ["functional"], "case_ids": ["case-1"],
    }
    ledger = {"findings": [finding], "coverage": [{
        "case": {"case_id": "case-1", "owner": "functional", "scope_id": "checkout"},
        "disposition": "fail", "evidence_gaps": [], "checkpoint_gaps": [],
        "executions": [{"attempt_id": "attempt-1", "checkpoint_results": [
            {"checkpoint_id": "submit", "status": "fail"}]}],
    }]}
    readiness = [{"finding_key": "finding-1", "ticket_readiness": "ready", "reason_codes": [],
                  "ticket_draft": {"destination": "GitHub: example/shop", "title": "Duplicate orders",
                                   "body": "Complete reproduction and expected behavior", "labels": ["bug"]},
                  "delivery": {"status": "not-created"}}]
    return plan, ledger, readiness


class ResultHandoffTests(unittest.TestCase):
    def test_human_report_keeps_incomplete_run_visible(self):
        handoff = build_result_handoff(*inputs())
        report = {
            "run_id": "qa-run", "verdict": "blocked", "completion_status": "incomplete",
            "product_verdict": "pass", "qa_orchestration_status": "blocked",
            "incomplete_reasons": ["handoff validation missing"], "result_handoff": handoff,
        }
        rendered = render_final_report(report)
        self.assertEqual(rendered, render_final_report(report))
        self.assertIn("Verdict: **blocked**", rendered)
        self.assertIn("Completion: **incomplete**", rendered)
        self.assertIn("handoff validation missing", rendered)
        self.assertTrue(rendered.endswith(handoff["markdown"]))

    def test_ready_draft_and_actual_delivery_remain_distinct(self):
        report = build_result_handoff(*inputs())
        self.assertEqual(1, report["coverage"]["failed"])
        self.assertEqual(1, report["coverage"]["tested"])
        self.assertEqual("ready", report["tickets_ready_to_cut"][0]["ticket_readiness"])
        self.assertEqual("not-created", report["ticket_delivery"][0]["status"])
        self.assertEqual("finding-1", report["issues_found"][0]["finding_id"])
        self.assertTrue(report["coverage"]["cases"][0]["reason_codes"])

    def test_every_accepted_finding_requires_exactly_one_disposition(self):
        plan, ledger, readiness = inputs()
        for invalid in ([], readiness + copy.deepcopy(readiness), [{**readiness[0], "finding_key": "unknown"}]):
            with self.subTest(rows=invalid), self.assertRaises(HarnessError):
                build_result_handoff(plan, ledger, invalid)

    def test_incomplete_draft_is_not_ready(self):
        plan, ledger, readiness = inputs()
        readiness[0]["ticket_draft"].pop("destination")
        with self.assertRaises(HarnessError):
            build_result_handoff(plan, ledger, readiness)
        readiness[0].update(ticket_readiness="needs-info", reason_codes=["destination-unresolved"])
        report = build_result_handoff(plan, ledger, readiness)
        self.assertEqual([], report["tickets_ready_to_cut"])
        self.assertEqual(["destination-unresolved"], report["findings_not_ready"][0]["reason_codes"])
        self.assertIn("No tickets ready to cut", report["markdown"])

    def test_provider_result_transactions_preserve_concurrent_writers(self):
        import tempfile
        import threading
        import time
        from concurrent.futures import ThreadPoolExecutor
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "results.json"
            atomic_write_json(path, [])
            barrier = threading.Barrier(8)
            def append(index):
                barrier.wait()
                with result_file_lock(path):
                    rows = read_json(path)
                    time.sleep(0.01)
                    atomic_write_json(path, rows + [index])
            with ThreadPoolExecutor(max_workers=8) as executor:
                list(executor.map(append, range(8)))
            self.assertEqual(list(range(8)), sorted(read_json(path)))

    def test_persisted_key_order_does_not_change_the_report(self):
        plan, ledger, readiness = inputs()
        ledger["findings"][0]["primary_reproduction"]["steps"] = [{"step": 1, "action": "Submit twice"}]
        readiness[0]["ticket_draft"]["destination"] = {"repository": "shop", "owner": "example"}
        report = build_result_handoff(plan, ledger, readiness)
        persisted = json.loads(json.dumps([plan, ledger, readiness], sort_keys=True))
        self.assertEqual(report, build_result_handoff(*persisted))
        self.assertIn("1. Submit twice", report["markdown"])

    def test_created_ticket_remains_accounted_for_without_duplicate_cut_request(self):
        plan, ledger, readiness = inputs()
        readiness[0]["delivery"] = {"status": "created", "external_id": "42", "url": "https://github.com/example/shop/issues/42"}
        report = build_result_handoff(plan, ledger, readiness)
        self.assertEqual([], report["tickets_ready_to_cut"])
        self.assertEqual("ready", report["issues_found"][0]["ticket_readiness"])
        self.assertEqual("created", report["ticket_delivery"][0]["status"])

    def test_partial_ticket_is_reported_without_a_duplicate_cut_request(self):
        plan, ledger, readiness = inputs()
        readiness[0]["delivery"] = {
            "status": "failed",
            "provider_status": "partial",
            "external_id": "42",
            "url": "https://github.com/example/shop/issues/42",
            "message": "The issue exists, but label verification failed.",
        }
        report = build_result_handoff(plan, ledger, readiness)
        self.assertEqual([], report["tickets_ready_to_cut"])
        self.assertIn("provider outcome: partial", report["markdown"])
        self.assertIn("label verification failed", report["markdown"])

    def test_deterministic_order_preserves_all_findings(self):
        plan, ledger, readiness = inputs()
        second = copy.deepcopy(ledger["findings"][0]); second["finding_key"] = "finding-2"
        ledger["findings"].append(second)
        readiness.append({**readiness[0], "finding_key": "finding-2"})
        report = build_result_handoff(plan, ledger, readiness)
        ledger["findings"].reverse(); readiness.reverse()
        self.assertEqual(report, build_result_handoff(plan, ledger, readiness))
        self.assertEqual(["finding-1", "finding-2"], [x["finding_id"] for x in report["issues_found"]])


if __name__ == "__main__":
    unittest.main()
