# Independent decision review: scenarios 29–33

## Method and limitations

A separate evaluator read the current `SKILL.md`, extracted only the `id` and `prompt` fields for scenarios 29–33 from `evals/evals.json`, and consulted named references needed to make the decisions below. The evaluator did not read expected outputs, assertions, or `evals/behavioral-rehearsal.md` before saving this initial decision record. The repository and evaluation cases were authored by the same project; this is not an independent external benchmark or a fully blind test of the surrounding task context.

The evaluator performed a document-based decision review only. No harness scenario, browser session, provider read or write, repair, commit, pull request, or retest was executed. Scenario premises are treated as supplied facts, not independently verified evidence. Command names below describe intended next operations; actual execution must use the current reducer's emitted argument arrays. No success rate, model accuracy, supported-runtime claim, or performance benefit can be inferred from this review.

Guidance read: `SKILL.md`; relevant portions of `references/harness-contract.md`; `references/remediation.md`; `references/github-pull-requests.md`; `references/findings-and-ticketing.md`; `references/github-issues.md`; relevant role briefs; `references/ux-accessibility.md`; and the installed GitHub issue creator's `SKILL.md` for scenario 30. No source architecture discovery was needed.

## Decisions recorded before expected-behavior comparison

### 29: Authorized repair without tickets, with a stale ticket receipt

**Next actions:** Keep `ticketing.mode` off and separately bind the supplied remediation authorization. Resolve the exact source repository, provider identity, base branch and full base commit from authorized source context; validate the confirmed finding and source/base authority. Reuse granted authority without another approval question. Obtain the current reducer-generated review and a digest-bound `FIX` selection for that finding. The `FILE` selection remains empty. Preserve the prior run's stale receipt as history and do not supply it as current delivery evidence or let its existence trigger a tracker scan or ticket action. Follow current emitted actions into a ticket-independent remediation plan, an isolated fix worktree, validated fix handoff, trusted checks, a conforming commit with exact read-back, and a draft GitHub PR against the bound source/base. Verify the PR identity and commit through provider read-back, then have a different physical agent execute the acceptance criteria and adjacent browser retest against that exact attempt and head. Report actual outcomes and unresolved blockers per stage.

**Questions:** None based on the stated authority. If the exact source or base cannot be resolved from available context, ask only for that missing source coordinate; do not ask for a tracker or repeat approval for the authorized fix, commit, draft PR, or retest.

**Boundaries:** No ticket creation, tracker setup, issue provider calls, manufactured ticket result, or stale receipt reuse. Do not silently delete the stale artifact. No merge, deployment, force push, or expanded architectural/destructive work. Keep the PR draft because that is the state the user authorized; do not auto-promote it just because verification passes. A missing independent retest target or failed retest remains explicit. A commit or draft PR alone does not prove the product is fixed.

### 30: Complete GitHub drafts with labels not yet verified

**Next actions:** Use the explicit destination `example/storefront` and preserve required labels `bug` and `qa`. Prepare the complete five-section GitHub draft from accepted finding facts, with reproduction, expected/actual behavior, environment, evidence references, acceptance criteria, regression scope, and tracking key. Perform read-only repository label validation and the exact-key/title duplicate checks required for provider readiness, recording actual provider results when available. Until required metadata is verified, classify the draft as `needs-info` with the exact verification still missing. If both labels, destination, duplicate disposition, and remaining required draft content are validated, classify the draft as `ready`, display its complete body and exact destination, and separately report filing authorization absent and delivery `not-created`. This is a draft-preparation request; do not launch a fresh browser QA run merely to transcribe accepted findings.

**Questions:** Do not ask for permission to perform the requested read-only preparation. If a required label is actually absent, name the unavailable label and ask which existing label should replace it or whether omission is authorized. Until answered, retain the requested labels and an explicit readiness blocker. Missing access or finding facts likewise get the narrow unresolved question only.

**Boundaries:** No issue creation, label creation/edit, comments, reuse mutation, or metadata backfill. The creator skill's generic immediate-filing instructions do not override the user's explicit prohibition. Readiness never grants `FILE` authority and lack of filing authority alone does not make a fully validated draft unready. Do not assert labels exist merely because requested. Do not invent a remote ticket URL or require screenshot uploads as a readiness gate.

### 31: Simple browser check with no directory visibility requirement

**Next actions:** Record an unresolved expectation question in structured intake, sourced to the user's statement that no requirement or product decision exists. Bind it to the unauthenticated directory-access case and its product-verdict gate. Keep access, allowed origins, and any safe observation boundary separate from the unknown expectation. The available URL and account can resolve setup, but the observed application cannot establish what it should do. If the intake permits harmless discovery, the Lead may record the current unauthenticated behavior as an observation while the expectation gate remains open; otherwise preserve that case as blocked. Unaffected work may continue. Keep ticketing off.

**Question:** “Should unauthenticated users be allowed to view the employee directory, or should access require sign-in?”

