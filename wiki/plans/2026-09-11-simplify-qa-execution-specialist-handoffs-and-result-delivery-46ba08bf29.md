---
status: "implemented"
executed: true
evidence: ["docs/qa-execution-simplification.md; docs/device-targets-live-test.md; pnpm verify:ci 639-test pass before final Lead provenance fix; 36 focused provenance checks and completed live acceptance after the fix"]
source_tool: "repository"
source: "/private/tmp/qa-execution-approved-plan.md"
topics: ["qa-execution-simplification"]
digest: "46ba08bf29d9424149f7de871594ac0ac6c1d37ddd0c9826e03eb2548ac34629"
---

# Simplify QA execution, specialist handoffs, and result delivery

## Scope

Tracking issue: https://github.com/JFusco/qa-team/issues/41 with enhancement and documentation labels. Create codex/qa-execution-simplification from current origin/main in an isolated worktree while preserving the existing checkout. Use the JFusco keyring account for issue operations without changing global authentication.

Improve execution efficiency and trustworthy results by moving coordination into code. Preserve on-demand expertise, scoped automatic handoffs, CMS publishing/restoration, peer and cross-run learning, source fixes, draft PRs and independent retests. Keep optional ticket delivery; remove ticket screenshot attachments and ticket prerequisites for remediation. Measure completed coverage and useful results, not file count.

## Execution and learning

- Serialize shared read-modify-write transactions; retain immutable evidence, revisions and safe retries.
- Reuse one validated scheduling snapshot, compiled packets and execution queues.
- Connect the reducer to a concrete browser host with real execution proof, fresh ownership/origin/permission/lease/revision checks and honest Lead fallback.
- Compile only eligible specialist assignments from accepted coverage, roles, variants and independence constraints.
- Validate structured referrals containing source/result, requested capability, scoped cases, reason and evidence. Automatically queue within limits, deduplicate delivery, reject cycles and retain lineage.
- Prioritize ready work by risk; retain explicit prerequisites and resource conflicts. Deliver advisory peer insights at safe checkpoints.
- Separate product regressions from invalid remembered procedures. Preserve provenance, namespace, freshness and promotion boundaries.
- Remove unused SQLite indexing and redundant current-record storage while preserving historical evidence and learning settings.
- Distinguish recalled, delivered, exercised and confirmed knowledge from demonstrated effort or coverage benefit.

## Results and optional tickets

Accept completion only after structured case outcomes, findings, evidence, blockers, cleanup and referrals validate. Generate stable finding IDs, deterministic ordering/deduplication and one disposition per accepted finding.

Every final handoff includes Coverage; Issues found; Tickets ready to cut; Findings not ready; and Ticket delivery. Readiness is ready, needs-info or not-applicable with reasons. Ready requires confirmation, complete draft, exact destination and validated metadata. Readiness is separate from authorization and created/reused/failed delivery. State No tickets ready to cut when none qualify.

Invoke GitHub/Azure creator skills only for requested ticket preparation or creation. Ordinary QA asks no routine tracker questions. Remove screenshot upload, attachment, retry and verification from tickets while retaining QA/report/retest screenshots. Authorized finding-to-FIX-to-isolated-repair-to-validated-commit-to-draft-PR-to-independent-retest requires no ticket.

## Open questions

The Lead identifies semantic material unknowns from user requirements and safe evidence; executable gates do not invent product expectations or permission. Typed questions identify affected scopes, roles and cases. Material unknowns can require questions even for simple checks. Preserve answer lineage, bounded batches and progress on unaffected work.

## Acceptance and delivery

Verify concurrent writer preservation, deterministic coverage compilation, bounded/referral retry recovery, one disposition per finding, incomplete versus ready versus created ticket states, ticket creation without attachments, procedure retention after product regression, resource ownership/CMS restoration/independent retesting, ticket-free remediation and one real host completing dispatch through final handoff.

Retain unittest with separate unit/integration/browser layers and development-only lint/gradual types. Replace incidental layout/prose assertions with behavior. Run skill decision evaluations and benchmark repeated coordination/preparation without claiming unverified throughput. Record measured limits, executed plan and durable wiki decisions; refresh Graphify and repository checks. Align the six existing Glean operator artifacts at https://app.glean.com/projects/16. Implementation details, evidence and candid runtime/benchmark limits are in docs/qa-execution-simplification.md.

## Additional user-directed acceptance

Run a real disposable breakpoint test on http://localhost:3109/settings/device-targets after implementation: create, edit, and remove one test target, verify preservation of existing targets, and validate the QA result handoff. Address implementation defects exposed by that run. After verification, refresh the existing Glean project 16 guides in place and preserve the artifact sequence from 01 through 06. Do not treat test-only authorization as ticket or application-remediation authorization.
