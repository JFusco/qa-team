---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-cost-aware-qa-routing-cms-authoring-and-delivery-gates-fdb4727f6f.md
issue: "https://github.com/JFusco/qa-team/issues/14"
issues: ["https://github.com/JFusco/qa-team/issues/14"]
---
# Cost-aware routing, CMS authoring, and delivery gates

## What changed

The run contract advanced to `browser-qa/v6`. Coverage now maps explicitly to physical `agent_assignments`, and each assignment records its exact model, reasoning effort, logical roles, case IDs, and any model-capability escalation provenance. Routing emits minimal `agent-packets` containing only the assigned cases, relevant workflow subgraphs, referenced profiles and personas, applicable capture specifications, safety context, and role guidance. Packets use `fork_turns: "none"` and report invocation counts plus serialized context bytes as deterministic cost proxies; the system does not claim exact token use when the runtime does not expose it.

Routine Mapper, functional, regression, UX/accessibility, CMS-authoring, and independent-retest work uses `gpt-5.4-mini` with low reasoning. `gpt-5.6-terra` with medium reasoning is reserved for Fixer work and recorded Mini capability blocks. Exact model metadata is repeated in handoffs and preserved through merge. Compatible roles may coalesce only when their full execution context matches, and declared independent cases remain on different physical agents. Completion now evaluates only planned work, so intentionally unused roles are reported as skipped instead of creating artificial gaps.

CMS authoring became an on-demand specialist rather than an always-present role. Human authoring-form, author-constraint, and rendered-propagation checks can bind an allowlisted CMS origin, author persona, content references, publish boundary, and restoration requirement. Draft-only work may discard current-run drafts without publication. Publication-dependent coverage requires explicit consequential authorization, a non-production target, original-value and rendered-page evidence, restoration and republication, and completed cleanup; otherwise it remains blocked. Deterministic component and schema criteria stay with product-repository tests.

The Python harness was split after concern about the roughly 8,000-line single file. `scripts/qa_harness.py` is now an eleven-line public wrapper that supports both direct and package execution, while `scripts/qa_harness_lib/` contains domain modules for the CLI, plan and handoff validation, routing, capture, ledger, ticketing, remediation, and finalization. The public command surface stays stable while module ownership and focused tests become tractable.

The remediation retry path is now attempt-keyed end to end. Commit results bind an immutable Fixer handoff and correct parent SHA; the first fixed attempt creates a draft PR and a later fixed attempt updates the same verified PR identity. Each independent retest binds one immutable PR entry/result, the verified head SHA, the exact preview or trusted loopback origin, and re-read PNG/sidecar bytes. Only a failed prior fix or failed same-attempt retest can authorize the single retry, and a passing retest closes the sequence.

Repository delivery moved to Husky with the exact ai-commit prepare/message hooks, preserved advisory wiki and legacy-hook behavior, and blocking push verification. ai-pr drives the ahead-of-base draft-PR workflow, and commitlint verifies PR titles and commit ranges. The private package now has semantic-release gates that map `feat` to minor, `fix` and `revert` to patch, and `!` to major while suppressing releases for other types and rejecting aggregated breaking-change footers.

Semantic-release is intentionally non-NPM: `npmPublish: false`, no NPM token, and no OIDC. A qualifying main push performs a frozen install, release preflight, full repository verification, changelog and version preparation, a release commit and `v` tag, and a GitHub Release with contents permission only. Because the repository has no existing release tag, the first future eligible merge will bootstrap `v1.0.0`; this delivery does not merge or release.

## Why

The prior role-packet shape duplicated context across logical roles and encouraged fixed specialist fan-out even when the requested coverage did not need it. Physical-agent assignments and minimal packets make cost proportional to the planned work without weakening role ownership, model fidelity, independence, evidence, or safety gates. The CMS role adds the missing human authoring surface while keeping publication and restoration consequences explicit. Modularizing the harness keeps those stricter contracts maintainable, and the commit/PR/release gates make repository delivery reproducible without turning a private skill into an NPM package.

## Evidence

- [GitHub issue #14](https://github.com/JFusco/qa-team/issues/14) and branch `codex/issue-14-qa-routing-cms-gates` identify the accepted scope and implementation line.
- `scripts/qa_harness.py` is the eleven-line direct/package-compatible public wrapper; `scripts/qa_harness_lib/` is the domain package covered by architecture and harness tests.
- Setup, hook, delivery-gate, release-policy, and real semantic-release analyzer checks cover installation parity, exact imported workflows, private release behavior, and the required version mapping.
- [Executed plan](../plans/2026-09-04-cost-aware-qa-routing-cms-authoring-and-delivery-gates-fdb4727f6f.md) records the complete delivered plan and evidence.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable v6, CMS, modularization, and repository-delivery decisions.
