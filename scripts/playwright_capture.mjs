#!/usr/bin/env node

import { createHash } from "node:crypto";
import { readFile, mkdir, rename, stat, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

process.env.PLAYWRIGHT_BROWSERS_PATH = "0";

const require = createRequire(import.meta.url);
const PLAYWRIGHT_VERSION = "1.62.1";
const CHROMIUM_VERSION = "151.0.7922.34";
const CAPTURE_SCHEMA_VERSION = "browser-qa-capture/v3";
const INDEX_NAMES = {
  initial: "capture-index.json",
  retest: "retest-capture-index.json",
};
const CHECKPOINT_FILENAME_RE = /^\d{2}-[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.png$/;
const STABLE_ID_RE = /^[a-z0-9][a-z0-9._:-]{0,127}$/;
const DISABLE_ANIMATIONS_CSS = `
  *, *::before, *::after {
    animation-delay: 0s !important;
    animation-duration: 0s !important;
    animation-iteration-count: 1 !important;
    caret-color: transparent !important;
    scroll-behavior: auto !important;
    transition-delay: 0s !important;
    transition-duration: 0s !important;
  }
`;

class CaptureError extends Error {
  constructor(code, message, pathValue = null, details = null) {
    super(message);
    this.code = code;
    this.path = pathValue;
    this.details = details;
  }

  diagnostic() {
    const error = { code: this.code, message: this.message };
    if (this.path !== null) error.path = this.path;
    if (this.details !== null) error.details = this.details;
    return { ok: false, error };
  }
}

function expectObject(value, pathValue) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected an object", pathValue);
  }
  return value;
}

function expectKeys(value, pathValue, required, optional = []) {
  const allowed = new Set([...required, ...optional]);
  const missing = required.filter((key) => !(key in value));
  const extra = Object.keys(value).filter((key) => !allowed.has(key));
  if (missing.length || extra.length) {
    throw new CaptureError(
      "CAPTURE_SPEC_INVALID",
      "object keys do not match the capture contract",
      pathValue,
      { missing, extra },
    );
  }
}

function expectString(value, pathValue) {
  if (typeof value !== "string" || value.length === 0) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected a non-empty string", pathValue);
  }
  return value;
}

function expectStableId(value, pathValue) {
  const id = expectString(value, pathValue);
  if (!STABLE_ID_RE.test(id)) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected a stable lowercase identifier", pathValue);
  }
  return id;
}

function expectInteger(value, pathValue, minimum, maximum) {
  if (!Number.isInteger(value) || value < minimum || value > maximum) {
    throw new CaptureError(
      "CAPTURE_SPEC_INVALID",
      `expected an integer from ${minimum} through ${maximum}`,
      pathValue,
    );
  }
  return value;
}

function expectEnum(value, pathValue, choices) {
  if (!choices.includes(value)) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", `expected one of: ${choices.join(", ")}`, pathValue);
  }
  return value;
}

function parseHttpUrl(value, pathValue, baseUrl = undefined) {
  let parsed;
  try {
    parsed = new URL(expectString(value, pathValue), baseUrl);
  } catch {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected a valid HTTP(S) URL", pathValue);
  }
  if (!["http:", "https:"].includes(parsed.protocol) || parsed.username || parsed.password) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected an HTTP(S) URL without credentials", pathValue);
  }
  return parsed;
}

function validateLocator(raw, pathValue) {
  const locator = expectObject(raw, pathValue);
  expectKeys(locator, pathValue, ["strategy", "value"], ["role", "exact"]);
  const strategy = expectEnum(locator.strategy, `${pathValue}.strategy`, [
    "css",
    "test-id",
    "role",
    "label",
    "placeholder",
    "text",
  ]);
  expectString(locator.value, `${pathValue}.value`);
  if (strategy === "role") {
    expectString(locator.role, `${pathValue}.role`);
  } else if ("role" in locator) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "role is allowed only for role locators", `${pathValue}.role`);
  }
  if ("exact" in locator && typeof locator.exact !== "boolean") {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected a boolean", `${pathValue}.exact`);
  }
  return locator;
}

