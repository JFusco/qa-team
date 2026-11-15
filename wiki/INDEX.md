# Context wiki

This wiki is the durable project record for decisions, executed plans, and substantive change history.

- [Workflow reuse and effort](./topics/workflow-reuse-and-effort.md) — reduce repeated authoring while preserving fresh QA.
- [Deployment identity](./topics/deployment-identity.md) — attribute QA to verified or unverified deployment observations and preserve historical reads.
- [Companion skills and evaluations](./topics/companion-skills-and-evaluations.md) — scoped browser expertise, one orchestration authority, and independent behavioral checks.
- [Final human handoff](./topics/final-human-handoff.md) — readable final report from accepted QA artifacts, with incomplete outcomes visible.
- [Browser scope and evidence boundaries](./journal/2026-09-23-browser-scope-and-evidence-boundaries.md) — popup fencing, explicit absence, and bounded cross-action anomalies.

- [Managed Mapper discovery](./topics/mapper-discovery.md) — native pre-plan observations and constrained drafts.
- [Mapper disposition reasons](./journal/2026-10-04-mapper-draft-reasons.md): align constrained authoring with native reasons validation.
- [Mapper assertion parameters](./journal/2026-10-05-mapper-assertion-parameters.md): bind authoring actions to native parameter shapes.
- [Observer deadline evidence](./journal/2026-10-05-observer-deadline-evidence.md): preserve confirmed observations and distinguish unavailable reads from absence.

- [Standalone Jira formatter pin](./topics/jira-formatter-pin.md) — independent skill discovery, vendored source and protected consumer harnesses.

- [Read-only Lead failure closure](./topics/readonly-lead-closure.md) — preserve sealed failures while releasing safe incomplete queues.

## Start here

- [Wiki mechanics](./MECHANICS.md) — authoring, plan capture, validation, and automation.
- [Plan ledger](./plans/INDEX.md) — executed-plan archives and historical audit results.
- [Maintainer workflow](./topics/maintainer-workflow.md) — commit guidance and Graphify code-map boundaries.
- `wiki/topics/` — durable decision and domain pages.
- `wiki/journal/` — chronological substantive-change entries.
- `wiki/connections.md` — generated relationship summary.

For a direct single-topic history or rationale question, use the links above and open only the page they route to. Only for a cross-page question, run `node scripts/wiki/navigate.cjs --intent why --query "<terms>"` (or `wiring` / `impact`) and read only its byte-counted itinerary. Never bulk-load `wiki/` or `scripts/wiki/graph/data/graph.json`. If navigation returns candidates or no route, retry with exact Source and Target node IDs; if ambiguity remains, ask one focused question or use one targeted `rg`.

The interactive Sigma.js viewer starts at http://127.0.0.1:4173/ after `node scripts/wiki/build-graph.cjs` then `node scripts/wiki/serve-graph.cjs`. Its Source and Target controls use the same weighted route policy. If that port is occupied, the server selects the next available port and prints its URL; set `GRAPH_PORT` to require a specific port.
