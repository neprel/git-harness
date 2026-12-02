"""Frozen image preparation and one opt-in private cycle, using existing test helpers."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--mode", choices=("build", "execute"), required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--build-report", type=Path)
observations = parser.add_mutually_exclusive_group()
observations.add_argument("--observe-claude-startup", action="store_true")
observations.add_argument("--observe-opencode-startup", action="store_true")
observations.add_argument("--observe-codex-completion", action="store_true")
args = parser.parse_args()
root = Path.cwd().parent
assert Path.cwd() == root / "works"
probe = root / "probes/TASK-015"
manifest_path = probe / "cycle-source-manifest.json"
manifest = json.loads(manifest_path.read_text())
for name, digest in manifest["inputs"].items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
wheel = Path(manifest["wheel_path"])
assert hashlib.sha256(wheel.read_bytes()).hexdigest() == manifest["wheel_sha256"]
binary = Path(manifest["antigravity_path"])
assert hashlib.sha256(binary.read_bytes()).hexdigest() == manifest["antigravity_sha256"]
output = probe / args.output
output.mkdir(mode=0o700)
report = {
    "mode": args.mode,
    "scope": "Final Codex completion observation only"
    if args.observe_codex_completion
    else "OpenCode startup observation only"
    if args.observe_opencode_startup
    else "Claude startup observation only"
    if args.observe_claude_startup
    else "five-switch cycle",
    "started_at_ns": time.time_ns(),
    "commands": [],
    "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
    "native_attempts": 0,
    "result": "incomplete",
}
container = None


def run(argv, *, timeout=60, ok=True, log=None):
    result = subprocess.run(argv, capture_output=True, timeout=timeout)
    row = {"argv": argv, "exit": result.returncode}
    if log:
        (output / (log + ".stdout")).write_bytes(result.stdout)
        (output / (log + ".stderr")).write_bytes(result.stderr)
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
    if args.mode == "build":
        shutil.copyfile(manifest_path, output / "input-manifest.json")
        base_tag = "task015-native-base:" + manifest["base_image"].removeprefix("sha256:")[:16]
        run(["docker", "tag", manifest["base_image"], base_tag])
        base = json.loads(run(["docker", "image", "inspect", base_tag]).stdout)[0]
        assert base["Id"] == manifest["base_image"] and base["Architecture"] == "arm64"
        with tempfile.TemporaryDirectory(prefix="task015-cycle-build-") as temporary:
            context = Path(temporary)
            for name in manifest["inputs"]:
                destination = context / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(root / name, destination)
            shutil.copyfile(manifest_path, context / "probes/TASK-015/cycle-source-manifest.json")
            shutil.copyfile(wheel, context / wheel.name)
            shutil.copyfile(binary, context / "antigravity")
            (context / "Dockerfile").write_text(
                f"FROM {base_tag}\nWORKDIR /workspace/works\n"
                "COPY works /workspace/works\nCOPY probes/TASK-015 /workspace/probes/TASK-015\n"
                f"COPY {wheel.name} /tmp/{wheel.name}\n"
                "COPY --chown=0:0 antigravity /opt/task015/antigravity\n"
                "RUN chmod 0700 /opt/task015/antigravity\n"
                "RUN uv sync --locked --offline --dev --no-install-project\n"
                "RUN uv pip install --python .venv/bin/python --no-deps --offline --reinstall "
                f"/tmp/{wheel.name}\n"
                "RUN .venv/bin/python ../probes/TASK-015/provision_cycle.py\n"
            )
            run(
                [
                    "docker",
                    "build",
                    "--platform",
                    "linux/arm64",
                    "--iidfile",
                    str(output / "image.id"),
                    str(context),
                ],
                timeout=1000,
                log="build",
            )
        report.update(
            image_id=(output / "image.id").read_text().strip(),
            result="prepared",
            native_invocations=0,
        )
    else:
        assert args.build_report, "use the frozen data-only build report"
        prepared = json.loads(args.build_report.read_text())
        built_path = args.build_report.parent / "input-manifest.json"
        assert hashlib.sha256(built_path.read_bytes()).hexdigest() == prepared["manifest_sha256"]
        built = json.loads(built_path.read_text())
        data_inputs = [
            "probes/TASK-015/provision_cycle.py",
            "works/tests/support/provisioning.py",
            "works/src/git_harness/harnesses/pi/native.py",
            "works/tests/native/antigravity/pin.json",
            *[
                "works/tests/native/locks/" + name + ".json"
                for name in ("codex", "claude", "opencode", "pi")
            ],
        ]
        assert all(built["inputs"][name] == manifest["inputs"][name] for name in data_inputs)
        assert built["base_image"] == manifest["base_image"]
        assert built["antigravity_sha256"] == manifest["antigravity_sha256"]
        report["prepared_image_manifest_sha256"] = prepared["manifest_sha256"]
        image = prepared["image_id"]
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
                    image,
                    "infinity",
                ]
            )
            .stdout.decode()
            .strip()
        )
        run(["docker", "start", container])
        metadata = json.loads(run(["docker", "inspect", container]).stdout)[0]
        assert metadata["Image"] == image and not metadata["Mounts"]
        assert metadata["HostConfig"]["NetworkMode"] == "none"
        assert metadata["HostConfig"]["Dns"] == ["127.0.0.1"]
        assert not metadata["HostConfig"]["PortBindings"]
        report["container"] = {"id": container, "image": image, "mounts": [], "network": "none"}
        with tempfile.TemporaryDirectory(prefix="task015-cycle-current-") as temporary:
            archive = Path(temporary) / "source.tar"
            with tarfile.open(archive, "w") as source:
                for name in manifest["inputs"]:
                    source.add(root / name, arcname=name, recursive=False)
                source.add(manifest_path, arcname="probes/TASK-015/cycle-source-manifest.json")
            run(["docker", "cp", str(archive), container + ":/tmp/current-source.tar"])
            run(
                [
                    "docker",
                    "exec",
                    container,
                    "tar",
                    "--no-same-owner",
                    "-xf",
                    "/tmp/current-source.tar",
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
                    "--reinstall",
                    "/tmp/" + wheel.name,
                ]
            )
        python = ["docker", "exec", container, "/workspace/works/.venv/bin/python", "-I", "-B"]
        verify = """
