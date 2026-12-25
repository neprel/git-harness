"""Closed existing-catch diagnostics and disposable exec capture; no Native."""

import json
import os
from unittest.mock import Mock

import pytest

from tests.native.claude import failure_projection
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
