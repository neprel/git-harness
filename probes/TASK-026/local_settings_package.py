import hashlib
import json
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

root = Path.cwd()
artifacts = Path("/tmp/task026-local-settings-dist")
wheel = next(artifacts.glob("*.whl"))
sdist = next(artifacts.glob("*.tar.gz"))
with zipfile.ZipFile(wheel) as w, tarfile.open(sdist) as s:
    base = s.getnames()[0].split("/")[0]
    sources = list((root / "src/git_harness").rglob("*.py")) + list(
        (root / "src/git_harness").rglob("*.ts")
    )
    for p in sources:
        rel = p.relative_to(root / "src").as_posix()
        assert w.read(rel) == p.read_bytes(), rel
        assert s.extractfile(base + "/src/" + rel).read() == p.read_bytes(), rel
    assert not any(n.startswith(("tests/", "probes/")) for n in w.namelist())
    with tempfile.TemporaryDirectory(prefix="task026-interface-wheel-") as temporary:
        w.extractall(temporary)
        code = (
            "import sys;sys.path.insert(0,sys.argv[1]);"
            "from git_harness.harnesses import HARNESSES;"
            "assert 'antigravity' in HARNESSES;"
            "assert not HARNESSES['antigravity'].capabilities.supported;print('wheel import PASS')"
        )
        r = subprocess.run(
            [sys.executable, "-I", "-B", "-c", code, temporary],
            capture_output=True,
            text=True,
            timeout=5,
        )
        assert r.returncode == 0, r.stderr
report = {
    "artifacts": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (wheel, sdist)},
    "exact_wheel_sdist_source": True,
    "source_files": len(sources),
    "wheel_import": True,
    "native_executions": 0,
}
(root.parent / "probes/TASK-026/local-settings-package.json").write_text(
    json.dumps(report, indent=2) + "\n"
)
print(json.dumps(report))
