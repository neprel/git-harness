"""Captured history paths remain selected independently of caller environment."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.claude import read_context
from git_harness.history import HistoryConflict
from git_harness.session import NativeSession

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


def original(tmp_path):
    native = NativeSession("claude", SID, tmp_path.resolve())
    home = (tmp_path / "original-home").resolve()
    return replace(native, history_context=read_context.encode(native, home)), home


def test_captured_home_does_not_follow_caller_home(tmp_path, monkeypatch):
    native, home = original(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path / "different"))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "different-native"))
    assert read_context.home(native) == home


@pytest.mark.parametrize(
    "change",
    [
        {"version": True},
        {"version": 2},
        {"harness": "other"},
        {"client_version": {}},
        {"session_id": "20000000-0000-4000-8000-000000000000"},
        {"launch_directory": "/other"},
        {"home": "relative"},
        {"home": "bad\0path"},
        {"unexpected": "field"},
    ],
)
def test_mixed_or_unverified_origin_never_falls_back(tmp_path, change):
    native, _ = original(tmp_path)
    value = json.loads(native.history_context)
    value.update(change)
    with pytest.raises(HistoryConflict):
        read_context.home(replace(native, history_context=json.dumps(value)))


@pytest.mark.parametrize("value", [None, "", "[]", "{}", '{"home":1,"home":2}'])
def test_missing_or_malformed_origin_stays_unknown(tmp_path, value):
    native, _ = original(tmp_path)
    with pytest.raises(HistoryConflict):
        read_context.home(replace(native, history_context=value))


def test_known_origin_rejects_changed_sid_or_cwd(tmp_path):
    native, _ = original(tmp_path)
    for other in [
        replace(native, launch_directory=Path("/other")),
        replace(native, harness="other"),
    ]:
        with pytest.raises(HistoryConflict):
            read_context.home(other)
    with pytest.raises(HistoryConflict):
        read_context.encode(replace(native, harness="other"), tmp_path)


def test_symlink_cannot_retarget_captured_home(tmp_path):
    native, home = original(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    home.symlink_to(other, target_is_directory=True)
    with pytest.raises(HistoryConflict):
        read_context.home(native)


def test_relative_cwd_is_not_completed_from_caller(tmp_path):
    native, home = original(tmp_path)
    relative = replace(native, launch_directory=Path("relative"))
    with pytest.raises(HistoryConflict):
        read_context.encode(relative, home)
    with pytest.raises(HistoryConflict):
        read_context.home(relative)


@pytest.mark.parametrize("release", ["2.1.209", "99.0.0", None])
def test_capture_records_actual_or_unknown_release_without_origin_veto(tmp_path, release):
    native, selected = original(tmp_path)
    context = read_context.encode(native, selected, client_version=release)
    assert json.loads(context)["client_version"] == release
    assert read_context.home(replace(native, history_context=context)) == selected
