#!/usr/bin/env node
/** Exact-tab Playwright JSON-lines bridge. No source strings or selectors are evaluated. */
import readline from 'node:readline';
import { createRequire } from 'node:module';
import { setTimeout as delay } from 'node:timers/promises';
import { pathToFileURL } from 'node:url';
import { DevToolsDiagnostics, isDiagnostic } from './devtools_diagnostics.mjs';
import { SESSION_ACTIONS, executeSessionAction } from './session_recovery.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('@playwright/test');
const version = require('@playwright/test/package.json').version;
if (version !== '1.62.1') throw new Error('Playwright host requires version 1.62.1');
let browser;
let page;
let targetId;
let cdpEndpointId;
let allowedOrigins = [];
let driver;
let diagnostics;
let attachment;
const consoleEvents = [];
const networkEvents = [];
const controlledPages = new WeakSet();
const EVENT_LIMIT = 512;
let eventSequence = 0;
let consoleCursor = 0;
let networkCursor = 0;

function remember(buffer, event) {
  buffer.push({ sequence: ++eventSequence, event });
  if (buffer.length > EVENT_LIMIT) buffer.splice(0, buffer.length - EVENT_LIMIT);
}
function drain(buffer, cursor) {
  const rows = buffer.filter(row => row.sequence > cursor);
  return {
    cursor: rows.at(-1)?.sequence ?? cursor,
    events: rows.map(row => row.event),
  };
}

