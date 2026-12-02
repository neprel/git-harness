"""Probe-only workflow cleanup/exit checks. Execute Python, never a native client."""

import json
import pathlib
import shlex
import subprocess
import tempfile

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
for label, code, broken_report_path in (
    ("0", 0, False),
    ("7", 7, False),
    ("reports-file", 0, True),
):
    program = (
        'import json,pathlib,sys;pathlib.Path("/tmp/native-foundation.json").write_text('
        f'json.dumps({{"synthetic_python_exit":{code},"native_invocations":0}}));'
        f"sys.exit({code})"
    )
    controlled = (
        script.replace(original, "-I -S -c " + shlex.quote(program))
        .replace("--entrypoint /usr/local/bin/uv", "--entrypoint /usr/local/bin/python")
        .replace('"git-harness-native-foundation:$NATIVE_CLIENT"', shlex.quote(image))
    )
    before = subprocess.check_output(["docker", "ps", "-aq", "--no-trunc"]).splitlines()
    with tempfile.TemporaryDirectory(prefix="task018-python-docker-") as temporary:
        work = pathlib.Path(temporary)
        if broken_report_path:
            (work / "reports").write_text("controlled nondirectory\n")
        result = subprocess.run(
            ["/bin/bash", "-e", "-o", "pipefail", "-c", controlled],
            cwd=work,
            capture_output=True,
            timeout=30,
        )
        exported = work / "reports/native-foundation.json"
        report_exported = exported.is_file()
        assert report_exported is not broken_report_path
        if report_exported:
            assert json.loads(exported.read_text())["synthetic_python_exit"] == code
            (probe / f"python-exit-{label}.json").write_bytes(exported.read_bytes())
    (probe / f"python-exit-{label}.stdout").write_bytes(result.stdout)
    (probe / f"python-exit-{label}.stderr").write_bytes(result.stderr)
    after = subprocess.check_output(["docker", "ps", "-aq", "--no-trunc"]).splitlines()
    assert before == after, "control left a container or changed unrelated state"
    assert result.returncode == (0 if code == 0 and not broken_report_path else 1)
    results.append(
        dict(
            python_exit=code,
            workflow_exit=result.returncode,
            report_path_regular_file=broken_report_path,
            report_exported=report_exported,
            container_absence_verified=True,
            native_invocations=0,
        )
    )
(probe / "python-container-controls.json").write_text(json.dumps(results, indent=2) + "\n")
