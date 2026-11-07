from __future__ import annotations

import base64
import copy
import importlib.util
import json
import os
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[3] / 'skills/github-issue-creator/scripts/assets.py'
SPEC = importlib.util.spec_from_file_location('github_issue_assets', SCRIPT)
assets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assets)
REAL_GH = assets.gh
ISSUE = 'https://github.com/example/web/issues/42'
ASSET = 'https://github.com/user-attachments/assets/11111111-2222-3333-4444-555555555555'
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/l9sAAAAASUVORK5CYII=')
BODY = '## Additional Notes\n\n<table><tr><td>Keep me</td></tr></table>\n\n- [x] done\n\n```sh\n$(literal)\n```\n\n  '


class FakeGitHub:
    """Native CLI contract fixture; never runs gh or any remote request."""
    def __init__(self):
        self.issue = {'url': ISSUE, 'title': '[Bug] Example', 'body': BODY, 'state': 'OPEN', 'labels': [{'name': 'bug'}]}
        self.calls = []
        self.mutations = 0
        self.fail_after_save = False
        self.fail_readback = False
        self.drift = False
        self.sent_body = None

    def __call__(self, argv):
        self.calls.append(argv)
        if argv == ['issue', 'edit', '--help']:
            return '--attach file'
        if argv[:2] == ['repo', 'view']:
            return json.dumps({'viewerPermission': 'WRITE'})
        if argv[:2] == ['issue', 'view']:
            if self.mutations and self.fail_readback:
                raise RuntimeError('readback unavailable')
            if self.drift and len([call for call in self.calls if call[:2] == ['issue', 'view']]) == 2:
                self.issue['body'] += '\nConcurrent editor'
            return json.dumps(self.issue)
        if argv[:2] == ['issue', 'edit']:
            self.mutations += 1
            self.assertion = Path(argv[argv.index('--attach') + 1]).read_bytes() == PNG
            staged = argv[argv.index('--attach') + 1]
            self.sent_body = Path(argv[argv.index('--body-file') + 1]).read_text()
            self.issue['body'] = self.sent_body.replace(staged, ASSET)
            if self.fail_after_save:
                raise RuntimeError('transport lost after server save')
            return ISSUE + '\n'
        raise AssertionError(argv)


class GitHubIssueAssetsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.source = self.root / 'error # $(literal) [one].png'
        self.source.write_bytes(PNG)
        self.receipts = self.root / 'receipts'
        self.fake = FakeGitHub()
        self.gh_patch = patch.object(assets, 'gh', self.fake)
        self.gh_patch.start()
        self.addCleanup(self.gh_patch.stop)

    def send(self):
        return assets.upload(ISSUE, self.source, self.receipts)

    def receipt(self):
        return assets.receipt_path(self.receipts, ISSUE, assets.digest(self.source))

    def download(self):
        path = self.root / 'download.png'
        path.write_bytes(PNG)
        return path

    def test_upload_preserves_rich_content_whitespace_and_literal_filename(self):
        record = self.send()
        self.assertEqual('partial', record['state'])
        self.assertTrue(self.fake.assertion)
        self.assertEqual(1, self.fake.mutations)
        self.assertTrue(self.fake.issue['body'].startswith(BODY + '\n\n'))
        self.assertIn('![error # $(literal) \\[one\\].png]', self.fake.issue['body'])
        self.assertEqual([ASSET], record['candidate_urls'])
        self.assertFalse(Path(self.fake.calls[-2][-1]).exists())
        self.assertEqual(0o600, self.receipt().stat().st_mode & 0o777)
        self.assertEqual(PNG, self.source.read_bytes())

    def test_identical_bytes_under_another_name_do_not_repeat_upload(self):
        first = self.send()
        renamed = self.root / 'same.png'
        renamed.write_bytes(PNG)
        count = len(self.fake.calls)
        result = assets.upload(ISSUE, renamed, self.receipts)
        self.assertEqual(first, result)
        self.assertEqual(count, len(self.fake.calls))
        self.assertEqual(1, self.fake.mutations)

    def test_nonzero_after_save_is_partial_and_never_replayed(self):
        self.fake.fail_after_save = True
        record = self.send()
        self.assertEqual('partial', record['state'])
        self.assertIn('transport lost', record['error'])
        self.send()
        self.assertEqual(1, self.fake.mutations)

    def test_lost_readback_reconciles_by_download_without_upload(self):
        self.fake.fail_readback = True
        record = self.send()
        self.assertEqual('uncertain', record['state'])
        self.send()
        self.fake.fail_readback = False
        verified = assets.verify(self.receipt(), ASSET, self.download())
        self.assertEqual('verified_bytes', verified['state'])
        self.assertEqual('not_checked', verified['rendered'])
        self.assertEqual(1, self.fake.mutations)

    def test_pending_crash_receipt_prevents_any_remote_call(self):
        self.receipts.mkdir()
        self.receipt().write_text(json.dumps({'state': 'uncertain', 'reason': 'interrupted'}))
        self.assertEqual('uncertain', self.send()['state'])
        self.assertEqual([], self.fake.calls)

    def test_preflight_drift_preserves_concurrent_edit_without_upload(self):
        self.fake.drift = True
        record = self.send()
        self.assertEqual('uncertain', record['state'])
        self.assertEqual(0, self.fake.mutations)
        self.assertIn('Concurrent editor', self.fake.issue['body'])

    def test_unrelated_hosts_userinfo_and_signed_urls_are_not_candidates(self):
        bad = ['https://unrelated.example/user-attachments/assets/abc',
               'https://github.com@evil.example/user-attachments/assets/abc',
               'https://github.com.evil.example/user-attachments/assets/abc',
               ASSET + '?token=secret', ASSET + '#fragment']
        for url in bad:
            with self.subTest(url=url):
                self.assertEqual(set(), assets.asset_urls(url, ISSUE))
        self.assertEqual({ASSET}, assets.asset_urls(ASSET, ISSUE))

    def test_unrelated_concurrent_append_cannot_be_verified_with_local_matching_bytes(self):
        self.send()
        self.fake.issue['body'] += '\n\nUnrelated concurrent append'
        with self.assertRaisesRegex(ValueError, 'content changed'):
            assets.verify(self.receipt(), ASSET, self.download())
        self.assertEqual('partial', json.loads(self.receipt().read_text())['state'])

    def test_different_download_or_missing_saved_link_does_not_pass(self):
        self.send()
        path = self.download()
        path.write_bytes(b'login HTML instead of image')
        with self.assertRaisesRegex(ValueError, 'download differs'):
            assets.verify(self.receipt(), ASSET, path)
        self.fake.issue['body'] = BODY
        with self.assertRaisesRegex(ValueError, 'not been reconciled'):
            assets.verify(self.receipt(), ASSET, self.download())

    def test_timeout_preserves_partial_stdout_and_stderr(self):
        failure = subprocess.TimeoutExpired(['gh'], 120, output=ISSUE.encode(), stderr=b'provider hint')
        with patch.object(assets.subprocess, 'run', side_effect=failure):
            with self.assertRaisesRegex(RuntimeError, 'provider hint') as raised:
                REAL_GH(['issue', 'edit', ISSUE])
        self.assertIn(ISSUE, str(raised.exception))

    def test_second_asset_waits_for_first_download_verification(self):
        self.send()
        second = self.root / 'other.png'
        second.write_bytes(PNG + b'different source bytes')
        count = len(self.fake.calls)
        with self.assertRaisesRegex(ValueError, 'previous asset'):
            assets.upload(ISSUE, second, self.receipts)
        self.assertEqual(count, len(self.fake.calls))
        assets.verify(self.receipt(), ASSET, self.download())
        assets.upload(ISSUE, second, self.receipts)
        self.assertEqual(2, self.fake.mutations)

    def test_preflight_missing_empty_directory_and_pipe(self):
        empty = self.root / 'empty.png'
        empty.touch()
        pipe = self.root / 'pipe.png'
        os.mkfifo(pipe)
        for path in (self.root / 'missing.png', empty, self.root, pipe):
            with self.subTest(path=path), self.assertRaises((ValueError, OSError)):
                assets.inspect_file(path)
        self.assertEqual([], self.fake.calls)

    def test_general_files_are_browser_route_and_cli_never_sends_them(self):
        plan = self.root / 'plan.md'
        plan.write_text('# Keep exact plan\n')
        self.assertEqual('browser', assets.inspect_file(plan)['route'])
        with self.assertRaisesRegex(ValueError, 'browser route'):
            assets.upload(ISSUE, plan, self.receipts)
        self.assertEqual([], self.fake.calls)

    def test_mislabeled_media_and_oversize_files_fail_before_remote_reads(self):
        self.source.write_text('not an image')
        with self.assertRaisesRegex(ValueError, 'content type'):
            self.send()
        with self.source.open('wb') as stream:
            stream.truncate(10 * assets.MIB + 1)
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            self.send()
        self.assertEqual([], self.fake.calls)

    def test_video_defaults_to_free_plan_limit(self):
        video = self.root / 'movie.mp4'
        with video.open('wb') as stream:
            stream.write(b'\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom')
            stream.truncate(10 * assets.MIB + 1)
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            assets.inspect_file(video)
        self.assertEqual('video', assets.inspect_file(video, paid_video=True)['kind'])

    def test_ghes_or_multiple_issue_target_is_rejected(self):
        for url in ('https://git.example.com/example/web/issues/42', ISSUE + '?x=1', ISSUE + ' 43'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                assets.upload(url, self.source, self.receipts)
        self.assertEqual([], self.fake.calls)


if __name__ == '__main__':
    unittest.main()
