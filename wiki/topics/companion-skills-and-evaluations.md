---
title: Companion skills and evaluations
---

# Companion skills and evaluations

QA Team selects six focused companions: agent-browser, verification, investigation-mode, chrome-devtools, memory-leak-debugging, and qa-session-recovery. The implementation is tracked in [JFusco/qa-team#88](https://github.com/JFusco/qa-team/issues/88).

The existing reducer and state store remain the authority for ownership, leases, intent, completion, and recovery. Companions contribute instructions to an assignment packet; selecting a skill does not create another agent or grant new permissions. Packets include a reason and a digest of the pinned package definition. Playwright remains the default executor and accepted screenshot path. The alternative agent-browser executor must be selected explicitly and uses the same typed action boundary.

Diagnostics attach to the exact owned target, including when two tabs have the same URL. Large traces and heaps stay in private run artifacts; observations expose concise sanitized summaries. A baseline diagnostic operation starts collection before the interaction being investigated. Missing earlier observations cannot be reconstructed as evidence. Session recovery encrypts authentication within the current run and binds it to persona, exact URL, origin, and visible identity; tenant-scoped applications also require a visible tenant check. Finalization rejects leftover authentication state or recovery locks. An interrupted mutation still requires reconciliation before any replay.

Diagnostic summaries recursively redact structured and serialized credential fields before they reach host evidence. Malformed JSON-looking values and unsupported object graphs fail closed. Console and network inspection use bounded, verified pagination; a page cap or changing pagination reports explicit incomplete coverage and cannot satisfy a `captured` expectation.

The persisted harness contract is now `browser-qa/v15`. Drain active v14 runs before changing installations; old run documents are not silently migrated. Retain the previous installation for rollback. Runtime and skill dependencies are pinned together in [the companion manifest](../../companion-skills.json) and the lockfile. Setup checks the complete installation and preserves unrelated host configuration.

Validation separates deterministic contracts, real Chromium integration, and live agent behavior. [The evaluation runner](../../scripts/run_skill_evals.py) uses disposable fixtures and grades native harness receipts plus independently observed fixture state. Agent-writable receipts are not trusted attestations, so automated scores remain provisional and require trace review. Infrastructure failures do not pass. Five trials, four successes per ordinary case, every critical trial passing, and 90% per skill and host are project acceptance thresholds, not reliability guarantees. A short human rubric covers report quality. Live release certification remains separate from implementation checks, including host model-policy compatibility and isolation prerequisites.

Evaluation isolation denies direct, symlinked, loose-object, and packed-object reads from both worktree and common Git metadata. Process teardown uses a trial-unique inherited Seatbelt fingerprint plus PID birth identity, not parent liveness or mutable environment markers. It quiesces exact same-user matches before bounded termination, protects the supervisor and unrelated processes, and reports cleanup failure whenever identity, enumeration, signaling, or final absence cannot be established. The same cleanup proof wraps fingerprinted host-version probes on every subprocess outcome. The canonical session-cleanup validator remains the sole authority for residual keys, encrypted state, locks, and unsafe links.

The design follows primary guidance on keeping agent workflows simple and tools explicit: [Anthropic's Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Independent outcome checks, isolated trials, and repeated evaluations follow [Anthropic's Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents). These sources inform the choices; they do not certify this implementation.

QA Operations' [pin readiness work, JFusco/qa-operations#101](https://github.com/JFusco/qa-operations/issues/101), includes companion packages, the lockfile, and schema constants when generating an immutable release pin. Adoption occurs only after the QA Team revision is committed, reviewed, merged, released, and validated by the native worker compatibility gate.

## Preserve evidence when reads are unavailable

The shared text/value observer distinguishes a successful empty value, confirmed absence and an unavailable read. Only a zero presence count after a read timeout confirms absence. An initial or early unavailable read fails closed; a late read timeout preserves the last confirmed observation through the existing deadline catch. Count-probe failures propagate, including timeout-named failures, and newly confirmed absence can replace an earlier value. Observation waits retain the original operation deadline and never replay the action.

The separate [observer deadline repair](../journal/2026-10-05-observer-deadline-evidence.md) records NEW-OBSERVER-001, actual JSONL module-boundary coverage and unchanged browser assertions. Five fresh repetitions of each affected local browser case do not override the two earlier failed hosted receipts or establish product/provider QA. Required hosted acceptance and exact released consumer adoption remain separate prerequisites.
