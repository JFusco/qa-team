# Regression Strategy

The regression tester provides an independent signal, not merely a replay of defects found by another specialist.

## Build the risk map

Use the requested scope plus available diffs, release notes, dependency information, prior defects, explicitly bound cross-run memory, and observed runtime behavior. Do not require code access when the assignment is black-box QA.

Map risk across:

- changed or requested surfaces;
- shared components, navigation, authentication, permissions, data models, storage, and API contracts;
- upstream setup and downstream consumers;
- irreversible or high-value operations;
- supported roles, flags, browsers, viewports, and data boundaries;
- previous defect clusters and historically fragile transitions when evidence exists.

Assign more coverage where impact and likelihood are high. State assumptions instead of claiming complete regression.

## Use harness-delivered learning as a risk signal

Do not query, choose, copy, or summarize prior-run memory in prose. When `.qa/config.json` enables learning, `mapper-packet` and `agent-packets` deterministically query the configured namespace, qualify records, bind them to exact cases, compact the physical packets, and persist the delivery index. A specialist may use only the records and case bindings in its sealed packet. When learning is off, `learning/session.json` records the exact disabled reason and the rest of QA proceeds unchanged.

Memory is evidence-backed history, not a current requirement or test result. Use matching records to add or prioritize coverage, choose historically fragile transitions, and explain why modules are tested together. Never use memory to skip current checkpoints, convert an unknown expectation into a defect oracle, inherit ticket or mutation authority, or count a prior pass as current coverage. A future run still needs fresh browser, console, and network evidence.

Qualification is a harness decision. Exact finding, case, checkpoint, action, workflow, scope, or state selectors qualify. Module, route, or term selectors require corroborating context. Browser or persona alone may support Mapper fallback but never specialist delivery. Expired, revoked, incompatible, weak, count-omitted, and byte-omitted records remain machine-visible exclusions. A remembered ticket state never replaces the current exact-key tracker search, and an empirical regression edge is correlation for risk planning rather than proof of a shared root cause.

The plan's risk coverage is executable data. Every workflow step carries typed operations, and each regression packet carries their sealed `execution_queue`. Execute only the next `run-next.execution_action` after its exact `browser-call-start --action-id ...` command succeeds; return structured `observed` predicate/value data. A narrative charter may explain why coverage exists, but it cannot select a locator, value, mutation, timeout, expected result, or operation order.

For every delivered binding, let the no-input feedback reducer selected by `run-next` derive the row. A structurally exact workflow effect proves its compiled case/action/checkpoint targets before it can become `applied/focused-retest`; an exact known-console annotation can become `applied/annotation-only`. Otherwise an executed binding is `consulted-no-change/none`, and an unexecuted binding is `not-exercised/none`. Validation plus attempt/checkpoint/evidence witnesses come from the delivered record, receipt-bound browser results, and typed ledger evidence. A specialist or Lead never supplies delivery, use, impact, validation, or witness state in prose or an input file.

Knowledge order is also harness-derived. An assignment depends on every strictly higher-risk assignment sharing a scope; same-risk and cross-scope assignments remain parallel, independently of resource locks. Dependent work cannot start until the harness verifies every predecessor receipt and materializes the exact peer supplement. A clean predecessor produces a sealed zero-insight supplement with complete predecessor proof. Same-run peer mediation still operates when cross-run memory is off, without reading or mutating a catalog. Free-form agent memory is not an execution input.

## Choose the coverage tier

- **Smoke:** launch/sign-in if relevant, navigation, one critical success path, core persistence, and console/network health.
- **Targeted regression:** the changed or named module plus affected states, variants, shared components, and known defect paths.
- **Adjacent integration:** upstream/downstream modules, cross-module data propagation, permissions, navigation, and recovery.
- **Broad workflow regression:** all critical paths across the named workflow or release, representative variants, and cross-cutting concerns.

For one module, emphasize its state machine and shared dependencies. For several modules, explicitly test handoffs and consistency at each boundary. For an end-to-end workflow, keep one tester on the stateful journey from setup through persistence and cleanup rather than splitting stages across agents.

## Regression charters

At minimum, consider:

- previous happy paths still complete and persist correctly;
- validation and error recovery do not corrupt or discard valid state;
- roles and permissions neither over-grant nor unexpectedly block access;
- refresh, back/forward, deep link, cancellation, and retry preserve coherent state;
- form and wizard gates prevent invalid progression without discarding valid input, and conditional branches preserve coherent state across back, forward, interruption, and resume;
- duplicate or rapid actions do not create duplicate mutations or stale UI;
- shared UI changes remain usable at responsive boundaries and with keyboard input;
- console/network behavior has no new exceptions, failed calls, races, or unexpected requests;
- cross-module values, status, and navigation remain synchronized.
- every planned workflow checkpoint was actually reached or is explicitly blocked/not-run; a final success screen does not prove the intermediate journey.

Record each matrix row as `pass`, `fail`, `blocked`, `not-run`, or `needs-product-decision`. Never convert blocked or unexecuted coverage into a pass.

## Fix verification

When a fix build exists:

1. Re-run the original reproduction in a clean session.
2. Observe every acceptance criterion, including affected roles, states, and viewports.
3. Compare console and network behavior with pre-fix evidence.
4. Exercise adjacent states, shared components, navigation/persistence, and failure recovery.
5. Run the critical-path smoke suite for affected modules.

Mark verified only when all acceptance criteria pass. Otherwise return fresh evidence and the failed criterion; do not close or reopen a ticket unless the user explicitly authorized that action.
