"""Owned Linux process-boundary control; no Antigravity client or SDK is run.

Run in the existing prepared Linux image, with current tests read-only,
PYTHONPATH=/workspace/works, and pytest -o addopts='' against this file.
Pipe-blocked system echo cannot provide profile observations on macOS.
"""

import json

import pytest


@pytest.mark.parametrize("configured", [False, True])
def test_actor_qualifies_actual_planned_child_among_wrong_and_vanished_entries(
    tmp_path, monkeypatch, configured
):
    """Owned echo blocks at a pipe; this qualifies processes, not an AG SDK."""
    import os
    import shlex
    import shutil
    import subprocess
    import sys
    import time
    from pathlib import Path
    from types import SimpleNamespace

    import psutil

    from git_harness.harnesses.antigravity import foreground
    from git_harness.session import Target
    from tests.native.antigravity import controller

    binary = Path(shutil.which("echo", path=os.defpath)).resolve(strict=True)
    cwd, home = tmp_path / "work", tmp_path / "home"
    cwd.mkdir(exist_ok=True)
    home.mkdir(exist_ok=True)
    sid = "10000000-0000-4000-8000-000000000000" if configured else None
    settings = cwd / controller.configuration.LOCAL_SETTINGS if configured else None
    if settings is not None:
        settings.parent.mkdir()
        settings.write_text(
            json.dumps(
                {
                    "statusLine": {
                        "command": shlex.join(
                            (
                                *controller.configuration.invocation(
                                    (sys.executable, "-I", "-B", "-m", "git_harness")
                                ),
                                "--delegate",
                                "",
                            )
                        )
                    }
                }
            )
        )
    target = Target(cwd / ".sessions/chosen.json", cwd)
    environment = {**os.environ, "HOME": str(home)}
    child_environment = {
        **environment,
        "ANTIGRAVITY_SERVER_CSRF_TOKEN": "owned-process-pair",
        "ANTIGRAVITY_CSRF_TOKEN": "owned-process-pair",
        controller.runtime.REGISTRATION: str(target.path),
    }
    planned = []

    class Planned(Exception):
        pass

    def capture_plan(arguments, **kwargs):
        assert kwargs["cwd"] == cwd and kwargs["env"] == child_environment
        planned.extend(arguments)
        raise Planned

    with monkeypatch.context() as scoped:
        scoped.setattr(foreground.native, "SUPPORTED", True)
        scoped.setattr(foreground.subprocess, "Popen", capture_plan)
        with pytest.raises(Planned):
            foreground.supervise(target, child_environment, binary, sid, settings, {})
    assert planned == [
        str(binary),
        *(["--conversation", sid] if sid else []),
        *(["--settings", str(settings)] if settings else []),
    ]
    read_fd, write_fd = os.pipe()
    os.set_blocking(write_fd, False)
    try:
        while True:
            os.write(write_fd, b"x" * 4096)
    except BlockingIOError:
        pass
    os.set_blocking(write_fd, True)
    children = []
    actual_process = psutil.Process
    parent = actual_process()
    try:
        for arguments in (planned, [str(binary), "--wrong-entry"]):
            children.append(
                subprocess.Popen(
                    arguments,
                    stdin=subprocess.DEVNULL,
                    stdout=write_fd,
                    stderr=subprocess.DEVNULL,
                    cwd=cwd,
                    env=child_environment,
                )
            )
        gone = subprocess.Popen([str(binary)], stdout=subprocess.DEVNULL)
        vanished = actual_process(gone.pid)
        gone.wait()
        selected = actual_process(children[0].pid)
        assert selected.cmdline() == planned and selected.is_running()
        view = SimpleNamespace(
            pid=parent.pid, birth=parent.create_time(), status=None, pump=lambda: None
        )
        launches = []
        monkeypatch.setattr(controller, "View", lambda *args: (launches.append(args), view)[1])
        # The captured child disappears between enumeration and its first getter.
        actual_children = actual_process.children
        monkeypatch.setattr(
            actual_process,
            "children",
            lambda process, recursive=False: [
                *([vanished] if process.pid == parent.pid else []),
                *actual_children(process, recursive=recursive),
            ],
        )
        actor = controller.Actor(tmp_path, binary, environment, cwd, sid, managed=True)
        assert actor.native.pid == selected.pid
        assert actor.native.created_at == selected.create_time()
        assert selected.cmdline() == planned and selected.is_running()
        assert launches[0][0][-2:] == ["--target", str(cwd)]
        assert json.loads((tmp_path / "owner.json").read_text())["pid"] == selected.pid
        owner_bytes = (tmp_path / "owner.json").read_bytes()
        zombie = os.fork()
        if zombie == 0:
            os._exit(0)
        try:
            ended = actual_process(zombie)
            deadline = time.monotonic() + 3
            while ended.status() != psutil.STATUS_ZOMBIE:
                assert time.monotonic() < deadline
            actor = controller.Actor(tmp_path, binary, environment, cwd, sid, managed=True)
            assert actor.native.pid == selected.pid and selected.is_running()
            assert (tmp_path / "owner.json").read_bytes() == owner_bytes
        finally:
            os.waitpid(zombie, 0)
        actual_cmdline = actual_process.cmdline

        def unknown_entry(process):
            if process.pid == selected.pid:
                raise psutil.AccessDenied(process.pid)
            return actual_cmdline(process)

        with monkeypatch.context() as scoped:
            scoped.setattr(actual_process, "cmdline", unknown_entry)
            with pytest.raises(psutil.AccessDenied):
                controller.Actor(tmp_path, binary, environment, cwd, sid, managed=True)
        assert (tmp_path / "owner.json").read_bytes() == owner_bytes
        actual_environ = actual_process.environ

        def qualified_child_ends(process):
            if process.pid == selected.pid:
                children[0].terminate()
                children[0].wait()
            return actual_environ(process)

        with monkeypatch.context() as scoped:
            scoped.setattr(actual_process, "environ", qualified_child_ends)
            with pytest.raises(psutil.NoSuchProcess):
                controller.Actor(tmp_path, binary, environment, cwd, sid, managed=True)
        assert (tmp_path / "owner.json").read_bytes() == owner_bytes
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
            child.wait()
        os.close(write_fd)
        os.close(read_fd)
