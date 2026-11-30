"""Freeze-only by default. Native --execute requires reviewed exact manifest hash."""

import argparse
import hashlib
import json
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

from tls_bootstrap import certificates

IMAGE = "sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a"
PIN = "cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b"
PRODUCT_COMMIT = "837f819"
SCRIPTS = tuple(
    "probes/TASK-027/" + name
    for name in (
        "run_observation.py",
        "observation_capsule.py",
        "observation_controller.py",
        "observation_fixture.py",
        "observation_hook.py",
        "observation_strace.py",
        "tls_bootstrap.py",
    )
)
SUPPORT = tuple(
    "works/" + name
    for name in (
        "tests/__init__.py",
        "tests/support/__init__.py",
        "tests/support/native_isolation.py",
        "tests/support/offline_provider.py",
        "tests/support/workspace.py",
        "tests/native/claude/wire.json",
        "tests/native/locks/claude.json",
    )
)
CHECKS = (
    "probes/TASK-027/test_observation_preflight.py",
    "probes/TASK-027/observation_fake_linux_check.py",
    "probes/TASK-027/observation_tls_copy_check.py",
    "probes/TASK-027/observation_renderer_replay.py",
    "probes/TASK-027/observation-native-result-r4/terminal.bin",
    "probes/TASK-027/observation-native-result-r4/observation.trace",
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(product):
    root = product.parent
    wheel = next(product.joinpath("dist/task027-correction").glob("*.whl"))
    runtime = {}
    with zipfile.ZipFile(wheel) as archive:
        for name in sorted(archive.namelist()):
            if not name.startswith("git_harness/") or Path(name).suffix not in {".py", ".ts"}:
                continue
            raw = archive.read(name)
            relative = "works/src/" + name
            assert (
                subprocess.check_output(["git", "show", PRODUCT_COMMIT + ":" + relative], cwd=root)
                == raw
            )
            assert root.joinpath(relative).read_bytes() == raw
            runtime[name.removeprefix("git_harness/")] = hashlib.sha256(raw).hexdigest()
    assert len(runtime) == 95
    frozen = {
        "image": IMAGE,
        "native_sha256": PIN,
        "source": PRODUCT_COMMIT,
        "wheel": str(wheel.relative_to(root)),
        "wheel_sha256": digest(wheel),
        "runtime": runtime,
        "inputs": {name: digest(root / name) for name in (*SCRIPTS, *SUPPORT, *CHECKS)},
        "native_tuis": 1,
        "model_responses": {"main": 1, "title": 1},
        "timers": 0,
        "workers": 0,
        "controller_seconds": 180,
        "audit_seconds": 200,
        "automatic_cleanup_accepted": False,
        "native_invocations_during_preparation": 0,
    }
    destination = root / "probes/TASK-027/observation-manifest.json"
    destination.write_text(json.dumps(frozen, sort_keys=True, indent=2) + "\n")
    return frozen


def verify(root, frozen):
    assert frozen["image"] == IMAGE and frozen["source"] == PRODUCT_COMMIT
    assert digest(root / frozen["wheel"]) == frozen["wheel_sha256"]
    assert frozen["native_sha256"] == PIN
    for name, expected in frozen["inputs"].items():
        assert digest(root / name) == expected, name


def install_tls(run, folder, staging, container):
    # Docker cp can retain the host UID on this private 0700 directory. With
    # dropped DAC_OVERRIDE the container cannot read it. Extract as the current
    # container user, retaining the 0700 directory and 0600 key permissions.
    archive = staging / "fixture-tls.tar"
    with tarfile.open(archive, "w") as tar:
        tar.add(folder, arcname="fixture-tls")
    run(["docker", "cp", str(archive), container + ":/tmp/fixture-tls.tar"])
    run(
        [
            "docker",
            "exec",
            container,
            "tar",
            "--no-same-owner",
            "-xf",
            "/tmp/fixture-tls.tar",
            "-C",
            "/",
        ]
    )


def execute(product, destination, manifest_sha):
    root = product.parent
    source = root / "probes/TASK-027"
    frozen_file = source / "observation-manifest.json"
    assert digest(frozen_file) == manifest_sha, "reviewed manifest hash differs"
    frozen = json.loads(frozen_file.read_text())
    verify(root, frozen)
    assert destination.parent == source and not destination.exists(), (
        "fresh result directory required"
    )
    destination.mkdir(mode=0o700)
    report = {
        "kind": "observation",
        "acceptance": False,
        "frozen": frozen,
        "reviewed_manifest_sha256": manifest_sha,
        "native_execution_attempts": 0,
    }
    container, commands = None, []

    def run(argv, *, timeout=30, check=True):
        result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        commands.append({"argv": argv, "exit": result.returncode})
        if check and result.returncode:
            raise RuntimeError("fixture command failed: " + result.stderr[-2000:])
        return result

    try:
        with tempfile.TemporaryDirectory(prefix="task027-observation-") as temporary:
            staging = Path(temporary)
            tls = staging / "tls"
            tls.mkdir(mode=0o700)
            ca, cert, _ = certificates(tls, hostnames=("api.anthropic.com", "platform.claude.com"))
            report["ephemeral_ca_sha256"], report["server_certificate_sha256"] = (
                digest(ca),
                digest(cert),
            )
            archive = staging / "fixture.tar"
            with tarfile.open(archive, "w") as tar:
                for name in (*SCRIPTS, *SUPPORT, "probes/TASK-027/observation-manifest.json"):
                    tar.add(root / name, arcname=name, recursive=False)
            report["fixture_archive_sha256"] = digest(archive)
            container = run(
                [
                    "docker",
                    "create",
                    "--platform",
                    "linux/arm64",
                    "--network",
                    "none",
                    "--add-host",
                    "api.anthropic.com:127.0.0.1",
                    "--add-host",
                    "platform.claude.com:127.0.0.1",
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
                    "--cap-add",
                    "NET_BIND_SERVICE",
                    "--security-opt",
                    "no-new-privileges",
                    "--workdir",
                    "/workspace/works",
                    "--entrypoint",
                    "/bin/sleep",
                    IMAGE,
                    "infinity",
                ]
            ).stdout.strip()
            run(["docker", "start", container])
            inspection = json.loads(run(["docker", "inspect", container]).stdout)[0]
            assert inspection["Mounts"] == [] and inspection["HostConfig"]["NetworkMode"] == "none"
            run(["docker", "cp", str(archive), container + ":/tmp/fixture.tar"])
            run(
                [
                    "docker",
                    "exec",
                    container,
                    "tar",
                    "--no-same-owner",
                    "-xf",
                    "/tmp/fixture.tar",
                    "-C",
                    "/workspace",
                ]
            )
            install_tls(run, tls, staging, container)
            wheel = root / frozen["wheel"]
            run(["docker", "cp", str(wheel), container + ":/tmp/" + wheel.name])
            installed = run(
                [
                    "docker",
                    "exec",
                    container,
                    "uv",
                    "pip",
                    "install",
                    "--offline",
                    "--no-deps",
                    "--python",
                    "/workspace/works/.venv/bin/python",
                    "/tmp/" + wheel.name,
                ],
                timeout=60,
            )
            destination.joinpath("install.log").write_text(installed.stdout + installed.stderr)
            # Canonical DNS is only Docker's per-container --add-host mapping.
            # No owner host DNS/proxy/trust/profile setting is read or modified.
            setup = (
                "from pathlib import Path;import os;"
                "Path('/task027-evidence').mkdir(mode=0o700);"
                "os.chmod('/workspace/probes/TASK-027/observation_strace.py',0o700)"
            )
            run(["docker", "exec", container, "/workspace/works/.venv/bin/python", "-c", setup])
            report["native_execution_attempts"] = 1
            result = run(
                [
                    "docker",
                    "exec",
                    container,
                    "env",
                    "-i",
                    "HOME=/tmp",
                    "PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin",
                    "/workspace/works/.venv/bin/python",
                    "-I",
                    "-B",
                    "/workspace/probes/TASK-027/observation_capsule.py",
                ],
                timeout=240,
                check=False,
            )
            destination.joinpath("driver.stdout").write_text(result.stdout)
            destination.joinpath("driver.stderr").write_text(result.stderr)
            report["exit"] = result.returncode
    except Exception as error:
        report["error"] = repr(error)
    finally:
        if container:
            try:
                exported = run(
                    ["docker", "cp", container + ":/task027-evidence/.", str(destination)],
                    check=False,
                )
                report["export_exit"] = exported.returncode
            except Exception as error:
                report["export_error"] = repr(error)
            finally:
                try:
                    removed = run(["docker", "rm", "--force", container], check=False)
                    report["container_removed"] = removed.returncode == 0
                except Exception as error:
                    report["remove_error"] = repr(error)
        destination.joinpath("driver.json").write_text(json.dumps(report, indent=2) + "\n")
        destination.joinpath("commands.json").write_text(json.dumps(commands, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--freeze", action="store_true", help="source-only manifest, no Docker/native execution"
    )
    mode.add_argument(
        "--execute", action="store_true", help="only after exact reviewer/manager scope"
    )
    parser.add_argument("--manifest-sha")
    parser.add_argument("--destination")
    args = parser.parse_args()
    product = Path.cwd()
    assert product.name == "works"
    if args.freeze:
        freeze(product)
        return 0
    assert (
        args.manifest_sha and args.destination and Path(args.destination).name == args.destination
    )
    report = execute(
        product, product.parent / "probes/TASK-027" / args.destination, args.manifest_sha
    )
    return (
        0
        if report.get("exit") == 0
        and report.get("container_removed")
        and report.get("export_exit") == 0
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
