---
title: Companion skills and evaluations
---

# Companion skills and evaluations

QA Team selects six focused companions: agent-browser, verification, investigation-mode, chrome-devtools, memory-leak-debugging, and qa-session-recovery. The implementation is tracked in [JFusco/qa-team#88](https://github.com/JFusco/qa-team/issues/88).

The existing reducer and state store remain the authority for ownership, leases, intent, completion, and recovery. Companions contribute instructions to an assignment packet; selecting a skill does not create another agent or grant new permissions. Packets include a reason and a digest of the pinned package definition. Playwright remains the default executor and accepted screenshot path. The alternative agent-browser executor must be selected explicitly and uses the same typed action boundary.

Diagnostics attach to the exact owned target, including when two tabs have the same URL. Large traces and heaps stay in private run artifacts; observations expose concise sanitized summaries. A baseline diagnostic operation starts collection before the interaction being investigated. Missing earlier observations cannot be reconstructed as evidence. Session recovery encrypts authentication within the current run and binds it to persona, exact URL, origin, and visible identity; tenant-scoped applications also require a visible tenant check. Finalization rejects leftover authentication state or recovery locks. An interrupted mutation still requires reconciliation before any replay.

Diagnostic summaries recursively redact structured and serialized credential fields before they reach host evidence. Malformed JSON-looking values and unsupported object graphs fail closed. Console and network inspection use bounded, verified pagination; a page cap or changing pagination reports explicit incomplete coverage and cannot satisfy a `captured` expectation.

The native persistence guard preserves the exact plaintext statuses `[HMR] connected` and `[Fast Refresh] rebuilding`, plus the complete `[Fast Refresh] done in <integer>ms` format with a nonnegative ASCII integer. These narrow exceptions do not match prefixes, appended text or other bracketed messages. Credential-bearing parent fields, nested or encoded credential structures, and malformed or appended HMR/refresh payloads remain rejected before evidence is written. The separate secret-pattern check and diagnostic summary sanitization retain their contracts. [The Fast Refresh correction](../journal/2026-10-06-fast-refresh-evidence.md) records local public-queue and Chromium fixture proof separately from an unresolved connected failure.

The persisted harness contract is now `browser-qa/v15`. Drain active v14 runs before changing installations; old run documents are not silently migrated. Retain the previous installation for rollback. Runtime and skill dependencies are pinned together in [the companion manifest](../../companion-skills.json) and the lockfile. Setup checks the complete installation and preserves unrelated host configuration.

Validation separates deterministic contracts, real Chromium integration, and live agent behavior. [The evaluation runner](../../scripts/run_skill_evals.py) uses disposable fixtures and grades native harness receipts plus independently observed fixture state. Agent-writable receipts are not trusted attestations, so automated scores remain provisional and require trace review. Infrastructure failures do not pass. Five trials, four successes per ordinary case, every critical trial passing, and 90% per skill and host are project acceptance thresholds, not reliability guarantees. A short human rubric covers report quality. Live release certification remains separate from implementation checks, including host model-policy compatibility and isolation prerequisites.

Evaluation isolation denies direct, symlinked, loose-object, and packed-object reads from both worktree and common Git metadata. Process teardown uses a trial-unique inherited Seatbelt fingerprint plus PID birth identity, not parent liveness or mutable environment markers. It quiesces exact same-user matches before bounded termination, protects the supervisor and unrelated processes, and reports cleanup failure whenever identity, enumeration, signaling, or final absence cannot be established. The same cleanup proof wraps fingerprinted host-version probes on every subprocess outcome. The canonical session-cleanup validator remains the sole authority for residual keys, encrypted state, locks, and unsafe links.

The design follows primary guidance on keeping agent workflows simple and tools explicit: [Anthropic's Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Independent outcome checks, isolated trials, and repeated evaluations follow [Anthropic's Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents). These sources inform the choices; they do not certify this implementation.

QA Operations' [pin readiness work, JFusco/qa-operations#101](https://github.com/JFusco/qa-operations/issues/101), includes companion packages, the lockfile, and schema constants when generating an immutable release pin. Adoption occurs only after the QA Team revision is committed, reviewed, merged, released, and validated by the native worker compatibility gate.

## Preserve evidence when reads are unavailable

Codex's in-app browser has a distinct session identity, `{browser_family: "iab", codex_session_id}`, observed from adapter metadata and paired with its provider tab ID. Extension/CDP identities remain unchanged. The same bootstrap, alias, claim, lease and evidence validators consume this variant; numeric aliases and display names cannot replace its session UUID. Lead-only execution supports its current documented browser API without implying durable specialist bindings or unavailable diagnostics. QA Operations' released runtime pins and preserved runs are not changed by an identity repair in QA Team. The [in-app identity repair](../journal/2026-10-11-in-app-browser-identity.md) records compatibility checks and live acceptance separately.

The shared text/value observer distinguishes a successful empty value, confirmed absence and an unavailable read. Only a zero presence count after a read timeout confirms absence. An initial or early unavailable read fails closed; a late read timeout preserves the last confirmed observation through the existing deadline catch. Count-probe failures propagate, including timeout-named failures, and newly confirmed absence can replace an earlier value. Observation waits retain the original operation deadline and never replay the action.

The separate [observer deadline repair](../journal/2026-10-05-observer-deadline-evidence.md) records NEW-OBSERVER-001, actual JSONL module-boundary coverage and unchanged browser assertions. Five fresh repetitions of each affected local browser case do not override the two earlier failed hosted receipts or establish product/provider QA. Required hosted acceptance and exact released consumer adoption remain separate prerequisites.

Native completion accepts an empty `text-equals` result only with the already validated `present: false` absence marker. Empty text without that marker and empty URL results retain their rejection rules. Canonical expected/observed comparison includes presence, so confirmed absence remains a mismatch against a nonempty text requirement or an empty-value expectation; a present empty-value control can match. The [live observation repair](../journal/2026-10-05-live-observation-results.md) records public CLI and disposable Chromium persistence coverage separately from the cancelled connected run.

## Terminal Lead interruption closure

[JFusco/qa-team#153](https://github.com/JFusco/qa-team/issues/153) repairs the
canonical driver and matching state validator so a closed, exhausted Lead queue
can release authority after a terminal tool interruption with sealed
`mutation_outcome: not-applied`. The failed call remains interrupted and no
browser action is replayed. Unknown/applied effects and unfinished queues remain
blocked. Source tests exercise the public release handshake and immutable-call
preservation; connected QA outcomes remain separate.

The same repair closes interrupted mutation-free Lead queues at their actual
executed prefix. Persisted interruption evidence remains blocked and missing
checkpoints stay not-run. It refuses queues with any planned mutation and never
converts an unexecuted step to a passing checkpoint.

## Explicit GitHub issue assets

The standalone GitHub issue skill supports explicitly requested media through native CLI uploads and general files through an authenticated browser picker. Upload authority includes only the named files and minimal saved links. Preserve exact issue content, persistent per-target/content receipts, unknown outcomes and private local artifacts. A saved link and matching downloaded bytes do not prove rendered media. The [asset change journal](../journal/2026-11-07-github-issue-assets.md) records supported-tooling research, fixture verification and live-provider limits.
