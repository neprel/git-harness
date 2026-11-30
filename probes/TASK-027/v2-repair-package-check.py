"""Run the unchanged distribution verifier against uniquely staged artifacts."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

product = Path.cwd()
probe = product.parent / 'probes/TASK-027/v2-repair-package'
probe.mkdir()
artifacts = product / 'dist/task027-v2-repair'
wheel = next(artifacts.glob('*.whl'))
sdist = next(artifacts.glob('*.tar.gz'))
report = {'native_client_invocations': 0, 'source_wheel_sdist': []}
with zipfile.ZipFile(wheel) as archive, tarfile.open(sdist) as tar:
    top = tar.getnames()[0].split('/')[0]
    for source in sorted((product / 'src/git_harness').rglob('*')):
        if source.suffix not in {'.py', '.ts'}:
            continue
        name = str(source.relative_to(product / 'src'))
        raw = source.read_bytes()
        assert archive.read(name) == tar.extractfile(top + '/src/' + name).read() == raw
        report['source_wheel_sdist'].append({'path': name, 'sha256': hashlib.sha256(raw).hexdigest()})
report['artifacts'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (wheel, sdist)}
with tempfile.TemporaryDirectory(prefix='task027-v2-repair-package-') as temporary:
    stage = Path(temporary) / 'works'
    (stage / 'scripts').mkdir(parents=True)
    (stage / 'dist').mkdir()
    for source in (wheel, sdist):
        shutil.copy2(source, stage / 'dist' / source.name)
    for name in ('pyproject.toml',):
        shutil.copy2(product / name, stage / name)
    shutil.copytree(product / 'tests', stage / 'tests', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    script = product / 'scripts/verify_distribution.py'
    copied = stage / 'scripts/verify_distribution.py'
    shutil.copy2(script, copied)
    assert copied.read_bytes() == script.read_bytes()
    result = subprocess.run([sys.executable, str(copied)], cwd=stage, capture_output=True, text=True, timeout=190)
    (probe / 'distribution.log').write_text(result.stdout + result.stderr)
    report['distribution_exit'] = result.returncode
    assert result.returncode == 0, result.stderr
    report['distribution'] = json.loads(result.stdout.strip().splitlines()[-1])
    uv = shutil.which('uv')
    venv = stage / 'clean-wheel'
    environment = {**os.environ, 'UV_OFFLINE': '1'}
    commands = [
        [uv, 'venv', '--python', sys.executable, str(venv)],
        [uv, 'pip', 'install', '--python', str(venv / 'bin/python'), str(wheel), 'pytest'],
        [str(venv / 'bin/python'), '-m', 'pytest', '-q', '-c', os.devnull,
         str(stage / 'tests/unit/test_claude_channel.py'),
         str(stage / 'tests/unit/test_claude_configuration.py'),
         str(stage / 'tests/unit/test_claude_managed.py'),
         str(stage / 'tests/unit/test_claude_supervisor.py'),
         str(stage / 'tests/unit/test_claude_read_context.py'),
         str(stage / 'tests/unit/test_claude_history.py'),
         str(stage / 'tests/unit/test_claude_channel_history.py'),
         str(stage / 'tests/unit/test_claude_channel_end.py'),
         str(stage / 'tests/unit/test_claude_channel_native_suite.py'),
         str(stage / 'tests/unit/test_claude_channel_native_proof.py'),
         str(stage / 'tests/unit/test_claude_native_gate.py'),
         str(stage / 'tests/unit/test_claude_support.py'),
         str(stage / 'tests/integration/test_claude_finalization.py'),
         str(stage / 'tests/integration/test_message.py'),
         str(stage / 'tests/unit/test_pi_native_suite.py')],
    ]
    for index, argv in enumerate(commands):
        checked = subprocess.run(argv, cwd=stage, env=environment, capture_output=True, text=True, timeout=60)
        (probe / f'clean-wheel-{index}.log').write_text(checked.stdout + checked.stderr)
        assert checked.returncode == 0, checked.stderr + checked.stdout
    count = int(re.search(r'(\d+) passed', checked.stdout)[1])
    report['clean_wheel_regressions'] = count
(probe / 'package-report.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({'distribution': report['distribution'], 'clean_wheel_regressions':count,
                  'exact_source_wheel_sdist_files':len(report['source_wheel_sdist'])}))
