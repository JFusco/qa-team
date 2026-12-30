"""Real Lead CDP fallback: compiled intent through executed browser proof and report."""
from __future__ import annotations
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh  # noqa: E402
from qa_harness_lib.planning.compiler import compile_plan_assignments  # noqa: E402
from scripts.tests.browser.test_playwright_host import BrowserFixture  # noqa: E402
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake  # noqa: E402
from scripts.tests.unit.test_memory_cli import run_cli  # noqa: E402


def now():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')


def fixture_plan(connection):
    plan = plan_fixture(mode='off')
    plan['contract']['target']['base_url'] = connection['origin']
    plan['contract']['target']['allowed_origins'] = connection.get('origins', [connection['origin']])
    plan['contract']['completion_tier'] = 'focused'
    plan['contract']['objective'] = 'Verify the local Name input is visible.'
    plan['contract']['scope'][0]['critical'] = False
    plan['contract']['safety'] = {'mutation_policy':'read-only', 'test_data_namespace':'qa-fixture', 'forbidden_actions':['real-purchase'], 'cleanup':'not-required'}
    plan['contract']['capture'] = {'screenshots':'off'}
    case = plan['coverage'][0]
    case.update(title='Name field is visible', critical=False, risk='low', required_evidence=['ui'], expected_invariants=['name-input-visible'])
    case.pop('capture_spec_id', None)
    case['checkpoints'] = [case['checkpoints'][0]]
    plan['coverage'] = [case]
    workflow = plan['workflows'][0]
    workflow['prerequisites'] = []
    workflow['steps'] = [workflow['steps'][0]]
    step = workflow['steps'][0]
    step['action'] = 'Inspect the Name input.'
    step['expected_state'] = 'Name input is visible.'
    step['execution'] = [{'operation_id':'inspect-name', 'action':'assert-visible', 'target':{'kind':'label','value':'Name','exact':True}, 'parameters':{}, 'expected':{'predicate':'visible','value':True}, 'mutation':'none','timeout_ms':2000}]
    workflow['terminal_step_ids'] = workflow['entry_step_ids']
    workflow['transitions'] = []
    plan['agent_assignments'] = [plan['agent_assignments'][0]]
    refresh_plan_intake(plan)
    del plan['agent_assignments']
    return compile_plan_assignments(plan)


def assertion_finding(case, attempt_id, evidence_ids, expected, observed):
    return {
        "candidate_id": "finding-assertion-mismatch", "case_ids": [case["case_id"]],
        "identity": {
            "scope_id": case["scope_id"], "module_id": case["module_id"], "workflow_id": case["workflow_id"],
            "route_pattern": "/", "state_id": "fixture-page",
            "action_id": case["checkpoints"][0]["workflow_step_id"],
            "failure_code": "assertion-mismatch", "expected_invariant_id": case["expected_invariants"][0],
        },
        "title": "Fixture observation differs from the requirement",
        "description": "The terminal browser assertion recorded a different observation.",
        "preconditions": ["Open the controlled fixture page."],
        "steps": [{"step": 1, "action": "Read the state at the authored assertion target."}],
        "actual": repr(observed), "expected": repr(expected),
        "attempt_ids": [attempt_id], "observed_attempt_ids": [attempt_id],
        "reproduction_mode": "deterministic", "impact": "The authored requirement is unsatisfied.",
        "severity_proposed": "low", "confidence": "confirmed",
        "anchor": {"kind": "requirement", "reference": "fixture-assertion"},
        "affected_variants": [case["variants"]], "evidence_ids": evidence_ids,
        "sensitivity": {"classification": "none", "redaction_review": "passed", "public_safe": True},
        "acceptance_criteria": [{"criterion_id": "assertion-matches", "outcome": "The observation matches the requirement."}],
        "cleanup": "not-required",
    }


