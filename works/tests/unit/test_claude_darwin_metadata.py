"""Known-PID Darwin native token controls; never a Claude process."""

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses.claude import metadata, supervisor
from git_harness.processes import ProcessIdentity

START = "Thu Dec  3 11:00:00 2026"


@pytest.fixture
def candidate(monkeypatch, tmp_path, fake_clock):
    monkeypatch.setattr(metadata, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    binary = tmp_path / "not-native"
    binary.write_bytes(b"synthetic executable identity; never executed")
    checksum = hashlib.sha256(binary.read_bytes()).hexdigest()
    state = SimpleNamespace(
        identity=ProcessIdentity(42, 1796295600.5),
        checksum=checksum,
        binary=binary,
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
            exe=lambda: str(binary),
            cwd=lambda: str(tmp_path),
        )

    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(metadata, "psutil", SimpleNamespace(Process=process, Error=psutil.Error))

    def alive(identity):
        state.live.append(identity)
        return identity == state.identity

    monkeypatch.setattr(metadata, "process_alive", alive)
    monkeypatch.setattr(metadata, "executable_hashes", lambda: {checksum})
    return state


def observed(candidate):
    return metadata._process(42, candidate.clock.monotonic() + 5)


def test_exact_native_birth_string_domain_hash_and_cwd(candidate):
    assert observed(candidate) == (
        START,
        "darwin",
        candidate.checksum,
        candidate.cwd,
        candidate.identity.created_at,
    )
    assert candidate.calls == [42]
    assert candidate.live == [candidate.identity, candidate.identity]
    assert candidate.identity.created_at % 1 == 0.5


@pytest.mark.parametrize("birth", [float("nan"), float("inf"), float("-inf"), 1e30])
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
    "birth,expected",
    [
        (0.5, "Thu Jan  1 00:00:00 1970"),
        (951827696.999999, "Tue Feb 29 12:34:56 2000"),
        (1709251199.9, "Thu Feb 29 23:59:59 2024"),
        (2147483647.999999, "Tue Jan 19 03:14:07 2038"),
        (4102444800.5, "Fri Jan  1 00:00:00 2100"),
    ],
)
def test_exact_kernel_seconds_UTC_C_day_padding(candidate, monkeypatch, birth, expected):
    candidate.identity = ProcessIdentity(42, birth)
    # Locale/timezone APIs are not used or mutated by the reader.
    import locale

    monkeypatch.setattr(locale, "setlocale", lambda *args: pytest.fail("global locale mutation"))
    monkeypatch.setattr(time, "tzset", lambda: pytest.fail("global timezone mutation"))
    monkeypatch.setenv("TZ", "Pacific/Honolulu")
    assert observed(candidate)[0] == expected
    assert candidate.live == [candidate.identity, candidate.identity]


def test_changed_exact_process_birth_refuses(candidate, monkeypatch):
    live = iter([True, False])
    monkeypatch.setattr(metadata, "process_alive", lambda identity: next(live))
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


def test_unknown_binary_and_expired_deadline_refuse_before_formatting(candidate, monkeypatch):
    monkeypatch.setattr(metadata, "executable_hashes", lambda: set())
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)
    with pytest.raises(metadata.MetadataUnknown):
        metadata._process(42, candidate.clock.monotonic())
    assert candidate.calls == [42]
    assert candidate.live == [candidate.identity]


@pytest.mark.parametrize(
    "field,value",
    [
        (None, None),
        ("procStart", "12345"),
        ("missing_procStart", None),
        ("pidDomain", "linux::fixture"),
    ],
)
def test_published_mac_record_requires_native_domain_and_token(tmp_path, monkeypatch, field, value):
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
    monkeypatch.setattr(metadata, "platform", SimpleNamespace(machine=lambda: "x86_64"))
    monkeypatch.setattr(
        metadata, "_process", lambda pid, deadline: (START, "darwin", "pin", tmp_path)
    )
    if field:
        with pytest.raises(metadata.MetadataUnknown):
            metadata.observe(home, 42, native_id, tmp_path)
    else:
        before = (folder / "42.json").read_bytes()
        result = metadata.observe(home, 42, native_id, tmp_path)
        assert (result.proc_start, result.pid_domain, result.status) == (START, "darwin", "idle")
        assert (folder / "42.json").read_bytes() == before


@pytest.mark.parametrize(
    "platform,machine,supported",
    [
        ("linux", "aarch64", True),
        ("darwin", "x86_64", True),
        ("darwin", "arm64", False),
        ("linux", "x86_64", False),
    ],
)
def test_platform_and_native_pin_selection(monkeypatch, platform, machine, supported):
    monkeypatch.setattr(supervisor, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(supervisor, "platform", SimpleNamespace(machine=lambda: machine))
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform=platform))
    assert supervisor.supported_platform() is supported
    assert metadata.executable_hashes() == (
        metadata._MAC_EXECUTABLE_HASHES if platform == "darwin" else metadata._EXECUTABLE_HASHES
    )
    assert metadata._MAC_EXECUTABLE_HASHES.isdisjoint(metadata._EXECUTABLE_HASHES)


@pytest.mark.darwin_kernel
def test_real_ordinary_python_identity_uses_native_ps_string(monkeypatch, fake_clock):
    monkeypatch.setattr(metadata, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    path = Path(psutil.Process().exe())
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(metadata.MetadataUnknown):
        metadata._darwin_process(os.getpid(), fake_clock.monotonic() + 5)
    monkeypatch.setattr(metadata, "executable_hashes", lambda: {checksum})
    result = metadata._darwin_process(os.getpid(), fake_clock.monotonic() + 5)
    oracle = subprocess.run(
        ["/bin/ps", "-o", "lstart=", "-p", str(os.getpid())],
        env={**os.environ, "LC_ALL": "C", "TZ": "UTC"},
        capture_output=True,
        check=True,
    )
    assert result[0] == oracle.stdout.decode("ascii").strip()
    assert not oracle.stderr and metadata.valid_proc_start(result[0])
    assert result[1:4] == ("darwin", checksum, Path.cwd())
    assert result[4] == psutil.Process(os.getpid()).create_time()
