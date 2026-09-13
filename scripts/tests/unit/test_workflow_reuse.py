"""Procedure compilation preserves current QA authority and coverage."""
from __future__ import annotations
import copy
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.memory.reuse import compile_reuse_input, validated_reuse_receipt
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_retrieval import memory_record, initialize_catalog
from scripts.tests.unit.test_memory_cli import enable_learning_workspace, initialize_run_for_plan, run_cli


class WorkflowReuseTests(unittest.TestCase):
    def setUp(self):
        self.plan = plan_fixture(mode='off')
        self.record = memory_record('workflow', self.plan)
        self.source = self.plan['contract']['intake']['discovery_boundary']['requirement_sources'][0]
        self.ref = {'memory_id': self.record['memory_id'], 'record_digest': self.record['content_digest'], 'source': self.source}
        self.session = {'as_of': '2026-09-05T12:00:00Z'}
        self.results = {'matches': [{'record': self.record}]}

    def test_whole_workflow_avoids_reauthoring_without_reusing_evidence(self):
        value = copy.deepcopy(self.plan)
        value['workflows'][0] = {'reuse': self.ref}
        output, rows = compile_reuse_input(value, self.session, self.results)
        self.assertEqual(output['coverage'], self.plan['coverage'])
        self.assertEqual(output['contract'], self.plan['contract'])
        self.assertEqual(rows[0]['status'], 'compiled')
        self.assertEqual(output['workflows'][0]['steps'][0]['execution'], self.plan['workflows'][0]['steps'][0]['execution'])
        self.assertEqual(output['workflows'][0]['steps'][0]['source'], self.source)
        qh.validate_plan(output)

    def test_related_workflow_reuses_only_requested_step(self):
        value = copy.deepcopy(self.plan)
        first = value['workflows'][0]['steps'][0]
        remaining = copy.deepcopy(value['workflows'][0]['steps'][1:])
        value['workflows'][0]['steps'][0] = {'reuse': {**self.ref, 'step_id': first['step_id']}}
        output, rows = compile_reuse_input(value, self.session, self.results)
        self.assertEqual(output['workflows'][0]['steps'][1:], remaining)
        self.assertEqual(rows[0]['kind'], 'segment')
        self.assertEqual(output['coverage'], self.plan['coverage'])

    def test_stale_or_missing_record_requires_targeted_fallback(self):
        for results in ({'matches': []}, self.results):
            value = copy.deepcopy(self.plan)
            value['workflows'][0] = {'reuse': {**self.ref, 'record_digest': 'sha256:' + '0' * 64}}
            with self.assertRaises(qh.HarnessError):
                compile_reuse_input(value, self.session, results)
            value['workflows'][0]['fallback'] = self.plan['workflows'][0]
            output, rows = compile_reuse_input(value, self.session, results)
            self.assertEqual(output, self.plan)
            self.assertEqual(rows[0]['status'], 'fallback')

    def test_current_requirement_source_is_mandatory(self):
        value = copy.deepcopy(self.plan)
        value['workflows'][0] = {'reuse': {**self.ref, 'source': {'kind': 'browser-observation', 'reference': 'old-run'}}}
        with self.assertRaises(qh.HarnessError):
            compile_reuse_input(value, self.session, self.results)

    def test_expiry_and_persona_mismatch_do_not_compile(self):
        value = copy.deepcopy(self.plan)
        value['workflows'][0] = {'reuse': self.ref}
        with self.assertRaises(qh.HarnessError):
            compile_reuse_input(value, {'as_of': '2030-01-01T12:00:00Z'}, self.results)
        value['contract']['intake']['discovery_boundary']['persona_id'] = 'another-user'
        with self.assertRaises(qh.HarnessError):
            compile_reuse_input(value, self.session, self.results)

    def test_ambiguous_auto_match_and_missing_prerequisites_are_rejected(self):
        value = copy.deepcopy(self.plan)
        value['workflows'][0] = {'workflow_id': self.plan['workflows'][0]['workflow_id'], 'source': self.source}
        duplicate = copy.deepcopy(self.record)
        duplicate['memory_id'] += '-duplicate'
        with self.assertRaises(qh.HarnessError):
            compile_reuse_input(value, self.session, {'matches': [{'record': self.record}, {'record': duplicate}]})
        value = copy.deepcopy(self.plan)
        first = value['workflows'][0]['steps'][0]
        value['workflows'][0]['steps'][0] = {'reuse': {**self.ref, 'step_id': first['step_id']}}
        value['workflows'][0]['prerequisites'] = []
        with self.assertRaises(qh.HarnessError):
            compile_reuse_input(value, self.session, self.results)

    def test_route_bindings_reject_scope_escape_and_cascades(self):
        from qa_harness_lib.memory.reuse import _route_bind
        step = {'action': 'Open product', 'expected_state': 'Visible', 'execution': [
            {'target': {'kind': 'url', 'value': 'https://shop.example/a'}, 'expected': {'predicate': 'url-equals', 'value': 'https://shop.example/a'}}
        ]}
        for bindings, origins in (([{'from':'/a','to':'//evil.example'}], ['https://shop.example']),
                                  ([{'from':'/a','to':'/b'}], ['https://other.example']),
                                  ([{'from':'/a','to':'/b'}, {'from':'/b','to':'/c'}], ['https://shop.example'])):
            with self.assertRaises(qh.HarnessError):
                _route_bind(copy.deepcopy(step), bindings, origins)
        _route_bind(step, [{'from':'/a','to':'/b'}], ['https://shop.example'])
        self.assertEqual(step['execution'][0]['expected']['value'], 'https://shop.example/b')

    def test_real_cli_opt_in_receipt_is_bound_and_tamper_evident(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            memory = enable_learning_workspace(workspace, mode='read-only')
            config = qh.read_json(workspace / '.qa/config.json')
            config['memory']['workflow_reuse'] = True
            qh.atomic_write_json(workspace / '.qa/config.json', qh.seal_artifact(config))
            initialize_catalog(memory, records=[self.record])
            run = initialize_run_for_plan(workspace, self.plan)
            qh.atomic_write_json(run / 'intake.json', self.plan['contract']['intake'])
            qh.recall_mapper_memory(run, self.plan['contract']['intake'])
            self.assertTrue((run / 'learning/reuse-catalog.json').is_file())
            value = copy.deepcopy(self.plan)
            value['workflows'][0] = {'reuse': self.ref}
            qh.atomic_write_json(run / 'plan-input.json', value)
            code, _, errors = run_cli('agent-packets', '--plan', str(run / 'plan-input.json'), '--run-dir', str(run))
            self.assertEqual(code, 0, errors)
            plan = qh.read_json(run / 'plan.json')
            receipt = validated_reuse_receipt(run, plan)
            self.assertFalse(receipt['current_evidence'])
            self.assertEqual(receipt['coverage_digest'], qh.document_digest(value['coverage']))
            receipt['decisions'][0]['step_ids'] = []
            qh.atomic_write_json(run / 'learning/reuse-receipt.json', qh.seal_artifact(receipt))
            with self.assertRaises(qh.HarnessError):
                validated_reuse_receipt(run, plan)


if __name__ == '__main__':
    unittest.main()
