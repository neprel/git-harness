"""Repackage unchanged accepted partial-A files; never run a native client."""

import hashlib
import json
import sys
import tarfile
from pathlib import Path

product = Path.cwd()
assert product.name == "works"
probe = product.parent / "probes/TASK-014"
source = probe / "installed-core-native-result-r2"
manifest_file = probe / "remaining-b-fixture-files.json"
manifest = json.loads(manifest_file.read_text())
destination = product / "dist" / sys.argv[1]
assert destination.parent == product / "dist" and not destination.exists()
destination.mkdir()
with tarfile.open(destination / "source-A.tar", "w") as archive:
    for name, expected in manifest["files"].items():
        path = source / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
        archive.add(path, arcname=name, recursive=False)
    archive.add(manifest_file, arcname="source-files.json", recursive=False)
print(hashlib.sha256((destination / "source-A.tar").read_bytes()).hexdigest())
