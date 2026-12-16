"""Closed existing-catch diagnostics and disposable exec capture; no Native."""

import json
import os
import selectors
import subprocess
import sys
import threading
from pathlib import Path
from unittest.mock import Mock

import psutil
import pytest

from git_harness.errors import ExitCode, GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.claude import channel_binding, channel_server, channel_wire
from git_harness.harnesses.claude.configuration import channel_edit
from git_harness.invocation import installed_invocation
from tests.native.claude import channel_capsule, failure_projection
from tests.support.native_isolation import record_failure
from tests.unit.test_claude_failure_stdout import emit, fact

PREFIX = b"git-harness: Claude channel failure "
VALUE = dict(
    phase=4,
    type=3,
    site=8,
    last_callback=2,
    last_type=2,
    last_file=None,
    last_line=None,
    code=None,
    file=None,
    line=None,
)


def tag(value=VALUE):
    return PREFIX + json.dumps(value).encode() + b"\n"


def empty():
    return {"channel_failure_" + key: None for key in VALUE}


@pytest.mark.parametrize(
    "error,code",
    [
        (channel_binding.metadata.MetadataUnknown("PRIVATE"), 1),
        (channel_binding.supervisor.OwnedUnknown("PRIVATE"), 2),
        (GitHarnessError("PRIVATE", "PRIVATE", ExitCode.UNCERTAIN), 3),
        (psutil.NoSuchProcess(424242, "PRIVATE"), 4),
        (OSError("PRIVATE"), 5),
        (ValueError("PRIVATE"), 6),
        (RuntimeError("PRIVATE"), 7),
        (Exception("PRIVATE"), 8),
    ],
)
def test_runtime_tag_is_closed_and_never_formats_error_or_queries(monkeypatch, capsys, error, code):
    deny = Mock(side_effect=AssertionError("new query"))
    monkeypatch.setattr(channel_binding, "capture", deny)
    monkeypatch.setattr(channel_binding.metadata, "observe", deny)
    monkeypatch.setattr(channel_server.psutil, "Process", deny)
    channel_server._failure(error, 4, 7, 2, channel_binding.supervisor.OwnedUnknown("PRIVATE_LAST"))
    observed = capsys.readouterr()
    assert observed.out == "" and "PRIVATE" not in observed.err and "424242" not in observed.err
    assert len(observed.err.encode()) <= 2048
    assert json.loads(observed.err.removeprefix(PREFIX.decode())) == dict(
        phase=4,
        type=code,
        site=7,
        last_callback=2,
        last_type=2,
        last_file=None,
        last_line=None,
        code=None,
        file=None,
        line=None,
        frames=[],
    )
    deny.assert_not_called()


@pytest.mark.parametrize("diagnostic_fails", [False, True])
def test_actual_capture_catch_keeps_original_failure_warning_stop_and_stdout(
    monkeypatch, capsys, diagnostic_fails
):
    wire = channel_wire.Wire(lambda *args: pytest.fail("no MCP output from serve"))
    wire.ready.set()
    stopped = threading.Event()

    class Ingress:
        def __init__(self, protocol):
            assert protocol is wire

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    original = channel_binding.supervisor.OwnedUnknown("PRIVATE_CAPTURE")
    monkeypatch.setattr(channel_server, "Ingress", Ingress)
    monkeypatch.setattr(channel_binding, "capture", Mock(side_effect=original))
    if diagnostic_fails:
        monkeypatch.setattr(channel_server, "_failure", Mock(side_effect=OSError("PRIVATE_DIAG")))
    channel_server.serve(wire, stopped)
    observed = capsys.readouterr()
    assert wire.failed and stopped.is_set() and observed.out == "" and "PRIVATE" not in observed.err
    lines = observed.err.splitlines()
    assert lines[0] == "git-harness: Claude channel parent/publication is unverified"
    if diagnostic_fails:
        assert len(lines) == 1
    else:
        fields = json.loads(lines[1].removeprefix(PREFIX.decode()))
        expected = dict(phase=3, type=2, site=5, last_callback=None, last_type=None)
        assert {key: fields[key] for key in expected} == expected
        assert fields["code"] is None and fields["file"] == 10 and fields["line"] > 0


