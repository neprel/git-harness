"""Bounded scoped config lookup with real private Python children, never Codex."""

import contextlib
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness import runtime as activation
from git_harness.harnesses.codex import api, import_config, launch, storage
from git_harness.history import HistoryConflict

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "mode",
    [
        "success",
        "thread_success",
        "rpc_failure",
        "stalled_query",
        "forced_stop",
        "nonzero_exit",
        "signal_exit",
        "thread_signal",
        "signal_startup_failure",
        "signal_peer_failure",
        "signal_rpc_failure",
        "signal_owner_failure",
        "signal_close_failure",
        "signal_forced_result",
        "signal_endpoint_failure",
        "signal_deadline_after_verified",
        "other_signal_exit",
        "unreaped",
        "unreaped_clean_claim",
    ],
)
def test_lookup_reaps_own_child_and_removes_private_directory(
    workspace, monkeypatch, mode, fake_clock
):
    controlled_time = SimpleNamespace(monotonic=fake_clock.monotonic)
    for module in (activation, import_config, storage):
        monkeypatch.setattr(module, "time", controlled_time)
    spawned, directories, checks, calls = [], [], [], []
    real_popen = subprocess.Popen
    signal_mode = mode.startswith("signal_") or mode == "thread_signal"
    ready = workspace.work / "python-child-ready"
    fake = workspace.work / "fake-native-config.py"
    fake.write_text(
        "import os,signal,time,sys\nfrom pathlib import Path\n"
        + (
            "signal.signal(signal.SIGTERM,signal.SIG_IGN)\n"
            if mode == "forced_stop"
            else "signal.signal(signal.SIGTERM,signal.SIG_DFL)\n"
            if signal_mode
            else "signal.signal(signal.SIGINT,signal.SIG_DFL)\n"
            "signal.signal(signal.SIGTERM,lambda *args:os.kill(os.getpid(),signal.SIGINT))\n"
            if mode == "other_signal_exit"
            else "signal.signal(signal.SIGTERM,lambda *args:sys.exit(7))\n"
            if mode == "nonzero_exit"
            else "signal.signal(signal.SIGTERM,lambda *args:sys.exit(0))\n"
        )
        + "Path(sys.argv[1]).touch()\nwhile True:time.sleep(.01)\n"
    )
    monkeypatch.setattr(import_config.shutil, "which", lambda *args, **kwargs: str(fake))
    monkeypatch.setattr(import_config.owned, "executable", lambda path, budget: Path(path))

    def popen(argv, **kwargs):
        assert argv[:3] == (str(fake), "app-server", "--listen")
        assert len(argv) == 4
        endpoint = Path(argv[3].removeprefix("unix://"))
        assert endpoint.parent.parent == Path("/tmp").resolve()
        assert endpoint.parent.name.startswith("gh-codex-import-")
        assert kwargs["cwd"] == workspace.work and kwargs["env"] == workspace.environment
        assert kwargs["stdin"] == kwargs["stdout"] == kwargs["stderr"] == subprocess.DEVNULL
        assert kwargs["start_new_session"] and kwargs["close_fds"]
        directories.append(Path(argv[3].removeprefix("unix://")).parent)
        child = real_popen([sys.executable, str(fake), str(ready)], **kwargs)
        spawned.append(child)
        if mode != "forced_stop":
            wait = child.wait
            child.wait = lambda timeout=None: wait()
        return child

    monkeypatch.setattr(import_config.subprocess, "Popen", popen)

    def server(identity, endpoint, cwd, home, budget):
        budget.remaining()
        assert identity == launch._identity(spawned[0])
        assert endpoint.parent == directories[0] and cwd == workspace.work
        assert home == Path(workspace.environment["CODEX_HOME"])
        checks.append(identity)
        if mode == "signal_peer_failure":
            while not ready.exists():
                time.sleep(0.005)
            raise api.APIError("controlled initial peer verification failure")
        if mode == "signal_owner_failure" and len(checks) == 2:
            raise api.APIError("controlled final owner verification failure")

    monkeypatch.setattr(import_config.owned, "server", server)
    monkeypatch.setattr(import_config.owned, "endpoint_identity", lambda endpoint: None)

    @contextlib.contextmanager
    def wait(child, identity, endpoint, home, budget):
        while not ready.exists():
            budget.remaining()
            time.sleep(0.005)
        if mode == "signal_startup_failure":
            raise api.APIError("controlled initialization failure")

        def query(cwd):
            calls.append(cwd)
            if mode == "stalled_query":
                fake_clock.advance(budget.remaining() + 0.005)
            if mode in {"rpc_failure", "stalled_query", "signal_rpc_failure"}:
                raise api.APIError("captured config failure")
            return "native-layer-selected-provider"

        yield SimpleNamespace(configured_provider=query, client_version="observed-release")
        if mode == "signal_close_failure":
            raise api.APIError("controlled RPC context close failure")
        if mode == "signal_deadline_after_verified":
            fake_clock.advance(2)

    monkeypatch.setattr(import_config.launch, "_wait_ready", wait)
    if mode in {"unreaped", "unreaped_clean_claim"}:
        monkeypatch.setattr(
            import_config.launch, "_stop", lambda child, timeout: mode == "unreaped_clean_claim"
        )
    elif mode == "signal_forced_result":
        original_stop = import_config.launch._stop

        def stopped_but_uncertain(child, timeout):
            assert original_stop(child, timeout)
            return False

        monkeypatch.setattr(import_config.launch, "_stop", stopped_but_uncertain)
    if mode == "signal_endpoint_failure":

        def refused_cleanup(*args):
            raise api.APIError("controlled endpoint replacement refusal")

        monkeypatch.setattr(import_config.launch, "_cleanup_endpoint", refused_cleanup)
    deadline = fake_clock.monotonic() + 1.5
    try:
        if mode in {"thread_success", "thread_signal"}:
            with ThreadPoolExecutor(max_workers=1) as executor:
                assert executor.submit(
                    import_config.provider, workspace.work, workspace.environment, deadline
                ).result() == ("native-layer-selected-provider", "observed-release")
        elif mode in {"success", "signal_exit"}:
            assert import_config.provider(workspace.work, workspace.environment, deadline) == (
                "native-layer-selected-provider",
                "observed-release",
            )
        else:
            with pytest.raises(HistoryConflict) as failure:
                import_config.provider(workspace.work, workspace.environment, deadline)
            assert failure.value.code == "history_conflict" and failure.value.exit_code == 6
            exits = {
                "forced_stop": (False, True, -signal.SIGKILL),
                "nonzero_exit": (True, True, 7),
                "unreaped": (False, False, "unknown"),
                "unreaped_clean_claim": (True, False, "unknown"),
                "other_signal_exit": (True, True, -signal.SIGINT),
                "signal_startup_failure": (True, True, -signal.SIGTERM),
                "signal_peer_failure": (True, True, -signal.SIGTERM),
                "signal_rpc_failure": (True, True, -signal.SIGTERM),
                "signal_owner_failure": (True, True, -signal.SIGTERM),
                "signal_close_failure": (True, True, -signal.SIGTERM),
                "signal_forced_result": (False, True, -signal.SIGTERM),
            }
            if mode in exits:
                stopped, reaped, code = exits[mode]
                verified = mode not in {
                    "signal_startup_failure",
                    "signal_peer_failure",
                    "signal_rpc_failure",
                    "signal_owner_failure",
                    "signal_close_failure",
                }
                assert str(failure.value) == (
                    "Codex import configuration shutdown is uncertain"
                    f" (stop_result={stopped}, reaped={reaped}, returncode={code}, "
                    f"configuration_verified={verified})"
                )
            elif mode == "signal_endpoint_failure":
                assert str(failure.value) == "Codex import configuration cleanup is unverified"
            elif mode == "signal_deadline_after_verified":
                assert str(failure.value) == "Codex history operation exceeded its time budget"
            else:
                assert "configuration could not be verified" in str(failure.value)
                assert "stop_result=" not in str(failure.value)
        assert len(spawned) == 1
        if mode in {"unreaped", "unreaped_clean_claim"}:
            assert spawned[0].poll() is None and directories[0].is_dir()
        elif mode == "signal_endpoint_failure":
            assert spawned[0].poll() == -signal.SIGTERM and directories[0].is_dir()
        else:
            assert spawned[0].poll() is not None and not directories[0].exists()
        assert calls == (
            [] if mode in {"signal_startup_failure", "signal_peer_failure"} else [workspace.work]
        )
        assert checks
        if mode in {"signal_exit", "thread_signal"}:
            assert spawned[0].returncode == -signal.SIGTERM and len(checks) == 2
        assert not (Path(workspace.environment["CODEX_HOME"]) / "sessions").exists()
    finally:
        for child in spawned:
            if child.poll() is None:
                child.kill()
            child.wait()
        if mode in {"unreaped", "unreaped_clean_claim", "signal_endpoint_failure"}:
            directories[0].rmdir()


def test_missing_executable_never_starts_backend(workspace, monkeypatch):
    monkeypatch.setattr(import_config.shutil, "which", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        import_config.subprocess, "Popen", lambda *args, **kwargs: pytest.fail("no child permitted")
    )
    with pytest.raises(HistoryConflict, match="configuration could not be verified"):
        import_config.provider(workspace.work, workspace.environment, time.monotonic() + 1)
