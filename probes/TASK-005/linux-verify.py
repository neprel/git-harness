"""From works/: uv run --locked python ../probes/TASK-005/linux-verify.py.

Disposable Docker snapshot; no host mounts, credentials, native clients or models.
"""

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

REVISION = "3b5130bd77d3ad46eee942fc715d7ba420bfc26a"
IMAGE = "ghcr.io/astral-sh/uv@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58"
ROOT = Path.cwd().parent
EVIDENCE = ROOT / "probes/TASK-005"
META_CODE = '''import json,platform,subprocess,sys
from git_harness.session import local_boot,valid_boot_proof
child=subprocess.run([sys.executable,'-c','from git_harness.session import local_boot; print(local_boot())'],
    env={'PATH':'/nonexistent','HOME':'/nonexistent'},capture_output=True,text=True,timeout=5,check=True)
print(json.dumps({'python':sys.version.split()[0], 'architecture':platform.machine(),
 'kernel':platform.release(), 'platform':sys.platform,
 'minimal_path_parent_child_equal':child.stdout.strip()==local_boot(),
 'valid_boot_proof':valid_boot_proof(local_boot()), 'boot_values_recorded':False}))'''
commands = []


def run(arguments, *, timeout=180, log=None):
    result = subprocess.run(arguments, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    commands.append({"arguments": arguments, "exit": result.returncode})
    if log:
        (EVIDENCE / log).write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"verification failed: {arguments[0:4]} exit {result.returncode}; see {log}")
    return result.stdout.strip()


container = None
report = {"task": "TASK-005", "revision": REVISION, "image": IMAGE,
          "host_source_writable_mounts": False, "native_harness_tests": 0,
          "inference_calls": 0, "result": "incomplete"}
try:
    image = json.loads(run(["docker", "image", "inspect", IMAGE]))[0]
    report["image_id"] = image["Id"]
    report["image_architecture"] = image["Architecture"]
    report["image_os"] = image["Os"]
    report["image_repo_digests"] = image["RepoDigests"]
    with tempfile.TemporaryDirectory(prefix="git-harness-task005-linux-") as temporary:
        archive = Path(temporary) / "snapshot.tar"
        run(["git", "archive", "--format=tar", "-o", str(archive), REVISION,
             "works", ".github/workflows"])
        report["snapshot_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
        container = run(["docker", "create", "--init", "--cpus", "2", "--memory", "2g",
                         "--pids-limit", "256", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                         "--workdir", "/workspace/works", "--env", "HOME=/tmp/task005-home",
                         "--env", "UV_CACHE_DIR=/tmp/task005-cache", "--env", "UV_LINK_MODE=copy",
                         "--env", "UV_PYTHON_DOWNLOADS=never", "--env", "UV_NO_PROGRESS=1",
                         "--entrypoint", "/bin/sh", IMAGE, "-c", "exec sleep infinity"])
        run(["docker", "start", container])
        run(["docker", "cp", str(archive), f"{container}:/tmp/snapshot.tar"])
        run(["docker", "exec", container, "/bin/sh", "-c",
             "mkdir -p /workspace /tmp/task005-home && tar -xf /tmp/snapshot.tar -C /workspace && rm /tmp/snapshot.tar"])
        run(["docker", "exec", container, "uv", "sync", "--locked", "--dev"], log="linux-sync.log")
        run(["docker", "network", "disconnect", "bridge", container])
        inspection = json.loads(run(["docker", "inspect", container]))[0]
        report["mounts"] = inspection["Mounts"]
        report["test_networks"] = inspection["NetworkSettings"]["Networks"]
        assert not report["mounts"] and not report["test_networks"]
        report["runtime"] = json.loads(run(["docker", "exec", container, "uv", "run", "--locked",
                                            "python", "-c", META_CODE]))
        run(["docker", "exec", container, "uv", "run", "--locked", "pytest", "-q", "--tb=no", "--no-cov",
             "tests/unit/test_boot_identity.py", "tests/unit/test_workers.py",
             "tests/integration/test_worker_lifecycle.py"], log="linux-focused.log")
        run(["docker", "exec", container, "uv", "run", "--locked", "pytest", "-q", "--tb=no"],
            log="linux-portable.log")
        run(["docker", "exec", container, "uv", "run", "--locked", "ruff", "check", "src", "tests", "scripts"],
            log="linux-ruff.log")
        report["result"] = "passed"
finally:
    if container:
        run(["docker", "rm", "--force", container], timeout=30)
        report["container_removed"] = True
    (EVIDENCE / "linux-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    (EVIDENCE / "linux-commands.json").write_text(json.dumps(commands, indent=2) + "\n")
