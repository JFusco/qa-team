---
status: "implemented"
executed: true
evidence: ["GitHub issue #114; .github/workflows/release.yml; scripts/tests/unit/test_delivery_gates.py; focused unittest passed"]
source_tool: "repository"
source: "/private/tmp/qa-team-release-merge-classifier-plan.md"
topics: ["qa-team-architecture"]
digest: "7761adb677e5d8eb92e4e92b7b42768f48386a701919d890c45b9ca9d252389c"
---

# Repair release classification for merge commits

1. Replace the empty merge-commit `git diff-tree` classification with an exact first-parent diff while preserving wiki-only exclusions and tested-revision safeguards.
2. Add deterministic temporary-repository coverage proving substantive merge commits release and wiki-only merge commits do not.
3. Run focused and full verification, deliver through issue #114, and verify the real post-merge release notes.
