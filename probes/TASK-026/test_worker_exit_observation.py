"""Real concurrent history journal; observe only after original writer process exit."""

import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
import worker_exit_probe as probe  # noqa: E402

from git_harness.history import HistoryConflict, HistoryStore  # noqa: E402
from git_harness.session import Target  # noqa: E402

CODE = """
import sys,time
from pathlib import Path
from git_harness.history import (HistoryStore,SourceIdentity,NativeCursor,PortableEvent,
    Provenance,EventKind,MessageContent,Role)
from git_harness.session import Target
root=Path(sys.argv[1]);store=HistoryStore(Target(root/'agent.json',root));store.enable()
finish=store._finish
def hold(journal):
    (root/'ready').touch()
    deadline=time.monotonic()+4
    while not (root/'release').exists():
        if time.monotonic()>deadline:raise TimeoutError('test writer release')
        time.sleep(.005)
    finish(journal)
store._finish=hold
with store.writer() as writer:
    event=PortableEvent('fixture',Provenance('fake','A',0),EventKind.MESSAGE,MessageContent('controlled'),Role.USER)
    writer.checkpoint(SourceIdentity('fake','A'),(event,),NativeCursor('fake','A','1',1,'a'*64))
"""


def test_waits_for_actual_writer_exit_without_reading_or_recovering_live_journal(
    tmp_path, monkeypatch
):
    with subprocess.Popen([sys.executable, "-c", CODE, str(tmp_path)]) as process:
        deadline = time.monotonic() + 3
        while not (tmp_path / "ready").exists():
            assert time.monotonic() < deadline and process.poll() is None
            time.sleep(0.005)
        target = Target(tmp_path / "agent.json", tmp_path)
        store = HistoryStore(target)
        with pytest.raises(HistoryConflict, match="history transaction needs recovery"):
            store.snapshot()
        birth = psutil.Process(process.pid).create_time()
        real_sleep = time.sleep
        sleeps = []

        def release(seconds):
            if not sleeps:
                assert store.journal.exists()
                (tmp_path / "release").touch()
            sleeps.append(seconds)
            real_sleep(seconds)

        monkeypatch.setattr(probe.time, "sleep", release)
        monkeypatch.setattr(probe, "worker_facts", lambda _: [])
        monkeypatch.setattr(probe, "canonical_events", lambda *_: pytest.fail("live journal read"))
        assert probe.wait_workers_ended(target, [{"pid": process.pid, "created_at": birth}], 3)
        assert sleeps and process.wait(timeout=1) == 0
        assert not store.journal.exists()
        assert [e.content.text for e in store.snapshot().events] == ["controlled"]


def test_live_original_pid_never_becomes_success_from_empty_records(monkeypatch):
    elapsed = [0.0]
    monkeypatch.setattr(probe.time, "monotonic", lambda: elapsed[0])
    monkeypatch.setattr(probe.time, "sleep", lambda n: elapsed.__setitem__(0, elapsed[0] + n))
    monkeypatch.setattr(probe, "same_process", lambda *_: True)
    monkeypatch.setattr(probe, "worker_facts", lambda _: [])
    assert not probe.wait_workers_ended(None, [{"pid": 1, "created_at": 1}], 0.1)
    assert elapsed[0] >= 0.1


@pytest.mark.parametrize("mode", ["delayed", "wrong_cwd", "changed_birth"])
def test_positive_direct_exec_binding_waits_same_process_and_refuses_wrong_origin(tmp_path, mode):
    executable = Path("/bin/sleep")
    if mode == "delayed":
        code = "import os,time;time.sleep(.1);os.execv('/bin/sleep',['sleep','5'])"
    else:
        code = "import time;time.sleep(5)"
    process = subprocess.Popen([sys.executable, "-c", code], cwd=tmp_path)
    try:
        view = SimpleNamespace(
            pid=process.pid, birth=psutil.Process(process.pid).create_time(), status=None
        )
        view.pump = lambda: setattr(view, "status", process.poll())
        if mode == "delayed":
            facts = probe.bind_direct_native(view, executable, tmp_path, 2)
            assert facts["native_executable_verified"] and facts["native_pid"] == process.pid
            assert not facts["owning_foreground_helper"]
        elif mode == "wrong_cwd":
            with pytest.raises(TimeoutError, match="not verified"):
                probe.bind_direct_native(view, sys.executable, tmp_path / "wrong", 0.05)
        else:
            view.birth -= 1
            with pytest.raises(ValueError, match="original Native child changed"):
                probe.bind_direct_native(view, executable, tmp_path, 0.05)
    finally:
        process.terminate()
        process.wait(timeout=1)
