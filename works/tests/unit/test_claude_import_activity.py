"""Fresh projection and known published writers; no client or native facts claimed."""

import json
import os
from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import ProbeRequest, WriteHistoryRequest
from git_harness.harnesses.claude import import_activity, managed, metadata, read_context, storage
from git_harness.history import (
    EventKind,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def imported(workspace, monkeypatch):
    # Existing records model Linux token/domain independently of the test host.
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="linux"))
    event = PortableEvent(
        "import-1",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("exact 世界\nsecond line"),
        Role.USER,
    )
    request = WriteHistoryRequest(
        workspace.work, workspace.environment, (event,), ProjectionBoundary(1, 1, "import-1"), 5
    )
    result = storage.materialize(request)
    home = storage.native_home(workspace.environment)
    native = replace(result.session, history_context=read_context.encode(result.session, home))
    monkeypatch.setattr("git_harness.harnesses.claude.supervisor.supported_platform", lambda: True)
    return SimpleNamespace(native=native, home=home, request=ProbeRequest(native, 5))


def publish(imported, pid=987654321, **changes):
    folder = imported.home / "sessions"
    folder.mkdir(mode=0o700, exist_ok=True)
    record = {
        "pid": pid,
        "sessionId": imported.native.session_id,
        "version": metadata.VERSION,
        "cwd": str(imported.native.launch_directory),
        "procStart": "123",
        "pidDomain": "linux::fixture",
    }
    record.update(changes)
    path = folder / f"{pid}.json"
    path.write_text(json.dumps(record))
    path.chmod(0o600)
    return path


def domain(monkeypatch):
    original = os.readlink
    monkeypatch.setattr(
        os,
        "readlink",
        lambda path, *a, **k: (
            "fixture" if str(path) == "/proc/self/ns/pid" else original(path, *a, **k)
        ),
    )


def test_sealed_fresh_candidate_with_no_published_replacement_is_inactive(imported):
    before = imported.native.history_path.read_bytes()
    result = managed.probe(imported.request)
    assert result.available is False and result.status == "offline" and not result.safe_terminal
    assert imported.native.history_path.read_bytes() == before
    assert not (imported.home / "sessions").exists()


def test_appended_import_is_inactive_without_a_published_writer(imported):
    path = imported.native.history_path
    records = [json.loads(line) for line in path.read_bytes().splitlines()]
    record = dict(records[-1])
    record["uuid"] = "22222222-2222-4222-8222-222222222222"
    record["parentUuid"] = records[-1]["uuid"]
    record["message"] = {"role": "user", "content": "appended native turn"}
    with path.open("ab") as stream:
        stream.write((json.dumps(record) + "\n").encode())
    result = managed.probe(imported.request)
    assert result.available is False and result.status == "offline"


def test_empty_existing_native_registry_and_dead_known_record(imported, monkeypatch):
    domain(monkeypatch)
    publish(imported)
    assert managed.probe(imported.request).available is False


def test_live_matching_native_writer_refuses_import(imported, monkeypatch):
    domain(monkeypatch)
    publish(imported, os.getpid())
    monkeypatch.setattr(
        metadata,
        "_process",
        lambda pid, deadline: (123.0, "linux::fixture", "pin", imported.native.launch_directory),
    )
    result = managed.probe(imported.request)
    assert result.available is True and result.status == "busy" and not result.safe_terminal


@pytest.mark.parametrize("case", ["live", "dead", "wrong-domain", "wrong-start"])
def test_darwin_published_writer_uses_its_native_domain_and_birth_token(
    imported, monkeypatch, case
):
    start = "Thu Dec  3 11:00:00 2026"
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    pid = 987654321 if case == "dead" else os.getpid()
    publish(
        imported,
        pid,
        procStart=start,
        startedAt=1 if case == "wrong-start" else 124000,
        pidDomain="linux::fixture" if case == "wrong-domain" else "darwin",
    )
    monkeypatch.setattr(
        metadata,
        "_process",
        lambda incoming, deadline: (123.0, "darwin", "pin", imported.native.launch_directory),
    )
    result = managed.probe(imported.request)
    assert result.available is (True if case == "live" else False if case == "dead" else None)
    assert not result.safe_terminal


@pytest.mark.parametrize(
    "change",
    ["profile", "missing-sidecar", "extended", "rewritten", "malformed", "foreign", "replacement"],
)
def test_unknown_or_changed_fresh_origin_never_becomes_inactive(imported, monkeypatch, change):
    path = imported.native.history_path
    request = imported.request
    if change == "profile":
        request = replace(request, session=replace(imported.native, history_context=None))
    elif change == "missing-sidecar":
        storage._sidecar_path(imported.home, imported.native.session_id).unlink()
    elif change == "extended":
        path.write_bytes(path.read_bytes() + b"\n")
    elif change == "rewritten":
        path.write_bytes(path.read_bytes().replace(b"exact", b"other"))
    elif change == "malformed":
        publish(imported).write_text("{")
    elif change == "foreign":
        publish(imported, pidDomain="foreign")
    else:
        original = import_activity._published
        count = 0

        def changed(*args):
            nonlocal count
            count += 1
            if count == 2:
                publish(imported)
            return original(*args)

        monkeypatch.setattr(import_activity, "_published", changed)
    assert managed.probe(request).available is None


def test_unrelated_valid_native_record_is_not_an_arbitrary_writer(imported):
    publish(imported, sessionId="10000000-0000-4000-8000-000000000000")
    assert managed.probe(imported.request).available is False


