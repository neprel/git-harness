"""Independent system ps oracle outside profile, same real-child helper inside."""

import ast
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
from tests.support.native_isolation import confinement_command
from tests.support.workspace import Workspace

HELPER = Path(__file__).with_name("claude_ps_compat_candidate.py")


def confined(command):
    return confinement_command("darwin", command, {"sandbox-exec": "/usr/bin/sandbox-exec"})


def main():
    assert sys.platform == "darwin"
    cases = []
    for fixture in ("ordinary", "channels"):
        with tempfile.TemporaryDirectory(prefix="task028-ps-compat-") as directory:
            workspace = Workspace(Path(directory))
            environment = workspace.environment.copy()
            environment.update(
                PATH=str(workspace.bin)
                + ":"
                + str(Path(sys.executable).parent)
                + ":/usr/local/bin:/usr/bin:/bin",
                LC_ALL="C.UTF-8" if fixture == "channels" else "C",
                TERM="xterm-256color",
                ANTHROPIC_API_KEY="local-dummy",
                DISABLE_AUTOUPDATER="1",
                CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
            )
            private_ps = workspace.bin / "ps"
            private_ps.write_text(f"#!{sys.executable}\n" + HELPER.read_text())
            private_ps.chmod(0o700)
            child = subprocess.Popen(
                confined(
                    [
                        sys.executable,
                        "-I",
                        "-c",
                        "import sys;print('ready',flush=True);sys.stdin.readline()",
                    ]
                ),
                env=environment,
                cwd=workspace.work,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            try:
                assert child.stdout.readline() == b"ready\n"
                before = psutil.Process(child.pid).create_time()
                argv = ["-o", "lstart=", "-p", str(child.pid)]
                oracle = subprocess.run(
                    ["/bin/ps", *argv],
                    env={**environment, "LC_ALL": "C", "TZ": "UTC"},
                    cwd=workspace.work,
                    capture_output=True,
                    timeout=1,
                    check=True,
                )
                assert oracle.stdout.strip() and not oracle.stderr
                for profile in (False, True):
                    command = ["ps", *argv]
                    if profile:
                        command = confined(command)
                    result = subprocess.run(
                        command,
                        env=environment,
                        cwd=workspace.work,
                        capture_output=True,
                        timeout=1,
                        check=True,
                    )
                    assert not result.stderr and result.stdout.strip() == oracle.stdout.strip()
                after = subprocess.run(
                    ["/bin/ps", *argv],
                    env={**environment, "LC_ALL": "C", "TZ": "UTC"},
                    cwd=workspace.work,
                    capture_output=True,
                    timeout=1,
                    check=True,
                )
                assert after.stdout == oracle.stdout and not after.stderr
                assert psutil.Process(child.pid).create_time() == before
                child.communicate(b"done\n", timeout=2)
                assert child.returncode == 0
                dead = subprocess.run(
                    confined(["ps", *argv]),
                    env=environment,
                    cwd=workspace.work,
                    capture_output=True,
                    timeout=1,
                )
                assert dead.returncode == 1 and not dead.stdout and not dead.stderr
                cases.append(
                    {
                        "fixture": fixture,
                        "ordinary_child_itself_confined": True,
                        "outside_real_system_ps_before_after_identical": True,
                        "helper_bare_ps_outside_inside_exact_real_system_token": True,
                        "original_one_second_subprocess_bound": True,
                        "birth_unchanged": True,
                        "normal_child_exit_zero": True,
                        "dead_pid_refused_no_stdout": True,
                    }
                )
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=2)
    spec = importlib.util.spec_from_file_location("ps_candidate", HELPER)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    invalid = (
        [],
        ["-ef"],
        ["-o", "command=", "-p", "42"],
        *(
            ["-o", "lstart=", "-p", value]
            for value in ("0", "1", "-1", "2.0", "NaN", " 2", "٢", "2147483648")
        ),
    )
    with patch.object(helper.psutil, "Process", side_effect=AssertionError("unexpected read")):
        for argv in invalid:
            with redirect_stdout(io.StringIO()) as output:
                assert helper.main(argv) == 2
            assert output.getvalue() == ""
    scenarios = (
        ("foreign_uid", [(11, 10.0)], 1),
        ("changed_birth", [(10, 10.0), (10, 11.0)], 2),
        ("changed_uid", [(10, 10.0), (11, 10.0)], 2),
        ("nonfinite_birth", [(10, float("nan"))], 1),
    )
    for _, rows, calls in scenarios:
        values = [
            SimpleNamespace(
                uids=lambda uid=uid: SimpleNamespace(real=uid),
                create_time=lambda birth=birth: birth,
            )
            for uid, birth in rows
        ]
        with (
            patch.object(helper.os, "getuid", return_value=10),
            patch.object(helper.psutil, "Process", side_effect=values) as read,
            redirect_stdout(io.StringIO()) as output,
        ):
            assert helper.main(["-o", "lstart=", "-p", "42"]) == 1
        assert read.call_count == calls and output.getvalue() == ""
    tree = ast.parse(HELPER.read_text())
    attributes = [
        node.func.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    ]
    assert (
        attributes.count("Process")
        == attributes.count("create_time")
        == attributes.count("uids")
        == 2
    )
    assert not set(attributes) & {
        "process_iter",
        "children",
        "write_text",
        "write_bytes",
        "run",
        "Popen",
    }
    print(
        json.dumps(
            {
                "cases": cases,
                "invalid_argv_zero_process_reads": len(invalid),
                "refusal_controls": [name for name, _, _ in scenarios],
                "static_max_known_pid_objects_birth_uid_reads_each": 2,
                "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
                "native_client_invocations": 0,
                "limits": (
                    "local ARM ordinary child only; candidate probe, not selected fixture/product "
                    "source; no actual Native token emitted"
                ),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
