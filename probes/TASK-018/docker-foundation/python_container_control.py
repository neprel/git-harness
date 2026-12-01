"""Probe-only workflow cleanup/exit checks. Execute Python, never a native client."""

import json
import pathlib
import shlex
import subprocess

root = pathlib.Path.cwd().parent
assert pathlib.Path.cwd() == root / "works"
probe = root / "probes/TASK-018/docker-foundation"
workflow = json.loads((root / ".github/workflows/_native-foundation.yml").read_text())
script = next(
    step["run"]
    for step in workflow["jobs"]["native-foundation"]["steps"]
    if step.get("name", "").startswith("Verify pinned versions only")
)
# Existing named test prerequisite image; do not create/remove image tags.
image = "sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a"
original = (
    "run --locked --offline --no-sync python scripts/run_native.py --inside "
    '--manifest /opt/native/manifest.json --client "$NATIVE_CLIENT" '
    "--suite foundation --report /tmp/native-foundation.json"
)
assert script.count(original) == 1
results = []
for code in (0, 7):
    report = probe / f"python-exit-{code}.json"
    program = (
        'import json,pathlib,sys;pathlib.Path("/tmp/native-foundation.json").write_text('
        f'json.dumps({{"synthetic_python_exit":{code},"native_invocations":0}}));'
        f"sys.exit({code})"
    )
    controlled = (
        script.replace(original, "-I -S -c " + shlex.quote(program))
        .replace("--entrypoint /usr/local/bin/uv", "--entrypoint /usr/local/bin/python")
        .replace('"git-harness-native-foundation:$NATIVE_CLIENT"', shlex.quote(image))
        .replace("reports/native-foundation.json", shlex.quote(str(report)))
        .replace("mkdir -p reports", ":")
    )
    before = subprocess.check_output(["docker", "ps", "-aq", "--no-trunc"]).splitlines()
    result = subprocess.run(
        ["/bin/bash", "-e", "-o", "pipefail", "-c", controlled],
        capture_output=True,
        timeout=30,
    )
    (probe / f"python-exit-{code}.stdout").write_bytes(result.stdout)
    (probe / f"python-exit-{code}.stderr").write_bytes(result.stderr)
    after = subprocess.check_output(["docker", "ps", "-aq", "--no-trunc"]).splitlines()
    assert before == after, "control left a container or changed unrelated state"
    assert result.returncode == (0 if code == 0 else 1)
    assert json.loads(report.read_text())["synthetic_python_exit"] == code
    results.append(
        dict(
            python_exit=code,
            workflow_exit=result.returncode,
            report_exported=True,
            container_absence_verified=True,
            native_invocations=0,
        )
    )
(probe / "python-container-controls.json").write_text(json.dumps(results, indent=2) + "\n")
