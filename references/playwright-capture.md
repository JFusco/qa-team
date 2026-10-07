# Playwright Screenshot Capture

Read this reference before a screenshot-enabled QA run or retest. First attempt an immediate image from the observing browser session. This adapter always launches its own pinned headless Chromium context from the sealed storage state; it cannot attach to the observing tab. Use it only when it was already part of the authorized test path for assertion-backed, reproducible evidence. Never invoke it merely as a fallback after an observing-session image attempt fails.

## Contents

- Runtime contract
- Capture spec
- Execute and validate
- Failure and ticket gates

## Runtime contract

The repository pins `@playwright/test` `1.62.1` and its hermetic Chromium `151.0.7922.34`. Setup and CI install that browser under the repository by setting `PLAYWRIGHT_BROWSERS_PATH=0`. Diagnose the runtime before capture:

```bash
node "$QA_SKILL_DIR/scripts/playwright_capture.mjs" doctor --json
```

The doctor must report the exact Playwright and Chromium versions. A missing browser, version mismatch, or launch failure blocks this adapter. Record that exact reason; it blocks the finding or ticket only when screenshots were explicitly sealed as `required`.

## Capture spec

Use one immutable JSON spec per coverage case and phase. Bind it to the run, case, browser profile, repro spec, tested Git SHA, allowed origins, authenticated persona storage state, and the exact expected OS. The storage-state path is absolute; artifacts record the persona ID, never cookies or authentication values.

A readable storage-state file with `cookies` and `origins` arrays does not prove an authenticated session. Use state valid for the actual target server and, immediately after the first protected navigation, an existing `assert` action against an application-specific persona or session marker. An authenticated observing Chrome tab does not authenticate this isolated context. When investigating failure, preserve the planned checkpoint locator and assertion; changing a meaningful subject to `body` cannot produce evidence for the original plan.

```json
{
  "schema_version": "browser-qa-capture/v3",
  "run_id": "checkout-qa-001",
  "phase": "initial",
  "case_id": "checkout.payment-error.desktop",
  "browser_profile_id": "chromium-desktop",
  "repro_spec_id": "checkout-payment-error",
  "git_sha": null,
  "deployment_identity": {
    "schema_version": "qa-deployment-identity/v1",
    "status": "unverified",
    "url": "https://staging.example.test",
    "observed_at": "2026-10-07T12:00:00Z"
  },
  "base_url": "https://staging.example.test",
  "allowed_origins": ["https://staging.example.test"],
  "browser": {
    "engine": "chromium",
    "playwright_version": "1.62.1",
    "browser_version": "151.0.7922.34",
    "viewport": {"width": 1440, "height": 900},
    "device_scale_factor": 2,
    "locale": "en-US",
    "timezone_id": "America/New_York",
    "color_scheme": "light",
    "expected_os": {"platform": "darwin", "arch": "arm64"}
  },
  "persona": {
    "persona_id": "qa-buyer",
    "storage_state_path": "/absolute/private/path/qa-buyer-storage-state.json"
  },
  "assertion_timeout_ms": 10000,
  "steps": [
    {"kind": "action", "action": "goto", "url": "/checkout"},
    {
      "kind": "action",
      "action": "assert",
      "locator": {"strategy": "test-id", "value": "checkout-form"},
      "assertion": {"type": "attribute-equals", "name": "data-persona", "value": "qa-buyer"}
    },
    {
      "kind": "checkpoint",
      "checkpoint_id": "repro-start",
      "filename": "01-repro-start.png",
      "locator": {"strategy": "test-id", "value": "checkout-form"},
      "assertion": {"type": "visible"},
      "masks": [{"strategy": "label", "value": "Card number"}]
    },
    {
      "kind": "action",
      "action": "click",
      "locator": {"strategy": "role", "role": "button", "value": "Place order"}
    },
    {
      "kind": "checkpoint",
      "checkpoint_id": "observed-bug",
      "filename": "02-observed-bug.png",
      "locator": {"strategy": "role", "role": "alert", "value": "Payment failed", "exact": false},
      "assertion": {"type": "text-contains", "value": "Payment failed"},
      "masks": []
    }
  ]
}
```

