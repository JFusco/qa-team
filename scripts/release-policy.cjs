"use strict";

const releaseRules = [
  // Keep this catch-all first: later releasing matches outrank `false` in the analyzer.
  { type: "*", release: false },
  { breaking: true, release: "major" },
  { type: "feat", release: "minor" },
  { type: "fix", release: "patch" },
  { type: "revert", release: "patch" },
  { revert: true, release: "patch" },
];

function classifyCommit(subject) {
  const header = String(subject || "").match(
    /^([a-z]+)(?:\([^)]+\))?(!)?:\s+.+$/,
  );
  if (!header) return false;
  if (header[2]) return "major";
  if (header[1] === "feat") return "minor";
  if (header[1] === "fix" || header[1] === "revert") return "patch";
  return false;
}

module.exports = { classifyCommit, releaseRules };
