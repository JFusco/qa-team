"""Real Chromium operations from recalled procedures; the target is a local fixture."""
from pathlib import Path
import tempfile
import copy
import unittest
from scripts.tests.browser.test_playwright_host import BrowserFixture
from scripts.tests.browser.test_execution_simplification_e2e import RealExecutionSimplificationTests, now, fixture_plan
from qa_harness_lib.memory.effort import reuse_summary


class WorkflowReuseBrowserTests(unittest.TestCase):
    def test_exact_and_shared_steps_execute_fresh_browser_checks(self):
        runner = RealExecutionSimplificationTests()
        with BrowserFixture() as connection:
            for kind in ('exact','segment'):
                with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                    workflow = fixture_plan(connection)['workflows'][0]
                    recalled = None
                    if kind == 'segment':
                        destination = connection['origin'] + '/products/b'
                        workflow['steps'][0]['execution'].insert(0, {'operation_id':'open-product','action':'navigate','target':{'kind':'url','value':destination},'parameters':{},'expected':{'predicate':'url-equals','value':destination},'mutation':'none','timeout_ms':2000})
                        recalled = copy.deepcopy(workflow)
                        operation = recalled['steps'][0]['execution'][0]
                        operation['target']['value'] = connection['origin'] + '/products/a'
                        operation['expected']['value'] = operation['target']['value']
                    plan, run, aid = runner.prepare_run(Path(tmp), connection, reuse_kind=kind, workflow_override=workflow, recalled_workflow=recalled, route_bindings=[{'from':'/products/a','to':'/products/b'}] if recalled else None)
                    result = runner.cli('execute-browser-queue','--run-dir',run,'--assignment-id',aid,'--cdp-endpoint',connection['endpoint'],'--max-actions','32')[-1]
                    self.assertEqual(result['status'], 'released', result)
                    self.assertEqual(result['completed_actions'], 3 if kind == 'segment' else 2)
                    report = reuse_summary(run)
                    self.assertEqual(report['compiled'], 1)
                    self.assertEqual(report['reusedSteps'], 1)
                    self.assertEqual(report['decisions'][0]['executionStatus'], 'exercised')
                    self.assertEqual(report['decisions'][0]['productConformance'], 'pass')
                    self.assertEqual(report['browserCalls'], 3 if kind == 'segment' else 2)
                    self.assertEqual(report['savingsStatus'], 'not-measured')
                    self.assertEqual(report['inputTokens'], None)
                    batch = runner.cli('run-next','--run-dir',run,'--evaluated-at',now())[0]
                    self.assertTrue(batch['actions'])


    def test_valid_reuse_still_detects_current_product_mismatch(self):
        # This local fixture currently says Pending. A valid remembered recipe
        # expecting Ready must observe that mismatch rather than inherit a pass.
        runner = RealExecutionSimplificationTests()
        with BrowserFixture() as connection, tempfile.TemporaryDirectory() as tmp:
            workflow = fixture_plan(connection)['workflows'][0]
            step = workflow['steps'][0]
            step['action'] = 'Inspect the current status.'
            step['expected_state'] = 'Status is Ready.'
            step['execution'] = [{
                'operation_id': 'inspect-status', 'action': 'assert-text',
                'target': {'kind': 'css', 'value': '#status'}, 'parameters': {'value': 'Ready'},
                'expected': {'predicate': 'text-equals', 'value': 'Ready'},
                'mutation': 'none', 'timeout_ms': 150,
            }]
            _, run, aid = runner.prepare_run(Path(tmp), connection, reuse_kind='exact', workflow_override=workflow)
            result = runner.cli('execute-browser-queue', '--run-dir', run, '--assignment-id', aid, '--cdp-endpoint', connection['endpoint'], '--max-actions', '32')[-1]
            self.assertEqual('expectation-mismatch', result['status'], result)
            self.assertTrue(result['ok'])
            summary = reuse_summary(run)
            self.assertEqual(1, summary['compiled'])
            self.assertEqual(2, summary['browserCalls'])
            self.assertEqual('exercised', summary['decisions'][0]['executionStatus'])
            self.assertEqual('fail', summary['decisions'][0]['productConformance'])
            import qa_harness as qh
            state = qh.read_json(run / 'orchestration/state.json')
            actual = state['browser_calls'][-1]['after']
            self.assertEqual('mismatched', actual['expectation_outcome'])
            self.assertEqual({'predicate': 'text-equals', 'value': 'Pending'}, actual['observed'])
            self.assertNotEqual('pass', qh.read_json(run / 'report.json').get('product_verdict'))
