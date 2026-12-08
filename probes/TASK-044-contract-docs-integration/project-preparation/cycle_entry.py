"""Original cycle runner; retain only its existing controlled evidence before cleanup."""

import json
import runpy
import shutil
import sys
from pathlib import Path

runpy.run_path("/tmp/task044-project-prepare.py")
import pytest  # noqa: E402

original = pytest.main
output = Path("/tmp/task044-project-cycle-evidence")


def retain(args, **kwargs):
    try:
        return original(args, **kwargs)
    finally:
        try:
            base = Path(args[args.index("--basetemp") + 1])
            roots = list(base.glob("*/cycle-evidence"))
            assert len(roots) <= 1
            output.mkdir()
            copied = []
            if roots:
                names = ["report.json", "observations/controller.json"]
                names += [
                    f"observations/{kind}-{phase}.json"
                    for kind in ("canonical", "native")
                    for phase in range(6)
                ]
                for name in names:
                    path = roots[0] / name
                    if path.is_file() and not path.is_symlink():
                        assert path.stat().st_size <= 2 * 1024**2
                        target = output / name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(path, target)
                        copied.append(name)
            (output / "export.json").write_text(json.dumps({"copied": copied}) + "\n")
        except Exception as error:
            output.mkdir(exist_ok=True)
            (output / "export-error.json").write_text(
                json.dumps({"error_class": type(error).__name__}) + "\n"
            )


pytest.main = retain
sys.argv = [
    "scripts/run_native.py",
    "--inside",
    "--manifest",
    "/opt/native/manifest.json",
    "--client",
    "codex",
    "--suite",
    "cycle",
    "--report",
    "/tmp/native-acceptance.json",
]
runpy.run_path("scripts/run_native.py", run_name="__main__")
