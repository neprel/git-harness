"""Verify pinned Intel artifact bytes as private data; never install or execute.

Run from works/: uv run --locked python ../probes/TASK-028/inspect_macos_artifacts.py
"""
import base64
import concurrent.futures
import hashlib
import json
import tarfile
import tempfile
import time
import urllib.request
from pathlib import Path

assert Path.cwd().name == 'works'
probe = Path('../probes/TASK-028')
inventory = json.loads((probe / 'artifact-inventory.json').read_text())
pointer = Path('/tmp/task028-static-macos-pins-location')
private = Path(pointer.read_text()) if pointer.exists() else Path(tempfile.mkdtemp(prefix='task028-static-macos-pins-'))
private.chmod(0o700)
pointer.write_text(str(private))
selected = []
for client, ending, executable in (
    ('codex', '/@openai/codex-darwin-x64', '/bin/codex'),
    ('claude', '/@anthropic-ai/claude-code-darwin-x64', '/claude'),
    ('opencode', '/@opencode/cli-darwin-x64', '/bin/opencode'),
    ('pi', '/@earendil-works/pi-coding-agent', '/dist/cli.js'),
):
    row = next(r for r in inventory['npm'] if r['client'] == client and r['lock_path'].endswith(ending))
    selected.append((client, row['version'], row['url'], 'sha512', base64.b64decode(row['integrity'].split('-', 1)[1]).hex(), executable))
node = next(r for r in inventory['node'] if r['architecture'] == 'x64')
selected.append(('node', '22.19.0', node['url'], 'sha256', node['official_sha256'], '/bin/node'))
agy = next(r for r in inventory['antigravity_macos'] if r['name'] == 'agy_cli_mac_x64.tar.gz')
selected.append(('antigravity', '1.5.20', agy['browser_download_url'], 'sha256', agy['digest'].split(':')[1], '/antigravity'))

def inspect(record):
    client, version, url, algorithm, expected, suffix = record
    archive = private / (client + '.tar.gz')
    verified = archive.is_file() and hashlib.new(algorithm, archive.read_bytes()).hexdigest() == expected
    if not verified:
        offset = archive.stat().st_size if archive.exists() else 0
        previous = None
        if offset:
            previous = archive.with_name(client + '-incomplete-' + str(time.time_ns()) + '.tar.gz')
            archive.rename(previous)
            failure = {'client': client, 'result': 'incomplete static transfer; not native failure',
                       'bytes': offset, 'sha256': hashlib.sha256(previous.read_bytes()).hexdigest(),
                       'native_invocations': 0}
            (probe / 'static-transfer-incomplete.json').write_text(json.dumps(failure, indent=2) + '\n')
        request = urllib.request.Request(url, headers={'Range': 'bytes=' + str(offset) + '-'} if offset else {})
        started = time.monotonic()
        with urllib.request.urlopen(request, timeout=20) as response, archive.open('xb') as out:
            archive.chmod(0o600)
            if offset and response.status == 206:
                assert response.headers['Content-Range'].startswith('bytes ' + str(offset) + '-')
                with previous.open('rb') as prefix:
                    while chunk := prefix.read(1024**2):
                        out.write(chunk)
            else:
                assert response.status == 200
            while chunk := response.read(1024**2):
                assert out.tell() + len(chunk) <= 200 * 1024**2
                assert time.monotonic() - started < 120
                out.write(chunk)
        assert hashlib.new(algorithm, archive.read_bytes()).hexdigest() == expected, client
    with tarfile.open(archive) as source:
        members = [m for m in source if m.isfile() and ('/' + m.name).endswith(suffix)]
        assert len(members) == 1, (client, len(members))
        member = members[0]
        assert member.size < 400 * 1024**2
        executable = private / (client + '.data')
        executable_digest = hashlib.sha256()
        prefix = b''
        with source.extractfile(member) as raw, executable.open('wb') as out:
            executable.chmod(0o600)
            while chunk := raw.read(1024**2):
                if not prefix:
                    prefix = chunk[:16]
                executable_digest.update(chunk)
                out.write(chunk)
        assert executable.stat().st_size == member.size
        if client != 'pi':
            assert prefix[:4] == b'\xcf\xfa\xed\xfe', (client, prefix[:4].hex())
            assert int.from_bytes(prefix[4:8], 'little') == 0x01000007
    return {'client': client, 'version': version, 'url': url,
            'archive_bytes': archive.stat().st_size, 'archive_integrity_algorithm': algorithm,
            'archive_integrity_verified': True, 'archive_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
            'member': member.name, 'member_bytes': member.size, 'member_sha256': executable_digest.hexdigest(),
            'format': 'JavaScript' if client == 'pi' else 'Mach-O x86_64',
            'native_executed': False, 'installed': False}

rows = []
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    for row in pool.map(inspect, selected):
        rows.append(row)
        (probe / 'verified-macos-artifacts.json').write_text(json.dumps({'complete': len(rows) == 6, 'native_invocations': 0, 'artifacts': rows}, indent=2) + '\n')
        print(json.dumps({'client': row['client'], 'format': row['format'], 'verified': True}), flush=True)
result = {'scope': 'static data inspection only; no native functionality proof', 'architecture': 'x86_64',
          'native_invocations': 0, 'artifacts': rows}
(probe / 'verified-macos-artifacts.json').write_text(json.dumps(result, indent=2) + '\n')
