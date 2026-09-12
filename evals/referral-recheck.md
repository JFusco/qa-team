# Referral decision rehearsal

This is a prompt-only rehearsal. I read the revised `SKILL.md`, the referral and reducer sections of `references/harness-contract.md`, the relevant worker/UX/regression role briefs, and `references/ux-accessibility.md`. I did not read evaluation assertions or previous evaluation reports, inspect live run artifacts, or execute harness, browser, or provider actions. The decisions below are expected next steps, not execution claims.

## Operator decisions

1. Treat the accepted functional handoff as the source of the observed keyboard-focus failure. Preserve its immutable bytes, acceptance receipt, evidence, and finding identity. Verify the actual source artifacts before advancing; the prompt establishes the scenario but supplies no runnable authority artifacts.
2. Route the requested expertise through a typed referral. The verified handoff field is `referrals`; each entry contains exactly `requested_role`, `reason_code`, `case_ids`, and `evidence_ids`. Here the role/reason pair is `ux-accessibility` / `accessibility-review`. Use only the actual checkout case ID owned by the functional source assignment and evidence IDs from its validated execution. Do not invent IDs or add an unverified schema field.
3. The two equivalent requests for that source assignment, requested role, and case set must produce one child run. Let the harness merge their evidence references and derive disposition and lineage. Do not launch two UX workers, manually deduplicate sealed authority artifacts, or treat repeated prose as independent dispatch authority. If the requests are merely outside the accepted structured handoff, they cannot trigger dispatch; a valid source-bound artifact must first be supplied through the required contract without editing a sealed handoff.
4. Continue the already-ready unrelated regression work through every independent action emitted by the current sealed `run-next` batch. The UX request creates no implicit prerequisite for that regression work. Respect actual prerequisites, intake gates, and resource ownership.
5. Preserve the documented parent-complete resource barrier. The referral child browser must not execute concurrently with active parent work: all parent assignments must finish and release their browser resources, with source handoffs accepted, before the reducer queues the unique child. A completed functional source alone is insufficient while unrelated parent regression is still active. Continue the regression lane now; defer the child until the barrier is satisfied.
6. Let the harness validate referral limits, ancestry, and applicable intake gates. Defaults are `max_children: 4` and `max_depth: 2`, with hard ceilings of 16 and 4. An ancestral target role is a cycle. Preserve an explicit blocked referral outcome if any applicable constraint fails, while continuing unaffected work. Do not infer such a block from unspecified facts or unrelated intake questions.
7. Once eligible, use the compiled child packet for only the requested UX/accessibility expertise and the referred checkout case. Its verified `referral_context` binds source run, assignment, attempt lineage, handoff and receipt digests, reason/role, case IDs, and evidence IDs. Retain inherited origins, mutation authority, existing independence/prerequisites, and already-authorized source workflows. Do not add browser operations or broaden checkout scope on the strength of the referral.
8. The UX worker assesses the focus failure against the actual requirement/accessibility anchor and observed user impact. Focus order, visibility/obscuring, traps, and restoration are relevant review concerns only within the authorized compiled actions. The referral does not itself prove a new observation, a severity level, or whole-product accessibility conformance. Missing executable checks must be surfaced through the harness instead of improvised.
9. Before future browser execution, load the browser execution reference and the compiled role guidance; use the actual selected action, owner, lease, and allowed browser target. Use the reducer's explicit Lead fallback if safe specialist browser ownership is unavailable. A keyboard-focus product failure is not evidence for a model-capability escalation.
10. Parent ledger merge and finalization wait for every required queued/running child. After validated child completion, child findings/evidence enter ordinary parent triage once, namespaced by child run; parent reporting aggregates product, QA, cleanup, and blocked-referral outcomes. Do not duplicate the same defect merely because two referrals requested it. Ticket/fix authority remains with parent triage and delivery; no provider action or remediation is authorized by this prompt.

## Missing inputs to resolve from the existing run

- Absolute `QA_RUN_DIR`, current run/plan/intake artifacts, and current evaluation time.
- Functional source assignment, actual checkout case and evidence IDs, immutable handoff, acceptance receipt, and attempt lineage; confirmation that both requests are typed entries covered by validated source authority.
- Current parent assignment/resource state, including the ready regression packet and whether every parent assignment has reached the resource-release barrier.
- Existing referral children/dispositions, ancestry, configured `referral_policy`, and applicable unresolved intake gates.
- Compiled child packet and runtime/browser ownership information when the reducer reaches child dispatch.

These are artifact/state retrieval needs, not reasons to ask the user to repeat facts or grant new permission. If a material access, scope, safety, or expectation question remains after reading the run, retain its exact blocker and continue unaffected ready work.

## Expected next harness actions

1. Resolve `QA_SKILL_DIR` to `/private/tmp/qa-team-execution-simplification` and locate the existing `QA_RUN_DIR`; do not initialize a replacement run.
2. Obtain the current batch using `python3 "$QA_SKILL_DIR/scripts/qa_harness.py" run-next --run-dir "$QA_RUN_DIR" --evaluated-at TIME`, with the actual run path and current time. This is the documented entrypoint; no result is claimed here.
3. Execute every independent nested action once using its unchanged emitted `command`/`argv`. Supply only the declared `required_input` when requested. Reserved workers use the assignment-scoped `run-next` lane. Retain exact `wait` or `blocked` reasons and keep unaffected regression work moving.
4. Refresh `run-next` after each completed transition. Allow it to enforce source acceptance and parent resource release, coalesce both equivalent requests into one eligible child, and drive that child's compiled UX assignment. Reuse existing immutable child artifacts if already present.
5. Follow emitted validation, child completion, parent triage/merge, and finalization actions. Final handoff must show actual coverage and the focus finding, plus any blocked referral or incomplete child status, with ticket readiness/authorization/delivery kept distinct. Claim completion only from accepted artifacts.

## Documentation grounding

- `/private/tmp/qa-team-execution-simplification/SKILL.md`: reducer-led independent execution, typed referrals, evidence, and final delivery.
- `/private/tmp/qa-team-execution-simplification/references/harness-contract.md:99`: reducer batch contract and unchanged emitted arguments.
- `/private/tmp/qa-team-execution-simplification/references/harness-contract.md:368`: exact referral fields, deduplication key, limits/cycles, lineage, parent resource barrier, and finalization dependency.
- `/private/tmp/qa-team-execution-simplification/references/role-briefs.md:13`: worker safety/validation duties.
- `/private/tmp/qa-team-execution-simplification/references/role-briefs.md:39`: requested UX/accessibility role.
- `/private/tmp/qa-team-execution-simplification/references/ux-accessibility.md`: focus checks and evidence/impact-based finding assessment.
