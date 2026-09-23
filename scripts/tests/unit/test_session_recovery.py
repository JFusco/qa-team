"""Encrypt real recovery artifacts and reject mismatched scopes or unsafe paths."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from qa_harness_lib.core import HarnessError
from qa_harness_lib.orchestration.session_cleanup import assert_session_cleanup


class SessionRecoveryTests(unittest.TestCase):
    def run_node(self, script):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(['node', '--input-type=module', '-e', '''
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {saveSession, loadSession, forgetSession, executeSessionAction} from './scripts/session_recovery.mjs';
const root = await fs.realpath(process.argv[1]);
const scope = {runId:'run-a', personaId:'buyer', origins:['https://fixture.example'], identity:{value:'Buyer'}};
const storage = {cookies:[{name:'fixture', value:'private-fixture-cookie'}], origins:[]};
''' + script, directory], cwd=ROOT, capture_output=True, text=True, timeout=15)
            self.assertEqual(0, result.returncode, result.stderr)

    def test_encrypt_roundtrip_permissions_and_cleanup(self):
        self.run_node('''
await saveSession(root, scope, storage);
const encrypted = await fs.readFile(path.join(root,'.session-recovery/states/buyer.enc'),'utf8');
assert(!encrypted.includes('private-fixture-cookie'));
assert.deepEqual(await loadSession(root, scope), storage);
assert.equal((await fs.stat(path.join(root,'.session-recovery/keys/buyer.key'))).mode & 0o777, 0o600);
await forgetSession(root, scope);
await forgetSession(root, scope);
assert.deepEqual(await fs.readdir(path.join(root,'.session-recovery/keys')),[]);
assert.deepEqual(await fs.readdir(path.join(root,'.session-recovery/states')),[]);
''')

    def test_scope_change_and_tampering_rejected(self):
        self.run_node('''
await saveSession(root, scope, storage);
for (const patch of [{runId:'run-b'}, {personaId:'admin'}, {origins:['https://other.example']}, {identity:{value:'Admin'}}])
  await assert.rejects(loadSession(root,{...scope,...patch}), /unavailable-or-scope-mismatch/);
const filename = path.join(root,'.session-recovery/states/buyer.enc');
const content = JSON.parse(await fs.readFile(filename,'utf8'));
content.tag = Buffer.alloc(16).toString('base64');
await fs.writeFile(filename,JSON.stringify(content));
await assert.rejects(loadSession(root,scope), /unavailable-or-scope-mismatch/);
''')

    def test_live_lock_and_symlink_rejected(self):
        self.run_node('''
await saveSession(root, scope, storage);
const lock = path.join(root,'.session-recovery/buyer.lock');
await fs.mkdir(lock);
await assert.rejects(loadSession(root,scope), /busy/);
await fs.rmdir(lock);
const key = path.join(root,'.session-recovery/keys/buyer.key');
await fs.rename(key, key+'.old');
await fs.symlink(key+'.old', key);
await assert.rejects(loadSession(root,scope));
await assert.rejects(forgetSession(root,scope), /unsafe/);
''')

    def test_restore_rejects_other_allowed_environment_url_or_tenant_before_applying_auth(self):
        self.run_node('''
let url = 'https://production.example.test/tenant-a';
let tenant = 'Tenant A';
let applied = 0;
const context = {pages: () => [page], storageState: async () => ({
  cookies:[{name:'session', value:'production-auth', domain:'.example.test'}],
  origins:[{origin:'https://production.example.test', localStorage:[]}]
}), setStorageState: async () => { applied++; }};
const page = {url: () => url, context: () => context, goto: async () => {},
  locator: selector => ({waitFor: async () => {}, innerText: async () => selector === '#tenant' ? tenant : 'Admin'})};
const parameters = {persona_id:'admin', persona_check:{target:{kind:'css',value:'#persona'}, value:'Admin'},
  tenant_check:{target:{kind:'css',value:'#tenant'}, value:'Tenant A'}};
const run = action => executeSessionAction({page, runDir:root, runId:'run-a',
  allowedOrigins:['https://production.example.test','https://staging.example.test'],
  action:{action, parameters, timeout_ms:100}});
await run('session-save');
url = 'https://staging.example.test/tenant-a';
await assert.rejects(run('session-restore'), /scope-mismatch/);
url = 'https://production.example.test/tenant-b';
await assert.rejects(run('session-restore'), /scope-mismatch/);
url = 'https://production.example.test/tenant-a'; tenant = 'Tenant B';
await assert.rejects(run('session-restore'), /persona-mismatch/);
assert.equal(applied,0);
tenant = 'Tenant A';
await run('session-restore');
assert.equal(applied,1);
await run('session-forget');
''')

    def test_finalization_rejects_residual_state_and_locks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            assert_session_cleanup(root)
            private = root / '.session-recovery'
            (private / 'keys').mkdir(parents=True)
            (private / 'states').mkdir()
            assert_session_cleanup(root)
            key = private / 'keys' / 'buyer.key'
            key.write_bytes(b'fixture')
            with self.assertRaises(HarnessError):
                assert_session_cleanup(root)
            key.unlink()
            (private / 'buyer.lock').mkdir()
            with self.assertRaises(HarnessError):
                assert_session_cleanup(root)

    def test_finalization_rejects_root_nested_and_broken_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root / 'outside'
            outside.mkdir()
            private = root / '.session-recovery'
            private.symlink_to(outside, target_is_directory=True)
            with self.assertRaises(HarnessError):
                assert_session_cleanup(root)
            private.unlink()
            (private / 'keys' / 'unexpected').mkdir(parents=True)
            (private / 'states').mkdir()
            with self.assertRaises(HarnessError):
                assert_session_cleanup(root)
            (private / 'keys' / 'unexpected').rmdir()
            unsafe = private / 'keys' / 'buyer.key'
            unsafe.symlink_to(root / 'missing')
            with self.assertRaises(HarnessError):
                assert_session_cleanup(root)


if __name__ == '__main__':
    unittest.main()
