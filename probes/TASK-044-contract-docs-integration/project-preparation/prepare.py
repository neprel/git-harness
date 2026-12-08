"""Zero-Native correspondence and compile/import check in the prepared image."""

import hashlib
import json
import sys
from pathlib import Path

import git_harness

source = json.loads(Path("/tmp/task044-project-source.json").read_text())
counts = {}
for label, base, files in (
    ("source", Path("/workspace"), source["product_files"]),
    ("installed", Path(git_harness.__file__).parent.parent, source["installed_files"]),
):
    for name, digest in files.items():
        assert hashlib.sha256((base / name).read_bytes()).hexdigest() == digest, name
    counts[label] = len(files)
for name in source["changed_from_parent"]:
    path = Path("/workspace") / name
    compile(path.read_bytes(), str(path), "exec")
sys.path.insert(0, "/workspace/works")
from tests.native import cycle_controller, cycle_profiles  # noqa: E402

assert callable(cycle_controller.Cycle.initialize_antigravity)
assert callable(cycle_profiles.prepare)
Path("/tmp/task044-project-prepare.json").write_text(
    json.dumps({"matches": counts, "compile_import": True, "native_executions": 0}) + "\n"
)
