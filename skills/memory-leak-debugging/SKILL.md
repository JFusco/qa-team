---
name: memory-leak-debugging
description: Use when browser memory testing is requested or repeatable session degradation needs controlled heap comparisons and retaining-path evidence.
---

# Browser memory investigation for QA Team

Read [the pinned upstream memory workflow](upstream/SKILL.md). Use the existing
harness-owned browser and a dedicated memory case. Confirm memory tooling is
available before beginning; report missing capability rather than altering host
configuration. Standalone Node.js memory debugging is outside this integration.

Compare a baseline, repeated assigned interactions, and the returned-to-rest state.
Use a stable control and the same iteration count. Distinguish bounded cache growth
from persistent retention; size growth alone does not establish a leak. Follow
suspicious objects to a retaining path before proposing a cause.

Use the MCP summaries and comparisons instead of loading raw heap files into model
context. Heaps may contain private page data: keep them local with restricted
permissions and return reviewed, sanitized summaries. Release loaded snapshots and
stop profiling during cleanup, including interrupted cases.

The skill authorizes no code changes, object mutation, or extra browser actions
beyond the assignment. Route remediation through QA Team's normal process.