function validateAssertion(raw, pathValue) {
  const assertion = expectObject(raw, pathValue);
  const type = expectEnum(assertion.type, `${pathValue}.type`, [
    "visible",
    "text-equals",
    "text-contains",
    "attribute-equals",
  ]);
  if (type === "visible") {
    expectKeys(assertion, pathValue, ["type"]);
  } else if (type === "attribute-equals") {
    expectKeys(assertion, pathValue, ["type", "name", "value"]);
    expectString(assertion.name, `${pathValue}.name`);
    expectString(assertion.value, `${pathValue}.value`);
  } else {
    expectKeys(assertion, pathValue, ["type", "value"]);
    expectString(assertion.value, `${pathValue}.value`);
  }
  return assertion;
}

function validateAction(step, pathValue) {
  const action = expectEnum(step.action, `${pathValue}.action`, [
    "goto",
    "click",
    "fill",
    "press",
    "select-option",
    "check",
    "uncheck",
    "assert",
  ]);
  if (action === "goto") {
    expectKeys(step, pathValue, ["kind", "action", "url"]);
    expectString(step.url, `${pathValue}.url`);
  } else if (["click", "check", "uncheck"].includes(action)) {
    expectKeys(step, pathValue, ["kind", "action", "locator"]);
    validateLocator(step.locator, `${pathValue}.locator`);
  } else if (action === "press") {
    expectKeys(step, pathValue, ["kind", "action", "locator", "key"]);
    validateLocator(step.locator, `${pathValue}.locator`);
    expectString(step.key, `${pathValue}.key`);
  } else if (action === "select-option") {
    expectKeys(step, pathValue, ["kind", "action", "locator", "value"]);
    validateLocator(step.locator, `${pathValue}.locator`);
    expectString(step.value, `${pathValue}.value`);
  } else if (action === "fill") {
    expectKeys(step, pathValue, ["kind", "action", "locator"], ["value", "value_env"]);
    validateLocator(step.locator, `${pathValue}.locator`);
    const sources = ["value", "value_env"].filter((key) => key in step);
    if (sources.length !== 1) {
      throw new CaptureError(
        "CAPTURE_SPEC_INVALID",
        "fill requires exactly one of value or value_env",
        pathValue,
      );
    }
    expectString(step[sources[0]], `${pathValue}.${sources[0]}`);
  } else {
    expectKeys(step, pathValue, ["kind", "action", "locator", "assertion"]);
    validateLocator(step.locator, `${pathValue}.locator`);
    validateAssertion(step.assertion, `${pathValue}.assertion`);
  }
  return step;
}

function validateCheckpoint(step, pathValue) {
  expectKeys(
    step,
    pathValue,
    ["kind", "checkpoint_id", "filename", "locator", "assertion", "masks"],
    ["mask_color"],
  );
  expectStableId(step.checkpoint_id, `${pathValue}.checkpoint_id`);
  const filename = expectString(step.filename, `${pathValue}.filename`);
  if (!CHECKPOINT_FILENAME_RE.test(filename) || path.basename(filename) !== filename) {
    throw new CaptureError(
      "CAPTURE_SPEC_INVALID",
      "checkpoint filename must be a safe NN-lowercase-slug.png basename",
      `${pathValue}.filename`,
    );
  }
  validateLocator(step.locator, `${pathValue}.locator`);
  validateAssertion(step.assertion, `${pathValue}.assertion`);
  if (!Array.isArray(step.masks)) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected an array", `${pathValue}.masks`);
  }
  step.masks.forEach((mask, index) => validateLocator(mask, `${pathValue}.masks[${index}]`));
  if ("mask_color" in step && !/^#[0-9a-fA-F]{6}$/.test(step.mask_color)) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected a six-digit hex color", `${pathValue}.mask_color`);
  }
  return step;
}

