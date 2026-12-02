"""Foreground child/receipt simulations only; no Native executable or inference."""

import hashlib
import subprocess
from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.antigravity import foreground
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target

SID = "11111111-1111-4111-8111-111111111111"
OTHER = "22222222-2222-4222-8222-222222222222"


@pytest.fixture
def owned(tmp_path, monkeypatch):
    client = tmp_path / "agy"
    client.write_bytes(b"inert fake client, never executed")
    monkeypatch.setattr(foreground.native, "SUPPORTED", True)
    monkeypatch.setattr(foreground.native, "PIN", hashlib.sha256(client.read_bytes()).hexdigest())
    target = Target(tmp_path / "selected.json", tmp_path)
    identity = ProcessIdentity(42, 100.0)
    owner = RuntimeOwner("original", identity, "fixture-runtime")
    session = NativeSession("antigravity", SID, tmp_path, owner=owner)
    receipt = foreground.Receipt(target, session)
    environment = {"HOME": str(tmp_path), foreground.runtime.REGISTRATION: str(target.path)}
    calls = []

    class Child:
        pid = 42
        returncode = None
        steps = 2
        native_code = 0
        interrupts = 0

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            if self.interrupts:
                self.interrupts -= 1
                raise KeyboardInterrupt
            self.steps -= 1
            if self.steps <= 0:
                self.returncode = self.native_code
                return self.returncode
            raise subprocess.TimeoutExpired("fake child", timeout)

    child = Child()

    def spawn(argv, **kwargs):
        calls.append(("spawn", argv, kwargs))
        assert kwargs["env"] == environment and kwargs["env"] is not environment
        assert "stdin" not in kwargs and "stdout" not in kwargs and "stderr" not in kwargs
        return child

    monkeypatch.setattr(foreground.subprocess, "Popen", spawn)
    monkeypatch.setattr(
        foreground, "_process", lambda pid: SimpleNamespace(create_time=lambda: 100.0)
    )
    monkeypatch.setattr(
        foreground, "capture", lambda *args: calls.append(("capture", args)) or receipt
    )
    monkeypatch.setattr(foreground, "HistoryStore", lambda target, env: (target, env))

    def sync(store, adapters, env, request):
        assert child.returncode is not None
        calls.append(("sync", request, dict(env)))

    def stop(target, timeout, **kwargs):
        assert child.returncode is not None
        calls.append(("stop", kwargs))

    monkeypatch.setattr(foreground, "synchronize", sync)
    monkeypatch.setattr(foreground, "stop_workers", stop)
    return SimpleNamespace(**locals())


def execute(owned, sid=SID):
    return foreground.supervise(owned.target, owned.environment, owned.client, sid, None, {})


@pytest.mark.parametrize("sid", [SID, None])
def test_one_child_finalizes_only_captured_original_receipt_after_actual_exit(owned, sid):
    assert execute(owned, sid) == 0
    assert [call[0] for call in owned.calls] == ["spawn", "capture", "sync", "stop"]
    arguments = owned.calls[0][1]
    assert (
        arguments == [str(owned.client), "--conversation", SID]
        if sid
        else arguments == [str(owned.client)]
    )
    request = owned.calls[-2][1]
    assert request.expected_owner == owned.owner
    assert (
        request.expected_source.harness == "antigravity"
        and request.expected_source.session_id == SID
    )
    assert not request.enable
    stop = owned.calls[-1][1]
    assert stop["expected_owner"] == owned.owner and stop["agent_id"] == "original"


def test_failed_final_sync_still_stops_original_owner(owned, monkeypatch):
    def fail(*args):
        owned.calls.append(("sync_failed",))
        raise GitHarnessError("fixture_sync", "fixture failure")

    monkeypatch.setattr(foreground, "synchronize", fail)
    assert execute(owned) == 1
    assert [call[0] for call in owned.calls][-2:] == ["sync_failed", "stop"]
    assert owned.calls[-1][1]["expected_owner"] == owned.owner


def test_native_nonzero_exit_survives_cleanup_failure(owned, monkeypatch):
    owned.child.native_code = 7
    monkeypatch.setattr(foreground, "finalize", lambda *args: False)
    assert execute(owned) == 7


def test_no_verified_identity_never_adopts_a_cleanup_owner(owned, monkeypatch):
    monkeypatch.setattr(foreground, "capture", lambda *args: None)
    assert execute(owned) == 1
    assert [call[0] for call in owned.calls] == ["spawn"]


def test_natural_id_after_initial_budget_is_still_captured_without_an_input_prompt(
    owned, monkeypatch
):
    monkeypatch.setattr(foreground, "time", SimpleNamespace(monotonic=iter([0, 100000]).__next__))
    captures = iter([None, owned.receipt])
    monkeypatch.setattr(foreground, "capture", lambda *args: next(captures))
    assert execute(owned, None) == 0
    assert owned.calls[0][1] == [str(owned.client)]
    assert owned.calls[-1][1]["expected_owner"] == owned.owner


def test_ctrl_c_does_not_finalize_live_child_or_change_receipt(owned):
    owned.child.interrupts = 1
    assert execute(owned) == 0
    assert [call[0] for call in owned.calls].count("capture") == 1


