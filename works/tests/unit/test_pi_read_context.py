"""Pi origins remain captured; caller profile and file-tail guesses do not repair them."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.pi import read_context
from git_harness.history import HistoryConflict
from git_harness.session import NativeSession

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def captured(workspace):
    native = NativeSession("pi", SID, workspace.work)
    folder = workspace.root / "original-profile/sessions/known"
    folder.mkdir(parents=True)
    context = read_context.encode(
        native,
        agent_dir=folder.parent.parent,
        session_file=folder / "native.jsonl",
        session_dir=folder,
    )
    return replace(native, history_context=context)


def test_captured_file_is_available_before_native_persistence(captured, monkeypatch):
    monkeypatch.setenv("PI_CODING_AGENT_DIR", "/unused-caller-profile")
    value = read_context.decode(captured)
    assert value["session_file"].name == "native.jsonl" and not value["session_file"].exists()
    assert str(value["agent_directory"]) != "/unused-caller-profile"


@pytest.mark.parametrize(
    "field,value",
    [
        ("client_version", "other"),
        ("version", True),
        ("session_id", "other"),
        ("harness", "other"),
        ("launch_directory", "/other"),
        ("session_file", "/unrelated/file"),
        ("agent_directory", "relative"),
    ],
)
def test_disagreeing_origin_is_not_repaired(captured, field, value):
    record = json.loads(captured.history_context)
    record[field] = value
    with pytest.raises(HistoryConflict):
        read_context.decode(replace(captured, history_context=json.dumps(record)))


def test_missing_or_different_supplied_file_is_unknown(captured):
    for native in [
        replace(captured, history_context=None),
        replace(captured, history_path=captured.launch_directory / "other.jsonl"),
    ]:
        with pytest.raises(HistoryConflict):
            read_context.decode(native)


def test_native_profile_selection_never_replaces_invalid_override(workspace):
    assert read_context.agent_directory(workspace.environment).is_absolute()
    for value in ("relative", None):
        environment = {**workspace.environment, "PI_CODING_AGENT_DIR": value}
        with pytest.raises(HistoryConflict):
            read_context.agent_directory(environment)
    empty = {**workspace.environment, "PI_CODING_AGENT_DIR": ""}
    assert (
        read_context.agent_directory(empty)
        == (Path(workspace.environment["HOME"]) / ".pi/agent").resolve()
    )
    relative = {**workspace.environment, "PI_CODING_AGENT_DIR": "profile"}
    assert read_context.agent_directory(relative, workspace.work) == workspace.work / "profile"