function validateDeploymentIdentity(raw, targetUrl) {
  const path = "$.deployment_identity";
  const identity = expectObject(raw, path);
  expectEnum(identity.status, `${path}.status`, ["verified", "unverified"]);
  expectKeys(identity, path, ["schema_version", "status", "url", "observed_at", ...(identity.status === "verified" ? ["identifier_type", "value", "source"] : [])]);
  if (identity.schema_version !== "qa-deployment-identity/v1" || identity.url !== targetUrl) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "Deployment identity schema or URL does not match", path);
  }
  parseHttpUrl(identity.url, `${path}.url`);
  if (typeof identity.observed_at !== "string" || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(identity.observed_at) || !Number.isFinite(Date.parse(identity.observed_at))) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "Expected an observation timestamp with timezone", `${path}.observed_at`);
  }
  const [year, month, day] = identity.observed_at.slice(0, 10).split("-").map(Number);
  if (day > new Date(Date.UTC(year, month, 0)).getUTCDate()) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "Invalid observation date", `${path}.observed_at`);
  }
  if (identity.status === "verified") {
    expectEnum(identity.identifier_type, `${path}.identifier_type`, ["git-sha", "build-id"]);
    if (typeof identity.value !== "string" || (identity.identifier_type === "git-sha" ? !/^[0-9a-f]{40}$/.test(identity.value) || identity.value === "0".repeat(40) : !/^[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,255}$/.test(identity.value))) {
      throw new CaptureError("CAPTURE_SPEC_INVALID", "Expected an observed deployment identifier", `${path}.value`);
    }
    if (typeof identity.source !== "string" || !identity.source.trim()) {
      throw new CaptureError("CAPTURE_SPEC_INVALID", "Expected the observation source", `${path}.source`);
    }
  }
}

