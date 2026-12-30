"""Native discovery boundaries under an explicitly controlled host fixture."""
from __future__ import annotations

import copy
import json
import shutil
import tempfile
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))

import qa_harness as qh
from qa_harness_lib.cli.mapper_discovery_commands import apply_mapper_draft
from qa_harness_lib.core import verify_artifact_seal
from qa_harness_lib.orchestration.mapper_discovery import ROOT, load_resource, load_stop, packet_context, read_native, round_path, validate_resource, write_native
from qa_harness_lib.orchestration.mapper_discovery_executor import execute_mapper_discovery
from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_intake_contract import affected_targets, intake_question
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

    def complete(self, *, reasons=None, unknowns=None):
        execute_round(self.run, self.resource)
        submit_draft(self.run, self.workflow(), reasons=reasons, unknowns=unknowns)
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
        reasons = ["The requested authority workflow is observed and its supplied expectation remains read-only."]
        unknowns = ["Observed authority text differs from the supplied expectation."]
        result = self.complete(reasons=reasons, unknowns=unknowns)
        self.assertEqual(result["discovery"]["reasons"], reasons)
        self.assertEqual(result["discovery"]["unknowns"], unknowns)
        self.assertEqual(result["workflows"][0]["steps"][0]["execution"][0]["parameters"], {"value": "read-only"})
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

    def test_author_schema_binds_actions_to_native_parameter_shapes(self):
        # Failure: an advertised complete draft omits or mismatches native parameters.
        schema_path = Path(__file__).resolve().parents[3] / "scripts/schemas/mapper-draft.v17.json"
        schema = json.loads(schema_path.read_text())
        execution = schema["properties"]["workflows"]["items"]["properties"]["steps"]["items"]["properties"]["execution"]["items"]
        branches = execution.get("anyOf", [execution])
        required_fields = {
            "assert-text": "value", "assert-value": "value", "click": "destination",
            "navigate": None, "assert-visible": None, "assert-hidden": None,
            "assert-enabled": None, "assert-url": None,
        }
        for action, field in required_fields.items():
            with self.subTest(action=action):
                matching = [branch for branch in branches if action in branch["properties"]["action"]["enum"]]
                self.assertEqual(len(matching), 1)
                parameters = matching[0]["properties"]["parameters"]
                self.assertEqual(parameters.get("required", []), [field] if field else [])
                self.assertEqual(parameters["type"], "object")
                self.assertIs(parameters["additionalProperties"], False)
                self.assertEqual(set(parameters["properties"]), {field} if field else set())
                if field:
                    self.assertEqual(parameters["properties"][field]["type"], "string")

    def test_native_complete_preserves_control_value_assertion_in_result_and_template(self):
        # Failure: a control's visible option label replaces the supplied input value.
        execute_round(self.run, self.resource)
        workflows = self.workflow()
        workflows[0]["steps"][0]["expected_state"] = "read-write"
        operation = workflows[0]["steps"][0]["execution"][0]
        operation.update(action="assert-value", target={"kind": "test-id", "value": "learning-authority"},
                         parameters={"value": "read-write"}, expected={"predicate": "value-equals", "value": "read-write"})
        from scripts.tests.unit.test_assertion_contract import validate_author
        author = dict(disposition="complete", operations=[], workflows=workflows,
                      reasons=["Controlled native host fixture discovery."], unknowns=[])
        self.assertEqual(validate_author([author, dict(author, round=1), dict(author, authority_digest="forged")]),
                         [True, False, False])
        receipt = read_native(self.run, round_path(1) / "receipt.json")
        path = round_path(1) / "draft.json"
        authority = {"round": 1, "authority_digest": qh.document_digest(receipt)}
        for label, enrichment, error in (
            ("missing-authority", {"round": 1}, "missing"),
            ("missing-round", {"authority_digest": authority["authority_digest"]}, "expected an integer"),
            ("stale-authority", {**authority, "authority_digest": qh.document_digest("stale")}, "stale Mapper draft"),
            ("wrong-round", {**authority, "round": 2}, "stale Mapper draft"),
            ("boolean-round", {**authority, "round": True}, "expected an integer"),
            ("floating-point-round", {**authority, "round": 1.0}, "expected an integer"),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                run = Path(directory).resolve() / ".qa" / "runs" / self.run.name
                shutil.copytree(self.run, run)
                write_native(run, path, {**author, **enrichment})
                with self.assertRaisesRegex(qh.HarnessError, error):
                    apply_mapper_draft(SimpleNamespace(run_dir=run, round=1, input=run / path), lambda _: None)
                self.assertFalse((run / "mapper-result.json").exists())
                self.assertFalse((run / round_path(2)).exists())
        write_native(self.run, path, {**author, **authority})
        apply_mapper_draft(SimpleNamespace(run_dir=self.run, round=1, input=self.run/path), lambda _: None)
        result = read_native(self.run, "mapper-result.json")
        self.assertEqual(result["workflows"], workflows)
        context = packet_context(self.run)
        receipt = qh.build_mapper_validation_receipt(result, context["packet"], context["source_intake"], run_dir=self.run, evaluated_at="2026-10-04T14:06:00Z")
        write_native(self.run, "orchestration/mapper-validation.json", receipt)
        code, output, errors = run_cli("run-next", "--run-dir", str(self.run), "--evaluated-at", "2026-10-04T14:07:00Z")
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0]["actions"][0]["reason_code"], "plan-required")
        self.assertEqual(read_native(self.run, "plan-input-template.json")["workflows"], workflows)
        self.assertFalse((self.run / "plan-input.json").exists())

    def test_invalid_assertion_parameters_fail_before_native_acceptance_or_continuation(self):
        # Failure: schema-valid empty parameters bypass the native value requirement.
        execute_round(self.run, self.resource)
        original = {p.relative_to(self.run): p.read_bytes() for p in self.run.rglob("*") if p.is_file()}
        invalid_parameters = {"missing-value": {}, "destination-instead-of-value": {"destination": "https://example.test/project"},
                              "non-string-value": {"value": True}}
        for action in ("assert-text", "assert-value"):
            for case, parameters in invalid_parameters.items():
                with self.subTest(action=action, case=case), tempfile.TemporaryDirectory() as directory:
                    run = Path(directory).resolve() / ".qa" / "runs" / self.run.name
                    shutil.copytree(self.run, run)
                    workflows = self.workflow()
                    operation = workflows[0]["steps"][0]["execution"][0]
                    operation.update(action=action, parameters=parameters)
                    if action == "assert-value":
                        operation.update(target={"kind": "test-id", "value": "learning-authority"},
                                         expected={"predicate": "value-equals", "value": "read-only"})
                    with patch('qa_harness_lib.orchestration.mapper_discovery_executor.make_browser_host') as factory:
                        with self.assertRaises(qh.HarnessError) as raised:
                            submit_draft(run, workflows)
                    self.assertTrue(raised.exception.path.startswith("mapper-draft.workflows[0].steps[0].execution[0].parameters"))
                    factory.assert_not_called()
                    current = {p.relative_to(run) for p in run.rglob("*") if p.is_file()}
                    self.assertEqual(current - set(original), {round_path(1) / "draft.json"})
                    for path, data in original.items():
                        self.assertEqual((run / path).read_bytes(), data, str(path))

    def test_post_discovery_intake_revision_preserves_authority_and_refreshes_template(self):
        result = self.complete()
        context = packet_context(self.run)
        receipt = qh.build_mapper_validation_receipt(result, context["packet"], context["source_intake"], run_dir=self.run, evaluated_at="2026-10-04T14:06:00Z")
        write_native(self.run, "orchestration/mapper-validation.json", receipt)
        arguments = ("run-next", "--run-dir", str(self.run), "--evaluated-at", "2026-10-04T14:07:00Z")
        code, output, errors = run_cli(*arguments)
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0]["actions"][0]["reason_code"], "plan-required")
        self.assertEqual(read_native(self.run, "plan-input-template.json")["contract"]["intake"], self.intake)
        sealed_bytes = {path: path.read_bytes() for path in [
            self.run / "mapper-packet.json", self.run / "mapper-result.json",
            self.run / "orchestration/mapper-validation.json",
            *sorted((self.run / ROOT).rglob("*.json")),
        ]}

        revised = copy.deepcopy(self.intake)
        revised.pop("content_digest")
        revised.update(revision=self.intake["revision"] + 1,
                       previous_intake_digest=self.intake["content_digest"], status="resolved")
        revised["complexity"].update(material_unknowns=True, interview_required=True)
        question = intake_question(
            "authority-expectation", stage="post-discovery", source_kind="browser-observation",
            source_reference="mapper-r0001-o0002", roles=["functional"],
            targets=affected_targets(workflow_ids=["authority"], role_ids=["functional"]),
        )
        question.update(status="answered", answer="documented-only",
                        answer_source=self.intake["discovery_boundary"]["requirement_sources"][0])
        revised["questions"].append(question)
        revised["batches"].append({"batch_id": "authority-follow-up", "stage": "post-discovery",
                                   "question_ids": [question["question_id"]]})
        revised = qh.seal_artifact(revised)
        (self.run / "intake.json").rename(self.run / "intake.previous.json")
        qh.atomic_write_json(self.run / "intake.json", revised)
        qh.validate_intake(revised, previous_intake=self.intake)

        code, output, errors = run_cli(*arguments)
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0]["actions"][0]["reason_code"], "plan-required")
        template = read_native(self.run, "plan-input-template.json")
        self.assertEqual(template["contract"]["intake"], revised)
        self.assertEqual(template["contract"]["discovery"], result["discovery"])
        self.assertEqual(template["workflows"], result["workflows"])
        self.assertEqual(output[0]["actions"][0]["required_input"]["path"], str(self.run / "plan-input.json"))
        self.assertFalse((self.run / "plan-input.json").exists())
        context = packet_context(self.run)
        self.assertEqual(qh.validate_mapper_result(result, context["packet"], context["source_intake"], run_dir=self.run), result)
        authority = qh.require_mapper_execution_authority(self.run, context["packet"], context["source_intake"])
        self.assertEqual(authority["receipt"], receipt)
        for path, original in sealed_bytes.items():
            self.assertEqual(path.read_bytes(), original, str(path))
        with patch('qa_harness_lib.orchestration.run_next_preplan.atomic_write_json') as writer:
            code, output, errors = run_cli(*arguments)
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0]["actions"][0]["reason_code"], "plan-required")
        writer.assert_not_called()

        unsealed = copy.deepcopy(self.resource)
        unsealed.pop("content_digest")
        with self.assertRaises(qh.HarnessError):
            validate_resource(unsealed, self.run, sealed=False)
        unsealed["intake_digest"] = qh.document_digest(revised)
        validate_resource(unsealed, self.run, sealed=False)
        unsealed["intake_digest"] = "0" * 64
        with self.assertRaises(qh.HarnessError):
            validate_resource(qh.seal_artifact(unsealed), self.run)

    def test_sealed_resource_rejects_missing_or_detached_intake_predecessor(self):
        revised = copy.deepcopy(self.intake)
        revised.pop("content_digest")
        revised.update(revision=2, previous_intake_digest=self.intake["content_digest"])
        qh.atomic_write_json(self.run / "intake.json", qh.seal_artifact(revised))
        with self.assertRaises(qh.HarnessError):
            load_resource(self.run)
        detached = copy.deepcopy(self.intake)
        detached.pop("content_digest")
        detached["complexity"]["reasons"] = ["A different sealed predecessor."]
        qh.atomic_write_json(self.run / "intake.previous.json", qh.seal_artifact(detached))
        with self.assertRaises(qh.HarnessError):
            load_resource(self.run)

    def test_blocked_draft_after_seed_keeps_evidence_without_result_or_plan(self):
        execute_round(self.run, self.resource)
        sealed_bytes = {p: p.read_bytes() for p in (self.run / ROOT).rglob("*.json")}
        reasons = ["The supplied sources do not resolve the observed authority mismatch."]
        unknowns = ["The expected authority for the requested workflow remains unresolved."]
        result = submit_draft(self.run, [], disposition="blocked", reasons=reasons, unknowns=unknowns)
        self.assertEqual(result["reason"], "mapper-discovery-blocked")
        stop = load_stop(self.run)
        self.assertEqual(stop["reasons"], reasons)
        self.assertEqual(stop["unknowns"], unknowns)
        for path, original in sealed_bytes.items():
            self.assertEqual(path.read_bytes(), original, str(path))
        code, output, errors = run_cli("run-next", "--run-dir", str(self.run), "--evaluated-at", "2026-10-04T14:05:00Z")
        self.assertEqual(code, 0, errors)
        self.assertEqual(output[0]["disposition"], "blocked")
        self.assertEqual(output[0]["actions"], [])
        for path in ["mapper-result.json", "orchestration/mapper-validation.json", "plan.json"]:
            self.assertFalse((self.run/path).exists())
        self.assertEqual(read_native(self.run, "report.json")["status"], "pending")

    def test_explained_probe_creates_only_next_actions_bound_to_the_seed_receipt(self):
        execute_round(self.run, self.resource)
        receipt = read_native(self.run, round_path(1) / "receipt.json")
        link = read_native(self.run, round_path(1) / "observations/0002.json")["links"][0]
        operations = [
            {"action": "navigate", "target": {"kind": "url", "value": link["origin"] + link["path"]}, "timeout_ms": 1000},
            {"action": "inspect-page", "target": {"kind": "document"}, "timeout_ms": 1000},
        ]
        original = {p.relative_to(self.run): p.read_bytes() for p in self.run.rglob("*") if p.is_file()}
        with patch('qa_harness_lib.orchestration.mapper_discovery_executor.make_browser_host') as factory:
            output = submit_draft(self.run, [], disposition="probe", operations=operations,
                                  reasons=["Inspect the observed project link before defining the requested workflow."],
                                  unknowns=["The linked project page has not been inspected."])
        factory.assert_not_called()
        self.assertEqual(output, {"ok": True, "status": "probe", "round": 2})
        actions = read_native(self.run, round_path(2) / "actions.json")
        verify_artifact_seal(actions, "mapper-discovery-actions")
        self.assertEqual(actions["previous_receipt_digest"], qh.document_digest(receipt))
        self.assertEqual(actions["resource_digest"], qh.document_digest(self.resource))
        self.assertEqual(actions["operations"], operations)
        self.assertEqual(actions["round"], 2)
        current = {p.relative_to(self.run) for p in self.run.rglob("*") if p.is_file()}
        self.assertEqual(current - set(original), {round_path(1) / "draft.json", round_path(2) / "actions.json"})
        for path, data in original.items():
            self.assertEqual((self.run / path).read_bytes(), data, str(path))

    def test_empty_reasons_for_every_disposition_fail_before_native_continuation(self):
        execute_round(self.run, self.resource)
        original = {p.relative_to(self.run): p.read_bytes() for p in self.run.rglob("*") if p.is_file()}
        for disposition in ("probe", "complete", "blocked"):
            with self.subTest(disposition=disposition), tempfile.TemporaryDirectory() as directory:
                run = Path(directory).resolve() / ".qa" / "runs" / self.run.name
                shutil.copytree(self.run, run)
                operations = [{"action": "inspect-page", "target": {"kind": "document"}, "timeout_ms": 1000}] if disposition == "probe" else []
                workflows = self.workflow() if disposition == "complete" else []
                with patch('qa_harness_lib.orchestration.mapper_discovery_executor.make_browser_host') as factory:
                    with self.assertRaisesRegex(qh.HarnessError, "array must not be empty") as raised:
                        submit_draft(run, workflows, disposition=disposition, operations=operations, reasons=[])
                self.assertEqual(raised.exception.path, "mapper-draft.reasons")
                factory.assert_not_called()
                current = {p.relative_to(run) for p in run.rglob("*") if p.is_file()}
                self.assertEqual(current - set(original), {round_path(1) / "draft.json"})
                for path, data in original.items():
                    self.assertEqual((run / path).read_bytes(), data, str(path))

    def test_stop_validator_rejects_empty_reasons_even_with_a_valid_seal(self):
        execute_round(self.run, self.resource)
        submit_draft(self.run, [], disposition="blocked", reasons=["The supplied authority expectation remains unresolved."])
        changed = read_native(self.run, ROOT / "stop.json")
        changed.pop("content_digest")
        changed["reasons"] = []
        qh.atomic_write_json(self.run / ROOT / "stop.json", qh.seal_artifact(changed))
        with self.assertRaisesRegex(qh.HarnessError, "array must not be empty") as raised:
            load_stop(self.run)
        self.assertEqual(raised.exception.path, "discovery-stop.reasons")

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
            sealed_bytes = {p: p.read_bytes() for p in (self.run / ROOT).rglob("*.json")}
            reasons = [f"Round {number} needs another inspection to resolve the supplied workflow expectation."]
            unknowns = ["The workflow expectation remains unresolved."]
            output = submit_draft(self.run, [], number=number, disposition="probe", operations=[{"action": "inspect-page", "target": {"kind": "document"}, "timeout_ms": 1000}], reasons=reasons, unknowns=unknowns)
            for path, original in sealed_bytes.items():
                self.assertEqual(path.read_bytes(), original, str(path))
        self.assertEqual(output["reason"], "mapper-discovery-limit-reached")
        stop = load_stop(self.run)
        self.assertEqual(stop["round"], 3)
        self.assertEqual(stop["reasons"], reasons)
        self.assertEqual(stop["unknowns"], unknowns)
        self.assertFalse((self.run / ROOT / "rounds/0004/actions.json").exists())
        for path in ("mapper-result.json", "orchestration/mapper-validation.json", "plan.json"):
            self.assertFalse((self.run / path).exists())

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

    def test_result_rejects_blocked_discovery_empty_reasons_and_unknown_sources(self):
        result = self.complete()
        context = packet_context(self.run)
        for field in ('blocked', 'empty-reasons', 'unknown-source'):
            changed = copy.deepcopy(result)
            changed.pop('content_digest')
            if field == 'blocked':
                changed['discovery']['status'] = 'blocked'
            elif field == 'empty-reasons':
                changed['discovery']['reasons'] = []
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
