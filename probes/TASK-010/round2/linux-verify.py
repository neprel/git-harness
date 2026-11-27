"""From works/: uv run --locked python ../probes/TASK-010/linux-verify.py.

Disposable Docker snapshot; no host mounts, credentials, native clients or models.
"""

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

REVISION = "ea062d8705ba9dc3e45bdfc88e294ea19d99a18a"
IMAGE = "ghcr.io/astral-sh/uv@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58"
ROOT = Path.cwd().parent
EVIDENCE = ROOT / "probes/TASK-010/round2"
META_CODE = """import json,platform,sys
print(json.dumps({'python':sys.version.split()[0], 'architecture':platform.machine(),
 'kernel':platform.release(), 'platform':sys.platform}))"""
commands = []


def run(arguments, *, timeout=180, log=None):
    try:
        result = subprocess.run(arguments, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        commands.append({"arguments": arguments, "exit": "timeout", "timeout": timeout})
        if log:
            output = (error.stdout or b"") + (error.stderr or b"")
            (EVIDENCE / log).write_bytes(output if isinstance(output, bytes) else output.encode())
        raise
    commands.append({"arguments": arguments, "exit": result.returncode})
    if log:
        (EVIDENCE / log).write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"verification failed: {arguments[0:4]} exit {result.returncode}; see {log}")
    return result.stdout.strip()


container = None
report = {"task": "TASK-010", "revision": REVISION, "image": IMAGE,
          "host_source_writable_mounts": False, "native_harness_tests": 0,
          "inference_calls": 0, "result": "incomplete"}
try:
    image = json.loads(run(["docker", "image", "inspect", IMAGE]))[0]
    report["image_id"] = image["Id"]
    report["image_architecture"] = image["Architecture"]
    report["image_os"] = image["Os"]
    report["image_repo_digests"] = image["RepoDigests"]
    with tempfile.TemporaryDirectory(prefix="git-harness-task010-linux-") as temporary:
        archive = Path(temporary) / "snapshot.tar"
        run(["git", "archive", "--format=tar", "-o", str(archive), REVISION,
             "works", ".github/workflows"])
        report["snapshot_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
        # Provision the existing Git prerequisite in a disposable image build.
        # The test container retains cap-drop ALL and no-new-privileges.
        setup = Path(temporary) / "git-base"
        setup.mkdir()
        recipe = (f"FROM {IMAGE}\n"
                  "RUN apt-get update && apt-get install --no-install-recommends --yes git "
                  "&& rm -rf /var/lib/apt/lists/*\n")
        (setup / "Dockerfile").write_text(recipe)
        (EVIDENCE / "linux-git-base.Dockerfile").write_text(recipe)
        iid = Path(temporary) / "git-base.iid"
        run(["docker", "build", "--iidfile", str(iid), str(setup)],
            timeout=600, log="linux-git-build.log")
        git_image = iid.read_text().strip()
        report["git_provisioned_image_id"] = git_image
        container = run(["docker", "create", "--init", "--cpus", "2", "--memory", "2g",
                         "--pids-limit", "256", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                         "--workdir", "/workspace/works", "--env", "HOME=/tmp/task010-home",
                         "--env", "UV_CACHE_DIR=/tmp/task010-cache", "--env", "UV_LINK_MODE=copy",
                         "--env", "UV_PYTHON_DOWNLOADS=never", "--env", "UV_NO_PROGRESS=1",
                         "--entrypoint", "/bin/sh", git_image, "-c", "exec sleep infinity"])
        run(["docker", "start", container])
        run(["docker", "cp", str(archive), f"{container}:/tmp/snapshot.tar"])
        run(["docker", "exec", container, "/bin/sh", "-c",
             "mkdir -p /workspace /tmp/task010-home && tar -xf /tmp/snapshot.tar -C /workspace && rm /tmp/snapshot.tar"])
        report["git_version"] = run(["docker", "exec", container, "git", "--version"])
        report["git_package"] = run(["docker", "exec", container, "dpkg-query", "--show", "git"])
        report["git_binary_sha256"] = run(["docker", "exec", container,
             "/usr/local/bin/python", "-c",
             "import hashlib;from pathlib import Path;print(hashlib.sha256(Path('/usr/bin/git').read_bytes()).hexdigest())"])
        run(["docker", "exec", container, "uv", "sync", "--locked", "--dev"], timeout=420, log="linux-sync.log")
        run(["docker", "network", "disconnect", "bridge", container])
        inspection = json.loads(run(["docker", "inspect", container]))[0]
        report["mounts"] = inspection["Mounts"]
        report["test_networks"] = inspection["NetworkSettings"]["Networks"]
        assert not report["mounts"] and not report["test_networks"]
        report["runtime"] = json.loads(run(["docker", "exec", container, "uv", "run", "--locked",
                                            "python", "-c", META_CODE]))
        run(["docker", "exec", container, "uv", "run", "--locked", "pytest", "-q", "--tb=no"],
            log="linux-portable.log")
        run(["docker", "exec", container, "uv", "run", "--locked", "coverage", "json",
             "-o", "/tmp/coverage.json"])
        run(["docker", "cp", f"{container}:/tmp/coverage.json", str(EVIDENCE / "linux-coverage.json")])
        coverage = json.loads((EVIDENCE / "linux-coverage.json").read_text())
        report["coverage"] = coverage["totals"]
        (EVIDENCE / "linux-coverage.json").write_text(json.dumps({
            "meta": coverage["meta"], "totals": coverage["totals"],
            "configuration": coverage["files"]["src/git_harness/configuration.py"]["summary"],
            "invocation": coverage["files"]["src/git_harness/invocation.py"]["summary"],
            "config_command": coverage["files"]["src/git_harness/commands/config.py"]["summary"],
            "prime_command": coverage["files"]["src/git_harness/commands/prime.py"]["summary"],
            "launch": coverage["files"]["src/git_harness/launch.py"]["summary"],
            "session": coverage["files"]["src/git_harness/session.py"]["summary"]
        }, indent=2) + "\n")
        assert report["coverage"]["percent_branches_covered"] >= 85
        run(["docker", "exec", container, "uv", "run", "--locked", "ruff", "check", "src", "tests", "scripts"],
            log="linux-ruff.log")
        report["result"] = "passed"
finally:
    if container:
        run(["docker", "rm", "--force", container], timeout=30)
        report["container_removed"] = True
    (EVIDENCE / "linux-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    (EVIDENCE / "linux-commands.json").write_text(json.dumps(commands, indent=2) + "\n")