async function validateSpec(raw) {
  if (process.env.QA_HARNESS_READ_SCHEMA) throw new CaptureError("HISTORICAL_READ_ONLY", "Historical evidence cannot execute capture", "$");
  const spec = expectObject(raw, "$" );
  expectKeys(spec, "$", [
    "schema_version",
    "run_id",
    "phase",
    "case_id",
    "browser_profile_id",
    "repro_spec_id",
    "git_sha",
    "deployment_identity",
    "base_url",
    "allowed_origins",
    "browser",
    "persona",
    "assertion_timeout_ms",
    "steps",
  ]);
  if (spec.schema_version !== CAPTURE_SCHEMA_VERSION) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", `expected ${CAPTURE_SCHEMA_VERSION}`, "$.schema_version");
  }
  expectStableId(spec.run_id, "$.run_id");
  expectEnum(spec.phase, "$.phase", ["initial", "retest"]);
  expectStableId(spec.case_id, "$.case_id");
  expectStableId(spec.browser_profile_id, "$.browser_profile_id");
  expectStableId(spec.repro_spec_id, "$.repro_spec_id");
  validateDeploymentIdentity(spec.deployment_identity, spec.base_url);
  const identity = spec.deployment_identity;
  const gitSha = identity.status === "verified" && identity.identifier_type === "git-sha" ? identity.value : null;
  if (spec.git_sha !== gitSha) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "Git SHA must match the observed deployment identity", "$.git_sha");
  }
  const baseUrl = parseHttpUrl(spec.base_url, "$.base_url");
  if (!Array.isArray(spec.allowed_origins) || spec.allowed_origins.length === 0) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected a non-empty array", "$.allowed_origins");
  }
  const allowedOrigins = spec.allowed_origins.map((value, index) => {
    const parsed = parseHttpUrl(value, `$.allowed_origins[${index}]`);
    if (parsed.pathname !== "/" || parsed.search || parsed.hash) {
      throw new CaptureError(
        "CAPTURE_SPEC_INVALID",
        "allowed origins must not include a path, query, or fragment",
        `$.allowed_origins[${index}]`,
      );
    }
    return parsed.origin;
  });
  if (!allowedOrigins.includes(baseUrl.origin)) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "base_url origin must be allowed", "$.allowed_origins");
  }

  const browser = expectObject(spec.browser, "$.browser");
  expectKeys(browser, "$.browser", [
    "engine",
    "playwright_version",
    "browser_version",
    "viewport",
    "device_scale_factor",
    "locale",
    "timezone_id",
    "color_scheme",
    "expected_os",
  ]);
  expectEnum(browser.engine, "$.browser.engine", ["chromium"]);
  if (browser.playwright_version !== PLAYWRIGHT_VERSION) {
    throw new CaptureError("CAPTURE_VERSION_MISMATCH", `expected Playwright ${PLAYWRIGHT_VERSION}`, "$.browser.playwright_version");
  }
  if (browser.browser_version !== CHROMIUM_VERSION) {
    throw new CaptureError("CAPTURE_VERSION_MISMATCH", `expected Chromium ${CHROMIUM_VERSION}`, "$.browser.browser_version");
  }
  const viewport = expectObject(browser.viewport, "$.browser.viewport");
  expectKeys(viewport, "$.browser.viewport", ["width", "height"]);
  expectInteger(viewport.width, "$.browser.viewport.width", 1, 10000);
  expectInteger(viewport.height, "$.browser.viewport.height", 1, 10000);
  if (typeof browser.device_scale_factor !== "number" || browser.device_scale_factor <= 0 || browser.device_scale_factor > 4) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "expected a DPR greater than 0 and at most 4", "$.browser.device_scale_factor");
  }
  expectString(browser.locale, "$.browser.locale");
  expectString(browser.timezone_id, "$.browser.timezone_id");
  expectEnum(browser.color_scheme, "$.browser.color_scheme", ["light", "dark", "no-preference"]);
  const expectedOs = expectObject(browser.expected_os, "$.browser.expected_os");
  expectKeys(expectedOs, "$.browser.expected_os", ["platform", "arch"]);
  expectEnum(expectedOs.platform, "$.browser.expected_os.platform", ["darwin", "linux", "win32"]);
  expectString(expectedOs.arch, "$.browser.expected_os.arch");

  const persona = expectObject(spec.persona, "$.persona");
  expectKeys(persona, "$.persona", ["persona_id", "storage_state_path"]);
  expectStableId(persona.persona_id, "$.persona.persona_id");
  const storageStatePath = path.resolve(expectString(persona.storage_state_path, "$.persona.storage_state_path"));
  if (!path.isAbsolute(persona.storage_state_path)) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "storage_state_path must be absolute", "$.persona.storage_state_path");
  }
  let storageState;
  try {
    storageState = JSON.parse(await readFile(storageStatePath, "utf8"));
  } catch (error) {
    throw new CaptureError("CAPTURE_AUTH_STATE_INVALID", "could not read authenticated persona storage state", "$.persona.storage_state_path", String(error));
  }
  const storage = expectObject(storageState, "$.persona.storage_state_path:<content>");
  expectKeys(storage, "$.persona.storage_state_path:<content>", ["cookies", "origins"]);
  if (!Array.isArray(storage.cookies) || !Array.isArray(storage.origins)) {
    throw new CaptureError("CAPTURE_AUTH_STATE_INVALID", "storage state requires cookies and origins arrays", "$.persona.storage_state_path");
  }

  expectInteger(spec.assertion_timeout_ms, "$.assertion_timeout_ms", 100, 30000);
  if (!Array.isArray(spec.steps) || spec.steps.length < 2) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "steps require a goto action and at least one checkpoint", "$.steps");
  }
  const checkpointIds = new Set();
  const filenames = new Set();
  let priorNumber = -1;
  let checkpointCount = 0;
  spec.steps.forEach((rawStep, index) => {
    const stepPath = `$.steps[${index}]`;
    const step = expectObject(rawStep, stepPath);
    expectEnum(step.kind, `${stepPath}.kind`, ["action", "checkpoint"]);
    if (step.kind === "action") {
      validateAction(step, stepPath);
    } else {
      validateCheckpoint(step, stepPath);
      checkpointCount += 1;
      if (checkpointIds.has(step.checkpoint_id)) {
        throw new CaptureError("CAPTURE_SPEC_INVALID", "duplicate checkpoint_id", `${stepPath}.checkpoint_id`);
      }
      if (filenames.has(step.filename)) {
        throw new CaptureError("CAPTURE_SPEC_INVALID", "duplicate checkpoint filename", `${stepPath}.filename`);
      }
      const number = Number.parseInt(step.filename.slice(0, 2), 10);
      if (number <= priorNumber) {
        throw new CaptureError("CAPTURE_SPEC_INVALID", "checkpoint filename numbers must increase", `${stepPath}.filename`);
      }
      checkpointIds.add(step.checkpoint_id);
      filenames.add(step.filename);
      priorNumber = number;
    }
  });
  if (spec.steps[0].kind !== "action" || spec.steps[0].action !== "goto") {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "the first step must be a goto action", "$.steps[0]");
  }
  if (checkpointCount === 0) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "at least one checkpoint is required", "$.steps");
  }
  return { spec, baseUrl, allowedOrigins, storageStatePath };
}

