---
status: "implemented"
executed: true
evidence: ["https://github.com/JFusco/qa-team/issues/26", ".graphifyignore", "AGENTS.md", ".husky/post-commit", ".husky/post-checkout", "pnpm run test:unit", "pnpm run wiki:check"]
source_tool: "grok"
source: "grok-session:01a073e1-d0d9-77b2-8af5-824d58f16e47/plan.md"
topics: ["graph-wiki-subsystem"]
digest: "2b50ed2ee801197d5c4cb188f34ca5ab68233732d92402b951d87ddc603ba2d4"
---

# Install Graphify in qa-team (ui-design-library parity)

## Context

qa-team already has the wiki skill: authored `wiki/`, `scripts/wiki/*`, managed `AGENTS.md`/`CLAUDE.md` blocks, advisory Husky pre-commit, and the three GitHub wiki Actions. Writer workflows already set `GRAPHIFY_SKIP_HOOK=1`. `wiki/MECHANICS.md` mentions native Graphify, but Graphify is not installed.

ui-design-library (Graphify **0.9.36**, post-2026-08-22) is the contract: a **code-only AST map** under `graphify-out/`, official project installers, **native Graphify git hooks** (`graphify hook install` → Husky `post-commit` + branch-switch `post-checkout` + `graphify-out/graph.json` merge driver), and an AGENTS overlay.

Hooks are Graphify’s own scripts, not a repo wrapper. There is **no** `scripts/graph/sync-graphify.cjs`, **no** Graphify pre-commit/post-merge/post-rewrite, and **no** Graphify GitHub Action. Wiki bots keep `GRAPHIFY_SKIP_HOOK=1` because Graphify is not on runners.

Two graphs stay separate. **Graphify never indexes `wiki/`.**

| Graph | Path | Authority |
| --- | --- | --- |
| Wiki history | `wiki/` + `scripts/wiki/graph/data/` | wiki skill only |
| Code AST | `graphify-out/` | Graphify; code-only |

Hard constraint: `.graphifyignore` includes `wiki/` and `*.md` **before** any extract. First build is `graphify extract . --code-only --force`. If `graphify query` or `graph.json` shows wiki pages, Sigma vendor nodes, or Markdown files, the extract is wrong — delete `graphify-out/` and rebuild.

`/effort` does not change this scope. No `--strict`. No `--platform agents` (Grok still gets query-first rules from root `AGENTS.md`).

## Problem

Root cause: wiki installer prepared skip-hook env and MECHANICS copy, but the official Graphify installers, ignore allowlist, native hooks, and committed shareable map were never run in this repo.

## Approach

File a GitHub issue, then implement on a new branch from a clean, up-to-date `origin/main`. Use Graphify’s own installers. Do not hand-copy skill trees. Write `.graphifyignore` **before** extract so `wiki/`, all Markdown, and the vendored Sigma runtime never enter the corpus. Graphify is the code map; the wiki skill remains the history map.

Joe will bring `main` up to date before approval. Execution assumes this checkout is a clean `main` (or equivalent) with no unrelated WIP.

## Exact files

**Create (hand)**

- `.graphifyignore`

**Create (installer / extract / hook)**

- `.gitattributes` — `graphify-out/graph.json merge=graphify`
- `.husky/post-commit`, `.husky/post-checkout`
- `.claude/skills/graphify/**`, `.claude/CLAUDE.md`, `.claude/settings.json`
- `.codex/skills/graphify/**`, `.codex/hooks.json`
- `.cursor/rules/graphify.mdc`
- `graphify-out/{graph.json,graph.html,GRAPH_REPORT.md,manifest.json,.graphify_analysis.json,.graphify_labels.json}` plus `.sig` files if extract writes them

**Edit**

- `.gitignore` — append ui-design-library `graphify-out/` allowlist onto clean `main`
- `AGENTS.md` — installer `## graphify`, then hand `## Graphify repository workflow`, then existing wiki-skill block
- `CLAUDE.md` — wiki-skill `@AGENTS.md` markers stay; installer `## graphify` after them
- `wiki/topics/graph-wiki-subsystem.md` — new (must exist before plan archive)
- `wiki/topics/qa-team-architecture.md` — one Decisions bullet pointing at the new topic
- `wiki/journal/2026-09-05-install-graphify-code-map.md` — `topics` + `plans` frontmatter
- `wiki/plans/2026-09-05-install-graphify-*.md` — archive of **this** plan body
- `wiki/plans/INDEX.md` — ledger row from `archive-plan.cjs`
- `wiki/connections.md` and `scripts/wiki/graph/data/graph.json` — regenerated, not hand-edited

**Do not touch**

