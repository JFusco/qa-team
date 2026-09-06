---
date: "2026-09-06"
topics:
  - graph-wiki-subsystem
plans:
  - 2026-09-06-install-graphify-in-qa-team-ui-design-library-parity-2b50ed2ee8.md
---
# Install Graphify code map, native hooks, and agent overlay

## Why

The wiki skill already recorded history, but agents had no code-level AST map. ui-design-library's post-2026-08-22 Graphify contract is the missing half: query-first `graphify-out/`, official installers, and native git hooks. Wiki Markdown must stay out of that corpus.

## What changed

- Filed [JFusco/qa-team#26](https://github.com/JFusco/qa-team/issues/26) and implemented on `codex/issue-26-install-graphify`.
- Added `.graphifyignore` with required root `/wiki/` and `*.md` exclusions (unanchored `wiki/` would also drop `scripts/wiki/` tooling), then ran `graphify extract . --code-only --force`. Authored wiki pages stay out; maintained wiki scripts stay in.
- Committed-shareable allowlist under `graphify-out/`; cost, cache, interpreter/root stamps stay local.
- Ran `graphify install --project`, `graphify codex install --project`, and `graphify cursor install --project`. Kept the installer `## graphify` block verbatim and added `## Graphify repository workflow` as the next H2.
- Installed Graphify's native Husky `post-commit` and `post-checkout` hooks plus the `graph.json` merge driver. No `graphify:sync` wrapper and no Graphify pre-commit block.
- Wiki writer workflows already set `GRAPHIFY_SKIP_HOOK=1`; left them unchanged.

## Evidence

- [Executed plan](../plans/2026-09-06-install-graphify-in-qa-team-ui-design-library-parity-2b50ed2ee8.md)
- [Knowledge graph and wiki automation](../topics/graph-wiki-subsystem.md)
- [GitHub issue #26](https://github.com/JFusco/qa-team/issues/26)
- `.graphifyignore`, `AGENTS.md`, `.husky/post-commit`, `.husky/post-checkout`
- `pnpm run test:unit` passed 356 tests; `pnpm run wiki:check` passed
