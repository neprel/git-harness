"""Known-PID Darwin native token controls; never a Claude process."""

import json
import os
import time
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses.claude import metadata, supervisor
from git_harness.processes import ProcessIdentity

START = "former optional native token"


@pytest.fixture
def candidate(monkeypatch, tmp_path, fake_clock):
    monkeypatch.setattr(metadata, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    binary = tmp_path / "not-native"
    binary.write_bytes(b"synthetic executable identity; never executed")
    info = binary.stat()
    executable_identity = (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )
    state = SimpleNamespace(
        identity=ProcessIdentity(42, 1796295600.5),
        executable_identity=executable_identity,
        binary=binary,
        executable=binary,
        arguments=[str(binary)],
        environment={},
        cwd=tmp_path,
        live=[],
        calls=[],
        clock=fake_clock,
    )

    def process(pid):
        assert pid == 42
        state.calls.append(pid)
        return SimpleNamespace(
            create_time=lambda: state.identity.created_at,
            exe=lambda: str(state.executable),
            cwd=lambda: str(tmp_path),
            cmdline=lambda: state.arguments,
            environ=lambda: state.environment,
            uids=lambda: SimpleNamespace(real=os.geteuid()),
        )

    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(metadata, "psutil", SimpleNamespace(Process=process, Error=psutil.Error))

    def alive(identity):
        state.live.append(identity)
        return identity == state.identity

    monkeypatch.setattr(metadata, "process_alive", alive)
    return state


def observed(candidate):
    return metadata._process(42, candidate.clock.monotonic() + 5)


def test_exact_os_creation_time_domain_file_identity_and_cwd(candidate):
    assert observed(candidate) == (
        candidate.identity.created_at,
        "darwin",
        candidate.executable_identity,
        candidate.cwd,
    )
    assert candidate.calls == [42]
    assert candidate.live == [candidate.identity, candidate.identity]
    assert candidate.identity.created_at % 1 == 0.5


@pytest.mark.parametrize("birth", [float("nan"), float("inf"), float("-inf"), 0, -1])
def test_unrepresentable_kernel_birth_refuses(candidate, birth):
    candidate.identity = ProcessIdentity(42, birth)
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


@pytest.mark.parametrize(
    "error", [PermissionError(), psutil.AccessDenied(42), psutil.NoSuchProcess(42)]
)
def test_unreadable_kernel_identity_refuses(candidate, monkeypatch, error):
    def denied(pid):
        raise error

    monkeypatch.setattr(metadata.psutil, "Process", denied)
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


@pytest.mark.parametrize(
    "birth", [0.5, 951827696.999999, 1709251199.9, 2147483647.999999, 4102444800.5]
)
def test_os_create_time_needs_no_timezone_formatting(candidate, monkeypatch, birth):
    candidate.identity = ProcessIdentity(42, birth)
    import locale

    monkeypatch.setattr(locale, "setlocale", lambda *args: pytest.fail("global locale mutation"))
    monkeypatch.setattr(time, "tzset", lambda: pytest.fail("global timezone mutation"))
    monkeypatch.setenv("TZ", "Pacific/Honolulu")
    assert observed(candidate)[0] == birth
    assert candidate.live == [candidate.identity, candidate.identity]


def test_changed_exact_process_birth_refuses(candidate, monkeypatch):
    live = iter([True, False])
    monkeypatch.setattr(metadata, "process_alive", lambda identity: next(live))
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


def test_changed_binary_is_observed_but_expired_deadline_still_refuses(candidate):
    candidate.binary.write_bytes(b"new compatible executable bytes")
    result = observed(candidate)
    assert result[2] != candidate.executable_identity
    assert result[2][:2] == candidate.executable_identity[:2]
    with pytest.raises(metadata.MetadataUnknown):
        metadata._process(42, candidate.clock.monotonic())


@pytest.mark.parametrize(
    "field,value",
    [
        (None, None),
        ("procStart", "12345"),
        ("missing_procStart", None),
        ("pidDomain", "linux::fixture"),
    ],
)
def test_published_mac_record_uses_domain_and_os_publication_time(
    tmp_path, monkeypatch, field, value
):
    home = tmp_path / "profile"
    folder = home / "sessions"
    folder.mkdir(parents=True, mode=0o700)
    native_id = "10000000-0000-4000-8000-000000000000"
    record = dict(
        pid=42,
        version=metadata.VERSION,
        kind="interactive",
        entrypoint="cli",
        sessionId=native_id,
        procStart=START,
        pidDomain="darwin",
        cwd=str(tmp_path),
        status="idle",
    )
    if field == "missing_procStart":
        del record["procStart"]
    elif field:
        record[field] = value
    (folder / "42.json").write_text(json.dumps(record))
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(
        metadata, "_process", lambda pid, deadline: (100.5, "darwin", (1, 2, 3, 4, 5), tmp_path)
    )
    if field == "pidDomain":
        with pytest.raises(metadata.MetadataUnknown):
            metadata.observe(home, 42, native_id, tmp_path)
    else:
        before = (folder / "42.json").read_bytes()
        result = metadata.observe(home, 42, native_id, tmp_path)
        assert (result.created_at, result.pid_domain, result.status) == (100.5, "darwin", "idle")
        assert (folder / "42.json").read_bytes() == before


@pytest.mark.parametrize(
    "platform,machine,supported",
    [
        ("linux", "aarch64", True),
        ("darwin", "x86_64", True),
        ("darwin", "arm64", True),
        ("linux", "x86_64", True),
    ],
)
def test_platform_and_native_pin_selection(monkeypatch, platform, machine, supported):
    monkeypatch.setattr(supervisor, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform=platform))
    assert supervisor.supported_platform() is supported


@pytest.mark.darwin_kernel
def test_real_ordinary_python_identity_uses_os_create_time(monkeypatch, fake_clock):
    monkeypatch.setattr(metadata, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    path = Path(psutil.Process().exe())
    info = path.stat()
    executable_identity = (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )
    result = metadata._process(os.getpid(), fake_clock.monotonic() + 5)
    assert result == (psutil.Process().create_time(), "darwin", executable_identity, Path.cwd())


@pytest.mark.parametrize("route", ["absolute", "relative", "alias", "process-path"])
def test_actual_entry_aliases_bind_to_same_executable(candidate, route):
    if route == "relative":
        candidate.arguments[:] = ["./" + candidate.binary.name]
    elif route == "alias":
        alias = candidate.binary.with_name("claude-alias")
        alias.symlink_to(candidate.binary)
        candidate.arguments[:] = [str(alias)]
    elif route == "process-path":
        candidate.binary.chmod(0o700)
        candidate.arguments[:] = [candidate.binary.name]
        candidate.environment["PATH"] = str(candidate.binary.parent)
    info = candidate.binary.stat()
    assert observed(candidate)[2] == (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


@pytest.mark.parametrize("change", ["wrong-executable", "missing-process-path", "wrong-uid"])
def test_actual_entry_cannot_be_replaced_by_unrelated_regular_file_or_observer_path(
    candidate, monkeypatch, change
):
    if change == "wrong-executable":
        other = candidate.binary.with_name("another-existing-executable")
        other.write_bytes(b"unrelated executable")
        candidate.executable = other
    elif change == "missing-process-path":
        candidate.binary.chmod(0o700)
        candidate.arguments[:] = [candidate.binary.name]
        monkeypatch.setenv("PATH", str(candidate.binary.parent))
    else:
        original = metadata.psutil.Process

        def process(pid):
            value = original(pid)
            value.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
            return value

        monkeypatch.setattr(metadata.psutil, "Process", process)
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)
