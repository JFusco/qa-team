"""Execution identity and diagnostic boundary regressions without a browser."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from qa_harness_lib.orchestration.host_authority import host_worker_digest
from qa_harness_lib.orchestration.host_executor import (
    BrowserHost, HostFailure, execute_browser_queue, make_browser_host,
    process_group_exists,
)
from qa_harness_lib.core import HarnessError, atomic_write_json, read_json


class CompanionHostContractsTests(unittest.TestCase):
    def observe_through_jsonl_host(self, predicate, scenario):
        # Run the real module and protocol with controlled client dependencies.
        script = r"""import Module, {syncBuiltinESMExports} from 'node:module';
        import timers from 'node:timers/promises';
        import {pathToFileURL} from 'node:url';
        const scenario=JSON.parse(process.argv[1]);
        let clock=0;
        const calls={reads:[],counts:0,clicks:0,waits:[],connections:0,closed:0};
        Object.defineProperty(globalThis,'performance',{value:{now:()=>clock},configurable:true});
        timers.setTimeout=async milliseconds=>{calls.waits.push(milliseconds);clock+=milliseconds};
        syncBuiltinESMExports();
        const failure=name=>{const error=new Error('Controlled client failure');error.name=name;throw error};
        const read=async options=>{
          const row=scenario.reads[calls.reads.length];
          calls.reads.push(options.timeout);
          if(!row) throw new Error('Unexpected additional observation');
          clock=Math.max(clock,row.at_ms??clock);
          if(row.error) failure(row.error);
          return row.value;
        };
        const node={innerText:read,inputValue:read,click:async()=>{calls.clicks++},
          count:async()=>{calls.counts++;if(scenario.count_error) failure(scenario.count_error);return scenario.count??1}};
        const session={send:async()=>({targetInfo:{targetId:'target-one'}}),detach:async()=>{}};
        const context={pages:()=>[page],newCDPSession:async()=>session,on:()=>{},route:async()=>{}};
        const page={isClosed:()=>false,url:()=> 'https://example.test/',context:()=>context,
          locator:()=>node,on:()=>{}};
        const browser={contexts:()=>[context],close:async()=>{calls.closed++}};
        const load=Module._load;
        Module._load=function(name,...args){
          if(name==='@playwright/test') return {chromium:{connectOverCDP:async()=>{calls.connections++;return browser}}};
          if(name==='@playwright/test/package.json') return {version:'1.62.1'};
          return load.call(this,name,...args);
        };
        const {runHost}=await import(pathToFileURL(process.argv[2]).href);
        await runHost();
        console.error(JSON.stringify({...calls,clock}));"""
        requests = [
            {'id': 1, 'method': 'attach', 'endpoint': 'ws://fixture.test/devtools/browser/fixed',
             'target_id': 'target-one', 'allowed_origins': ['https://example.test']},
            {'id': 2, 'method': 'execute', 'action': {
                'action': 'click', 'target': {'kind': 'css', 'value': '#status'}, 'parameters': {},
                'mutation': 'none', 'timeout_ms': 100,
                'expected': {'predicate': predicate, 'value': scenario.get('expected', 'Ready')},
            }},
            {'id': 3, 'method': 'close'},
        ]
        process = subprocess.run(
            ['node', '--input-type=module', '-e', script, json.dumps(scenario), str(ROOT / 'scripts/playwright_host.mjs')],
            cwd=ROOT, input=''.join(json.dumps(row) + '\n' for row in requests),
            capture_output=True, text=True, check=True, timeout=10,
        )
        replies = [json.loads(line) for line in process.stdout.splitlines()]
        self.assertEqual([1, 2, 3], [reply['id'] for reply in replies])
        self.assertTrue(replies[0]['ok'])
        self.assertEqual({'target_id': 'target-one', 'url': 'https://example.test/',
                          'cdp_endpoint_id': '/devtools/browser/fixed'},
                         {key: replies[0]['result'][key] for key in ('target_id', 'url', 'cdp_endpoint_id')})
        self.assertEqual({'id': 3, 'ok': True, 'result': {'closed': True}}, replies[2])
        calls = json.loads(process.stderr)
        self.assertEqual(1, calls['connections'])
        self.assertEqual(1, calls['clicks'])
        self.assertEqual(1, calls['closed'])
        self.assertEqual(len(scenario['reads']), len(calls['reads']))
        self.assertEqual(100, calls['reads'][0])
        self.assertTrue(all(0 < timeout <= 100 for timeout in calls['reads']))
        self.assertLessEqual(sum(calls['waits']), 100)
        self.assertLessEqual(calls['clock'], 100)
        return replies[1], calls

    def test_text_and_value_reads_distinguish_unavailability_absence_and_empty(self):
        # Gap: deadline read failure erased confirmed evidence or invented absence.
        cases = {
            'late-extant-timeout': {'reads': [{'value': 'Pending'}, {'error': 'TimeoutError', 'at_ms': 100}],
                                    'count': 1, 'observed': {'value': 'Pending'}},
            'late-multiple-target-timeout': {'reads': [{'value': 'Pending'}, {'error': 'TimeoutError', 'at_ms': 100}],
                                             'count': 2, 'observed': {'value': 'Pending'}},
            'initial-extant-timeout': {'reads': [{'error': 'TimeoutError', 'at_ms': 100}], 'count': 1},
            'early-extant-timeout': {'reads': [{'value': 'Pending'}, {'error': 'TimeoutError', 'at_ms': 75}], 'count': 1},
            'confirmed-absence': {'reads': [{'error': 'TimeoutError', 'at_ms': 100}],
                                  'count': 0, 'observed': {'value': '', 'present': False}},
            'newly-confirmed-absence': {'reads': [{'value': 'Pending'}, {'error': 'TimeoutError', 'at_ms': 100}],
                                        'count': 0, 'observed': {'value': '', 'present': False}},
            'genuine-empty': {'reads': [{'value': ''}], 'expected': '', 'observed': {'value': ''}},
        }
        for predicate in ('text-equals', 'value-equals'):
            for name, scenario in cases.items():
                with self.subTest(predicate=predicate, case=name):
                    reply, calls = self.observe_through_jsonl_host(predicate, scenario)
                    if 'observed' in scenario:
                        self.assertTrue(reply['ok'])
                        self.assertEqual({'predicate': predicate, **scenario['observed']}, reply['result']['observed'])
                        self.assertEqual('not-applicable', reply['result']['mutation_outcome'])
                    else:
                        self.assertEqual({'id': 2, 'ok': False, 'error': 'browser-operation-failed'}, reply)
                    self.assertEqual(0 if name == 'genuine-empty' else 1, calls['counts'])

    def test_failed_read_or_presence_probe_never_supplies_observation(self):
        # Gap: a late count TimeoutError could be swallowed as an unavailable read.
        for predicate in ('text-equals', 'value-equals'):
            for phase in ('initial', 'late'):
                prefix = [{'value': 'Pending'}] if phase == 'late' else []
                failures = {
                    'read-error': {'reads': [*prefix, {'error': 'Error', 'at_ms': 100}]},
                    'count-error': {'reads': [*prefix, {'error': 'TimeoutError', 'at_ms': 100}], 'count_error': 'Error'},
                    'count-timeout': {'reads': [*prefix, {'error': 'TimeoutError', 'at_ms': 100}], 'count_error': 'TimeoutError'},
                }
                for name, scenario in failures.items():
                    with self.subTest(predicate=predicate, phase=phase, case=name):
                        reply, calls = self.observe_through_jsonl_host(predicate, scenario)
                        self.assertEqual({'id': 2, 'ok': False, 'error': 'browser-operation-failed'}, reply)
                        self.assertEqual(0 if name == 'read-error' else 1, calls['counts'])

    def test_backend_identity_is_part_of_worker_authority(self):
        state = {'lead': {'agent_id': 'lead', 'role': 'lead'}}
        playwright = SimpleNamespace(process=SimpleNamespace(pid=123), runtime_identity='playwright-1.62.1')
        alternate = SimpleNamespace(process=SimpleNamespace(pid=123), runtime_identity='agent-browser-0.38.1+playwright-1.62.1')
        self.assertNotEqual(host_worker_digest(playwright, state), host_worker_digest(alternate, state))

    def test_unknown_backend_does_not_launch_an_executor(self):
        with self.assertRaisesRegex(HostFailure, 'unsupported-browser-backend'):
            make_browser_host('automatic-fallback')

    def test_separately_grouped_host_cleans_descendants_after_parent_exit(self):
        with tempfile.TemporaryDirectory() as directory:
            child_pid_path = Path(directory) / 'child.pid'
            child_code = (
                "import os,pathlib,signal,sys,time; "
                "signal.signal(signal.SIGTERM,signal.SIG_IGN); "
                "pathlib.Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(30)"
            )
            parent_code = (
                "import pathlib,subprocess,sys,time; "
                f"subprocess.Popen([sys.executable,'-c',{child_code!r},sys.argv[1]]); "
                "deadline=time.monotonic()+2; path=pathlib.Path(sys.argv[1]); "
                "\nwhile not path.exists() and time.monotonic()<deadline: time.sleep(0.01)"
            )
            process = subprocess.Popen(
                [sys.executable, '-c', parent_code, str(child_pid_path)],
                start_new_session=True,
            )
            process.wait(timeout=3)
            self.assertTrue(child_pid_path.is_file())
            host = BrowserHost.__new__(BrowserHost)
            host.process = process
            host.process_group = process.pid
            host.teardown_confirmed = False
            host.sequence = 0
            with self.assertRaisesRegex(HostFailure, 'browser-host-cleanup-not-confirmed'):
                host.close()
            self.assertFalse(process_group_exists(process.pid))
            child_pid = int(child_pid_path.read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(child_pid, 0)

    def test_diagnostic_outputs_remove_credentials_and_query_values(self):
        script = """import {sanitize,isDiagnostic} from './scripts/devtools_diagnostics.mjs';
        console.log(JSON.stringify({value:sanitize({Authorization:'Bearer credential',
          rows:[{url:'https://user:credential@example.test/api?token=credential#private',
                 message:'token=credential Bearer credential',
                 serialized:JSON.stringify({password:'json-password-value',access_token:'json-access-token-value',
                   nested:JSON.stringify({client_secret:'json-client-secret-value'})}),
                 malformed:'{\"password\":\"unterminated',
                 escapedMalformed:'{\"pass\\\\u0077ord\":\"escaped-secret-value'}]}),
          benign:sanitize('Unexpected token at position 3'),
          unsafe:(()=>{try{sanitize(new Map([['password','map-password-value']]));return false}catch{return true}})(),
          forbidden:isDiagnostic({action:'evaluate-script',target:{kind:'document'},mutation:'none',expected:{predicate:'diagnostic-status'}}),
          mutation:isDiagnostic({action:'heap-snapshot',target:{kind:'document'},mutation:'write',expected:{predicate:'diagnostic-status'}})}));"""
        result = subprocess.run(['node', '--input-type=module', '-e', script], cwd=ROOT, capture_output=True, text=True, check=True)
        value = json.loads(result.stdout)
        for secret in ('credential', 'json-password-value', 'json-access-token-value',
                       'json-client-secret-value', 'map-password-value', 'escaped-secret-value'):
            self.assertNotIn(secret, result.stdout)
        self.assertEqual('https://example.test/api', value['value']['rows'][0]['url'])
        serialized = json.loads(value['value']['rows'][0]['serialized'])
        self.assertEqual('[redacted]', serialized['password'])
        self.assertEqual('[redacted]', serialized['access_token'])
        self.assertEqual('[redacted]', json.loads(serialized['nested'])['client_secret'])
        self.assertEqual('[redacted diagnostic message]', value['value']['rows'][0]['malformed'])
        self.assertEqual('[redacted diagnostic message]', value['value']['rows'][0]['escapedMalformed'])
        self.assertEqual('Unexpected token at position 3', value['benign'])
        self.assertTrue(value['unsafe'])
        self.assertFalse(value['forbidden'])
        self.assertFalse(value['mutation'])

    def test_diagnostic_execute_sanitizes_before_host_evidence_persistence(self):
        script = """import {DevToolsDiagnostics} from './scripts/devtools_diagnostics.mjs';
        const action={action:'inspect-console',target:{kind:'document'},mutation:'none',parameters:{},
          expected:{predicate:'diagnostic-status',value:'captured'}};
        const pagination={currentPage:0,totalPages:1,hasNextPage:false,hasPreviousPage:false,
          startIndex:0,endIndex:1,invalidPage:false};
        const safe=new DevToolsDiagnostics({target_id:'target-one'});
        safe.initialize=async()=>{safe.startedAt='2026-09-23T00:00:00.000Z'};
        safe.identity=async()=>7;
        safe.tool=async()=>({consoleMessages:[{text:JSON.stringify({password:'persisted-password-value',
          access_token:'persisted-access-token-value'})}],pagination});
        const diagnostic=await safe.execute(action);
        const unsafe=new DevToolsDiagnostics({target_id:'target-one'});
        unsafe.initialize=async()=>{unsafe.startedAt='2026-09-23T00:00:00.000Z'};
        unsafe.identity=async()=>7;
        unsafe.tool=async()=>({consoleMessages:[{text:{value:new Map([['password','unsafe-value']])}}],pagination});
        let rejected=false;try{await unsafe.execute(action)}catch{rejected=true}
        console.log(JSON.stringify({diagnostic,rejected}));"""
        result = subprocess.run(['node', '--input-type=module', '-e', script], cwd=ROOT,
                                capture_output=True, text=True, check=True)
        value = json.loads(result.stdout)
        self.assertTrue(value['rejected'])
        with tempfile.TemporaryDirectory() as directory:
            evidence = Path(directory) / 'host-evidence.json'
            atomic_write_json(evidence, {'diagnostic': value['diagnostic']})
            persisted = evidence.read_text()
            self.assertNotIn('persisted-password-value', persisted)
            self.assertNotIn('persisted-access-token-value', persisted)
            serialized = json.loads(read_json(evidence)['diagnostic']['summary']['consoleMessages'][0]['text'])
            self.assertEqual('[redacted]', serialized['password'])
            self.assertEqual('[redacted]', serialized['access_token'])

    def test_host_evidence_preserves_exact_dev_status_and_rejects_credential_structures(self):
        # Gap: ordinary development statuses were mistaken for malformed JSON.
        safe_statuses = {
            'hmr-connected': '[HMR] connected',
            'refresh-rebuilding': '[Fast Refresh] rebuilding',
            'refresh-done': '[Fast Refresh] done in 123ms',
            'refresh-zero-duration': '[Fast Refresh] done in 0ms',
        }
        serialized_values = {
            **safe_statuses,
            'valid-json': json.dumps({'password': 'boundary-password-value',
                                      'access_token': 'boundary-token-value'}),
            'malformed-escaped-key': r'{"pass\u0077ord":"boundary-escaped-value',
            'encoded-json': json.dumps(json.dumps({'password': 'encoded-password-value'})),
            'nested-json': json.dumps({'rows': ['[HMR] connected',
                                               json.dumps({'api_key': 'nested-key-value'})]}),
            'hmr-credential-extension': '[HMR] connected {"password":"extended-value"}',
            'hmr-escaped-extension': r'[HMR] connected {"pass\u0077ord":"extended-value',
            'refresh-credential-extension': r'[Fast Refresh] done {"pass\u0077ord":"extended-value',
            'refresh-rebuilding-extension': '[Fast Refresh] rebuilding extra text',
            'refresh-done-extension': r'[Fast Refresh] done in 123ms {"pass\u0077ord":"extended-value',
            'refresh-done-invalid-duration': '[Fast Refresh] done in arbitraryms',
            'refresh-done-newline-extension': '[Fast Refresh] done in 123ms\nextra text',
            'credential-parent': {'password': '[HMR] connected'},
            'refresh-credential-parent': {'password': '[Fast Refresh] rebuilding'},
        }
        for label, serialized in serialized_values.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                unsafe = {
                    'observed': {'predicate': 'diagnostic-status', 'value': 'captured'},
                    'target_id': 'tab-one', 'url': 'https://example.test/',
                    'mutation_outcome': 'not-applicable', 'console': [], 'network': [],
                    'diagnostic': {'summary': {'consoleMessages': [{'text': serialized}]}},
                }

                class UnsafeHost:
                    runtime_identity = 'playwright-1.62.1'
                    process = SimpleNamespace(pid=123, returncode=0)

                    def call(self, method, **_payload):
                        if method == 'preflight':
                            return {'supported': True}
                        if method == 'execute':
                            return unsafe
                        return {}

                    def close(self):
                        return None

                run_dir = Path(directory)
                before_path = run_dir / 'before.json'
                atomic_write_json(before_path, {
                    'call_id': 'call-one', 'executor': 'host', 'executor_agent_id': 'lead',
                    'executor_role': 'lead', 'session_browser_id': 'browser-one',
                })
                state = {
                    'run_id': 'run-one',
                    'assignment_locks': [{'assignment_id': 'assignment-one',
                                          'browser_resource_id': 'browser-one'}],
                    'browser_resources': [{'resource_id': 'browser-one', 'tab_id': 'tab-one',
                                           'allowed_origins': ['https://example.test'],
                                           'browser_identity': {'cdp_endpoint_id': 'endpoint-one'}}],
                    'assignment_lanes': [{'assignment_id': 'assignment-one',
                                          'execution_mode': 'lead-owned-degraded',
                                          'binding_id': None, 'revision': 0}],
                }
                snapshot = SimpleNamespace(plan={'contract': {'browser_backend': 'playwright'}},
                                           state=state, evaluated_at='2026-09-23T00:00:00Z')
                next_action = {
                    'reason_code': 'browser-call-start-required',
                    'execution_action': {
                        'action': 'inspect-console', 'target': {'kind': 'document'},
                        'parameters': {}, 'mutation': 'none', 'timeout_ms': 10000,
                        'expected': {'predicate': 'diagnostic-status', 'value': 'captured'},
                    },
                }
                emitted = []
                completed = []
                args = SimpleNamespace(run_dir=run_dir, max_actions=1, assignment_id='assignment-one',
                                       browser_backend='playwright', cdp_endpoint='http://127.0.0.1:1')
                with patch('qa_harness_lib.orchestration.host_executor.load_run_next_snapshot', return_value=snapshot), \
                     patch('qa_harness_lib.orchestration.host_executor.reduce_run_next', return_value=next_action), \
                     patch('qa_harness_lib.orchestration.host_executor.make_browser_host', return_value=UnsafeHost()), \
                     patch('qa_harness_lib.orchestration.run_next_authority.load_orchestration_state', return_value=state), \
                     patch('qa_harness_lib.orchestration.host_executor.assignment_lane_authority_digest', return_value='fixture-digest'):
                    execute_browser_queue(
                        args, emitted.append,
                        invoke=lambda _action: [{'before_sidecar': str(before_path)}],
                        complete=lambda result, _emit: completed.append(read_json(result.input)),
                    )
                evidence = run_dir / 'observations' / 'host' / 'host-call-one.json'
                if label in safe_statuses:
                    self.assertEqual('yield', emitted[-1]['status'])
                    self.assertEqual(unsafe, read_json(evidence))
                    self.assertEqual(['host-call-one'], completed[0]['evidence_ids'])
                    self.assertEqual(1, len(completed))
                else:
                    self.assertEqual('blocked', emitted[-1]['status'])
                    self.assertEqual('browser-evidence-needs-redaction', emitted[-1]['reason'])
                    self.assertFalse(evidence.exists())
                    self.assertEqual([], completed)

    def test_diagnostic_inspection_collects_later_pages_and_reports_bounds(self):
        script = """import {DevToolsDiagnostics} from './scripts/devtools_diagnostics.mjs';
        const diagnostic=new DevToolsDiagnostics({target_id:'target-one'});
        diagnostic.initialize=async()=>{diagnostic.startedAt='2026-09-23T00:00:00.000Z'};
        diagnostic.identity=async()=>7;
        const consoleRows=Array.from({length:101},(_,index)=>({text:`baseline-console-${index}`}));
        const networkRows=Array.from({length:101},(_,index)=>({url:`https://example.test/baseline-${index}`}));
        const calls=[];
        diagnostic.tool=async(name,args)=>{
          const rows=name==='list_console_messages'?consoleRows:networkRows;
          const key=name==='list_console_messages'?'consoleMessages':'networkRequests';
          const start=args.pageIdx*args.pageSize, items=rows.slice(start,start+args.pageSize);
          const totalPages=Math.max(1,Math.ceil(rows.length/args.pageSize));
          calls.push({name,pageIdx:args.pageIdx});
          return {[key]:items,pagination:{currentPage:args.pageIdx,totalPages,
            hasNextPage:args.pageIdx<totalPages-1,hasPreviousPage:args.pageIdx>0,
            startIndex:start,endIndex:start+items.length,invalidPage:false}};
        };
        const action=name=>({action:name,target:{kind:'document'},mutation:'none',parameters:{},
          expected:{predicate:'diagnostic-status',value:'captured'}});
        const baselineConsole=await diagnostic.execute(action('inspect-console'));
        const baselineNetwork=await diagnostic.execute(action('inspect-network'));
        consoleRows.push({text:'new-console-failure'});
        networkRows.push({url:'https://example.test/new-network-failure'});
        const afterConsole=await diagnostic.execute(action('inspect-console'));
        const afterNetwork=await diagnostic.execute(action('inspect-network'));
        const bounded=new DevToolsDiagnostics({target_id:'target-one'});
        bounded.initialize=async()=>{bounded.startedAt='2026-09-23T00:00:00.000Z'};
        bounded.identity=async()=>7;
        const overflow=Array.from({length:501},(_,index)=>({text:`overflow-${index}`}));
        bounded.tool=async(_name,args)=>{
          const start=args.pageIdx*args.pageSize,items=overflow.slice(start,start+args.pageSize);
          const totalPages=Math.ceil(overflow.length/args.pageSize);
          return {consoleMessages:items,pagination:{currentPage:args.pageIdx,totalPages,
            hasNextPage:args.pageIdx<totalPages-1,hasPreviousPage:args.pageIdx>0,
            startIndex:start,endIndex:start+items.length,invalidPage:false}};
        };
        const capped=await bounded.execute(action('inspect-console'));
        const drifting=new DevToolsDiagnostics({target_id:'target-one'});
        drifting.initialize=async()=>{drifting.startedAt='2026-09-23T00:00:00.000Z'};
        drifting.identity=async()=>7;
        drifting.tool=async(_name,args)=>{
          const items=Array.from({length:100},(_,index)=>({text:`drift-${args.pageIdx}-${index}`}));
          const totalPages=args.pageIdx===0?2:3;
          return {consoleMessages:items,pagination:{currentPage:args.pageIdx,totalPages,
            hasNextPage:args.pageIdx<totalPages-1,hasPreviousPage:args.pageIdx>0,
            startIndex:args.pageIdx*args.pageSize,endIndex:(args.pageIdx+1)*args.pageSize,invalidPage:false}};
        };
        const drifted=await drifting.execute(action('inspect-console'));
        const contradictory=new DevToolsDiagnostics({target_id:'target-one'});
        contradictory.initialize=async()=>{contradictory.startedAt='2026-09-23T00:00:00.000Z'};
        contradictory.identity=async()=>7;
        contradictory.tool=async()=>({consoleMessages:[{text:'contradiction'}],pagination:{currentPage:0,
          totalPages:1,hasNextPage:true,hasPreviousPage:false,startIndex:0,endIndex:1,invalidPage:false}});
        let contradictionRejected=false;
        try{await contradictory.execute(action('inspect-console'))}catch{contradictionRejected=true}
        console.log(JSON.stringify({baselineConsole,baselineNetwork,afterConsole,afterNetwork,capped,drifted,
          contradictionRejected,calls}));"""
        result = subprocess.run(['node', '--input-type=module', '-e', script], cwd=ROOT,
                                capture_output=True, text=True, check=True)
        value = json.loads(result.stdout)
        self.assertEqual(101, value['baselineConsole']['summary']['coverage']['events_collected'])
        self.assertEqual(101, value['baselineNetwork']['summary']['coverage']['events_collected'])
        self.assertIn('new-console-failure', json.dumps(value['afterConsole']['summary']))
        self.assertIn('/new-network-failure', json.dumps(value['afterNetwork']['summary']))
        self.assertEqual('complete', value['afterConsole']['summary']['coverage']['status'])
        self.assertEqual('complete', value['afterNetwork']['summary']['coverage']['status'])
        self.assertEqual([0, 1, 0, 1], [row['pageIdx'] for row in value['calls'] if row['name'] == 'list_console_messages'])
        self.assertEqual([0, 1, 0, 1], [row['pageIdx'] for row in value['calls'] if row['name'] == 'list_network_requests'])
        self.assertEqual('incomplete', value['capped']['summary']['coverage']['status'])
        self.assertEqual('page-limit-reached', value['capped']['summary']['coverage']['reason'])
        self.assertEqual(5, value['capped']['summary']['coverage']['next_page'])
        self.assertEqual(500, value['capped']['summary']['coverage']['events_collected'])
        self.assertEqual('running', value['capped']['status'])
        self.assertEqual('incomplete', value['drifted']['summary']['coverage']['status'])
        self.assertEqual('pagination-changed', value['drifted']['summary']['coverage']['reason'])
        self.assertEqual('running', value['drifted']['status'])
        self.assertTrue(value['contradictionRejected'])

    def test_backend_mismatch_is_rejected_before_host_or_authority_creation(self):
        snapshot = SimpleNamespace(plan={'contract': {'browser_backend': 'playwright'}})
        with tempfile.TemporaryDirectory() as directory, \
             patch('qa_harness_lib.orchestration.host_executor.load_run_next_snapshot', return_value=snapshot), \
             patch('qa_harness_lib.orchestration.host_executor.make_browser_host') as factory:
            args = SimpleNamespace(run_dir=directory, max_actions=1, browser_backend='agent-browser')
            with self.assertRaises(HarnessError):
                execute_browser_queue(args, lambda _: None, invoke=lambda _: None, complete=lambda *_: None)
            factory.assert_not_called()
            self.assertEqual([], list(Path(directory).iterdir()))

    def test_diagnostic_symlink_ancestor_is_rejected_before_external_write(self):
        script = """import {privateDiagnosticRoot} from './scripts/devtools_diagnostics.mjs';
        import fs from 'node:fs/promises';import path from 'node:path';
        const run=process.argv[1], outside=process.argv[2];
        await fs.symlink(outside,path.join(run,'diagnostics'));
        let rejected=false;try{await privateDiagnosticRoot(path.join(run,'diagnostics','assignment'),run)}catch{rejected=true}
        console.log(JSON.stringify({rejected,files:await fs.readdir(outside),mode:(await fs.stat(outside)).mode&511}));"""
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory).resolve() / 'run'
            outside = Path(directory).resolve() / 'outside'
            run.mkdir(); outside.mkdir(mode=0o755)
            expected_mode = outside.stat().st_mode & 0o777
            result = subprocess.run(['node', '--input-type=module', '-e', script, str(run), str(outside)],
                cwd=ROOT, capture_output=True, text=True, check=True)
            actual = json.loads(result.stdout)
            self.assertTrue(actual['rejected'])
            self.assertEqual([], actual['files'])
            self.assertEqual(expected_mode, actual['mode'])
