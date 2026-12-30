"""Real Chromium/CDP behavior of the shipped browser host; no synthetic observations."""
from __future__ import annotations

import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import time
import unittest
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from qa_harness_lib.orchestration.host_executor import HostFailure, PlaywrightHost  # noqa: E402

FIXTURE = r'''
const http = require('node:http');
const {chromium} = require('@playwright/test');
(async () => {
  let outsideHits = 0;
  const outside = http.createServer((_req, res) => {
    outsideHits++;
    res.writeHead(200, {'Content-Type': 'text/plain'});
    res.end('outside');
  });
  await new Promise(resolve => outside.listen(0, '127.0.0.1', resolve));
  const outsideOrigin = `http://127.0.0.1:${outside.address().port}`;
  const server = http.createServer((req, res) => {
    if (req.url === '/outside-count') {
      res.writeHead(200, {'Content-Type': 'application/json'});
      res.end(JSON.stringify({count: outsideHits}));
      return;
    }
    if (req.url === '/reset') {
      req.socket.destroy();
      return;
    }
    res.writeHead(200, {'Content-Type': 'text/html'});
    res.end(`<html><body><label>Name<input aria-label="Name"></label><button onclick="this.textContent='Saved'">Save</button><p>Real fixture</p>
      <button onclick="document.querySelector('#count').textContent=String(Number(document.querySelector('#count').textContent)+1);setTimeout(()=>{history.pushState({},'', '/settled');document.querySelector('#status').textContent='Ready';},250)">Navigate later</button>
      <button onclick="window.open('${outsideOrigin}/escape')">Open outside</button>
      <button onclick="setTimeout(()=>{console.error('between-actions-console');fetch('/reset');setTimeout(()=>{throw new Error('between-actions-page-error')},10)},25)">Trigger anomalies</button>
      <p>read-write</p><a href="/policies">Review policies</a><a href="/project">Open project</a><a href="/policies" onclick="event.preventDefault()">Broken policies</a>
      <a href="/project?token=ghp_123456789012345678901234567890">Query project</a>
      <a href="/other" aria-label="Duplicate">Duplicate</a><a href="/other">Duplicate</a>
      <p id="count">0</p><p id="status">Pending</p><p id="blank"></p><pre id="spaces">   </pre><p id="ready">Ready</p>
      <button id="disabled-control" disabled>Unavailable</button><input id="empty-control" value="">
      <p>Distinct locator sample</p>
      <script>if(location.pathname==='/hmr'){
        console.log('[HMR] connected');console.log('[Fast Refresh] rebuilding');
        console.log('[Fast Refresh] done in 123ms');
      }</script></body></html>`);
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = `http://127.0.0.1:${server.address().port}`;
  const fs = require('node:fs');
  const profilePath = fs.mkdtempSync(require('node:path').join(require('node:os').tmpdir(), 'qa-host-profile-'));
  const context = await chromium.launchPersistentContext(profilePath, {headless: true, args: ['--remote-debugging-port=0']});
  const browser = context.browser();
  const page = await context.newPage();
  await page.goto(origin);
  const session = await page.context().newCDPSession(page);
  const {targetInfo} = await session.send('Target.getTargetInfo');
  const browserVersion = await session.send('Browser.getVersion');
  const active = fs.readFileSync(profilePath + '/DevToolsActivePort','utf8').split('\n');
  console.log(JSON.stringify({origin, count_url: origin + '/outside-count', target_id: targetInfo.targetId, endpoint:`http://127.0.0.1:${active[0]}`, browser_version: browserVersion.product, browser_identity: {browser_family:'chromium', profile_name:require('node:path').basename(profilePath), cdp_endpoint_id:active[1]}}));
  process.stdin.once('data', async () => {await browser.close(); server.close(); outside.close(); fs.rmSync(profilePath, {recursive:true, force:true});});
})().catch(error => {console.error(error); process.exit(1)});
'''