- `.github/workflows/*` (writers already skip Graphify hooks; `wiki-check.yml` is read-only)
- `setup.sh`, `README.md`, `test_git_hooks.py` unless a test starts asserting an exclusive hook set
- `settings.local.json`, `graphify-out/cache/`, `cost.json`, `.graphify_python`, memory/reflections, dated backups

## Assumptions

- Local CLI is Graphify 0.9.36 at `~/.pyenv/versions/3.13.3` (same as ui-design-library).
- `graphify install --project` == Claude project install (skill + root `CLAUDE.md` + `.claude/settings.json`). Do **not** also run `graphify claude install --project`.
- `graphify cursor install --project` writes `.cursor/rules/graphify.mdc` (the flag is ignored; the command is already project-local).
- First build is `extract --code-only --force` (AST, no API key). `update` needs an existing graph.
- `PYTHONHASHSEED=0` for clustering; `GRAPHIFY_MAX_WORKERS=1` if the sandbox blocks process pools.
- Merge-driver `git config` is local. Every clone still runs `graphify hook install`.
- Checkout is a clean, up-to-date `main` at approval time (`git status --short` empty).
- Wiki installer keys off `<!-- wiki-skill:start/end -->`, not section order. Reordering AGENTS so Graphify sits above the wiki block is safe and matches ui-design-library.
- Installer `_replace_or_append_section` replaces from exact `## graphify` to the next H2. `## Graphify repository workflow` must be that next H2.

## What could break

- Extract **before** `.graphifyignore` indexes `wiki/`, `*.md`, and `scripts/wiki/graph/viewer/vendor/` (wiki pages and single-letter Sigma god nodes). Ignore files first. Fail the job if the built graph contains a `wiki/` path.
- Rewriting the marked wiki block in `CLAUDE.md` / `AGENTS.md` fails wiki install drift checks.
- `.claude/settings.json` and `.codex/hooks.json` embed this machine’s graphify path (same as the reference). Other machines refresh via re-install.
- Hook tests require the four existing Husky files; adding post-commit/post-checkout is additive.

## Execution order

### 0. Issue, then branch off `main`

Repo: `JFusco/qa-team` (private, issues enabled, default branch `main`).

**gh auth:** the active `GH_TOKEN` is a fine-grained PAT (`github_pat_…`) that 404s this repo. The keyring `gho_…` token with `repo` scope can see it. All `gh` calls in this work must run as `env -u GH_TOKEN gh …`. If filing still 404s, stop before creating a branch (skill rule).

**Issue** via github-issue-creator, immediately after the template is complete. No extra approval pause.

- Title: `[Task] Install Graphify code map, native hooks, and agent overlay`
- Labels (repo convention for tooling/docs work; must exist before filing): `documentation`, `enhancement`
- Body: the five required sections (Summary, Context, Details, Expected Outcome, Additional Notes)
- Details point at ui-design-library’s native Graphify ownership (0.9.36 installers, hooks, allowlist, AGENTS overlay) and this plan’s file list
- Expected Outcome: shareable `graphify-out/` map, native hooks, AGENTS/CLAUDE overlay, wiki same-delivery, `pnpm run test:unit` and `pnpm run wiki:check` pass
- Additional Notes: `GRAPHIFY_SKIP_HOOK=1` already on wiki writer workflows; no new GitHub Action; clone still needs `graphify hook install`

Verify labels with `gh issue view`. Reuse only an exact title/body duplicate.

**Branch from `origin/main`:**

1. Confirm `git status --short` is empty and `main` matches `origin/main`.
2. `git fetch origin`
3. `git checkout -b codex/issue-<N>-install-graphify origin/main`
4. Do not commit, push, merge, or open a PR.

Issue creation does not authorize a push. Joe owns commit/push.

### 1. Ignore files (code-only; `wiki/` is excluded)

`.graphifyignore` — `wiki/` and `*.md` are required, not optional:

```
graphify-out/
wiki/
*.md
node_modules/
.qa-runs/
.qa/
.claude/
.codex/
.cursor/
.husky/
scripts/wiki/graph/data/
scripts/wiki/graph/viewer/vendor/
__pycache__/
```

Append to `.gitignore` on clean `main`:

```
/graphify-out/*
!/graphify-out/graph.html
!/graphify-out/graph.json
!/graphify-out/graph.sig
!/graphify-out/GRAPH_REPORT.md
!/graphify-out/manifest.json
!/graphify-out/.graphify_analysis.json
!/graphify-out/analysis.json
!/graphify-out/.graphify_labels.json
!/graphify-out/.graphify_labels.json.sig
!/graphify-out/labels.json
!/graphify-out/labels/
!/graphify-out/labels/**
```