function locatorFor(page, definition) {
  const exact = definition.exact ?? true;
  switch (definition.strategy) {
    case "css":
      return page.locator(definition.value);
    case "test-id":
      return page.getByTestId(definition.value);
    case "role":
      return page.getByRole(definition.role, { name: definition.value, exact });
    case "label":
      return page.getByLabel(definition.value, { exact });
    case "placeholder":
      return page.getByPlaceholder(definition.value, { exact });
    case "text":
      return page.getByText(definition.value, { exact });
    default:
      throw new CaptureError("CAPTURE_SPEC_INVALID", "unsupported locator strategy", "$.steps");
  }
}

async function assertLocator(expect, locator, assertion, timeout) {
  await expect(locator).toBeVisible({ timeout });
  if (assertion.type === "text-equals") {
    await expect(locator).toHaveText(assertion.value, { timeout });
  } else if (assertion.type === "text-contains") {
    await expect(locator).toContainText(assertion.value, { timeout });
  } else if (assertion.type === "attribute-equals") {
    await expect(locator).toHaveAttribute(assertion.name, assertion.value, { timeout });
  }
}

function assertAllowedPageUrl(page, allowedOrigins) {
  const parsed = parseHttpUrl(page.url(), "runtime:page.url");
  if (!allowedOrigins.includes(parsed.origin)) {
    throw new CaptureError(
      "CAPTURE_ORIGIN_BLOCKED",
      "navigation left the capture spec's allowed origins",
      "runtime:page.url",
      { observed_origin: parsed.origin },
    );
  }
}

async function executeAction(page, expect, step, context) {
  if (step.action === "goto") {
    const target = parseHttpUrl(step.url, "runtime:goto.url", context.baseUrl).href;
    if (!context.allowedOrigins.includes(new URL(target).origin)) {
      throw new CaptureError("CAPTURE_ORIGIN_BLOCKED", "goto target is outside allowed origins", "runtime:goto.url");
    }
    await page.goto(target, { waitUntil: "domcontentloaded" });
  } else {
    const locator = locatorFor(page, step.locator);
    if (step.action === "click") await locator.click();
    else if (step.action === "fill") {
      const value = "value_env" in step ? process.env[step.value_env] : step.value;
      if (value === undefined) {
        throw new CaptureError("CAPTURE_INPUT_MISSING", "required fill environment variable is not set", "runtime:fill.value_env");
      }
      await locator.fill(value);
    } else if (step.action === "press") await locator.press(step.key);
    else if (step.action === "select-option") await locator.selectOption(step.value);
    else if (step.action === "check") await locator.check();
    else if (step.action === "uncheck") await locator.uncheck();
    else if (step.action === "assert") await assertLocator(expect, locator, step.assertion, context.timeout);
  }
  assertAllowedPageUrl(page, context.allowedOrigins);
}

