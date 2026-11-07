# Requested files and media

Read this for any explicitly requested GitHub issue upload or embedding. These
are separate operations: local preparation, upload, issue-body save, authenticated
download, and rendered-media verification. Report exactly which succeeded.

## Supported routes and current evidence

Verified 2026-11-07 against GitHub's [attachment documentation](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files),
[CLI create](https://cli.github.com/manual/gh_issue_create),
[CLI edit](https://cli.github.com/manual/gh_issue_edit), and the versioned
[CLI media implementation](https://github.com/cli/cli/blob/v2.100.0/internal/attachments/userasset.go).
Recheck installed help and current official documentation when support differs.

| Route | Supported inputs | Limits and prerequisites |
| --- | --- | --- |
| Native `gh issue create/edit --attach` | PNG, JPEG, GIF, WebP, SVG; MP4, MOV, WebM | Up to 50 files per command. Images/GIFs: 10 MiB. Video: 10 MiB on Free; up to 100 MiB on paid plans with upload eligibility. |
| Authenticated GitHub browser file picker | The above, plus documented documents, text/data, development files, archives, audio and other image formats | 25 MB for general files. Follow the actual picker and current server limit; do not assume every extension is accepted in every editor. |
| Connected GitHub tools | Inspect current schemas | The tools inspected here expose issue body writes and private-image download, but no issue file-upload tool. Body edits alone do not upload bytes. |

CLI media support shipped in [gh 2.99.0](https://github.blog/changelog/2026-09-01-github-cli-media-in-issues-pull-requests-and-comments/).
The checked installation was gh 2.100.0 with both create/edit `--attach` flags.
That is capability evidence, not a live-upload test. If a required flag is absent,
resolve the actual installed executable and package owner first (for example,
Homebrew's installed formula and `brew upgrade --help` for a Homebrew install).
Check the official installer's current upgrade contract and minimum supported
version. A routine supported upgrade needed for an authorized attachment task is
within that task's authority: proceed when safe, preserve authentication and
configuration, then recheck version/help and repository access. Do not add an
extra approval solely for that upgrade or upgrade speculatively when the flag
already works. Report actual administrator, interactive-installer, incompatible
host, or unavailable-package blockers precisely; use the browser route if viable.
Do not change tokens, scopes, browser profiles or unrelated packages to upgrade. Require github.com or a
GHE.com tenant and repository WRITE, MAINTAIN or ADMIN access. GHES is unsupported
by this CLI flow. Some GitHub App tokens cannot upload even when issue writes
work; diagnose the actual failure without changing credentials or scopes.

Browser examples include PDF, Office/OpenDocument, TXT/MD, LOG/JSON/CSV/TSV,
code/config files, ZIP/GZ/TGZ, MP3/WAV, BMP/TIFF, and email/debug files. The helper
classifies the extensions listed in the linked documentation; an unknown type
requires checking current support. A Markdown plan document in GitHub's preview
`issue artifact` feature is a different representation, not a generic binary
attachment. Use it only when that representation is explicitly requested.
Do not invent `POST /repos/.../issues/.../attachments`, replay private browser
upload-policy endpoints, extract browser cookies, or use release assets as an
issue-upload workaround. Do not silently publish on another host, create a gist,
or commit files to the repository. A ZIP or format conversion also needs user
agreement when it changes the requested delivered artifact.

## Authorization and local preflight

1. Establish the exact repository, issue URL (for existing issues), named files,
   and intended presentation. An explicit attach request covers uploading those
   files and the minimal body link/embed, including create-then-attach when
   creation is requested. Comments and broader edits need separate authority.
2. Check visibility: public-repository uploads are publicly accessible; private
   and internal uploads require repository access. Apply the user's intended
   audience and existing sensitive-data constraints before upload. Check only
   the requested files for unintended credentials/personal data; redact a copy
   only when authorized and retain the original. Never print credentials.
3. Resolve each path, confirm readable nonempty regular files, extension, MIME,
   size and SHA-256. Review symlink targets explicitly. The helper's `inspect`
   does filesystem/size/hash checks and uses the local `file` utility for MIME;
   it rejects media with a nonmatching MIME family. It is not a malware scanner
   or a complete file decoder. Inspect suspicious extension/content mismatches
   before using the browser. Do not rename arbitrary bytes to a media extension.
4. Check all requested files before creating an issue. Use the conservative
   10 MiB video cap unless the repository plan and uploader's eligibility for
   the larger limit are observed. `--paid-video` uses that caller decision;
   it does not discover or grant eligibility. Server rejection remains final.
5. Read the existing issue body, relevant comments (paginate when needed), and
   previous local receipts before uploading. Compare known URLs and downloaded
   size/hash; filenames or alt text alone cannot establish identity. Reuse a
   proven matching asset only within its authorized visibility and target.
   Deduplicate same-content inputs by SHA-256 and size even under different
   filenames, keeping each requested presentation occurrence where appropriate.

## Upload eligible media once

The bundled [helper](../scripts/assets.py) requires POSIX Python 3.11+, `file`,
and `gh` (macOS/Linux). It deliberately targets one existing issue
and one media file. Finish each file's saved-link and download verification before
uploading the next file to that issue; unresolved receipts block new files.
It creates no issue and posts no comment. Run it only after
resolving authority above. Example arguments are data; invoke via a structured
process API for user-supplied paths/URLs, never string interpolation:

```text
python3 -B <skill>/scripts/assets.py inspect /absolute/path/screenshot.png /absolute/path/plan.md
python3 -B <skill>/scripts/assets.py upload --issue-url https://github.com/OWNER/REPO/issues/123 --file /absolute/path/screenshot.png --receipts /private/task-evidence/github-assets
```

Use one private persistent receipt directory for the whole task and its resumes.
Keep receipts out of commits: they contain exact issue content and local paths.
The helper keys receipts by target URL and content hash, persists an uncertain
receipt before sending, stages a private immutable copy, and makes one native
`gh issue edit` call. It returns an existing receipt without any network mutation
for repeated content, including after crashes. Never delete/edit receipts or
switch directories to get around an uncertain result. Concurrent attempts using
the same directory are fenced by an issue lock and exclusive receipt creation.

The helper includes the exact old body plus a local image reference in a private
body file. Native `gh` rewrites only that reference to the asset URL; standalone
video references become player URLs. This avoids `gh`'s append-only fallback,
which strips trailing body whitespace. It checks the issue again before sending
and compares the entire saved body to the expected single addition, plus title,
state and labels. GitHub body writes are not compare-and-swap: avoid concurrent
editors, and stop on observed drift. Never restore an old snapshot over someone
else's edit. The helper refuses to call a changed body verified.

The generic issue layout remains five headings; additions go at the end under
Additional Notes. Existing issues keep their own layout. Rich HTML, code blocks,
tables, task lists and unrelated links stay intact. For inline placement or
custom alt text, use native CLI local-path rewriting with an exact reviewed
body file and the same receipt/reconciliation rules; the helper supports appended
filename alt text only. Honor immutable caller-body restrictions first.

For new issues, default to verified issue creation followed by this helper. If
using native create-with-attach instead, capture stdout even on nonzero exit:
partial upload failure may still create the issue and print its URL. Validate
all files first, supply `--body-file`, repeat `--attach` at most 50 times, and
never retry the whole create because one file failed. Relative references in a
body file resolve relative to that file first, then the process directory;
prefer absolute paths. Images support `path#alt`; videos cannot take alt text.
The helper's staging handles literal `#`, shell metacharacters and spaces in
source filenames without changing source bytes.

## General files through the browser

Use a supported browser tool with an authenticated session for the exact target,
a file picker that can access the local file, and that browser skill's workflow.
Do not assume the connector or CLI login authenticates the browser. If no such
browser/file-picker capability is available, do not attempt an undocumented API.
Keep the exact source downloadable locally, with name, absolute path, hash, size,
and the precise route limitation. Copy ephemeral sources byte for byte into a
persistent private task artifact location, verify the copied hash, and return a
clickable download link; preserve the original. Do not return only an inaccessible
temporary path. For an existing issue, report attachment work
blocked without modifying it. For a new issue, preserve the draft or report the
known issue as partial if creation already occurred; use prior issue-only
permission when present instead of asking again.

Take an exact body snapshot and file manifest before selecting a file. GitHub
uploads immediately when selected, even if the editor is later cancelled. Capture
the returned stable URL and upload result before saving the minimal body change;
use image Markdown for images, a bare paragraph URL for a video player, and a
normal filename link for a document/archive. Preserve any GitHub-provided markup
that is required for rendering. Read back the saved issue and compare the full
expected body. Capture per-file receipts as for CLI media. Closing a draft is
not rollback of a completed upload; do not automatically delete remote assets.

## Reconcile and verify

- Keep issue creation, each upload, body save, download and rendering separate.
  Native CLI stops at the first upload error; earlier uploads may have succeeded
  and the body may still have been saved. Record each succeeded, rejected,
  proven-unsent, or uncertain file; retain issue/asset URLs and original errors.
- After timeout, transport failure, crash or a lost response, read the known issue
  and inspect the upload result/history. A missing link is not proof of no upload.
  Reconcile against the receipt, source hash, provider URL and authenticated
  download. Never replay an uncertain upload or recreate a known issue. Retry
  only with evidence of rejection/proven-unsent outcome and applicable retry
  authority; retain the original receipt and create an explicitly linked attempt.
  If no supported surface can recover the asset identity, leave it uncertain.
- A URL from an unrelated host with a `/user-attachments/` path is not a GitHub
  asset. Verify canonical HTTPS hosts and the target repository/session context.
  The helper accepts github.com or the target GHE.com asset host, not arbitrary
  hosts, userinfo, signed URLs, or query/fragment-bearing variants.
- Open the stable saved link using authorized browser/connector access, download
  through that authenticated route to a separate private file, and compare the
  original size and SHA-256. Follow only observed GitHub download redirects;
  never send tokens/cookies to a redirect host or persist signed URLs. A 200 login
  HTML response, HEAD response, or a copied local source is not download proof.
  The GitHub private-image download connector supports only its documented
  private-user-images host; general file verification may need the browser.
- Feed the actual downloaded file into the helper's verification command:

```text
python3 -B <skill>/scripts/assets.py verify --receipt /private/task-evidence/github-assets/RECEIPT.json --asset-url https://github.com/user-attachments/assets/ID --download /private/task-evidence/downloaded.png
```

The helper refreshes the issue, checks an exact expected link/embed addition and
matching download bytes, and records `verified_bytes`, with rendering explicitly
`not_checked`. The caller must establish that the supplied file really came from
that URL. This local receipt is evidence for the task, not a provider attestation.
An unrelated concurrent append cannot satisfy the exact-body check. Verification
can reconcile a previously lost readback without another upload. Exit 2 from
`upload` means partial/uncertain, even after native CLI exit 0; inspect its JSON.
Exit 1 is a preflight/verification error; it does not imply a prior upload failed.

Finally inspect the actual rendered issue for the expected image or video player
when a browser is available. Check the document link is usable as a download.
Report unavailable download/rendering proof separately. Keep successful assets
when another fails; return the known issue URL, each file's state, and retained
local artifacts. Delete only skill-owned staging files after use. Preserve
caller files, receipts and failed/uncertain evidence needed for reconciliation.
