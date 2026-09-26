#!/usr/bin/env node
/** Agent-browser mutations with the shared exact-target guard and observation path. */
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { setTimeout as delay } from 'node:timers/promises';
import { mkdtemp, writeFile, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import { runHost } from './playwright_host.mjs';
const require = createRequire(import.meta.url);
const exec = promisify(execFile);
const packagePath = require.resolve('agent-browser/package.json');
const executable = path.join(path.dirname(packagePath), 'bin/agent-browser.js');
if (require(packagePath).version !== '0.38.1') throw new Error('Unsupported agent-browser version');

export class AgentBrowserDriver {
  supported(action) {
    // Native find supports click/fill, but cannot focus or select. Do not silently
    // downgrade semantic locators or execute a different backend for those actions.
    return !['select', 'press'].includes(action?.action) || ['css', 'document', 'test-id', 'role'].includes(action.target?.kind);
  }
  async command(args, timeout = 30000, pin = true) {
    // Never inherit profiles, restore, plugins or another assignment's session.
    const env = Object.fromEntries(Object.entries(process.env).filter(([key]) => !key.startsWith('AGENT_BROWSER_')));
    const { stdout } = await exec(process.execPath, [executable, '--config', this.config,
      '--session', this.session, '--cdp', this.endpoint, '--json', ...(pin ? ['--pin-tab'] : []), ...args], {
      env: { ...env, AGENT_BROWSER_SOCKET_DIR: this.directory, AGENT_BROWSER_DEFAULT_TIMEOUT: '30000', AGENT_BROWSER_IDLE_TIMEOUT_MS: '60000' },
      timeout: timeout + 5000, maxBuffer: 1024 * 1024,
    });
    const result = JSON.parse(stdout);
    if (result.success !== true) throw new Error('Agent-browser operation failed');
    return result.data;
  }
  async attach(request) {
    this.directory = await mkdtemp(path.join(tmpdir(), 'qa-ab-'));
    this.session = 'qa-' + path.basename(this.directory).slice(-6);
    this.config = path.join(this.directory, 'config.json');
    await writeFile(this.config, '{}', { mode: 0o600 });
    this.targetId = request.target_id;
    this.endpoint = request.websocket_url;
    await this.command(['connect', request.websocket_url], 30000, false);
    this.daemonPid = Number((await readFile(path.join(this.directory, `${this.session}.pid`), 'utf8')).trim());
    if (!Number.isSafeInteger(this.daemonPid) || this.daemonPid < 2) throw new Error('Invalid agent-browser daemon identity');
    // Initial attach is observational; explicit target selection precedes any action.
    await this.command(['tab', this.targetId], 30000, false);
    await this.identity();
  }
  async identity() {
    const data = await this.command(['tab', 'list']);
    const tabs = data.tabs;
    const active = tabs?.filter(tab => tab.active);
    if (active?.length !== 1 || active[0].targetId !== this.targetId)
      throw new Error('Agent-browser exact target was lost');
  }
  async execute(action, targetUrl) {
    await this.identity();
    const target = action.target;
    let prefix;
    // Native semantic locators avoid serializing executable locator expressions.
    if (target.kind === 'role') prefix = ['find', 'role', target.role];
    else if (target.kind === 'label') prefix = ['find', 'label', target.value];
    else if (target.kind === 'text') prefix = ['find', 'text', target.value];
    else if (target.kind === 'test-id' && !['select', 'press'].includes(action.action)) prefix = ['find', 'testid', target.value];
    const suffix = target.kind === 'role' ? ['--name', target.name, ...(target.exact ? ['--exact'] : [])]
      : prefix && target.exact !== false ? ['--exact'] : [];
    let selector = target.kind === 'document' ? 'body' : target.kind === 'test-id' ? `[data-testid=${JSON.stringify(target.value)}]` : target.value;
    if (target.kind === 'role' && ['select', 'press'].includes(action.action)) {
      const snapshot = await this.command(['snapshot'], action.timeout_ms);
      const matches = Object.entries(snapshot.refs ?? {}).filter(([, ref]) => ref.role === target.role
        && (target.exact ? ref.name === target.name : (ref.name ?? '').toLowerCase().includes(target.name.toLowerCase())));
      if (matches.length !== 1) throw new Error('Semantic target is missing or ambiguous');
      selector = '@' + matches[0][0];
      prefix = null;
    }
    const run = (verb, value) => this.command(prefix
      ? [...prefix, verb, ...(value === undefined ? [] : [value]), ...suffix]
      : [verb, selector, ...(value === undefined ? [] : [value])], action.timeout_ms);
    switch (action.action) {
      case 'navigate':
        await this.command(['open', targetUrl], action.timeout_ms);
        // The native CLI can acknowledge `open` before the new document is
        // observable. Snapshot provides the same readiness barrier used by
        // accessibility checks without replaying the navigation.
        await this.command(['snapshot'], action.timeout_ms);
        break;
      case 'click': await run('click'); break;
      case 'fill': await run('fill', action.parameters.value); break;
      case 'select': await run('select', action.parameters.value); break;
      case 'press':
        await run('focus');
        await this.command(['press', action.parameters.key], action.timeout_ms);
        break;
      case 'accessibility-readiness': await this.command(['snapshot'], action.timeout_ms); break;
      default: break; // Assertions use the shared pinned Playwright observer.
    }
    await this.identity();
  }
  async close() {
    if (!this.directory) return;
    if (!this.daemonPid) {
      try {
        this.daemonPid = Number((await readFile(path.join(this.directory, `${this.session}.pid`), 'utf8')).trim());
        if (!Number.isSafeInteger(this.daemonPid) || this.daemonPid < 2) throw new Error('Invalid daemon teardown identity');
      } catch (error) { if (error.code !== 'ENOENT') throw error; }
    }
    try { await this.command(['close'], 2000, false); } catch { /* Teardown must also cover a wedged native command. */ }
    if (this.daemonPid) {
      const alive = () => { try { process.kill(this.daemonPid, 0); return true; } catch (error) { if (error.code === 'ESRCH') return false; throw error; } };
      for (const signal of ['SIGTERM', 'SIGKILL']) {
        if (!alive()) break;
        process.kill(this.daemonPid, signal);
        for (let i = 0; i < 20 && alive(); i++) await delay(25);
      }
      if (alive()) throw new Error('Agent-browser daemon teardown unconfirmed');
    }
    await rm(this.directory, { recursive: true, force: true });
    this.directory = null; this.daemonPid = null;
  }
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await runHost(new AgentBrowserDriver());