function stableValue(value) {
  if (Array.isArray(value)) return value.map(stableValue);
  if (value !== null && typeof value === "object") {
    return Object.fromEntries(Object.keys(value).sort().map((key) => [key, stableValue(value[key])]));
  }
  return value;
}

function digestBytes(buffer) {
  return `sha256:${createHash("sha256").update(buffer).digest("hex")}`;
}

function digestDocument(value) {
  return digestBytes(Buffer.from(JSON.stringify(stableValue(value)), "utf8"));
}

async function fileDigest(filePath) {
  return digestBytes(await readFile(filePath));
}

async function writeJsonAtomic(filePath, value) {
  const temporary = `${filePath}.tmp-${process.pid}`;
  await writeFile(temporary, `${JSON.stringify(value, null, 2)}\n`, { encoding: "utf8", flag: "wx" });
  await rename(temporary, filePath);
}

async function runtimeInfo(chromium) {
  const packageVersion = require("@playwright/test/package.json").version;
  if (packageVersion !== PLAYWRIGHT_VERSION) {
    throw new CaptureError(
      "CAPTURE_VERSION_MISMATCH",
      `installed @playwright/test ${packageVersion} does not match ${PLAYWRIGHT_VERSION}`,
    );
  }
  const browser = await chromium.launch({ headless: true });
  try {
    const browserVersion = browser.version();
    if (browserVersion !== CHROMIUM_VERSION) {
      throw new CaptureError(
        "CAPTURE_VERSION_MISMATCH",
        `installed Chromium ${browserVersion} does not match ${CHROMIUM_VERSION}`,
      );
    }
    return {
      adapter: "playwright",
      playwright_version: packageVersion,
      browser_engine: "chromium",
      browser_version: browserVersion,
      executable_path: chromium.executablePath(),
      os: {
        platform: process.platform,
        arch: process.arch,
        release: os.release(),
      },
    };
  } finally {
    await browser.close();
  }
}

async function doctor(chromium) {
  const info = await runtimeInfo(chromium);
  const executable = await stat(info.executable_path);
  if (!executable.isFile()) {
    throw new CaptureError("CAPTURE_BROWSER_MISSING", "Chromium executable is not a file");
  }
  return { ok: true, command: "doctor", ...info };
}

