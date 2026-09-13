---
status: "implemented"
executed: true
evidence: ["Implementation b2172485402cfcb533b9b86fff3ea9dd80d9ae01; 744 full native tests plus added Chromium product-mismatch regression; connected measurement and correctness review in wiki/evidence."]
source_tool: "codex"
source: "Codex task: partial reuse correctness and effort follow-up"
topics: ["workflow-reuse-and-effort"]
digest: "88b66c5cff0bfbe96967592a44b854fe7c205f618ae11ba12c948965002497bd"
---

# Reduce partial workflow reuse overhead

Reuse JFusco/qa-team#70 and create JFusco/qa-operations#23; branch both repositories from current origin/main before implementation. Preserve the installed runtime and existing work through isolated worktrees.

Profile the recorded connected workload and eliminate repeated deterministic validation work without caching permissions, freshness, mutable state or browser evidence. Begin with bounded content-addressed sanitization reuse; test changed, malformed and adversarial inputs, memory bounds and original diagnostic paths. Investigate measured repeated work, but do not treat faster timing as a requirement that can override correctness. Report any remaining overhead and inconclusive or negative timing honestly; do not keep tuning merely to force a favorable result.

Keep all current requested actions, native receipts and coverage. Verify with the existing connected JFusco QA Operations project, existing approved learning catalog and dedicated authenticated browser. Preserve policies, data, budgets and source catalog. Run fixed exact and related comparisons, retain failed pilots and all final observations, and separate model/command/native costs from whole-run elapsed.

Update the Operations runtime pin to the verified native implementation, document comparative evidence and limitations in both wikis, archive this plan, and refresh/check repository graphs. Run the required tests and CI, publish and merge the authorized PRs only with green checks on their actual heads, then verify merge-revision Actions and wiki-sync events.

The user clarified during execution that savings are a hypothesis to check, not a blanket demand for speed. Add explicit correctness acceptance criteria, fresh-product-mismatch regression coverage, paired timing variation and failure accounting. Separate the connected exact/partial experiment from deterministic stale/scope/tamper/fallback checks and state unmeasured workload dimensions.
