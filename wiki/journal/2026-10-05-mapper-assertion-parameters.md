---
title: Mapper assertion parameter contracts
date: 2026-10-05
topics: [mapper-discovery]
plans: [2026-10-05-bind-mapper-actions-to-native-parameter-shapes-b9ab4adabd.md]
issue: 'https://github.com/jfusco/qa-team/issues/131'
issues: ['https://github.com/jfusco/qa-team/issues/131']
---

# Mapper assertion parameter contracts

[JFusco/qa-team#131](https://github.com/JFusco/qa-team/issues/131) corrects NEW-PORTFOLIO-001 in the nested author schema. A stopped v5.0.1 portfolio pilot supplied two assertions with empty parameters. Native validation rejected the first missing `value` before Mapper acceptance, planning or QA execution. Both requested cases remain not run, and whole-run cleanup remains pending. The saved draft, discovery receipts and historical evidence remain unchanged.

The author schema now binds `assert-text` and `assert-value` to a required string `parameters.value`. Observed-link `click` requires a string `parameters.destination`; the other managed read-only actions require empty parameters. Existing target and expected schemas remain equivalent, and native authorization, validation, lineage, cleanup and discovery limits retain their existing behavior.

Mapper instructions show matching parameter and expected values. Text assertions compare text; value assertions compare the control's actual value, which can differ from its displayed option label. Explicitly supplied expectations remain independent of observations.

Controlled native fixtures accept and preserve text/value assertions through accepted results and the separate planning template. Six denial cases cover missing, mismatched and non-string assertion parameters without browser attachment or native continuation. The public action/parameter schema contract test fails against the exact released v5.0.1 schema and passes against this correction. The focused suite passed 22 tests; the initial invocation without the target `PYTHONPATH` failed at import and its receipt is retained externally.

The [executed correction plan](../plans/2026-10-05-bind-mapper-actions-to-native-parameter-shapes-b9ab4adabd.md) records this bounded change. Full local CI, release preflight and independent review were pending at documentation freeze. Their final receipts are recorded in the external implementation handoff. These fixtures do not establish provider acceptance or completed live QA. Native release, consumer pin adoption and any paid retry remain separate stages.
