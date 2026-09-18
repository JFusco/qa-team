---
status: "implemented"
executed: true
evidence: ["QA Team verify:ci passed 776 tests and package/wiki validation; connected QA Operations mapper retained the usable workflow under the default byte cap"]
source_tool: "repository"
source: "/private/tmp/qa-team-workflow-recall-byte-cap-plan.md"
topics: ["workflow-reuse-and-effort"]
digest: "e547a9b35d8950c06d3005e54c364f3ec1fb8e24512073f73ad0eecf3a12d65b"
---

# Preserve usable workflow recall under byte caps

1. Reproduce the connected QA Operations pilot case where two eligible workflow records exceed the bounded mapper result size and the current eviction order returns no recipe.
2. Keep projection and relevance ordering unchanged when a selected record can fit by itself. When an eligible record cannot fit alone, omit that oversized record before lower-ranked records that do fit.
3. Add a deterministic regression test with one newer oversized workflow and one older usable workflow.
4. Run the memory retrieval suite, the full QA Team verification gate, and the live QA Operations mapper query against the exact resulting runtime.
5. Record the behavior in the workflow-reuse topic and delivery journal, then publish the QA Team change before updating QA Operations' runtime pin.
