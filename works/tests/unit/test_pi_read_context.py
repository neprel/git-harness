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
        ("client_version", {}),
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


def test_unbound_former_read_uses_complete_unchanged_captured_origin(captured, workspace):
    fallback = replace(captured, launch_directory=workspace.root)
    with pytest.raises(HistoryConflict):
        read_context.decode(fallback)
    restored = read_context.read_locator(fallback)
    assert restored == captured
    assert fallback.launch_directory == workspace.root
    assert restored.history_context == fallback.history_context


@pytest.mark.parametrize(
    "binding", ["owner", "endpoints", "enrollment", "invocation", "history_path"]
)
def test_bound_history_locator_is_never_reconstructed(captured, workspace, binding):
    value = {"socket": "/bound"} if binding == "endpoints" else object()
    fallback = replace(captured, launch_directory=workspace.root, **{binding: value})
    assert read_context.read_locator(fallback) is fallback
    with pytest.raises(HistoryConflict):
        read_context.decode(fallback)


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", True),
        ("session_id", "20000000-0000-4000-8000-000000000000"),
        ("harness", "other"),
        ("client_version", {}),
        ("launch_directory", "relative"),
        ("agent_directory", "relative"),
        ("session_directory", "/other"),
        ("backend", {"process": {"pid": True, "created_at": 1}, "boot": "invalid"}),
        ("import", {"byte_offset": 1}),
        ("unexpected", "extra"),
    ],
)
def test_former_read_never_repairs_invalid_captured_fields(captured, workspace, field, value):
    context = json.loads(captured.history_context)
    context[field] = value
    with pytest.raises(HistoryConflict):
        read_context.read_locator(
            replace(captured, launch_directory=workspace.root, history_context=json.dumps(context))
        )


@pytest.mark.parametrize("context", ["broken", "[]", "null", "{}", 1])
def test_former_read_malformed_context_stays_unknown(captured, context):
    with pytest.raises(HistoryConflict):
        read_context.read_locator(replace(captured, history_context=context))


def test_former_read_missing_context_keeps_existing_missing_origin_error(captured):
    native = replace(captured, history_context=None)
    assert read_context.read_locator(native) is native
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


@pytest.mark.parametrize("version", ["99.0.0", None])
def test_release_is_observation_and_captured_receipt_is_preserved(captured, version):
    value = json.loads(captured.history_context)
    value["client_version"] = version
    selected = replace(captured, history_context=json.dumps(value))
    assert read_context.decode(selected)["client_version"] == version
    assert read_context.read_locator(selected).history_context == selected.history_context
