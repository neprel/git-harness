"""Host launcher. Requires --execute after original-reviewer/manager preflight."""

import argparse
import hashlib
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

IMAGE = "sha256:71f4d26ace0d143ebcf215e6f4721783cfb5abfe5755c9f2fe1f6b8b47b7cb50"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", help="new evidence directory, never reuse failed evidence")
    parser.add_argument("--execute", action="store_true", required=True)
    args = parser.parse_args()
    product = Path.cwd()
    assert product.name == "works"
    root = product.parent
    probe = root / "probes/TASK-014"
    destination = probe / args.destination
    assert destination.parent == probe and not destination.exists()
    destination.mkdir()
    (wheel,) = (product / "dist/task014-startup-parent").glob("*.whl")
    fixture_archive = product / "dist/task014-remaining-b-fixture/source-A.tar"
    frozen_file = probe / "remaining-b-preflight-hashes.json"
    frozen = json.loads(frozen_file.read_text())
    for name, expected in frozen.items():
        path = (
            probe / name
            if name.endswith((".py", ".json"))
            else fixture_archive
            if name == fixture_archive.name
            else wheel.parent / name
        )
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
    scripts = ("remaining-b-controller.py", "remaining-b-native.py")
    report = {
        "image": IMAGE,
        "wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
        "scripts": {
            name: hashlib.sha256((probe / name).read_bytes()).hexdigest() for name in scripts
        },
        "launcher_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "frozen_manifest": frozen,
        "fixture_sha256": hashlib.sha256(fixture_archive.read_bytes()).hexdigest(),
    }
    commands = []
    container = None

    def run(argv, timeout=30, check=True):
        try:
            result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as error:

            def partial(value):
                return value.decode(errors="replace") if isinstance(value, bytes) else value or ""

            ordinal = len(commands)
            (destination / f"timeout-{ordinal}.stdout").write_text(partial(error.stdout))
            (destination / f"timeout-{ordinal}.stderr").write_text(partial(error.stderr))
            commands.append({"argv": argv, "timeout": timeout, "partial_ordinal": ordinal})
            raise
        commands.append({"argv": argv, "exit": result.returncode})
        if check and result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        return result

    try:
        with tempfile.TemporaryDirectory(prefix="task014-installed-core-") as temporary:
            archive = Path(temporary) / "source.tar"
            with tarfile.open(archive, "w") as tar:
                tracked = subprocess.check_output(
                    ["git", "ls-files", "works", ".github/workflows"],
                    cwd=root,
                    text=True,
                    timeout=30,
                ).splitlines()
                for name in tracked:
                    if (root / name).is_file():
                        tar.add(root / name, arcname=name, recursive=False)
            report["source_archive_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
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
            ).stdout.strip()
            run(["docker", "start", container])
            inspection = json.loads(run(["docker", "inspect", container]).stdout)[0]
            assert inspection["Mounts"] == [] and inspection["HostConfig"]["NetworkMode"] == "none"
            run(["docker", "cp", str(archive), container + ":/tmp/source.tar"])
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
            run(["docker", "cp", str(fixture_archive), container + ":/tmp/" + fixture_archive.name])
            for name in scripts:
                run(["docker", "cp", str(probe / name), container + ":/tmp/" + name])
            run(["docker", "cp", str(frozen_file), container + ":/tmp/" + frozen_file.name])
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
            (destination / "install.log").write_text(installed.stdout + installed.stderr)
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
                    "/tmp/remaining-b-native.py",
                    "/tmp/" + wheel.name,
                    "/tmp/" + frozen_file.name,
                    "/tmp/" + fixture_archive.name,
                ],
                timeout=180,
                check=False,
            )
            (destination / "driver.stdout").write_text(result.stdout)
            (destination / "driver.stderr").write_text(result.stderr)
            report["exit"] = result.returncode
    except Exception as error:
        report["error"] = repr(error)
    finally:
        if container:
            # Export even after timeout/failure before removing the only private
            # container. The inner audit owns its children; outer removal is final.
            try:
                exported = run(
                    ["docker", "cp", container + ":/evidence/.", str(destination)], check=False
                )
                report["evidence_export_exit"] = exported.returncode
            except Exception as error:
                report["evidence_export_error"] = repr(error)
            finally:
                try:
                    removed = run(["docker", "rm", "--force", container], check=False)
                    left = run(["docker", "ps", "-aq", "--no-trunc", "--filter", "id=" + container])
                    report["container_removed"] = (
                        removed.returncode == 0 and not left.stdout.strip()
                    )
                except Exception as error:
                    report["cleanup_error"] = repr(error)
        (destination / "driver.json").write_text(json.dumps(report, indent=2) + "\n")
        (destination / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return (
        0
        if report.get("exit") == 0
        and report.get("container_removed")
        and report.get("evidence_export_exit") == 0
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
