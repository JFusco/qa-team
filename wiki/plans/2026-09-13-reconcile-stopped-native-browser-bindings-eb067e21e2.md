---
status: "implemented"
executed: true
evidence: ["JFusco/qa-team#54; scripts/tests/unit/test_browser_binding_cli.py; scripts/tests/browser/test_execution_simplification_e2e.py"]
source_tool: "repository"
source: "/private/tmp/qa-native-host-fix/cancelled-binding-plan.md"
topics: ["native-browser-observation"]
digest: "eb067e21e21c0113c577784094f268463cb925bbc1d88741fb8bd7b1019b84b9"
---

# Reconcile stopped native browser bindings

1. Extend the public browser-binding revocation command to accept a provider-confirmed `run-cancelled` receipt.
2. Preserve the stopped assignment as a terminal blocked lane with evidence-linked cancellation provenance.
3. Reject stale lane authority and cancellation while a browser call remains unresolved.
4. Repair the browser lifecycle regression so it follows the reducer's released state before requesting the handoff action.
5. Document and validate the behavior, then run the full quality gate.
