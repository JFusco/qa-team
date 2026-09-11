# Device-targets live acceptance run

Target: `http://localhost:3109/settings/device-targets`. Source checkout: COS-monorepo at `561faeaf99b55850f16f890d0e642ea056af48cc`; only its `.gitignore` was dirty at discovery. This test does not modify application source.

The user authorized one disposable create/edit/remove workflow. Use `QA handoff smoke 41` at 1281 px, rename it to `QA handoff smoke 41 edited` at 1282 px, and remove it. Verify zero linked variants before deletion and verify the original table after cleanup. Ticket delivery is off.

Original records observed through the authenticated Chrome UI:

| Target | Breakpoint | Variants |
| --- | ---: | ---: |
| Mobile | 375 px | 1 |
| Tablet | 1024 px | 0 |
| Desktop | 1440 px | 1 |

Discovery showed that both create fields are required and empty submission is disabled. The delete dialog requires a replacement even with zero variants. Its initial delete action is disabled until a replacement is selected. The dialog was inspected and cancelled; no original record was changed. Selecting Mobile for a zero-variant disposable target must not change Mobile or move any existing variants.

The native Chrome adapter provides the authenticated session. Execution uses the explicit Lead fallback with one eligible functional assignment; it does not prove parallel specialist ownership. The separate automatic CDP adapter passed its real local fixture tests but does not inherit this Chrome authentication. Credentials are not copied between browsers.

## Result

### Coverage

**Passed:** one disposable device-target CRUD case on `http://localhost:3109/settings/device-targets`. All 22 browser calls completed and matched their expected observations; 21 workflow checkpoints plus initial accessibility readiness. Exactly three persisted mutations were applied: create, update, delete.

Created `QA handoff smoke 41` at 1281px, renamed it `QA handoff smoke 41 edited` and saved 1282px, then deleted it after confirming zero variants. Final readback matched the original records:

| Target | Breakpoint | Variants | Result |
| --- | --- | --- | --- |
| Mobile |375px|1|Unchanged|
| Tablet |1024px|0|Unchanged|
| Desktop |1440px|1|Unchanged|

Cleanup completed; the temporary target is absent. The owned test tab closed at 20:11:48.096UTC, its binding was revoked, and its claim was released. The normal plan-input compiler selected one functional assignment; actual execution used the native authenticated Lead fallback. Lead model and effort are explicitly unreported. This run did not exercise referrals or specialist continuation.

Network traffic was not captured, so this run establishes UI behavior and observed persistence only. Screenshots provide contextual observations and are not sealed capture artifacts. [Canonical report](/private/tmp/qa-team-execution-simplification/.qa/runs/device-targets-crud-verified/report.json) records complete execution and a passing product verdict for this scope. This reviewed handoff also includes the separate diagnostic review below; it does not alter the accepted execution record.

### Issues found

No confirmed product defect was established by the executed CRUD case.

**native-console-async-message-channel — needs-verification.** Lead observed seven console errors: “A listener indicated an asynchronous response by returning true, but the message channel closed before a response was received.” They were attributed to the settings page URL at 20:01:41.882–20:01:41.889UTC, before the first product step at 20:04UTC. No CRUD failure was observed. Browser/environment causation remains unconfirmed; the page source alone does not establish a product bug.

**native-extension-no-listener — environment baseline.** Fifteen `No Listener: tabs:outgoing.message.ready` errors came from `chrome-extension://mfidniedemcgceagapgdekdbmanojomk/content.js`, approximately 19:51–20:10UTC. The same extension-origin message existed before the test. No correlated product failure was established.

[Named diagnostic dispositions and limits](/private/tmp/qa-team-execution-simplification/.qa/runs/device-targets-crud-verified/diagnostic-review-v2.json).

### Tickets ready to cut

**No tickets ready to cut.** No confirmed product defect was established; the console anomaly still needs verification.

### Findings not ready

`native-console-async-message-channel` remains **needs-verification**: cause, reproducibility, and product impact are unconfirmed, and network evidence is unavailable. A future focused investigation should compare console/network behavior in a controlled browser environment, including an extensions-disabled comparison. No further test or browser mutation was performed to pursue this anomaly.

The canonical finding schema requires a failed or needs-product-decision checkpoint; all actual CRUD checks passed. The anomaly is retained in this reviewed diagnostic handoff instead of creating a false failed checkpoint or fabricated network observation.

### Ticket delivery

Ticket delivery was off. No tickets were created, updated, or sent. No fixes, commits, PRs, or retests were requested in this acceptance run.
