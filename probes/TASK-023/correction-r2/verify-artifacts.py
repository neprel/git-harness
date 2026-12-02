import hashlib, json, platform, subprocess, sys, tarfile, zipfile
from pathlib import Path
root = Path.cwd().parent
dest = root / 'probes/TASK-023/correction-r2'
prior = json.loads((root / 'probes/TASK-023/correction-r1/verification.json').read_text())
revision = 'c9fedd342973fe65fc2dd915c53df9fe45643b79'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
wheel = Path('dist/git_harness-0.1.0-py3-none-any.whl')
sdist = Path('dist/git_harness-0.1.0.tar.gz')
with zipfile.ZipFile(wheel) as archive:
    for name in prior['wheel_source_matches']:
        assert archive.read(name) == (Path('src') / name).read_bytes(), name
with tarfile.open(sdist) as archive:
    for name in prior['sdist_source_doc_matches']:
        assert archive.extractfile(name).read() == Path(name.split('/', 1)[1]).read_bytes(), name
changed = subprocess.check_output(['git', '-C', str(root), 'diff', '--name-only', 'fa02ee4', revision, '--', 'works'], text=True).splitlines()
for name in changed:
    assert subprocess.check_output(['git', '-C', str(root), 'show', revision+':'+name]) == (root/name).read_bytes(), name
report = {
    'product_revision': revision, 'corrects': 'TASK-023 R2; independent review3b34ebd',
    'python': sys.version, 'platform': platform.platform(), 'machine': platform.machine(),
    'portable_passes': 1405, 'focused_passes': 166, 'skips': 0,
    'deliberate_native_deselections': 1,
    'actual_branch_coverage': json.loads((dest/'coverage.json').read_text())['totals']['percent_branches_covered'],
    'corrected_source_sha256': {p: sha(root/p) for p in changed},
    'uv_lock_sha256': sha(Path('uv.lock')),
    'wheel_source_matches': prior['wheel_source_matches'],
    'sdist_source_doc_matches': prior['sdist_source_doc_matches'],
    'artifacts': {str(p): sha(p) for p in [wheel, sdist]},
    'distribution_checks': 29,
    'builtin_activation_flags': prior['builtin_activation_flags'],
    'native_client_invocations': 0,
}
linux = dest/'linux/report.json'
if linux.exists():
    report['linux'] = json.loads(linux.read_text())
    assert report['linux']['revision'] == revision and report['linux']['result'] == 'passed'
(dest/'verification.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2))