class RealExecutionSimplificationTests(unittest.TestCase):
    def cli(self, *args):
        code, output, error = run_cli(*map(str, args))
        self.assertIn(code, {0, 10, 11, 12}, error)
        return output

    def prepare_run(self, workspace, connection, *, reuse_kind=None, workflow_override=None, recalled_workflow=None, route_bindings=None):
        plan = fixture_plan(connection)
        if workflow_override is not None:
            plan["workflows"][0] = workflow_override
            qh.validate_plan(plan)
        if reuse_kind:
            from scripts.tests.unit.test_memory_cli import enable_learning_workspace
            from scripts.tests.unit.test_memory_retrieval import memory_record, initialize_catalog
            memory = enable_learning_workspace(workspace, mode='read-only')
            config = qh.read_json(workspace / '.qa/config.json')
            config['memory']['workflow_reuse'] = True
            qh.atomic_write_json(workspace / '.qa/config.json', qh.seal_artifact(config))
            import copy
            seed_plan = copy.deepcopy(plan)
            if recalled_workflow is not None:
                seed_plan['workflows'][0] = recalled_workflow
            record = memory_record('workflow', seed_plan, observed_at=now())
            initialize_catalog(memory, records=[record])
        self.cli('init-run', '--workspace-root', workspace, '--run-id', plan['run_id'], '--as-of', now(), '--learning-mode','read-only' if reuse_kind else 'off')
        run = workspace / '.qa/runs' / plan['run_id']
        qh.atomic_write_json(run / 'intake.json', plan['contract']['intake'])
        import copy
        plan_input = copy.deepcopy(plan)
        if reuse_kind:
            qh.recall_mapper_memory(run, plan['contract']['intake'])
            reference = {'memory_id':record['memory_id'],'record_digest':record['content_digest'],'source':plan['contract']['intake']['discovery_boundary']['requirement_sources'][0]}
            if reuse_kind == 'exact':
                plan_input['workflows'][0] = {'workflow_id':plan['workflows'][0]['workflow_id'],'source':reference['source']}
            else:
                step_id = plan['workflows'][0]['steps'][0]['step_id']
                plan_input['workflows'][0]['steps'][0] = {'step_id':step_id,'source':reference['source'], **({'route_bindings':route_bindings} if route_bindings else {})}
        qh.atomic_write_json(workspace / 'plan-input.json', plan_input)
        self.cli('agent-packets', '--plan',workspace / 'plan-input.json','--run-dir',run)
        plan = qh.read_json(run / 'plan.json')
        assignment = plan['agent_assignments'][0]
        aid = assignment['agent_id']
        setup = {
            'lead_agent_id':'lead', 'lead':qh.build_agent_identity('lead','lead'), 'parallel_browser_execution':'auto',
            'browser_resources':[{'resource_id':'browser-live','browser_id':'playwright-cdp','tab_id':connection['target_id'], 'tab_id_source':'adapter-tab-id','browser_identity':connection['browser_identity'], 'session_aliases':[{'agent_id':'lead','session_browser_id':'live-cdp'}], 'authentication_state_id':'auth-local', 'allowed_origins':connection.get('origins', [connection['origin']]), 'capture_capability':'unavailable'}],
            'assignments':[{'assignment_id':aid, **{key:assignment[key] for key in ('title','roster_slot','task_label')},'role':'functional','browser_resource_id':'browser-live','authentication_state_id':'auth-local','mutation_keys':[],'namespace_keys':['qa-fixture'],'depends_on_assignment_ids':[],'execution_wave':0}],
        }
        qh.atomic_write_json(run / 'orchestration/setup.json', setup)
        # The shipped CDP bridge implements no worker spawning/resume protocol.
        # This true negative capability selects the existing Lead fallback.
        qh.atomic_write_json(workspace / 'bootstrap.json', {'coordination':{'checked_before_allocation':True,'mid_turn_coordinate_handoff':False,'same_turn_resume':False,'collaboration_channel':False,'max_concurrent_bindings':0,'evidence_ids':['playwright-cdp-negative-capability']},'allocations':[]})
        self.cli('browser-bootstrap-preflight','--plan',run/'plan.json','--run-dir',run,'--input',workspace/'bootstrap.json')
        self.cli('orchestration-init','--plan',run/'plan.json','--run-dir',run,'--input',run/'orchestration/setup.json')
        state = qh.read_json(run/'orchestration/state.json')
        self.cli('orchestration-schedule-ready','--run-dir',run,'--expected-state-digest',state['content_digest'])
        return plan, run, aid

    def test_real_lead_fallback_executes_and_persists_terminal_handoff(self):
        with BrowserFixture() as connection, tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            plan, run, aid = self.prepare_run(workspace, connection)
            result = self.cli('execute-browser-queue','--run-dir',run,'--assignment-id',aid,'--cdp-endpoint',connection['endpoint'],'--max-actions','32')[-1]
            self.assertEqual('released', result.get('status'), result)
            self.assertEqual(2, result['completed_actions'])
            batch = self.cli('run-next','--run-dir',run,'--evaluated-at',now())[0]
            self.assertEqual(1, len(batch['actions']), batch)
            action = batch['actions'][0]
            self.assertEqual('handoff-required', action.get('reason_code'), action)
            state = qh.read_json(run/'orchestration/state.json')
            self.assertEqual('lead-owned-degraded',state['assignment_lanes'][0]['execution_mode'])
            packet = qh.read_json(run/'packets'/aid/'packet.json')
            terminal = qh.validate_handoff_terminal_segment(state,attempt_lineage_id=packet['attempt_lineage_id'],assignment_id=aid,source_agent_id='lead')
            proof = qh.derive_handoff_execution_proof(state, plan, attempt_lineage_id=packet['attempt_lineage_id'], assignment_id=aid, source_agent_id='lead')
            action_results = [row for row in proof['action_results'] if row['checkpoint_id']=='open']
            self.assertEqual(1,len(action_results))
            self.assertEqual({'predicate':'visible','value':True}, action_results[0]['observed'])
            evidence_ids = action_results[0]['evidence_ids']
            self.assertTrue(evidence_ids)
            for evidence_id in evidence_ids:
                actual = qh.read_json(run/'observations/host'/f'{evidence_id}.json')
                self.assertEqual(connection['target_id'], actual['target_id'])
            handoff = {
                'schema_version':qh.SCHEMA_VERSION,'kind':'handoff','run_id':plan['run_id'],'packet_digest':packet['content_digest'],'attempt_lineage_id':packet['attempt_lineage_id'],
                'source':{'agent_id':'lead','model':'gpt-6-sol','reasoning_effort':'medium','roles':['functional']},
                'execution_authority':terminal,
                'executions':[{'attempt_id':'live-name-check','case_id':plan['coverage'][0]['case_id'],'status':'pass','observed_at':now(),'browser_profile':'chrome-desktop','persona':'buyer','segment_id':terminal['segment_id'], 'evidence':[{'evidence_id':eid,'kind':'ui','summary':'Actual pinned Playwright Name locator was visible on the exact CDP target.','redaction_status':'reviewed-safe'} for eid in evidence_ids], 'checkpoint_results':[{'checkpoint_id':'open','status':'pass','action_results':action_results,'evidence_ids':evidence_ids}]}],
                'findings':[], 'cleanup':{'status':'not-required','evidence':[],'artifacts':[],'notes':'Only read-only accessibility and visibility checks executed.'},
            }
            qh.atomic_write_json(Path(action['required_input']['path']), handoff)
            self.cli(*action['argv'][1:])
            for _ in range(10):
                batch = self.cli('run-next','--run-dir',run,'--evaluated-at',now())[0]
                if batch['disposition'] == 'complete':
                    break
                self.assertEqual(1,len(batch['actions']),batch)
                next_action = batch['actions'][0]
                self.assertEqual('command',next_action['action_kind'],next_action)
                self.cli(*next_action['argv'][1:])
            report = qh.read_json(run/'report.json')
            self.assertEqual('final-report',report['kind'])
            self.assertEqual('pass',report['product_verdict'])
            self.assertEqual('complete',report['completion_status'])
            self.assertEqual('complete',report['qa_orchestration_status'])
            self.assertEqual(1, report['result_handoff']['coverage']['tested'])
            self.assertEqual(1, report['result_handoff']['coverage']['passed'])
            self.assertEqual(5, report['result_handoff']['markdown'].count('## '))
            human_report = (run/'final.md').read_text(encoding='utf-8')
            self.assertIn('Verdict: **pass**', human_report)
            self.assertTrue(human_report.endswith(report['result_handoff']['markdown']))
            self.assertEqual(1,len(qh.read_json(run/'ledger.json')['coverage']))
            final_state = qh.read_json(run/'orchestration/state.json')
            self.assertTrue(all('revocation' in row for row in final_state['browser_bindings']))
            self.assertTrue(all(row.get('after') is not None for row in final_state['browser_calls']))
            self.assertTrue(all(row['open_call_id'] is None and row['binding_id'] is None for row in final_state['assignment_lanes']))
            latest = {row['resource_id']:row for row in final_state['claim_history']}
            self.assertTrue(all(row['event_type'] == 'release-confirmed' for row in latest.values()))

    def test_terminal_assertion_evidence(self):
        # Expected observations are independent of the compiled actions.
        with BrowserFixture() as connection:
            origin = connection["origin"]
            other = "https://qa.example.test"
            connection["origins"] = [origin, other]
            trials = []
            for selector, value, absent, passed in (
                ("#blank", "", False, False), ("#spaces", "   ", False, False),
                ("#absent", "", True, False), ("#status", "Pending", False, False), ("#ready", "Ready", False, True),
            ):
                observed = {"predicate": "text-equals", "value": value}
                if absent:
                    observed["present"] = False
                trials.append((selector, "assert-text", {"kind": "css", "value": selector},
                               {"predicate": "text-equals", "value": "Ready"}, observed, passed))
            absolute = origin + "/"
            for label, target, expected, passed in (
                ("other-origin", other + "/", "/", False),
                ("absolute-relative", absolute, "/", True),
                ("relative-relative", "/", "/", True),
                ("absolute-absolute", absolute, absolute, True),
            ):
                trials.append((label, "assert-url", {"kind": "url", "value": target},
                               {"predicate": "url-equals", "value": expected},
                               {"predicate": "url-equals", "value": absolute}, passed))
            disabled = {"predicate": "enabled", "value": False}
            trials.append(("disabled", "assert-enabled", {"kind": "css", "value": "#disabled-control"},
                           disabled, disabled, True))
            for exact in (True, False):
                trials.append(("exact" if exact else "substring", "assert-visible",
                               {"kind": "text", "value": "Distinct locator", "exact": exact},
                               {"predicate": "visible", "value": True}, {"predicate": "visible", "value": not exact}, not exact))
            for selector, absent in (("#empty-control", False), ("#absent-control", True)):
                observed = {"predicate": "value-equals", "value": ""}
                if absent:
                    observed["present"] = False
                trials.append((selector, "assert-value", {"kind": "css", "value": selector},
                               {"predicate": "value-equals", "value": "Ready"}, observed, False))

            for label, name, target, expected, observed, passed in trials:
                with self.subTest(trial=label), tempfile.TemporaryDirectory() as tmp:
                    workflow = fixture_plan(connection)["workflows"][0]
                    workflow["steps"][0]["execution"][0].update(
                        action=name, target=target, expected=expected, timeout_ms=400,
                        parameters={"value": expected["value"]} if name in {"assert-text", "assert-value"} else {},
                    )
                    reuse = {}
                    if label == "absolute-relative":
                        recalled = deepcopy(workflow)
                        operation = recalled["steps"][0]["execution"][0]
                        operation["target"]["value"] = origin + "/previous"
                        operation["expected"]["value"] = "/previous"
                        reuse = dict(reuse_kind="segment", recalled_workflow=recalled,
                                     route_bindings=[{"from": "/previous", "to": "/"}])
                    plan, run, aid = self.prepare_run(Path(tmp), connection, workflow_override=workflow, **reuse)
                    result = self.cli("execute-browser-queue","--run-dir",run,"--assignment-id",aid,
                                      "--cdp-endpoint",connection["endpoint"],"--max-actions","32")[-1]
                    self.assertEqual("released" if passed else "expectation-mismatch", result["status"], result)
                    self.assertEqual(2, result["completed_actions"])
                    state = qh.read_json(run/"orchestration/state.json")
                    self.assertIsNone(state["assignment_lanes"][0]["open_call_id"])
                    self.assertEqual(2, len(state["browser_calls"]))
                    after = state["browser_calls"][-1]["after"]
                    self.assertEqual("release-confirmed", state["claim_history"][-1]["event_type"])
                    self.assertEqual("completed", after["status"])
                    self.assertEqual(observed, after["observed"])
                    outcome = "matched" if passed else "mismatched"
                    self.assertEqual(outcome, after["expectation_outcome"])
                    evidence_ids = after["evidence_ids"]
                    evidence_id, = evidence_ids
                    host = qh.read_json(run / "observations/host" / f"{evidence_id}.json")
                    self.assertEqual(connection["target_id"], host["target_id"])
                    self.assertEqual(observed, host["observed"])
                    batch = self.cli("run-next","--run-dir",run,"--evaluated-at",now())[0]
                    submit, = batch["actions"]
                    self.assertEqual("handoff-required", submit["reason_code"])
                    packet = qh.read_json(run/"packets"/aid/"packet.json")
                    lineage = dict(attempt_lineage_id=packet["attempt_lineage_id"], assignment_id=aid, source_agent_id="lead")
                    terminal = qh.validate_handoff_terminal_segment(state, **lineage)
                    proof = qh.derive_handoff_execution_proof(state, plan, **lineage)
                    row, = [row for row in proof["action_results"] if row["checkpoint_id"] == "open"]
                    self.assertEqual(observed, row["observed"])
                    self.assertEqual(outcome, row["expectation_outcome"])
                    case = plan["coverage"][0]
                    status = "pass" if passed else "fail"
                    attempt_id = "fixture-assertion-attempt"
                    handoff = {
                        "schema_version": qh.SCHEMA_VERSION, "kind": "handoff", "run_id": plan["run_id"],
                        "packet_digest": packet["content_digest"], "attempt_lineage_id": packet["attempt_lineage_id"],
                        "source": {"agent_id": "lead", "model": "gpt-6-sol", "reasoning_effort": "medium", "roles": ["functional"]},
                        "execution_authority": terminal,
                        "executions": [{
                            "attempt_id": attempt_id, "case_id": case["case_id"], "status": status,
                            "observed_at": now(), "segment_id": terminal["segment_id"], **case["variants"],
                            "evidence": [{"evidence_id": evidence_id, "kind": "ui", "summary": "Pinned Chromium assertion observation.",
                                          "redaction_status": "reviewed-safe"}],
                            "checkpoint_results": [{"checkpoint_id": "open", "status": status,
                                                    "action_results": [row], "evidence_ids": evidence_ids}],
                        }],
                        "findings": [] if passed else [assertion_finding(case, attempt_id, evidence_ids, expected, observed)],
                        "cleanup": {"status": "not-required", "evidence": [], "artifacts": [], "notes": "Read-only assertion."},
                    }
                    if label in ("#status", "#ready"):
                        from scripts.benchmarks.drafts import snapshot, fake_answer, reconstruct
                        from scripts.benchmarks.paired import encode
                        with tempfile.TemporaryDirectory() as scratch:
                            frozen = snapshot(Path(scratch), "chromium", plan, [("lead.json", handoff)], state)
                            references = frozen.references
                            for compact in (False, True):
                                _, _, _, rebuilt = reconstruct(
                                    frozen, fake_answer(frozen, compact), compact,
                                    references=references if compact else None,
                                )
                                projected = rebuilt[0][1]
                                self.assertEqual(encode(handoff), encode(projected))
                                self.assertEqual(status, projected["executions"][0]["status"])
                                qh.build_handoff_validation_receipt(plan, projected, orchestration_state=state)
                    path = Path(submit["required_input"]["path"])
                    qh.atomic_write_json(path, handoff)
                    self.cli(*submit["argv"][1:])
                    receipt = qh.read_json(run / "orchestration/handoff-validations" / f"{packet['attempt_lineage_id']}.specialist.json")
                    self.assertEqual(qh.document_digest(handoff), receipt["handoff_digest"])
                    submitted, = qh.read_json(path)["executions"][0]["checkpoint_results"][0]["action_results"]
                    self.assertEqual(observed, submitted["observed"])
                    self.assertEqual(outcome, submitted["expectation_outcome"])
                    self.assertEqual(state["browser_calls"], qh.read_json(run / "orchestration/state.json")["browser_calls"])

    def test_budget_teardown_cannot_be_resumed_by_another_process(self):
        with BrowserFixture() as connection, tempfile.TemporaryDirectory() as tmp:
            _, run, aid = self.prepare_run(Path(tmp), connection)
            first = self.cli('execute-browser-queue','--run-dir',run,'--assignment-id',aid,'--cdp-endpoint',connection['endpoint'],'--max-actions','1')[-1]
            self.assertEqual('yield',first['status'])
            state = qh.read_json(run/'orchestration/state.json')
            binding = state['assignment_lanes'][0]['binding_id']
            self.assertIsNotNone(binding)
            exited = qh.read_json(run/'observations/host'/f'exit-{binding}.json')
            self.assertTrue(exited['reconciliation_required'])
            self.assertIsNotNone(exited['exit_code'])
            second = self.cli('execute-browser-queue','--run-dir',run,'--assignment-id',aid,'--cdp-endpoint',connection['endpoint'],'--max-actions','32')[-1]
            self.assertEqual('prior-host-binding-requires-reconciliation',second['reason'])
            unchanged = qh.read_json(run/'orchestration/state.json')
            self.assertEqual(state,unchanged)
            self.assertEqual([],unchanged['browser_calls'])
