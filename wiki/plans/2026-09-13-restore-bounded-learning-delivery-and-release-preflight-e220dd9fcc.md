---
status: "implemented"
executed: true
evidence: ["JFusco/qa-team#57; JFusco/qa-team#58; 137 memory tests; release preflight self-test"]
source_tool: "repository"
source: "/private/tmp/qa-memory-release-plan.md"
topics: ["qa-team-architecture"]
digest: "e220dd9fccab4af37a3ea1ad33056427d07e99aff06c369d5601b4acd5c9921d"
---

# Restore bounded learning delivery and release preflight

1. Reproduce the live-catalog learning starvation under the unchanged 24 KiB limit.
2. Add a deterministic sealed delivery projection that retains current aggregate guidance, latest evidence, and complete source-run lineage while leaving catalog records unchanged.
3. Verify retrieval, selection, packets, feedback, tamper rejection, deterministic projection, and full source lineage with unit tests.
4. Reproduce the main-branch Release failure and correct the breaking-footer policy so valid `!` subjects pass while unmarked breaking bodies still fail.
5. Document both defects and run the full repository gate before delivery.
