"""Companion choices stay scoped to the plan and cannot grant browser authority."""
from __future__ import annotations

import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from qa_harness_lib.core import HarnessError
from qa_harness_lib.planning.companions import project_companions, validate_companion_requests
from qa_harness_lib.planning.execution import validate_step_execution
from qa_harness_lib.planning.plan import validate_plan
from qa_harness_lib.planning.routing import build_agent_packets, validate_agent_packet
from scripts.tests.unit.harness_plan_fixtures import plan_fixture


class CompanionContractTests(unittest.TestCase):
    def test_plain_smoke_has_no_extra_skills(self):
        self.assertEqual([], project_companions({}, ['case-a'], [{'action': 'click'}]))

    def test_request_only_reaches_selected_cases(self):
        contract = {'companion_requests': [{'skill': 'verification', 'reason': 'Check persistence', 'case_ids': ['case-a']}]}
        self.assertEqual([], project_companions(contract, ['case-b'], []))
        self.assertEqual('verification', project_companions(contract, ['case-a'], [])[0]['skill'])

    def test_diagnostic_routing_is_deterministic_and_minimal(self):
        selected = project_companions({'browser_backend': 'agent-browser'}, ['case-a'], [{'action': 'heap-snapshot'}])
        self.assertEqual(['agent-browser', 'chrome-devtools', 'memory-leak-debugging'], [row['skill'] for row in selected])

    def test_invalid_skill_case_and_backend_are_rejected(self):
        for contract in ({'browser_backend': 'unknown'}, {'companion_requests': [
            {'skill': 'verification', 'reason': 'Check', 'case_ids': ['not-planned']}]}):
            with self.assertRaises(HarnessError):
                validate_companion_requests(contract, {'case-a'})

    def test_packet_carries_backend_and_rejects_tampering(self):
        plan = plan_fixture(mode='off')
        plan['contract']['browser_backend'] = 'agent-browser'
        plan = validate_plan(plan)
        packet = build_agent_packets(plan)['packets'][0]
        self.assertEqual('agent-browser', packet['contract']['browser_backend'])
        validate_agent_packet(packet, plan)
        changed = copy.deepcopy(packet)
        changed['companions'] = []
        with self.assertRaises(HarnessError):
            validate_agent_packet(changed, plan)

    def diagnostic(self):
        return {'operation_id': 'capture', 'action': 'inspect-console', 'target': {'kind': 'document'},
                'parameters': {'artifact_id': 'console-one'},
                'expected': {'predicate': 'diagnostic-status', 'value': 'captured'}, 'mutation': 'none', 'timeout_ms': 10000}

    def test_diagnostics_are_typed_and_reject_path_injection(self):
        action = self.diagnostic()
        validate_step_execution([action], 'test')
        action['parameters']['artifact_id'] = '../outside'
        with self.assertRaises(HarnessError):
            validate_step_execution([action], 'test')

    def test_diagnostics_cannot_authorize_application_mutation(self):
        action = self.diagnostic()
        action['mutation'] = 'delete'
        with self.assertRaises(HarnessError):
            validate_step_execution([action], 'test')

    def test_recovery_requires_visible_persona_check(self):
        action = self.diagnostic()
        action.update(action='session-save', parameters={'persona_id': 'buyer'},
                      expected={'predicate': 'session-status', 'value': 'saved'})
        with self.assertRaises(HarnessError):
            validate_step_execution([action], 'test')
        action['parameters']['persona_check'] = {'target': {'kind': 'test-id', 'value': 'signed-in-user'}, 'value': 'Buyer'}
        validate_step_execution([action], 'test')


if __name__ == '__main__':
    unittest.main()
