"""Immutable pre-correction source with the new completed-spawn regressions."""
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

root = Path.cwd().parent
out = root / 'probes/TASK-013/launch-retirement'
out.mkdir(exist_ok=True)
revision = '1fad4b6850ec965aae21be36e444fd6983d75cf7'
with tempfile.TemporaryDirectory(prefix='task013-launch-retirement-control-') as directory:
    raw = subprocess.check_output(['git', '-C', str(root), 'archive', revision, 'works'])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        archive.extractall(directory, filter='data')
    works = Path(directory) / 'works'
    for path in ('tests/unit/test_activation.py', 'tests/integration/test_run_command.py', 'tests/support/activation_run_program.py'):
        (works / path).write_bytes((root / 'works' / path).read_bytes())
    fixture = works / 'tests/support/workspace.py'
    fixture.write_text(fixture.read_text().replace('PATH=str(self.bin), TERM=', 'PATH=str(self.bin), PYTHONPATH=' + repr(str(works / 'src')) + ', TERM='))
    environment = {**os.environ, 'PYTHONPATH': str(works / 'src') + os.pathsep + str(works)}
    selection = 'core_owned_child_can_replace or completed_launch_retires or unverified_spawn_intent or launch_intent_replaced or incomplete_enrollment_keeps or launch_lease_blocks or native_exit_keeps_replacement'
    args = ['tests/unit/test_activation.py', 'tests/integration/test_run_command.py', '-k', selection, '--no-cov', '-q', '--tb=short']
    code = 'import pathlib,git_harness,pytest; assert pathlib.Path(git_harness.__file__).is_relative_to(' + repr(str(works / 'src')) + '); raise SystemExit(pytest.main(' + repr(args) + '))'
    result = subprocess.run([sys.executable, '-c', code], cwd=works, env=environment, capture_output=True, text=True, timeout=60)
    (out / 'original-control.log').write_text(result.stdout + result.stderr)
    assert result.returncode == 1, (result.returncode, result.stdout, result.stderr)
    assert '4 failed, 11 passed' in result.stdout, result.stdout
    summary = {'source_revision': revision, 'origin_assertion': 'old archive src verified before pytest', 'exit': result.returncode, 'result': '4 expected failures, 11 preservation passes'}
    (out / 'original-control.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary))
