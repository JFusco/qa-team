---
status: "implemented"
executed: true
evidence: ["Focused local tests for referral evidence, model policy, escalation, takeover and remediation"]
source_tool: "codex"
source: "JFusco/qa-team#165"
topics: ["qa-team-architecture"]
digest: "f729b89728d01c0a29e6ec8bd8544ba0750a1d867a4c5ef188f063b29874c126"
---

# Bind referrals, retries and model records

Suggested title `fix(qa): bind referrals and model requests`

### Referral evidence

- [ ] In `execution/handoff.py` collect each validated execution's own evidence IDs by case, unioning validated attempts for the same case where permitted. Preserve the aggregate set needed by findings and cleanup. Pass the case mapping into `planning/referral_contract.py` and update its direct callers and tests.
- [ ] Require each referral's cited IDs to belong to the requested cases and intersect each requested case's own evidence. Exclude cleanup-only and unrelated evidence. Validate each request before deduplication, specialist receipt generation and Lead acceptance. Apply the rule on current handoff revalidation while preserving historical reads.
- [ ] Keep the wire shape, role and reason checks, authoritative assignment resolution on takeover, child scope, deduplication, replay, ancestry limits and ledger overlays in `orchestration/referrals.py`. Keep peer insights advisory.

### Model requests and retry boundaries

- [ ] Keep the existing role defaults in `planning/model_policy.py` and shared constants. Lead, Fixer and regression author use `gpt-6-sol` Medium. Mapper, functional, regression, UX/accessibility, CMS authoring and independent retest use `gpt-6-luna` High. Regression author remains a policy entry. Map `retest` to the `independent-retest` receiving role.
- [ ] Preserve the existing `qa-model-retry/v1` managed record for stopped eligible routine attempts. It records a proposed Sol Medium retry and retained usage. It cannot dispatch, change a plan, grant execution authority, replace a packet or transfer ownership. Keep the tested external quality-retry contract in the scope of the approved plan. No post-ownership replacement transition is introduced.
- [ ] Express the following eligibility in policy guidance, CLI behavior and tests. The first two reason columns apply only to genuine delegated rejection before execution. The final column applies only after an attempt has stopped for inadequate results.

| Role | `model-unavailable` | `model-not-supported` | `insufficient-results` |
| --- | --- | --- | --- |
| Mapper | Managed record only | Managed record only | Managed record only |
| Functional | Capability transition | Capability transition | Managed record only |
| Regression | Capability transition | Capability transition | Managed record only |
| UX/accessibility | Capability transition | Capability transition | Managed record only |
| CMS authoring | Capability transition | Capability transition | Managed record only |
| Independent retest | Reject | Reject | Reject |
| Lead, Fixer, regression author | Reject | Reject | Reject |

- [ ] For managed records retain the original identity, distinct replacement identity, stopped attempt, scoped grant, evidence, prior retry checks and consumed usage, including unknown values. The external managed runtime owns the complete attempt ledger, current project authorization and budget. Allow at most one retry across reasons for that assignment. Caller-supplied empty history cannot establish global uniqueness. Without verified external authority or a valid receiving contract, stop as blocked or inconclusive. A managed record alone never makes a Sol output acceptable to the native Mapper, specialist or retest consumer.
- [ ] Keep `model-capability-escalate` separate from `model-retry`. Only the former can update an eligible explicit specialist assignment through `planning/escalation.py` and `cli/orchestration_commands.py`. Require existing rejection evidence, current scoped user instruction or Lead policy, unchanged role/cases, fresh identity and no prior escalation. Preserve the fixed routine pre-plan Mapper packet and native discovery result checks. Infrastructure, authentication, browser ownership, tool and access failures never qualify.
- [ ] Before changing canonical assignment authority, check for existing orchestration state, published incompatible packet inventory, setup/bootstrap or immutable plan-bound learning and reuse artifacts. Support transition from a validated explicit assignment before incompatible publication. Fail closed before writing a transition or changed plan if the run cannot accept regenerated artifacts. Preserve the existing run and explain the need for fresh authorized preparation. Never delete prior packets, replace learning evidence or replay actions to make the transition fit. Verify `agent-packets` and `run-next` can load the resulting plan and exact physical inventory. Correct the operating instructions that currently suggest leaving superseded packets in the active inventory.

### Runtime provenance

- [ ] In `planning/model_policy.py` keep the optional record shape and internal observation consistency checks. Have `validate_source_runtime` accept the resolved expected request from its caller. In `execution/handoff.py` and `execution/ledger_sources.py`, resolve assignment and validated takeover authority before comparing `runtime.requested`. Apply equivalent checks in `remediation/workflow.py` and `remediation/retest.py` after their role and identity checks.

| Authorized executor | Required request when runtime is present |
| --- | --- |
| Ordinary specialist | Exact planned Luna High assignment |
| Validly escalated specialist | Exact authorized Sol Medium assignment |
| Fenced Lead takeover | Lead policy request of Sol Medium |
| Fixer | Sol Medium |
| Independent retest | Luna High |

- [ ] Preserve legitimate Lead host-reported values and literal `unreported` independently of the policy request. Keep absent runtime valid. Preserve the distinction between null observations and declarations. Treat all handoff-embedded runtime information, including `evidence_source=runtime`, as self-reported claims. Reject contradictions and never infer actual model, effort, elapsed time or usage from these fields. Keep the ledger's existing attribution fields, report unknowns accurately and retain diagnostic-only telemetry. Preserve v16 reconstruction.
- [ ] Update `SKILL.md`, README, `references/harness-contract.md` and relevant role guidance to agree on receiving paths, grant sources, managed-runtime responsibilities and evidence limits.

### Verification and merge gate

- [ ] Extend referral controls through receipt generation and Lead acceptance. Reject A citing B, a multi-case request missing support for one case, unrelated and cleanup-only evidence, and invalid requests that could be masked by union during deduplication. Accept valid multi-case and takeover cases. Confirm no invalid request creates a child and retain replay and child-ledger controls.
- [ ] Exercise the role/reason matrix through policy, CLI and receiving contracts. Preserve the successful functional quality-record fixture and prove the record cannot change native authority. Reject independent retest with a fresh replacement identity as well as reused identity, missing grants, exhausted attempts, unavailable budget, live originals and infrastructure errors.
- [ ] Test a valid capability transition through regenerated packets, reducer loading, handoff and ledger acceptance. Cover stale packets, existing state and immutable learning or reuse collisions. Verify failed transitions preserve existing authority.
- [ ] Reject a Luna assignment requesting Sol with observed Luna or null. Cover absent, declared, unreported and self-labelled runtime claims, planned and escalated specialists, legitimate Lead takeover with unknown host fields, Fixer and independent retest. Retain PR-head binding, fresh retest evidence and distinct executor requirements.
- [ ] Re-run PR 1 controls and archive reconstruction. Merge only when the supported native receiving paths work, unsupported execution fails closed, managed records remain non-authorizing, and referral and provenance checks agree throughout receipt, ledger and report handling.

**Rollback.** Suspend affected referral or retry paths operationally and revert the scoped PR if necessary. Preserve attempts and consumed usage. Never restore a revoked lease or repeat an uncertain action.
