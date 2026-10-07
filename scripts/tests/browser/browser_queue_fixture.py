"""Author synthetic inputs only; native commands and the real host own all receipts."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from qa_harness_lib.core import atomic_write_json, read_json, seal_artifact
from qa_harness_lib.planning.intake import build_intake_template
from scripts.tests.unit.deployment_fixtures import deployment_identity
from qa_harness_lib.planning.plan_templates import build_plan_template


def prepare_browser_run(workspace, connection, *, mapper=False, defer_discovery=False,
                        missing_text=False, development_status=False):
    workspace = Path(workspace)
    run_id = 'native-browser-fixture'
    origin = connection['origin']
    now = lambda: datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    def cli(argv):
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/qa_harness.py'), *argv], capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
        return json.loads(result.stdout)
    run = Path(cli(['init-run', '--workspace-root', str(workspace), '--run-id', run_id, '--as-of', now(), '--learning-mode', 'off'])['run_dir'])
    objective = 'Read an explicitly synthetic local HTTP browser fixture.'
    intake = build_intake_template(run_id, objective=objective, base_url=origin, deployment_identity=deployment_identity(origin, sha=None), environment='Synthetic browser fixture', environment_class='local', allowed_origins=[origin], mutation_policy='read-only', cleanup='not-required')
    intake['discovery_boundary']['authentication_boundary'] = 'Disposable unauthenticated fixture browser.'
    source = {'kind': 'user-instruction', 'reference': 'Synthetic native host regression fixture; never live product evidence.'}
    intake['discovery_boundary']['requirement_sources'] = [source]
    for role in intake['role_assessments']:
        if role['role'] == 'ux-accessibility':
            role.update(status='not-needed', reasons=['This fixture verifies native browser authority and lifecycle.'])
    if mapper:
        for role in intake['role_assessments']:
            if role['role'] == 'mapper':
                role.update(status='required', reasons=['Map both actual local navigation surfaces.'])
    intake = seal_artifact(intake)
    atomic_write_json(run / 'intake.json', intake)
    if defer_discovery:
        return run, None
    contract = build_plan_template(run_id)['contract']
    contract.update(objective=objective, intake=intake, capture={'screenshots': 'off'}, safety=intake['discovery_boundary']['safety'])
    contract['target'] = {**intake['discovery_boundary']['target'], 'build_ref': 'Explicit synthetic HTTP fixture', 'git_sha': None}
    contract['browser_profiles'] = [{'profile_id': 'chrome-desktop', 'browser': 'chromium', 'version': connection['browser_version'].split('/')[-1], 'os': {'platform': 'darwin', 'arch': 'arm64'}, 'viewport': {'width': 1280, 'height': 720}}]
    contract['personas'] = [{'persona_id': 'default-user', 'test_account_ref': 'No account; synthetic fixture.'}]
    contract['scope'] = [{'scope_id': 'fixture', 'kind': 'workflow', 'critical': False, 'includes': ['Local fixture readback'], 'excludes': []}]
    entry_path = '/hmr' if development_status else '/'
    expected_text = 'Missing fixture text' if missing_text else 'Real fixture'
    steps = [
        {'step_id': 'open', 'action': 'Open the fixture.', 'expected_state': 'The fixture URL is loaded.', 'source': source, 'execution': [{'operation_id': 'navigate', 'action': 'navigate', 'target': {'kind': 'url', 'value': entry_path}, 'parameters': {}, 'expected': {'predicate': 'url-equals', 'value': entry_path}, 'mutation': 'none', 'timeout_ms': 2000}]},
        {'step_id': 'read', 'action': 'Read the fixture text.', 'expected_state': expected_text + ' is visible.', 'source': source, 'execution': [{'operation_id': 'read-text', 'action': 'assert-text', 'target': {'kind': 'text', 'value': expected_text, 'exact': True}, 'parameters': {'value': expected_text}, 'expected': {'predicate': 'text-equals', 'value': expected_text}, 'mutation': 'none', 'timeout_ms': 100 if missing_text else 2000}]},
    ]
    flow = {'workflow_id': 'readback', 'title': 'Synthetic fixture readback', 'prerequisites': [{'prerequisite_id': 'local-server', 'statement': 'The disposable HTTP fixture is running.', 'source': source}], 'entry_step_ids': ['open'], 'terminal_step_ids': ['read'], 'steps': steps, 'transitions': [{'transition_id': 'open-to-read', 'from_step_id': 'open', 'to_step_id': 'read', 'condition': 'The fixture is readable.', 'unmet_behavior': 'Keep the missing evidence visible.', 'source': source}]}
    cases = [{'case_id': f'fixture.{role}', 'scope_id': 'fixture', 'module_id': 'fixture', 'workflow_id': 'readback', 'scenario_id': 'read', 'title': 'Read the synthetic fixture', 'risk': 'medium', 'critical': False, 'owner': role, 'variants': {'browser_profile': 'chrome-desktop', 'persona': 'default-user'}, 'expected_invariants': ['fixture-readable'], 'required_evidence': ['ui', 'console'], 'checkpoints': [{'checkpoint_id': 'open', 'workflow_step_id': 'open'}, {'checkpoint_id': 'read', 'workflow_step_id': 'read', 'via_transition_id': 'open-to-read'}]} for role in ('functional', 'regression')]
    if mapper:
        flows, result = discover_browser_workflows(run, connection, intake, cli, now)
        contract['discovery'] = result['discovery']
        flow = flows[0]
        cases = [dict(case, workflow_id=flows[i]['workflow_id'], scenario_id='authority', checkpoints=[
            {'checkpoint_id': step['step_id'], 'workflow_step_id': step['step_id'],
             **({'via_transition_id': flows[i]['transitions'][j-1]['transition_id']} if j else {})}
            for j, step in enumerate(flows[i]['steps'])]) for i, case in enumerate(cases)]
    plan = {'schema_version': 'browser-qa/v17', 'kind': 'plan', 'run_id': run_id, 'knowledge_policy': 'explicit', 'contract': contract, 'workflows': flows if mapper else [flow], 'coverage': cases}
    atomic_write_json(run / 'plan-input.json', plan)
    for _ in range(20):
        batch = cli(['run-next', '--run-dir', str(run), '--evaluated-at', now()])
        action = batch['actions'][0]
        reason = action['reason_code']
        if reason in {'browser-binding-open-required', 'claim-request-required'}:
            return run, action['assignment']['assignment_id']
        if reason == 'orchestration-setup-required':
            plan = read_json(run / 'plan.json')
            assignments = [{'assignment_id': a['agent_id'], 'title': a['title'], 'roster_slot': a['roster_slot'], 'task_label': a['task_label'], 'role': a['roles'][0], 'browser_resource_id': 'fixture-browser', 'authentication_state_id': 'fixture-anonymous', 'mutation_keys': [], 'namespace_keys': [], 'depends_on_assignment_ids': [], 'execution_wave': i} for i, a in enumerate(plan['agent_assignments'])]
            resource = {'resource_id': 'fixture-browser', 'browser_id': 'fixture-chromium', 'tab_id': connection['target_id'], 'tab_id_source': 'provider-tab-id', 'browser_identity': connection['browser_identity'], 'session_aliases': [{'agent_id': 'lead', 'session_browser_id': 'fixture-chromium'}], 'authentication_state_id': 'fixture-anonymous', 'allowed_origins': [origin], 'capture_capability': 'unavailable'}
            atomic_write_json(Path(action['required_input']['path']), {'lead_agent_id': 'lead', 'lead': {'agent_id': 'lead', 'title': 'QA Lead', 'role': 'lead'}, 'browser_resources': [resource], 'assignments': assignments, 'parallel_browser_execution': 'off'})
        elif reason == 'browser-bootstrap-observation-required':
            atomic_write_json(Path(action['required_input']['path']), {'allocations': [], 'coordination': {'checked_before_allocation': True, 'mid_turn_coordinate_handoff': False, 'same_turn_resume': False, 'collaboration_channel': False, 'max_concurrent_bindings': 0, 'evidence_ids': ['real-disposable-browser-fixture']}})
        elif action['action_kind'] == 'command' or reason == 'plan-required':
            cli(action['argv'][1:])
        else:
            raise RuntimeError(reason)
    raise RuntimeError('Fixture bootstrap exceeded its action budget')


def discover_browser_workflows(run, connection, intake, cli, now):
    """Local real Chromium discovery with controlled schema-bound drafts; no provider."""
    from qa_harness_lib.orchestration.mapper_discovery import ROOT as DISCOVERY, write_native, round_path
    from qa_harness_lib.core import document_digest
    batch = cli(['run-next', '--run-dir', str(run), '--evaluated-at', now()])
    assert batch['actions'][0]['reason_code'] == 'mapper-packet-generation-required'
    cli(batch['actions'][0]['argv'][1:])
    packet = read_json(run / 'mapper-packet.json')
    boundary = packet['discovery_boundary']
    resource = {'schema_version': 'browser-qa/v17', 'kind': 'mapper-discovery-resource', 'run_id': run.name,
        'intake_digest': document_digest(intake), 'source_intake_digest': document_digest(intake),
        'mapper_packet_digest': document_digest(packet), 'endpoint': connection['endpoint'] + '/',
        'endpoint_id': connection['browser_identity']['cdp_endpoint_id'], 'target_id': connection['target_id'],
        'browser_backend': 'playwright', 'browser_profile': boundary['browser_profile_id'], 'persona': boundary['persona_id'],
        'target_url': connection['origin'] + '/', 'allowed_origins': [connection['origin']],
        'allowed_effects': ['navigate', 'inspect-page'], 'forbidden_actions': boundary['safety']['forbidden_actions'], 'cleanup': boundary['safety']['cleanup']}
    write_native(run, DISCOVERY / 'resource-input.json', resource)
    batch = cli(['run-next', '--run-dir', str(run), '--evaluated-at', now()])
    cli(batch['actions'][0]['argv'][1:])
    source = intake['discovery_boundary']['requirement_sources'][0]
    flows = []
    for i, (name, entry, link, destination) in enumerate([
            ('project-authority', '/', 'Open project', '/project'),
            ('policy-authority', '/project', 'Review policies', '/policies')]):
        operation = lambda name, action, target, expected, parameters={}: dict(operation_id=name, action=action, target=target, expected=expected, parameters=parameters, mutation='none', timeout_ms=2000)
        link_target = {'kind': 'role', 'role': 'link', 'name': link, 'exact': True}
        operations = [
            ('open', operation('open', 'navigate', {'kind': 'url', 'value': connection['origin'] + entry}, {'predicate': 'url-equals', 'value': entry})),
            ('link-visible', operation('visible', 'assert-visible', link_target, {'predicate': 'visible', 'value': True})),
            ('activate', operation('activate', 'click', link_target, {'predicate': 'url-equals', 'value': destination}, {'destination': connection['origin'] + destination})),
            ('url', operation('url', 'assert-url', {'kind': 'url', 'value': connection['origin'] + destination}, {'predicate': 'url-equals', 'value': destination})),
            ('authority', operation('authority', 'assert-text', {'kind': 'text', 'value': 'read-write', 'exact': True}, {'predicate': 'text-equals', 'value': 'read-write'}, {'value': 'read-write'})),
        ]
        steps = [dict(step_id=step, action='Read ' + step, expected_state='Observe the requested ' + step, source=source, execution=[op]) for step, op in operations]
        flows.append(dict(workflow_id=name, title='Local ' + name, prerequisites=[dict(prerequisite_id='server', statement='The local disposable server is running.', source=source)], entry_step_ids=['open'], terminal_step_ids=['authority'], steps=steps,
            transitions=[dict(transition_id=a+'-to-'+b, from_step_id=a, to_step_id=b, condition='Previous observation is satisfied.', unmet_behavior='Preserve mismatch.', source=source) for (a,_),(b,_) in zip(operations, operations[1:])]))
    for number in range(1, 4):
        batch = cli(['run-next', '--run-dir', str(run), '--evaluated-at', now()])
        assert batch['actions'][0]['reason_code'] == 'mapper-discovery-required'
        cli(batch['actions'][0]['argv'][1:])
        receipt = read_json(run / round_path(number) / 'receipt.json')
        draft = dict(round=number, authority_digest=document_digest(receipt), disposition='complete' if number == 3 else 'probe',
            workflows=flows if number == 3 else [], reasons=['Controlled local fixture draft.'], unknowns=[],
            operations=[] if number == 3 else [{'action': 'navigate', 'target': {'kind': 'url', 'value': connection['origin'] + ('/project' if number == 1 else '/policies')}, 'timeout_ms': 2000}, {'action': 'inspect-page', 'target': {'kind': 'document'}, 'timeout_ms': 2000}])
        write_native(run, round_path(number) / 'draft.json', draft)
        batch = cli(['run-next', '--run-dir', str(run), '--evaluated-at', now()])
        cli(batch['actions'][0]['argv'][1:])
    batch = cli(['run-next', '--run-dir', str(run), '--evaluated-at', now()])
    assert batch['actions'][0]['reason_code'] == 'mapper-result-validation-required'
    cli(batch['actions'][0]['argv'][1:])
    batch = cli(['run-next', '--run-dir', str(run), '--evaluated-at', now()])
    assert batch['actions'][0]['reason_code'] == 'plan-required'
    assert not (run / 'plan-input.json').exists()
    result = read_json(run / 'mapper-result.json')
    template = read_json(run / 'plan-input-template.json')
    assert template['contract']['discovery'] == result['discovery']
    assert template['workflows'] == result['workflows']
    return flows, result
