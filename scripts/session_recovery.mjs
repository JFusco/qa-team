/** Encrypted, run-local auth recovery. No credentials are returned as evidence. */
import {createCipheriv, createDecipheriv, randomBytes} from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';

export const SESSION_ACTIONS = new Set(['session-save', 'session-restore', 'session-forget']);
const ID = /^[a-zA-Z0-9][a-zA-Z0-9._-]*$/;

function assertScope(scope) {
  if (!scope || !ID.test(scope.runId) || !ID.test(scope.personaId) || !scope.origins?.length)
    throw new Error('session-scope-invalid');
  if (scope.origins.some(origin => new URL(origin).origin !== origin)) throw new Error('session-origins-invalid');
}

async function privateDirectory(directory) {
  await fs.mkdir(directory, {recursive: false, mode: 0o700}).catch(error => {
    if (error.code !== 'EEXIST') throw error;
  });
  const info = await fs.lstat(directory);
  if (!info.isDirectory() || info.isSymbolicLink() || (info.mode & 0o077))
    throw new Error('session-directory-unsafe');
}

async function locations(runDir, scope) {
  assertScope(scope);
  if (!path.isAbsolute(runDir) || await fs.realpath(runDir) !== path.resolve(runDir))
    throw new Error('session-run-path-unsafe');
  const privateRoot = path.join(runDir, '.session-recovery');
  await privateDirectory(privateRoot);
  const keys = path.join(privateRoot, 'keys');
  const states = path.join(privateRoot, 'states');
  await privateDirectory(keys);
  await privateDirectory(states);
  return {key: path.join(keys, `${scope.personaId}.key`),
    state: path.join(states, `${scope.personaId}.enc`),
    lock: path.join(privateRoot, `${scope.personaId}.lock`)};
}

async function safeRead(filename) {
  const file = await fs.open(filename, fs.constants.O_RDONLY | fs.constants.O_NOFOLLOW);
  try {
    const info = await file.stat();
    if (!info.isFile() || (info.mode & 0o077) || info.size > 16 * 1024 * 1024)
      throw new Error('session-file-unsafe');
    return await file.readFile();
  } finally { await file.close(); }
}

async function exclusiveWrite(filename, bytes) {
  const file = await fs.open(filename, 'wx', 0o600);
  try { await file.writeFile(bytes); await file.sync(); } finally { await file.close(); }
}

function aad(scope) {
  return Buffer.from(JSON.stringify({version: 1, runId: scope.runId,
    personaId: scope.personaId, origins: [...scope.origins].sort(), identity: scope.identity,
    pageUrl: scope.pageUrl, tenant: scope.tenant}));
}

async function locked(runDir, scope, operation) {
  const files = await locations(runDir, scope);
  await fs.mkdir(files.lock, {mode: 0o700}).catch(() => { throw new Error('session-recovery-busy'); });
  try { return await operation(files); } finally { await fs.rmdir(files.lock); }
}

export async function saveSession(runDir, scope, storage) {
  return locked(runDir, scope, async files => {
    let key;
    try { key = await safeRead(files.key); }
    catch (error) {
      if (error.code !== 'ENOENT') throw error;
      key = randomBytes(32);
      await exclusiveWrite(files.key, key);
    }
    const iv = randomBytes(12);
    const cipher = createCipheriv('aes-256-gcm', key, iv);
    cipher.setAAD(aad(scope));
    const encrypted = Buffer.concat([cipher.update(JSON.stringify(storage), 'utf8'), cipher.final()]);
    const bytes = Buffer.from(JSON.stringify({version: 1, iv: iv.toString('base64'),
      tag: cipher.getAuthTag().toString('base64'), data: encrypted.toString('base64')}));
    const temporary = `${files.state}.${randomBytes(8).toString('hex')}`;
    try {
      await exclusiveWrite(temporary, bytes);
      await fs.rename(temporary, files.state);
    } finally { await fs.rm(temporary, {force: true}); }
    return {status: 'saved'};
  });
}

