---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-adversarial-review-and-hardening-of-lead-qa-v8-8eaa8d0b89.md
---
# Adversarial review of Lead QA v8 and the Python module split

## Scope

The review treated the current branch artifacts and Python APIs as hostile inputs. It exercised intake answers, revision history, Mapper context, selective routing, CMS policy prompts, public module imports, aggregate exports, installer payloads, and the complete regression suite.

## Findings and fixes

### High — scope-only blocked work still executed

A valid open intake could record blocked work using only `scope_ids`. Validation accepted it, but routing considered only role and case gates, so every case in the unresolved scope was emitted to specialists. Routing now derives question IDs from scope-only blocked-work records and omits every case in that scope. Records that already specify narrower roles or cases retain that selective boundary rather than over-blocking sibling work.

### High — intake revision digests were assertions, not verified lineage

Revision 2 accepted any syntactically valid `previous_intake_digest`; the predecessor artifact was not required, and a later revision could rewrite a prior answer. Public intake validation, Mapper packet generation, and intake binding now require `--previous-intake` after revision 1. The validator checks the exact predecessor digest, run ID, contiguous revision, retained question context, and immutable answered decision and provenance.

### High — Mapper packets omitted resolved Lead inputs

The Mapper received the safe discovery boundary and open questions, but not the answers that had already shaped the Lead's brief. This could force rediscovery or encourage invented scope. Packets now include the exact intake revision and `resolved_inputs` with answer provenance, impacts, and targets. Open non-mapper questions now retain their stage, topic, source, targets, and gates so the Mapper knows which product decisions remain out of bounds.

### High — answered choices and secret-like intake values were under-validated

An answered choice could contain an arbitrary value outside its declared options, and secret-shaped text could be sealed into intake history. Choice answers must now reference a listed `option_id`, and the intake validator rejects secret-like content while retaining sanitized identifiers and provenance.

### Medium — CMS publication permission policy was phrase-bypassable

The redundant-permission guard depended on the literal word `permission`. Prompts such as “Can we publish?”, “Would you authorize us?”, “Is it okay to publish?”, and “Can publication proceed?” passed. The guard now detects common approval-request forms while preserving legitimate questions about platform, tenant, content, locale, persona, workflow, test data, restoration, and actor capabilities.

### Medium — module extraction weakened public compatibility and duplicated exports

Functions previously exported from `cms`, `handoff`, and `remediation` were available only through the aggregate package after the split, while the aggregate `__all__` contained duplicate symbols. Compatibility facades/re-exports restore direct imports. Aggregate exports are deduplicated and architecture tests require every export to resolve, remain unique, and preserve the moved public surfaces.

### Regression caught during remediation — CMS timestamps returned `None`

The first compatibility-facade edit accidentally inserted wrappers between the timestamp format guard and its parse block. The full suite exposed `None >= None` failures in CMS trace ordering. The parser was restored as one complete function, and the CMS plus harness contract suites were rerun before the final gate.

## Evidence

- [Executed review plan](../plans/2026-09-04-adversarial-review-and-hardening-of-lead-qa-v8-8eaa8d0b89.md)
- [QA team architecture](../topics/qa-team-architecture.md)
- `scripts/qa_harness_lib/intake.py`
- `scripts/qa_harness_lib/intake_lineage.py`
- `scripts/qa_harness_lib/routing.py`
- `scripts/tests/unit/test_intake_contract.py`
- `scripts/tests/unit/test_harness_architecture.py`
- `pnpm validate`: 211 unit tests passed; Playwright doctor, CMS catalog, skill validation, and wiki integrity also passed
