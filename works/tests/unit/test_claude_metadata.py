"""Private native metadata must not bootstrap clients or infer dead sessions."""

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.claude import metadata

SID = "10000000-0000-4000-8000-000000000000"
EXECUTABLE = (1, 2, 3, 4, 5)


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
        metadata, "_process", lambda pid, deadline: (123.45, "linux::pid:[42]", EXECUTABLE, cwd)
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
    assert (value.pid, value.created_at, value.cwd, value.status) == (42, 123.45, cwd, "idle")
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
        ("startedAt", 1),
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
        return 123.45, "linux::pid:[42]", EXECUTABLE, cwd

    monkeypatch.setattr(metadata, "_process", mutate)
    unknown(published)


def test_process_birth_changes_are_unknown(published, monkeypatch):
    _, cwd, _, _ = published
    values = iter(
        [
            (123.45, "linux::pid:[42]", EXECUTABLE, cwd),
            (123.46, "linux::pid:[42]", EXECUTABLE, cwd),
        ]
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
    # Exercise OS birth/file identity/cwd collection against this local Python, never a client.
    if not sys.platform.startswith("linux"):
        return

    info = Path("/proc/self/exe").stat()
    executable = info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns
    value = metadata._process(os.getpid(), fake_clock.monotonic() + 5)
    assert value[0] == metadata.psutil.Process(os.getpid()).create_time()
    assert value[2:] == (executable, Path.cwd())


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
        return 123.45, "linux::pid:[42]", EXECUTABLE, cwd

    monkeypatch.setattr(metadata, "_process", replace_directory)
    unknown(published)


@pytest.mark.parametrize("release", ["2.1.209", "99.0.0", None])
def test_published_release_is_actual_observation_not_build_allowlist(published, release):
    _, _, path, record = published
    record["version"] = release
    path.write_text(json.dumps(record))
    assert observe(published).client_version == release


@pytest.mark.parametrize("token", [None, "12344", 12345, "obsolete-token"])
def test_optional_native_birth_token_is_not_ownership_authority(published, token):
    _, _, path, record = published
    record["procStart"] = token
    path.write_text(json.dumps(record))
    assert observe(published).created_at == 123.45


def test_pid_publication_older_than_current_process_is_unknown(published, monkeypatch):
    _, cwd, path, _ = published
    stamp = path.stat()
    birth = max(stamp.st_mtime_ns, stamp.st_ctime_ns) / 1e9 + 1
    monkeypatch.setattr(
        metadata, "_process", lambda *args: (birth, "linux::pid:[42]", EXECUTABLE, cwd)
    )
    unknown(published)


@pytest.mark.parametrize(
    "field,value,label",
    [
        ("pid", 43, "pid"),
        ("kind", "PRIVATE", "kind"),
        ("entrypoint", "PRIVATE", "entrypoint"),
        ("sessionId", "PRIVATE", "session_id"),
        ("startedAt", 1, "start"),
        ("pidDomain", "PRIVATE", "pid_domain"),
        ("cwd", "/PRIVATE", "cwd_native"),
        ("status", ["PRIVATE"], "status"),
    ],
)
def test_actual_record_refusal_retains_only_failed_field_names(published, field, value, label):
    _, _, path, record = published
    record[field] = value
    path.write_text(json.dumps(record))
    with pytest.raises(metadata.MetadataUnknown) as caught:
        observe(published)
    error = caught.value
    error.add_note("metadata_fields=PRIVATE")
    details = metadata.failure_details(error)
    assert str(error) == "Claude native metadata cannot be verified"
    assert "metadata_site=observe:" in details
    assert f"metadata_fields={label}," in details
    assert "metadata_cause=none" in details
    assert "PRIVATE" not in details and str(path) not in details


def test_actual_missing_publication_retains_only_closed_cause_and_site(published):
    published[2].unlink()
    with pytest.raises(metadata.MetadataUnknown) as caught:
        observe(published)
    details = metadata.failure_details(caught.value)
    assert "metadata_site=_read_snapshot:" in details
    assert "metadata_cause=FileNotFoundError" in details and "metadata_errno=2" in details
    assert str(published[0]) not in details


def test_unattributed_error_does_not_invent_a_metadata_site():
    error = metadata.MetadataUnknown("PRIVATE")
    error.__cause__ = OSError(13, "/PRIVATE")
    assert metadata.failure_details(error) == ""


def test_malformed_native_json_keeps_closed_decode_error_without_document(published):
    published[2].write_bytes(b'{"PRIVATE":')
    with pytest.raises(metadata.MetadataUnknown) as caught:
        observe(published)
    details = metadata.failure_details(caught.value)
    assert "metadata_cause=JSONDecodeError" in details
    assert "PRIVATE" not in details and str(published[2]) not in details


@pytest.mark.parametrize("role", ["owner-publication", "owner-recheck"])
def test_missing_owner_entry_identifies_initial_or_stability_read_without_filename(
    published, monkeypatch, role
):
    _, cwd, path, _ = published
    if role == "owner-publication":
        path.unlink()
    else:

        def process(pid, deadline):
            path.unlink()
            return 123.45, "linux::pid:[42]", EXECUTABLE, cwd

        monkeypatch.setattr(metadata, "_process", process)
    with pytest.raises(metadata.MetadataUnknown) as caught:
        observe(published)
    caught.value.__cause__.add_note("metadata_entry=/PRIVATE")
    details = metadata.failure_details(caught.value)
    assert "metadata_site=_read_snapshot:" in details
    assert "metadata_cause=FileNotFoundError" in details
    assert f"metadata_entry={role}" in details
    assert str(path) not in details and "PRIVATE" not in details


@pytest.mark.parametrize("value", ["/native/authored.sock", None, "", 42, "invalid\0path"])
def test_optional_messaging_address_is_only_from_exact_stable_native_snapshot(published, value):
    _, _, path, record = published
    record["messagingSocketPath"] = value
    path.write_text(json.dumps(record))
    result = observe(published)
    assert result.messaging_socket == (value if value == "/native/authored.sock" else None)


def test_changed_native_messaging_field_invalidates_the_whole_observation(published, monkeypatch):
    _, cwd, path, record = published
    record["messagingSocketPath"] = "/native/first.sock"
    path.write_text(json.dumps(record))

    def changed(pid, deadline):
        record["messagingSocketPath"] = "/native/replaced.sock"
        path.write_text(json.dumps(record))
        return 123.45, "linux::pid:[42]", EXECUTABLE, cwd

    monkeypatch.setattr(metadata, "_process", changed)
    unknown(published)