def test_stale_native_record_with_live_recycled_pid_remains_unknown(imported, monkeypatch):
    domain(monkeypatch)
    publish(imported, os.getpid())
    monkeypatch.setattr(
        metadata,
        "_process",
        lambda *a: ("other-birth", "linux::fixture", "pin", imported.native.launch_directory),
    )
    assert managed.probe(imported.request).available is None


def test_symlink_registry_is_unknown_without_reading_target(imported, tmp_path):
    (imported.home / "sessions").symlink_to(tmp_path, target_is_directory=True)
    assert managed.probe(imported.request).available is None


def test_repeated_observation_does_not_cache_offline(imported):
    assert managed.probe(imported.request).available is False
    publish(imported).write_text("{")
    assert managed.probe(imported.request).available is None


def test_empty_registry_is_positive_known_absence_without_creating_records(imported):
    directory = imported.home / "sessions"
    directory.mkdir(mode=0o700)
    before = {
        p: (p.read_bytes(), p.stat().st_mtime_ns) for p in imported.home.rglob("*") if p.is_file()
    }
    assert managed.probe(imported.request).available is False
    assert {
        p: (p.read_bytes(), p.stat().st_mtime_ns) for p in imported.home.rglob("*") if p.is_file()
    } == before
    assert list(directory.iterdir()) == []


@pytest.mark.parametrize("changes", [{"pidDomain": "wrong"}, {"cwd": "/other"}, {"pid": 1}])
def test_malformed_matching_native_identity_is_unknown(imported, monkeypatch, changes):
    domain(monkeypatch)
    publish(imported, **changes)
    assert managed.probe(imported.request).available is None


def test_writer_lifetime_change_between_snapshots_is_unknown(imported, monkeypatch):
    domain(monkeypatch)
    publish(imported, os.getpid())
    existence = iter([True, False])
    monkeypatch.setattr(import_activity.psutil, "pid_exists", lambda pid: next(existence))
    monkeypatch.setattr(
        metadata,
        "_process",
        lambda *a: (123.0, "linux::fixture", "pin", imported.native.launch_directory),
    )
    assert managed.probe(imported.request).available is None


@pytest.mark.parametrize("which", ["transcript", "sidecar"])
def test_identical_bytes_replacement_cannot_reuse_sealed_evidence(imported, monkeypatch, which):
    path = (
        imported.native.history_path
        if which == "transcript"
        else storage._sidecar_path(imported.home, imported.native.session_id)
    )
    original = import_activity._published

    def replaced(*args):
        raw = path.read_bytes()
        path.unlink()
        path.write_bytes(raw)
        return original(*args)

    monkeypatch.setattr(import_activity, "_published", replaced)
    assert managed.probe(imported.request).available is None


def test_private_directory_or_file_permission_change_is_unknown(imported):
    storage._sidecar_path(imported.home, imported.native.session_id).chmod(0o666)
    assert managed.probe(imported.request).available is None


def test_zero_timeout_never_returns_inactive(imported):
    assert managed.probe(replace(imported.request, timeout=0)).available is None


@pytest.mark.parametrize(
    "case", ["fresh", "stale", "present-bad", "missing-generation", "dead", "clock-limit"]
)
def test_owner_approved_Darwin_optional_writer_rule_retains_sealed_activity(
    imported, monkeypatch, case
):
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    path = publish(imported, 42, pidDomain="darwin", startedAt=100001)
    record = json.loads(path.read_bytes())
    del record["procStart"]
    birth, mtime = 100.000123456, 100002000000
    if case == "stale":
        birth, record["startedAt"], mtime = 200.654321, 150000, 202000000000
    elif case == "present-bad":
        record["procStart"] = "bad"
    elif case == "missing-generation":
        del record["startedAt"]
    elif case == "clock-limit":
        birth, record["startedAt"], mtime = 200.2, 210000, 212000000000
    path.write_text(json.dumps(record))
    os.utime(path, ns=(mtime, mtime))
    monkeypatch.setattr(import_activity.psutil, "pid_exists", lambda pid: case != "dead")
    monkeypatch.setattr(
        metadata,
        "_process",
        lambda pid, deadline: (
            birth,
            "darwin",
            "pin",
            imported.native.launch_directory,
        ),
    )
    before = imported.native.history_path.read_bytes(), path.read_bytes()
    result = managed.probe(imported.request)
    assert result.available is (False if case == "dead" else None if case == "stale" else True)
    assert not result.safe_terminal
    assert before == (imported.native.history_path.read_bytes(), path.read_bytes())


def test_Darwin_optional_writer_cannot_bypass_missing_sealed_projection(imported, monkeypatch):
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    storage._sidecar_path(imported.home, imported.native.session_id).unlink()
    assert managed.probe(imported.request).available is None


def test_Darwin_full_fractional_writer_birth_change_is_unknown(imported, monkeypatch):
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    path = publish(imported, 42, pidDomain="darwin", startedAt=100001)
    record = json.loads(path.read_bytes())
    del record["procStart"]
    path.write_text(json.dumps(record))
    os.utime(path, ns=(100002000000, 100002000000))
    monkeypatch.setattr(import_activity.psutil, "pid_exists", lambda pid: True)
    births = iter((100.000123, 100.000124))
    monkeypatch.setattr(
        metadata,
        "_process",
        lambda pid, deadline: (
            next(births),
            "darwin",
            "pin",
            imported.native.launch_directory,
        ),
    )
    assert managed.probe(imported.request).available is None
