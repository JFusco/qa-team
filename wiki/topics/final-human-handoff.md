---
title: Final human handoff
---

# Final human handoff

The sealed `report.json` is QA Team's machine authority. It includes a deterministic five-section `result_handoff.markdown` projected from accepted coverage, findings, ticket readiness, and delivery. Finalization also writes `final.md` beside the JSON report. That file adds the run verdict, completion state, product verdict, QA orchestration state, and incomplete reasons before the existing five sections. Regeneration from unchanged accepted artifacts yields the same text.

The QA Lead reads and delivers `final.md` for every run, including blocked and failed runs. Before accepting a specialist handoff, the Lead reconciles its notes and checkpoint observations with structured findings. A defect described only in prose cannot be reported as a clean zero-finding result. The CEC-96 QA run exposed that specific handoff error; [issue #119](https://github.com/JFusco/qa-team/issues/119) records the correction.

The QA Lead pastes the entire generated `final.md` unchanged in the final chat response, with the verdict and all five sections, and links the file as the durable copy. A short summary or link alone does not complete the handoff. The Lead preserves generated statuses and finding dispositions, including blocked or incomplete work. [Issue #122](https://github.com/JFusco/qa-team/issues/122) records this explicit delivery contract.

The Markdown file is a derived view. Ticket identity, evidence, and outcomes remain governed by sealed artifacts and provider read-back; a readable report does not upgrade missing evidence into a pass.
