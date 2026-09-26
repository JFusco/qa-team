---
slug: graph-wiki-subsystem
aliases: [knowledge graph, graphify, wiki automation, wiki-sync bot, wiki-issue-sync bot, pre-commit journal reminder]
covers: [AGENTS.md, CLAUDE.md, .gitattributes, .gitignore, .graphifyignore, .husky/post-commit, .husky/post-checkout, .claude, .codex, .cursor/rules/graphify.mdc, .github/workflows/wiki-check.yml, .github/workflows/wiki-sync.yml, .github/workflows/wiki-issue-sync.yml]
---
# Knowledge graph and wiki automation

The wiki skill records executed plans and decisions. Graphify maps implementation ASTs. They are complementary and must not share a corpus.

## Current state

- `wiki/` plus `scripts/wiki/graph/data/` is the governed history graph. Nodes are Markdown pages under `wiki/` only. `node scripts/wiki/navigate.cjs` is the agent path; `node scripts/wiki/serve-graph.cjs` is the Sigma viewer.
- `graphify-out/` is the code-only AST map. `.graphifyignore` excludes root `/wiki/`, all Markdown, generated wiki-graph data, agent/install mechanics, QA run artifacts, and the vendored Sigma viewer runtime. Maintained `scripts/wiki/` code stays in the map. Native `graphify extract --code-only` and hook-triggered `graphify update` stay AST-only.
- `AGENTS.md` keeps Graphify's installer-owned `## graphify` block verbatim. Repository extensions live under the next H2, `## Graphify repository workflow`. The wiki-skill managed block follows that H2 so Graphify upgrades can replace the installer section without deleting local rules or wiki navigation.
- Shareable Graphify artifacts are the graph, HTML, report, manifest, analysis, and labels. Cost, cache, machine-root/interpreter markers, query memory/reflections, stamps, and dated backups stay ignored.
- Graphify owns only its native post-commit and branch-switch post-checkout hooks plus the `graphify-out/graph.json` merge driver. There is no `sync-graphify.cjs`, no Graphify pre-commit/post-merge/post-rewrite, and no Graphify GitHub Action.
- Wiki writer workflows set `GRAPHIFY_SKIP_HOOK=1` because Graphify is not installed on GitHub runners. Local developer Git events retain the native hooks. Each clone still runs `graphify hook install` because the merge-driver command is local Git configuration.
- Wiki maintenance runs Mondays and audits missed merges with a dependency-free, idempotent batch reconciler. Manual recovery accepts one PR or a `since` date and defaults to 90 days. REST bot updates avoid additional GraphQL scopes, and every wiki page receives strict duplicate-field and bracket-list validation before reconciliation.
- The Quality workflow classifies actual paths: drafts and changes limited to `wiki/**` or the generated graph use lightweight validation, while ready substantive changes and `main` code updates use one combined static/unit/integration job plus the browser lane and final gate.

## Decisions

- 2026-09-06 — Installed Graphify 0.9.36 as the code-only map using official project installers and native hooks, matching ui-design-library ownership, while keeping the wiki skill authoritative for history ([issue](https://github.com/JFusco/qa-team/issues/26), [plan](../plans/2026-09-06-install-graphify-in-qa-team-ui-design-library-parity-2b50ed2ee8.md), [journal](../journal/2026-09-06-install-graphify-code-map.md)).
- 2026-09-25 — Reduced duplicate Actions work and added reliable merge recovery without weakening release eligibility ([issue #96](https://github.com/JFusco/qa-team/issues/96)).
