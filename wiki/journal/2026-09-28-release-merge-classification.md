---
topics: [qa-team-architecture]
plans: [2026-09-28-repair-release-classification-for-merge-commits-7761adb677.md]
issue: 'https://github.com/jfusco/qa-team/issues/114'
issues: ['https://github.com/jfusco/qa-team/issues/114']
---

# Release merge classification

Issue [#114](https://github.com/JFusco/qa-team/issues/114) repairs release
eligibility for the merge commits produced by the repository delivery flow. The
former `git diff-tree --first-parent` invocation emitted no changed paths for a
normal merge commit, so Release treated substantive work as wiki-only and
skipped publication after Quality had succeeded.

Release now compares the successful Quality revision directly with its first
parent. That exact diff preserves the existing tested-revision binding and
wiki-only exclusions while exposing the substantive paths introduced by the
merged pull request.

Temporary-repository regression coverage constructs both a substantive merge
and a wiki-only merge. It proves that the first yields its source path and is
release-eligible, while the second yields only its wiki path and remains
ineligible. The focused delivery-gate unit suite passed before full repository
verification.
