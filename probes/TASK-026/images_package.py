import hashlib
import json
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

label = sys.argv[1] if len(sys.argv) > 1 else "images"
assert label in ("images", "images-context", "compaction", "fallback")

root = Path.cwd()
artifacts = Path(f"/tmp/task026-{label}-dist")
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
            "from git_harness.harnesses.antigravity import native;"
            "from git_harness.harnesses.base import Capability;"
            "assert HARNESSES['antigravity'].capabilities.supported == "
            "(frozenset({Capability.CONFIGURE}) if native.SUPPORTED else frozenset());"
            "print('wheel import PASS')"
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
(root.parent / f"probes/TASK-026/{label}-package.json").write_text(
    json.dumps(report, indent=2) + "\n"
)
print(json.dumps(report))
