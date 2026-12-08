"""Private native metadata must not bootstrap clients or infer dead sessions."""

import hashlib
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.claude import metadata

SID = "10000000-0000-4000-8000-000000000000"
HASH = "a" * 64


@pytest.fixture
def published(tmp_path, monkeypatch, fake_clock):
    monkeypatch.setattr(metadata, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    home = tmp_path / "native-profile"
    home.mkdir(mode=0o700)
    sessions = home / "sessions"
    sessions.mkdir(mode=0o700)
    cwd = tmp_path / "native-work"
    cwd.mkdir()
    record = dict(
        pid=42,
        version="2.1.295",
        kind="interactive",
        entrypoint="cli",
        sessionId=SID,
        procStart="12345",
        pidDomain="linux::pid:[42]",
        cwd=str(cwd),
        status="idle",
    )
    path = sessions / "42.json"
    path.write_text(json.dumps(record))
    monkeypatch.setattr(metadata.sys, "platform", "linux")
    monkeypatch.setattr(
        metadata, "_process", lambda pid, deadline: ("12345", "linux::pid:[42]", HASH, cwd)
    )
    return home, cwd, path, record


def observe(published):
    home, cwd, _, _ = published
    return metadata.observe(home, 42, SID, cwd)


def unknown(published):
    with pytest.raises(metadata.MetadataUnknown) as error:
        observe(published)
    assert str(error.value) == "Claude native metadata cannot be verified"


def test_idle_and_busy_observations_are_read_only(published):
    home, cwd, path, record = published
    key = path.parent / "42.secret.key"
    key.write_text("NEVER READ THIS KEY")
    before = {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in [path, key]}
    value = observe(published)
    assert (value.pid, value.proc_start, value.cwd, value.status) == (42, "12345", cwd, "idle")
    assert before == {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in [path, key]}
    record["status"] = "busy"
    path.write_text(json.dumps(record))
    assert observe(published).status == "busy"
    assert sorted(p.name for p in home.iterdir()) == ["sessions"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("pid", True),
        ("pid", 43),
        ("kind", "background"),
        ("entrypoint", "sdk"),
        ("sessionId", "20000000-0000-4000-8000-000000000000"),
        ("procStart", "12344"),
        ("procStart", 12345),
        ("pidDomain", "linux::pid:[foreign]"),
        ("cwd", "/foreign"),
        ("status", "waiting"),
        ("status", ["idle"]),
    ],
)
def test_foreign_stale_or_unverified_record_is_unknown(published, field, value):
    _, _, path, record = published
    record[field] = value
    path.write_text(json.dumps(record))
    unknown(published)


@pytest.mark.parametrize(
    "raw", [b"", b"[]", b"{", b'{"pid":42,"pid":42}', b'{"x":NaN}', b"\xff", b" " * 65537]
)
def test_malformed_or_oversized_is_unknown(published, raw):
    published[2].write_bytes(raw)
    unknown(published)


@pytest.mark.parametrize(
    "kind",
    [
        "absent",
        "symlink",
        "fifo",
        "directory",
        "sessions-symlink",
        "home-symlink",
        "writable-parent",
    ],
)
def test_unsafe_paths_do_not_create_or_follow_sources(published, kind):
    home, _, path, _ = published
    if kind == "sessions-symlink":
        target = home / "original"
        path.parent.rename(target)
        (home / "sessions").symlink_to(target, target_is_directory=True)
    elif kind == "home-symlink":
        target = home.with_name("original")
        home.rename(target)
        home.symlink_to(target, target_is_directory=True)
    elif kind == "writable-parent":
        path.parent.chmod(0o777)
    else:
        raw = path.read_bytes()
        path.unlink()
        if kind == "symlink":
            target = path.with_suffix(".target")
            target.write_bytes(raw)
            path.symlink_to(target)
        elif kind == "fifo":
            os.mkfifo(path)
        elif kind == "directory":
            path.mkdir()
    unknown(published)


def test_file_changes_across_process_observation_are_unknown(published, monkeypatch):
    _, cwd, path, record = published

    def mutate(pid, deadline):
        record["status"] = "busy"
        path.write_text(json.dumps(record))
        return "12345", "linux::pid:[42]", HASH, cwd

    monkeypatch.setattr(metadata, "_process", mutate)
    unknown(published)


def test_process_birth_changes_are_unknown(published, monkeypatch):
    _, cwd, _, _ = published
    values = iter(
        [("12345", "linux::pid:[42]", HASH, cwd), ("12346", "linux::pid:[42]", HASH, cwd)]
    )
    monkeypatch.setattr(metadata, "_process", lambda *args: next(values))
    unknown(published)


@pytest.mark.parametrize("timeout", [0, -1, True, float("nan"), float("inf")])
def test_invalid_budget_is_unknown(published, timeout):
    home, cwd, _, _ = published
    with pytest.raises(metadata.MetadataUnknown):
        metadata.observe(home, 42, SID, cwd, timeout)


def test_unknown_platform_does_not_invoke_client(published, monkeypatch):
    monkeypatch.setattr(metadata.sys, "platform", "unverified")
    unknown(published)


def test_linux_process_snapshot_refuses_foreign_executable(monkeypatch, fake_clock):
    monkeypatch.setattr(metadata, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    # Exercise OS birth/hash/cwd collection against this local Python, never a client.
    if not sys.platform.startswith("linux"):
        return

    checksum = hashlib.sha256(Path("/proc/self/exe").read_bytes()).hexdigest()
    value = metadata._process(os.getpid(), fake_clock.monotonic() + 5)
    assert value[0] == Path("/proc/self/stat").read_text().rsplit(")", 1)[1].split()[19]
    assert value[2:] == (checksum, Path.cwd())


def test_replaced_session_directory_cannot_replay_old_metadata(published, monkeypatch):
    home, cwd, path, record = published
    changed = False

    def replace_directory(pid, deadline):
        nonlocal changed
        if not changed:
            path.parent.rename(home / "old-sessions")
            path.parent.mkdir(mode=0o700)
            record["sessionId"] = "20000000-0000-4000-8000-000000000000"
            path.write_text(json.dumps(record))
            changed = True
        return "12345", "linux::pid:[42]", HASH, cwd

    monkeypatch.setattr(metadata, "_process", replace_directory)
    unknown(published)


@pytest.mark.parametrize("release", ["2.1.209", "99.0.0", None])
def test_published_release_is_actual_observation_not_build_allowlist(published, release):
    _, _, path, record = published
    record["version"] = release
    path.write_text(json.dumps(record))
    assert observe(published).client_version == release
