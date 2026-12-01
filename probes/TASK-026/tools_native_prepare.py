import hashlib
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

root = Path.cwd().parent
probe = root / "probes/TASK-026"
manifest_path = probe / "tools-native-manifest.json"
manifest = json.loads(manifest_path.read_text())
assert (
    hashlib.sha256(
        Path("/tmp/task026-tools-fixed-dist/git_harness-1.0.0-py3-none-any.whl").read_bytes()
    ).hexdigest()
    == manifest["product_wheel"]
)
report = {
    "native_executions": 0,
    "native_binary_copied": False,
    "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
    "commands": [],
}
container = None


def run(argv, ok=True, timeout=40):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    report["commands"].append(
        {"argv": argv, "exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    )
    if ok and result.returncode:
        raise RuntimeError("preparation command failed")
    return result


try:
    with tempfile.TemporaryDirectory(prefix="task026-interface-qa-") as temporary:
        archive = Path(temporary) / "source.tar"
        with tarfile.open(archive, "w") as output:
            for name, digest in manifest["inputs"].items():
                assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
                output.add(root / name, arcname=name, recursive=False)
            output.add(manifest_path, arcname="probes/TASK-026/tools-native-manifest.json")
        container = run(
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
                "--security-opt",
                "no-new-privileges",
                "--workdir",
                "/workspace/works",
                "--entrypoint",
                "/bin/sleep",
                manifest["image"],
                "infinity",
            ]
        ).stdout.strip()
        run(["docker", "start", container])
        detail = json.loads(run(["docker", "inspect", container]).stdout)[0]
        assert (
            detail["Image"] == manifest["image"]
            and detail["Mounts"] == []
            and detail["HostConfig"]["NetworkMode"] == "none"
            and not detail["HostConfig"]["PortBindings"]
        )
        run(["docker", "cp", str(archive), container + ":/tmp/interface-source.tar"])
        run(
            [
                "docker",
                "exec",
                container,
                "tar",
                "--no-same-owner",
                "-xf",
                "/tmp/interface-source.tar",
                "-C",
                "/workspace",
            ]
        )
        run(
            [
                "docker",
                "cp",
                "/tmp/task026-tools-fixed-dist/git_harness-1.0.0-py3-none-any.whl",
                container + ":/tmp/git_harness-1.0.0-py3-none-any.whl",
            ]
        )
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
                "/tmp/git_harness-1.0.0-py3-none-any.whl",
            ]
        )
        prefix = [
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
        ]
        check = """import pathlib,json,hashlib
p=pathlib.Path('/workspace');m=json.loads((p/'probes/TASK-026/tools-native-manifest.json').read_text())
for n,h in m['inputs'].items(): assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h,n
assert not pathlib.Path('/opt/task026/agy').exists()
print(json.dumps({'inputs_verified':len(m['inputs']),'native_absent':True}))
"""
        run(prefix + ["python", "-I", "-B", "-c", check])
        run(
            prefix
            + [
                "pytest",
                "tests/unit/test_history_codec.py",
                "tests/unit/test_history_store.py",
                "tests/unit/test_history_rotation.py",
                "tests/unit/test_history_preview.py",
                "tests/integration/test_synchronization.py",
                "tests/integration/test_sync_command.py",
                "tests/integration/test_history_recovery.py",
                "tests/unit/test_antigravity_write.py",
                "tests/unit/test_antigravity_tools.py",
                "../probes/TASK-026/test_tools_fixture.py",
                "../probes/TASK-026/test_tools_candidate.py",
                "tests/integration/test_worker_shutdown.py",
                "tests/unit/test_worker_session.py",
                "tests/unit/test_workers.py",
                "tests/unit/test_timers.py",
                "tests/unit/test_watcher_runtime.py",
                "../probes/TASK-026/test_configured_draft_preparation.py",
                "../probes/TASK-026/test_local_settings_home.py",
                "../probes/TASK-026/test_foreground_preparation.py",
                "../probes/TASK-026/test_foreground_default.py",
                "../probes/TASK-026/test_worker_exit_observation.py",
                "../probes/TASK-026/test_foreground_view.py",
                "tests/unit/test_antigravity_foreground.py",
                "tests/unit/test_antigravity_history.py",
                "tests/unit/test_antigravity_native.py",
                "tests/unit/test_antigravity_delivery.py",
                "tests/unit/test_antigravity_selection.py",
                "tests/unit/test_antigravity_integration.py",
                "../probes/TASK-026/test_installed_message.py",
                "../probes/TASK-026/test_initialized_preparation.py",
                "../probes/TASK-026/test_configured_preparation.py",
                "--no-cov",
                "-o",
                "addopts=",
                "-q",
            ],
            timeout=30,
        )
        run(
            prefix
            + [
                "python",
                "-I",
                "-B",
                "-c",
                "import sys;sys.path[:0]=['/workspace/probes/TASK-026','/workspace/works'];"
                "import tools_probe;"
                "tools_probe.frozen_manifest(__import__('pathlib').Path('/workspace'));"
                "print('controller import+actual loader PASS/native0')",
            ]
        )
        from installed_tools_product import CODE

        run(prefix + ["python", "-I", "-B", "-c", CODE])
        report["result"] = "passed"
except Exception as error:
    report["result"] = "failed"
    report["error_type"] = type(error).__name__
    report["error"] = str(error)
finally:
    if container:
        removal = run(["docker", "rm", "--force", container], ok=False)
        absent = run(["docker", "inspect", container], ok=False)
        report["container_removed"] = removal.returncode == 0
        report["removal_verified"] = (
            absent.returncode != 0 and "no such object" in absent.stderr.lower()
        )
    (probe / "tools-native-preparation.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: v for k, v in report.items() if k != "commands"}))
if report.get("result") != "passed":
    raise SystemExit(1)
