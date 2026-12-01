"""Probe-only workflow cleanup/exit checks. Execute Python, never a native client."""

import json
import pathlib
import shlex
import subprocess
import tempfile

root = pathlib.Path.cwd().parent
assert pathlib.Path.cwd() == root / "works"
probe = root / "probes/TASK-018/native-hosted"
workflow = json.loads((root / ".github/workflows/_native-acceptance.yml").read_text())
script = next(
    step["run"]
    for step in workflow["jobs"]["native-acceptance"]["steps"]
    if step.get("name", "").startswith("Run each adapter once")
)
# Existing named test prerequisite image; do not create/remove image tags.
image = "sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a"
original = (
    "run --locked --offline --no-sync python scripts/run_native.py --inside "
    '--manifest /opt/native/manifest.json --client "$harness_client" '
    '--suite "$harness_suite" --report /tmp/native-acceptance.json'
)
assert script.count(original) == 1
results = []
for label, code, broken_report_path in (
    ("0", 0, False),
    ("7", 7, False),
    ("reports-file", 0, True),
):
    program = (
        'import json,pathlib,sys,os;case=os.environ["CONTROL_CASE"];'
        f'code={code} if case=="claude" else 0;'
        'pathlib.Path("/tmp/native-acceptance.json").write_text('
        'json.dumps({"case":case,"synthetic_python_exit":code,"native_invocations":0}));'
        'sys.exit(code)'
    )
    controlled = (
        script.replace(original, "-I -S -c " + shlex.quote(program))
        .replace("--entrypoint /usr/local/bin/uv", "--entrypoint /usr/local/bin/python")
        .replace("git-harness-native-acceptance:all", shlex.quote(image))
        .replace("docker create --network", 'docker create --env "CONTROL_CASE=$harness_case" --network')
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
            timeout=60,
        )
        exported = list((work / "reports").glob("native-acceptance-*.json")) if not broken_report_path else []
        report_exported = len(exported) == 6
        assert report_exported is not broken_report_path
        if report_exported:
            assert {path.stem.removeprefix("native-acceptance-") for path in exported} == {
                "codex", "claude", "opencode", "pi", "antigravity", "cycle"}
            for path in exported:
                value = json.loads(path.read_text())
                assert value["synthetic_python_exit"] == (code if value["case"] == "claude" else 0)
                (probe / f"python-exit-{label}-{path.name}").write_bytes(path.read_bytes())

    (probe / f"python-exit-{label}.stdout").write_bytes(result.stdout)
    (probe / f"python-exit-{label}.stderr").write_bytes(result.stderr)
    after = subprocess.check_output(["docker", "ps", "-aq", "--no-trunc"]).splitlines()
    assert before == after, "control left a container or changed unrelated state"
    assert result.returncode == (0 if code == 0 and not broken_report_path else 1)
    results.append(
        dict(
            configured_claude_exit=code,
            workflow_exit=result.returncode,
            report_path_regular_file=broken_report_path,
            report_exported=report_exported,
            cases=6,
            container_absence_verified=True,
            native_invocations=0,
        )
    )
(probe / "python-container-controls.json").write_text(json.dumps(results, indent=2) + "\n")
