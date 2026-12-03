"""Known-PID Darwin native token controls; never a Claude process."""

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses.claude import metadata, supervisor
from git_harness.processes import ProcessIdentity

START = "Thu Dec  3 11:00:00 2026"


@pytest.fixture
def candidate(monkeypatch, tmp_path):
    binary = tmp_path / "not-native"
    binary.write_bytes(b"synthetic executable identity; never executed")
    checksum = hashlib.sha256(binary.read_bytes()).hexdigest()
    state = SimpleNamespace(
        identity=ProcessIdentity(42, 123.5),
        checksum=checksum,
        binary=binary,
        cwd=tmp_path,
        output=(START + "\n").encode(),
        code=0,
        error=None,
        calls=[],
    )

    def process(pid):
        assert pid == 42
        return SimpleNamespace(
            create_time=lambda: 123.5, exe=lambda: str(binary), cwd=lambda: str(tmp_path)
        )

    def run(arguments, **kwargs):
        assert arguments == ["/bin/ps", "-o", "lstart=", "-p", "42"]
        assert kwargs["env"] == {"LC_ALL": "C", "TZ": "UTC"}
        assert kwargs["capture_output"] and 0 < kwargs["timeout"] <= 1
        state.calls.append("ps")
        if state.error:
            raise state.error
        return SimpleNamespace(returncode=state.code, stdout=state.output)

    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(metadata, "psutil", SimpleNamespace(Process=process, Error=psutil.Error))
    monkeypatch.setattr(
        metadata, "subprocess", SimpleNamespace(run=run, SubprocessError=subprocess.SubprocessError)
    )
    monkeypatch.setattr(metadata, "process_alive", lambda identity: identity == state.identity)
    monkeypatch.setattr(metadata, "executable_hashes", lambda: {checksum})
    return state


def observed(candidate):
    return metadata._process(42, time.monotonic() + 5)


def test_exact_native_birth_string_domain_hash_and_cwd(candidate):
    assert observed(candidate) == (START, "darwin", candidate.checksum, candidate.cwd)
    assert candidate.calls == ["ps"]


@pytest.mark.parametrize(
    "raw", [b"", b"12345\n", b"\xff", b"x" * 256, b"Thu Dec  3 11:00:00 2026 extra"]
)
def test_missing_malformed_or_wrong_platform_token_refuses(candidate, raw):
    candidate.output = raw
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


@pytest.mark.parametrize("error", [PermissionError(), subprocess.TimeoutExpired("ps", 1)])
def test_unreadable_or_stalled_ps_refuses(candidate, error):
    candidate.error = error
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


def test_failed_ps_exit_refuses(candidate):
    candidate.code = 1
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


def test_changed_exact_process_birth_refuses(candidate, monkeypatch):
    live = iter([True, False])
    monkeypatch.setattr(metadata, "process_alive", lambda identity: next(live))
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)


def test_unknown_binary_and_expired_deadline_precede_ps(candidate, monkeypatch):
    monkeypatch.setattr(metadata, "executable_hashes", lambda: set())
    with pytest.raises(metadata.MetadataUnknown):
        observed(candidate)
    with pytest.raises(metadata.MetadataUnknown):
        metadata._process(42, time.monotonic())
    assert candidate.calls == []


@pytest.mark.parametrize(
    "field,value", [(None, None), ("procStart", "12345"), ("pidDomain", "linux::fixture")]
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
    if field:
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


@pytest.mark.skipif(sys.platform != "darwin", reason="actual Darwin system ps primitive")
def test_real_ordinary_python_identity_uses_native_ps_string(monkeypatch):
    path = Path(psutil.Process().exe())
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(metadata.MetadataUnknown):
        metadata._darwin_process(os.getpid(), time.monotonic() + 5)
    monkeypatch.setattr(metadata, "executable_hashes", lambda: {checksum})
    result = metadata._darwin_process(os.getpid(), time.monotonic() + 5)
    assert metadata.valid_proc_start(result[0])
    assert result[1:] == ("darwin", checksum, Path.cwd())
