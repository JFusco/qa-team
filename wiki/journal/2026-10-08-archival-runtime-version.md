---
topics: [deployment-identity]
plans: [2026-10-08-preserve-qa-team-archival-runtime-identity-8ffa00ca4d.md]
issue: 'https://github.com/jfusco/qa-team/issues/147'
issues: ['https://github.com/jfusco/qa-team/issues/147']
---

# Preserve the archival runtime version

During Operations adoption of released QA Team v7.0.0, a genuine sealed 6.0.1 report failed read-only reconstruction with an installed skill-version mismatch. The URL-and-brief native request loop passed separately; that did not establish historical compatibility. [Issue #147](https://github.com/JFusco/qa-team/issues/147) records the regression.

The explicit v16 reader now binds the original 6.0.1 runtime version alongside its schema and capture dialect. Normal execution retains the installed package version. No artifact field chooses a runtime, unsupported bindings remain denied, and the existing archival write/execution fence remains intact.

The regression fixture contains only exact hash-verified 6.0.1 source and synthetic test builders from commit `a1a1174a17dce7d33aec1c710c610b58ab090538`. Tests produce new controlled local artifacts outside the repository and read their native finalization and learning authority with the newer source. They compare original seals and all workspace file hashes, reject a separately authored mismatched-version fixture, and verify current-mode, execution and write denials. No connected host or live QA acceptance is claimed.

All three focused regressions passed, including the deliberately mismatched runtime version. Ruff, mypy and release-policy preflight/self-tests passed. The first full gate stopped before tests because this independent clone lacked its local pinned Chromium installation. After installing the prerequisite, capture and companion capability checks passed, and all 905 tests passed. The final skill check rejected the clone's noncanonical directory name. Moving the isolated clone under a directory named `qa-team` corrected that validation failure. The complete rerun passed all 905 tests, capture and companion runtime checks, skill validation and wiki integrity. Failed logs remain preserved, and the earlier gate is not relabeled as passed.

Consumer adoption remains pending. Delivery stops at a verified open PR until explicit user authorization permits merging; versioning and release publication remain automatic.
