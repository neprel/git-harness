"""Stage or execute exactly one reviewed installed/Core fixture; no mounts/network."""

import argparse
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

IMAGE = "sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a"
REVISION = "e1f7e752abe6dd19b030bbbceecc90903678bfc7"
WHEEL_SHA = "45be345d591945a91898aa95be26684e59d8a2dc4a2553402957f0d13e14c14d"
PYTHON = "/workspace/works/.venv/bin/python"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("destination")
    parser.add_argument("--execute-native", action="store_true")
    args = parser.parse_args()
    root = Path.cwd().parent
    assert Path.cwd() == root / "works"
    evidence = root / "probes/TASK-012"
    dest = evidence / args.destination
    assert dest.parent == evidence and not dest.exists()
    dest.mkdir()
    wheel = root / "works/dist/git_harness-0.1.0-py3-none-any.whl"
    assert hashlib.sha256(wheel.read_bytes()).hexdigest() == WHEEL_SHA
    report = {
        "image": IMAGE,
        "source_revision": REVISION,
        "wheel_sha256": WHEEL_SHA,
        "execute_native": args.execute_native,
        "native_execution_attempts": 0,
    }
    report["driver_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    commands = []
    container = None

    def run(argv, timeout=30, check=True):
        try:
            result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            commands.append(
                {"argv": argv, "exit": None, "timed_out": True, "timeout_seconds": timeout}
            )
            raise
        commands.append({"argv": argv, "exit": result.returncode, "stderr": result.stderr})
        if check and result.returncode:
            raise RuntimeError("fixture command failed: " + result.stderr)
        return result

    def partial(prefix, error):
        for suffix, value in (("stdout", error.output), ("stderr", error.stderr)):
            raw = value if isinstance(value, bytes) else (value or "").encode()
            (dest / (prefix + "." + suffix)).write_bytes(raw)

    try:
        with tempfile.TemporaryDirectory(prefix="task012-owned-staging-") as temporary:
            staging = Path(temporary)
            archive = staging / "support.tar"
            run(
                [
                    "git",
                    "-C",
                    str(root),
                    "archive",
                    "-o",
                    str(archive),
                    REVISION,
                    "works/tests/__init__.py",
                    "works/tests/support",
                ]
            )
            report["support_archive_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
            with zipfile.ZipFile(wheel) as package:
                runtime = {
                    name[len("git_harness/") :]: hashlib.sha256(package.read(name)).hexdigest()
                    for name in package.namelist()
                    if name.startswith("git_harness/") and name.endswith((".py", ".ts"))
                }
            assert len(runtime) == 82
            hashes = staging / "owned-runtime-hashes.json"
            hashes.write_text(json.dumps(runtime))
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
                    IMAGE,
                    "-c",
                    "exec sleep infinity",
                ]
            ).stdout.strip()
            run(["docker", "start", container])
            inspection = json.loads(run(["docker", "inspect", container]).stdout)[0]
            assert inspection["Mounts"] == [] and inspection["HostConfig"]["NetworkMode"] == "none"
            report.update(mounts=[], network="none")
            run(["docker", "cp", str(archive), container + ":/tmp/support.tar"])
            run(["docker", "exec", container, "mkdir", "/tmp/native-support"])
            run(
                [
                    "docker",
                    "exec",
                    container,
                    "tar",
                    "-xf",
                    "/tmp/support.tar",
                    "-C",
                    "/tmp/native-support",
                    "--strip-components=1",
                ]
            )
            run(["docker", "cp", str(wheel), container + ":/tmp/" + wheel.name])
            run(["docker", "cp", str(hashes), container + ":/tmp/" + hashes.name])
            resources = [
                "owned-native-controller.py",
                "import-native-probe.py",
                "import-native-controller.py",
                "import-native-wire-fixture.json",
                "owned_probe_observer.py",
            ]
            report["resource_sha256"] = {}
            for name in resources:
                report["resource_sha256"][name] = hashlib.sha256(
                    (evidence / name).read_bytes()
                ).hexdigest()
                run(["docker", "cp", str(evidence / name), container + ":/tmp/" + name])
            run(
                [
                    "docker",
                    "exec",
                    container,
                    "env",
                    "-i",
                    "HOME=/tmp/task012-install",
                    "PATH=/usr/local/bin:/usr/bin:/bin",
                    "UV_PYTHON_DOWNLOADS=never",
                    "uv",
                    "--no-config",
                    "pip",
                    "install",
                    "--offline",
                    "--no-deps",
                    "--python",
                    PYTHON,
                    "/tmp/" + wheel.name,
                ],
                timeout=60,
            )
            check = "\n".join(
                [
                    "import hashlib,json,git_harness",
                    "from pathlib import Path",
                    "p=Path(git_harness.__file__).parent",
                    "assert 'site-packages' in str(p)",
                    "h=json.loads(Path('/tmp/owned-runtime-hashes.json').read_text())",
                    "assert len(h)==82",
                    "import importlib.util",
                    "from types import SimpleNamespace as N",
                    "from git_harness.harnesses.claude.observation import _geometry",
                    "s=importlib.util.spec_from_file_location('native0_observer','/tmp/owned_probe_observer.py')",
                    "m=importlib.util.module_from_spec(s);s.loader.exec_module(m)",
                    "record={};sentinel=object()",
                    "raw=chr(9).join(['120','40','2','37','0'])+chr(10)",
                    "def synthetic():",
                    " assert _geometry(N(_run=lambda *a:raw),'%0','/synthetic',",
                    "N(remaining=lambda:1)) == (120,40,2,37)",
                    " return sentinel",
                    "assert m.observe(synthetic,record,p) is sentinel and not record['errors']",
                    "assert record['events'][0]['stage']=='geometry'",
                    "assert all(hashlib.sha256((p/n).read_bytes()).hexdigest()==d "
                    "for n,d in h.items())",
                    "print(json.dumps({'runtime82_exact':True,'installed_origin':str(p),"
                    "'native_invocations':0,'observer_installed_smoke_synthetic':True}))",
                ]
            )
            verified = run(
                [
                    "docker",
                    "exec",
                    container,
                    "env",
                    "-i",
                    "HOME=/tmp/task012-install",
                    "PATH=/usr/local/bin:/usr/bin:/bin",
                    PYTHON,
                    "-I",
                    "-B",
                    "-c",
                    check,
                ]
            )
            report["installed_readiness"] = json.loads(verified.stdout)
            if args.execute_native:
                report["native_execution_attempts"] = 1
                try:
                    result = run(
                        [
                            "docker",
                            "exec",
                            container,
                            "env",
                            "-i",
                            "HOME=/tmp",
                            "PATH=/usr/local/bin:/usr/bin:/bin",
                            PYTHON,
                            "-I",
                            "-B",
                            "/tmp/import-native-probe.py",
                        ],
                        timeout=115,
                        check=False,
                    )
                except subprocess.TimeoutExpired as error:
                    report["native_exec_timed_out"] = True
                    partial("driver", error)
                    raise
                (dest / "driver.stdout").write_text(result.stdout)
                (dest / "driver.stderr").write_text(result.stderr)
                report["native_exit"] = result.returncode
                assert result.returncode == 0, "native fixture failed; raw result preserved"
            report["result"] = (
                "passed" if args.execute_native else "staged_without_native_execution"
            )
    except Exception as error:
        report.update(result="failed", error=repr(error))
    finally:
        # Attempt raw export after ANY execution outcome, before removal. Copy and
        # cleanup have their own bounded budgets; neither retries native work.
        if container and report["native_execution_attempts"]:
            try:
                copied = run(
                    ["docker", "cp", container + ":/evidence/.", str(dest)], timeout=15, check=False
                )
                report["evidence_copy_exit"] = copied.returncode
                if copied.returncode:
                    report.update(result="failed", evidence_copy_error=copied.stderr)
            except subprocess.TimeoutExpired as error:
                partial("export", error)
                report.update(
                    result="failed", evidence_copy_exit=None, evidence_copy_timed_out=True
                )
            except OSError as error:
                report.update(
                    result="failed", evidence_copy_exit=None, evidence_copy_error=repr(error)
                )
        else:
            report["evidence_copy"] = "not_applicable_no_native_execution"
        if container:
            try:
                removed = run(["docker", "rm", "--force", container], timeout=15, check=False)
                report["container_remove_exit"] = removed.returncode
                report["container_removed"] = removed.returncode == 0
                if removed.returncode:
                    report.update(result="failed", container_remove_error=removed.stderr)
            except subprocess.TimeoutExpired as error:
                partial("remove", error)
                report.update(
                    result="failed",
                    container_remove_exit=None,
                    container_removed=False,
                    container_remove_timed_out=True,
                )
            except OSError as error:
                report.update(
                    result="failed",
                    container_remove_exit=None,
                    container_removed=False,
                    container_remove_error=repr(error),
                )
        (dest / "driver.json").write_text(json.dumps(report, indent=2) + "\n")
        (dest / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0 if report.get("result") in {"passed", "staged_without_native_execution"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
