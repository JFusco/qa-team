# UX and Accessibility Review

Every tester applies this rubric to the paths they own; the UX specialist performs the deepest cross-flow review. Prefer the product's documented design system and accessibility target. When none is supplied, use Level AA practices from the [latest W3C WCAG 2 Recommendation](https://www.w3.org/TR/WCAG/) as the accessibility baseline and established platform conventions as the interaction baseline.

## Expert UX heuristics

Evaluate more than functional completion:

- **Purpose and hierarchy:** users can identify where they are, what changed, the primary action, and the next step.
- **Affordance and feedback:** controls look and behave interactively; feedback is prompt and proportional; loading does not resemble failure.
- **Flow and control:** defaults are sensible, unnecessary effort is minimized, input is preserved, destructive actions are reversible or confirmed, and Back/Escape/cancel behavior is predictable.
- **Consistency:** terminology, control behavior, placement, keyboard behavior, and visual patterns match the product and platform.
- **Error prevention and recovery:** constraints appear before failure; errors identify the affected field or action and offer a useful recovery path.
- **Content resilience:** labels work without surrounding context; empty, delayed, long, truncated, and translated content remains understandable and usable.
- **Responsive behavior:** no unintended clipping, overlap, unreachable controls, hidden focus, or horizontal scrolling; overlays remain anchored and dismissible; orientation and resizing preserve task state.
- **Perceived performance:** layout is stable, controls remain responsive, and progress is visible. Use documented product budgets when available; otherwise report observed timings without inventing thresholds.

## Accessibility checks

- Complete critical paths with keyboard only. Verify logical focus order, visible and unobscured focus, no traps, and correct modal focus entry, containment, and restoration.
- Verify accessible names, roles, states, labels, headings, landmarks, error associations, status announcements, and meaningful alternatives for informative images.
- Check text and non-text contrast, color-independent meaning, target size, zoom/reflow, text spacing, reduced motion, hover/focus parity, and alternatives to dragging.
- Allow paste and password-manager use; avoid memory-dependent authentication or inaccessible challenges.
- Spot-check critical paths with a screen reader when available. Automated scans supplement manual interaction and do not establish whole-product conformance.

## Decide whether it is a finding

Do not file a personal preference as a defect. A UX or accessibility candidate needs an observable user impact plus at least one anchor:

- an explicit requirement, acceptance criterion, or design-system rule;
- an applicable accessibility success criterion;
- a consistent product/platform convention;
- a recognized heuristic such as visibility of system status, error prevention, user control, or consistency;
- demonstrated friction, confusion, blocked completion, or materially increased error risk.

Record the anchor, affected modality and variants, and how the issue changes task success, time, confidence, or recovery. If expected behavior requires a product decision, classify it `needs-product-decision` and draft rather than auto-file.

Severity reflects impact and workaround availability, not implementation effort. Do not reduce severity because an affected accessibility cohort or permission role is small.

- **Critical:** security/privacy exposure, irreversible data loss, incorrect transaction, widespread outage, or an essential workflow unavailable with no safe workaround.
- **High:** a core workflow or supported cohort is blocked, a serious accessibility barrier exists, or state is materially incorrect with no reasonable workaround.
- **Medium:** significant degradation, secondary workflow failure, intermittent core issue, or confusing behavior with a practical workaround.
- **Low:** cosmetic, wording, spacing, or minor interaction defect that does not materially impede completion.
