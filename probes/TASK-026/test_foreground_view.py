"""Python-only PTY descendant binding plumbing; no Native binary or inference."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from foreground_view import ForegroundView  # noqa: E402


def test_public_cli_pid_is_not_mistaken_for_native_child(tmp_path):
    python = str(Path(sys.executable).resolve())
    code = (
        "import subprocess,sys;"
        "p=subprocess.Popen([sys.executable,'-u','-c',"
        "\"import time;print('TASK026_OWNED_CHILD',flush=True);time.sleep(30)\"]);p.wait()"
    )
    view = ForegroundView(
        [python, "-u", "-c", code],
        {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "TERM": "xterm-256color"},
        tmp_path,
        python,
    )
    try:
        assert view.facts["native_pid"] != view.facts["public_cli_pid"]
        until = time.monotonic() + 3
        while time.monotonic() < until:
            if "TASK026_OWNED_CHILD" in view.screen():
                break
        else:
            raise AssertionError("owned child output did not reach public terminal")
    finally:
        assert view.close()


def test_saved_native_origin_differs_from_public_caller_cwd(tmp_path):
    python = str(Path(sys.executable).resolve())
    caller, origin = tmp_path / "caller", tmp_path / "origin"
    caller.mkdir()
    origin.mkdir()
    code = (
        "import subprocess,sys;"
        "p=subprocess.Popen([sys.executable,'-u','-c',"
        "\"import time;print('TASK026_RESTORED_ORIGIN',flush=True);time.sleep(30)\"],"
        "cwd=sys.argv[1]);p.wait()"
    )
    view = ForegroundView(
        [python, "-u", "-c", code, str(origin)],
        {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "TERM": "xterm-256color"},
        caller,
        python,
        native_cwd=origin,
    )
    try:
        assert view.facts["native_cwd"] == str(origin)
        assert view.facts["native_pid"] != view.facts["public_cli_pid"]
    finally:
        assert view.close()


def test_pre_native_public_cli_failure_retains_owned_diagnostic(tmp_path):
    import pytest

    python = str(Path(sys.executable).resolve())
    with pytest.raises(RuntimeError, match="ended before Native") as caught:
        ForegroundView(
            [
                python,
                "-u",
                "-c",
                "import sys,time;print('TASK026_PRE_NATIVE_REASON',flush=True);"
                "time.sleep(.05);sys.exit(4)",
            ],
            {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "TERM": "xterm-256color"},
            tmp_path,
            tmp_path / "never-executed-native",
        )
    assert caught.value.public_cli_exit == 4
    assert b"TASK026_PRE_NATIVE_REASON" in caught.value.public_cli_output