export async function loadSession(runDir, scope) {
  return locked(runDir, scope, async files => {
    try {
      const key = await safeRead(files.key);
      const value = JSON.parse(await safeRead(files.state));
      if (value.version !== 1) throw new Error();
      const cipher = createDecipheriv('aes-256-gcm', key, Buffer.from(value.iv, 'base64'));
      cipher.setAAD(aad(scope));
      cipher.setAuthTag(Buffer.from(value.tag, 'base64'));
      return JSON.parse(Buffer.concat([cipher.update(Buffer.from(value.data, 'base64')), cipher.final()]).toString());
    } catch { throw new Error('session-state-unavailable-or-scope-mismatch'); }
  });
}

export async function forgetSession(runDir, scope) {
  return locked(runDir, scope, async files => {
    for (const filename of [files.state, files.key]) {
      const info = await fs.lstat(filename).catch(error => {
        if (error.code === 'ENOENT') return null;
        throw error;
      });
      if (info && (!info.isFile() || info.isSymbolicLink())) throw new Error('session-file-unsafe');
      await fs.rm(filename, {force: true});
    }
    return {status: 'forgotten'};
  });
}

function identityLocator(page, target) {
  switch (target.kind) {
    case 'role': return page.getByRole(target.role, {name: target.name, exact: target.exact});
    case 'label': return page.getByLabel(target.value, {exact: target.exact ?? true});
    case 'text': return page.getByText(target.value, {exact: target.exact ?? true});
    case 'test-id': return page.getByTestId(target.value);
    case 'css': return page.locator(target.value);
    default: throw new Error('session-persona-check-invalid');
  }
}

async function verifyPersona(page, check, timeout) {
  const locator = identityLocator(page, check.target);
  await locator.waitFor({state: 'visible', timeout});
  if (await locator.innerText({timeout}) !== check.value) throw new Error('session-persona-mismatch');
}

export async function executeSessionAction({page, action, runDir, runId, allowedOrigins}) {
  if (!SESSION_ACTIONS.has(action.action)) throw new Error('unsupported-session-operation');
  const url = page.url();
  if (!allowedOrigins.includes(new URL(url).origin)) throw new Error('session-origin-mismatch');
  // An allowlist grants navigation scope, not permission to share authentication
  // across environments or tenant URLs within that scope.
  const scope = {runId, personaId: action.parameters.persona_id, origins: [new URL(url).origin],
    pageUrl: url, identity: action.parameters.persona_check, tenant: action.parameters.tenant_check};
  let status;
  if (action.action === 'session-forget') {
    ({status} = await forgetSession(runDir, scope));
  } else {
    const context = page.context();
    if (context.pages().length !== 1) throw new Error('session-context-is-shared');
    if (scope.tenant) await verifyPersona(page, scope.tenant, action.timeout_ms);
    if (action.action === 'session-save') {
      await verifyPersona(page, scope.identity, action.timeout_ms);
      const storage = await context.storageState();
      storage.origins = storage.origins.filter(row => scope.origins.includes(row.origin));
      const hosts = scope.origins.map(origin => new URL(origin).hostname);
      storage.cookies = storage.cookies.filter(cookie => hosts.some(host => host === cookie.domain.replace(/^\./, '')
        || host.endsWith(`.${cookie.domain.replace(/^\./, '')}`)));
      ({status} = await saveSession(runDir, scope, storage));
    } else {
      const storage = await loadSession(runDir, scope);
      await context.setStorageState(storage);
      await page.goto(url, {waitUntil: 'domcontentloaded', timeout: action.timeout_ms});
      await verifyPersona(page, scope.identity, action.timeout_ms);
      if (scope.tenant) await verifyPersona(page, scope.tenant, action.timeout_ms);
      status = 'restored';
    }
  }
  return {observed: {predicate: 'session-status', value: status}, mutation_outcome: 'not-applicable'};
}
