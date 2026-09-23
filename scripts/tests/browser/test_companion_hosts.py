"""Real alternate execution, exact diagnostic targeting, and run-local recovery."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from urllib.request import urlopen
from unittest.mock import patch

from scripts.tests.browser import test_playwright_host as fixture_module
from qa_harness_lib.orchestration.host_executor import AgentBrowserHost, HostFailure, PlaywrightHost

ROOT = Path(__file__).resolve().parents[3]


def operation(host, action, target=None, expected=None, parameters=None, timeout=2000):
    return host.call('execute', action={
        'action': action, 'target': target or {'kind': 'document'},
        'expected': expected or {'predicate': 'diagnostic-status', 'value': 'captured'},
        'parameters': parameters or {}, 'timeout_ms': timeout, 'mutation': 'none',
    })


class CompanionHostTests(unittest.TestCase):
    def setUp(self):
        source = fixture_module.FIXTURE.replace('const page = await context.newPage();', 'const page = context.pages()[0];')
        source = source.replace('<p>Real fixture</p>', '''<p>Real fixture</p><p id="persona">Ada</p><select id="color" aria-label="Color"><option value="red">Red</option><option value="blue">Blue</option></select>
          <button onclick="localStorage.setItem('signed-in','Ada');document.querySelector('#persona').textContent='Ada'">Log in</button>
          <button onclick="localStorage.removeItem('signed-in');document.querySelector('#persona').textContent='Guest'">Log out</button>
          <button onclick="window.leaks ??= []; window.leaks.push(new Array(20000).fill({name:'qa-retained-object'}))">Retain memory</button>
          <button onclick="for(let index=0;index<101;index+=1)console.log('diagnostic-baseline-'+index)">Flood diagnostics</button>
          <button onclick="console.error('diagnostic-page-two-failure')">New diagnostic failure</button>
          <script>document.querySelector('#persona').textContent=localStorage.getItem('signed-in')||'Guest'</script>''')
        with patch.object(fixture_module, 'FIXTURE', source):
            self.fixture = fixture_module.BrowserFixture()
        self.connection = self.fixture.connection
        with urlopen(self.connection['endpoint'] + '/json/list', timeout=2) as response:
            self.initial_targets = {row['id'] for row in json.load(response) if row['type'] == 'page'}
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.hosts = []

    def tearDown(self):
        for host in reversed(self.hosts):
            host.close()
            self.assertTrue(host.teardown_confirmed)
        try:
            with urlopen(self.connection['endpoint'] + '/json/list', timeout=2) as response:
                targets = {row['id'] for row in json.load(response) if row['type'] == 'page'}
            self.assertEqual(self.initial_targets, targets, 'Host left an unexpected page behind')
        finally:
            self.temporary.cleanup()
            self.fixture.close()

    def attach(self, cls=PlaywrightHost):
        host = cls()
        self.hosts.append(host)
        host.call('attach', endpoint=self.connection['endpoint'], target_id=self.connection['target_id'],
                  allowed_origins=[self.connection['origin']], diagnostic_root=str(self.root / 'diagnostics'),
                  run_dir=str(self.root), run_id='companion-test')
        return host

    def navigate(self, host):
        return operation(host, 'navigate', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})

    def click(self, host, name):
        return operation(host, 'click', {'kind': 'role', 'role': 'button', 'name': name, 'exact': True},
                         {'predicate': 'url-equals', 'value': '/'})

    def test_agent_browser_executes_semantics_and_observes_without_replay(self):
        host = self.attach(AgentBrowserHost)
        self.navigate(host)
        ready = operation(host, 'accessibility-readiness', expected={'predicate': 'accessible', 'value': True})
        self.assertTrue(ready['observed']['value'])
        filled = operation(host, 'fill', {'kind': 'label', 'value': 'Name'},
                           {'predicate': 'value-equals', 'value': 'Ada'}, {'value': 'Ada'})
        self.assertEqual('Ada', filled['observed']['value'])
        pressed = operation(host, 'press', {'kind': 'role', 'role': 'textbox', 'name': 'Name', 'exact': True},
                            {'predicate': 'value-equals', 'value': 'Ada'}, {'key': 'End'})
        self.assertEqual('Ada', pressed['observed']['value'])
        selected = operation(host, 'select', {'kind': 'role', 'role': 'combobox', 'name': 'Color', 'exact': True},
                             {'predicate': 'value-equals', 'value': 'blue'}, {'value': 'blue'})
        self.assertEqual('blue', selected['observed']['value'])
        result = operation(host, 'click', {'kind': 'role', 'role': 'button', 'name': 'Navigate later', 'exact': True},
                           {'predicate': 'url-equals', 'value': '/settled'})
        self.assertEqual('/settled', result['observed']['value'])
        count = operation(host, 'assert-text', {'kind': 'css', 'value': '#count'}, {'predicate': 'text-equals', 'value': '1'})
        self.assertEqual('1', count['observed']['value'])

    def test_agent_browser_rejects_scope_escape_and_returns_real_mismatch(self):
        host = self.attach(AgentBrowserHost)
        self.navigate(host)
        self.assertFalse(host.call('preflight', action={'action': 'press', 'target': {'kind': 'label', 'value': 'Name'}, 'expected': {'predicate': 'value-equals', 'value': 'x'}})['supported'])
        with self.assertRaises(HostFailure):
            operation(host, 'navigate', {'kind': 'url', 'value': 'https://outside.invalid'}, {'predicate': 'url-equals', 'value': '/'})
        result = operation(host, 'assert-text', {'kind': 'css', 'value': '#status'},
                           {'predicate': 'text-equals', 'value': 'Impossible'}, timeout=100)
        self.assertEqual('Pending', result['observed']['value'])
        # The native CLI may follow its just-created popup. The adapter must stop
        # on that lost binding, while the shared guard blocks the network escape.
        try:
            popup_result = self.click(host, 'Open outside')
        except HostFailure:
            pass  # Closed popup became the CLI's active target; reconciliation required.
        else:
            self.assertEqual(self.connection['target_id'], popup_result['target_id'])
        from urllib.request import urlopen
        with urlopen(self.connection['count_url'], timeout=2) as response:
            self.assertEqual(0, json.load(response)['count'])

    def test_diagnostics_capture_exact_target_with_duplicate_url(self):
        host = self.attach()
        self.navigate(host)
        # A second identically named URL must not confuse MCP page-id binding.
        code = """const {chromium}=require('@playwright/test');(async()=>{
          const b=await chromium.connectOverCDP(process.env.QA_ENDPOINT);
          const p=await b.contexts()[0].newPage();await p.goto(process.env.QA_ORIGIN);
          const s=await p.context().newCDPSession(p);
          console.log(JSON.stringify((await s.send('Target.getTargetInfo')).targetInfo.targetId));
          await s.detach();await b.close();})()"""
        result = subprocess.run(['node', '-e', code], cwd=ROOT, capture_output=True, text=True,
            env={**os.environ, 'QA_ENDPOINT': self.connection['endpoint'], 'QA_ORIGIN': self.connection['origin']}, check=True)
        duplicate = json.loads(result.stdout)
        try:
            baseline = operation(host, 'inspect-console')
            self.assertEqual(self.connection['target_id'], baseline['diagnostic']['target_id'])
            operation(host, 'inspect-network')
            self.click(host, 'Trigger anomalies')
            import time
            time.sleep(.15)
            result = operation(host, 'inspect-console')
            self.assertIn('between-actions-console', json.dumps(result['diagnostic']))
            self.assertEqual(self.connection['target_id'], result['diagnostic']['target_id'])
            network = operation(host, 'inspect-network')
            self.assertIn('/reset', json.dumps(network['diagnostic']['summary']))
        finally:
            code = """const {chromium}=require('@playwright/test');(async()=>{
              const b=await chromium.connectOverCDP(process.env.QA_ENDPOINT);
              for(const p of b.contexts()[0].pages()){const s=await p.context().newCDPSession(p);
                const id=(await s.send('Target.getTargetInfo')).targetInfo.targetId;await s.detach();
                if(id===process.env.QA_TARGET)await p.close();} await b.close();})()"""
            subprocess.run(['node', '-e', code], cwd=ROOT, check=True,
                env={**os.environ, 'QA_ENDPOINT': self.connection['endpoint'], 'QA_TARGET': duplicate})

    def test_diagnostic_pagination_exposes_failure_after_large_baseline(self):
        host = self.attach()
        self.navigate(host)
        operation(host, 'inspect-console')  # Start the pinned collector before producing the baseline.
        self.click(host, 'Flood diagnostics')
        import time
        time.sleep(.15)
        baseline = operation(host, 'inspect-console')
        self.assertEqual('complete', baseline['diagnostic']['summary']['coverage']['status'])
        self.assertGreater(baseline['diagnostic']['summary']['coverage']['events_collected'], 100)
        self.assertIn('diagnostic-baseline-100', json.dumps(baseline['diagnostic']['summary']))
        self.click(host, 'New diagnostic failure')
        time.sleep(.15)
        subsequent = operation(host, 'inspect-console')
        self.assertEqual('captured', subsequent['observed']['value'])
        self.assertIn('diagnostic-page-two-failure', json.dumps(subsequent['diagnostic']['summary']))

    def test_heap_capture_compare_and_trace_have_private_artifacts(self):
        host = self.attach()
        self.navigate(host)
        operation(host, 'heap-snapshot', parameters={'artifact_id': 'baseline'}, timeout=30000)
        self.click(host, 'Retain memory')
        operation(host, 'heap-snapshot', parameters={'artifact_id': 'retained'}, timeout=30000)
        result = operation(host, 'heap-compare', expected={'predicate': 'diagnostic-status', 'value': 'complete'},
                           parameters={'baseline_id': 'baseline', 'target_id': 'retained'}, timeout=30000)
        self.assertEqual('complete', result['observed']['value'])
        self.assertTrue(result['diagnostic']['summary'])
        operation(host, 'performance-start', expected={'predicate': 'diagnostic-status', 'value': 'running'}, timeout=30000)
        self.click(host, 'Log in')
        operation(host, 'performance-stop', expected={'predicate': 'diagnostic-status', 'value': 'complete'},
                  parameters={'artifact_id': 'trace'}, timeout=30000)
        artifacts = list((self.root / 'diagnostics').iterdir())
        self.assertEqual(3, len(artifacts))
        for artifact in artifacts:
            self.assertEqual(0o600, artifact.stat().st_mode & 0o777)
        with self.assertRaises(HostFailure):
            operation(host, 'heap-snapshot', parameters={'artifact_id': '../escape'})

    def test_session_recovery_survives_worker_restart_and_cleans_state(self):
        host = self.attach()
        self.navigate(host)
        self.click(host, 'Log in')
        parameters = {'persona_id': 'ada', 'persona_check': {'target': {'kind': 'css', 'value': '#persona'}, 'value': 'Ada'}}
        saved = operation(host, 'session-save', expected={'predicate': 'session-status', 'value': 'saved'}, parameters=parameters)
        self.assertEqual('saved', saved['observed']['value'])
        self.click(host, 'Log out')
        host.close()
        recovered = self.attach()
        result = operation(recovered, 'session-restore', expected={'predicate': 'session-status', 'value': 'restored'}, parameters=parameters)
        self.assertEqual('restored', result['observed']['value'])
        observed = operation(recovered, 'assert-text', {'kind': 'css', 'value': '#persona'}, {'predicate': 'text-equals', 'value': 'Ada'})
        self.assertEqual('Ada', observed['observed']['value'])
        wrong = {**parameters, 'persona_check': {**parameters['persona_check'], 'value': 'Bob'}}
        with self.assertRaises(HostFailure):
            operation(recovered, 'session-restore', expected={'predicate': 'session-status', 'value': 'restored'}, parameters=wrong)
        operation(recovered, 'session-forget', expected={'predicate': 'session-status', 'value': 'forgotten'}, parameters={'persona_id': 'ada'})
        self.assertEqual([], list((self.root / '.session-recovery').rglob('*.key')))
        self.assertEqual([], list((self.root / '.session-recovery').rglob('*.enc')))

    def test_host_shutdown_stops_an_interrupted_trace(self):
        host = self.attach()
        self.navigate(host)
        operation(host, 'performance-start', expected={'predicate': 'diagnostic-status', 'value': 'running'}, timeout=30000)
        host.close()
        self.assertIsNotNone(host.process.returncode)
        recovered = self.attach()
        result = operation(recovered, 'performance-start', expected={'predicate': 'diagnostic-status', 'value': 'running'}, timeout=30000)
        self.assertEqual('running', result['observed']['value'])
        operation(recovered, 'performance-stop', expected={'predicate': 'diagnostic-status', 'value': 'complete'},
                  parameters={'artifact_id': 'after-restart'}, timeout=30000)
