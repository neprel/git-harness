"""Run the existing distribution verifier with only the current artifact pair."""

import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

product = Path.cwd()
assert product.name == "works"
destination = product.parent / "probes/TASK-018/hosted-portable-fixes"
artifacts = [product / "dist/git_harness-1.0.0-py3-none-any.whl",
             product / "dist/git_harness-1.0.0.tar.gz"]
with tempfile.TemporaryDirectory(prefix="task018-portable-package-") as temporary:
    clean = Path(temporary) / "works"
    shutil.copytree(product, clean, ignore=shutil.ignore_patterns(
        ".venv", "dist", "__pycache__", ".pytest_cache", ".ruff_cache",
        ".coverage", "reports", ".native-tools"))
    (clean / "dist").mkdir()
    for artifact in artifacts:
        shutil.copy2(artifact, clean / "dist" / artifact.name)
    with (destination / "distribution.log").open("w") as output:
        subprocess.run([sys.executable, "scripts/verify_distribution.py"],
                       cwd=clean, stdout=output, stderr=subprocess.STDOUT, check=True)
    with zipfile.ZipFile(artifacts[0]) as wheel, tarfile.open(artifacts[1]) as sdist:
        names = [name for name in wheel.namelist() if name.startswith("git_harness/")]
        for name in names:
            source = (product / "src" / name).read_bytes()
            assert wheel.read(name) == source
            member = sdist.extractfile("git_harness-1.0.0/src/" + name)
            assert member is not None and member.read() == source
    record = {"runtime_files_exact": len(names), "artifacts": {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in artifacts}}
    (destination / "package.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record))