def test_exact_single_private_snapshot_and_existing_public_projection(monkeypatch, tmp_path):
    path = tmp_path / "mcp-helper.stderr"
    path.write_bytes(b"PRIVATE unrelated output\n" + tag())
    calls = []
    with monkeypatch.context() as patch:
        for name in ("open", "fstat", "pread", "close"):
            original = getattr(failure_projection.os, name)

            def wrapped(*args, name=name, original=original):
                calls.append((name, args))
                return original(*args)

            patch.setattr(failure_projection.os, name, wrapped)
        patch.setattr(
            failure_projection.metadata, "observe", Mock(side_effect=AssertionError("query"))
        )
        value = failure_projection.channel_failure_facts(path)
    assert [name for name, _ in calls] == ["open", "fstat", "pread", "close"]
    assert calls[0][1][0] == path
    assert value == {
        **{"channel_failure_" + key: number for key, number in VALUE.items()},
        "channel_capture_status": "tag-found",
        "channel_helper_lines": [tag().decode().rstrip("\n")],
    }

    report = {"result": "failed", "controller": {"failure_observation": value}}
    public = record_failure(tmp_path / "case", "claude-channels", report)
    row = fact()
    row["case"] = "claude-channels"
    row["observation"].update(public["observation"])
    projected = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert all(projected[key] == number for key, number in value.items())
    assert "PRIVATE" not in json.dumps(public) and str(tmp_path) not in json.dumps(projected)


@pytest.mark.parametrize("frames", [None, [[10, 191], [1, 120]]])
def test_valid_legacy_tag_keeps_new_optional_previous_site_unknown(tmp_path, frames):
    legacy = {key: value for key, value in VALUE.items() if key not in {"last_file", "last_line"}}
    if frames is not None:
        legacy["frames"] = frames
    path = tmp_path / "mcp-helper.stderr"
    path.write_bytes(tag(legacy))
    facts = failure_projection.channel_failure_facts(path)
    assert facts["channel_capture_status"] == "tag-found"
    assert facts["channel_failure_phase"] == 4 and facts["channel_failure_site"] == 8
    assert facts["channel_failure_last_file"] is None
    assert facts["channel_failure_last_line"] is None
    assert json.loads(facts["channel_helper_lines"][0].removeprefix(PREFIX.decode())) == legacy


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"PRIVATE\n",
        PREFIX + b"{PRIVATE}\n",
        tag()[:-1],
        tag() + tag(),
        tag() + tag({**VALUE, "type": 1}),
        PREFIX + b"[]\n",
        PREFIX + b'{"phase":1,"phase":2}\n',
        tag({**VALUE, "PRIVATE": "PRIVATE"}),
        tag({**VALUE, "phase": True}),
        tag({**VALUE, "site": 11}),
        tag({**VALUE, "last_type": 0}),
        PREFIX + b" " * 256 + b"\n",
    ],
)
def test_malformed_truncated_conflicting_or_out_of_schema_tag_is_unknown(tmp_path, raw):
    path = tmp_path / "capture"
    path.write_bytes(raw)
    value = failure_projection.channel_failure_facts(path)
    assert {key: value[key] for key in empty()} == empty()
    assert value["channel_capture_status"] == (
        "empty" if not raw else "duplicate" if raw.count(PREFIX) > 1 else "invalid"
    )
    assert "PRIVATE" not in json.dumps(value)


@pytest.mark.parametrize(
    "key,value",
    [
        ("channel_failure_phase", 7),
        ("channel_failure_type", True),
        ("channel_failure_site", 11),
        ("channel_failure_last_callback", 3),
        ("channel_failure_last_type", 0),
    ],
)
def test_stdout_rejects_invalid_closed_channel_values(monkeypatch, key, value):
    row = fact()
    row["observation"][key] = value
    row["observation"]["channel_raw_error"] = "PRIVATE"
    projected = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert key not in projected and "PRIVATE" not in json.dumps(projected)


@pytest.mark.parametrize(
    "kind", ["missing", "directory", "fifo", "symlink", "oversize", "short_read"]
)
def test_known_file_read_is_nonblocking_bounded_and_failure_stays_unknown(
    monkeypatch, tmp_path, kind
):
    path = tmp_path / "capture"
    if kind == "directory":
        path.mkdir()
    elif kind == "fifo":
        os.mkfifo(path)
    elif kind == "symlink":
        other = tmp_path / "other"
        other.write_bytes(tag())
        path.symlink_to(other)
    elif kind == "oversize":
        path.write_bytes(b"x" * (1024 * 1024 + 1))
    elif kind == "short_read":
        path.write_bytes(tag())
        monkeypatch.setattr(failure_projection.os, "pread", lambda *args: b"")
    value = failure_projection.channel_failure_facts(path)
    assert {key: value[key] for key in empty()} == empty()
    assert value["channel_capture_status"] == (
        "missing" if kind == "missing" else "unavailable" if kind == "symlink" else "invalid"
    )


