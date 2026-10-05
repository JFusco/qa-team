---
title: Explain every Mapper disposition before native apply
topics: [mapper-discovery]
plans: [2026-10-04-align-mapper-author-reasons-with-native-validation-37a80c2061.md]
issue: 'https://github.com/jfusco/qa-team/issues/128'
issues: ['https://github.com/jfusco/qa-team/issues/128']
---

# Explain every Mapper disposition before native apply

Implemented the author-contract repair for [JFusco/qa-team#128](https://github.com/JFusco/qa-team/issues/128), accepted as NEW-LIVE-001 in a separate Codex Sol 6.1 `xhigh` live handoff review. The closed Mapper draft schema now requires at least one reason. Its description and Mapper instructions require a genuine explanation for choosing probe, complete or blocked, grounded in supplied context.

The stopped v5.0.0 live attempt produced a constrained probe with empty reasons after a valid sealed seed receipt. Native apply rejected that author/native mismatch before another round or accepted result. The saved draft, observations and stopped attempt remain diagnostic evidence; this repair does not fill its reasons, replay it or establish QA completion.

All native reasons, authority, operation, result and stop guards remain unchanged. The three-round cap and the final-round stop semantics remain unchanged. Controlled native tests cover an explained probe that writes only receipt-bound next actions without attachment, and empty-reason denial for every disposition while preserving existing evidence. Completion and blocked/limit-stop tests preserve authored reasons and unknowns; accepted-result and stop validators continue rejecting empty reasons. All 19 focused Mapper discovery tests passed.

The [current official structured-output documentation](https://developers.openai.com/api/docs/guides/structured-outputs) supports `minItems` for base-model arrays and excludes it for fine-tuned models. That compatibility source is separate from schema semantics, pinned consumer transport and actual provider acceptance. Independent repair recheck, coordinated release/pin adoption and any separately authorized fresh live attempt remain pending. The executed plan archive is partial because those later stages are outstanding.
