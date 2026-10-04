"""Native discovery boundaries under an explicitly controlled host fixture."""
from __future__ import annotations

import copy
import tempfile
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))

import qa_harness as qh
from qa_harness_lib.cli.mapper_discovery_commands import apply_mapper_draft
from qa_harness_lib.orchestration.mapper_discovery import ROOT, load_resource, packet_context, read_native, round_path, write_native
from qa_harness_lib.orchestration.mapper_discovery_executor import execute_mapper_discovery
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_cli import initialize_run_for_plan, run_cli
from scripts.tests.unit.mapper_discovery_fixture import execute_round, prepare_resource, submit_draft


class MapperDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.plan = plan_fixture(mode="off")
        self.run = initialize_run_for_plan(Path(self.temporary.name), self.plan, as_of="2026-10-04T14:00:00Z")
        intake = copy.deepcopy(self.plan["contract"]["intake"])
        intake.pop("content_digest")
        for row in intake["role_assessments"]:
            if row["role"] == "mapper":
                row["status"] = "required"
        self.intake = qh.seal_artifact(intake)
        qh.atomic_write_json(self.run / "intake.json", self.intake)
        packet = qh.build_mapper_packet(self.intake)
        qh.atomic_write_json(self.run / "mapper-packet.json", packet)
        self.resource = prepare_resource(self.run, self.intake)

    def workflow(self):
        source = self.intake["discovery_boundary"]["requirement_sources"][0]
        return [{"workflow_id": "authority", "title": "Observe learning authority", "prerequisites": [],
            "entry_step_ids": ["read"], "terminal_step_ids": ["read"], "transitions": [],
            "steps": [{"step_id": "read", "action": "Read requested learning authority", "expected_state": "read-only", "source": source,
                "execution": [{"operation_id": "authority", "action": "assert-text", "target": {"kind": "text", "value": "read-write"},
                    "parameters": {"value": "read-only"}, "expected": {"predicate": "text-equals", "value": "read-only"}, "mutation": "none", "timeout_ms": 1000}]}]}]

    def complete(self):
        execute_round(self.run, self.resource)
        submit_draft(self.run, self.workflow())
        return read_native(self.run, "mapper-result.json")

    def test_required_mapper_starts_without_plan_or_assignment(self):
        # Failure: discovery is accidentally gated on post-plan browser ownership.
        self.assertFalse((self.run / "plan.json").exists())
        code, output, errors = run_cli("run-next", "--run-dir", str(self.run), "--evaluated-at", "2026-10-04T14:05:00Z")
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0]["actions"][0]["reason_code"], "mapper-discovery-required")
        self.assertFalse((self.run / "orchestration/state.json").exists())

    def test_native_complete_accepts_independent_expected_value_and_prefills_template(self):
        # Failure: actual read-write observation silently becomes expected behavior.
        result = self.complete()
        self.assertEqual(result["workflows"][0]["steps"][0]["execution"][0]["expected"]["value"], "read-only")
        self.assertEqual(result["memory_probe_results"], [])
        context = packet_context(self.run)
        receipt = qh.build_mapper_validation_receipt(result, context["packet"], context["source_intake"], run_dir=self.run, evaluated_at="2026-10-04T14:06:00Z")
        write_native(self.run, "orchestration/mapper-validation.json", receipt)
        self.assertEqual(receipt["validation_scope"], "native-host-discovery-provenance")
        code, output, errors = run_cli("run-next", "--run-dir", str(self.run), "--evaluated-at", "2026-10-04T14:07:00Z")
        self.assertEqual(code, 0, errors)
        action = output[0]["actions"][0]
        self.assertEqual(action["reason_code"], "plan-required")
        template = read_native(self.run, "plan-input-template.json")
        self.assertEqual(template["contract"]["discovery"], result["discovery"])
        self.assertEqual(template["workflows"], result["workflows"])
        self.assertFalse((self.run / "plan-input.json").exists())

    def test_blocked_draft_after_seed_keeps_evidence_without_result_or_plan(self):
        execute_round(self.run, self.resource)
        result = submit_draft(self.run, [], disposition="blocked")
        self.assertEqual(result["reason"], "mapper-discovery-blocked")
        code, output, errors = run_cli("run-next", "--run-dir", str(self.run), "--evaluated-at", "2026-10-04T14:05:00Z")
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0]["disposition"], "blocked")
        self.assertEqual(output[0]["actions"], [])
        for path in ["mapper-result.json", "orchestration/mapper-validation.json", "plan.json"]:
            self.assertFalse((self.run/path).exists())
        self.assertEqual(read_native(self.run, "report.json")["status"], "pending")

    def test_started_attempt_without_receipt_never_repeats_browser_work(self):
        actions = read_native(self.run, round_path(1)/"actions.json")
        write_native(self.run, round_path(1)/"starts/attempt.json", {"actions_digest": qh.document_digest(actions)})
        with patch('qa_harness_lib.orchestration.mapper_discovery_executor.make_browser_host') as factory:
            output = []
            execute_mapper_discovery(SimpleNamespace(run_dir=self.run, round=1, cdp_endpoint=self.resource["endpoint"], max_actions=4), output.append)
        factory.assert_not_called()
        self.assertEqual(output[-1]["reason"], "mapper-discovery-reconciliation-required")
        self.assertEqual(output[-1]["cleanup"], "pending")

    def test_lost_atomic_admission_race_never_creates_another_adapter(self):
        # Failure: simultaneous workers both attach after reusing identical start bytes.
        def competing_admission(run, path, value):
            created = write_native(run, path, value)
            return False if path.name == 'attempt.json' else created
        with patch('qa_harness_lib.orchestration.mapper_discovery_executor.write_native', side_effect=competing_admission), patch('qa_harness_lib.orchestration.mapper_discovery_executor.make_browser_host') as factory:
            output = []
            execute_mapper_discovery(SimpleNamespace(run_dir=self.run, round=1, cdp_endpoint=self.resource['endpoint'], max_actions=4), output.append)
        factory.assert_not_called()
        self.assertEqual('mapper-discovery-reconciliation-required', output[-1]['reason'])
        self.assertEqual('pending', output[-1]['cleanup'])

    def test_sealed_round_reuses_evidence_without_attaching(self):
        execute_round(self.run, self.resource)
        with patch('qa_harness_lib.orchestration.mapper_discovery_executor.make_browser_host') as factory:
            output = []
            execute_mapper_discovery(SimpleNamespace(run_dir=self.run, round=1, cdp_endpoint=self.resource["endpoint"], max_actions=4), output.append)
        factory.assert_not_called()
        self.assertTrue(output[-1]["reused"])

    def test_unconfirmed_teardown_cannot_seal_round_or_accept_mapper(self):
        _, output = execute_round(self.run, self.resource, cleanup=False)
        self.assertEqual(output["reason"], "mapper-discovery-reconciliation-required")
        self.assertFalse((self.run/round_path(1)/"receipt.json").exists())
        self.assertTrue((self.run/round_path(1)/"observations/0002.json").exists())

    def test_three_rounds_stop_on_another_probe_without_result(self):
        for number in range(1, 4):
            execute_round(self.run, self.resource, number)
            output = submit_draft(self.run, [], number=number, disposition="probe", operations=[{"action": "inspect-page", "target": {"kind": "document"}, "timeout_ms": 1000}])
        self.assertEqual(output["reason"], "mapper-discovery-limit-reached")
        self.assertFalse((self.run/"mapper-result.json").exists())

    def test_observation_substitution_rejects_result_even_with_unchanged_descriptor(self):
        result = self.complete()
        context = packet_context(self.run)
        path = round_path(1)/"observations/0002.json"
        changed = read_native(self.run, path)
        changed["snapshot"] = "Substituted observation"
        qh.atomic_write_json(self.run/path, changed)
        with self.assertRaises(qh.HarnessError):
            qh.validate_mapper_result(result, context["packet"], context["source_intake"], run_dir=self.run)

    def test_unsupported_or_unobserved_workflow_fails_before_result(self):
        execute_round(self.run, self.resource)
        operations = [
            {"action": "fill", "target": {"kind": "label", "value": "Name"}, "parameters": {"value": "Changed"}},
            {"action": "navigate", "target": {"kind": "url", "value": "https://example.test/unobserved"}, "parameters": {}},
            {"action": "click", "target": {"kind": "role", "role": "button", "name": "Open project", "exact": True}, "parameters": {"destination": "https://example.test/project"}},
        ]
        for operation in operations:
            with self.subTest(action=operation["action"]):
                workflows = self.workflow()
                workflows[0]["steps"][0]["execution"][0].update(operation)
                draft = {"round": 1, "authority_digest": qh.document_digest(read_native(self.run, round_path(1)/"receipt.json")), "disposition": "complete", "operations": [], "workflows": workflows, "reasons": ["Fixture"], "unknowns": []}
                qh.atomic_write_json(self.run/round_path(1)/"draft.json", draft)
                with self.assertRaises(qh.HarnessError):
                    apply_mapper_draft(SimpleNamespace(run_dir=self.run, round=1, input=self.run/round_path(1)/"draft.json"), lambda _: None)
                self.assertFalse((self.run/"mapper-result.json").exists())

    def test_seed_failure_preserves_stop_without_result_or_validation(self):
        _, output = execute_round(self.run, self.resource, fail=True)
        self.assertEqual('mapper-discovery-blocked', output['reason'])
        self.assertEqual('confirmed', output['cleanup'])
        for name in ('mapper-result.json', 'orchestration/mapper-validation.json', 'plan.json'):
            self.assertFalse((self.run / name).exists())

    def test_result_provenance_denies_missing_seed_descriptor_and_open_attempt(self):
        result = self.complete()
        context = packet_context(self.run)
        mutations = ('descriptor', 'missing-observation', 'missing-seed', 'open-attempt', 'symlink')
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                import shutil
                run = Path(directory).resolve() / self.run.name
                shutil.copytree(self.run, run)
                receipt_path = round_path(1) / 'receipt.json'
                observation_path = round_path(1) / 'observations/0002.json'
                if mutation == 'descriptor':
                    receipt = read_native(run, receipt_path)
                    receipt['evidence'][0]['descriptor']['summary'] = 'Invented evidence'
                    receipt.pop('content_digest')
                    qh.atomic_write_json(run / receipt_path, qh.seal_artifact(receipt))
                elif mutation == 'missing-observation':
                    (run / observation_path).unlink()
                elif mutation == 'missing-seed':
                    (run / receipt_path).unlink()
                elif mutation == 'open-attempt':
                    write_native(run, round_path(2) / 'starts/attempt.json', {'actions_digest': '0' * 64})
                else:
                    (run / observation_path).unlink()
                    (run / observation_path).symlink_to(self.run / observation_path)
                with self.assertRaises(qh.HarnessError):
                    qh.validate_mapper_result(result, context['packet'], context['source_intake'], run_dir=run)

    def test_blocked_result_and_unknown_source_cannot_be_accepted(self):
        result = self.complete()
        context = packet_context(self.run)
        for field in ('blocked', 'unknown-source'):
            changed = copy.deepcopy(result)
            changed.pop('content_digest')
            if field == 'blocked':
                changed['discovery']['status'] = 'blocked'
            else:
                changed['workflows'][0]['steps'][0]['source'] = {'kind': 'browser-observation', 'reference': 'invented-evidence'}
            with self.subTest(field=field), self.assertRaises(qh.HarnessError):
                qh.validate_mapper_result(qh.seal_artifact(changed), context['packet'], context['source_intake'], run_dir=self.run)

    def test_changed_intake_invalidates_resource_before_attachment(self):
        changed = copy.deepcopy(self.intake)
        changed.pop("content_digest")
        changed["discovery_boundary"]["target"]["base_url"] += "/different-path"
        qh.atomic_write_json(self.run/"intake.json", qh.seal_artifact(changed))
        with self.assertRaises(qh.HarnessError):
            load_resource(self.run)


if __name__ == "__main__":
    unittest.main()
