"""Frozen source/current-wheel private Docker runner; prepare never executes Native."""

import argparse
import hashlib
import json
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--mode", choices=("prepare", "execute"), required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()
root = Path.cwd().parent
assert Path.cwd() == root / "works"
probe = root / "probes/TASK-026"
manifest_path = probe / "current-suite-manifest.json"
manifest = json.loads(manifest_path.read_text())
for name, digest in manifest["inputs"].items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
wheel = Path(manifest["wheel_path"])
assert hashlib.sha256(wheel.read_bytes()).hexdigest() == manifest["wheel_sha256"]
output = probe / args.output
output.mkdir(mode=0o700)
report = {
    "mode": args.mode,
    "native_attempts": 0,
    "commands": [],
    "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
    "started_at_ns": time.time_ns(),
    "acceptance": False,
}
container = None


def run(argv, ok=True, timeout=40, raw=False):
    result = subprocess.run(argv, capture_output=True, timeout=timeout)
    row = {"argv": argv, "exit": result.returncode}
    if raw:
        (output / "pytest.stdout").write_bytes(result.stdout)
        (output / "pytest.stderr").write_bytes(result.stderr)
        row.update(stdout_bytes=len(result.stdout), stderr_bytes=len(result.stderr))
    else:
        row.update(
            stdout=result.stdout.decode(errors="replace")[:2048],
            stderr=result.stderr.decode(errors="replace")[:2048],
        )
    report["commands"].append(row)
    if ok and result.returncode:
        raise RuntimeError("driver command failed")
    return result


try:
    with tempfile.TemporaryDirectory(prefix="task026-current-suite-") as temporary:
        source = Path(temporary) / "source.tar"
        with tarfile.open(source, "w") as archive:
            for name in manifest["inputs"]:
                archive.add(root / name, arcname=name, recursive=False)
            archive.add(manifest_path, arcname="probes/TASK-026/current-suite-manifest.json")
        container = (
            run(
                [
                    "docker",
                    "create",
                    "--platform",
                    "linux/arm64",
                    "--network",
                    "none",
                    "--dns",
                    "127.0.0.1",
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
                    manifest["image"],
                    "infinity",
                ]
            )
            .stdout.decode()
            .strip()
        )
        run(["docker", "start", container])
        detail = json.loads(run(["docker", "inspect", container]).stdout)[0]
        assert detail["Image"] == manifest["image"] and detail["Mounts"] == []
        assert detail["HostConfig"]["NetworkMode"] == "none"
        assert detail["HostConfig"]["Dns"] == ["127.0.0.1"]
        assert not detail["HostConfig"]["PortBindings"]
        report["container"] = {
            "id": container,
            "image": detail["Image"],
            "network": "none",
            "mounts": [],
            "ports": None,
        }
        run(["docker", "cp", str(source), container + ":/tmp/source.tar"])
        run(
            [
                "docker",
                "exec",
                container,
                "tar",
                "--no-same-owner",
                "-xf",
                "/tmp/source.tar",
                "-C",
                "/workspace",
            ]
        )
        run(["docker", "cp", str(wheel), container + ":/tmp/" + wheel.name])
        run(
            [
                "docker",
                "exec",
                container,
                "uv",
                "pip",
                "install",
                "--python",
                "/workspace/works/.venv/bin/python",
                "--no-deps",
                "--offline",
                "/tmp/" + wheel.name,
            ]
        )
        python = ["docker", "exec", container, "/workspace/works/.venv/bin/python", "-I", "-B"]
        verification = """
import hashlib,json,pathlib,git_harness
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import Capability
p=pathlib.Path(git_harness.__file__).parent
assert 'site-packages' in p.parts
m=json.loads(pathlib.Path('/workspace/probes/TASK-026/current-suite-manifest.json').read_text())
files={n:h for n,h in m['inputs'].items() if n.startswith('works/src/git_harness/')}
for n,h in files.items():
 assert hashlib.sha256((p/pathlib.Path(n).relative_to('works/src/git_harness')).read_bytes()).hexdigest()==h,n
assert HARNESSES['antigravity'].capabilities.supported==frozenset(Capability)
print(json.dumps({'installed_exact_sources':len(files),'verified_pinned_capabilities':True,'native_invocations':0}))
"""
        run([*python, "-c", verification])
        native = Path(manifest["native_path"])
        assert hashlib.sha256(native.read_bytes()).hexdigest() == manifest["native_sha256"]
        client_tar = Path(temporary) / "native.tar"
        with tarfile.open(client_tar, "w") as archive:
            info = tarfile.TarInfo("opt/task026/agy")
            info.size, info.mode = native.stat().st_size, 0o700
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            with native.open("rb") as stream:
                archive.addfile(info, stream)
        run(["docker", "cp", str(client_tar), container + ":/tmp/native.tar"])
        run(
            [
                "docker",
                "exec",
                container,
                "tar",
                "--no-same-owner",
                "-xf",
                "/tmp/native.tar",
                "-C",
                "/",
            ]
        )
        run(
            [
                *python,
                "tests/native/antigravity/provision.py",
                "--binary",
                "/opt/task026/agy",
                "--output",
                "/tmp/antigravity-manifest.json",
            ]
        )
        if args.mode == "prepare":
            run(
                [
                    *python,
                    "-c",
                    "import sys;sys.path.insert(0,'/workspace/works');from tests.native.antigravity import capsule,controller;print('current capsule/controller imports; Native0')",
                ]
            )
            result = run(
                [
                    *python,
                    "-m",
                    "pytest",
                    "-o",
                    "addopts=",
                    "-q",
                    "tests/unit/test_antigravity_acceptance_protocol.py",
                    "--basetemp=/task026-suite-evidence",
                ],
                raw=True,
            )
        else:
            report["native_attempts"] = 1
            result = run(
                [
                    *python,
                    "-c",
                    "import resource,runpy,sys;resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,)*2);sys.argv=['pytest','-o','addopts=','-q','-m','native','tests/native/test_antigravity.py','--native-manifest=/tmp/antigravity-manifest.json','--basetemp=/task026-suite-evidence'];runpy.run_module('pytest',run_name='__main__')",
                ],
                ok=False,
                timeout=85,
                raw=True,
            )
        report["exit"] = result.returncode
except Exception as error:
    report.update(exit=1, error_type=type(error).__name__)
finally:
    if container:
        report["export_exit"] = run(
            ["docker", "cp", container + ":/task026-suite-evidence/.", str(output)], ok=False
        ).returncode
        report["remove_exit"] = run(["docker", "rm", "--force", container], ok=False).returncode
        absent = run(["docker", "inspect", container], ok=False)
        report["removal_verified"] = (
            absent.returncode != 0 and "no such object" in absent.stderr.decode().lower()
        )
    report["finished_at_ns"] = time.time_ns()
    (output / "driver.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: v for k, v in report.items() if k != "commands"}))
raise SystemExit(report.get("exit", 1))