function inScope(url) {
  try { return allowedOrigins.includes(new URL(url).origin); } catch { return false; }
}
function requestPage(request) {
  try { return request.frame().page(); } catch { return null; }
}
function locator(target) {
  switch (target.kind) {
    case 'document': return page.locator('body');
    case 'role': return page.getByRole(target.role, { name: target.name, exact: target.exact });
    case 'label': return page.getByLabel(target.value, { exact: target.exact ?? true });
    case 'test-id': return page.getByTestId(target.value);
    case 'text': return page.getByText(target.value, { exact: target.exact ?? true });
    case 'css': return page.locator(target.value);
    case 'url': return null;
    default: throw new Error('Unsupported target kind');
  }
}
function supported(action) {
  if (attachment?.discovery) return action && ['navigate', 'inspect-page'].includes(action.action)
    && (action.action === 'navigate' ? action.target?.kind === 'url' : action.target?.kind === 'document');
  if (driver && !driver.supported(action)) return false;
  if (isDiagnostic(action)) return true;
  if (SESSION_ACTIONS.has(action?.action)) return action.target?.kind === 'document' && action.mutation === 'none' && action.expected?.predicate === 'session-status';
  return action && ['accessibility-readiness', 'navigate', 'click', 'fill', 'select', 'press', 'assert-visible',
    'assert-hidden', 'assert-enabled', 'assert-text', 'assert-value', 'assert-url'].includes(action.action)
    && ['accessible', 'visible', 'hidden', 'enabled', 'text-equals', 'value-equals', 'url-equals',
      'count-equals'].includes(action.expected?.predicate);
}
async function identity() {
  if (!page || page.isClosed()) throw new Error('Browser target is unavailable');
  const session = await page.context().newCDPSession(page);
  try {
    const result = await session.send('Target.getTargetInfo');
    if (result.targetInfo.targetId !== targetId) throw new Error('Browser target changed');
  } finally { await session.detach(); }
  if (!inScope(page.url())) throw new Error('Browser target is outside allowed origins');
  return { target_id: targetId, url: page.url(), cdp_endpoint_id: cdpEndpointId };
}
async function attach(request) {
  if (browser) throw new Error('Host already attached');
  allowedOrigins = request.allowed_origins;
  if (!Array.isArray(allowedOrigins) || !allowedOrigins.length) throw new Error('Allowed origins required');
  targetId = request.target_id;
  const endpointUrl = new URL(request.endpoint);
  const websocketUrl = endpointUrl.protocol.startsWith('http')
    ? new URL((await (await fetch(new URL('/json/version', endpointUrl), {signal: AbortSignal.timeout(10000)})).json()).webSocketDebuggerUrl)
    : endpointUrl;
  cdpEndpointId = websocketUrl.pathname;
  if (request.expected_cdp_endpoint_id && request.expected_cdp_endpoint_id !== cdpEndpointId)
    throw new Error('Browser endpoint identity does not match sealed resource');
  browser = await chromium.connectOverCDP(request.endpoint, { timeout: 30000 });
  for (const context of browser.contexts()) {
    for (const candidate of context.pages()) {
      const session = await context.newCDPSession(candidate);
      try {
        const result = await session.send('Target.getTargetInfo');
        if (result.targetInfo.targetId === targetId) page = candidate;
      } finally { await session.detach(); }
    }
  }
  if (!page) throw new Error('Exact browser target was not found');
  await identity();
  const context = page.context();
  const observePage = candidate => {
    controlledPages.add(candidate);
    candidate.on('console', message => remember(consoleEvents, {
      level: message.type(), text: message.text(),
    }));
    candidate.on('pageerror', error => remember(consoleEvents, {
      level: 'pageerror', text: error.message,
    }));
  };
  observePage(page);
  context.on('page', candidate => {
    void (async () => {
      const opener = await candidate.opener();
      if (!opener || !controlledPages.has(opener)) return;
      observePage(candidate);
      await candidate.close();
    })().catch(() => {});
  });
  context.on('response', response => {
    const candidate = requestPage(response.request());
    if (!candidate || !controlledPages.has(candidate)) return;
    remember(networkEvents, { url: response.url(), status: response.status() });
  });
  context.on('requestfailed', request => {
    const candidate = requestPage(request);
    if (candidate ? !controlledPages.has(candidate) : inScope(request.url())) return;
    remember(networkEvents, { url: request.url(), status: 0, failure: 'request-failed' });
  });
  // Fence the sealed page and every popup it creates before an out-of-scope
  // document request can leave the browser context.
  await context.route('**/*', async route => {
    const request = route.request();
    if (!request.isNavigationRequest() || inScope(request.url())) {
      await route.continue();
      return;
    }
    const candidate = requestPage(request);
    // Chromium exposes a popup's first document request before its frame. It
    // cannot belong to the already sealed target, so deny it at the context
    // boundary instead of allowing an unidentifiable navigation.
    if (!candidate) {
      await route.abort('blockedbyclient');
      return;
    }
    const opener = candidate === page ? null : await candidate.opener().catch(() => null);
    const controlled = controlledPages.has(candidate) || Boolean(opener && controlledPages.has(opener));
    if (controlled) {
      await route.abort('blockedbyclient');
      return;
    }
    await route.continue();
  });
  attachment = { ...request, websocket_url: websocketUrl.href };
  if (driver) await driver.attach(attachment);
  return { attached: true, ...(await identity()) };
}
async function execute(request) {
  const action = request.action;
  if (!supported(action)) throw new Error('Unsupported typed browser operation');
  if (!Number.isInteger(action.timeout_ms) || action.timeout_ms < 1 || action.timeout_ms > 30000)
    throw new Error('Invalid operation timeout');
  if (SESSION_ACTIONS.has(action.action)) {
    await identity();
    const result = await executeSessionAction({ page, action, runDir: attachment.run_dir, runId: attachment.run_id, allowedOrigins });
    return { ...result, ...(await identity()), console: [], network: [] };
  }
  if (isDiagnostic(action)) {
    await identity();
    diagnostics ??= new DevToolsDiagnostics(attachment);
    const result = await diagnostics.execute(action);
    return { observed: { predicate: 'diagnostic-status', value: result.status }, ...(await identity()),
      mutation_outcome: 'not-applicable', diagnostic: result, console: [], network: [] };
  }
  const targetUrl = action.target.kind === 'url' ? new URL(action.target.value, page.url()).href : null;
  if (action.action === 'navigate' && !inScope(targetUrl)) throw new Error('Navigation is outside scope');
  await identity();
  const node = locator(action.target);
  if (attachment?.discovery) {
    if (action.action === 'navigate') await page.goto(targetUrl, { timeout: action.timeout_ms, waitUntil: 'domcontentloaded' });
    const current = await identity();
    const url = new URL(current.url);
    url.search = ''; url.hash = '';
    const links = [];
    let snapshot = '';
    if (action.action === 'inspect-page') {
      snapshot = await page.locator('body').ariaSnapshot({ timeout: action.timeout_ms });
      for (const anchor of await page.getByRole('link').all()) {
        const actual = await anchor.evaluate(element => ({ tag: element.tagName, href: element.href }));
        if (actual.tag !== 'A' || typeof actual.href !== 'string' || !actual.href) continue;
        const href = actual.href;
        let destination;
        try { destination = new URL(href, current.url); } catch { continue; }
        if (destination.username || destination.password || destination.origin !== url.origin || !inScope(destination.href)) continue;
        const match = (await anchor.ariaSnapshot()).match(/^- link ("(?:[^"\\]|\\.)*")/);
        if (!match) continue;
        links.push({ name: JSON.parse(match[1]), origin: destination.origin, path: destination.pathname,
          url_parts_removed: Boolean(destination.search || destination.hash) });
      }
      // Remove URL query/fragment values from accessibility URL fields and absolute URLs.
      // Native persistence still rejects any residual credential-like evidence.
      snapshot = snapshot.replace(/(\/url:\s*)([^\n]+)/g, (_line, prefix, value) => {
        try { const safe = new URL(value.trim(), current.url); safe.search = ''; safe.hash = '';
          return prefix + (value.trim().startsWith('/') ? safe.pathname : safe.href); }
        catch { return prefix + '[redacted]'; }
      }).replace(/https?:\/\/[^\s"<>]+/g, value => {
        try { const safe = new URL(value); safe.search = ''; safe.hash = ''; return safe.href; }
        catch { return '[redacted]'; }
      });
    }
    return { ...current, url: url.href, snapshot, links, mutation_outcome: 'not-applicable' };
  }
  if (action.action === 'click' && action.parameters.destination) {
    if (action.mutation !== 'none' || action.target.kind !== 'role' || action.target.role !== 'link' || action.target.exact !== true || await node.count() !== 1)
      throw new Error('Observed link activation requires one exact link target');
    const anchor = await node.evaluate(element => ({ tag: element.tagName, href: element.href }));
    const destination = new URL(action.parameters.destination, page.url());
    if (anchor.tag !== 'A' || anchor.href !== destination.href || destination.username || destination.password
        || destination.search || destination.hash || destination.origin !== new URL(page.url()).origin || !inScope(destination.href))
      throw new Error('Observed anchor destination changed or exceeds scope');
  }
  const deadline = performance.now() + action.timeout_ms;
  const options = { timeout: action.timeout_ms };
  if (driver && ['navigate', 'click', 'fill', 'select', 'press', 'accessibility-readiness'].includes(action.action)) {
    await driver.execute(action, targetUrl);
    // The native CLI can report the new URL before Chromium has committed the
    // document. Match the Playwright navigation contract before observing the
    // requested state so the next operation never sees a half-loaded page.
    if (action.action === 'navigate') await page.waitForLoadState('domcontentloaded', options);
  }
  else switch (action.action) {
    case 'navigate': await page.goto(targetUrl, { ...options, waitUntil: 'domcontentloaded' }); break;
    case 'click': await node.click(options); break;
    case 'fill': await node.fill(action.parameters.value, options); break;
    case 'select': await node.selectOption(action.parameters.value, options); break;
    case 'press': await (node ?? page.locator('body')).press(action.parameters.key, options); break;
    default: break;
  }
  const predicate = action.expected.predicate;
  const observe = async () => {
    const options = { timeout: Math.max(1, Math.ceil(deadline - performance.now())) };
    try {
      let value;
      switch (predicate) {
        case 'accessible': value = await node.isVisible() && Boolean(await node.ariaSnapshot(options)); break;
        case 'visible': value = await node.isVisible(); break;
        case 'hidden': value = await node.isHidden(); break;
        case 'enabled': value = await node.isEnabled(options); break;
        case 'text-equals': value = await node.innerText(options); break;
        case 'value-equals': value = await node.inputValue(options); break;
        case 'url-equals': {
          const current = new URL(page.url());
          value = typeof action.expected.value === 'string' && action.expected.value.startsWith('/')
            ? current.pathname + current.search + current.hash : current.href;
          break;
        }
        case 'count-equals': value = await node.count(); break;
        default: throw new Error('Unsupported predicate');
      }
      return { value, present: true };
    } catch (error) {
      if (error.name === 'TimeoutError' && ['text-equals', 'value-equals'].includes(predicate)) {
        let count;
        try { count = await node.count(); }
        catch (cause) { throw new Error('Browser target presence is unavailable', { cause }); }
        if (count === 0) return { value: '', present: false };
      }
      throw error;
    }
  };
  // Execute once, then observe until the same operation's deadline. Client-side
  // routing and streamed UI can settle after click() returns. Waiting never
  // replays the action and an unmet expectation still returns the actual value.
  let observation = await observe();
  while (JSON.stringify(observation.value) !== JSON.stringify(action.expected.value) && performance.now() < deadline) {
    await delay(Math.min(50, Math.max(1, deadline - performance.now())));
    if (performance.now() >= deadline) break;
    await identity();
    if (performance.now() >= deadline) break;
    try { observation = await observe(); }
    catch (error) {
      if (error.name === 'TimeoutError' && performance.now() >= deadline) break;
      throw error;
    }
  }
  const consoleResult = drain(consoleEvents, consoleCursor);
  const networkResult = drain(networkEvents, networkCursor);
  consoleCursor = consoleResult.cursor;
  networkCursor = networkResult.cursor;
  return {
    observed: {
      predicate,
      value: observation.value,
      ...(observation.present ? {} : { present: false }),
    }, ...(await identity()),
    mutation_outcome: action.mutation === 'none' ? 'not-applicable' : 'unknown',
    console: consoleResult.events, network: networkResult.events,
  };
}
export async function runHost(backendDriver) {
driver = backendDriver;
let closing;
const close = () => closing ??= (async () => {
  try { await diagnostics?.close(); }
  finally {
    try { await driver?.close(); }
    finally { await browser?.close(); }
  }
})();
process.once('SIGTERM', () => { void close().finally(() => process.exit(0)); });
const lines = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of lines) {
  let request;
  try {
    request = JSON.parse(line);
    let result;
    if (request.method === 'attach') result = await attach(request);
    else if (request.method === 'preflight') result = { supported: supported(request.action), ...(await identity()) };
    else if (request.method === 'execute') result = await execute(request);
    else if (request.method === 'close') { await close(); result = { closed: true }; }
    else throw new Error('Unsupported bridge method');
    process.stdout.write(JSON.stringify({ id: request.id, ok: true, result }) + '\n');
  } catch (error) {
    // The Python caller supplies source context; avoid echoing URLs/credentials/errors from page content.
    process.stdout.write(JSON.stringify({ id: request?.id ?? null, ok: false, error: 'browser-operation-failed' }) + '\n');
  }
}
await close();
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await runHost();
