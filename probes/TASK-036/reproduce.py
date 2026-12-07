"""Ordinary Docker controls for the existing nested CI cancellation/copy route.

Run from works/ with locked uv. No native executable is invoked. The TERM model
targets only the outer shell; this is not an assertion about GitHub's signals.
"""

import argparse
import hashlib
import json
import os
import shlex
import signal
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[2]
IMAGE = "git-harness-task030-native:local"
PYTHON = "/workspace/works/.venv/bin/python"
PAYLOAD = """import json,os,sys
from pathlib import Path
p=Path(sys.argv[1])
p.write_text(json.dumps({'result':'incomplete','case':'ordinary-control','phase':'ready'}))
os.mkfifo('/tmp/release')
print('ORDINARY_READY',flush=True)
with open('/tmp/release') as control:
    action=control.read()
if action=='missing':
    p.unlink()
    sys.exit(0)
code=int(action)
pending=p.with_suffix('.pending')
pending.write_text(json.dumps({'tests':1,'failures':int(code!=0),'errors':0,'skipped':0,'exit':code}))
pending.replace(p)
sys.exit(code)
"""


def docker(*args, check=True):
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=check)


def until(predicate, alive):
    while not predicate():
        if not alive():
            raise RuntimeError("controlled process ended before the required observation")
        time.sleep(0.01)


def existing_step(ref):
    source = (
        subprocess.check_output(
            ["git", "show", ref + ":.github/workflows/ci.yml"], cwd=ROOT, text=True
        )
        if ref
        else (ROOT / ".github/workflows/ci.yml").read_text()
    )
    workflow = json.loads(source)
    return next(
        step["run"]
        for step in workflow["jobs"]["native-linux"]["steps"]
        if "NATIVE_CASE" in step.get("run", "")
    )


def run(mode, ref, expect_visible):
    with tempfile.TemporaryDirectory(prefix="task036-route-") as folder:
        work = Path(folder)
        cid_file, pid_file, finished = (work / name for name in ("cid", "inner-pid", "finished"))
        name = "task036-ordinary-" + uuid.uuid4().hex
        original = existing_step(ref)
        script = original.replace(
            "for harness_case in codex claude opencode pi antigravity cycle; do",
            "for harness_case in antigravity; do",
        )
        create = next(line for line in script.splitlines() if line.startswith("harness_container="))
        report_expression = create.rsplit(" --report ", 1)[1][:-1]
        report_parts = shlex.split(report_expression)
        assert len(report_parts) == 1
        container_report = report_parts[0].replace("$harness_case", "antigravity")
        replacement = (
            create.split(" --entrypoint ")[0]
            + f" --name {name} --entrypoint {PYTHON} {IMAGE} -I -B -c {shlex.quote(PAYLOAD)}"
            + " "
            + report_expression
            + ")"
        )
        script = script.replace(create, replacement)
        script = script.replace(
            replacement,
            f"printf '%s\\n' \"$$\" > {shlex.quote(str(pid_file))}\n"
            + replacement
            + f"\nprintf '%s\\n' \"$harness_container\" > {shlex.quote(str(cid_file))}",
        )
        script = script.replace(
            '  exit "$harness_result"',
            f"  printf '%s\\n' \"$harness_result\" > {shlex.quote(str(finished))}\n"
            + '  exit "$harness_result"',
        )
        script_path = work / "step.sh"
        script_path.write_text(script)
        cid = None
        inner = None
        with (work / "stdout").open("wb") as out, (work / "stderr").open("wb") as err:
            outer = subprocess.Popen(
                ["bash", "--noprofile", "--norc", "-e", "-o", "pipefail", str(script_path)],
                cwd=work,
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=err,
                start_new_session=True,
            )
            try:
                until(
                    lambda: "ORDINARY_READY" in (work / "stdout").read_text(),
                    lambda: outer.poll() is None,
                )
                cid = cid_file.read_text().strip()
                assert docker("inspect", "--format", "{{.Name}}", cid).stdout.strip() == "/" + name
                inner = psutil.Process(int(pid_file.read_text()))
                stub = json.loads(docker("exec", cid, "cat", container_report).stdout)
                assert stub["result"] == "incomplete"
                report = work / "reports/native-acceptance-antigravity.json"
                at_ready = json.loads(report.read_text()) if report.exists() else None
                if at_ready is not None:
                    assert at_ready == stub and "exit" not in at_ready
                if mode == "outer-term":
                    os.kill(outer.pid, signal.SIGTERM)
                    root_exit = outer.wait()
                    at_upload = report.exists()
                    upload_report = json.loads(report.read_text()) if at_upload else None
                    still_running = docker(
                        "inspect", "--format", "{{.State.Running}}", cid
                    ).stdout.strip()
                    assert root_exit != 0 and still_running == "true"
                    # Model later owned-orphan cleanup AFTER the host upload snapshot.
                    docker("kill", "--signal", "TERM", cid)
                    until(
                        lambda: finished.exists() and finished.read_text().strip() != "",
                        lambda: inner.is_running() and inner.status() != psutil.STATUS_ZOMBIE,
                    )
                    final = json.loads(report.read_text())
                    assert at_upload is expect_visible and final["result"] == "incomplete"
                    if at_upload:
                        assert upload_report == stub and "exit" not in upload_report
                    result = dict(
                        mode=mode,
                        outer_exit=root_exit,
                        in_container_stub=True,
                        host_report_at_upload=at_upload,
                        report_at_upload=upload_report,
                        container_running_at_upload=True,
                        later_report=final,
                        nested_finish_exit=int(finished.read_text()),
                    )
                else:
                    code = (
                        "0" if mode == "success" else "missing" if mode == "missing-report" else "7"
                    )
                    docker(
                        "exec",
                        cid,
                        PYTHON,
                        "-I",
                        "-B",
                        "-c",
                        "with open('/tmp/release','w') as f: f.write(" + repr(code) + ")",
                    )
                    root_exit = outer.wait()
                    assert root_exit == (0 if mode == "success" else 1)
                    if mode == "missing-report":
                        assert not report.exists()
                        final = None
                    else:
                        final = json.loads(report.read_text())
                        assert final["exit"] == int(code)
                    result = dict(
                        mode=mode,
                        outer_exit=root_exit,
                        report=final,
                        nested_finish_exit=int(finished.read_text()),
                    )
                assert docker("inspect", cid, check=False).returncode != 0
                result["owned_container_removed"] = True
                result["initial_host_report"] = at_ready
                result["workflow_ref"] = ref or "working-tree"
                result["workflow_step_sha256"] = hashlib.sha256(original.encode()).hexdigest()
                return result
            finally:
                if cid is None and cid_file.exists():
                    cid = cid_file.read_text().strip()
                if cid:
                    docker("rm", "--force", cid, check=False)
                if outer.poll() is None:
                    outer.kill()
                    outer.wait()
                if inner is not None:
                    try:
                        if inner.is_running() and inner.status() != psutil.STATUS_ZOMBIE:
                            inner.kill()  # psutil checks the captured identity before signaling.
                    except psutil.NoSuchProcess:
                        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("success", "failure", "outer-term", "missing-report"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workflow-ref", help="read frozen workflow from Git, else current file")
    parser.add_argument("--expect-visible", action="store_true")
    args = parser.parse_args()
    result = run(args.mode, args.workflow_ref, args.expect_visible)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
