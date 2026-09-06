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

```json
{
  "schema_version": "browser-qa-capture/v1",
  "run_id": "checkout-qa-001",
  "phase": "initial",
  "case_id": "checkout.payment-error.desktop",
  "browser_profile_id": "chromium-desktop",
  "repro_spec_id": "checkout-payment-error",
  "git_sha": "0123456789abcdef0123456789abcdef01234567",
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

The first step is always `goto`. Allowed action types are `goto`, `click`, `fill`, `press`, `select-option`, `check`, `uncheck`, and `assert`. A `fill` value may come from exactly one literal `value` or environment-variable name in `value_env`. Locator strategies are `css`, `test-id`, `role`, `label`, `placeholder`, and `text`. Assertions are `visible`, `text-equals`, `text-contains`, and `attribute-equals`.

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

Each successful locator screenshot disables animations, transitions, smooth scrolling, and the caret; it applies every configured mask. Beside each PNG, the adapter writes a `CHECKPOINT.png.json` sidecar containing the URL, exact Playwright/browser and OS data, viewport, DPR, locale, timezone, color scheme, persona ID, run/case/checkpoint identity, UTC timestamp, Git SHA, assertion, mask count, and PNG SHA-256. `capture-index.json` for initial testing and `retest-capture-index.json` for retesting record every successful or failed checkpoint and carry a content seal.

The harness rereads the actual PNG and sidecar, validates the PNG signature, recomputes both digests, and binds the capture index to the plan's case, profile, repro spec, persona, Git SHA, and context. A screenshot evidence item must repeat its `capture_index_digest`, `checkpoint_id`, `sidecar_path`, and PNG `sha256`.

## Failure and ticket gates

A capture action, readiness assertion, redaction mask, PNG, sidecar, digest, or index failure leaves that capture attempt blocked and records its exact reason. Under `best-effort`, the supported finding remains visible and fileable; under an explicitly `required` policy, the image failure remains a filing gate with retry or remain-blocked choices.

For a new GitHub issue or Azure Bug, attempt every qualifying screenshot selected for the finding and record provider-stage `attachments[].status` as `attached`, `unavailable`, or `failed`. Verify an attached image by reading it back, matching its SHA-256 to the local PNG, and binding its provider relation to the exact created ticket ID. Under `best-effort`, partial uploads, unavailable attachment support, or digest mismatches remain visible evidence gaps without suppressing the ticket; under `required`, they remain filing gates. Final reporting may project these provider outcomes as `inline-and-attached`, `upload-unsupported`, or `upload-failed`; those are not pre-manifest capture states. An existing exact-key ticket is read-only, and screenshot proof is a reuse gate only when the current run explicitly requires it.
