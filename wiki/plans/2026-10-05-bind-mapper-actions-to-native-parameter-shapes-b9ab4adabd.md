---
status: "implemented"
executed: true
evidence: ["scripts/schemas/mapper-draft.v16.json", "scripts/tests/unit/test_mapper_discovery.py", "/tmp/mapper-assertion-parameters-focused.log"]
source_tool: "codex"
source: "/Users/joe.fusco/.codex/review-inputs/mapper-assertion-parameters-20261005/correction-plan.md"
topics: ["mapper-discovery"]
digest: "b9ab4adabddc5b59dbbf62f459f2a3ef211f7c55f404ede793b9ca91591bd83f"
---

# Bind Mapper actions to native parameter shapes

Implement JFusco/qa-team#131 / NEW-PORTFOLIO-001 in the clean native worktree `codex/131-mapper-assertion-params`, based on exact v5.0.1 commit `4eb81546dc646c7925d27c36a93e0e37d3d995ce`.

1. Reproduce the advertised schema gap with a public action/parameter contract test, paired with native missing, mismatched and non-string assertion denial. Preserve the failing receipt.
2. Replace the independent execution action/parameter union with closed action branches: string value for text/value assertions, string destination for observed-link click, and empty parameters for the remaining managed read-only actions. Keep all other execution fields equivalent.
3. Document matching assertion parameter/expected examples. Explain text versus actual control values and keep supplied expectations independent of observations. Protect accepted assertions and template propagation using controlled native fixtures.
4. Run the focused Mapper suite, native `verify:ci`, release preflight and its selftest. Record actual receipts and limitations. Archive this plan, append the Mapper topic and a dated journal, regenerate the wiki graph, and check the final scope and hashes.

Do not modify saved runs, historical reviews, consumer pins, dependencies, learning policy or provider routing. Do not commit, publish, run live browser/provider calls or retry paid work. Independent review and ordinary delivery follow this implementation stage.
