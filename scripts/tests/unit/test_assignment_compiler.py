"""Compiled assignments preserve expertise/independence without risk-based waits."""
from __future__ import annotations
import copy
from pathlib import Path
import sys
import unittest
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from qa_harness_lib.core import HarnessError, canonical_json
from qa_harness_lib.planning.compiler import compile_plan_assignments
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
from scripts.tests.unit.test_memory_cli import run_cli
from qa_harness_lib.core import atomic_write_json, read_json


class AssignmentCompilerTests(unittest.TestCase):
    def intent(self):
        plan = plan_fixture(mode='off')
        del plan['agent_assignments']
        return plan

    def test_permutation_is_stable_and_only_needed_roles_launch(self):
        value = self.intent()
        first = compile_plan_assignments(value)
        value['coverage'].reverse()
        second = compile_plan_assignments(value)
        self.assertEqual(canonical_json(first), canonical_json(second))
        self.assertEqual({'functional', 'regression', 'ux-accessibility'}, {a['roles'][0] for a in first['agent_assignments']})
        self.assertTrue(all(not a['knowledge_depends_on_assignment_ids'] for a in first['agent_assignments']))
        self.assertNotIn('agent_assignments', value)

    def test_explicit_dependency_creates_wait_and_cycles_fail(self):
        value = self.intent()
        source, target = value['coverage'][:2]
        target['depends_on_case_ids'] = [source['case_id']]
        result = compile_plan_assignments(value)
        by_case = {case: row for row in result['agent_assignments'] for case in row['case_ids']}
        self.assertEqual([by_case[source['case_id']]['agent_id']], by_case[target['case_id']]['knowledge_depends_on_assignment_ids'])
        source['depends_on_case_ids'] = [target['case_id']]
        with self.assertRaises(HarnessError):
            compile_plan_assignments(value)

    def test_independent_cases_get_separate_physical_assignments(self):
        value = self.intent()
        source = value['coverage'][0]
        duplicate = copy.deepcopy(source)
        duplicate['case_id'] = 'checkout.independent.desktop'
        duplicate['independent_from_case_ids'] = [source['case_id']]
        value['coverage'].append(duplicate)
        result = compile_plan_assignments(value)
        by_case = {case: row['agent_id'] for row in result['agent_assignments'] for case in row['case_ids']}
        self.assertNotEqual(by_case[source['case_id']], by_case[duplicate['case_id']])

    def test_cli_plan_input_template_compiles_only_resolved_eligible_role(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            resolved = plan_fixture(mode='off')
            resolved['contract']['completion_tier'] = 'focused'
            resolved['coverage'] = resolved['coverage'][:1]
            resolved['agent_assignments'] = resolved['agent_assignments'][:1]
            refresh_plan_intake(resolved)
            run_id = resolved['run_id']
            path = workspace / 'plan-input.json'
            code, _, error = run_cli('template', '--kind', 'plan-input', '--run-id', run_id, '--out', str(path))
            self.assertEqual(0, code, error)
            intent = read_json(path)
            self.assertNotIn('agent_assignments', intent)
            self.assertEqual('explicit', intent['knowledge_policy'])
            for field in ('contract', 'coverage', 'workflows'):
                intent[field] = resolved[field]
            atomic_write_json(path, intent)
            code, _, error = run_cli('init-run', '--workspace-root', str(workspace), '--run-id', run_id, '--as-of', '2026-09-10T14:10:00Z', '--learning-mode', 'off')
            self.assertEqual(0, code, error)
            run = workspace / '.qa/runs' / run_id
            atomic_write_json(run / 'intake.json', intent['contract']['intake'])
            code, _, error = run_cli('agent-packets', '--plan', str(path), '--run-dir', str(run))
            self.assertEqual(0, code, error)
            canonical = read_json(run / 'plan.json')
            self.assertEqual('explicit', canonical['knowledge_policy'])
            self.assertEqual(1, len(canonical['agent_assignments']))
            self.assertEqual(['functional'], canonical['agent_assignments'][0]['roles'])
            self.assertTrue(canonical['agent_assignments'][0]['agent_id'].startswith('qa-agent-'))
            self.assertEqual(1, len(list((run / 'packets').glob('*/packet.json'))))