@pytest.fixture
def configured(tmp_path):
    work = (tmp_path / "mcp-work").resolve()
    work.mkdir()
    output = tmp_path / "output"
    output.mkdir()
    env = {
        "HOME": str(tmp_path),
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
        "TASK028_MARKER": "private-counter",
    }
    request = ConfigureRequest(work, work, env, installed_invocation(module="git_harness"))
    HARNESSES["claude"].configure(request)
    path = work / ".mcp.json"
    data = json.loads(path.read_text())
    data["mcpServers"]["unrelated"] = {"command": "PRIVATE_USER", "args": ["$(PRIVATE)"]}
    path.write_text(json.dumps(data, indent=2) + "\n")
    return request, output, data


def test_redirect_preserves_original_guard_unrelated_config_and_managed_grammar(configured):
    request, output, original = configured
    entry = original["mcpServers"]["git-harness"]
    channel_capsule._redirect_mcp(request, output)
    data = json.loads((request.config_directory / ".mcp.json").read_text())
    wrapper = data["mcpServers"]["git-harness"]
    assert wrapper == dict(
        type="stdio",
        command="/bin/sh",
        args=[
            "-c",
            'exec "$@" 2>"$0"',
            str(output / "mcp-helper.stderr"),
            entry["command"],
            *entry["args"],
        ],
    )
    assert data["mcpServers"]["unrelated"] == original["mcpServers"]["unrelated"]
    assert (output / "mcp-helper.stderr").stat().st_mode & 0o777 == 0o600
    with pytest.raises(GitHarnessError, match="user-owned configuration"):
        channel_edit(request)


def test_redirect_refuses_changed_installation_or_preexisting_capture_without_overwrite(configured):
    request, output, data = configured
    capture = output / "mcp-helper.stderr"
    capture.write_text("PRIVATE_KEEP")
    before = (request.config_directory / ".mcp.json").read_bytes()
    with pytest.raises(FileExistsError):
        channel_capsule._redirect_mcp(request, output)
    assert capture.read_text() == "PRIVATE_KEEP"
    assert (request.config_directory / ".mcp.json").read_bytes() == before
    capture.unlink()
    alias = output / "different installed Python"
    alias.symlink_to(data["mcpServers"]["git-harness"]["command"])
    data["mcpServers"]["git-harness"]["command"] = str(alias)
    (request.config_directory / ".mcp.json").write_text(json.dumps(data))
    with pytest.raises(AssertionError, match="verify installed MCP"):
        channel_capsule._redirect_mcp(request, output)
    assert not capture.exists()


def test_actual_guarded_exec_same_identity_stdio_and_post_ready_closed_capture(configured):
    request, output, original = configured
    channel_capsule._redirect_mcp(request, output)
    entry = json.loads((request.config_directory / ".mcp.json").read_text())["mcpServers"][
        "git-harness"
    ]
    child = subprocess.Popen(
        [entry["command"], *entry["args"]],
        cwd=request.config_directory,
        env=request.environment,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    process = psutil.Process(child.pid)
    birth = process.create_time()
    try:
        child.stdin.write(
            channel_wire.frame(
                dict(
                    jsonrpc="2.0",
                    id=1,
                    method="initialize",
                    params=dict(
                        protocolVersion=channel_wire.VERSION,
                        capabilities={},
                        clientInfo=dict(name="ordinary-test", version="1"),
                    ),
                )
            )
        )
        child.stdin.flush()
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout, selectors.EVENT_READ)
            assert selector.select(3)
        response = child.stdout.readline()
        assert json.loads(response)["id"] == 1
        assert (
            process.pid == child.pid
            and process.create_time() == birth
            and process.ppid() == os.getpid()
        )
        expected = original["mcpServers"]["git-harness"]
        assert process.cmdline()[1:] == expected["args"]
        assert Path(process.exe()).samefile(psutil.Process().exe())
        assert Path(expected["command"]).samefile(sys.executable)
        assert Path(process.cwd()) == request.config_directory
        assert process.environ()["TASK028_MARKER"] == "private-counter"
        child.stdin.write(
            channel_wire.frame(dict(jsonrpc="2.0", method="notifications/initialized"))
        )
        child.stdin.flush()
        child.wait()
        child.stdin.close()
        assert child.returncode == 1 and child.stdout.read() == b"" and child.stderr.read() == b""
        raw = (output / "mcp-helper.stderr").read_bytes()
        assert raw.startswith(b"git-harness: Claude channel parent/publication is unverified\n")
        value = failure_projection.channel_failure_facts(output / "mcp-helper.stderr")
        assert value["channel_failure_phase"] == 3 and value["channel_failure_site"] == 5
        assert value["channel_failure_type"] in {2, 3}  # Unsupported host or invalid Native SID.
        assert value["channel_failure_last_callback"] is None
    finally:
        if child.poll() is None:
            child.kill()
        child.wait()
        for stream in (child.stdin, child.stdout, child.stderr):
            stream.close()
