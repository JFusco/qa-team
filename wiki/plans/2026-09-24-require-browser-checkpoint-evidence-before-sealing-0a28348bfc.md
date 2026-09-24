---
status: "implemented"
executed: true
evidence: ["https://github.com/JFusco/qa-team/issues/94", "scripts/qa_harness_lib/orchestration/browser_completion.py; 28 focused completion, CLI, recovery, and finalization tests passed"]
source_tool: "codex"
source: "codex:01a0d52e-345c-7450-a85b-bab0f5944162"
topics: ["native-browser-observation"]
digest: "0a28348bfc56543786ab7e5965f63d3c08265edac898ad7b24a9e6ec883e375f"
---

# Require browser checkpoint evidence before sealing

Implement JFusco/qa-team#94 with surgical changes. The user narrowed the original plan to avoid new schemas, run-next fields, or recovery mechanisms.

- Validate evidence IDs before canonical completion seals an after-sidecar or advances a lane. Require nonempty evidence for every compiled checkpoint except accessibility readiness, including interrupted results.
- Enforce the same condition in paired before/after validation. Keep downstream handoff projection and exact evidence matching unchanged.
- Test direct and CLI rejection without state/sidecar changes, correction of the same open call, readiness compatibility, and Lead-owned completion through handoff, merge, and finalization. Update only checkpoint fixtures that need evidence.
- Document actual sanitized observations, stable evidence IDs, and matching handoff evidence records. Do not invent evidence or modify the preserved QA Operations run.
- Verify the full QA Team suite, Python checks, Graphify freshness, and wiki integrity. Track the work with the labeled GitHub issue and branch codex/94-browser-checkpoint-evidence.
