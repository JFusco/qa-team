---
date: 2026-09-25
topics: [graph-wiki-subsystem]
plans: [2026-09-26-reduce-actions-usage-and-recover-wiki-synchronization-a7e32708e7.md]
issue: "https://github.com/jfusco/qa-team/issues/96"
pr: https://github.com/JFusco/qa-team/pull/97
issues: ["https://github.com/jfusco/qa-team/issues/96"]
---
# Reduce Actions work and add wiki recovery

Hosted merge testing showed that API authentication did not configure Git after checkout. Both wiki bot workflows now give `actions/checkout` the validated `PR_BOT_TOKEN`, so review branches can be pushed without expanding workflow permissions.

Weekly maintenance replaces the daily wiki schedule and adds dependency-free batch replay with REST review-PR updates. The Quality workflow combines static, unit, and integration checks into one core job, retains the browser lane and final gate, and uses lightweight validation for drafts and true wiki-only changes. Strict frontmatter validation now covers every wiki page.
