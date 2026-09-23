/** Narrow, serialized Chrome DevTools MCP diagnostics. No page script evaluation. */
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import { mkdir, realpath, lstat, chmod, access } from 'node:fs/promises';
const require = createRequire(import.meta.url);
const actions = new Set(['inspect-console', 'inspect-network', 'performance-start', 'performance-stop', 'heap-snapshot', 'heap-compare']);
const CREDENTIAL_KEY = /password|passwd|passphrase|secret|authorization|cookie|token|api.?key/i;
const CREDENTIAL_NAME = String.raw`[a-z0-9_.-]*(?:password|passwd|passphrase|secret|authorization|cookie|token|api[-_.]?key)[a-z0-9_.-]*`;
const CREDENTIAL_FIELD_REFERENCE = new RegExp(`${CREDENTIAL_NAME}(?:\\\\?["'])?\\s*[:=]`, 'i');
const DIAGNOSTIC_PAGE_SIZE = 100;
const DIAGNOSTIC_PAGE_LIMIT = 5;
const SUMMARY_ARRAY_LIMIT = DIAGNOSTIC_PAGE_SIZE * DIAGNOSTIC_PAGE_LIMIT;
const REDACTED = '[redacted]';
export const isDiagnostic = action => actions.has(action?.action)
  && action.target?.kind === 'document' && action.mutation === 'none'
  && action.expected?.predicate === 'diagnostic-status';

