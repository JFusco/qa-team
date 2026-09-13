---
title: Bounded learning delivery and release preflight repair
plans: [2026-09-13-restore-bounded-learning-delivery-and-release-preflight-e220dd9fcc.md]
topics: [qa-team-architecture]
---
# Bounded learning delivery and release preflight repair

The distinct-scenario QA Operations benchmark exposed a delivery-starvation defect. Two active workflow records matched Mapper recall, but their accumulated observation histories made each record larger than the 24 KiB query budget. Retrieval omitted both records, so the read-only trials paid recall overhead without transferring any learning.

Retrieval now compacts oversized multi-observation records before dropping an eligible match. The sealed delivery projection retains the exact current aggregate payload, selectors, confidence, observation bounds, latest evidence-bearing observation, complete source-run IDs, the full source-observation digest, and the original catalog-record digest. The catalog remains unchanged. Ranking uses the full source-run count, and Mapper receipts, specialist feedback, final learning summaries, and cross-role traces preserve the complete source lineage. The frozen live catalog that previously delivered zero of two eligible records now delivers its strongest record in 15,958 bytes under the unchanged cap.

Unit coverage grows a record beyond 24 KiB and verifies deterministic retrieval, packet delivery, feedback binding, source lineage, tamper rejection, and unchanged catalog authority. The broader memory suite passes 137 tests.

The main-branch Release run also exposed an independent policy-check bug. The preflight rejected commit `028126a1ae36` even though its `feat(ticketing)!:` subject correctly marked the `BREAKING CHANGE:` footer. The check now rejects a breaking footer only when the subject lacks a valid breaking marker. The exact failed commit range and the release-policy self-tests pass with that correction.

Tracked defects: [JFusco/qa-team#57](https://github.com/JFusco/qa-team/issues/57) and [JFusco/qa-team#58](https://github.com/JFusco/qa-team/issues/58).