async function runCapture(chromium, expect, specPath, outputDir) {
  const specAbsolute = path.resolve(specPath);
  const outputAbsolute = path.resolve(outputDir);
  let raw;
  try {
    raw = JSON.parse(await readFile(specAbsolute, "utf8"));
  } catch (error) {
    throw new CaptureError("CAPTURE_SPEC_INVALID", "could not read capture spec JSON", specAbsolute, String(error));
  }
  const validated = await validateSpec(raw);
  const { spec } = validated;
  const info = await runtimeInfo(chromium);
  if (spec.browser.expected_os.platform !== info.os.platform || spec.browser.expected_os.arch !== info.os.arch) {
    throw new CaptureError(
      "CAPTURE_OS_MISMATCH",
      "runtime OS does not match the pinned capture spec",
      "$.browser.expected_os",
      { expected: spec.browser.expected_os, observed: info.os },
    );
  }
  await mkdir(outputAbsolute, { recursive: true });
  const indexPath = path.join(outputAbsolute, INDEX_NAMES[spec.phase]);
  try {
    await stat(indexPath);
    throw new CaptureError("CAPTURE_OUTPUT_EXISTS", "capture index already exists; use a new immutable output directory", indexPath);
  } catch (error) {
    if (error instanceof CaptureError) throw error;
    if (error.code !== "ENOENT") throw error;
  }

  const browser = await chromium.launch({ headless: true });
  const captures = [];
  let failure = null;
  try {
    const context = await browser.newContext({
      viewport: spec.browser.viewport,
      deviceScaleFactor: spec.browser.device_scale_factor,
      locale: spec.browser.locale,
      timezoneId: spec.browser.timezone_id,
      colorScheme: spec.browser.color_scheme,
      storageState: validated.storageStatePath,
      reducedMotion: "reduce",
    });
    const page = await context.newPage();
    for (let index = 0; index < spec.steps.length; index += 1) {
      const step = spec.steps[index];
      try {
        if (step.kind === "action") {
          await executeAction(page, expect, step, {
            baseUrl: validated.baseUrl,
            allowedOrigins: validated.allowedOrigins,
            timeout: spec.assertion_timeout_ms,
          });
          continue;
        }

        const locator = locatorFor(page, step.locator);
        await assertLocator(expect, locator, step.assertion, spec.assertion_timeout_ms);
        const masks = [];
        for (let maskIndex = 0; maskIndex < step.masks.length; maskIndex += 1) {
          const mask = locatorFor(page, step.masks[maskIndex]);
          if ((await mask.count()) === 0) {
            throw new CaptureError(
              "CAPTURE_REDACTION_FAILED",
              "a required mask locator matched no elements",
              `$.steps[${index}].masks[${maskIndex}]`,
            );
          }
          masks.push(mask);
        }
        const imagePath = path.join(outputAbsolute, step.filename);
        const sidecarPath = `${imagePath}.json`;
        for (const target of [imagePath, sidecarPath]) {
          try {
            await stat(target);
            throw new CaptureError("CAPTURE_OUTPUT_EXISTS", "checkpoint output already exists", target);
          } catch (error) {
            if (error instanceof CaptureError) throw error;
            if (error.code !== "ENOENT") throw error;
          }
        }
        await locator.screenshot({
          path: imagePath,
          animations: "disabled",
          caret: "hide",
          mask: masks,
          maskColor: step.mask_color ?? "#000000",
          style: DISABLE_ANIMATIONS_CSS,
        });
        const imageBytes = await readFile(imagePath);
        if (imageBytes.length < 8 || !imageBytes.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]))) {
          throw new CaptureError("CAPTURE_INTEGRITY_FAILED", "Playwright output is not a PNG", imagePath);
        }
        const imageDigest = digestBytes(imageBytes);
        const sidecar = {
          schema_version: CAPTURE_SCHEMA_VERSION,
          kind: "capture-metadata",
          run_id: spec.run_id,
          phase: spec.phase,
          case_id: spec.case_id,
          browser_profile_id: spec.browser_profile_id,
          repro_spec_id: spec.repro_spec_id,
          checkpoint_id: step.checkpoint_id,
          filename: step.filename,
          url: page.url(),
          adapter: "playwright",
          playwright_version: info.playwright_version,
          browser_engine: info.browser_engine,
          browser_version: info.browser_version,
          os: info.os,
          viewport: spec.browser.viewport,
          device_scale_factor: spec.browser.device_scale_factor,
          locale: spec.browser.locale,
          timezone_id: spec.browser.timezone_id,
          color_scheme: spec.browser.color_scheme,
          persona_id: spec.persona.persona_id,
          captured_at: new Date().toISOString(),
          git_sha: spec.git_sha,
          deployment_identity: spec.deployment_identity,
          locator: step.locator,
          assertion: step.assertion,
          animations_disabled: true,
          mask_count: masks.length,
          sha256: imageDigest,
          local_integrity_verified: true,
        };
        await writeJsonAtomic(sidecarPath, sidecar);
        captures.push({
          checkpoint_id: step.checkpoint_id,
          status: "succeeded",
          locator: step.locator,
          filename: step.filename,
          image_path: step.filename,
          sidecar_path: `${step.filename}.json`,
          sha256: imageDigest,
          sidecar_digest: await fileDigest(sidecarPath),
          url: page.url(),
          local_integrity_verified: true,
        });
      } catch (error) {
        const normalized = error instanceof CaptureError
          ? error
          : new CaptureError("CAPTURE_STEP_FAILED", "Playwright capture step failed", `$.steps[${index}]`, String(error));
        if (step.kind === "checkpoint") {
          captures.push({
            checkpoint_id: step.checkpoint_id,
            status: "failed",
            filename: step.filename,
            error: normalized.diagnostic().error,
          });
        }
        failure = { step_index: index, step_kind: step.kind, ...normalized.diagnostic().error };
        break;
      }
    }
    await context.close();
  } finally {
    await browser.close();
  }

  const index = {
    schema_version: CAPTURE_SCHEMA_VERSION,
    kind: "capture-index",
    run_id: spec.run_id,
    phase: spec.phase,
    case_id: spec.case_id,
    browser_profile_id: spec.browser_profile_id,
    repro_spec_id: spec.repro_spec_id,
    status: failure ? "blocked" : "completed",
    adapter: "playwright",
    playwright_version: info.playwright_version,
    browser_engine: info.browser_engine,
    browser_version: info.browser_version,
    os: info.os,
    viewport: spec.browser.viewport,
    device_scale_factor: spec.browser.device_scale_factor,
    locale: spec.browser.locale,
    timezone_id: spec.browser.timezone_id,
    color_scheme: spec.browser.color_scheme,
    persona_id: spec.persona.persona_id,
    git_sha: spec.git_sha,
          deployment_identity: spec.deployment_identity,
    captures,
    failure,
  };
  index.content_digest = digestDocument(index);
  await writeJsonAtomic(indexPath, index);
  if (failure) {
    throw new CaptureError("CAPTURE_RUN_BLOCKED", "capture run stopped at a failed step", indexPath, failure);
  }
  return {
    ok: true,
    command: "run",
    output: indexPath,
    captures: captures.length,
    content_digest: index.content_digest,
  };
}