class BrowserFixture:
    """A live HTTP + Chromium fixture with actual endpoint, target, version, and identity."""
    def __init__(self):
        self.process = subprocess.Popen(
            ['node', '-e', FIXTURE], cwd=ROOT, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env={**os.environ, 'PLAYWRIGHT_BROWSERS_PATH': os.environ.get('PLAYWRIGHT_BROWSERS_PATH', '0')},
        )
        with selectors.DefaultSelector() as selector:
            selector.register(self.process.stdout, selectors.EVENT_READ)
            if not selector.select(30):
                self.process.kill()
                _, error = self.process.communicate(timeout=5)
                raise RuntimeError('Real browser fixture failed to start: ' + error)
        line = self.process.stdout.readline()
        if not line:
            self.process.kill()
            _, error = self.process.communicate(timeout=5)
            raise RuntimeError(error)
        self.connection = json.loads(line)

    def close(self):
        self.process.communicate('close\n', timeout=10)

    def __enter__(self):
        return self.connection

    def __exit__(self, *exc):
        self.close()


class PlaywrightHostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = BrowserFixture()
        cls.connection = cls.fixture.connection

    @classmethod
    def tearDownClass(cls):
        cls.fixture.close()

    def setUp(self):
        self.host = PlaywrightHost()
        self.host.call('attach', endpoint=self.connection['endpoint'], target_id=self.connection['target_id'], allowed_origins=[self.connection['origin']])

    def tearDown(self):
        self.host.close()

    def operation(self, action, target, expected, parameters=None):
        return self.host.call('execute', action={
            'action': action, 'target': target, 'expected': expected,
            'parameters': parameters or {}, 'timeout_ms': 2000, 'mutation': 'none',
        })

    def test_actual_accessibility_fill_click_and_relative_navigation(self):
        ready = self.operation('accessibility-readiness', {'kind': 'document'}, {'predicate': 'accessible', 'value': True})
        self.assertEqual(True, ready['observed']['value'])
        self.assertEqual(self.connection['target_id'], ready['target_id'])
        filled = self.operation('fill', {'kind': 'label', 'value': 'Name'}, {'predicate': 'value-equals', 'value': 'Ada'}, {'value': 'Ada'})
        self.assertEqual('Ada', filled['observed']['value'])
        clicked = self.operation('click', {'kind': 'role', 'role': 'button', 'name': 'Save', 'exact': True}, {'predicate': 'url-equals', 'value': self.connection['origin'] + '/'})
        self.assertEqual(self.connection['origin'] + '/', clicked['observed']['value'])
        text = self.operation('assert-text', {'kind': 'text', 'value': 'Saved'}, {'predicate': 'text-equals', 'value': 'Saved'})
        self.assertEqual('Saved', text['observed']['value'])
        navigated = self.operation('navigate', {'kind': 'url', 'value': '/next'}, {'predicate': 'url-equals', 'value': '/next'})
        self.assertEqual('/next', navigated['observed']['value'])

    def test_scope_escape_and_unproved_mutation_are_not_executed(self):
        self.assertFalse(self.host.call('preflight', action={'action': 'click', 'expected': {'predicate': 'mutation-applied', 'value': True}})['supported'])
        with self.assertRaises(HostFailure):
            self.operation('navigate', {'kind': 'url', 'value': 'http://outside.invalid'}, {'predicate': 'url-equals', 'value': 'http://outside.invalid'})
        actual = self.operation('assert-url', {'kind': 'url', 'value': self.connection['origin']}, {'predicate': 'url-equals', 'value': self.connection['origin']})
        self.assertTrue(actual['url'].startswith(self.connection['origin']))

    def test_popup_navigation_is_blocked_before_the_outside_request(self):
        self.operation('navigate', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})
        self.operation('click', {'kind': 'role', 'role': 'button', 'name': 'Open outside', 'exact': True}, {'predicate': 'url-equals', 'value': '/'})
        time.sleep(0.1)
        with urlopen(self.connection['count_url'], timeout=2) as response:
            self.assertEqual(0, json.load(response)['count'])
        actual = self.operation('assert-url', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})
        self.assertEqual('/', actual['observed']['value'])

    def test_mismatched_browser_endpoint_identity_is_rejected(self):
        other = PlaywrightHost()
        try:
            with self.assertRaises(HostFailure):
                other.call('attach', endpoint=self.connection['endpoint'], target_id=self.connection['target_id'], allowed_origins=[self.connection['origin']], expected_cdp_endpoint_id='/devtools/browser/another-browser')
        finally:
            other.close()

    def test_exact_target_required(self):
        other = PlaywrightHost()
        try:
            with self.assertRaises(HostFailure):
                other.call('attach', endpoint=self.connection['endpoint'], target_id='not-the-tab', allowed_origins=[self.connection['origin']])
        finally:
            other.close()

    def test_discovery_inspection_strips_query_urls_and_denies_ordinary_actions(self):
        self.host.close()
        self.host = PlaywrightHost()
        self.host.call('attach', endpoint=self.connection['endpoint'], target_id=self.connection['target_id'], allowed_origins=[self.connection['origin']], discovery=True)
        self.host.call('execute', action={'action': 'navigate', 'target': {'kind': 'url', 'value': self.connection['origin']}, 'timeout_ms': 2000})
        observed = self.host.call('execute', action={'action': 'inspect-page', 'target': {'kind': 'document'}, 'timeout_ms': 2000})
        self.assertNotIn('ghp_123456789012345678901234567890', json.dumps(observed))
        link = next(row for row in observed['links'] if row['name'] == 'Query project')
        self.assertEqual('/project', link['path'])
        self.assertTrue(link['url_parts_removed'])
        self.assertFalse(self.host.call('preflight', action={'action': 'click', 'target': {'kind': 'role', 'role': 'link', 'name': 'Open project', 'exact': True}})['supported'])

    def test_discovery_records_actual_anchor_destination_with_document_base(self):
        from unittest.mock import patch
        source = FIXTURE.replace('<html><body>', '<html><head><base href="/nested/"></head><body>').replace('<a href="/project">Open project</a>', '<a href="project">Open project</a>')
        with patch(__name__ + '.FIXTURE', source), BrowserFixture() as connection:
            host = PlaywrightHost()
            try:
                host.call('attach', endpoint=connection['endpoint'], target_id=connection['target_id'], allowed_origins=[connection['origin']], discovery=True)
                observed = host.call('execute', action={'action': 'inspect-page', 'target': {'kind': 'document'}, 'timeout_ms': 2000})
                link = next(row for row in observed['links'] if row['name'] == 'Open project')
                self.assertEqual('/nested/project', link['path'])
            finally:
                host.close()

    def test_observed_anchor_activation_rejects_changed_or_ambiguous_destinations(self):
        self.operation('navigate', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})
        for name, destination in [('Open project', '/changed'), ('Duplicate', '/other')]:
            with self.subTest(name=name), self.assertRaises(HostFailure):
                self.operation('click', {'kind': 'role', 'role': 'link', 'name': name, 'exact': True}, {'predicate': 'url-equals', 'value': destination}, {'destination': self.connection['origin'] + destination})
        self.assertEqual('/', self.operation('assert-url', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})['observed']['value'])

    def test_broken_anchor_activation_returns_mismatch_without_direct_navigation(self):
        self.operation('navigate', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})
        result = self.host.call('execute', action={'action': 'click', 'target': {'kind': 'role', 'role': 'link', 'name': 'Broken policies', 'exact': True},
            'parameters': {'destination': self.connection['origin'] + '/policies'}, 'expected': {'predicate': 'url-equals', 'value': '/policies'}, 'mutation': 'none', 'timeout_ms': 150})
        self.assertEqual('/', result['observed']['value'])
        self.assertEqual(self.connection['origin'] + '/', result['url'])

    def test_async_navigation_waits_for_observation_without_repeating_click(self):
        self.operation('navigate', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})
        result = self.operation('click', {'kind': 'role', 'role': 'button', 'name': 'Navigate later', 'exact': True}, {'predicate': 'url-equals', 'value': '/settled'})
        self.assertEqual('/settled', result['observed']['value'])
        count = self.operation('assert-text', {'kind': 'css', 'value': '#count'}, {'predicate': 'text-equals', 'value': '1'})
        self.assertEqual('1', count['observed']['value'])

    def test_unmet_expectation_returns_actual_value_after_bounded_wait(self):
        self.operation('navigate', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})
        started = time.monotonic()
        result = self.host.call('execute', action={
            'action': 'assert-text', 'target': {'kind': 'css', 'value': '#status'},
            'expected': {'predicate': 'text-equals', 'value': 'Never present'},
            'parameters': {}, 'timeout_ms': 150, 'mutation': 'none',
        })
        self.assertNotEqual('Never present', result['observed']['value'])
        self.assertGreaterEqual(time.monotonic() - started, 0.1)
        self.assertLess(time.monotonic() - started, 2)

    def test_missing_text_target_completes_with_explicit_absence(self):
        result = self.host.call('execute', action={
            'action': 'assert-text', 'target': {'kind': 'css', 'value': '#missing'},
            'expected': {'predicate': 'text-equals', 'value': ''},
            'parameters': {}, 'timeout_ms': 100, 'mutation': 'none',
        })
        self.assertEqual(
            {'predicate': 'text-equals', 'value': '', 'present': False},
            result['observed'],
        )

    def test_console_page_and_request_failures_between_actions_are_delivered_once(self):
        self.operation('navigate', {'kind': 'url', 'value': '/'}, {'predicate': 'url-equals', 'value': '/'})
        self.operation('click', {'kind': 'role', 'role': 'button', 'name': 'Trigger anomalies', 'exact': True}, {'predicate': 'url-equals', 'value': '/'})
        time.sleep(0.15)
        observed = self.operation('assert-text', {'kind': 'text', 'value': 'Real fixture'}, {'predicate': 'text-equals', 'value': 'Real fixture'})
        self.assertTrue(any(row['text'] == 'between-actions-console' for row in observed['console']))
        self.assertTrue(any(row['level'] == 'pageerror' and 'between-actions-page-error' in row['text'] for row in observed['console']))
        self.assertTrue(any(row.get('failure') == 'request-failed' and row['url'].endswith('/reset') for row in observed['network']))
        drained = self.operation('assert-text', {'kind': 'text', 'value': 'Real fixture'}, {'predicate': 'text-equals', 'value': 'Real fixture'})
        self.assertFalse(any(row.get('text') == 'between-actions-console' for row in drained['console']))

    def test_mapper_from_zero_observations_dispatches_both_link_authority_cases(self):
        import tempfile
        from scripts.tests.browser.browser_queue_fixture import prepare_browser_run
        with tempfile.TemporaryDirectory() as directory:
            run, assignment_id = prepare_browser_run(directory, self.connection, mapper=True)
            plan = json.loads((run / 'plan.json').read_text())
            self.assertEqual({'fixture.functional', 'fixture.regression'}, {row['case_id'] for row in plan['coverage']})
            self.assertFalse((run / 'mapper-discovery/stop.json').exists())
            for workflow in plan['workflows']:
                actions = [action for step in workflow['steps'] for action in step['execution']]
                self.assertEqual(['navigate', 'assert-visible', 'click', 'assert-url', 'assert-text'], [action['action'] for action in actions])
                self.assertTrue(all(action['mutation'] == 'none' for action in actions))
                self.assertEqual('read-write', actions[-1]['expected']['value'])
            for _ in range(2):
                result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/qa_harness.py'),
                    'execute-browser-queue', '--run-dir', str(run), '--assignment-id', assignment_id,
                    '--cdp-endpoint', self.connection['endpoint']], capture_output=True, text=True)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual('released', json.loads(result.stdout)['status'])
                state = json.loads((run / 'orchestration/state.json').read_text())
                pending = [row for row in state['assignment_lanes'] if row['status'] == 'pending']
                if pending:
                    assignment_id = pending[0]['assignment_id']
                    scheduled = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/qa_harness.py'),
                        'orchestration-schedule-ready', '--run-dir', str(run), '--expected-state-digest', state['content_digest']], capture_output=True, text=True)
                    self.assertEqual(0, scheduled.returncode, scheduled.stderr)
            self.assertTrue(all(row['status'] == 'completed' for row in state['assignment_lanes']))
            clicks = [row for row in state['browser_calls'] if row['before']['execution_action']['action'] == 'click']
            self.assertEqual(2, len(clicks))
            self.assertTrue(all(row['after']['observed'] == row['before']['execution_action']['expected'] for row in clicks))

    def test_native_queue_returns_after_confirmed_release_with_exact_receipts(self):
        import tempfile
        from scripts.tests.browser.browser_queue_fixture import prepare_browser_run
        with tempfile.TemporaryDirectory() as directory:
            run, assignment_id = prepare_browser_run(directory, self.connection)
            result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/qa_harness.py'),
                'execute-browser-queue', '--run-dir', str(run), '--assignment-id', assignment_id,
                '--cdp-endpoint', self.connection['endpoint']], capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            status = json.loads(result.stdout)
            self.assertEqual('released', status['status'])
            self.assertEqual(3, status['completed_actions'])
            state = json.loads((run / 'orchestration/state.json').read_text())
            lane = next(row for row in state['assignment_lanes'] if row['assignment_id'] == assignment_id)
            self.assertEqual('completed', lane['status'])
            self.assertIsNone(lane['binding_id'])
            self.assertIsNone(lane['open_call_id'])
            self.assertEqual(3, len(state['browser_calls']))
            self.assertTrue(all(row['after']['observed'] == row['before']['execution_action']['expected'] for row in state['browser_calls']))
            self.assertEqual([], state['browser_bindings'])
            pending = [row for row in state['assignment_lanes'] if row['status'] == 'pending']
            self.assertEqual(1, len(pending))
            second_id = pending[0]['assignment_id']
            scheduled = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/qa_harness.py'),
                'orchestration-schedule-ready', '--run-dir', str(run),
                '--expected-state-digest', state['content_digest']], capture_output=True, text=True)
            self.assertEqual(0, scheduled.returncode, scheduled.stderr)
            second = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/qa_harness.py'),
                'execute-browser-queue', '--run-dir', str(run), '--assignment-id', second_id,
                '--cdp-endpoint', self.connection['endpoint']], capture_output=True, text=True)
            self.assertEqual(0, second.returncode, second.stderr)
            self.assertEqual('released', json.loads(second.stdout)['status'])
            state = json.loads((run / 'orchestration/state.json').read_text())
            self.assertTrue(all(row['status'] == 'completed' for row in state['assignment_lanes']))
            self.assertEqual([], state['browser_bindings'])
            self.assertEqual(6, len(state['browser_calls']))
            self.assertTrue(all(row['before']['executor_role'] == 'lead' for row in state['browser_calls']))
            events = state['claim_history']
            first_release = next(i for i, row in enumerate(events)
                                 if row['assignment_id'] == assignment_id and row['event_type'] == 'release-confirmed')
            second_claim = next(i for i, row in enumerate(events)
                                if row['assignment_id'] == second_id and row['event_type'] == 'claim-requested')
            self.assertLess(first_release, second_claim)

    def test_native_queue_preserves_dev_status_and_records_absent_text_mismatch(self):
        # Gap: actual browser absence or development statuses blocked completion.
        import tempfile
        from scripts.tests.browser.browser_queue_fixture import prepare_browser_run
        with tempfile.TemporaryDirectory() as directory:
            run, assignment_id = prepare_browser_run(
                directory, self.connection, missing_text=True, development_status=True,
            )
            result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/qa_harness.py'),
                'execute-browser-queue', '--run-dir', str(run), '--assignment-id', assignment_id,
                '--cdp-endpoint', self.connection['endpoint']], capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stderr)
            status = json.loads(result.stdout)
            self.assertEqual('expectation-mismatch', status['status'])
            self.assertEqual(3, status['completed_actions'])
            state = json.loads((run / 'orchestration/state.json').read_text())
            lane = next(row for row in state['assignment_lanes'] if row['assignment_id'] == assignment_id)
            self.assertIsNone(lane['open_call_id'])
            self.assertIsNone(lane['binding_id'])
            self.assertEqual([], state['browser_bindings'])
            self.assertEqual(3, len(state['browser_calls']))
            absent = state['browser_calls'][-1]
            self.assertEqual({'predicate': 'text-equals', 'value': 'Missing fixture text'},
                             absent['before']['execution_action']['expected'])
            self.assertEqual({'predicate': 'text-equals', 'value': '', 'present': False},
                             absent['after']['observed'])
            self.assertEqual('mismatched', absent['after']['expectation_outcome'])
            evidence = json.loads(Path(status['evidence_path']).read_text())
            self.assertEqual(absent['after']['observed'], evidence['observed'])
            navigation = next(row for row in state['browser_calls']
                              if row['before']['execution_action']['action'] == 'navigate')
            observation = json.loads((run / 'observations/host' /
                                     (navigation['after']['evidence_ids'][0] + '.json')).read_text())
            self.assertTrue({'[HMR] connected', '[Fast Refresh] rebuilding',
                             '[Fast Refresh] done in 123ms'}.issubset(
                                 row['text'] for row in observation['console']))
