#!/usr/bin/env node
"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { spawnSync } = require("node:child_process");

const HOOKS_PATH = ".githooks";

function runGit(args, cwd) {
  return spawnSync("git", args, {
    cwd,
    encoding: "utf8",
  });
}

function warn(message) {
  process.stderr.write(`warning: ${message}\n`);
}

function fail(message) {
  process.stderr.write(`error: ${message}\n`);
  return 1;
}

function main(cwd = process.cwd()) {
  const rootResult = runGit(["rev-parse", "--show-toplevel"], cwd);
  if (rootResult.error || rootResult.status !== 0) {
    warn("not a Git working tree; skipping tracked hook activation");
    return 0;
  }

  const repoRoot = rootResult.stdout.trim();
  // Read the effective value before writing locally so a contributor's system or
  // global hook manager is never shadowed by this repository's bootstrap.
  const currentResult = runGit(["-C", repoRoot, "config", "--get", "core.hooksPath"], cwd);
  if (currentResult.error) {
    return fail(`cannot read core.hooksPath: ${currentResult.error.message}`);
  }
  if (currentResult.status === 0) {
    const current = currentResult.stdout.trim();
    if (current !== HOOKS_PATH) {
      warn(`core.hooksPath is already "${current}"; preserving the custom value`);
      return 0;
    }
  } else if (currentResult.status !== 1) {
    return fail(`cannot read core.hooksPath: ${currentResult.stderr.trim() || `git exited ${currentResult.status}`}`);
  }

  const hooksDirectory = path.join(repoRoot, HOOKS_PATH);
  let hooksStat;
  try {
    hooksStat = fs.lstatSync(hooksDirectory);
  } catch (error) {
    if (error.code === "ENOENT") {
      return fail(`${HOOKS_PATH} is missing from ${repoRoot}; refusing to configure a broken hooks path`);
    }
    return fail(`cannot inspect ${hooksDirectory}: ${error.message}`);
  }
  if (!hooksStat.isDirectory()) {
    return fail(`${hooksDirectory} is not a directory; refusing to configure a broken hooks path`);
  }

  if (currentResult.status === 0) {
    process.stdout.write(`git hooks: core.hooksPath is already ${HOOKS_PATH}\n`);
    return 0;
  }

  const setResult = runGit(["-C", repoRoot, "config", "--local", "core.hooksPath", HOOKS_PATH], cwd);
  if (setResult.error || setResult.status !== 0) {
    const detail = setResult.error?.message || setResult.stderr.trim() || `git exited ${setResult.status}`;
    return fail(`cannot set core.hooksPath: ${detail}`);
  }

  process.stdout.write(`git hooks: configured core.hooksPath=${HOOKS_PATH}\n`);
  return 0;
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = { HOOKS_PATH, main };