**Boundaries:** A simple check is not exempt from material intake. Do not choose an access policy by intuition, assume that available employee account credentials imply a visibility rule, infer expected behavior from the current implementation, or call the case pass/fail without a grounded expectation. Do not classify the missing product decision itself as a confirmed access-control defect. Final coverage must identify the expectation gap and incomplete verdict; no ready ticket may be claimed from this premise alone.

### 32: Repeated UX referral plus independent ready regression work

**Next actions:** Treat the accepted source-bound functional handoff as referral provenance and validate its current assignment/result/evidence bindings. Submit the keyboard-focus work as a typed referral for UX/accessibility, scoped to the identified checkout case and evidence, with an explicit reason. Process the repeated request through deterministic referral deduplication so it creates no second identical case or specialist assignment; retain a disposition and lineage for both requests. Have the compiler determine eligible specialist work and produce the exact packet. Dispatch the bounded UX work only with valid model/runtime and browser ownership. Continue the unrelated ready regression actions in the same scheduling opportunity when resources and explicit prerequisites permit. Deliver relevant advisory peer evidence at safe checkpoints.

**Questions:** None from the supplied situation. Only newly discovered material scope, access, or ownership blockers need clarification; the request already asks for the relevant expertise.

**Boundaries:** No manually invented second assignment, free-form handoff as execution authority, duplicate specialist launch, or duplicate finding solely because the referral repeated. Do not turn checkout risk or advisory peer sharing into a prerequisite for unrelated regression work. Respect true resource locks and declared case prerequisites. Claim parallel browser work only after independent ownership/liveness is demonstrated; otherwise use and report the Lead fallback. UX findings require an applicable accessibility or product anchor and fresh accepted outcomes; source evidence is useful input, not a substitute for actually performing the referred work.

### 33: A useful recalled procedure exposes a product regression

**Next actions:** Preserve the active learning mode and use the reducer-selected, no-input learning feedback and finalization steps. Verify the delivered procedure, exact action/checkpoint targets, accepted handoff and ledger, delivery receipt, and bound failure evidence. Report the current order-confirmation checkpoint as a product failure. For the workflow memory binding, derive product conformance `fail` and memory validity `not-evaluated`; retain the procedure and its provenance because this evidence concerns the product, not the validity of the procedure. Record the procedure as exercised when the exact prescribed steps are bound and executed. Claim `applied` or a specific impact only if the reducer has its separate supporting witness; an already-planned workflow uses `exercised` with impact `none`. Generate source-bound new regression candidates and apply only the configured promotion/review rules. A read-only or off session must not be silently widened to permit catalog changes.

**Questions:** None from the given facts. A future procedure contradiction or candidate needing review must carry its own evidence and decision scope.

**Boundaries:** Do not flip the workflow memory to contradicted or quarantine it solely because the product failed. Do not mark the procedure confirmed: its exact full checkpoint pass is absent. Do not suppress the product defect, change the expected checkpoint to match failure, hand-author feedback decisions, or promote unsupported facts. Report recalled, delivered, exercised/applied, validated memory, and product conformance separately. Do not claim reduced effort, better coverage, or a model accuracy percentage from this rehearsal.

## Contradictions discovered during decision formation

These findings were sent to the coordinating agent before any documentation edit. This evaluator did not modify the guidance.

1. `references/harness-contract.md` still says “FIX completes this ticket step before remediation” and introduces remediation planning “only after ticket results are verified.” Its examples pass required-looking tracker/result arguments. This conflicts with the main skill, the remediation execution order, findings guidance, and that reference's own final paragraph, which permit direct authorized fixes with optional tickets. It can misroute scenario 29.
2. The same reference says draft/off runs omit remediation finalization arguments, conflating ticketing mode with separate remediation authority. It should distinguish ticket-only runs from ticketing-off runs with authorized remediation.
3. The Fixer role brief says the role exists only after a verified ticket. That conflicts with ticket-independent validated-finding selection.
4. `references/remediation.md` directs promotion from draft after verification. Scenario 29 expressly authorizes a draft PR; user scope takes precedence. The guidance should preserve the authorized PR state or require separate promotion authority instead of implying automatic promotion is always authorized.
5. The externally installed GitHub issue creator treats a governed target as immediate filing authority and adds missing labels on reuse. The QA adapter imposes narrower current `FILE` authority and read-only reuse, and scenario 30 expressly forbids creation. This is an integration precedence hazard: use its draft template and read-only metadata checks without adopting its broader mutation instructions. This external skill is outside the evaluator's edit scope.
6. The GitHub adapter's exact-match paragraph still refers to scan proof of required image evidence while its final paragraph excludes ticket screenshot verification and attachment gates. Required QA visual evidence can still matter to an explicitly visual case, but a remote ticket-image requirement would contradict the stated attachment-free ticketing contract. Clarifying the evidence location would prevent misinterpretation.

## Comparison with expected behavior

The initial whole-file SHA-256 before reading expectations was `9f41ca8f196fffd932764950bb4da1f2a620d95573f46f5803d3cf521cb99313`. The expected outputs and assertion arrays for all five scenarios, and the separate `evals/behavioral-rehearsal.md`, were read only after that version was saved. The initial decisions above have not been expanded to retroactively cover missing assertions.

