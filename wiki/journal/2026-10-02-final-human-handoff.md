---
topics: [final-human-handoff]
issues: ['https://github.com/jfusco/qa-team/issues/119']
issue: 'https://github.com/jfusco/qa-team/issues/119'
---

# Final human handoff

The CEC-96 QA run stored a deterministic five-section handoff inside `report.json`, yet the user received only a short narrative. A second run's handoff notes described a UI defect while structured findings stayed empty. The QA Lead must reconcile those records before accepting a clean handoff.

Finalization now materializes `final.md` from the sealed report, with terminal verdict and completion state ahead of the existing five sections. The skill requires the Lead to read and deliver that artifact. A focused unit check covers incomplete status, and the real browser harness test checks that the file is written from the same report projection. The machine report remains canonical.