The first step is always `goto`. The example's `data-persona` attribute illustrates an application-specific session marker; select a marker actually exposed by the target application. Allowed action types are `goto`, `click`, `fill`, `press`, `select-option`, `check`, `uncheck`, and `assert`. A `fill` value may come from exactly one literal `value` or environment-variable name in `value_env`. Locator strategies are `css`, `test-id`, `role`, `label`, `placeholder`, and `text`. Assertions are `visible`, `text-equals`, `text-contains`, and `attribute-equals`.

Every checkpoint needs a unique stable ID, an increasing `NN-lowercase-slug.png` basename, a subject locator, a passing assertion, and an explicit masks array. The adapter rejects arbitrary waits, script evaluation, unknown actions, duplicate IDs or filenames, unsafe paths, full-page capture options, and mask locators that match nothing. Console and network facts remain structured evidence; render them into an asserted page locator before using a PNG such as `03-console-or-network-evidence.png`.

## Execute and validate

Write each phase into a new immutable output directory:

```bash
node "$QA_SKILL_DIR/scripts/playwright_capture.mjs" run \
  --spec "$QA_RUN_DIR/capture-specs/checkout-payment-error.json" \
  --output-dir "$QA_RUN_DIR/captures/checkout-payment-error/initial"

python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate \
  --kind capture-index \
  --plan "$QA_RUN_DIR/plan.json" \
  --artifacts-root "$QA_RUN_DIR/captures/checkout-payment-error/initial" \
  --input "$QA_RUN_DIR/captures/checkout-payment-error/initial/capture-index.json"
```

Each successful locator screenshot disables animations, transitions, smooth scrolling, and the caret; it applies every configured mask. Beside each PNG, the adapter writes a `CHECKPOINT.png.json` sidecar containing the URL, exact Playwright/browser and OS data, viewport, DPR, locale, timezone, color scheme, persona ID, run/case/checkpoint identity, UTC timestamp, Git SHA, exact locator, assertion, mask count, and PNG SHA-256. `capture-index.json` for initial testing and `retest-capture-index.json` for retesting record every successful or failed checkpoint and carry a content seal. Each successful record repeats the exact locator used for its screenshot.

The harness rereads the actual PNG and sidecar, validates the PNG signature, recomputes both digests, and binds the capture index to the plan's case, profile, repro spec, persona, Git SHA, and context. The successful record's locator must exactly match its planned checkpoint, and the sidecar must repeat that locator; changing or omitting `exact` also fails this comparison. A screenshot evidence item must repeat its `capture_index_digest`, `checkpoint_id`, `sidecar_path`, and PNG `sha256`.

Capture artifacts now use `browser-qa-capture/v3`; the run schema remains `browser-qa/v17`. Strict v2 capture validation is retained only in the v16 historical read process. Older artifacts cannot be admitted as current execution evidence. Recapture with the current adapter into a new immutable directory. Never backfill an old locator from the plan: the original artifact did not record which locator produced the image.

## Capture failures and result delivery

A capture action, readiness assertion, redaction mask, PNG, sidecar, digest, or index failure leaves that capture attempt blocked and records its exact reason. Explicitly required visual coverage and screenshot-backed retests remain incomplete until their QA evidence validates. A supported nonvisual finding remains visible with the capture gap recorded.

Screenshots are retained for QA reports, visual evidence, and independent retesting. Ticket screenshots are opt-in per provider: `github_screenshots` or `jira_screenshots` set to `finding-evidence`. Selected files, hashes, stable filenames, and captions stay bound through the FILE action and verified delivery receipts. Incomplete remote verification remains partial with the existing ticket identity retained. See the provider adapter for staging, upload, and reconciliation.
