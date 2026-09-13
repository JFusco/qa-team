---
title: Native browser observation waits
plans: [2026-09-13-wait-for-native-browser-observations-after-one-action-c657deb670.md]
topics: [native-browser-observation]
issue: "https://github.com/jfusco/qa-team/issues/53"
issues: ["https://github.com/jfusco/qa-team/issues/53", "https://github.com/jfusco/qa-team/issues/54", "https://github.com/jfusco/qa-team/issues/55"]
---
# Native browser observation waits

A real connected QA Operations run reached the dedicated CDP host, completed readiness and navigation, then stopped after clicking Open project. The native receipt honestly recorded `/projects` while Next.js was still transitioning to its detail route. This was a host timing defect, not proof of a product failure or a passed run.

The host now executes the typed action once and polls only its read-only predicate until the original deadline. Every poll retains exact browser target and origin checks. Console and network observations span the whole operation. Timeouts preserve actual observed mismatches; initial unreadable targets and lost scope still fail. No binding, reducer, call receipt, or finalization authority changed.

A real Chromium regression failed before the fix (`/` observed instead of `/settled`) and passes afterward with an exact-once click counter. The initial 555-unit-test gate and all seven host browser tests pass, including bounded mismatch, wrong endpoint, wrong target, and origin restrictions. The fixture now honors an explicit `PLAYWRIGHT_BROWSERS_PATH` so it can reuse installed pinned browsers.

The change was prepared in an isolated checkout for [QA Operations issue 6](https://github.com/JFusco/qa-operations/issues/6). The caller must pin the resulting exact Git objects and start a fresh run; the stopped attempt is preserved unchanged as execution evidence.

A second live check exposed a post-release return bug: after four matching browser calls and a confirmed native release, the queue asked the reducer to select the completed lane again and exited 3. The executor now returns `released` immediately after release confirmation. A full real browser lifecycle regression reproduces the previous failure and verifies three exact call receipts, a completed lane, and no remaining binding or open call. The additional executed plan is [Return the native browser lane release](../plans/2026-09-13-return-the-native-browser-lane-release-50d290186c.md).
