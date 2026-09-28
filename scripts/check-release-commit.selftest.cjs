#!/usr/bin/env node

"use strict";

const assert = require("node:assert/strict");
const { analyzeCommits } = require("@semantic-release/commit-analyzer");
const { validateReleaseCommit } = require("./check-release-commit.cjs");
const { classifyCommit, releaseRules } = require("./release-policy.cjs");
const releaseConfig = require("../.releaserc.cjs");

async function analyzedRelease(message) {
  return analyzeCommits(
    {
      preset: "conventionalcommits",
      releaseRules,
      parserOpts: {
        noteKeywords: ["BREAKING CHANGE", "BREAKING CHANGES", "BREAKING"],
      },
    },
    { commits: [{ message }], logger: { log() {} } },
  );
}

async function main() {
  assert.equal(classifyCommit("feat(qa): add routed agents"), "minor");
  assert.equal(classifyCommit("fix(qa): preserve cleanup evidence"), "patch");
  assert.equal(classifyCommit("revert: remove unsafe route"), "patch");
  assert.equal(classifyCommit("feat(qa)!: replace the run contract"), "major");
  assert.equal(classifyCommit("docs: explain routing"), false);

  assert.equal(await analyzedRelease("feat(qa): add routed agents"), "minor");
  assert.equal(await analyzedRelease("fix(qa): preserve cleanup evidence"), "patch");
  assert.equal(await analyzedRelease("revert: remove unsafe route"), "patch");
  assert.equal(await analyzedRelease("feat(qa)!: replace the run contract"), "major");
  assert.equal(await analyzedRelease("docs: explain routing"), null);
  assert.equal(await analyzedRelease("perf: improve packet projection"), null);
  assert.equal(await analyzedRelease("custom: remain non-releasing"), null);
  assert.equal(
    await analyzedRelease('Revert "feat(qa): add routed agents"\n\nThis reverts commit abcdef.'),
    "patch",
  );

  assert.deepEqual(
    validateReleaseCommit({ subject: "feat(qa): add routing", body: "" }),
    [],
  );
  assert.deepEqual(
    validateReleaseCommit({ subject: "feat(qa)!: replace routing", body: "" }),
    [],
  );
  assert.deepEqual(
    validateReleaseCommit({
      subject: "feat(ticketing)!: deliver GitHub and Jira screenshots",
      body: "BREAKING CHANGE: replace the ticket action contract",
    }),
    [],
  );
  for (const footer of [
    "BREAKING CHANGE: stale aggregate",
    "BREAKING CHANGES: stale aggregate",
    "BREAKING: stale aggregate",
  ]) {
    assert.match(
      validateReleaseCommit({
        subject: "feat(qa): aggregate a breaking footer",
        body: footer,
      })[0],
      /must declare breaking changes/,
    );
  }

  assert.deepEqual(
    releaseConfig.plugins[0][1].releaseRules,
    releaseRules,
    "semantic-release must consume the tested release rules",
  );
  const npmPlugin = releaseConfig.plugins.find(
    (plugin) => Array.isArray(plugin) && plugin[0] === "@semantic-release/npm",
  );
  assert.equal(npmPlugin[1].npmPublish, false);
  assert.ok(
    releaseConfig.plugins.includes("./scripts/semantic-release-notes.cjs"),
    "semantic-release must use deterministic local release notes",
  );
  assert.equal(releaseConfig.branches[0], "main");

  process.stdout.write("PASS release policy and preflight self-tests.\n");
}

main().catch((error) => {
  process.stderr.write(`FAIL ${error instanceof Error ? error.stack : String(error)}\n`);
  process.exit(1);
});
