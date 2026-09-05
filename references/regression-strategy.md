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

## Use cross-run memory as a risk signal

When the Lead has explicitly configured `QA_MEMORY_DIR` and a matching namespace, it may query, retrieve, and bind a bounded memory selection before agent packets are generated. The first release retains only sealed metadata and structured console observations for workflows, validated defects, flaky paths, regression edges, and known console noise. It does not retain screenshot or video blobs and performs no pixel comparison.

Memory is evidence-backed history, not a current requirement or test result. Use matching records to add or prioritize coverage, choose historically fragile transitions, and explain why modules are tested together. Never use memory to skip current checkpoints, convert an unknown expectation into a defect oracle, inherit ticket or mutation authority, or count a prior pass as current coverage. A future run still needs fresh browser, console, and network evidence.

Accept only records bound to the current namespace and compatible application, environment class, optional tenant, workflow/case identity, variants, and relevant browser context. Treat expired, revoked, incompatible, or conflicting records as stale. A remembered ticket state never replaces the current exact-key tracker search, and an empirical regression edge is correlation for risk planning rather than proof of a shared root cause.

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
