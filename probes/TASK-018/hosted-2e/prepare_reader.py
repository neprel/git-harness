"""COPY-only instrumentation on exact reviewed ordinary fixture; Native zero."""
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

probe = Path.cwd().parent / "probes/TASK-018/hosted-2e"
base = json.loads((probe / "owned-decline-image.json").read_text())["image"]
assert base == "sha256:9a42c6d4c2a52a18a1827173bdade2efca05cf8875f309bf037de12fa9747afc"
base_tag = "git-harness-task018-owned-decline:current"
assert subprocess.check_output(["docker", "image", "inspect", "--format", "{{.Id}}", base_tag], text=True).strip() == base
names = ("reader_observer.py", "reader_strace.py", "reader_plugin.py", "reader_control_inner.py")
with tempfile.TemporaryDirectory(prefix="task018-reader-build-") as temporary:
    context = Path(temporary)
    for name in names:
        shutil.copy2(probe / name, context / name)
    launcher = context / "reader-strace"
    launcher.write_text('#!/bin/sh\nexec /workspace/works/.venv/bin/python -I -B /opt/reader/reader_strace.py "$@"\n')
    launcher.chmod(0o755)
    (context / "Dockerfile").write_text("FROM " + base_tag + "\nCOPY . /opt/reader/\n")
    with (probe / "reader-build.log").open("w") as output:
        subprocess.run(["docker", "build", "--network", "none", "--tag", "git-harness-task018-reader:current", "--iidfile", str(context / "image.id"), str(context)], stdout=output, stderr=subprocess.STDOUT, check=True, timeout=60)
    record = {"base": base, "image": (context / "image.id").read_text().strip(), "probe_sha256": {name: hashlib.sha256((probe / name).read_bytes()).hexdigest() for name in names}, "native_invocations": 0, "works_unchanged": True}
    (probe / "reader-image.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record))
