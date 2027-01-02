# Lead intake benchmark

[Issue 173](https://github.com/JFusco/qa-team/issues/173) adds an [offline comparison](../topics/workflow-reuse-and-effort.md) before attempting instruction optimization. The existing harness checks whether an intake is valid. A structurally valid intake can still overlook a missing product rule. The benchmark layers an independently authored decision key over the native assignment projections to catch that difference.

The preparation command validates all 48 proposed keys, including CMS restrictions, tracker routing, previous answers and discovery evidence. The focused tests in `scripts/tests/unit/test_intake_evolution.py` check selective routing and failure classification. The owner must approve the reviewed dataset before it is frozen. Optimizer integration and live comparisons remain separate work.
