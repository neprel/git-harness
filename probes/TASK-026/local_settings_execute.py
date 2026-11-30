import argparse
import hashlib
import json
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--reviewed-source", required=True)
parser.add_argument("--manifest-sha256", required=True)
parser.add_argument("--case", required=True, choices=("nested1", "nested2"))
args = parser.parse_args()
root = Path.cwd().parent
assert Path.cwd() == root / "works"
args.reviewed_source = subprocess.check_output(
    ["git", "rev-parse", "--verify", args.reviewed_source + "^{commit}"], cwd=root, text=True
).strip()
probe = root / "probes/TASK-026"
manifest_path = probe / "local-settings-preservation-manifest.json"
expected = args.manifest_sha256
assert (
    subprocess.check_output(
        [
            "git",
            "show",
            args.reviewed_source + ":probes/TASK-026/local-settings-preservation-manifest.json",
        ],
        cwd=root,
    )
    == manifest_path.read_bytes()
)
assert hashlib.sha256(manifest_path.read_bytes()).hexdigest() == expected
manifest = json.loads(manifest_path.read_text())
for name, digest in manifest["inputs"].items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
native = Path("/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity")
assert hashlib.sha256(native.read_bytes()).hexdigest() == manifest["native_sha256"]
wheel = Path("/tmp/task026-local-settings-dist/git_harness-1.0.0-py3-none-any.whl")
assert hashlib.sha256(wheel.read_bytes()).hexdigest() == manifest["product_wheel"]
output = probe / ("local-settings-native-preservation-" + args.case + "-result")
assert not output.exists()
output.mkdir(mode=0o700)
report = {
    "kind": "one-current-configured-draft-existing-tui",
    "acceptance": False,
    "reviewed_source": args.reviewed_source,
    "reviewed_manifest_sha256": expected,
    "frozen": manifest,
    "execution_attempts": 0,
    "commands": [],
    "started_at_ns": time.time_ns(),
}
container = None


def run(argv, ok=True, timeout=40, raw=False):
    result = subprocess.run(argv, capture_output=True, timeout=timeout)
    row = {"argv": argv, "exit": result.returncode}
    if not raw:
        row["stdout"] = result.stdout.decode(errors="replace")[:2048]
        row["stderr"] = result.stderr.decode(errors="replace")[:2048]
    else:
        (output / "driver.stdout").write_bytes(result.stdout)
        (output / "driver.stderr").write_bytes(result.stderr)
        row["stdout_bytes"], row["stderr_bytes"] = len(result.stdout), len(result.stderr)
    report["commands"].append(row)
    if ok and result.returncode:
        raise RuntimeError("driver command failed")
    return result


try:
    with tempfile.TemporaryDirectory(prefix="task026-initialized-execution-") as temporary:
        directory = Path(temporary)
        source_tar = directory / "source.tar"
        with tarfile.open(source_tar, "w") as archive:
            for name in manifest["inputs"]:
                archive.add(root / name, arcname=name, recursive=False)
            archive.add(
                manifest_path,
                arcname="probes/TASK-026/local-settings-preservation-manifest.json",
                recursive=False,
            )
        client_tar = directory / "native.tar"
        with tarfile.open(client_tar, "w") as archive:
            info = tarfile.TarInfo("opt/task026/agy")
            info.size = native.stat().st_size
            info.mode = 0o700
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            with native.open("rb") as data:
                archive.addfile(info, data)
        report["source_tar_sha256"] = hashlib.sha256(source_tar.read_bytes()).hexdigest()
        report["native_tar_sha256"] = hashlib.sha256(client_tar.read_bytes()).hexdigest()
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
        assert detail["HostConfig"]["NetworkMode"] == "none" and detail["HostConfig"]["Dns"] == [
            "127.0.0.1"
        ]
        assert not detail["HostConfig"]["PortBindings"]
        report["actual_container"] = {
            "id": container,
            "image": detail["Image"],
            "mounts": detail["Mounts"],
            "network": detail["HostConfig"]["NetworkMode"],
            "dns": detail["HostConfig"]["Dns"],
            "port_bindings": detail["HostConfig"]["PortBindings"],
        }
        for name, base in [(source_tar, "/workspace"), (client_tar, "/")]:
            run(["docker", "cp", str(name), container + ":/tmp/" + name.name])
            run(
                [
                    "docker",
                    "exec",
                    container,
                    "tar",
                    "--no-same-owner",
                    "-xf",
                    "/tmp/" + name.name,
                    "-C",
                    base,
                ]
            )
        run(["docker", "exec", container, "chmod", "0700", "/opt/task026/agy"])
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
        verification = """import hashlib,json,pathlib
from git_harness.harnesses import HARNESSES
import git_harness
assert '/site-packages/' in git_harness.__file__
m=json.loads(pathlib.Path('/workspace/probes/TASK-026/local-settings-preservation-manifest.json').read_text())
for n,h in m['inputs'].items():
 if n.startswith('works/src/git_harness/'):
  actual=pathlib.Path(git_harness.__file__).parent/pathlib.Path(n).relative_to('works/src/git_harness')
  assert hashlib.sha256(actual.read_bytes()).hexdigest()==h,n
assert not HARNESSES['antigravity'].capabilities.supported
print(json.dumps({'installed_product_source_verified':True,'capabilities_empty':True}))
"""
        run(
            [
                "docker",
                "exec",
                container,
                "/workspace/works/.venv/bin/python",
                "-I",
                "-B",
                "-c",
                verification,
            ]
        )
        report["execution_attempts"] = 1
        result = run(
            [
                "docker",
                "exec",
                container,
                "env",
                "-i",
                "HOME=/tmp",
                "PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin",
                "uv",
                "run",
                "--locked",
                "--no-sync",
                "python",
                "-I",
                "-B",
                "/workspace/probes/TASK-026/local_settings_probe.py",
                "--capsule",
                args.case,
            ],
            ok=False,
            timeout=85,
            raw=True,
        )
        report["exit"] = result.returncode
except Exception as error:
    report.update(
        exit=1,
        error_type=type(error).__name__,
        error="controlled driver failure; inspect command statuses",
    )
finally:
    if container:
        exported = run(
            ["docker", "cp", container + ":/task026-context-evidence/.", str(output)], ok=False
        )
        report["export_exit"] = exported.returncode
        removed = run(["docker", "rm", "--force", container], ok=False)
        report["remove_exit"] = removed.returncode
        absent = run(["docker", "inspect", container], ok=False)
        report["removal_verified"] = (
            absent.returncode != 0 and "no such object" in absent.stderr.decode().lower()
        )
    report["finished_at_ns"] = time.time_ns()
    (output / "driver.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: v for k, v in report.items() if k not in ("frozen", "commands")}))
raise SystemExit(report.get("exit", 1))
