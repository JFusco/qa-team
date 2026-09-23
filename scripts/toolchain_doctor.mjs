#!/usr/bin/env node
/** Check the shipped companion bundle and exercise only disposable local targets. */
import { createHash } from 'node:crypto';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { createRequire } from 'node:module';
import { mkdtemp, readFile, rm, stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const exec = promisify(execFile);
const require = createRequire(import.meta.url);
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const expectedSkills = ['agent-browser', 'verification', 'investigation-mode', 'chrome-devtools', 'memory-leak-debugging', 'qa-session-recovery'];

export async function validateBundle(directory = root) {
  const manifest = JSON.parse(await readFile(path.join(directory, 'companion-skills.json'), 'utf8'));
  if (manifest.version !== 1 || !Array.isArray(manifest.skills)
      || manifest.skills.length !== expectedSkills.length
      || expectedSkills.some(name => manifest.skills.filter(item => item.name === name).length !== 1)) {
    throw new Error('Companion manifest must contain exactly the six supported skills');
  }
  const checks = [];
  for (const entry of manifest.skills) {
    if (entry.path !== `skills/${entry.name}`) throw new Error(`Invalid companion path: ${entry.name}`);
    const skillRoot = path.join(directory, entry.path);
    if (!(await stat(path.join(skillRoot, 'SKILL.md'))).isFile()) throw new Error(`Missing skill: ${entry.name}`);
    const files = Object.entries(entry.files ?? {});
    // Locally authored skills are maintained with the repository. Vendored files
    // need a complete integrity inventory, including their integration entrypoint.
    if (entry.upstream && (!files.length || !entry.files['SKILL.md'] || !entry.files.LICENSE)) {
      throw new Error(`Incomplete companion integrity inventory: ${entry.name}`);
    }
    for (const [relative, expected] of files) {
      if (path.isAbsolute(relative) || relative.split(/[\\/]/).includes('..')) throw new Error('Unsafe companion file path');
      const actual = createHash('sha256').update(await readFile(path.join(skillRoot, relative))).digest('hex');
      if (actual !== expected) throw new Error(`Companion integrity mismatch: ${entry.name}/${relative}`);
    }
    checks.push({ name: `skill:${entry.name}`, ok: true, revision: entry.upstream?.revision ?? 'repository' });
  }
  return { manifest, checks };
}

async function runtimeChecks(manifest) {
  const checks = [];
  const packageJson = JSON.parse(await readFile(path.join(root, 'package.json'), 'utf8'));
  for (const [name, version] of Object.entries(manifest.runtimes)) {
    if (packageJson.devDependencies[name] !== version) throw new Error(`Runtime pin mismatch: ${name}`);
    const installed = require(`${name}/package.json`).version;
    if (installed !== version) throw new Error(`Runtime version mismatch: ${name} (${installed}, expected ${version})`);
    checks.push({ name: `runtime:${name}`, ok: true, version });
  }
  const { stdout } = await exec(process.execPath, [path.join(root, 'node_modules/agent-browser/bin/agent-browser.js'), '--version'], { timeout: 10000 });
  if (stdout.trim() !== `agent-browser ${manifest.runtimes['agent-browser']}`) throw new Error('Agent-browser native runtime unavailable');
  return checks;
}

async function fixtureChecks() {
  process.env.PLAYWRIGHT_BROWSERS_PATH = '0';
  const { chromium } = await import('@playwright/test');
  const { DevToolsDiagnostics } = await import('./devtools_diagnostics.mjs');
  const { AgentBrowserDriver } = await import('./agent_browser_host.mjs');
  const directory = await mkdtemp(path.join(os.tmpdir(), 'qa-toolchain-'));
  const fixture = createServer((_request, response) => {
    response.setHeader('Content-Type', 'text/html');
    response.end('<!doctype html><title>QA toolchain fixture</title><h1>QA companion capability fixture</h1><button>Fixture action</button>');
  });
  let context;
  let diagnostics;
  let agent;
  let completed = false;
  try {
    await new Promise((resolve, reject) => {
      const timeout = setTimeout(() => reject(new Error('Local fixture listener unavailable')), 5000);
      fixture.once('error', error => { clearTimeout(timeout); reject(error); });
      fixture.listen(0, '127.0.0.1', () => { clearTimeout(timeout); resolve(); });
    });
    const origin = `http://127.0.0.1:${fixture.address().port}`;
    const profile = path.join(directory, 'chromium');
    context = await chromium.launchPersistentContext(profile, { headless: true, args: ['--remote-debugging-port=0'] });
    const page = context.pages()[0];
    await page.goto(origin);
    const session = await context.newCDPSession(page);
    const { targetInfo } = await session.send('Target.getTargetInfo');
    await session.detach();
    const [port, socketPath] = (await readFile(path.join(profile, 'DevToolsActivePort'), 'utf8')).trim().split('\n');
    const websocket = `ws://127.0.0.1:${port}${socketPath}`;
    agent = new AgentBrowserDriver();
    await agent.attach({ websocket_url: websocket, target_id: targetInfo.targetId });
    const snapshot = await agent.command(['snapshot']);
    if (!JSON.stringify(snapshot).includes('QA companion capability fixture')) throw new Error('Agent-browser snapshot did not observe the fixture');
    diagnostics = new DevToolsDiagnostics({ websocket_url: websocket, target_id: targetInfo.targetId, allowed_origins: [origin], diagnostic_root: path.join(directory, 'diagnostics') });
    await diagnostics.initialize();
    await diagnostics.identity();
    await diagnostics.execute({ action: 'inspect-console', target: { kind: 'document' }, mutation: 'none', expected: { predicate: 'diagnostic-status', value: 'captured' }, parameters: {} });
    // initialize also checks the actual MCP tools/list response for performance
    // and heap capture/comparison capabilities without expensive profiling here.
    completed = true;
    return [
      { name: 'browser:playwright', ok: true, capability: 'disposable Chromium/CDP' },
      { name: 'browser:agent-browser', ok: true, capability: 'exact target selection and snapshot' },
      { name: 'diagnostics:devtools', ok: true, capability: 'exact target, console, performance and memory tools' },
    ];
  } finally {
    const cleanupErrors = [];
    try { await diagnostics?.close(); } catch (error) { cleanupErrors.push(error); }
    try { await agent?.close(); } catch (error) { cleanupErrors.push(error); }
    try { await context?.close(); } catch (error) { cleanupErrors.push(error); }
    if (fixture.listening) await new Promise(resolve => fixture.close(resolve));
    await rm(directory, { recursive: true, force: true });
    if (completed && cleanupErrors.length) throw new Error('Disposable browser fixture cleanup failed');
  }
}

export async function doctor({ staticOnly = false } = {}) {
  const checks = [];
  try {
    const bundle = await validateBundle();
    checks.push(...bundle.checks, ...await runtimeChecks(bundle.manifest));
    if (!staticOnly) checks.push(...await fixtureChecks());
    return { ok: true, mode: staticOnly ? 'static' : 'capability', browser_checks: staticOnly ? 'not_run' : 'passed', checks };
  } catch (error) {
    return { ok: false, mode: staticOnly ? 'static' : 'capability', checks, error: { code: 'TOOLCHAIN_UNAVAILABLE', message: error.message } };
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const invalid = args.filter(arg => !['--json', '--static'].includes(arg));
  if (invalid.length) { process.stderr.write('Usage: node scripts/toolchain_doctor.mjs [--json] [--static]\n'); process.exitCode = 2; }
  else {
    const result = await doctor({ staticOnly: args.includes('--static') });
    process.stdout.write(args.includes('--json') ? JSON.stringify(result) + '\n'
      : `${result.ok ? 'PASS' : 'FAIL'}: companion toolchain (${result.mode})\n${result.checks.map(check => `  PASS ${check.name}`).join('\n')}\n${result.error?.message ?? ''}\n`);
    process.exitCode = result.ok ? 0 : 1;
  }
}
