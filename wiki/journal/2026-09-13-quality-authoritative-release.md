---
title: Quality-authoritative release
date: 2026-09-13
topics: [qa-team-architecture]
issue: "https://github.com/jfusco/qa-team/issues/60"
issues: ["https://github.com/jfusco/qa-team/issues/60", "https://github.com/jfusco/qa-team/issues/61"]
---

# Quality-authoritative release

Every push to `main` started Quality and Release together, and both jobs installed Chromium and ran the complete repository gate. The setup work took under one minute, while each duplicate `verify:ci` execution took roughly 14–15 minutes. Release therefore doubled CI use and waited on evidence that Quality was already producing for the same commit.

Release now starts from a completed Quality workflow. Its job admits only successful, push-triggered, `main` runs, checks out `workflow_run.head_sha`, and verifies that the checkout matches that SHA. It retains the frozen dependency install, release-policy checks, live CMS certification, and semantic-release publication. Quality remains the full gate for pull requests and `main`.

Quality also uses the repository's existing suite boundaries to run static validation, unit tests, three deterministic integration shards, and browser tests in parallel. A stable modulo partition covers each integration test exactly once. Chromium installation is isolated to the browser lane. A final fan-in job retains the established `Quality / quality (3.13)` check name and fails unless every lane passes.

The local integration suite took about seven minutes before sharding. The first three-shard validation completed all 141 tests with shard times of 257, 76, and under 96 seconds, reducing the critical integration path to 4 minutes 17 seconds before CI setup overhead. Hosted timing remains part of live acceptance.

The workflow contract test rejects reintroduction of `verify:ci` or Chromium installation in Release and checks the conclusion, event, branch, and exact-SHA guards. The first post-merge workflow chain remains the live acceptance check for GitHub's `workflow_run` handoff and publication.

Tracked by [JFusco/qa-team#60](https://github.com/JFusco/qa-team/issues/60) and [JFusco/qa-team#61](https://github.com/JFusco/qa-team/issues/61).
