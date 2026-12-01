"""Existing fixture test against old and current route functions; no Native execution."""
import json
import subprocess
import tempfile
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

import pytest
from tests.unit.test_native_isolation import (
    test_family_fixture_never_exposes_partial_command_to_its_native_reader as check,
)

source = Path.cwd() / "tests/native/opencode/family_controller.py"
old = subprocess.check_output(
    ["git", "show", "2e42441d:works/tests/native/opencode/family_controller.py"], text=True
)
original_read = Path.read_text
results = []
for label in ("old", "corrected"):
    with tempfile.TemporaryDirectory(prefix="task018-route-control-") as directory:
        with pytest.MonkeyPatch.context() as patch:
            if label == "old":
                patch.setattr(Path, "read_text", lambda path, *a, **k:
                              old if path == source else original_read(path, *a, **k))
            try:
                check(Path(directory), patch)
            except json.JSONDecodeError:
                assert label == "old"
                results.append({"source": label, "result": "expected partial JSON failure"})
            else:
                assert label == "corrected"
                results.append({"source": label, "result": "passed"})
print(json.dumps(results, indent=2))
