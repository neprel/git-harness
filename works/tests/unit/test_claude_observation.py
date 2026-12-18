"""Readonly presentation composition with mocked native/process/tmux facts."""

import json
import os
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness import runtime as activation
from git_harness.harnesses.base import ProbeRequest
from git_harness.harnesses.claude import observation
from git_harness.harnesses.claude.metadata import MetadataUnknown, Observation
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

pytestmark = pytest.mark.unit
RECORDS = json.loads(
    (Path(__file__).parents[1] / "fixtures/claude/composer/observations.json").read_text()
)["records"]


@pytest.fixture
def view(workspace, monkeypatch, fake_clock):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    owner = RuntimeOwner("fixture", ProcessIdentity(501, 100), "process-only-not-activation")
    native = NativeSession(
        "claude", "10000000-0000-4000-8000-000000000000", workspace.work, owner=owner
    )
    environment = {**workspace.environment, "SYNTHETIC_SECRET": "not selected"}
    root = SimpleNamespace(
        pid=501,
        create_time=lambda: 100,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cwd=lambda: str(workspace.work),
        environ=lambda: environment,
    )
    monkeypatch.setattr(observation, "_process", lambda pid: root)
    monkeypatch.setattr(observation, "process_alive", lambda identity: True)
    row = RECORDS[0]
    metadata = Observation(
        501, "123", "linux::fixture", "pinned-fixture", workspace.work, native.session_id, "idle"
    )
    reads = []

    def observe(home, pid, sid, cwd, timeout):
        reads.append((home, pid, sid, cwd, timeout))
        assert home == Path(environment["CLAUDE_CONFIG_DIR"]).resolve()
        assert (pid, sid, cwd) == (501, native.session_id, workspace.work)
        return metadata

    monkeypatch.setattr(observation, "observe", observe)

    class Transport:
        def __init__(self):
            self.calls = []
            self.frames = [row["text"], row["text"]]
            self.geometries = ["120\t40\t2\t37\t1\n"] * 2
            self.endpoints = [("%0", "/private/tmux")] * 2

        def _pane(self, native, timeout):
            assert 0 < timeout <= 5
            return self.endpoints.pop(0)

        def _run(self, socket, arguments, timeout):
            assert 0 < timeout <= 5 and socket == "/private/tmux"
            self.calls.append(arguments)
            if arguments[0] == "display-message":
                return self.geometries.pop(0)
            assert arguments[0] == "capture-pane"
            return self.frames.pop(0)

    return SimpleNamespace(
        request=ProbeRequest(native, 5),
        transport=Transport(),
        metadata=metadata,
        reads=reads,
        root=root,
        environment=environment,
    )


def test_owned_visible_observation_has_no_activation_or_submission_authority(view):
    result = observation.capture_visible(view.request, view.transport)
    assert result is not None and result.owner == view.request.session.owner
    assert result.visible.text == "" and result.native == view.metadata
    assert len(view.reads) == 2
    assert [call[0] for call in view.transport.calls] == [
        "display-message",
        "capture-pane",
        "capture-pane",
        "display-message",
    ]


@pytest.mark.parametrize("change", ["screen", "geometry", "pane", "profile", "birth", "native"])
def test_changed_observation_is_unknown_without_input(view, monkeypatch, change):
    if change == "screen":
        view.transport.frames[1] += "changed"
    elif change == "geometry":
        view.transport.geometries[1] = "120\t40\t3\t37\t1\n"
    elif change == "pane":
        view.transport.endpoints[1] = None
    elif change == "profile":
        values = iter([dict(view.environment), {**view.environment, "HOME": "/other"}])
        view.root.environ = lambda: next(values)
    elif change == "birth":
        values = iter([100, 101])
        view.root.create_time = lambda: next(values)
    else:
        values = iter([view.metadata, replace(view.metadata, status="busy")])
        monkeypatch.setattr(observation, "observe", lambda *args: next(values))
    assert observation.capture_visible(view.request, view.transport) is None
    assert all(call[0] in {"display-message", "capture-pane"} for call in view.transport.calls)


@pytest.mark.parametrize("reason", ["busy", "missing", "uid", "owner", "harness", "cursor"])
def test_unverified_native_or_composer_is_unknown(view, monkeypatch, reason):
    request = view.request
    if reason == "busy":
        monkeypatch.setattr(
            observation, "observe", lambda *args: replace(view.metadata, status="busy")
        )
    elif reason == "missing":

        def missing(*args):
            raise MetadataUnknown("missing synthetic native metadata")

        monkeypatch.setattr(observation, "observe", missing)
    elif reason == "uid":
        view.root.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
    elif reason == "owner":
        request = replace(request, session=replace(request.session, owner=None))
    elif reason == "harness":
        request = replace(request, session=replace(request.session, harness="other"))
    else:
        view.transport.geometries[0] = "120\t40\t2\t37\tunknown\n"
    assert observation.capture_visible(request, view.transport) is None
    assert all(call[0] in {"display-message", "capture-pane"} for call in view.transport.calls)


@pytest.mark.parametrize("flags", [("0", "0"), ("0", "1"), ("1", "0")])
def test_cursor_drawing_does_not_change_exact_input_position(view, flags):
    # Retained actual Core probe:120x40, position2/37, cursor_flag0.
    view.transport.geometries = [f"120\t40\t2\t37\t{flag}\n" for flag in flags]
    result = observation.capture_visible(view.request, view.transport)
    assert result is not None and result.visible.text == ""
    assert len(view.reads) == 2
    assert len(view.transport.calls) == 4


@pytest.mark.parametrize(
    "raw",
    [
        "120\t40\t2\t37\t2\n",
        "120\t40\t2\t37\t\n",
        "120\t40\t2\t37\n",
        "120\t40\t2\t37\t0\textra\n",
        "0\t40\t0\t37\t0\n",
        "120\t0\t2\t0\t0\n",
        "120\t40\t120\t37\t0\n",
        "120\t40\t2\t40\t0\n",
        "120\t40\t-1\t37\t0\n",
        "120\t40\t2\t-1\t0\n",
        "120\t40\t+2\t37\t0\n",
        "120\t40\t 2\t37\t0\n",
        "120\t40\t２\t37\t0\n",
    ],
)
def test_malformed_or_out_of_bounds_geometry_is_unknown(view, raw):
    view.transport.geometries[0] = raw
    assert observation.capture_visible(view.request, view.transport) is None
    assert not any(call[0] == "capture-pane" for call in view.transport.calls)


@pytest.mark.parametrize("change", ["screen", "coordinates", "layout", "busy"])
def test_hidden_cursor_still_requires_exact_stable_idle_composer(view, monkeypatch, change):
    view.transport.geometries = ["120\t40\t2\t37\t0\n"] * 2
    if change == "screen":
        view.transport.frames[1] += "changed"
    elif change == "coordinates":
        view.transport.geometries[1] = "120\t40\t3\t37\t0\n"
    elif change == "layout":
        view.transport.frames = ["arbitrary shell\n"] * 2
    else:
        monkeypatch.setattr(
            observation, "observe", lambda *args: replace(view.metadata, status="busy")
        )
    assert observation.capture_visible(view.request, view.transport) is None
