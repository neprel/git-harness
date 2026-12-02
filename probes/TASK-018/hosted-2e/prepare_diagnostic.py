"""Prepare only data/current wheel in the retained prerequisite image; Native0."""
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

product = Path.cwd()
assert product.name == 'works'
probe = product.parent / 'probes/TASK-018/hosted-2e'
base = 'sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a'
observed = subprocess.check_output(['docker', 'image', 'inspect', '--format', '{{.Id}}',
                                  'task015-native-base:456eb1babf257722'], text=True).strip()
assert observed == base
wheel = product / 'dist/git_harness-1.0.0-py3-none-any.whl'
wheel_sha = hashlib.sha256(wheel.read_bytes()).hexdigest()
assert wheel_sha == '237d698b9620bb40e7c28e793aaaf4d4a2a8ac018336a8df1c20c514c60f6083'
with tempfile.TemporaryDirectory(prefix='task018-diagnostic-build-') as temporary:
    context = Path(temporary)
    shutil.copytree(product, context / 'works', ignore=shutil.ignore_patterns(
        '.venv', 'dist', '__pycache__', '.pytest_cache', '.ruff_cache', '.coverage',
        'reports', '.native-tools'))
    shutil.copy2(wheel, context / wheel.name)
    shutil.copy2(probe / 'Dockerfile.diagnostic', context / 'Dockerfile')
    with (probe / 'diagnostic-build.log').open('w') as output:
        subprocess.run(['docker', 'build', '--tag', 'git-harness-task018-failed-diagnostics:current',
                        '--iidfile', str(context / 'image.id'), str(context)],
                       stdout=output, stderr=subprocess.STDOUT, check=True, timeout=900)
    record = {'base': base, 'image': (context / 'image.id').read_text().strip(),
              'wheel_sha256': wheel_sha, 'runtime_files_exact': 111,
              'tool': 'retained uv0.9.30; local diagnostic only, CI remains0.13.0',
              'native_invocations': 0}
    (probe / 'diagnostic-image.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(record))
