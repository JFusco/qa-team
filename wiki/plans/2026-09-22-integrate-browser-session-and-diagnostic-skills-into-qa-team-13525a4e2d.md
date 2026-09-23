---
status: "partial"
executed: true
evidence: ["JFusco/qa-team#88; codex/qa-agentic-skills; companion-skills.json; scripts/agent_browser_host.mjs; scripts/run_skill_evals.py; release live-agent certification remains incomplete"]
source_tool: "codex"
source: "codex:/Users/joe.fusco/.codex/sessions/2026/09/22/rollout-2026-09-22T21-32-05-01a0cbe4-2fb4-7fd0-8ee4-99442b24d513.jsonl, codex:/Users/joe.fusco/.codex/sessions/2026/09/22/rollout-2026-09-22T23-16-01-01a0cc43-5936-7d11-9d6f-a2caeb30f1f8.jsonl, codex:/Users/joe.fusco/.codex/sessions/2026/09/22/rollout-2026-09-22T23-19-11-01a0cc46-3ec0-7781-8651-fd534bb3ae05.jsonl, codex:/Users/joe.fusco/.codex/sessions/2026/09/22/rollout-2026-09-22T23-19-25-01a0cc46-748f-7501-9c55-3307c2bdb6e3.jsonl"
topics: ["companion-skills-and-evaluations"]
digest: "13525a4e2d4e6f69fb8dce722a050c6b8bc4c3e41a6727a96c400c02bb51abe8"
---

# Integrate browser, session, and diagnostic skills into QA Team

## Summary

Deliver one integrated release containing all companion skills and required runtimes. Keep Playwright as the default executor, add agent-browser as a supported alternative, and attach Chrome DevTools diagnostics to the harness-owned browser.

**Updated session decision:** authentication persists within a QA run, including interruption recovery, and is removed during cleanup. Cross-run authentication reuse is excluded.

QA Team remains responsible for assignments, permissions, browser ownership, evidence, and reporting. Companion skills supply focused expertise and load only when relevant.

## Skill responsibilities and value

| Skill | When to use it | Expected value |
|---|---|---|
| `vercel:agent-browser` | Assignments explicitly selecting the alternate browser backend | Browser exploration, named sessions, snapshots, and repeatable interactions |
| `vercel:verification` | Critical workflows spanning UI, API, and persistence | Detect false success states and identify the boundary where a workflow fails |
| `vercel:investigation-mode` | Reproducible failures, hangs, and inconclusive behavior | Correlate browser evidence with available server logs; separate product defects from environment failures |
| `chrome-devtools` | Network, console, rendering, or performance investigation | Produce actionable technical evidence tied to the failing interaction |
| `memory-leak-debugging` | Requested memory testing or repeatable degradation | Compare heap snapshots and identify retained objects |
| New `qa-session-recovery` companion | Lost handles, expired logins, interrupted execution, or cleanup | Recover the correct session without replaying uncertain mutations |

Use the official [Chrome DevTools skill](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/skills/chrome-devtools/SKILL.md) and [memory-debugging skill](https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/skills/memory-leak-debugging/SKILL.md). Memory tooling requires the server’s memory-debugging capability.

## Implementation

### Packaging and setup

- Extend `setup.sh` to install the complete companion set for the existing Codex and Claude targets.
- Add a dependency manifest recording skill sources, immutable revisions, runtime versions, checksums, and required capabilities. Resolve and test exact versions during implementation; commit their pins.
- Install agent-browser and Chrome DevTools MCP alongside the existing pinned Playwright runtime. Preserve upstream attribution and licenses.
- Keep upstream skill content separate from QA-specific integration instructions. Resolve skills through the manifest, without relying on this machine’s plugin-cache paths.
- Add `qa_harness.py toolchain-doctor` with human-readable and JSON output. Verify installed skills, runtime versions, browser attachment, and diagnostic capabilities using a disposable fixture.
- Required dependencies must pass setup checks before installation reports success. Preserve unrelated installations and configuration; retain idempotent setup and rollback of newly created installation links.

