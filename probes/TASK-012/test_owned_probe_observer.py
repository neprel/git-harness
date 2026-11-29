"""Only synthetic observer/geometry calls, no native process or runtime fact patch."""

import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import git_harness
from git_harness.harnesses.base import ProbeRequest
from git_harness.harnesses.claude import observation
from git_harness.session import NativeSession
from git_harness.tmux import TmuxTransport

spec = importlib.util.spec_from_file_location(
    "observer_source", Path(__file__).with_name("owned_probe_observer.py")
)
observer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observer)
ROOT = Path(git_harness.__file__).parent


def geometry(flag="0"):
    return observation._geometry(
        SimpleNamespace(_run=lambda *args: f"120\t40\t2\t37\t{flag}\n"),
        "%0",
        "/synthetic/socket",
        SimpleNamespace(remaining=lambda: 1),
    )


def test_internal_actual_geometry_flag_and_original_result_are_preserved():
    previous = sys.getprofile()
    record = {}
    sentinel = object()

    def call():
        assert geometry() == (120, 40, 2, 37)
        return sentinel

    assert observer.observe(call, record, ROOT) is sentinel
    assert sys.getprofile() is previous
    assert record["errors"] == []
    assert record["events"] == [
        {"stage": "geometry", "raw": "120\t40\t2\t37\t0\n", "returned": [120, 40, 2, 37]}
    ]


def test_exact_foreground_and_capture_returns_without_arbitrary_locals(tmp_path):
    record = {}
    native = NativeSession("claude", "synthetic", tmp_path)

    def call():
        UNREAD_AUTH_SENTINEL = "never export arbitrary locals"
        assert UNREAD_AUTH_SENTINEL
        assert TmuxTransport()._foreground(native, 123, "/dev/tty-test") is False
        return observation.capture_visible(ProbeRequest(native, 1))

    assert observer.observe(call, record, ROOT) is None
    assert [x["stage"] for x in record["events"]] == ["foreground", "capture"]
    assert "UNREAD_AUTH_SENTINEL" not in json.dumps(record)
    assert "never export arbitrary locals" not in json.dumps(record)


def test_observer_formatter_failure_never_replaces_original_result(monkeypatch):
    def failed(*args):
        raise RuntimeError("synthetic observer failure")

    monkeypatch.setattr(observer, "_event", failed)
    record = {}
    sentinel = object()
    previous = sys.getprofile()

    def call():
        geometry()
        return sentinel

    assert observer.observe(call, record, ROOT) is sentinel
    assert record["errors"] == ["RuntimeError"] and sys.getprofile() is previous


def test_original_exception_and_profile_state_are_preserved():
    record = {}
    error = ValueError("original")
    previous = sys.getprofile()

    def call():
        geometry()
        raise error

    with pytest.raises(ValueError) as captured:
        observer.observe(call, record, ROOT)
    assert captured.value is error and sys.getprofile() is previous


def test_unknown_module_path_still_preserves_original_result(tmp_path):
    record = {}
    sentinel = object()
    assert observer.observe(lambda: sentinel, record, tmp_path) is sentinel
    assert record["errors"] == ["exact_module_path_mismatch"] and record["events"] == []


def test_event_and_frame_bounds_do_not_modify_underlying_call():
    record = {}
    sentinel = object()

    def call():
        for _ in range(20):
            assert geometry("1") == (120, 40, 2, 37)
        return sentinel

    assert observer.observe(call, record, ROOT) is sentinel
    assert len(record["events"]) == 16 and record["errors"] == ["event_limit"]
    with pytest.raises(ValueError):
        observer._frame("x" * 20001)


def test_existing_profiler_is_left_untouched_and_original_result_preserved():
    previous = sys.getprofile()
    record = {}
    sentinel = object()

    def existing(frame, event, arg):
        return None

    sys.setprofile(existing)
    try:

        def call():
            assert sys.getprofile() is existing
            return sentinel

        assert observer.observe(call, record, ROOT) is sentinel
        assert sys.getprofile() is existing
        assert record["errors"] == ["existing_profile_untouched"]
    finally:
        sys.setprofile(previous)
