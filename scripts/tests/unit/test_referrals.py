"""Source-bound referrals are scoped, deduplicated, resumable, and merged into triage."""
from __future__ import annotations
import copy
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from qa_harness_lib.core import HarnessError, atomic_write_json, document_digest, read_json
from qa_harness_lib.execution.handoff_receipts import AcceptedHandoffs
from qa_harness_lib.execution.ledger import _merge_handoff_content, _merge_findings, _validate_triage
from qa_harness_lib.execution.ledger_referrals import merge_referral_candidates
from qa_harness_lib.memory.lifecycle import initialize_run_learning
from qa_harness_lib.orchestration.referrals import _requests, load_referral_summary, reconcile_referrals
from qa_harness_lib.orchestration.storage import initialize_run_layout
from qa_harness_lib.planning.referral_contract import validate_referrals
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.harness_result_fixtures import handoff_fixture

AT = '2026-09-10T14:10:00Z'


class ReferralTests(unittest.TestCase):
    def source(self):
        plan = plan_fixture(mode='off')
        handoff = handoff_fixture()
        evidence_id = handoff['executions'][0]['evidence'][0]['evidence_id']
        handoff['referrals'] = [{
            'requested_role': 'ux-accessibility', 'reason_code': 'accessibility-review',
            'case_ids': [handoff['executions'][0]['case_id']], 'evidence_ids': [evidence_id],
        }]
        accepted = AcceptedHandoffs([('functional.json', handoff)], {handoff['attempt_lineage_id']: {'receipt': 'accepted-source'}})
        return plan, handoff, accepted, evidence_id

    def test_contract_rejects_scope_and_evidence_expansion(self):
        plan, handoff, _, evidence = self.source()
        validate_referrals(handoff, plan, {handoff["executions"][0]["case_id"]: {evidence}})
        for field, value in [('evidence_ids', ['unrelated-evidence']), ('case_ids', ['unrelated-case']), ('requested_role', 'functional')]:
            invalid = copy.deepcopy(handoff)
            invalid['referrals'][0][field] = value
            with self.assertRaises(HarnessError):
                validate_referrals(invalid, plan, {handoff["executions"][0]["case_id"]: {evidence}})

    def test_case_evidence_cannot_be_borrowed_or_repaired_by_deduplication(self):
        plan, handoff, _, evidence = self.source()
        assignment = plan["agent_assignments"][0]
        case = assignment["case_ids"][0]
        assignment["case_ids"].append("second")
        groups = {case: {evidence}, "second": {"second-ui"}, "other": {"other-ui"}}
        request = handoff["referrals"][0]
        for cases, cited in (([case], ["second-ui"]), ([case], [evidence, "other-ui"]),
                             ([case, "second"], [evidence]), ([case, "second"], ["second-ui"])):
            request.update(case_ids=cases, evidence_ids=cited)
            with self.assertRaises(HarnessError):
                validate_referrals(handoff, plan, groups)
        request.update(case_ids=[case, "second"], evidence_ids=[evidence, "second-ui"])
        validate_referrals(handoff, plan, groups)
        handoff["referrals"] = [dict(request, evidence_ids=[key]) for key in request["evidence_ids"]]
        with self.assertRaises(HarnessError):
            validate_referrals(handoff, plan, groups)

    def test_bad_referral_fails_before_receipt_and_lead_acceptance(self):
        from qa_harness_lib.execution.handoff_receipts import build_handoff_validation_receipt
        from qa_harness_lib.execution.handoff import validate_handoff
        plan, handoff, accepted, _ = self.source()
        build_handoff_validation_receipt(plan, handoff)
        for key in ("ev-a-cleanup", "other-ui"):
            handoff["referrals"] = [handoff["referrals"][0], dict(handoff["referrals"][0], evidence_ids=[key])]
            with self.assertRaises(HarnessError):
                build_handoff_validation_receipt(plan, handoff)
            with self.assertRaises(HarnessError):
                validate_handoff(handoff, plan)
            with self.assertRaises(HarnessError):
                _requests(plan, accepted)

    def test_two_case_referrals_are_checked_before_receipt_acceptance_and_reconciliation(self):
        from qa_harness_lib.execution.handoff_receipts import build_handoff_validation_receipt
        from qa_harness_lib.execution.ledger import load_handoffs
        from qa_harness_lib.planning.routing import build_agent_packets
        from scripts.tests.unit.harness_result_fixtures import passing_handoff
        from scripts.tests.unit.test_model_routing_contract import ModelRoutingContractTests

        plan = ModelRoutingContractTests._coalesced_plan()
        assignment = plan["agent_assignments"][0]
        first_case, second_case = assignment["case_ids"]
        packet = next(
            item for item in build_agent_packets(plan)["packets"]
            if item["assignment_id"] == assignment["agent_id"]
        )
        handoff = passing_handoff("functional", first_case, "first")
        second = passing_handoff("functional", second_case, "second")
        handoff["executions"].extend(second["executions"])
        handoff["capture_indexes"].extend(second["capture_indexes"])
        handoff["source"]["agent_id"] = assignment["agent_id"]
        handoff["packet_digest"] = packet["content_digest"]
        lineage = packet["attempt_lineage_id"]
        handoff["attempt_lineage_id"] = lineage
        first_evidence, second_evidence = [
            execution["evidence"][0]["evidence_id"] for execution in handoff["executions"]
        ]
        request = {
            "requested_role": "ux-accessibility", "reason_code": "accessibility-review",
            "case_ids": [first_case, second_case], "evidence_ids": [first_evidence, second_evidence],
        }
        handoff["referrals"] = [request]
        receipt = build_handoff_validation_receipt(plan, handoff)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = initialize_run_layout(root, plan["run_id"])["run_dir"]
            initialize_run_learning(root, run, plan["run_id"], as_of=AT, requested_mode="off")
            handoff_path = run / "handoffs" / "functional.json"
            atomic_write_json(run / "packets" / packet["assignment_id"] / "packet.json", packet)
            atomic_write_json(
                run / "orchestration" / "handoff-validations" / f"{lineage}.specialist.json", receipt,
            )
            missing_case = dict(request, evidence_ids=[first_evidence])
            for scenario, referrals in (
                ("cross-case evidence", [dict(request, case_ids=[first_case], evidence_ids=[second_evidence])]),
                ("missing case evidence", [missing_case]),
                ("complementary requests", [missing_case, dict(request, evidence_ids=[second_evidence])]),
            ):
                with self.subTest(scenario=scenario):
                    invalid = dict(handoff, referrals=referrals)
                    with self.assertRaisesRegex(HarnessError, "referral evidence"):
                        build_handoff_validation_receipt(plan, invalid)
                    atomic_write_json(handoff_path, invalid)
                    with self.assertRaisesRegex(HarnessError, "referral evidence"):
                        load_handoffs(handoff_path.parent, plan)
                    supplied = AcceptedHandoffs([(handoff_path.name, invalid)], {lineage: receipt})
                    with self.assertRaisesRegex(HarnessError, "referral evidence"):
                        reconcile_referrals(run, plan, supplied, evaluated_at=AT)
                    self.assertEqual([run], list(run.parent.iterdir()))

            atomic_write_json(handoff_path, handoff)
            accepted = load_handoffs(handoff_path.parent, plan)
            summary = reconcile_referrals(run, plan, accepted, evaluated_at=AT)
            self.assertEqual(1, summary["pending"])
            child = Path(summary["entries"][0]["child_run_dir"])
            context = read_json(child / "plan.json")["referral_context"]
            self.assertCountEqual(request["case_ids"], context["case_ids"])
            self.assertCountEqual(request["evidence_ids"], context["evidence_ids"])

    def test_duplicate_request_is_one_child_and_retry_preserves_observations(self):
        plan, handoff, accepted, _ = self.source()
        handoff['referrals'].append(copy.deepcopy(handoff['referrals'][0]))
        self.assertEqual(1, len(_requests(plan, accepted)))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = initialize_run_layout(root, plan['run_id'])['run_dir']
            initialize_run_learning(root, run, plan['run_id'], as_of=AT, requested_mode='off')
            first = reconcile_referrals(run, plan, accepted, evaluated_at=AT)
            self.assertEqual(1, first['pending'])
            child = Path(first['entries'][0]['child_run_dir'])
            packet = read_json(next((child/'packets').glob('*/packet.json')))
            self.assertEqual(handoff['referrals'][0]['evidence_ids'], packet['referral_context']['evidence_ids'])
            self.assertEqual(document_digest(handoff), packet['referral_context']['source_handoff_digest'])
            log_path = child / 'observations/runtime-observations.json'
            observation = read_json(log_path)
            observation['preserved-test-marker'] = 'later-evidence'
            atomic_write_json(log_path, observation)
            second = reconcile_referrals(run, plan, accepted, evaluated_at=AT)
            self.assertEqual(first, second)
            self.assertEqual('later-evidence', read_json(log_path)['preserved-test-marker'])
            before = {str(p): p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()}
            load_referral_summary(run, plan, accepted, evaluated_at=AT)
            self.assertEqual(before, {str(p): p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()})

    def test_limits_and_cycles_are_explicit_blocked_outcomes(self):
        plan, _, accepted, _ = self.source()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = initialize_run_layout(root, plan['run_id'], metadata={'referral_ancestry':['ux-accessibility']})['run_dir']
            summary = load_referral_summary(run, plan, accepted, evaluated_at=AT)
            self.assertEqual('referral-cycle', summary['entries'][0]['reason'])
            plan['referral_policy'] = {'max_children': 0, 'max_depth': 2}
            summary = load_referral_summary(run, plan, accepted, evaluated_at=AT)
            self.assertEqual('referral-limit', summary['entries'][0]['reason'])

    def test_scope_and_case_gates_block_only_related_referrals(self):
        plan, _, accepted, _ = self.source()
        intake = plan['contract']['intake']
        intake['questions'] = [{'question_id':'clarify-target','status':'open','gates':{'mapper':False,'ticketing':False,'roles':[],'case_ids':['checkout.rapid-submit.desktop']}}]
        with tempfile.TemporaryDirectory() as tmp:
            run = initialize_run_layout(Path(tmp), plan['run_id'])['run_dir']
            self.assertEqual('intake-blocked',load_referral_summary(run, plan, accepted, evaluated_at=AT)['entries'][0]['reason'])
            intake['questions'][0]['gates']['case_ids'] = []
            intake['blocked_work'] = [{'question_ids':['clarify-target'],'role_ids':[],'case_ids':[],'scope_ids':['checkout']}]
            self.assertEqual('intake-blocked',load_referral_summary(run, plan, accepted, evaluated_at=AT)['entries'][0]['reason'])
            intake['blocked_work'][0]['scope_ids'] = ['unrelated-scope']
            self.assertEqual('queued',load_referral_summary(run, plan, accepted, evaluated_at=AT)['entries'][0]['status'])

    def test_child_finding_enters_parent_triage_once_with_namespaced_evidence(self):
        plan, handoff, _, _ = self.source()
        _, source_evidence, source_candidates = _merge_handoff_content(plan, [('child.json', handoff)])
        overlay = {
            'referral_id': 'referral-test', 'child_run_id': 'child-test', 'child_run_dir': '/tmp/child-test',
            'source_handoff_digest': document_digest(handoff), 'source_receipt_digest': document_digest({'receipt':True}),
            'child_ledger_digest': document_digest({'ledger':True}), 'evidence': source_evidence, 'candidates': source_candidates,
        }
        evidence, candidates = {}, {}
        provenance = merge_referral_candidates([overlay, overlay], evidence, candidates)
        self.assertEqual(1, len(provenance))
        triage, grouped = _validate_triage(candidates, None)
        merged = _merge_findings(grouped, triage, evidence)
        self.assertEqual(1, len(merged))
        self.assertEqual(handoff['findings'][0]['identity'], merged[0]['identity'])
        self.assertEqual(1, merged[0]['occurrence']['attempts'])
        self.assertTrue(all(key.startswith('referral-evidence-') for key in evidence))