### Routing and execution

- Add companion-skill references and their selection reasons to assignment packets. Load only the selected instructions and supporting references.
- Introduce a browser backend selector with `playwright` as the default and `agent-browser` as the explicit alternative.
- Refactor the existing executor behind a common interface for attachment, preflight, typed actions, observations, and detachment. Implement agent-browser against the same contracts.
- Require both backends to honor exact browser identity, target identity, ownership, leases, allowed origins, assertions, and evidence receipts.
- Keep screenshot acceptance on the existing pinned Playwright capture path, attached to the observing browser.
- Do not switch backends during an unresolved action. Reconcile its outcome before any recovery or reassignment.
- Preserve current Lead-owned execution. Installing these tools does not establish specialist-owned parallel execution.
- Verification and investigation use available read-only backend evidence. Missing logs or database access produces an explicit coverage limitation. Code changes continue through the existing authorized remediation workflow.

### Session recovery

- Implement `qa-session-recovery` as a thin companion over harness state, rather than a second session manager.
- Give each browser allocation a run-scoped identity. Isolate authentication by environment, tenant, and persona; tabs in one shared browser are not sufficient authentication isolation. [Agent-browser session behavior](https://agent-browser.dev/sessions)
- Encrypt persisted recovery state with a run-scoped key stored separately from evidence. Persist only what is needed to recover the active run.
- Reattach by exact identity and verify liveness, allowed origin, and persona before continuing. A missing tab becomes an explicit recovery condition.
- Renew expired authentication through the normal login workflow. Tests of login and logout always exercise that workflow instead of restoring authenticated state.
- Delete run-owned authentication state and keys during final cleanup; retain only sanitized cleanup receipts.

### DevTools diagnostics and evidence

- Run Chrome DevTools MCP through a harness-controlled client attached to the selected browser endpoint.
- Resolve its page identifier to the exact owned target before diagnostic operations. Reject ambiguous attachment rather than inspecting another tab.
- Add typed diagnostic actions for console/network inspection, performance traces, and heap capture/comparison. Bind results to the run, assignment, case, and browser identity.
- Serialize diagnostic operations with browser actions. Performance and heap measurements run as dedicated cases because profiling can affect timing.
- Collect baseline console/network observations before relevant actions. Invoke deeper investigation only for selected failures or requested coverage.
- Keep raw traces and heaps local with restricted access; expose reviewed, sanitized summaries through evidence references.
- Feed findings into the existing handoff and ticket pipeline. Skill invocation or tool success alone never establishes a passing case.

## Validation and acceptance

- **Setup:** clean installation on both supported hosts, repeat installation, conflicting existing installations, failed downloads, version mismatch, rollback, and missing capabilities.
- **Browser parity:** execute identical fixture cases through both backends; verify assertions, evidence linkage, origin enforcement, exact targeting, and cleanup.
- **Recovery:** restart a worker, lose a tab, expire a lease or login, switch personas, and interrupt a submission. Confirm no wrong-tab actions, authentication leakage, or duplicate submissions.
- **Diagnostics:** demonstrate a failing request, console exception, slow interaction, seeded memory leak, and stable-memory control. Verify same-target attribution and sanitized evidence.
- **Skill routing:** normal smoke tests avoid unnecessary deep diagnostics; relevant failures select the correct companion; provider-specific instructions apply only to matching applications.
- Extend existing telemetry to measure login effort, recovery time, diagnostic time, and tool calls. Compare matched fixture runs against the current Playwright baseline; report measured differences without assuming improvement.
- Run the repository’s full validation, skill checks, setup tests, and browser suite. Update Graphify and archive the executed plan with the required wiki checks.

## Release defaults

Ship the full integration together after acceptance passes. All dependencies are required; expensive diagnostics remain demand-driven. Drain active runs before upgrading changed execution contracts, and retain the prior release for rollback. Support the existing Chromium/CDP execution environment; additional browser engines and standalone Node.js memory-debugging integrations are outside this release.
