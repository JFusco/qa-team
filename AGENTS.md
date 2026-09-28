## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

## Graphify repository workflow

The `## graphify` section above is the upstream block managed by `graphify codex install`; keep it verbatim so a Graphify upgrade can replace it cleanly. These repository-specific rules extend it:

- Use Graphify before broad source discovery for architecture, dependency, impact, or cross-file questions. After Graphify identifies the relevant subgraph, inspect the cited source files for exact implementation details and edits.
- Treat confidence tags as evidence boundaries: `EXTRACTED` edges come from deterministic parsing; verify `INFERRED` and `AMBIGUOUS` relationships in cited source before relying on them for a change.
- If a query is truncated or too broad, narrow it with a more specific question, `graphify path`, `graphify explain`, `--context <relation>`, or `--dfs` before raising `--budget` or reading the full report.
- If explicit delegation is requested for code exploration, include this query-first rule in the delegated task. Do not assume another agent inherited the repository's Graphify context.
- Follow the [Graphify team setup guide](https://github.com/Graphify-Labs/graphify#team-setup): commit the shareable graph, report, manifest, analysis, and label outputs under `graphify-out/`; keep cost, cache, machine-root/interpreter markers, query memory/reflections, stamps, and dated backups local. Run `graphify hook install` after clone or upgrade and set `GRAPHIFY_SKIP_HOOK=1` to skip hook-triggered rebuilds.
- After clone or Graphify upgrade, re-run all three project installers so owned files stay current: `graphify install --project` (root `CLAUDE.md` + `.claude/`), `graphify codex install --project` (`AGENTS.md`), and `graphify cursor install --project` (`.cursor/rules/graphify.mdc`).
- `.graphifyignore` excludes all Markdown, the root `/wiki/` history tree, generated wiki-graph data, agent/install mechanics, QA run artifacts, and the vendored Sigma viewer runtime so native updates preserve the code-only corpus and stay focused on maintained source and tooling. Maintained `scripts/wiki/` code stays in the map. The wiki graph under `scripts/wiki/graph/data/` remains authoritative for governed history.
- When non-code sources such as documentation, PDFs, or images are intentionally part of the semantic graph, use the installed Graphify skill's `--update` flow; the Git sync path is AST-only and does not perform model-backed semantic extraction.

## Git delivery flow

For repository changes that include delivery, complete this sequence:

1. Confirm the worktree is safe to switch, then switch to `main` and run
   `git pull --ff-only` so the branch point is the current remote main.
2. Create one actionable GitHub issue with the repository's canonical labels
   using the `github-issue-creator` workflow, and read the saved issue back
   before creating downstream artifacts.
3. Create `codex/<issue-number>-<short-slug>` from that updated `main`.
4. Implement only the issue scope, record substantive work in the wiki in the
   same delivery, and run `pnpm run verify:ci`.
5. Commit with a valid conventional message, then push the issue branch with
   ordinary Git commands.
6. Open a pull request with a conventional title and the canonical
   `.github/pull_request_template.md` body. Keep its level-two headings exactly
   once and in order; replace every placeholder with meaningful content,
   include `Closes #<issue-number>`, record verification and risk/rollback,
   and complete every required checkbox. Run `pnpm run lint:pr` before opening
   the PR and read the saved PR back afterward.
7. Stop after the pull request is open and verified. Never merge it, enable
   auto-merge, delete the delivery branch, or close the issue as part of this
   flow. Leave review and merging to the user.


## Release cycle

This repository creates private GitHub releases and does not publish to npm. A
release begins only after the user merges a qualifying PR to `main`; the agent
delivery flow above never merges, tags, versions, or publishes.

- `scripts/semantic-release-notes.cjs` generates release notes from conventional
  commits with `Summary`, `Breaking changes`, `Features`, `Fixes`, and
  `Other changes` exactly once and in that order. Never hand-author, AI-generate,
  or conditionally omit this structure.
- Conventional commits determine the semantic version. Do not edit the package
  version, changelog, release tag, or GitHub Release manually.
- Before opening the PR, run `pnpm run release:preflight`,
  `pnpm run release:preflight:selftest`, and `pnpm run verify:ci`.
- After a user-authorized merge, the `Release` workflow runs only from a
  successful `Quality` result for the tested main revision, skips wiki-only
  revisions, and uses the repository's standard GitHub token. Do not add
  release-note AI secrets or variables.
- When asked to monitor a release, verify the immutable workflow revision,
  release commit, tag, changelog, and GitHub Release. Inspect partial side
  effects before any retry.

<!-- wiki-skill:start -->
## Context wiki

Use `wiki/` as this repository's durable record of executed plans, decisions, and substantive change history. Never bulk-load `wiki/`.

- For an exact current-code, file, symbol, or command question, inspect the named source or use targeted source `rg`; do not load history.
- For a direct single-topic history or rationale question, start at `wiki/INDEX.md` when it exists and open only the page it routes to.
- Only for a cross-page why, wiring, ownership, or impact question, run `node scripts/wiki/navigate.cjs --intent why --query "<terms>"` before opening wiki pages. Use `wiring` for ownership/dependencies and `impact` for change scope.
- Query with exact slugs, identifiers, symbols, or repository-qualified GitHub references. Never use a bare issue or PR number such as `#123`.
- When both endpoints are known, use exact `--from` and `--to` node IDs.
- Trust the router's deterministic weighted shortest route, which accounts for relationship cost, hubs, and page bytes. Open only its itinerary; never add candidates, neighbors, or adjacent pages.
- Read itinerary pages sequentially, never speculatively in parallel, and stop as soon as the answer is grounded.
- If resolution is ambiguous, rerun with one returned exact ID; never open every candidate.
- Never use `grep`, `find`, or recursive `rg` as initial wiki discovery. After a router miss, run at most one root-scoped exact search: `rg -n --fixed-strings "<exact term>" wiki/`. If it fails, inspect one known source path or ask one focused question; never widen the search.
- Never read generated graph JSON directly.
- After executing a Claude, Codex, or Cursor plan, archive it and add the journal/topic updates in the same delivery per `wiki/MECHANICS.md`.
- Run `node scripts/wiki/discover-plans.cjs` to recover missed plans, `node scripts/wiki/build-graph.cjs` after wiki edits, and `node scripts/wiki/check.cjs` before completion.
- The Sigma.js graph indexes only Markdown under `wiki/`; never add code nodes.

This managed block was installed for Codex, Cursor, and Claude (via `@AGENTS.md` in `CLAUDE.md`).
<!-- wiki-skill:end -->
