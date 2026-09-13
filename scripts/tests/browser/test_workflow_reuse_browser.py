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