Missing allowlisted files are fine.

### 2. Official installers

```sh
graphify install --project
graphify codex install --project
graphify cursor install --project
```

Then reshape `AGENTS.md` to:

1. installer `## graphify` (verbatim; do not edit)
2. hand-authored `## Graphify repository workflow` (below)
3. existing `<!-- wiki-skill:start -->` … `<!-- wiki-skill:end -->` block

Expected `CLAUDE.md`:

```
<!-- wiki-skill:start -->
@AGENTS.md
<!-- wiki-skill:end -->

## graphify
…installer claude-md block, verbatim…
```

`## Graphify repository workflow` text (qa-team adaptation of ui-design-library; only the ignore/graph-authority bullets change):

```
## Graphify repository workflow

The `## graphify` section above is the upstream block managed by `graphify codex install`; keep it verbatim so a Graphify upgrade can replace it cleanly. These repository-specific rules extend it:

- Use Graphify before broad source discovery for architecture, dependency, impact, or cross-file questions. After Graphify identifies the relevant subgraph, inspect the cited source files for exact implementation details and edits.
- Treat confidence tags as evidence boundaries: `EXTRACTED` edges come from deterministic parsing; verify `INFERRED` and `AMBIGUOUS` relationships in cited source before relying on them for a change.
- If a query is truncated or too broad, narrow it with a more specific question, `graphify path`, `graphify explain`, `--context <relation>`, or `--dfs` before raising `--budget` or reading the full report.
- If explicit delegation is requested for code exploration, include this query-first rule in the delegated task. Do not assume another agent inherited the repository's Graphify context.
- Follow the [Graphify team setup guide](https://github.com/Graphify-Labs/graphify#team-setup): commit the shareable graph, report, manifest, analysis, and label outputs under `graphify-out/`; keep cost, cache, machine-root/interpreter markers, query memory/reflections, stamps, and dated backups local. Run `graphify hook install` after clone or upgrade and set `GRAPHIFY_SKIP_HOOK=1` to skip hook-triggered rebuilds.
- After clone or Graphify upgrade, re-run all three project installers so owned files stay current: `graphify install --project` (root `CLAUDE.md` + `.claude/`), `graphify codex install --project` (`AGENTS.md`), and `graphify cursor install --project` (`.cursor/rules/graphify.mdc`).
- `.graphifyignore` excludes all Markdown, the wiki, generated wiki-graph data, agent/install mechanics, QA run artifacts, and the vendored Sigma viewer runtime so native updates preserve the code-only corpus and stay focused on maintained source and tooling. The wiki graph under `scripts/wiki/graph/data/` remains authoritative for governed history.
- When non-code sources such as documentation, PDFs, or images are intentionally part of the semantic graph, use the installed Graphify skill's `--update` flow; the Git sync path is AST-only and does not perform model-backed semantic extraction.
```

### 3. Code-only graph + native Graphify hooks

Same ownership as ui-design-library: Graphify writes `.husky/post-commit` and `.husky/post-checkout` (append if a file already exists; qa-team has neither today). AST-only rebuild, detached, honors `GRAPHIFY_SKIP_HOOK=1`.

```sh
PYTHONHASHSEED=0 GRAPHIFY_MAX_WORKERS=1 graphify extract . --code-only --force
graphify hook install
graphify hook status
```

Expected `graphify hook status`:

```
post-commit: installed
post-checkout: installed
merge driver: registered (graphify-out/graph.json merge=graphify)
```

Stage only allowlisted `graphify-out/` files. `hook install` writes `.gitattributes` and local merge-driver config (`merge.graphify.driver` pins this interpreter). Do not add a `package.json` `graphify:sync` script or a pre-commit Graphify block.

### 4. GitHub workflows

No new files. Confirm `GRAPHIFY_SKIP_HOOK: "1"` remains on:

- `.github/workflows/wiki-sync.yml`
- `.github/workflows/wiki-issue-sync.yml`

Leave `wiki-check.yml` and `quality.yml` unchanged (no Graphify-triggered git writes after Husky `prepare`).

### 5. Wiki same-delivery (blocking closeout)

This plan is a wiki artifact. Delivery is incomplete until the plan is archived, the journal and topics exist, and the wiki graph is rebuilt. Graphify still does **not** index `wiki/`; these pages are wiki-graph nodes only.

Order matters: `archive-plan.cjs` requires the topic file to exist first.

1. **Topic** `wiki/topics/graph-wiki-subsystem.md`
   - `aliases`: knowledge graph, graphify, wiki automation, wiki-sync bot, pre-commit journal reminder
   - `covers`: `AGENTS.md`, `CLAUDE.md`, `.gitattributes`, `.gitignore`, `.graphifyignore`, `.husky/post-commit`, `.husky/post-checkout`, `.claude/`, `.codex/`, `.cursor/rules/graphify.mdc`, `.github/workflows/wiki-check.yml`, `.github/workflows/wiki-sync.yml`, `.github/workflows/wiki-issue-sync.yml`
   - Current state: wiki graph vs Graphify (code-only, `wiki/` ignored); native hooks only; committed vs local `graphify-out/` artifacts; bots set `GRAPHIFY_SKIP_HOOK=1`
   - Decisions: 2026-09-05 install Graphify per ui-design-library native ownership
2. **Pointer** on `wiki/topics/qa-team-architecture.md` — one Decisions bullet to that topic. Do not dump Graphify ownership into QA orchestration.
3. **Archive this plan** (session `plan.md` body, status `implemented`):

```sh
node scripts/wiki/archive-plan.cjs \
  "/Users/joe.fusco/.grok/sessions/%2FUsers%2Fjoe.fusco%2FProjects%2Fqa-team/01a073e1-d0d9-77b2-8af5-824d58f16e47/plan.md" \
  --status implemented \
  --date 2026-09-05 \
  --topic graph-wiki-subsystem \
  --evidence "JFusco/qa-team#<N>" \
  --evidence ".graphifyignore" \
  --evidence "AGENTS.md" \
  --evidence "pnpm run test:unit" \
  --evidence "pnpm run wiki:check" \
  --source-tool grok \
  --source "grok-session:01a073e1-d0d9-77b2-8af5-824d58f16e47/plan.md"
```

   That writes `wiki/plans/2026-09-05-install-graphify-*.md` and a `wiki/plans/INDEX.md` ledger row.
4. **Journal** `wiki/journal/2026-09-05-install-graphify-code-map.md` with frontmatter:

```yaml
date: "2026-09-05"
topics:
  - graph-wiki-subsystem
plans:
  - <exact archive filename from step 3>
```

   Body: why, what shipped, issue URL, code-only corpus (`wiki/` ignored), evidence. Link the topic and archived plan.
5. **Rebuild and check** — never hand-edit generated files:

```sh
node scripts/wiki/build-graph.cjs
node scripts/wiki/check.cjs
```

   `build-graph.cjs` refreshes `wiki/connections.md` and `scripts/wiki/graph/data/graph.json` so journal ↔ plan ↔ topic edges exist.

GitHub `Sync context wiki` is merge-only (needs `PR_BOT_TOKEN`). Local same-delivery is the sync for this change. Do not wait on the bot.

Delivery is not done if `wiki:check` fails, the ledger lacks this plan digest, or the journal’s `plans:` / `topics:` names do not resolve.

## Verification

- `graphify hook status` → post-commit installed, post-checkout installed, merge driver registered
- `git check-ignore -v graphify-out/cache graphify-out/cost.json graphify-out/.graphify_python` → ignored
- `git check-ignore -v graphify-out/graph.json graphify-out/GRAPH_REPORT.md` → not ignored
- Wiki-skill markers still wrap only the managed blocks in `AGENTS.md` and `CLAUDE.md`
- `## Graphify repository workflow` is the H2 immediately after `## graphify`
- `graphify query "qa harness"` returns a subgraph of Python/JS harness code
- `python3 -c "import json; n=json.load(open('graphify-out/graph.json'))['nodes']; wiki=[x for x in n if 'wiki/' in str(x.get('source_file') or x.get('id') or '')]; raise SystemExit(wiki or 0)"` — no `wiki/` nodes
- Corpus must not include `scripts/wiki/graph/viewer/vendor/` or Markdown pages
- `pnpm run test:unit`
- `pnpm run wiki:check` (PASS)
- Archived plan exists under `wiki/plans/` with this body’s digest and a matching `wiki/plans/INDEX.md` row
- Journal frontmatter `topics` / `plans` resolve; topic `covers:` paths exist
- `node scripts/wiki/navigate.cjs --intent why --query "graphify"` returns an itinerary that includes `wiki/topics/graph-wiki-subsystem.md`
- Optional: wiki-skill `validate-install.cjs --dry-run` still reports no managed-block conflict

## Out of scope

- User-global `~/.claude` / `~/.agents` installs
- Claude `--strict`
- Semantic/doc extraction (`*.md` stays ignored)
- README/setup.sh clone instructions (AGENTS overlay already requires `graphify hook install` after clone)
- Push, PR, merge, or release

## Suggested commit (Joe owns git)

```
chore(graphify): install code map, native hooks, and agent overlay

Refs: #<N>
```
