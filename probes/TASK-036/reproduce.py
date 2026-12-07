"""Ordinary Docker controls for the existing nested CI cancellation/copy route.

Run from works/ with locked uv. No native executable is invoked. The TERM model
targets only the outer shell; this is not an assertion about GitHub's signals.
"""

import argparse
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
p=Path('/tmp/native-acceptance.json')
p.write_text(json.dumps({'result':'incomplete','case':'ordinary-control','phase':'ready'}))
os.mkfifo('/tmp/release')
print('ORDINARY_READY',flush=True)
with open('/tmp/release') as control:
    code=int(control.read())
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


def existing_step():
    workflow = json.loads((ROOT / ".github/workflows/ci.yml").read_text())
    return next(
        step["run"]
        for job in workflow["jobs"].values()
        for step in job.get("steps", [])
        if "native-acceptance.json" in step.get("run", "") and "NATIVE_CASE" in step["run"]
    )


def run(mode):
    with tempfile.TemporaryDirectory(prefix="task036-route-") as folder:
        work = Path(folder)
        cid_file, pid_file, finished = (work / name for name in ("cid", "inner-pid", "finished"))
        name = "task036-ordinary-" + uuid.uuid4().hex
        script = existing_step().replace(
            "for harness_case in codex claude opencode pi antigravity cycle; do",
            "for harness_case in antigravity; do",
        )
        create = next(line for line in script.splitlines() if line.startswith("harness_container="))
        replacement = (
            create.split(" --entrypoint ")[0]
            + f" --name {name} --entrypoint {PYTHON} {IMAGE} -I -B -c {shlex.quote(PAYLOAD)})"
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
                stub = json.loads(docker("exec", cid, "cat", "/tmp/native-acceptance.json").stdout)
                assert stub["result"] == "incomplete"
                report = work / "reports/native-acceptance-antigravity.json"
                if mode == "outer-term":
                    os.kill(outer.pid, signal.SIGTERM)
                    root_exit = outer.wait()
                    at_upload = report.exists()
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
                    assert not at_upload and final["result"] == "incomplete"
                    result = dict(
                        mode=mode,
                        outer_exit=root_exit,
                        in_container_stub=True,
                        host_report_at_upload=at_upload,
                        container_running_at_upload=True,
                        later_report=final,
                        nested_finish_exit=int(finished.read_text()),
                    )
                else:
                    code = "0" if mode == "success" else "7"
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
                    final = json.loads(report.read_text())
                    assert root_exit == (0 if mode == "success" else 1)
                    assert final["exit"] == int(code)
                    result = dict(
                        mode=mode,
                        outer_exit=root_exit,
                        report=final,
                        nested_finish_exit=int(finished.read_text()),
                    )
                assert docker("inspect", cid, check=False).returncode != 0
                result["owned_container_removed"] = True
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
    parser.add_argument("mode", choices=("success", "failure", "outer-term"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.mode)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