import hashlib,json,pathlib,git_harness
p=pathlib.Path(git_harness.__file__).parent
assert 'site-packages' in p.parts
m=pathlib.Path('/workspace/probes/TASK-015/cycle-source-manifest.json')
assert hashlib.sha256(m.read_bytes()).hexdigest()==EXPECTED
inputs=json.loads(m.read_text())['inputs']
for n,h in inputs.items():
 assert hashlib.sha256((pathlib.Path('/workspace')/n).read_bytes()).hexdigest()==h,n
files={n:h for n,h in inputs.items() if n.startswith('works/src/git_harness/')}
for n,h in files.items():
 local=p/pathlib.Path(n).relative_to('works/src/git_harness')
 assert hashlib.sha256(local.read_bytes()).hexdigest()==h,n
print(json.dumps({'installed_exact_sources':len(files),'native_invocations':0}))
""".replace("EXPECTED", repr(report["manifest_sha256"]))
        run([*python, "-c", verify])
        node = "tests/native/test_cross_harness_cycle.py::" + (
            "test_codex_completion_observation"
            if args.observe_codex_completion
            else "test_opencode_startup_observation"
            if args.observe_opencode_startup
            else "test_claude_startup_menu_observation"
            if args.observe_claude_startup
            else "test_one_core_cycle_loads_context_and_appends_at_each_switch"
        )
        command = (
            "import resource,runpy,sys;resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,)*2);"
            "sys.path.insert(0,'/workspace/works');"
            "sys.argv=['pytest','-o','addopts=','-q','--tb=short','-m','native',"
            f"{node!r},'--native-manifest',"
            "'/opt/task015/manifest.json','--basetemp=/task015-evidence'];"
            "runpy.run_module('pytest',run_name='__main__')"
        )
        report["native_attempts"] = 1
        result = run([*python, "-c", command], timeout=470, ok=False, log="pytest")
        report.update(
            pytest_exit=result.returncode,
            result=(
                (
                    "observed"
                    if (
                        args.observe_claude_startup
                        or args.observe_opencode_startup
                        or args.observe_codex_completion
                    )
                    else "passed"
                )
                if result.returncode == 0
                else "failed"
            ),
        )
finally:
    if container:
        exported = run(["docker", "cp", container + ":/task015-evidence", str(output)], ok=False)
        report["export_exit"] = exported.returncode
        removed = run(["docker", "rm", "-f", container], ok=False)
        report["remove_exit"] = removed.returncode
        absent = run(
            [
                "docker",
                "ps",
                "-a",
                "--no-trunc",
                "--filter",
                "id=" + container,
                "--format",
                "{{.ID}}",
            ]
        )
        report["removal_verified"] = not absent.stdout.strip()
        assert report["removal_verified"]
    report["finished_at_ns"] = time.time_ns()
    (output / "driver.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "commands"}))
