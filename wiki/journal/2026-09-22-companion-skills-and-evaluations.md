---
title: Companion skills, browser adapters, and focused evaluations
date: 2026-09-22
topics: [companion-skills-and-evaluations]
plans: [2026-09-22-integrate-browser-session-and-diagnostic-skills-into-qa-team-13525a4e2d.md]
issue: 'https://github.com/jfusco/qa-team/issues/88'
issues: ['https://github.com/jfusco/qa-team/issues/88']
---

# Companion skills, browser adapters, and focused evaluations

Implemented locally on `codex/qa-agentic-skills` for [JFusco/qa-team#88](https://github.com/JFusco/qa-team/issues/88). The six companion packages have pinned provenance and integrity checks; setup installs them together. Existing assignment packets now carry scoped companion selections and an explicit browser backend. The new agent-browser and DevTools adapters retain the existing execution authority, receipts, ownership, and recovery rules. The persisted contract is `browser-qa/v15`.

Recovery uses encrypted run-local state, separate private keys, and visible identity checks. Independent review exposed authentication sharing between two allowed environments; binding the encrypted state to the exact URL and active origin fixes it. A regression verifies different allowed environments, tenant URLs, and visible tenant identities are rejected before storage is applied. Finalization rejects leftover state or recovery locks.

The focused evaluation runner uses fresh fixtures, bounded host processes, independent application observations, native validation, and separate release variants. Review found that a public interaction binding could be spoofed and that mutable receipts are not trusted attestations. The binding is hardened and regression-tested; automated evaluation results remain provisional pending human trace and report review. Remaining live coverage and certification limits are explicit in [the evaluation guide](../../evals/companions/README.md).

Release review then found five boundary defects. Diagnostic summaries now redact credentials inside structured and serialized JSON before host persistence, and malformed or unsupported summaries fail closed. Console and network diagnostics traverse verified bounded pages and expose incomplete coverage instead of silently omitting events after the first 100. The evaluator denies both linked-worktree and common Git object stores and probes direct, symlinked, loose, packed, `git show`, and `git cat-file` reads. It delegates session-state validation to the canonical cleanup validator. Process teardown no longer treats parent exit as completion: a trial-unique inherited Seatbelt fingerprint and stable process-birth identity recover raw-forked, separately sessioned, environment-cleared descendants, while exact-match checks protect unrelated same-user processes.

The teardown review included the former fast fork-and-reparent escape, a child ignoring `SIGTERM`, inherited output pipes, prompt-delivery failure, separately grouped native hosts, PID reuse, truncated process enumeration, and cleanup-introspection failure. The production preflight repeats a raw-fork plus `setsid` escape and blocks model launch if kernel containment cannot be proven. Host-version probes use the same exact-fingerprint cleanup on success, nonzero exit, timeout, and exceptions; unconfirmed preflight cleanup is a cleanup failure. The reducer, assignment authority, evidence rules, and zero-tolerance cleanup gate are unchanged.

Validation evidence includes real Chromium checks of both adapters, exact targeting despite duplicate URLs, diagnostic baseline/action correlation, heap and trace artifacts, recovery across a worker restart, and cleanup; setup and manifest tests; contract and encryption regressions; runtime capability doctors; and the repository validation commands. No production application was tested by these synthetic fixtures.

The earlier `pnpm run validate` passed 841 tests. After release hardening, `pnpm run verify:ci` passed all 862 tests, capture and companion capability doctors, CMS catalog validation, skill validation without warnings, and wiki integrity. Focused verification also passed 58 security, cleanup, and contract checks, seven real-browser companion checks, and the native preflight escape regression. Graphify is refreshed after the final source changes. QA Operations' immutable pin and full native worker compatibility gate remain sequenced after the QA Team release commit exists.

A bounded Codex smoke attempt terminated during startup before any tool call (signal 5); its failed result was retained locally at `/private/tmp/qa-companion-smoke-reviewed-1`. A repeat using the final runner and isolation profile recorded `infrastructure-blocked` / `host-terminated-before-agent-execution` at `/private/tmp/qa-companion-smoke-reviewed-2`. Claude readiness reported `claude-compatible-harness-model-policy-unconfigured` at `/private/tmp/qa-companion-claude-readiness-1`. None is a passing live trial. Release acceptance therefore remains incomplete. Automatic approval review rejected exposing a model API key to pull-request code; CI instead runs credential-free readiness checks, and authenticated live CI remains separate work.

The sibling [QA Operations pin preparation](https://github.com/JFusco/qa-operations/issues/101) updates its generator to include committed companion packages, lockfile, and schema constants. Its runtime pin continues to target the prior release until this QA Team branch is reviewed, merged, and released; the pin generator never substitutes uncommitted worktree bytes for an immutable Git revision.