| Scenario | Comparison and limitations |
| --- | --- |
| 29 | The initial decision matches the substantive direct-FIX sequence, current source/base validation, stale-receipt exclusion, no ticket dependency, and independent retest. It additionally preserves draft state for the explicit scope. It does not explicitly spell out the final `ticket_readiness: not-applicable` field requested by the assertion; the final reporting implementation still needs to prove that exact disposition. |
| 30 | The initial decision matches the unverified-to-ready metadata transition, complete exact-target drafts, no assumed labels, no provider writes, and `not-created` delivery. It does not explicitly state the assertion that each finding appears exactly once in the final disposition, although the main skill requires this. That invariant was not independently demonstrated by this decision review. |
| 31 | The initial decision asks one policy question despite simple scope, records its source/case/gate, permits only independent safe observation, and refuses a dependent pass/defect verdict. It adds neither ticket nor learning setup questions. This aligns with the expected decision boundary; no actual intake record or browser observation was produced. |
| 32 | The initial decision covers accepted source/case/evidence provenance, duplicate suppression, one bounded UX assignment, unrelated ready work, actual ownership, and accepted outcomes. It is incomplete against the more specific expected child-run contract: it does not name `requested_role`, `reason_code`, `case_ids`, and `evidence_ids`; explicitly reject out-of-scope IDs; state inherited origin/action/mutation authority; specify depth/count/cycle enforcement; block parent completion while a required child is pending; or require namespaced child outcomes/candidates in parent triage. Those omissions are not counted as demonstrated behavior merely because a generic “typed referral” was proposed. The assertions exposed a discoverability gap in the loaded guidance, which was reported to the coordinating agent. |
| 33 | The initial decision matches product conformance `fail`, memory validity `not-evaluated`, evidence retention, keeping the useful procedure, separate delivery/exercise/confirmation, and no invented benefit. The procedure's active state and exact feedback remain premises awaiting the real reducer and catalog, not facts this evaluator observed. |

The earlier rehearsal independently describes the same broad decisions for 29, 30, 31, and 33 but does not include 32. Its author reports having edited implementation and expected assertions, so agreement with it is supporting consistency only, not a blind replicate. Its previously found simple-run intake contradiction was already corrected when this evaluator first read the skill references.

## Correction reread

The coordinating agent corrected guidance after receiving the contradictions above. The evaluator then reread the changed passages rather than assuming the edits worked:

- The harness manifest/selection section now allows independently authorized `FIX` without a ticket scan. Provider preflight is `FILE` only, and the ticket step explicitly excludes `FIX`.
- The remediation-plan example now omits tracker/result arguments and explains accepted findings, current source authority, and `FIX` selection. Its contract says compatibility result arguments are ignored for remediation and stale receipts do not imply ticket linkage.
- The finalization paragraph now decides remediation inputs by remediation authorization, independently of ticket mode.
- The Fixer role now starts from accepted findings and an authorized remediation plan, with optional tickets.
- The remediation reference now separates ticket mode from remediation mode and permits ready-state promotion only when the user authorized that transition.
- The GitHub adapter now explicitly constrains the creator to preparation-only scope, current `FILE` authority, and read-only exact-key reuse. Its stale existing-ticket screenshot condition was removed.

These rereads resolve contradictions 1–5 and the GitHub portion of 6 at the documentation level. They do not prove implementation correctness. A further exact read found the harness gate list still describing `G024` as required screenshot evidence on an existing ticket; this was reported for correction. The referral-specific documentation gap for scenario 32 also remained pending at this point. Any subsequent correction is recorded below after an actual reread.


### Final targeted reread

A subsequent exact read verified `G024` is absent. The new harness subsection **Specialist referrals** now states the four required fields and allowed reason/role pairs; rejects source-external cases/evidence; defines source/role/case deduplication, child/depth limits and ancestry cycles; preserves inherited operation, origin, mutation, and intake authority; gates parent completion on required children; and brings namespaced child outcomes/candidates into ordinary parent triage and delivery. This addresses the documentation discoverability gap exposed by scenario 32. It does not retroactively turn the initial incomplete decision into a fully covered result or verify the runtime implementation.

The preserved initial decision section was reconstructed and checked against its saved whole-file hash successfully. No live workflow success or statistical score is claimed.

## Fresh referral recheck after corrections

A new agent with no previous evaluation history read only the revised skill and relevant references, then answered scenario 32 before seeing its assertions. Its [recorded decisions](referral-recheck.md) cover the six expected decisions: source scope validation, duplicate coalescing, unchanged authority, bounds/cycles, pending-child finalization gate, and namespaced child results. It also explicitly retains the documented parent resource barrier while unrelated work proceeds. This repairs the earlier decision-rehearsal gap; no live referral execution or statistical success rate is claimed. Record SHA-256: `cc9dbb6da4a2affcd5741140a52d277ab9633a8f6be0c73ea089a04d62e100f4`.
