"""Validate candidate files, then compile the private diagnostic; zero native calls."""
import hashlib
import json
import runpy
import sys
from pathlib import Path

import git_harness

source = json.loads(Path('/tmp/task044-source.json').read_text())
for name, digest in source['product_files'].items():
    assert hashlib.sha256((Path('/workspace') / name).read_bytes()).hexdigest() == digest, name
for name, digest in source['installed_files'].items():
    assert hashlib.sha256((Path(git_harness.__file__).parent.parent / name).read_bytes()).hexdigest() == digest, name
Path('/tmp/task044-source-verified.json').write_text(json.dumps({
    'product_matches': len(source['product_files']),
    'installed_matches': len(source['installed_files']),
    'native_calls': 0,
}) + '\n')
sys.argv = ['/tmp/task044-entry.py', '--prepare-only']
runpy.run_path(sys.argv[0], run_name='__main__')
