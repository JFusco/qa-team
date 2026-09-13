---
title: Sealed memory validation cache
date: 2026-09-13
topics: [qa-team-architecture]
---

# Sealed memory validation cache

A fresh related-workflow benchmark showed that delivered learning saved one native browser discovery call in each of three pairs, but learning-enabled runs still took about 9–10 seconds longer. Profiling equivalent completed runs isolated the harness cost: one learning-enabled `run-next` validated the same sealed memory-results artifacts 18 times, driving 1.62 million function calls and 1.855 seconds of profiled execution versus 312,000 calls and 0.993 seconds with learning off.

Public memory-artifact validation now reuses a successful result within one process only when the artifact kind, rederived sealed content digest, and digest of the complete validation context all match. Every call still recomputes and verifies the artifact seal before consulting the cache. The cache stores only digest keys, clears at 256 entries, and never replaces catalog locking, compare-and-swap mutation checks, canonical file validation, or cross-process validation.

The same completed learning-enabled `run-next` profile fell to 634,000 calls and 1.127 seconds after the change. Deep memory validation fell from 0.607 to 0.113 seconds. The benchmark must be rerun from a fresh workspace before claiming an end-to-end wall-time benefit.

Adversarial tests prove that a cached artifact with changed bytes still fails its seal and that a changed namespace context cannot reuse prior validation. Focused memory and orchestration suites passed 40 tests.

Tracked by [JFusco/qa-team#63](https://github.com/JFusco/qa-team/issues/63).
