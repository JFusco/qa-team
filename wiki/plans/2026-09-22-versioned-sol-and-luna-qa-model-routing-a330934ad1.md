---
status: "implemented"
executed: true
evidence: ["scripts/qa_harness_lib/planning/model_policy.py; focused policy/routing tests: 18 passed"]
source_tool: "repository"
source: "/private/tmp/qa-team-platform-plan.md"
topics: ["qa-team-architecture"]
digest: "a330934ad1b552ba4517e923b93c8f1d1aef72f57708c7c86af89a32f20bb0f4"
---

# Versioned Sol and Luna QA model routing

Implement JFusco/qa-team#83 before QA Operations repins its worker. Use a clean current browser contract without backward compatibility. Route Lead/Fixer/authoring to Sol Medium and routine QA/Mapper/retest to Luna High. Expose one bounded retry contract with distinct requested/observed provenance, explicit scoped authorization, retained evidence/usage, and a new executor. Keep independent retesting and native evidence/learning boundaries. Update templates, instructions and tests; run full CI and release preflight, then verify the actual published release before downstream rollout.
