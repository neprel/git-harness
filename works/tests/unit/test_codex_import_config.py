"""Bounded scoped config lookup with real private Python children, never Codex."""

import contextlib
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness import activation
from git_harness.harnesses.codex import api, import_config, launch, storage
from git_harness.history import HistoryConflict

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "mode", ["success", "thread_success", "rpc_failure", "stalled_query", "forced_stop"]
)
def test_lookup_reaps_own_child_and_removes_private_directory(
    workspace, monkeypatch, mode, fake_clock
):
    controlled_time = SimpleNamespace(monotonic=fake_clock.monotonic)
    for module in (activation, import_config, storage):
        monkeypatch.setattr(module, "time", controlled_time)
    spawned, directories, checks, calls = [], [], [], []
    real_popen = subprocess.Popen
    ready = workspace.work / "python-child-ready"
    fake = workspace.work / "fake-native-config.py"
    fake.write_text(
        "import signal,time,sys\nfrom pathlib import Path\n"
        + (
            "signal.signal(signal.SIGTERM,signal.SIG_IGN)\n"
            if mode == "forced_stop"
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

    monkeypatch.setattr(import_config.owned, "server", server)
    monkeypatch.setattr(import_config.owned, "endpoint_identity", lambda endpoint: None)

    @contextlib.contextmanager
    def wait(child, identity, endpoint, home, budget):
        while not ready.exists():
            budget.remaining()
            time.sleep(0.005)

        def query(cwd):
            calls.append(cwd)
            if mode == "stalled_query":
                fake_clock.advance(budget.remaining() + 0.005)
            if mode in {"rpc_failure", "stalled_query"}:
                raise api.APIError("captured config failure")
            return "native-layer-selected-provider"

        yield SimpleNamespace(configured_provider=query, client_version="observed-release")

    monkeypatch.setattr(import_config.launch, "_wait_ready", wait)
    deadline = fake_clock.monotonic() + 1.5
    try:
        if mode == "thread_success":
            with ThreadPoolExecutor(max_workers=1) as executor:
                assert executor.submit(
                    import_config.provider, workspace.work, workspace.environment, deadline
                ).result() == ("native-layer-selected-provider", "observed-release")
        elif mode == "success":
            assert import_config.provider(workspace.work, workspace.environment, deadline) == (
                "native-layer-selected-provider",
                "observed-release",
            )
        else:
            with pytest.raises(HistoryConflict):
                import_config.provider(workspace.work, workspace.environment, deadline)
        assert len(spawned) == 1 and spawned[0].poll() is not None
        assert not directories[0].exists()
        assert calls == [workspace.work] and checks
        assert not (Path(workspace.environment["CODEX_HOME"]) / "sessions").exists()
    finally:
        for child in spawned:
            if child.poll() is None:
                child.kill()
            child.wait()


def test_missing_executable_never_starts_backend(workspace, monkeypatch):
    monkeypatch.setattr(import_config.shutil, "which", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        import_config.subprocess, "Popen", lambda *args, **kwargs: pytest.fail("no child permitted")
    )
    with pytest.raises(HistoryConflict, match="configuration could not be verified"):
        import_config.provider(workspace.work, workspace.environment, time.monotonic() + 1)
