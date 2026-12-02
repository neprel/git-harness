"""Read-only official metadata/HEAD inventory; no installation or native execution.

Run from works/: uv run --locked python ../probes/TASK-028/inventory_artifacts.py
"""
import concurrent.futures
import datetime
import hashlib
import json
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

assert Path.cwd().name == 'works'
output = Path('../probes/TASK-028')
records = []
for client in ('codex', 'claude', 'opencode', 'pi'):
    lock = Path('tests/native/locks') / (client + '.json')
    for name, record in json.loads(lock.read_text())['packages'].items():
        if 'darwin' in name or client == 'pi' and name == 'node_modules/@earendil-works/pi-coding-agent':
            if 'baseline' in name or 'universal' in name:
                continue
            records.append((client, name, record))

def inspect(item):
    client, name, record = item
    url = record['resolved']
    with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=20) as response:
        status = response.status
    return {'client': client, 'lock_path': name, 'version': record['version'],
            'url': url, 'integrity': record['integrity'], 'os': record.get('os'),
            'cpu': record.get('cpu'), 'head_status': status,
            'archive_downloaded': False, 'native_executed': False}

with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    npm = list(pool.map(inspect, records))
release = json.loads(subprocess.check_output([
    'gh', 'api', 'repos/google-antigravity/antigravity-cli/releases/tags/1.5.20']))
assets = [{k: a[k] for k in ('name', 'browser_download_url', 'size', 'digest')}
          for a in release['assets'] if '_mac_' in a['name']]
assert {a['name'] for a in assets} == {'agy_cli_mac_arm64.tar.gz', 'agy_cli_mac_x64.tar.gz'}
node_base = 'https://nodejs.org/dist/v22.19.0/'
with urllib.request.urlopen(node_base + 'SHASUMS256.txt', timeout=20) as response:
    sums = response.read(65537)
assert len(sums) < 65537
node = []
for architecture in ('arm64', 'x64'):
    filename = 'node-v22.19.0-darwin-' + architecture + '.tar.gz'
    digest = next(line.split()[0] for line in sums.decode().splitlines() if line.split()[-1] == filename)
    node.append({'architecture': architecture, 'url': node_base + filename, 'official_sha256': digest})
report = {'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'scope': 'metadata and HEAD availability only; not native functionality or binary verification',
          'npm': npm, 'antigravity_release_api': 'https://api.github.com/repos/google-antigravity/antigravity-cli/releases/tags/1.5.20',
          'antigravity_release_id': release['id'], 'antigravity_macos': assets,
          'node': node, 'node_shasums_sha256': hashlib.sha256(sums).hexdigest(),
          'native_invocations': 0, 'hosted_dispatches': 0}
(output / 'artifact-inventory.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({'npm_artifacts_head_200': sum(r['head_status'] == 200 for r in npm),
                  'antigravity_mac_assets': len(assets), 'node_archives': len(node), 'native_invocations': 0}))