function sanitizeString(value, ancestors, depth) {
  const bounded = value.slice(0, 12000);
  const trimmed = bounded.trim();
  if (/^[\[{\"]/.test(trimmed)) {
    try {
      return JSON.stringify(sanitizeValue(JSON.parse(trimmed), ancestors, depth + 1));
    } catch (error) {
      if (!(error instanceof SyntaxError)) throw error;
      // Escaped key names can conceal credentials from a raw-text pattern. A
      // JSON-looking value that cannot be parsed has no trustworthy field
      // boundary, so omit it rather than attempting partial sanitization.
      return '[redacted diagnostic message]';
    }
  }
  const withoutUrlCredentials = bounded.replace(/(?:https?|wss?):\/\/[^\s<>"']+/g, raw => {
    try { const url = new URL(raw); url.username = ''; url.password = ''; url.search = ''; url.hash = ''; return url.href; }
    catch { return '[url]'; }
  });
  // Non-JSON strings do not provide a reliable value boundary. If they name a
  // credential field, omit the whole message instead of partially replacing it.
  if (CREDENTIAL_FIELD_REFERENCE.test(withoutUrlCredentials)) return '[redacted diagnostic message]';
  return withoutUrlCredentials.replace(/\b(Bearer|Basic)\s+\S+/gi, '$1 [redacted]');
}

function sanitizeValue(value, ancestors, depth) {
  if (depth > 32) throw new Error('Diagnostic summary is too deeply nested');
  if (value === null || typeof value === 'boolean') return value;
  if (typeof value === 'number') {
    if (!Number.isFinite(value)) throw new Error('Diagnostic summary contains a non-finite number');
    return value;
  }
  if (typeof value === 'string') return sanitizeString(value, ancestors, depth);
  if (!value || typeof value !== 'object') throw new Error('Diagnostic summary is not safely serializable');
  if (ancestors.has(value)) throw new Error('Diagnostic summary contains a cycle');
  const prototype = Object.getPrototypeOf(value);
  if (!Array.isArray(value) && prototype !== Object.prototype && prototype !== null)
    throw new Error('Diagnostic summary contains an unsupported object');
  ancestors.add(value);
  try {
    if (Array.isArray(value))
      return value.slice(0, SUMMARY_ARRAY_LIMIT).map(item => sanitizeValue(item, ancestors, depth + 1));
    return Object.fromEntries(Object.entries(value).map(([key, item]) =>
      [key, CREDENTIAL_KEY.test(key) ? REDACTED : sanitizeValue(item, ancestors, depth + 1)]));
  } finally { ancestors.delete(value); }
}

export function sanitize(value) {
  const sanitized = sanitizeValue(value, new Set(), 0);
  try {
    if (JSON.stringify(sanitized) === undefined) throw new Error('empty serialization');
  } catch (error) { throw new Error('Diagnostic summary is not safely serializable', { cause: error }); }
  return sanitized;
}

export async function privateDiagnosticRoot(requested, runDir) {
  const destination = path.resolve(requested);
  let current;
  let components;
  if (runDir) {
    current = await realpath(runDir);
    if (current !== path.resolve(runDir) || !destination.startsWith(current + path.sep))
      throw new Error('Diagnostic root escapes the run');
    components = path.relative(current, destination).split(path.sep);
  } else {
    // Doctor's disposable parent already exists; do not recursively traverse an
    // arbitrary caller-selected path or follow a symlink at the output location.
    current = await realpath(path.dirname(destination));
    components = [path.basename(destination)];
  }
  for (const component of components) {
    current = path.join(current, component);
    await mkdir(current, { mode: 0o700 }).catch(error => { if (error.code !== 'EEXIST') throw error; });
    const info = await lstat(current);
    if (!info.isDirectory() || info.isSymbolicLink()) throw new Error('Unsafe diagnostic directory');
    await chmod(current, 0o700);
  }
  return current;
}

export class DevToolsDiagnostics {
  constructor(attachment) { this.attachment = attachment; this.client = null; this.trace = false; this.busy = false; this.snapshots = new Map(); }
  async initialize() {
    if (this.client) return;
    if (!this.attachment.diagnostic_root) throw new Error('Diagnostic artifact root required');
    const packagePath = require.resolve('chrome-devtools-mcp/package.json');
    if (require(packagePath).version !== '1.9.0') throw new Error('Unsupported diagnostic runtime');
    const base = path.dirname(packagePath);
    const { Client, StdioClientTransport, puppeteer } = await import(pathToFileURL(path.join(base, 'build/src/third_party/index.js')));
    this.root = await privateDiagnosticRoot(this.attachment.diagnostic_root, this.attachment.run_dir);
    this.browser = await puppeteer.connect({ browserWSEndpoint: this.attachment.websocket_url, defaultViewport: null });
    this.client = new Client({ name: 'qa-team-diagnostics', version: '1' }, { capabilities: {} });
    this.transport = new StdioClientTransport({ command: process.execPath, args: [path.join(base, 'build/src/bin/chrome-devtools-mcp.js'),
      '--wsEndpoint', this.attachment.websocket_url, '--memoryDebugging', '--experimentalStructuredContent',
      '--experimentalInteropTools', '--no-javascript-evaluation', '--no-usage-statistics', '--no-performance-crux',
      '--no-source-maps', '--workspace', this.root], stderr: 'ignore' });
    await this.client.connect(this.transport);
    this.startedAt = new Date().toISOString();
    const tools = await this.client.listTools();
    const names = new Set(tools.tools.map(tool => tool.name));
    for (const name of ['get_tab_id', 'list_pages', 'list_console_messages', 'list_network_requests',
      'performance_start_trace', 'performance_stop_trace', 'take_heapsnapshot', 'compare_heapsnapshots'])
      if (!names.has(name)) throw new Error('Required diagnostic capability unavailable');
  }
  async tool(name, args = {}) {
    const result = await this.client.callTool({ name, arguments: args }, undefined, { timeout: 30000 });
    if (result.isError || !result.structuredContent || result.structuredContent.reconnected)
      throw new Error('Diagnostic tool failed or browser reconnected');
    return result.structuredContent;
  }
  async collect(toolName, itemKey, pageId) {
    const items = [];
    let totalPages;
    let paginationChanged = false;
    for (let pageIdx = 0; pageIdx < DIAGNOSTIC_PAGE_LIMIT; pageIdx += 1) {
      const data = await this.tool(toolName, { pageId, pageSize: DIAGNOSTIC_PAGE_SIZE, pageIdx });
      if (data[itemKey] === undefined && data.pagination === undefined) {
        if (pageIdx !== 0) throw new Error('Diagnostic pagination ended unexpectedly');
        return { [itemKey]: [], coverage: {
          status: 'complete', reason: 'all-pages-collected', page_size: DIAGNOSTIC_PAGE_SIZE,
          page_limit: DIAGNOSTIC_PAGE_LIMIT, pages_collected: 1, events_collected: 0,
          total_pages: 1, next_page: null,
        } };
      }
      const pageItems = data[itemKey];
      const page = data.pagination;
      if (!Array.isArray(pageItems) || !page || page.invalidPage !== false
        || !Number.isInteger(page.currentPage) || page.currentPage !== pageIdx
        || !Number.isInteger(page.totalPages) || page.totalPages < 1
        || page.currentPage >= page.totalPages
        || typeof page.hasNextPage !== 'boolean' || typeof page.hasPreviousPage !== 'boolean'
        || page.hasNextPage !== (page.currentPage < page.totalPages - 1)
        || page.hasPreviousPage !== (page.currentPage > 0)
        || !Number.isInteger(page.startIndex) || !Number.isInteger(page.endIndex)
        || page.startIndex !== pageIdx * DIAGNOSTIC_PAGE_SIZE
        || page.endIndex !== page.startIndex + pageItems.length
        || pageItems.length > DIAGNOSTIC_PAGE_SIZE)
        throw new Error('Diagnostic pagination could not be verified');
      if (totalPages === undefined) totalPages = page.totalPages;
      else if (totalPages !== page.totalPages) paginationChanged = true;
      items.push(...pageItems);
      const limitReached = page.hasNextPage && pageIdx + 1 === DIAGNOSTIC_PAGE_LIMIT;
      const incomplete = paginationChanged || limitReached;
      if (!page.hasNextPage || incomplete) return { [itemKey]: items, coverage: {
        status: incomplete ? 'incomplete' : 'complete',
        reason: limitReached ? 'page-limit-reached'
          : paginationChanged ? 'pagination-changed' : 'all-pages-collected',
        page_size: DIAGNOSTIC_PAGE_SIZE, page_limit: DIAGNOSTIC_PAGE_LIMIT,
        pages_collected: pageIdx + 1, events_collected: items.length,
        total_pages: page.totalPages, next_page: limitReached ? pageIdx + 1 : null,
      } };
    }
    throw new Error('Diagnostic pagination could not be completed');
  }
  async identity() {
    // MCP 1.9 exposes tab-target IDs through get_tab_id. Its bundled Puppeteer
    // supplies the corresponding tab ID while public CDP proves the page target.
    // This pinned seam is tested against duplicate URLs; never infer identity from URL.
    let tabId;
    for (const page of await this.browser.pages()) {
      const session = await page.createCDPSession();
      try {
        const { targetInfo } = await session.send('Target.getTargetInfo');
        if (targetInfo.targetId === this.attachment.target_id) {
          if (!this.attachment.allowed_origins.includes(new URL(page.url()).origin)) throw new Error('Diagnostic target outside scope');
          tabId = page._tabId;
        }
      } finally { await session.detach(); }
    }
    if (typeof tabId !== 'string' || !tabId) throw new Error('Diagnostic target missing');
    const { pages } = await this.tool('list_pages');
    const matching = [];
    for (const row of pages ?? []) {
      const candidate = await this.tool('get_tab_id', { pageId: row.id });
      if (candidate.tabId === tabId) matching.push(row.id);
    }
    if (matching.length !== 1) throw new Error('Diagnostic target ambiguous or unavailable');
    return matching[0];
  }
  async artifact(id, extension, existing = false) {
    if (typeof id !== 'string' || !/^[a-z0-9][a-z0-9._:-]{0,127}$/.test(id)) throw new Error('Invalid diagnostic artifact id');
    const filename = path.join(this.root, id + extension);
    try {
      const info = await lstat(filename);
      if (!existing || !info.isFile() || info.isSymbolicLink()) throw new Error('Diagnostic artifact cannot be overwritten');
    } catch (error) { if (error.code !== 'ENOENT' || existing) throw error; }
    return filename;
  }
  async execute(action) {
    if (!isDiagnostic(action) || this.busy) throw new Error('Unsupported or concurrent diagnostic operation');
    this.busy = true;
    try {
      await this.initialize();
      const pageId = await this.identity();
      let data;
      let artifact;
      let status = 'captured';
      const parameters = action.parameters;
      switch (action.action) {
        case 'inspect-console':
          data = await this.collect('list_console_messages', 'consoleMessages', pageId);
          // `running` is the existing canonical non-success diagnostic value.
          // The coverage fields distinguish bounded/unstable collection from a trace.
          if (data.coverage.status === 'incomplete') status = 'running';
          break;
        case 'inspect-network':
          data = await this.collect('list_network_requests', 'networkRequests', pageId);
          if (data.coverage.status === 'incomplete') status = 'running';
          break;
        case 'performance-start':
          if (this.trace) throw new Error('Trace already running');
          data = await this.tool('performance_start_trace', { pageId, reload: false, autoStop: false });
          this.trace = true; status = 'running'; break;
        case 'performance-stop':
          if (!this.trace) throw new Error('Trace is not running');
          artifact = await this.artifact(parameters.artifact_id, '.trace.json');
          data = await this.tool('performance_stop_trace', { pageId, filePath: artifact });
          this.trace = false; status = 'complete'; break;
        case 'heap-snapshot':
          artifact = await this.artifact(parameters.artifact_id, '.heapsnapshot');
          await this.tool('take_heapsnapshot', { pageId, filePath: artifact });
          this.snapshots.set(parameters.artifact_id, this.attachment.target_id);
          data = { artifact_id: parameters.artifact_id }; break;
        case 'heap-compare': {
          if ([parameters.baseline_id, parameters.target_id].some(id => this.snapshots.get(id) !== this.attachment.target_id))
            throw new Error('Heap comparison requires this target snapshots from this host');
          const baseline = await this.artifact(parameters.baseline_id, '.heapsnapshot', true);
          const current = await this.artifact(parameters.target_id, '.heapsnapshot', true);
          data = await this.tool('compare_heapsnapshots', { baseFilePath: baseline, currentFilePath: current });
          status = 'complete'; break;
        }
      }
      if (artifact) { await access(artifact); await chmod(artifact, 0o600); }
      if (await this.identity() !== pageId) throw new Error('Diagnostic target changed');
      return { kind: action.action, status, target_id: this.attachment.target_id, collection_started_at: this.startedAt,
        ...(artifact ? { artifact: path.basename(artifact), restricted_raw_artifact: true } : {}), summary: sanitize(data) };
    } finally { this.busy = false; }
  }
  async close() {
    try {
      if (this.trace && this.client) {
        try { await this.tool('performance_stop_trace', { pageId: await this.identity() }); } catch { /* disconnect stops collectors */ }
      }
    } finally {
      await this.client?.close();
      await this.browser?.disconnect();
      this.client = null; this.trace = false;
    }
  }
}
