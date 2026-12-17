"""Candidate archive and isolated installed byte evidence; no Native clients."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from email.parser import Parser
from pathlib import Path

root = Path(__file__).resolve().parents[3]
product = root / 'works'
out = Path(__file__).resolve().parent
sha = lambda data: hashlib.sha256(data).hexdigest()
source = {
    str(p.relative_to(product / 'src')): sha(p.read_bytes())
    for p in sorted((product / 'src/git_harness').rglob('*'))
    if p.is_file() and p.suffix in {'.py', '.ts'}
}
assert len(source) == 112
wheel = product / 'dist/git_harness-1.0.5-py3-none-any.whl'
sdist = product / 'dist/git_harness-1.0.5.tar.gz'
artifacts = {str(p.relative_to(product)): {'bytes': p.stat().st_size, 'sha256': sha(p.read_bytes())}
             for p in (wheel, sdist)}
with zipfile.ZipFile(wheel) as w, tarfile.open(sdist) as t:
    prefix = 'git_harness-1.0.5/'
    wheel_runtime = {p for p in w.namelist() if p.startswith('git_harness/') and Path(p).suffix in {'.py', '.ts'}}
    assert wheel_runtime == set(source)
    for name, digest in source.items():
        raw = (product / 'src' / name).read_bytes()
        assert sha(raw) == digest and w.read(name) == raw
        assert t.extractfile(prefix + 'src/' + name).read() == raw
    docs = sorted(str(p.relative_to(product)) for p in (product / 'docs').glob('*.md'))
    assert len(docs) == 12
    auxiliary = [*docs, 'README.md', 'pyproject.toml', 'uv.lock', 'LICENSE', 'THIRD_PARTY_NOTICES.md']
    for name in auxiliary:
        assert t.extractfile(prefix + name).read() == (product / name).read_bytes()
    metadata = Parser().parsestr(w.read('git_harness-1.0.5.dist-info/METADATA').decode())
    assert metadata['Version'] == '1.0.5' and metadata['Name'] == 'git-harness'
    assert metadata.get_payload().strip() == (product / 'README.md').read_text().strip()
    for name in ('LICENSE', 'THIRD_PARTY_NOTICES.md'):
        selected = next(n for n in w.namelist() if n.endswith('/' + name))
        assert w.read(selected) == (product / name).read_bytes()
    assert 'git-harness = git_harness.cli:main' in w.read('git_harness-1.0.5.dist-info/entry_points.txt').decode()

prior = json.loads((out / 'prior-artifacts.json').read_text())
relocations = json.loads((out / 'prior-artifact-relocation.json').read_text())
for name, expected in prior.items():
    p = product / relocations.get(name, name)
    assert p.stat().st_size == expected['bytes'] and sha(p.read_bytes()) == expected['sha256']
previous = json.loads((root / 'probes/TASK-052-simple-compatible-hooks/candidate-artifact-proof.json').read_text())
legacy = {**previous['all_prior_artifacts_preserved'], **previous['artifacts']}
for name, expected in legacy.items():
    p = product / relocations.get(name, name)
    assert p.stat().st_size == expected['bytes'] and sha(p.read_bytes()) == expected['sha256'], name

uv = shutil.which('uv')
assert uv
installed = []
commands = []
cache = str(Path(os.environ.get('UV_CACHE_DIR', Path.home() / '.cache/uv')))
with tempfile.TemporaryDirectory(prefix='gh-task054-candidate-') as temporary:
    private = Path(temporary)
    home = private / 'home'
    home.mkdir()
    env = {'HOME': str(home), 'PATH': '/usr/bin:/bin', 'UV_CACHE_DIR': cache,
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull, 'PYTHONNOUSERSITE': '1'}
    def run(arguments):
        result = subprocess.run(arguments, cwd=private, env=env, capture_output=True, text=True)
        commands.append({'argv': [str(a) for a in arguments], 'exit': result.returncode})
        assert result.returncode == 0, result.stderr
        return result.stdout
    code = '''
import hashlib,json,git_harness
from pathlib import Path
from importlib import metadata
folder=Path(git_harness.__file__).resolve().parent
assert 'site-packages' in str(folder)
assert git_harness.__version__==metadata.version('git-harness')=='1.0.5'
files={str(p.relative_to(folder.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*') if p.is_file() and p.suffix in {'.py','.ts'}}
entries=[(p.name,p.value) for p in metadata.distribution('git-harness').entry_points if p.group=='console_scripts']
assert entries==[('git-harness','git_harness.cli:main')]
print(json.dumps({'files':files,'version':git_harness.__version__,'entrypoints':entries}))
'''
    for label, artifact in [('wheel', wheel), ('sdist', sdist)]:
        venv = private / label
        run([uv, '--no-config', 'venv', '--python', sys.executable, str(venv)])
        python = venv / 'bin/python'
        run([uv, '--no-config', 'pip', 'install', '--python', str(python), str(artifact)])
        state = json.loads(run([str(python), '-I', '-c', code]))
        assert state['files'] == source
        env['PATH'] = str(venv / 'bin') + ':/usr/bin:/bin'
        assert run([str(venv / 'bin/git-harness'), '--version']).strip() == 'git-harness 1.0.5'
        assert run(['/usr/bin/git', 'harness', '--version']).strip() == 'git-harness 1.0.5'
        assert run([str(python), '-I', '-m', 'git_harness', '--version']).strip() == 'git-harness 1.0.5'
        assert 'Normal run and explicit sync enable history' in run([str(venv / 'bin/git-harness'), 'prime'])
        assert 'without writing or launching' in run([str(venv / 'bin/git-harness'), 'run', '--help'])
        installed.append({'artifact': label, **state, 'runtime112_byte_exact': True,
                          'cli_git_module_prime_help_checks': 'PASS'})
result = {'version': '1.0.5', 'artifacts': artifacts, 'runtime112': source,
          'wheel_runtime_exact': True, 'sdist_runtime_exact': True, 'sdist17_auxiliary_exact': auxiliary,
          'wheel_README_metadata_and_licenses_exact': True, 'entrypoint_exact': True,
          'installed': installed, 'commands': commands, 'temporary_clean_installs_removed': True,
          'prior53_archives_preserved': len(prior), 'prior74_historical_files_preserved': len(legacy)}
(out / 'byte-install-proof.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'version': '1.0.5', 'artifacts': artifacts, 'runtime_files': len(source),
                  'both_clean_installs_exact': True, 'legacy_files_verified': len(legacy)}))
