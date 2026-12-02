"""Run one probe on verified ARM image, no network/mounts; always remove container."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

root = Path.cwd().parent
evidence = root / "probes/TASK-011"
parser = argparse.ArgumentParser()
parser.add_argument("script")
parser.add_argument("destination")
parser.add_argument("--image")
parser.add_argument("--python", default="/usr/local/bin/python")
args = parser.parse_args()
script = evidence / args.script
destination = evidence / args.destination
destination.mkdir()
report = {"script_sha256": hashlib.sha256(script.read_bytes()).hexdigest()}
container = None
commands = []


def run(argv, timeout=60, check=True):
    try:
        result = subprocess.run(argv, text=True, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        commands.append({"argv": argv, "timed_out": True, "timeout_seconds": timeout})
        raise
    commands.append({"argv": argv, "exit": result.returncode})
    if check and result.returncode:
        raise RuntimeError(result.stderr + result.stdout)
    return result


try:
    provisioning = json.loads((evidence / "arm64-provision.json").read_text())
    assert provisioning["result"] == "provisioned_without_client_execution"
    report["image"] = args.image or provisioning["local_image"]
    report["driver_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report["source"] = provisioning["source"]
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
            "/bin/sh",
            report["image"],
            "-c",
            "exec sleep infinity",
        ]
    ).stdout.strip()
    run(["docker", "start", container])
    run(["docker", "cp", str(script), container + ":/tmp/native-probe.py"])
    inspection = json.loads(run(["docker", "inspect", container]).stdout)[0]
    assert inspection["Mounts"] == [] and inspection["HostConfig"]["NetworkMode"] == "none"
    report["mounts"] = []
    report["network"] = "none"
    result = run(
        [
            "docker",
            "exec",
            container,
            "env",
            "-i",
            "HOME=/tmp",
            "PATH=/usr/local/bin:/usr/bin:/bin",
            args.python,
            "/tmp/native-probe.py",
        ],
        timeout=120,
        check=False,
    )
    (destination / "driver.stdout").write_text(result.stdout)
    (destination / "driver.stderr").write_text(result.stderr)
    report["exit"] = result.returncode
except Exception as error:
    report["error"] = repr(error)
    if isinstance(error, subprocess.TimeoutExpired):
        for name, value in [("driver.stdout", error.stdout), ("driver.stderr", error.stderr)]:
            (destination / name).write_text(
                value.decode(errors="replace") if isinstance(value, bytes) else value or ""
            )
finally:
    if container:
        try:
            copied = run(
                ["docker", "cp", container + ":/evidence/.", str(destination)],
                timeout=10,
                check=False,
            )
            report["evidence_copy_exit"] = copied.returncode
            if copied.returncode:
                report["evidence_copy_stderr"] = copied.stderr
        except Exception as error:
            report["evidence_copy_error"] = repr(error)
        finally:
            try:
                removed = run(["docker", "rm", "--force", container], timeout=10, check=False)
                report["container_removed"] = removed.returncode == 0
                if removed.returncode:
                    report["container_remove_stderr"] = removed.stderr
            except Exception as error:
                report["container_removed"] = False
                report["container_remove_error"] = repr(error)
        if report.get("evidence_copy_exit") != 0 or not report.get("container_removed"):
            report["exit"] = 1
    (destination / "driver.json").write_text(json.dumps(report, indent=2) + "\n")
    (destination / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
print(json.dumps(report, indent=2))
raise SystemExit(report.get("exit", 1))
