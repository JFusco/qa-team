#!/usr/bin/env python3
"""Preflight files and upload one media asset once; no issue creation or retries."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
from urllib.parse import urlsplit

MIB = 1024 * 1024
IMAGES = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'}
VIDEOS = {'.mp4', '.mov', '.webm'}
BROWSER = set('pdf docx pptx xlsx xls xlsm odt fodt ods fods odp fodp odg fodg odf rtf doc txt md copilotmd csv tsv log json jsonc c cs cpp css drawio dmp html htm java js ipynb patch php cpuprofile pdb py sh sql ts tsx xml yaml yml zip gz tgz debug msg eml bmp tif tiff mp3 wav'.split())
ISSUE = re.compile(r'https://(?P<host>github\.com|[a-zA-Z0-9-]+\.ghe\.com)/(?P<repo>[\w.-]+/[\w.-]+)/issues/(?P<number>[1-9][0-9]*)/?\Z')
URL = re.compile(r'https://[^\s<>"\)]+')


def digest(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inspect_file(path: Path, paid_video: bool = False) -> dict:
    path = path.expanduser().resolve(strict=True)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size == 0:
        raise ValueError('asset must be a nonempty regular readable file')
    ext = path.suffix.lower()
    kind = 'image' if ext in IMAGES else 'video' if ext in VIDEOS else 'file'
    limit = (100 if paid_video else 10) * MIB if kind == 'video' else (10 if kind == 'image' else 25) * MIB
    if info.st_size > limit:
        raise ValueError(f'{path.name}: exceeds {limit} bytes; verify plan/eligibility for larger video')
    route = 'cli' if ext in IMAGES | VIDEOS else 'browser' if ext[1:] in BROWSER else 'unsupported'
    mime = subprocess.run(['file', '--brief', '--mime-type', '--', str(path)],
                          capture_output=True, text=True, check=True).stdout.strip()
    if route == 'cli' and not mime.startswith(kind + '/'):
        raise ValueError(f'{path.name}: content type {mime} does not match {kind}')
    return {'path': str(path), 'name': path.name, 'size': info.st_size, 'mime': mime,
            'sha256': digest(path), 'kind': kind, 'route': route}


def gh(args: list[str]) -> str:
    try:
        result = subprocess.run(['gh', *args], capture_output=True, text=True, timeout=120, check=False)
    except subprocess.TimeoutExpired as error:
        def text(value):
            return value.decode(errors='replace') if isinstance(value, bytes) else (value or '')
        raise RuntimeError(f'gh timed out: {text(error.stdout)}\n{text(error.stderr)}') from error
    if result.returncode:
        raise RuntimeError(f'gh exit {result.returncode}: {result.stderr.strip()}\n{result.stdout.strip()}')
    return result.stdout


def snapshot(issue_url: str) -> dict:
    data = json.loads(gh(['issue', 'view', issue_url, '--json', 'url,title,body,state,labels']))
    if data['url'].rstrip('/') != issue_url.rstrip('/'):
        raise ValueError('read-back identity differs from target')
    return data


def save(path: Path, data: dict) -> None:
    # Atomic local receipt updates; never store credentials or signed download URLs.
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.receipt-')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(data, stream, indent=2)
            stream.write('\n')
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def receipt_path(directory: Path, issue_url: str, sha256: str) -> Path:
    key = hashlib.sha256(f'{issue_url.rstrip("/")}\n{sha256}'.encode()).hexdigest()
    return directory / f'{key}.json'


def asset_urls(body: str, issue_url: str) -> set[str]:
    host = urlsplit(issue_url).hostname
    allowed = {host, 'github.com'} if host and host.endswith('.ghe.com') else {host}
    return {value for value in URL.findall(body)
            if urlsplit(value).netloc in allowed
            and not urlsplit(value).query and not urlsplit(value).fragment
            and urlsplit(value).path.startswith(('/user-attachments/assets/', '/user-attachments/files/'))}


def label_for(name: str) -> str:
    label = re.sub(r'[\x00-\x1f\x7f]', ' ', name)
    return re.sub(r'([\\\[\]])', r'\\\1', label)


def saved_asset(record: dict, after: dict, url: str) -> bool:
    before = record['before']
    unchanged = all(before[key] == after[key] for key in ('url', 'title', 'state', 'labels'))
    label = label_for(record['asset']['name'])
    addition = url if record['asset']['kind'] == 'video' else f'![{label}]({url})'
    # Exact suffix binds the receipt to this file, rejecting unrelated concurrent appends.
    return unchanged and after['body'] == before['body'] + '\n\n' + addition


def _upload(issue_url: str, source: Path, directory: Path, *, paid_video: bool = False) -> dict:
    match = ISSUE.fullmatch(issue_url)
    if not match:
        raise ValueError('use one canonical github.com or GHE.com issue URL; GHES is unsupported')
    issue_url = issue_url.rstrip('/')
    asset = inspect_file(source, paid_video)
    if asset['route'] != 'cli':
        raise ValueError(f'{asset["name"]}: {asset["route"]} route; gh --attach accepts only media')
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = receipt_path(directory, issue_url, asset['sha256'])
    if path.exists():
        # Includes interrupted, partial and verified attempts. No automatic replay.
        return json.loads(path.read_text())
    for previous in directory.glob('*.json'):
        prior = json.loads(previous.read_text())
        if prior.get('issue_url') == issue_url and prior.get('state') != 'verified_bytes':
            raise ValueError('verify or reconcile the previous asset before uploading another to this issue')
    if '--attach' not in gh(['issue', 'edit', '--help']):
        raise ValueError('installed gh issue edit has no --attach flag; use the documented upgrade preflight or browser route')
    target = f'{match["host"]}/{match["repo"]}'
    repo = json.loads(gh(['repo', 'view', target, '--json', 'viewerPermission']))
    if repo['viewerPermission'] not in {'WRITE', 'MAINTAIN', 'ADMIN'}:
        raise ValueError('CLI media upload requires WRITE, MAINTAIN or ADMIN repository permission')
    before = snapshot(issue_url)
    # A pending receipt is persisted BEFORE the single mutation. O_EXCL also fences concurrent callers.
    record = {'issue_url': issue_url, 'asset': asset, 'state': 'uncertain',
              'before': before, 'candidate_urls': [], 'error': None}
    with open(path, 'x', opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
        json.dump(record, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        # Private immutable copy avoids '#' parsing, shell metacharacters and source changes during gh.
        with tempfile.TemporaryDirectory(prefix='github-asset-') as stage:
            staged = Path(stage) / ('asset' + Path(asset['path']).suffix.lower())
            shutil.copyfile(asset['path'], staged)
            if digest(staged) != asset['sha256']:
                raise ValueError('source changed since preflight; no upload sent')
            label = label_for(asset['name'])
            body = Path(stage) / 'body.md'
            body.write_text(before['body'] + f'\n\n![{label}]({staged})', encoding='utf-8')
            if snapshot(issue_url) != before:
                raise ValueError('issue changed since preflight; no upload sent')
            # Referenced media avoids gh append trimming the original body whitespace.
            record['stdout'] = gh(['issue', 'edit', issue_url, '--body-file', str(body),
                                   '--attach', str(staged)])
    except Exception as error:
        # A nonzero exit/timeout can follow a successful upload or saved issue edit.
        record['error'] = str(error)
    try:
        after = snapshot(issue_url)
        record['after'] = after
        record['candidate_urls'] = sorted(asset_urls(after['body'], issue_url) - asset_urls(before['body'], issue_url))
        record['content_preserved'] = any(saved_asset(record, after, url) for url in record['candidate_urls'])
        if record['candidate_urls'] and record['content_preserved']:
            record['state'] = 'partial'
    except Exception as error:
        record['readback_error'] = str(error)
    save(path, record)
    return record


def upload(issue_url: str, source: Path, directory: Path, *, paid_video: bool = False) -> dict:
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = hashlib.sha256(issue_url.rstrip('/').encode()).hexdigest()
    with open(directory / f'{key}.lock', 'a', opener=lambda name, flags: os.open(name, flags, 0o600)) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return _upload(issue_url, source, directory, paid_video=paid_video)


def verify(path: Path, url: str, downloaded: Path) -> dict:
    record = json.loads(path.read_text())
    after = snapshot(record['issue_url'])
    candidates = asset_urls(after['body'], record['issue_url']) - asset_urls(record['before']['body'], record['issue_url'])
    if url not in candidates:
        raise ValueError('URL has not been reconciled to this attempt; preserve receipt and investigate')
    if urlsplit(url).query or urlsplit(url).fragment:
        raise ValueError('use the stable saved asset URL, not a signed download URL')
    if digest(downloaded) != record['asset']['sha256'] or downloaded.stat().st_size != record['asset']['size']:
        raise ValueError('download differs from original asset')
    if not saved_asset(record, after, url):
        raise ValueError('saved link missing or issue content changed; reconcile before completion')
    record.update(state='verified_bytes', asset_url=url, after=after, candidate_urls=sorted(candidates),
                  rendered='not_checked', download_sha256=digest(downloaded))
    save(path, record)
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    inspect = sub.add_parser('inspect')
    inspect.add_argument('files', type=Path, nargs='+')
    inspect.add_argument('--paid-video', action='store_true')
    send = sub.add_parser('upload')
    send.add_argument('--issue-url', required=True)
    send.add_argument('--file', required=True, type=Path)
    send.add_argument('--receipts', required=True, type=Path)
    send.add_argument('--paid-video', action='store_true')
    check = sub.add_parser('verify')
    check.add_argument('--receipt', required=True, type=Path)
    check.add_argument('--asset-url', required=True)
    check.add_argument('--download', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'inspect':
            result = [inspect_file(path, args.paid_video) for path in args.files]
        elif args.command == 'upload':
            result = upload(args.issue_url, args.file, args.receipts, paid_video=args.paid_video)
        else:
            result = verify(args.receipt, args.asset_url, args.download)
        print(json.dumps(result, indent=2))
        return 0 if args.command == 'inspect' or result['state'] == 'verified_bytes' else 2
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
