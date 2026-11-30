"""Exact-image Python/HTTP/PTY/strace fakes only. No Claude/native client call."""

import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

from run_observation import IMAGE, SCRIPTS, SUPPORT, digest


def main():
    product = Path.cwd()
    root = product.parent
    output = root / "probes/TASK-027/observation-repair-fake-linux"
    output.mkdir()
    container, commands = None, []
    report = {"image": IMAGE, "native_client_invocations": 0}

    def run(argv, timeout=30):
        result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        commands.append({"argv": argv, "exit": result.returncode})
        if result.returncode:
            output.joinpath("failed.stdout").write_text(result.stdout)
            output.joinpath("failed.stderr").write_text(result.stderr)
            raise RuntimeError("fake-only preparation command failed")
        return result.stdout

    try:
        with tempfile.TemporaryDirectory(prefix="task027-fakes-") as temporary:
            archive = Path(temporary) / "fakes.tar"
            with tarfile.open(archive, "w") as tar:
                for name in (*SCRIPTS, *SUPPORT, "probes/TASK-027/test_observation_preflight.py"):
                    tar.add(root / name, arcname=name, recursive=False)
            container = run(
                [
                    "docker",
                    "create",
                    "--platform",
                    "linux/arm64",
                    "--network",
                    "none",
                    "--init",
                    "--cpus",
                    "2",
                    "--memory",
                    "2g",
                    "--pids-limit",
                    "256",
                    "--cap-drop",
                    "ALL",
                    "--cap-add",
                    "SYS_PTRACE",
                    "--security-opt",
                    "no-new-privileges",
                    "--workdir",
                    "/workspace/works",
                    "--entrypoint",
                    "/bin/sleep",
                    IMAGE,
                    "infinity",
                ]
            ).strip()
            run(["docker", "start", container])
            state = json.loads(run(["docker", "inspect", container]))[0]
            assert state["Mounts"] == [] and state["HostConfig"]["NetworkMode"] == "none"
            run(["docker", "cp", str(archive), container + ":/tmp/fakes.tar"])
            run(
                [
                    "docker",
                    "exec",
                    container,
                    "tar",
                    "--no-same-owner",
                    "-xf",
                    "/tmp/fakes.tar",
                    "-C",
                    "/workspace",
                ]
            )
            wheel = next(product.joinpath("dist/task027-repair").glob("*.whl"))
            report["wheel_sha256"] = digest(wheel)
            run(["docker", "cp", str(wheel), container + ":/tmp/" + wheel.name])
            output.joinpath("install.log").write_text(
                run(
                    [
                        "docker",
                        "exec",
                        container,
                        "uv",
                        "pip",
                        "install",
                        "--offline",
                        "--no-deps",
                        "--reinstall",
                        "--python",
                        "/workspace/works/.venv/bin/python",
                        "/tmp/" + wheel.name,
                    ],
                    60,
                )
            )
            command = [
                "docker",
                "exec",
                container,
                "env",
                "-i",
                "HOME=/tmp",
                "PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin",
                "/workspace/works/.venv/bin/python",
            ]
            output.joinpath("fakes.log").write_text(
                run(
                    command
                    + [
                        "-m",
                        "pytest",
                        "-q",
                        "-c",
                        "/dev/null",
                        "/workspace/probes/TASK-027/test_observation_preflight.py",
                    ],
                    60,
                )
            )
            control = """
import json,os,sys
from pathlib import Path
sys.path.insert(0,'/workspace/works')
sys.path.insert(0,'/workspace/probes/TASK-027')
from tests.support.native_isolation import run_audited_client
from observation_capsule import ordering
root=Path('/tmp/task027-python-audit');root.mkdir()
shim='/workspace/probes/TASK-027/observation_strace.py';os.chmod(shim,0o700)
trace=root/'fake.trace'
environment={'HOME':str(root),'PATH':'/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin'}
result=run_audited_client(
 [sys.executable,'-I','-c','import os,sys;print(os.getpid());assert not sys.stdin.buffer.read()'],
 environment=environment,cwd=root,trace=trace,strace=shim,timeout=10)
assert result.returncode==0,result.stderr
pid=int(result.stdout.strip())
events=ordering(trace.read_text(),pid,pid)
assert any(event['event']=='stdin-eof' for event in events),trace.read_text()
Path('/tmp/fake-ordering.json').write_text(json.dumps({'fake_python_pid':pid,'events':events,'native_client_invocations':0},indent=2))
"""
            output.joinpath("audit.log").write_text(run(command + ["-I", "-c", control], 30))
            run(
                [
                    "docker",
                    "cp",
                    container + ":/tmp/fake-ordering.json",
                    str(output / "ordering.json"),
                ]
            )
            report["result"] = "passed"
    except Exception as error:
        report["error"] = repr(error)
    finally:
        if container:
            run(["docker", "rm", "--force", container])
            report["container_removed"] = True
        output.joinpath("report.json").write_text(json.dumps(report, indent=2) + "\n")
        output.joinpath("commands.json").write_text(json.dumps(commands, indent=2) + "\n")
    return 0 if report.get("result") == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
