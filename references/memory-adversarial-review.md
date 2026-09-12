# Observable learning-loop adversarial contract

Review target: `browser-qa/v13` runs and `browser-qa-memory/v3` learning artifacts evolved from the learning loop introduced for [JFusco/qa-team#37](https://github.com/JFusco/qa-team/issues/37).

This is an executable threat contract. A prose claim, recomputed seal, or agent summary grants no authority. Each boundary below must be enforced by a validator or reducer and exercised by a named test.

| Boundary | Deterministic invariant | Failure behavior | Primary coverage |
| --- | --- | --- | --- |
| Project authority | Learning reads only sealed `.qa/config.json`; its absolute memory path is the workspace's ignored `.qa/memory`; run overrides may only narrow mode. | Refuse enablement, initialization, or catalog access before mutation. | `test_memory_configuration_v2.py` |
| Schema epoch | Only `browser-qa/v13` and `browser-qa-memory/v3` are accepted. Existing run trees and catalogs from older epochs are never queried, migrated, or backfilled. | Fail with an unsupported-schema diagnostic. | `test_harness_contract.py`, `test_memory_contract.py` |
| Normal driver | `run-next` loads only canonical run paths and emits a sealed batch with disposition, snapshot digest, and zero or more independently sealed actions ordered by knowledge wave, execution wave, and assignment ID. Assignment-scoped calls may drive only their own lane. | Reject caller reducer state, caller assignment/operation selection, prose dispatch, changed argv/action ID, stale action bytes, cross-lane work, or skipped prerequisites. | `test_run_next.py`, `test_run_next_batch.py`, `test_run_next_coordination.py` |
| Parallel ownership | Global-CAS scheduling reserves the deterministic maximal conflict-free ready set. Every assignment has an independent lane revision/digest fence, durable non-secret binding generation, and at most one explicit open call. | Reject capacity or resource-lock conflicts, duplicate dispatch, stale same-lane work, cross-lane mutation, unconfirmed revocation, secret-bearing binding receipts, and lost updates; continue unrelated lanes after an assignment-local fallback. | `test_orchestration_scheduler.py`, `test_orchestration_state_store.py`, `test_browser_bindings.py`, `test_worker_turn.py` |
| Browser execution | Every workflow step has typed operations; each packet carries their sealed contiguous `execution_queue`. `run-next` emits `browser-call-start-required` plus the exact queue action and `--action-id`; result state and expectation outcome are derived from structured `observed`. | Reject missing/empty execution, unsupported actions or locators, out-of-order/replayed IDs, prose operation fields, caller-authored result state, substituted results, and mismatched readiness; record operational assertion mismatches as exact checkpoint failures. | `test_run_next.py`, `test_orchestration_cli.py`, `test_harness_contract.py` |
| Time | Every expiry, pruning, query, peer, promotion, and review decision binds explicit `as_of` or `evaluated_at`. | Reject missing or invalid timestamps; never consult the wall clock. | `test_memory_lifecycle_v2.py`, `test_memory_retention.py` |
| Pre-plan Mapper lineage | In learning-enabled `read-only` and `read-write` v13 runs, Mapper query/results are immutable singletons. For required discovery they bind the exact pre-discovery intake delivered by the persisted Mapper packet; a final plan may bind a later intake only through valid ancestry, and plan-phase recall binds that final plan independently. Without a Mapper packet, Mapper recall binds the final intake directly. Mode `off` has no such lineage. | Before specialist packet generation, reject a pre-existing plan without recall; missing or partial artifacts; packet/intake/query/results digest mismatch; invalid final-intake ancestry; tampering; or any attempt to refresh or replace singleton recall. If execution already exists, preserve product finalization, block learning, and forbid catalog writes. | `test_run_next.py`, `test_memory_binding.py`, `test_memory_finality.py` |
| Retrieval | Exact semantic selectors qualify; module, route, or term matches require corroboration; browser/persona alone is Mapper-only fallback. Score ranks qualified rows but cannot qualify weak rows. | Emit typed exclusions for empty, incompatible, expired, weak, count-omitted, and byte-omitted records. | `test_memory_retrieval.py`, `test_memory_e2e.py` |
| Packet delivery | One packet stores each record once plus case bindings. Index digest, physical packet digest, handoff digest, and validation receipt must join exactly. Packet projection is at most 24 KiB and trims lowest-ranked records deterministically. | Reject recomputed-only selection, stale/wrong packet bytes, or missing accepted receipt; report deterministic omissions rather than fail on size alone. | `test_memory_delivery_v2.py`, `test_memory_binding.py` |
| Feedback | Every delivered `(assignment, case, memory)` tuple has one deterministic effect ID and one sealed comparison. Use, impact, validation, and witnesses derive only from exact packet targets, receipt-bound actions, ledger results, and known-console annotations. | Reject missing, extra, duplicate, stale, target-tampered, partial-witness, comparison-tampered, or enum-flipped feedback; no caller feedback input exists. | `test_memory_feedback_comparison.py`, `test_memory_delivery_v2.py`, `test_memory_finality.py` |
| Peer waves | The harness projects dependencies from strict risk precedence plus shared scope, independently of resource locks. Only accepted predecessor signals may reach the unstarted later-wave target; a zero-insight supplement still binds every predecessor authority. Same-run mediation remains active with cross-run memory off. | Reject altered edges, same-wave, undeclared, stale, already-started, cross-scope, secret-like, tampered, or oversized supplements; keep the claim closed. | `test_plan_knowledge_waves.py`, `test_peer_learning_v2.py`, `test_orchestration_cli.py` |
| Console recall | Matching is exact across signature, route, state, case, action, checkpoint, browser, persona, occurrence bound, status, namespace, and expiry. | Preserve fresh console/network evidence; add an annotation only. Never suppress or downgrade an observation. | `test_console_learning_v2.py` |
| Retention | Only a complete effective `read-write` run can write. Candidates bind the exact final report and carry a structured promotion basis. Contradicted delivered revisions are quarantined before guarded-hybrid promotion. Validated finding facts, safe aggregates, and structurally valid workflows whose source descriptors exactly match the sealed intake may promote. Browser-observed workflows, unbound workflow inference, and known-console rules are review-held. Every candidate lands in exactly one outcome bucket. The complete transition is sealed before mutation. | Reject authority mismatch, forged source provenance, missing source-plan authority for an automatic workflow, or a catalog outside the transaction's exact before/intermediate/after digest lineage. Recover only byte-identical partial transaction outputs; never change the product verdict. | `test_memory_run_finalization_v2.py`, `test_memory_promotion.py`, `test_memory_e2e.py` |
| Review | One sealed input binds session, queue, candidate set, expected catalog digest, timestamp, and an exhaustive `approve|reject|hold` decision with owner/rationale for every queued candidate. Initial promotion artifacts are immutable; reviewed promotion has separate lineage and a pre-mutation transaction. Review is terminal even with held candidates. | Reject omitted/duplicate/unknown candidates, replay, changed input bytes, stale or divergent catalogs, transaction tampering, copied outputs without the catalog transition, conflicting partial outputs, or any attempt to rewrite the input for another loop. | `test_memory_review_cli_v2.py`, `test_memory_configuration_v2.py`, `test_memory_promotion.py` |
| Retained content | Records exclude secrets, credentials, cookies, authorization material, personal/customer data, raw payloads, host paths, mutable product artifacts, and instruction-like authority. | Reject the artifact before persistence. | `test_memory_adversarial.py` |

## Required state transitions

```text
memory-enable (optional project setup)
  -> init-run(as_of)
  -> sealed intake
  -> run-next(pre-plan gate)
       -> singleton mapper-query + mapper-results (pre-discovery if Mapper is required; otherwise final intake)
       -> mapper-packet bound to that intake/recall (only when Mapper is required)
       -> final sealed intake with valid ancestry (after discovery)
       -> plan materialization + agent-packets(lineage gate + independent plan recall + bind + compact + index)
  -> repeat run-next(evaluated_at)
       -> exact command OR exact required input
       -> compiled execution action from sealed packet queue
       -> predecessor proof + optional typed peer signals
       -> accepted handoffs + validation receipts
       -> no-input feedback derivation + seal
       -> sealed finalization transaction
       -> candidates + contradiction quarantine + guarded promotion + review queue
       -> review input + sealed review transaction, when held
       -> complete
```

For risk-dependent execution, the independent state machine is:

```text
strictly-higher-risk shared-scope predecessors accepted
  -> run-next materializes sealed target supplement
       -> typed insights OR zero-insight predecessor proof
  -> target claim-requested gate
  -> target handoff digest acknowledgement
```

No prose step, caller-composed command, or caller-selected assignment can advance either machine.

## Proof obligations

- Re-running a transition with identical authority produces byte-identical artifacts or an idempotent read of the existing bytes.
- Reusing an artifact path with different bytes fails closed.
- Catalog mutation uses a namespace lock and expected-generation digest.
- Finalization reads the persisted selection, packet index, physical packets, receipts, and feedback; it never recomputes delivery as proof that delivery occurred.
- Finalization does recompute each feedback effect and comparison from those persisted authorities. A specialist cannot claim use, impact, validation, targets, or witnesses by changing and resealing fields.
- The product verdict and ordinary QA completion are derived without learning. A learning fault is recorded separately with an exact next action.
- The three-run scenario is mandatory: Run A promotes; Run B recalls, reports use, and forwards an accepted later-wave insight; Run C observes the confirmed update or quarantined contradiction.

Repository completion requires the unit suite, `pnpm verify:ci`, `graphify update .`, and the wiki checks. Existing COS artifacts are historical only: enable the new ignored configuration and prove reuse solely with newly generated v13 runs.
