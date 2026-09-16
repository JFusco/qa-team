# Deterministic Jira Bug format

`scripts/jira_format.py` is the source of truth for `jira-ticket-v1`. Run it for
Bug authoring or when this exact structure is explicitly requested; other workflows
may import the same source. It generates ADF with real
headings, `bulletList`, `orderedList` starting at 1, and `strong` label marks.
The Markdown preview is derived from that ADF. Native string fields get readable
plain text with the same lists and facts. Missing values are `Not recorded`.

## Fixed Description layout

Jira provides the Description field label. Begin directly with the description
paragraph and impact; never repeat Description as an embedded heading. The
remaining seven sections have fixed H2 headings.

| Order | Heading | Contents |
| --- | --- | --- |
| 1 | None (opening content) | Description paragraph, bold Impact label, impact bullets |
| 2 | Steps to Reproduce | Preconditions H3 and bullets, Reproduction Steps H3 and numbered list |
| 3 | Current Behavior | Observation bullets |
| 4 | Expected Behavior | Expected-result bullets |
| 5 | System Information | Application, Browser Profiles, and Test Context H3 groups; bold labels and one attribute per bullet |
| 6 | Acceptance Criteria | Outcome bullets |
| 7 | Evidence | Reviewed-safe evidence bullets |
| 8 | Additional Notes | Fixed labeled bullets; supplied source/item/tracking markers last |

All sections remain present. If facts establish that a section does not apply,
provide `Not applicable — reason` as its content. Unknown facts remain unknown.
Optional trace markers are appended only when supplied, in run / item key /
tracking key order; their complete text stays contiguous for exact-key lookup.

## Input and invocation

Create a JSON object with `description` as a nonempty string. All other keys are
optional; unknown keys or wrong types are rejected to prevent silent content loss.
The seven list fields are `impact`, `preconditions`, `steps`, `current_behavior`,
`expected_behavior`, `acceptance_criteria`, and `evidence`. Each is a list of
nonempty literal strings. Do not supply Markdown list prefixes or formatting.
Preserve reproduction and observation order. Keep evidence URLs as factual content
and preserve existing linked/media nodes when reformatting a ticket.

`system_information` accepts these fields:

- Application strings: `base_origin`, `environment`, `build`, `module`, `workflow`, `route_state`.
- Context lists of strings: `personas`, `roles`, `feature_flags`, `test_data`.
- `profiles`: a list of objects with unique `profile_id` strings. Optional strings
  are `browser`, `version`, `os`, `os_release`, `viewport`, `screen`,
  `device_scale_factor`, `locale`, `timezone_id`, `color_scheme`, `user_agent`,
  and `system_info_source`. Convert numeric facts to strings; use `WIDTHxHEIGHT`
  for dimensions. The template labels viewport and browser-reported screen as
  CSS pixels and notes that screen values may be emulated. Supply the provenance
  of configured, observed, reported, or synthetic values in `system_info_source`.

`notes` accepts strings or lists of strings for `severity`, `confidence`,
`occurrence`, `workarounds`, `related`, `anchors`, `hypotheses`, `cleanup`,
`affected_case_ids`, `regression_scope`, and `retest_guidance`. Supplied `source_run`,
`source_item_key`, and `tracking_key` must be strings. Metadata inside these notes
does not authorize setting a native priority, severity, or assignment field.

Minimal example shape (replace its content with actual facts):

```json
{
  "description": "Reported problem and affected user journey.",
  "impact": ["Observed user impact."],
  "preconditions": ["Known starting state."],
  "steps": ["First action.", "Second action."],
  "current_behavior": ["Observed result."],
  "expected_behavior": ["Confirmed expected result."],
  "system_information": {
    "environment": "Known environment",
    "profiles": [{"profile_id": "reported-browser", "system_info_source": "User supplied"}]
  },
  "acceptance_criteria": ["Observable passing outcome."],
  "evidence": ["Reviewed-safe reference and what it shows."]
}
```

Run from this skill's directory, or use the script's absolute installed path:

```bash
python3 -B scripts/jira_format.py \
  --input /absolute/path/content.json \
  --out /absolute/path/rendered.json \
  --preview /absolute/path/preview.md
```

Use `description` from the output for Jira Description. Map `native_fields` keys
`steps_to_reproduce`, `actual_behavior`, `expected_behavior`, and
`system_information` to discovered ADF field IDs. For a native string field,
use the corresponding `native_strings` value. Preserve project/type/summary/labels
and allowed-option mapping independently; the formatter neither discovers nor
guesses them. Do not submit `format_version`, previews, or semantic keys as Jira
field IDs. Custom native documents use the same section content as Description.

For the same facts, repeated runs produce byte-identical JSON. Input dictionary
order and profile order do not affect output; ordered observations and steps do.
Formatting changes must happen before a caller approves an exact payload for filing.

ADF references: [document structure](https://developer.atlassian.com/cloud/jira/platform/apis/document/structure/),
[ordered lists](https://developer.atlassian.com/cloud/jira/platform/apis/document/nodes/orderedList/),
and [bold marks](https://developer.atlassian.com/cloud/jira/platform/apis/document/marks/strong/).