def test_actual_child_settings_and_environment_are_fixed(owned, monkeypatch):
    settings = owned.target.launch_directory / "local.json"
    original_capture = foreground.capture

    def capture(*args):
        owned.environment["HOME"] = "/unrelated/later/caller"
        return original_capture(*args)

    monkeypatch.setattr(foreground, "capture", capture)
    assert (
        foreground.supervise(owned.target, owned.environment, owned.client, SID, settings, {}) == 0
    )
    assert owned.calls[0][1][-2:] == ["--settings", str(settings)]
    assert owned.calls[-2][2]["HOME"] == str(owned.target.launch_directory)


def test_capture_requires_exact_child_source_current_view_and_unchanged_descriptor(
    tmp_path, monkeypatch
):
    target = Target(tmp_path / "chosen.json", tmp_path)
    identity = ProcessIdentity(42, 100.0)
    owner = RuntimeOwner("original", identity, "scope")
    session = NativeSession("antigravity", SID, tmp_path, owner=owner)
    descriptor = {"harness": "antigravity"}
    monkeypatch.setattr(foreground, "read_registration", lambda target: dict(descriptor))
    monkeypatch.setattr(foreground, "registered_owner", lambda target, data: (owner, True))
    monkeypatch.setattr(foreground, "native_session", lambda *args: session)
    monkeypatch.setattr(foreground.runtime, "context", lambda native: {"target": str(target.path)})
    monkeypatch.setattr(
        foreground.runtime, "current", lambda *args: ProbeResult(True, Activity.IDLE, "fixture")
    )
    assert foreground.capture(target, identity, SID, 1).session == session
    assert foreground.capture(target, identity, OTHER, 1) is None
    assert foreground.capture(target, ProcessIdentity(43, 100), SID, 1) is None
    monkeypatch.setattr(
        foreground.runtime, "current", lambda *args: ProbeResult(None, Activity.UNKNOWN, "fixture")
    )
    assert foreground.capture(target, identity, SID, 1) is None
    monkeypatch.setattr(
        foreground.runtime,
        "current",
        lambda *args: (
            descriptor.update(agent_id="newer") or ProbeResult(True, Activity.IDLE, "fixture")
        ),
    )
    assert foreground.capture(target, identity, SID, 1) is None
    assert (
        foreground.capture(replace(target, launch_directory=tmp_path / "other"), identity, SID, 1)
        is None
    )


def test_final_stop_failure_is_reported_after_sync(owned, monkeypatch):
    def stop(*args, **kwargs):
        raise GitHarnessError("fixture_stop", "fixture failure")

    monkeypatch.setattr(foreground, "stop_workers", stop)
    assert execute(owned) == 1
    assert owned.calls[-1][0] == "sync"


def test_unknown_build_or_changed_target_refuses_before_spawning(owned):
    from git_harness.history import HistoryConflict

    owned.client.write_bytes(b"changed executable")
    with pytest.raises(HistoryConflict, match="executable"):
        execute(owned)
    assert not owned.calls
    owned.client.write_bytes(b"inert fake client, never executed")
    owned.environment[foreground.runtime.REGISTRATION] = "/unrelated/target.json"
    with pytest.raises(HistoryConflict, match="target"):
        execute(owned)
    assert not owned.calls


def test_resume_restores_one_saved_origin_and_rejects_missing_or_conflicting_context(
    tmp_path, monkeypatch
):
    from git_harness.harnesses.antigravity import read_context
    from git_harness.harnesses.base import LaunchRequest
    from git_harness.history import HistoryConflict

    work, home, caller = tmp_path / "original", tmp_path / "home", tmp_path / "caller"
    for path in [work, home, caller]:
        path.mkdir(exist_ok=True)
    native = NativeSession("antigravity", SID, work)
    native = replace(native, history_context=read_context.encode(native, home))
    candidates = [native]
    monkeypatch.setattr(foreground, "retained_native_sessions", lambda *args: candidates)
    snapshot = SimpleNamespace(sessions={})
    monkeypatch.setattr(
        foreground, "HistoryStore", lambda *args: SimpleNamespace(snapshot=lambda: snapshot)
    )
    request = LaunchRequest(
        caller, tmp_path / "selected.json", {"HOME": str(caller), "UNCHANGED": "value"}, SID
    )
    cwd, environment = foreground.route(request)
    assert cwd == work and environment == {"HOME": str(home), "UNCHANGED": "value"}
    assert request.environment["HOME"] == str(caller)
    # Canonical history metadata can preserve origin after registration is absent.
    candidates.clear()
    snapshot.sessions[foreground.SourceIdentity("antigravity", SID).key] = SimpleNamespace(
        history_context=native.history_context
    )
    assert foreground.route(request) == (cwd, environment)
    candidates.append(replace(native, history_context=read_context.encode(native, caller)))
    with pytest.raises(HistoryConflict, match="disagrees"):
        foreground.route(request)
    candidates.clear()
    snapshot.sessions.clear()
    with pytest.raises(HistoryConflict, match="missing"):
        foreground.route(request)
    assert foreground.route(replace(request, session_id=None)) == (
        caller,
        dict(request.environment),
    )
