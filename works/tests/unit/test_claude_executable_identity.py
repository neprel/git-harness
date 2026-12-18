"""Bounded metadata observation uses OS file identity, never binary content."""

import json
import os
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses.claude import metadata

SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture(params=["linux", "darwin"])
def native(tmp_path, monkeypatch, request):
    """Real private files and fake process APIs; no executable is launched."""
    binary = tmp_path / "native"
    binary.write_bytes(b"synthetic executable; do not read or execute")
    home = tmp_path / "profile"
    sessions = home / "sessions"
    sessions.mkdir(parents=True, mode=0o700)
    proc = tmp_path / "proc"
    process_dir = proc / "42"
    process_dir.mkdir(parents=True)
    (process_dir / "exe").symlink_to(binary)
    start = "12345" if request.param == "linux" else "Thu Dec  3 11:00:00 2026"
    domain = "linux::pid:[42]" if request.param == "linux" else "darwin"
    record = dict(
        pid=42,
        kind="interactive",
        entrypoint="cli",
        sessionId=SID,
        procStart=start,
        pidDomain=domain,
        cwd=str(tmp_path),
        status="idle",
    )
    path = sessions / "42.json"
    path.write_text(json.dumps(record))
    fields = ["S"] + ["0"] * 18 + [start]
    (process_dir / "stat").write_text("42 (fixture) " + " ".join(fields))
    state = SimpleNamespace(
        binary=binary,
        home=home,
        cwd=tmp_path,
        path=path,
        birth=1796295600.5,
        executable=binary,
        arguments=[str(binary)],
        directory=tmp_path,
        platform=request.param,
    )
    process = SimpleNamespace(
        create_time=lambda: state.birth,
        exe=lambda: str(state.executable),
        cwd=lambda: str(state.directory),
        cmdline=lambda: state.arguments,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
    )
    monkeypatch.setattr(
        metadata, "psutil", SimpleNamespace(Process=lambda pid: process, Error=psutil.Error)
    )
    monkeypatch.setattr(metadata, "process_alive", lambda identity: True)
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform=request.param))
    original_readlink = os.readlink

    def readlink(path, *args, **kwargs):
        if str(path) in {str(process_dir / "ns/pid"), "/proc/self/ns/pid"}:
            return "pid:[42]"
        if path == process_dir / "cwd":
            return str(state.directory)
        return original_readlink(path, *args, **kwargs)

    monkeypatch.setattr(metadata.os, "readlink", readlink)
    monkeypatch.setattr(metadata, "Path", lambda path: proc if path == "/proc" else Path(path))
    original_open = Path.open

    def open_file(path, *args, **kwargs):
        mode = args[0] if args else kwargs.get("mode", "r")
        if path in {binary, process_dir / "exe"} and ("r" in mode or "+" in mode):
            pytest.fail("metadata must not open executable contents")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_file)
    return state


def observe(native):
    return metadata.observe(native.home, 42, SID, native.cwd)


def test_stable_observation_and_equality_use_os_identity_without_binary_reads(native):
    before = native.path.read_bytes(), native.path.stat()
    first = observe(native)
    assert first == observe(native)
    info = native.binary.stat()
    assert first.executable_identity == (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )
    assert first != replace(first, executable_identity=(0, 0, 0, 0, 0))
    assert asdict(first)["executable_identity"] == first.executable_identity
    assert "executable_sha256" not in asdict(first)
    assert (native.path.read_bytes(), native.path.stat()) == before


@pytest.mark.parametrize("change", ["replacement", "in-place", "birth", "cwd", "entry"])
def test_changed_executable_or_process_during_observation_is_unknown(native, monkeypatch, change):
    original = metadata._process
    calls = 0

    def changing(pid, deadline):
        nonlocal calls
        calls += 1
        if calls == 2:
            if change == "replacement":
                replacement = native.binary.with_name("replacement")
                replacement.write_bytes(b"another compatible executable")
                replacement.replace(native.binary)
            elif change == "in-place":
                # Size change is deterministic, independent of timestamp granularity.
                native.binary.write_bytes(b"changed")
            elif change == "birth":
                native.birth += 0.000001
            elif change == "cwd":
                native.directory = native.home
            else:
                other = native.binary.with_name("different-entry")
                other.write_bytes(b"unrelated")
                native.arguments = [str(other)]
        return original(pid, deadline)

    monkeypatch.setattr(metadata, "_process", changing)
    with pytest.raises(metadata.MetadataUnknown):
        observe(native)
    assert calls == 2
