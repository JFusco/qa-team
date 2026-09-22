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
from qa_harness_lib.planning.plan_templates import build_plan_template


def prepare_browser_run(workspace, connection):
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
    intake = build_intake_template(run_id, objective=objective, base_url=origin, environment='Synthetic browser fixture', environment_class='local', allowed_origins=[origin], mutation_policy='read-only', cleanup='not-required')
    intake['discovery_boundary']['authentication_boundary'] = 'Disposable unauthenticated fixture browser.'
    source = {'kind': 'user-instruction', 'reference': 'Synthetic native host regression fixture; never live product evidence.'}
    intake['discovery_boundary']['requirement_sources'] = [source]
    for role in intake['role_assessments']:
        if role['role'] == 'ux-accessibility':
            role.update(status='not-needed', reasons=['This fixture verifies native browser authority and lifecycle.'])
    intake = seal_artifact(intake)
    atomic_write_json(run / 'intake.json', intake)
    contract = build_plan_template(run_id)['contract']
    contract.update(objective=objective, intake=intake, capture={'screenshots': 'off'}, safety=intake['discovery_boundary']['safety'])
    contract['target'] = {**intake['discovery_boundary']['target'], 'build_ref': 'Explicit synthetic HTTP fixture', 'git_sha': '0' * 40}
    contract['browser_profiles'] = [{'profile_id': 'chrome-desktop', 'browser': 'chromium', 'version': connection['browser_version'].split('/')[-1], 'os': {'platform': 'darwin', 'arch': 'arm64'}, 'viewport': {'width': 1280, 'height': 720}}]
    contract['personas'] = [{'persona_id': 'default-user', 'test_account_ref': 'No account; synthetic fixture.'}]
    contract['scope'] = [{'scope_id': 'fixture', 'kind': 'workflow', 'critical': False, 'includes': ['Local fixture readback'], 'excludes': []}]
    steps = [
        {'step_id': 'open', 'action': 'Open the fixture.', 'expected_state': 'The fixture URL is loaded.', 'source': source, 'execution': [{'operation_id': 'navigate', 'action': 'navigate', 'target': {'kind': 'url', 'value': '/'}, 'parameters': {}, 'expected': {'predicate': 'url-equals', 'value': '/'}, 'mutation': 'none', 'timeout_ms': 2000}]},
        {'step_id': 'read', 'action': 'Read the fixture text.', 'expected_state': 'Real fixture is visible.', 'source': source, 'execution': [{'operation_id': 'read-text', 'action': 'assert-text', 'target': {'kind': 'text', 'value': 'Real fixture', 'exact': True}, 'parameters': {'value': 'Real fixture'}, 'expected': {'predicate': 'text-equals', 'value': 'Real fixture'}, 'mutation': 'none', 'timeout_ms': 2000}]},
    ]
    flow = {'workflow_id': 'readback', 'title': 'Synthetic fixture readback', 'prerequisites': [{'prerequisite_id': 'local-server', 'statement': 'The disposable HTTP fixture is running.', 'source': source}], 'entry_step_ids': ['open'], 'terminal_step_ids': ['read'], 'steps': steps, 'transitions': [{'transition_id': 'open-to-read', 'from_step_id': 'open', 'to_step_id': 'read', 'condition': 'The fixture is readable.', 'unmet_behavior': 'Keep the missing evidence visible.', 'source': source}]}
    cases = [{'case_id': f'fixture.{role}', 'scope_id': 'fixture', 'module_id': 'fixture', 'workflow_id': 'readback', 'scenario_id': 'read', 'title': 'Read the synthetic fixture', 'risk': 'medium', 'critical': False, 'owner': role, 'variants': {'browser_profile': 'chrome-desktop', 'persona': 'default-user'}, 'expected_invariants': ['fixture-readable'], 'required_evidence': ['ui', 'console'], 'checkpoints': [{'checkpoint_id': 'open', 'workflow_step_id': 'open'}, {'checkpoint_id': 'read', 'workflow_step_id': 'read', 'via_transition_id': 'open-to-read'}]} for role in ('functional', 'regression')]
    plan = {'schema_version': 'browser-qa/v14', 'kind': 'plan', 'run_id': run_id, 'knowledge_policy': 'explicit', 'contract': contract, 'workflows': [flow], 'coverage': cases}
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
