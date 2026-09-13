#!/usr/bin/env node
/** Exact-tab Playwright JSON-lines bridge. No source strings or selectors are evaluated. */
import readline from 'node:readline';
import { createRequire } from 'node:module';
import { setTimeout as delay } from 'node:timers/promises';

const require = createRequire(import.meta.url);
const { chromium } = require('@playwright/test');
const version = require('@playwright/test/package.json').version;
if (version !== '1.62.1') throw new Error('Playwright host requires version 1.62.1');
let browser;
let page;
let targetId;
let cdpEndpointId;
let allowedOrigins = [];
const consoleEvents = [];
const networkEvents = [];

function inScope(url) {
  try { return allowedOrigins.includes(new URL(url).origin); } catch { return false; }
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
  page.on('console', message => consoleEvents.push({ level: message.type(), text: message.text() }));
  page.on('response', response => networkEvents.push({ url: response.url(), status: response.status() }));
  // Stop accidental navigation beyond the sealed perimeter before its request.
  await page.route('**/*', route => route.request().isNavigationRequest()
    && route.request().frame() === page.mainFrame() && !inScope(route.request().url())
    ? route.abort('blockedbyclient') : route.continue());
  return { attached: true, ...(await identity()) };
}
async function execute(request) {
  const action = request.action;
  if (!supported(action)) throw new Error('Unsupported typed browser operation');
  if (!Number.isInteger(action.timeout_ms) || action.timeout_ms < 1 || action.timeout_ms > 30000)
    throw new Error('Invalid operation timeout');
  const targetUrl = action.target.kind === 'url' ? new URL(action.target.value, page.url()).href : null;
  if (action.action === 'navigate' && !inScope(targetUrl)) throw new Error('Navigation is outside scope');
  await identity();
  const node = locator(action.target);
  const deadline = performance.now() + action.timeout_ms;
  const options = { timeout: action.timeout_ms };
  const consoleStart = consoleEvents.length;
  const networkStart = networkEvents.length;
  switch (action.action) {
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
  switch (predicate) {
    case 'accessible': return await node.isVisible() && Boolean(await node.ariaSnapshot(options));
    case 'visible': return node.isVisible();
    case 'hidden': return node.isHidden();
    case 'enabled': return node.isEnabled(options);
    case 'text-equals': return node.innerText(options);
    case 'value-equals': return node.inputValue(options);
    case 'url-equals': {
      const current = new URL(page.url());
      return typeof action.expected.value === 'string' && action.expected.value.startsWith('/')
        ? current.pathname + current.search + current.hash : current.href;
    }
    case 'count-equals': return node.count();
    default: throw new Error('Unsupported predicate');
  }
  };
  // Execute once, then observe until the same operation's deadline. Client-side
  // routing and streamed UI can settle after click() returns. Waiting never
  // replays the action and an unmet expectation still returns the actual value.
  let value = await observe();
  while (JSON.stringify(value) !== JSON.stringify(action.expected.value) && performance.now() < deadline) {
    await delay(Math.min(50, Math.max(1, deadline - performance.now())));
    if (performance.now() >= deadline) break;
    await identity();
    if (performance.now() >= deadline) break;
    try { value = await observe(); }
    catch (error) {
      if (error.name === 'TimeoutError' && performance.now() >= deadline) break;
      throw error;
    }
  }
  return {
    observed: { predicate, value }, ...(await identity()),
    mutation_outcome: action.mutation === 'none' ? 'not-applicable' : 'unknown',
    console: consoleEvents.slice(consoleStart), network: networkEvents.slice(networkStart),
  };
}
const lines = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of lines) {
  let request;
  try {
    request = JSON.parse(line);
    let result;
    if (request.method === 'attach') result = await attach(request);
    else if (request.method === 'preflight') result = { supported: supported(request.action), ...(await identity()) };
    else if (request.method === 'execute') result = await execute(request);
    else if (request.method === 'close') { await browser?.close(); result = { closed: true }; }
    else throw new Error('Unsupported bridge method');
    process.stdout.write(JSON.stringify({ id: request.id, ok: true, result }) + '\n');
  } catch (error) {
    // The Python caller supplies source context; avoid echoing URLs/credentials/errors from page content.
    process.stdout.write(JSON.stringify({ id: request?.id ?? null, ok: false, error: 'browser-operation-failed' }) + '\n');
  }
}
await browser?.close();