function parseArguments(argv) {
  const [command, ...rest] = argv;
  if (command === "doctor" && rest.length === 1 && rest[0] === "--json") {
    return { command };
  }
  if (command === "run") {
    const values = {};
    for (let index = 0; index < rest.length; index += 2) {
      const option = rest[index];
      const value = rest[index + 1];
      if (!["--spec", "--output-dir"].includes(option) || value === undefined || option in values) {
        throw new CaptureError(
          "CAPTURE_USAGE_ERROR",
          "usage: playwright_capture.mjs run --spec <path> --output-dir <path>",
        );
      }
      values[option] = value;
    }
    if (!("--spec" in values) || !("--output-dir" in values) || Object.keys(values).length !== 2) {
      throw new CaptureError(
        "CAPTURE_USAGE_ERROR",
        "usage: playwright_capture.mjs run --spec <path> --output-dir <path>",
      );
    }
    return { command, spec: values["--spec"], outputDir: values["--output-dir"] };
  }
  throw new CaptureError(
    "CAPTURE_USAGE_ERROR",
    "usage: playwright_capture.mjs doctor --json | run --spec <path> --output-dir <path>",
  );
}

async function main() {
  try {
    const args = parseArguments(process.argv.slice(2));
    const { chromium, expect } = await import("@playwright/test");
    const result = args.command === "doctor"
      ? await doctor(chromium)
      : await runCapture(chromium, expect, args.spec, args.outputDir);
    process.stdout.write(`${JSON.stringify(result)}\n`);
  } catch (error) {
    const normalized = error instanceof CaptureError
      ? error
      : new CaptureError("CAPTURE_INTERNAL_ERROR", "unexpected capture adapter failure", null, String(error));
    process.stderr.write(`${JSON.stringify(normalized.diagnostic())}\n`);
    process.exitCode = normalized.code === "CAPTURE_USAGE_ERROR" ? 2 : 3;
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  await main();
}
