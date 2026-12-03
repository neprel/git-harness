"""Select current-version private artifacts for unchanged product distribution checks.

Run from works after uv build. Never executes a native harness or removes old builds.
"""

import shutil
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path

assert Path.cwd().name == "works"
version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
with tempfile.TemporaryDirectory(prefix="task028-codex-macos-dist-") as temporary:
    private = Path(temporary)
    private.chmod(0o700)
    for suffix in ("-py3-none-any.whl", ".tar.gz"):
        source = Path("dist") / f"git_harness-{version}{suffix}"
        target = private / source.name
        shutil.copyfile(source, target)
        target.chmod(0o600)
    with (
        zipfile.ZipFile(next(private.glob("*.whl"))) as wheel,
        tarfile.open(next(private.glob("*.tar.gz"))) as sdist,
    ):
        root = sdist.getnames()[0].split("/")[0]
        count = 0
        for path in Path("src/git_harness").rglob("*"):
            if path.suffix not in {".py", ".ts"}:
                continue
            key = path.relative_to("src").as_posix()
            raw = path.read_bytes()
            assert wheel.read(key) == raw, path
            assert sdist.extractfile(root + "/src/" + key).read() == raw, path
            count += 1
        print(f"Current source/wheel/sdist exact: {count} Python/TS files", flush=True)
    script = Path("scripts/verify_distribution.py").resolve()
    code = script.read_text()
    assert code.count('(product / "dist")') == 2
    code = code.replace('(product / "dist")', f"Path({str(private)!r})")
    exec(compile(code, str(script), "exec"), {"__name__": "__main__", "__file__": str(script)})
