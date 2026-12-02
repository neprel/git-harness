"""Build exact tracked works in clean staging; keep existing dist and Native state."""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

product = Path.cwd()
assert product.name == "works"
repo = product.parent
probe = repo / "probes/TASK-018/hosted-2e"
revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
root = Path(tempfile.mkdtemp(prefix="task018-final-package-"))
Path("/tmp/task018-final-package-location").write_text(str(root))
archive = subprocess.check_output(["git", "archive", revision, "works"], cwd=repo)
with tarfile.open(fileobj=io.BytesIO(archive)) as source:
    source.extractall(root, filter="data")
staged = root / "works"
with (probe / "final-package-build.log").open("w") as output:
    subprocess.run(["uv", "build", "--offline"], cwd=staged, stdout=output, stderr=subprocess.STDOUT, check=True, timeout=120)
with (probe / "final-package-verify.log").open("w") as output:
    subprocess.run([sys.executable, str(staged / "scripts/verify_distribution.py")], cwd=staged, stdout=output, stderr=subprocess.STDOUT, check=True, timeout=600)
result = json.loads((probe / "final-package-verify.log").read_text().splitlines()[-1])
assert result["result"] == "passed" and result["checks"] == 29
(wheel,) = (staged / "dist").glob("*.whl")
(sdist,) = (staged / "dist").glob("*.tar.gz")
runtime = sorted(p for p in (staged / "src/git_harness").rglob("*") if p.suffix in {".py", ".ts", ".js"})
assert len(runtime) == 111
with zipfile.ZipFile(wheel) as built_wheel, tarfile.open(sdist) as built_sdist:
    prefix = built_sdist.getmembers()[0].name.split("/")[0]
    for path in runtime:
        relative = path.relative_to(staged / "src").as_posix()
        assert built_wheel.read(relative) == path.read_bytes()
        assert built_sdist.extractfile(prefix + "/src/" + relative).read() == path.read_bytes()
record = {
    "source_revision": revision,
    "checks": 29,
    "result": "passed",
    "native_invocations": 0,
    "runtime_files_exact_source_wheel_sdist": 111,
    "artifacts": {p.name: {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in (wheel, sdist)},
    "existing_dist_unchanged": True,
    "scope": "local clean-staging packaging verification; not hosted release artifacts",
}
(probe / "final-package.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record))
