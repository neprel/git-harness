"""Native callback/Core/config/contract tests with no native executable calls."""

import json
import os
import shlex
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.antigravity import configuration, history, native, runtime, storage
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.base import (
    Activity,
    Capabilities,
    Capability,
    ConfigureRequest,
    DiscoverRequest,
    Harness,
    LaunchRequest,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
    Unsupported,
)
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    canonical_event_id,
)
from git_harness.invocation import installed_invocation
from git_harness.processes import ProcessIdentity

SID = "11111111-1111-4111-8111-111111111111"
OTHER = "22222222-2222-4222-8222-222222222222"


@pytest.fixture
def source(monkeypatch, tmp_path):
    work, home = tmp_path / "work", tmp_path / "home"
    work.mkdir(exist_ok=True)
    home.mkdir(exist_ok=True)
    executable = tmp_path / "antigravity"
    executable.write_bytes(b"synthetic native executable; never run")
    executable.chmod(0o700)
    callback_birth, alive = [10.0], [True]
    parent = SimpleNamespace(
        pid=os.getpid() + 100000,  # Keep the stand-in ancestor distinct from this test process.
        exe=lambda: str(executable),
        cmdline=lambda: [str(executable)],
        cwd=lambda: str(work),
        create_time=lambda: 5.0,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        environ=lambda: {
            "HOME": str(home),
            "GIT_HARNESS_DIR": ".sessions",
            "GIT_HARNESS_FILE": "chosen.json",
        },
    )
    callback = SimpleNamespace(pid=1000, create_time=lambda: callback_birth[0])

    def process(pid):
        return callback if pid == os.getpid() else parent

    monkeypatch.setattr(runtime, "_process", process)
    monkeypatch.setattr(native, "_process", process)
    monkeypatch.setattr(native, "SUPPORTED", True)
    monkeypatch.setattr(runtime, "process_alive", lambda p: alive[0])
    config = home / ".gemini/antigravity-cli/settings.json"
    config.parent.mkdir(parents=True)
    config.write_text(
        json.dumps(
            {
                "statusLine": {
                    "command": (
                        "exec /synthetic/python -I -B -m "
                        "git_harness.harnesses.antigravity.registration --delegate ''"
                    ),
                    "enabled": True,
                }
            }
        )
    )
    payload = {
        "version": "1.5.20",
        "cwd": str(work),
        "conversation_id": SID,
        "session_id": SID,
        "agent_state": "idle",
    }
    return SimpleNamespace(
        work=work,
        home=home,
        parent=parent,
        payload=payload,
        callback=callback_birth,
        alive=alive,
        config=config,
        executable=executable,
    )


def test_native_origin_honors_parent_target_and_generation_withdrawal(source):
    first = runtime.observe(source.payload).session
    origin = runtime.context(first)
    assert origin["target"] == str(source.work / ".sessions/chosen.json")
    assert origin["home"] == str(source.home)
    assert runtime.current(first, 1).status == Activity.IDLE
    source.callback[0] += 1
    runtime.observe({**source.payload, "conversation_id": "", "session_id": ""})
    with pytest.raises(HistoryConflict, match="changed"):
        runtime.current(first, 1)
    source.callback[0] += 1
    resumed = runtime.observe(source.payload).session
    assert resumed.owner.runtime_id != first.owner.runtime_id
    with pytest.raises(HistoryConflict):
        runtime.current(first, 1)
    assert runtime.current(resumed, 1).safe_queue


def test_delayed_callback_does_not_replace_newer_view_and_disabled_integration_is_unknown(source):
    session = runtime.observe(source.payload).session
    source.callback[0] -= 1
    assert (
        runtime.observe({**source.payload, "conversation_id": OTHER, "session_id": OTHER}) is None
    )
    assert runtime.current(session, 1).status == Activity.IDLE
    source.config.write_text(
        json.dumps(
            {
                "statusLine": {
                    "enabled": False,
                    "command": (
                        "exec /synthetic/python -I -B -m "
                        "git_harness.harnesses.antigravity.registration --delegate ''"
                    ),
                }
            }
        )
    )
    with pytest.raises(HistoryConflict, match="disabled"):
        runtime.current(session, 1)


def test_adapter_contract_and_unknown_owner_refuse_without_native_input(source, monkeypatch):
    from git_harness.delivery import DeliveryStatus

    adapter = Adapter()
    assert isinstance(adapter, Harness)
    session = runtime.observe(source.payload).session
    monkeypatch.setattr(native, "invoke", lambda *a, **k: pytest.fail("no unverified input"))
    source.callback[0] += 1
    runtime.observe({**source.payload, "conversation_id": OTHER, "session_id": OTHER})
    result = adapter.send(SendRequest(session, "message", 1, session.owner))
    assert result.status == DeliveryStatus.UNCERTAIN


def test_reader_uses_captured_history_not_later_home_and_returns_exact_events(source):
    session = runtime.observe(source.payload).session
    provenance = Provenance("codex", "source", 0)
    event = PortableEvent(
        canonical_event_id(provenance),
        provenance,
        EventKind.MESSAGE,
        MessageContent("known"),
        Role.USER,
    )
    raw, _ = history.serialize_candidate((event,), SID, OTHER, source.work, "2026-11-30T00:00:00Z")
    session.history_path.parent.mkdir(parents=True)
    session.history_path.write_bytes(raw)
    result = storage.read(ReadHistoryRequest(session, 1))
    assert [event.content.text for event in result.events] == ["known"]
    assert result.losses_cumulative is True
    continued = storage.read(ReadHistoryRequest(session, 1, result.cursor))
    assert continued.events == () and continued.losses == result.losses
    assert continued.losses_cumulative is True
    assert isinstance(storage.read(ReadHistoryRequest(session, 1, dry_run=True)), Unsupported)
    with pytest.raises(HistoryConflict, match="path differs"):
        storage.read(ReadHistoryRequest(replace(session, history_path=Path("/unrelated")), 1))


def test_metadata_fifo_is_refused_without_blocking(source):
    path = source.work / "fifo"
    os.mkfifo(path)
    with pytest.raises(HistoryConflict, match="regular file"):
        runtime._json(path)


def test_malformed_generation_is_a_history_conflict(source):
    session = runtime.observe(source.payload).session
    prefix = "antigravity-owned-v1:"
    value = json.loads(session.owner.runtime_id[len(prefix) :])
    value["generation"] = "invalid"
    with pytest.raises(HistoryConflict, match="generation"):
        runtime.context(
            replace(session, owner=replace(session.owner, runtime_id=prefix + json.dumps(value)))
        )


def test_after_possible_admission_changed_view_is_uncertain_without_retry(source, monkeypatch):
    from git_harness.delivery import DeliveryResult, DeliveryStatus
    from git_harness.harnesses.antigravity import delivery

    session = runtime.observe(source.payload).session
    calls = []

    def admitted(request):
        calls.append(request.message)
        source.callback[0] += 1
        runtime.observe({**source.payload, "conversation_id": OTHER, "session_id": OTHER})
        return DeliveryResult(DeliveryStatus.ACCEPTED, "exact echo", "native")

    monkeypatch.setattr(delivery, "send_configured", admitted)
    result = Adapter().send(SendRequest(session, "one attempt", 1, session.owner))
    assert result.status == DeliveryStatus.UNCERTAIN and calls == ["one attempt"]


def test_launch_refuses_missing_pin_or_mismatched_normal_native_configuration(source, monkeypatch):
    request = LaunchRequest(source.work, source.work / "chosen.json", {"HOME": str(source.home)})
    monkeypatch.setattr("shutil.which", lambda *a, **k: None)
    assert isinstance(Adapter().launch(request), Unsupported)
    monkeypatch.setattr("shutil.which", lambda *a, **k: str(source.executable))
    environment = {
        "HOME": str(source.home),
        "ANTIGRAVITY_SERVER_CSRF_TOKEN": "one",
        "ANTIGRAVITY_CSRF_TOKEN": "two",
    }
    assert isinstance(Adapter().launch(replace(request, environment=environment)), Unsupported)
    plan = Adapter().launch(request)
    assert plan.argv[-5:] == (
        str(request.registration_path),
        str(source.work),
        str(source.executable),
        "",
        "",
    )
    assert (
        plan.environment["ANTIGRAVITY_SERVER_CSRF_TOKEN"]
        == plan.environment["ANTIGRAVITY_CSRF_TOKEN"]
    )
    assert plan.environment[runtime.REGISTRATION] == str(request.registration_path)


def test_native_parent_loss_still_delegates_original_status_command(source, monkeypatch, capsys):
    import io

    import psutil

    from git_harness.harnesses.antigravity import registration

    def disappeared(*a):
        raise psutil.NoSuchProcess(42)

    raw = json.dumps(source.payload).encode()
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))
    monkeypatch.setattr(runtime, "_observe", disappeared)
    seen = []
    monkeypatch.setattr(
        registration, "delegate", lambda command, data: seen.append((command, data))
    )
    registration.main(["--delegate", "user command"])
    assert seen == [("user command", raw)]
    diagnostic = capsys.readouterr().err
    assert '"stage": "observe"' in diagnostic
    assert '"error": "NoSuchProcess"' in diagnostic
    assert '"budget_expired": false' in diagnostic


@pytest.mark.parametrize("stage", ["register", "capture", "after_status"])
def test_status_pipeline_failure_identifies_stage_without_exception_text(
    source, monkeypatch, capsys, stage
):
    import io

    import git_harness.session as sessions
    from git_harness.harnesses.antigravity import checkpoint, registration

    monkeypatch.setattr(sessions, "process_alive", lambda identity: True)
    raw = json.dumps(source.payload).encode()
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))
    seen = []
    monkeypatch.setattr(
        registration, "delegate", lambda command, data: seen.append((command, data))
    )

    def failed(*args, **kwargs):
        raise ValueError("PRIVATE transcript/auth/path must not appear")

    monkeypatch.setattr(registration if stage == "register" else checkpoint, stage, failed)
    registration.main(["--delegate", "original"])
    assert seen == [("original", raw)]
    captured = capsys.readouterr()
    assert captured.out == ""
    fact = json.loads(captured.err.split("is unverified: ", 1)[1])
    assert fact["stage"] == stage
    assert fact["error"] == "ValueError"
    assert fact["site"][0] == "failed"
    assert fact["budget_expired"] is False
    assert "PRIVATE" not in captured.err


def test_status_reports_actual_expired_budget_and_preserves_delegate(source, monkeypatch, capsys):
    import io

    from git_harness.harnesses.antigravity import registration
    from git_harness.runtime import Budget

    raw = json.dumps(source.payload).encode()
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))
    monkeypatch.setattr(registration, "Budget", lambda timeout: Budget(0))
    monkeypatch.setattr(runtime, "_observe", lambda *a: pytest.fail("expired callback"))
    seen = []
    monkeypatch.setattr(
        registration, "delegate", lambda command, data: seen.append((command, data))
    )
    registration.main(["--delegate", "original"])
    assert seen == [("original", raw)]
    fact = json.loads(capsys.readouterr().err.split("is unverified: ", 1)[1])
    assert fact["stage"] == "observe"
    assert fact["error"] == "GitHarnessError"
    assert fact["site"][0] == "remaining"
    assert fact["budget_expired"] is True
    assert fact["caller"][0] == "main" and fact["observe"] == {}


@pytest.mark.parametrize("failure", ["parent", "prepare", "pre_lock", "lock", "locked_body"])
def test_observe_failure_keeps_error_and_fixed_existing_phase_elapsed(source, monkeypatch, failure):
    from contextlib import contextmanager

    from git_harness.errors import GitHarnessError
    from git_harness.runtime import Budget

    clock = iter([10.0, 10.125, 10.375, 10.5])
    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=lambda: next(clock)))
    error = GitHarnessError("private_test", "PRIVATE_OBSERVE_VALUE")
    calls = []
    original_parent = runtime.parent

    def parent(payload):
        calls.append("parent")
        if failure == "parent":
            raise error
        return original_parent(payload)

    monkeypatch.setattr(runtime, "parent", parent)
    if failure == "prepare":

        def selected(*args):
            raise error

        monkeypatch.setattr(runtime, "selected", selected)
    elif failure == "pre_lock":
        monkeypatch.setattr(runtime, "Budget", lambda timeout: Budget(0))
    elif failure == "lock":

        @contextmanager
        def locked(*args):
            calls.append("lock")
            raise error
            yield

        monkeypatch.setattr(runtime, "mutation_lock", locked)
    elif failure == "locked_body":

        def publish(*args):
            raise error

        monkeypatch.setattr(runtime, "atomic_json", publish)
    with pytest.raises(GitHarnessError) as raised:
        runtime.observe(source.payload)
    if failure != "pre_lock":
        assert raised.value is error
    facts = raised.value._antigravity_observe
    phase = {"parent": 1, "prepare": 2}.get(failure, 3)
    assert facts["phase"] == phase and facts["lock_entered"] is (failure == "locked_body")
    assert facts["parent_ms"] == 125
    assert facts["prepare_ms"] == (250 if phase == 3 else 250 if phase == 2 else None)
    assert facts["lock_ms"] == (125 if phase == 3 else None)
    assert calls == (["parent", "lock"] if failure == "lock" else ["parent"])
    assert "PRIVATE" not in json.dumps(facts)


def test_observe_diagnostic_failure_cannot_replace_original_exception(source, monkeypatch):
    error = HistoryConflict("PRIVATE_ORIGINAL")
    count = []

    def clock():
        count.append(True)
        if len(count) > 1:
            raise ValueError("PRIVATE_DIAGNOSTIC_FAILURE")
        return 10.0

    def parent(payload):
        raise error

    monkeypatch.setattr(runtime, "parent", parent)
    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=clock))
    with pytest.raises(HistoryConflict) as caught:
        runtime.observe(source.payload)
    assert caught.value is error


def test_inner_observe_budget_caller_and_phases_preserve_status_delegation(
    source, monkeypatch, capsys
):
    import io

    from git_harness.harnesses.antigravity import registration
    from git_harness.runtime import Budget

    raw = json.dumps(source.payload).encode()
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))
    monkeypatch.setattr(runtime, "Budget", lambda timeout: Budget(0))
    seen = []
    monkeypatch.setattr(
        registration, "delegate", lambda command, data: seen.append((command, data))
    )
    registration.main(["--delegate", "original"])
    assert seen == [("original", raw)]
    facts = json.loads(capsys.readouterr().err.split("is unverified: ", 1)[1])
    assert facts["site"][0] == "remaining" and facts["caller"][0] == "_observe"
    assert facts["observe"]["phase"] == 3 and facts["observe"]["lock_entered"] is False


def test_selective_status_configuration_preserves_user_fields_command_and_noop(tmp_path):
    home, work = tmp_path / "home", tmp_path / "work"
    work.mkdir(exist_ok=True)
    path = home / ".gemini/antigravity-cli/settings.json"
    path.parent.mkdir(parents=True)
    command = "printf 'user output; $(literal)'"
    original = {
        "modelProvider": "user-provider",
        "hooks": {"user": [1]},
        "statusLine": {"command": command, "padding": 2, "enabled": False},
    }
    path.write_text(json.dumps(original))
    request = ConfigureRequest(
        work, work, {"HOME": str(home)}, installed_invocation(module="git_harness")
    )
    preview = configuration.configure(replace(request, dry_run=True))
    assert json.loads(path.read_text()) == original and preview.changes[0].action == "create"
    from git_harness.commands.config import _result

    _result(preview, set(), set(), work)
    native_before = path.read_bytes()
    configuration.configure(request)
    local = work / configuration.LOCAL_SETTINGS
    value = json.loads(local.read_text())
    assert set(value) == {"statusLine"}
    assert value["statusLine"]["padding"] == 2 and value["statusLine"]["enabled"] is False
    assert configuration.original_command(value["statusLine"]["command"]) == command
    before = local.read_bytes()
    assert configuration.configure(request).changes[0].action == "unchanged"
    assert local.read_bytes() == before and path.read_bytes() == native_before
    assert any("--settings" in warning and str(local) in warning for warning in preview.warnings)


def test_reconfigure_after_interpreter_relocation_keeps_one_original_delegate(workspace):
    req = ConfigureRequest(
        workspace.work,
        workspace.work,
        workspace.environment,
        installed_invocation(module="git_harness"),
    )
    previous = workspace.root / "previous installation" / "python"
    previous.parent.mkdir()
    previous.symlink_to(req.executable[0])
    older = replace(req, executable=(str(previous), *req.executable[1:]))
    native = Path(req.environment["HOME"]) / ".gemini/antigravity-cli/settings.json"
    native.parent.mkdir(parents=True)
    delegate = "printf 'user output; $(literal)'"
    native.write_text(
        json.dumps(
            {
                "statusLine": {"command": delegate, "padding": 2, "enabled": False},
                "modelProvider": "keep-provider",
            }
        )
    )
    native_before = native.read_bytes()
    configuration.configure(older)
    local = workspace.work / configuration.LOCAL_SETTINGS
    hooks = workspace.work / configuration.LOCAL_HOOKS
    value = json.loads(hooks.read_text())
    foreign = {
        "type": "command",
        "command": value["git-harness"]["Stop"][0]["command"] + " --user-option",
        "timeout": 4,
    }
    value["git-harness"]["Stop"].insert(0, foreign)
    value["user"] = {"Stop": [{"command": "keep"}]}
    hooks.write_text(json.dumps(value))
    previous.unlink()

    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (local, hooks)}
    configuration.configure(replace(req, dry_run=True))
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before} == before
    configuration.configure(req)
    current = json.loads(local.read_text())["statusLine"]
    assert current["padding"] == 2 and current["enabled"] is False
    assert shlex.split(current["command"]) == [
        "exec",
        *req.executable[:4],
        configuration.ENTRY,
        "--delegate",
        delegate,
    ]
    current_hooks = json.loads(hooks.read_text())
    assert current_hooks["user"] == value["user"]
    stop = current_hooks["git-harness"]["Stop"]
    assert len(stop) == 2 and stop[0] == foreign
    assert shlex.split(stop[1]["command"]) == [
        "exec",
        *req.executable[:4],
        configuration.ENTRY,
        "--completed-turn",
    ]
    assert native.read_bytes() == native_before
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (local, hooks)}
    assert all(c.action == "unchanged" for c in configuration.configure(req).changes)
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before} == before


def test_actual_delegate_exec_preserves_stdin_and_user_stdout(tmp_path):
    import os
    import subprocess
    import sys

    scratch = tmp_path / "delegate-input"
    scratch.mkdir(mode=0o700)
    code = """import os
from git_harness.harnesses.antigravity.registration import delegate
print(os.getpid(), flush=True)
delegate(
    'printf "%s\\n" "$$" "$GIT_HARNESS_DELEGATE_TEST"; /bin/cat', b'exact native input\\x00\\n')
"""
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", code],
        capture_output=True,
        env={**os.environ, "TMPDIR": str(scratch), "GIT_HARNESS_DELEGATE_TEST": "preserved"},
    )
    assert result.returncode == 0
    before, after, environment, raw = result.stdout.split(b"\n", 3)
    assert before == after and before.isdigit()
    assert environment == b"preserved"
    assert raw == b"exact native input\x00\n"
    assert not list(scratch.iterdir())


def test_product_status_bridge_persists_core_origin_and_withdraws_changed_view(source, monkeypatch):
    import io

    import git_harness.session as sessions
    from git_harness.harnesses.antigravity import registration
    from git_harness.harnesses.base import ProbeRequest
    from git_harness.session import Target, native_session, read_registration

    monkeypatch.setattr(sessions, "process_alive", lambda identity: True)
    incoming = json.dumps(source.payload).encode()
    monkeypatch.setattr(
        registration.sys, "stdin", type("Input", (), {"buffer": io.BytesIO(incoming)})()
    )
    seen = []
    monkeypatch.setattr(registration, "delegate", lambda command, raw: seen.append((command, raw)))
    registration.main(["--delegate", "preserved original"])
    target = Target(source.work / ".sessions/chosen.json", source.work)
    data = read_registration(target)
    session = native_session(target, data)
    assert session.session_id == source.payload["conversation_id"]
    assert session.history_path is None  # Core restores only its bound opaque context.
    assert runtime.context(session)["home"] == str(source.home)
    assert runtime.context(session)["target"] == str(target.path)
    assert seen == [("preserved original", incoming)]
    assert (
        Adapter().probe(ProbeRequest(session, 1, registration_path=target.path)).status
        == Activity.IDLE
    )
    provenance = Provenance("codex", "core-bridge", 0)
    event = PortableEvent(
        canonical_event_id(provenance),
        provenance,
        EventKind.MESSAGE,
        MessageContent("persisted Core history"),
        Role.USER,
    )
    raw, _ = history.serialize_candidate(
        (event,), session.session_id, OTHER, source.work, "2026-11-30T00:00:00Z"
    )
    path = source.home / ".gemini/antigravity-cli/conversations" / (session.session_id + ".db")
    path.parent.mkdir(parents=True)
    path.write_bytes(raw)
    assert Adapter().read_history(ReadHistoryRequest(session, 1)).events[0].content.text == (
        "persisted Core history"
    )
    source.callback[0] += 1
    runtime.observe({**source.payload, "conversation_id": "", "session_id": ""})
    assert (
        Adapter().probe(ProbeRequest(session, 1, registration_path=target.path)).status
        == Activity.UNKNOWN
    )
    assert read_registration(target) == data


def test_inactive_profile_guard_checks_empty_id_known_owner_and_unknown_lifetime(
    source, monkeypatch
):
    from git_harness.session import Target

    session = runtime.observe(source.payload).session
    target = Target(Path(runtime.context(session)["target"]), source.work)
    source.callback[0] += 1
    runtime.observe({**source.payload, "conversation_id": "", "session_id": ""})
    with pytest.raises(HistoryConflict, match="active or unknown"):
        runtime.require_inactive_profile(target, source.home, (session.owner.process,))
    source.alive[0] = False
    runtime.require_inactive_profile(target, source.home, (session.owner.process,))
    monkeypatch.setattr(runtime, "process_alive", lambda identity: None)
    with pytest.raises(HistoryConflict, match="active or unknown"):
        runtime.require_inactive_profile(target, source.home)


def test_current_native_model_follows_verified_callback_and_rejects_stale_model(source):
    session = runtime.observe(
        {**source.payload, "model": {"id": "first-model", "display_name": "first"}}
    ).session
    assert runtime.selected_model(session, 1) == "first-model"
    source.callback[0] += 1
    runtime.observe({**source.payload, "model": {"id": "second-model"}})
    assert runtime.selected_model(session, 1) == "second-model"
    source.callback[0] -= 1
    assert runtime.observe({**source.payload, "model": {"id": "first-model"}}) is None
    assert runtime.selected_model(session, 1) == "second-model"
    source.callback[0] += 2
    runtime.observe({**source.payload, "conversation_id": "", "session_id": ""})
    with pytest.raises(HistoryConflict, match="changed"):
        runtime.selected_model(session, 1)


@pytest.mark.parametrize("model", [None, {}, {"id": ""}, {"id": {"opaque": "not an ID"}}])
def test_current_model_is_not_guessed_when_native_status_omits_it(source, model):
    session = runtime.observe({**source.payload, "model": model}).session
    assert runtime.current(session, 1).status == Activity.IDLE
    with pytest.raises(HistoryConflict, match="selected model is unavailable"):
        runtime.selected_model(session, 1)


def test_selected_model_is_unavailable_after_original_native_owner_ends(source):
    session = runtime.observe({**source.payload, "model": {"id": "receiver-model"}}).session
    source.alive[0] = False
    with pytest.raises(HistoryConflict, match="owner is unavailable"):
        runtime.selected_model(session, 1)


def test_run_finds_configured_project_settings_from_nested_native_directory(source, monkeypatch):
    source.config.write_text('{"statusLine":{"command":"user status"}}')
    configuration.configure(
        ConfigureRequest(
            source.work,
            source.work,
            {"HOME": str(source.home)},
            installed_invocation(module="git_harness"),
        )
    )
    nested = source.work / "agents/developer/1"
    nested.mkdir(parents=True)
    monkeypatch.setattr("shutil.which", lambda *a, **k: str(source.executable))
    request = LaunchRequest(nested, nested / "custom/chosen.json", {"HOME": str(source.home)})
    plan = Adapter().launch(request)
    assert plan.argv[-1] == str(source.work / configuration.LOCAL_SETTINGS)
    assert plan.cwd == nested and plan.environment[runtime.REGISTRATION] == str(
        request.registration_path
    )
    assert plan.argv[-2] == ""  # No fabricated fresh native ID.
    local = source.work / configuration.LOCAL_SETTINGS
    local.write_text('{"statusLine":{"command":"unmanaged"}}')
    assert isinstance(Adapter().launch(request), Unsupported)


def test_current_runtime_uses_actual_local_override_and_refuses_disabled_source(source):
    source.config.write_text('{"statusLine":{"command":"user status"}}')
    configuration.configure(
        ConfigureRequest(
            source.work,
            source.work,
            {"HOME": str(source.home)},
            installed_invocation(module="git_harness"),
        )
    )
    local = source.work / configuration.LOCAL_SETTINGS
    source.parent.cmdline = lambda: [str(source.executable), "--settings", str(local)]
    # HOME alone is not the active managed integration now.
    source.config.write_text('{"statusLine":{"command":"user status"}}')
    session = runtime.observe(source.payload).session
    assert runtime.current(session, 1).status == Activity.IDLE
    local.write_text('{"statusLine":{"command":"user status","enabled":false}}')
    with pytest.raises(HistoryConflict, match="disabled"):
        runtime.current(session, 1)


def test_native_fixture_keeps_configured_status_for_actual_runtime_probe(source, monkeypatch):
    from tests.native.antigravity import controller

    root = source.home.parent
    (root / "evidence").mkdir()
    user_command = "printf GH_NATIVE_USER_STATUS"
    source.config.write_text(
        json.dumps(
            {
                "modelProvider": "gemini",
                "statusLine": {"command": user_command, "stack_with_default": True},
            }
        )
    )
    original_native_settings = source.config.read_bytes()
    environment = {"HOME": str(source.home)}
    generated = {}

    def configure(cwd, env, arguments):
        assert cwd == source.work and env == environment
        assert arguments == ["config", "--harness", "antigravity", "--config-dir", str(cwd)]
        configuration.configure(
            ConfigureRequest(cwd, cwd, env, installed_invocation(module="git_harness"))
        )
        generated["settings"] = (cwd / configuration.LOCAL_SETTINGS).read_bytes()
        generated["hooks"] = json.loads((cwd / ".agents/hooks.json").read_text())

    monkeypatch.setattr(controller, "call", configure)
    assert controller.DIAGNOSTIC_MANAGED_WRAPPER is False
    controller.configure(root, source.work, environment)
    settings = source.work / configuration.LOCAL_SETTINGS
    assert settings.read_bytes() == generated["settings"]
    assert source.config.read_bytes() == original_native_settings
    command = json.loads(settings.read_text())["statusLine"]["command"]
    assert configuration.managed_arguments(command) == ["--delegate", user_command]
    hooks = json.loads((source.work / ".agents/hooks.json").read_text())
    assert hooks["git-harness"] == generated["hooks"]["git-harness"]
    assert set(hooks["current-native-test"]) == {"SessionStart", "Stop"}
    source.parent.cmdline = lambda: [str(source.executable), "--settings", str(settings)]
    session = runtime.observe(source.payload).session
    assert runtime.current(session, 1).status is Activity.IDLE
    assert Adapter().probe(ProbeRequest(session, 1)).available is True

    # The former fixture mutation must still fail the unchanged product guard.
    value = json.loads(settings.read_text())
    value["statusLine"]["command"] += " 2>> /private-fixture/status.stderr"
    settings.write_text(json.dumps(value))
    with pytest.raises(HistoryConflict, match="disabled or changed"):
        runtime.current(session, 1)
    assert Adapter().probe(ProbeRequest(session, 1)).available is None


@pytest.mark.parametrize(
    "arguments",
    [
        ["--settings", "missing.json"],
        ["--settings"],
        ["--settings", "{}", "--settings", "{}"],
        ["--settings", '{"statusLine":null}'],
    ],
)
def test_bad_local_override_never_uses_other_managed_home_as_active_source(source, arguments):
    source.parent.cmdline = lambda: [str(source.executable), *arguments]
    session = runtime.observe(source.payload).session
    with pytest.raises((OSError, HistoryConflict)):
        runtime.current(session, 1)


def test_inline_and_relative_settings_resolve_only_original_native_cwd(source):
    source.parent.cmdline = lambda: [
        str(source.executable),
        "--settings="
        + json.dumps(
            {
                "statusLine": {
                    "command": (
                        "exec /synthetic/python -I -B -m "
                        "git_harness.harnesses.antigravity.registration --delegate ''"
                    )
                }
            }
        ),
    ]
    session = runtime.observe(source.payload).session
    assert runtime.current(session, 1).available is True
    local = source.work / "selected.json"
    local.write_bytes(source.config.read_bytes())
    source.parent.cmdline = lambda: [str(source.executable), "--settings", "selected.json"]
    assert runtime.current(session, 1).available is True


def test_verified_interfaces_are_advertised_only_on_the_pinned_native_platform():
    assert Adapter.capabilities == Capabilities(
        supported=frozenset(Capability) if native.SUPPORTED else frozenset(),
        tested_versions=(history.VERSION,) if native.SUPPORTED else (),
        identity_environment=(
            runtime.REGISTRATION,
            "ANTIGRAVITY_CONVERSATION_ID",
            "ANTIGRAVITY_LS_ADDRESS",
        ),
    )


@pytest.mark.parametrize(
    "method", ["discover", "probe", "send", "launch", "read_history", "write_history", "configure"]
)
def test_unsupported_platform_never_reaches_a_native_operation(monkeypatch, method):
    monkeypatch.setattr(native, "SUPPORTED", False)
    monkeypatch.setattr(native, "invoke", lambda *a, **k: pytest.fail("native execution"))
    assert isinstance(getattr(Adapter(), method)(None), Unsupported)


@pytest.mark.parametrize("selection", ["current", "other_workspace", "other_id"])
def test_callback_discovery_must_match_the_requested_workspace_and_identity(source, selection):
    request = DiscoverRequest(source.work, {}, session_id=SID, hook_payload=source.payload)
    if selection == "other_workspace":
        request = replace(request, launch_directory=source.home)
    elif selection == "other_id":
        request = replace(request, session_id=OTHER)
    elif selection == "wrong_version":
        request = replace(request, hook_payload={**source.payload, "version": "unverified"})
    result = Adapter().discover(request)
    if selection == "current":
        assert result.session.launch_directory == source.work and result.session.session_id == SID
    else:
        assert isinstance(result, Unsupported)


@pytest.mark.parametrize(
    "change",
    [
        "no_owner",
        "unpaired",
        "oversized",
        "nonobject",
        "old_schema",
        "different_id",
        "relative_home",
        "relative_target",
        "relative_view",
        "other_view",
        "missing_process",
        "invalid_process",
        "invalid_generation",
        "other_history",
        "other_profile",
        "new_birth",
    ],
)
def test_probe_refuses_incoherent_saved_origin_without_native_input(source, monkeypatch, change):
    session = runtime.observe(source.payload).session
    origin = runtime.context(session)
    value = json.loads(session.owner.runtime_id.removeprefix("antigravity-owned-v1:"))
    candidate = session
    if change == "no_owner":
        candidate = replace(session, owner=None)
    elif change in {"unpaired", "oversized", "nonobject"}:
        encoded = {
            "unpaired": "unpaired",
            "oversized": "antigravity-owned-v1:" + " " * 65537,
            "nonobject": "antigravity-owned-v1:[]",
        }[change]
        candidate = replace(session, owner=replace(session.owner, runtime_id=encoded))
    elif change == "other_history":
        candidate = replace(session, history_path=source.home / "different.db")
    elif change == "other_profile":
        history_context = json.loads(session.history_context)
        history_context["home"] = str(source.work)
        candidate = replace(session, history_context=json.dumps(history_context))
    elif change == "new_birth":
        candidate = replace(
            session,
            owner=replace(
                session.owner,
                process=ProcessIdentity(
                    session.owner.process.pid, session.owner.process.created_at + 1
                ),
            ),
        )
    else:
        if change == "old_schema":
            value["version"] = 0
        elif change == "different_id":
            value["native_id"] = OTHER
        elif change.startswith("relative_"):
            value[change.removeprefix("relative_")] = "relative/path"
        elif change == "other_view":
            value["view"] = str(source.work / "other-view.json")
        elif change == "missing_process":
            value["process"] = {}
        elif change == "invalid_process":
            value["process"]["pid"] = True
        else:
            value["generation"] = None
        candidate = replace(
            session,
            owner=replace(session.owner, runtime_id="antigravity-owned-v1:" + json.dumps(value)),
        )
    before = Path(origin["view"]).read_bytes()
    monkeypatch.setattr(
        native, "invoke", lambda *a, **k: pytest.fail("native input from invalid origin")
    )
    result = Adapter().probe(ProbeRequest(candidate, 1))
    assert result.available is None and result.status == Activity.UNKNOWN
    assert not result.safe_queue and not result.safe_terminal
    assert Path(origin["view"]).read_bytes() == before


@pytest.mark.parametrize(
    "bad_view",
    [
        pytest.param("[]", id="nonobject"),
        pytest.param("{", id="truncated"),
        pytest.param("x" * (runtime.LIMIT + 1), id="oversized"),
    ],
)
def test_unreadable_status_metadata_stays_unknown_and_is_not_repaired(source, bad_view):
    session = runtime.observe(source.payload).session
    path = Path(runtime.context(session)["view"])
    path.write_text(bad_view)
    result = Adapter().probe(ProbeRequest(session, 1))
    assert result.available is None and result.status == Activity.UNKNOWN
    assert path.read_text() == bad_view


def test_changed_expected_owner_refuses_before_observation_or_send(source, monkeypatch):
    from git_harness.delivery import DeliveryStatus

    session = runtime.observe(source.payload).session
    monkeypatch.setattr(runtime, "current", lambda *a: pytest.fail("changed owner observed"))
    result = Adapter().send(
        SendRequest(
            session, "controlled text", 1, replace(session.owner, agent_id="different-owner")
        )
    )
    assert result.status == DeliveryStatus.UNAVAILABLE


def test_native_probe_never_reads_bound_terminal(source, monkeypatch):
    from git_harness.harnesses.antigravity import terminal
    from git_harness.harnesses.base import ProbeResult

    session = runtime.observe(source.payload).session
    session = replace(session, endpoints={"tmux_pane_id": "%controlled"})
    expected = ProbeResult(True, Activity.IDLE, "native", safe_queue=True)
    monkeypatch.setattr(runtime, "current", lambda *a: expected)
    monkeypatch.setattr(terminal, "safe_input", lambda *a: pytest.fail("terminal inspected"))
    assert Adapter().probe(ProbeRequest(session, 1)) == expected


@pytest.mark.parametrize(
    "change", ["unknown_uid", "other_uid", "relative_home", "other_home", "ended", "denied"]
)
def test_profile_inactivity_distinguishes_other_writers_from_unknown_ones(
    source, monkeypatch, change
):
    from git_harness.session import Target

    target = Target(source.work / ".sessions/chosen.json", source.work)
    info = {
        "exe": str(source.executable),
        "name": "agy",
        "uids": SimpleNamespace(real=os.geteuid()),
    }
    environment = {"HOME": str(source.home)}

    def environ():
        if change == "ended":
            raise native.psutil.NoSuchProcess(12345)
        if change == "denied":
            raise native.psutil.AccessDenied(12345)
        return environment

    if change == "unknown_uid":
        info["uids"] = None
    elif change == "other_uid":
        info["uids"] = SimpleNamespace(real=os.geteuid() + 1)
    elif change == "relative_home":
        environment["HOME"] = "relative"
    elif change == "other_home":
        environment["HOME"] = str(source.work)
    monkeypatch.setattr(
        runtime.psutil,
        "process_iter",
        lambda *a: iter([SimpleNamespace(info=info, environ=environ)]),
    )
    if change in {"unknown_uid", "relative_home", "denied"}:
        with pytest.raises(HistoryConflict):
            runtime.require_inactive_profile(target, source.home, executable=source.executable)
    else:
        runtime.require_inactive_profile(target, source.home, executable=source.executable)


@pytest.mark.parametrize(
    "parent_state",
    [
        "intermediary",
        "missing",
        "too_deep",
        "foreign_uid",
        "relative_home",
        "wrong_entry",
        "unrelated",
    ],
)
@pytest.mark.parametrize("artifact_size", [17, 257])
def test_callback_ancestry_requires_actual_native_entry_and_captured_origin(
    source, monkeypatch, parent_state, artifact_size
):
    source.executable.write_bytes(b"x" * artifact_size)
    helper = source.work / "helper"
    helper.write_text("data-only helper identity")
    if parent_state in {"intermediary", "missing", "too_deep", "unrelated"}:
        chain = (
            source.parent if parent_state == "intermediary" or parent_state == "too_deep" else None
        )
        for _ in range(8 if parent_state == "too_deep" else 1):
            chain = SimpleNamespace(
                exe=lambda: str(helper),
                cmdline=lambda: [str(helper)],
                cwd=lambda: str(source.work),
                environ=lambda: {"HOME": str(source.home)},
                parent=lambda parent=chain: parent,
            )
        monkeypatch.setattr(runtime, "_process", lambda *a: chain)
    elif parent_state == "foreign_uid":
        source.parent.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
    elif parent_state == "wrong_entry":
        source.parent.exe = lambda: str(helper)
        source.parent.parent = lambda: None
    else:
        source.parent.environ = lambda: {"HOME": "relative"}
    if parent_state == "intermediary":
        process, cwd, home, _ = runtime.native_parent()
        assert process is source.parent and cwd == source.work and home == source.home
    else:
        with pytest.raises(HistoryConflict):
            runtime.native_parent()


@pytest.mark.parametrize("release", ["99.0.0", None])
def test_changed_release_and_build_keep_actual_contract_and_original_path(source, release):
    source.payload["version"] = release
    source.executable.write_bytes(b"different compatible native build bytes")
    session = runtime.observe(source.payload).session
    assert json.loads(session.history_context)["client_version"] == release
    assert runtime.current(session, 1).available
    source.executable.write_bytes(b"changed after owner capture")
    assert runtime.current(session, 1).available
    other = source.executable.with_name("agy")
    other.write_bytes(b"other compatible executable path")
    source.parent.exe = lambda: str(other)
    source.parent.cmdline = lambda: [str(other)]
    with pytest.raises(HistoryConflict, match="executable path changed"):
        runtime.current(session, 1)


@pytest.mark.parametrize("selected", ["canonical", "relative", "noncanonical"])
def test_callback_uses_only_the_explicit_canonical_core_file(source, selected):
    environment = source.parent.environ()
    expected = source.work / "assigned.json"
    environment[runtime.REGISTRATION] = {
        "canonical": str(expected),
        "relative": "assigned.json",
        "noncanonical": str(source.work / "unused/../assigned.json"),
    }[selected]
    source.parent.environ = lambda: environment
    result = Adapter().discover(DiscoverRequest(source.work, {}, hook_payload=source.payload))
    if selected == "canonical":
        assert runtime.context(result.session)["target"] == str(expected)
    else:
        assert isinstance(result, Unsupported)
    assert not (source.work / ".sessions").exists()


def test_inconsistent_callback_id_aliases_cannot_create_a_current_registration(source):
    payload = {**source.payload, "session_id": OTHER}
    result = Adapter().discover(DiscoverRequest(source.work, {}, hook_payload=payload))
    assert isinstance(result, Unsupported) and not (source.work / ".sessions").exists()


def test_withdrawn_current_id_is_not_discovered_as_another_session(source):
    original = runtime.observe(source.payload).session
    source.callback[0] += 1
    payload = {**source.payload, "conversation_id": "", "session_id": ""}
    result = Adapter().discover(DiscoverRequest(source.work, {}, hook_payload=payload))
    assert isinstance(result, Unsupported)
    assert Adapter().probe(ProbeRequest(original, 1)).status == Activity.UNKNOWN


def test_probe_cannot_borrow_a_current_owner_for_another_selected_core_file(source, monkeypatch):
    session = runtime.observe(source.payload).session
    monkeypatch.setattr(
        runtime, "current", lambda *a: pytest.fail("foreign selected target observed")
    )
    result = Adapter().probe(ProbeRequest(session, 1, registration_path=source.work / "other.json"))
    assert result.status == Activity.UNKNOWN and result.available is None


@pytest.mark.parametrize("after_separator", [False, True])
def test_settings_like_prompt_text_is_not_a_native_configuration_override(source, after_separator):
    session = runtime.observe(source.payload).session
    source.parent.cmdline = lambda: [
        str(source.executable),
        *(["--"] if after_separator else []),
        "--settings=",
    ]
    state = Adapter().probe(ProbeRequest(session, 1))
    assert state.status == (Activity.IDLE if after_separator else Activity.UNKNOWN)


@pytest.mark.parametrize("default,elapsed", [("15s", 1.6), ("500ms", 0.1)])
def test_status_shares_remaining_budget_after_mandatory_work_over_one_second(
    source, monkeypatch, capsys, default, elapsed
):
    import io

    from git_harness import runtime as activation
    from git_harness.harnesses.antigravity import checkpoint, registration
    from git_harness.session import RegistrationReceipt

    session = runtime.observe(source.payload).session
    clock, remaining = [100.0], []
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(registration, "DEFAULTS", SimpleNamespace(timeout=default))
    raw = json.dumps(source.payload).encode()
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))

    def observe(payload, timeout):
        assert payload == source.payload
        remaining.append(timeout)
        clock[0] += elapsed
        return SimpleNamespace(session=session), None

    def register(target, observed, adapter, timeout, **kwargs):
        assert observed is session
        remaining.append(timeout)
        clock[0] += 0.1
        assert kwargs["return_receipt"] is True
        return RegistrationReceipt({"original": True}, session.owner)

    def capture(observed, data, timeout):
        assert (
            observed == session and observed.owner == session.owner and data == {"original": True}
        )
        remaining.append(timeout)
        clock[0] += 0.1

    def after_status(observed, timeout, *, origin=None):
        assert observed == session and observed.owner == session.owner
        remaining.append(timeout)

    monkeypatch.setattr(runtime, "_observe", observe)
    monkeypatch.setattr(registration, "register", register)
    monkeypatch.setattr(checkpoint, "capture", capture)
    monkeypatch.setattr(checkpoint, "after_status", after_status)
    delegated = []
    monkeypatch.setattr(
        registration, "delegate", lambda command, data: delegated.append((command, data)) or 7
    )
    assert registration.main(["--delegate", "original"]) == 7
    cap = 3.0 if default == "15s" else 0.5
    assert remaining == pytest.approx(
        [cap, cap - elapsed, cap - elapsed - 0.1, cap - elapsed - 0.2]
    )
    assert delegated == [("original", raw)]
    assert "unverified" not in capsys.readouterr().err


def test_status_expiry_after_parent_work_still_refuses_and_delegates(source, monkeypatch, capsys):
    import io

    from git_harness import runtime as activation
    from git_harness.harnesses.antigravity import registration

    session = runtime.observe(source.payload).session
    clock = [100.0]
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(registration, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    raw = json.dumps(source.payload).encode()
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))

    def observe(payload, timeout):
        clock[0] += 3.1
        return SimpleNamespace(session=session), None

    monkeypatch.setattr(runtime, "_observe", observe)
    monkeypatch.setattr(
        registration, "register", lambda *a, **k: pytest.fail("expired registration")
    )
    delegated = []
    monkeypatch.setattr(
        registration, "delegate", lambda command, data: delegated.append((command, data))
    )
    registration.main(["--delegate", "original"])
    assert delegated == [("original", raw)]
    fact = json.loads(capsys.readouterr().err.split("is unverified: ", 1)[1])
    assert fact["stage"] == "register" and fact["budget_expired"] is True
    assert fact["error"] == "GitHarnessError"


@pytest.mark.parametrize("route", ["absolute-alias", "relative-alias", "process-path"])
def test_native_callback_entry_uses_actual_process_alias_and_path(source, route):
    alias = source.work / "agy"
    alias.symlink_to(source.executable)
    environment = source.parent.environ()
    source.parent.environ = lambda: environment
    if route == "absolute-alias":
        source.parent.cmdline = lambda: [str(alias)]
    elif route == "relative-alias":
        source.parent.cmdline = lambda: ["./agy"]
    else:
        environment["PATH"] = str(source.work)
        source.parent.cmdline = lambda: ["agy"]
    assert runtime.native_parent()[0] is source.parent


def test_native_callback_cannot_use_observer_path_for_bare_entry(source, monkeypatch):
    alias = source.work / "agy"
    alias.symlink_to(source.executable)
    monkeypatch.setenv("PATH", str(source.work))
    source.parent.cmdline = lambda: ["agy"]
    source.parent.parent = lambda: None
    with pytest.raises(HistoryConflict):
        runtime.native_parent()


def test_prior_runtime_context_remains_readable_without_fabricated_entry_data(source):
    session = runtime.observe(source.payload).session
    prefix = "antigravity-owned-v1:"
    value = runtime.context(session)
    value.pop("executable")
    old = replace(session, owner=replace(session.owner, runtime_id=prefix + json.dumps(value)))
    before = old.owner.runtime_id
    view_path = Path(value["view"])
    view = json.loads(view_path.read_text())
    view.pop("executable")
    view_path.write_text(json.dumps(view))
    assert runtime.context(old) == value
    assert runtime.current(old, 1).available
    assert old.owner.runtime_id == before
    source.parent.create_time = lambda: 99.0
    with pytest.raises(HistoryConflict):
        runtime.current(old, 1)


def test_old_v1_owner_survives_repeated_native_callbacks_and_core_registration(source, monkeypatch):
    from git_harness import session as core

    monkeypatch.setattr(core, "process_alive", lambda identity: True)
    observed = runtime.observe(source.payload).session
    value = runtime.context(observed)
    value.pop("executable")
    old = replace(
        observed,
        owner=replace(
            observed.owner,
            runtime_id="antigravity-owned-v1:"
            + json.dumps(value, sort_keys=True, separators=(",", ":")),
        ),
    )
    path = Path(value["view"])
    view = json.loads(path.read_text())
    view.pop("executable")
    path.write_text(json.dumps(view))
    target = core.Target(Path(value["target"]), source.work)
    first = core.register(target, old, Adapter(), 2)
    for _ in range(2):
        source.callback[0] += 1
        fresh = runtime.observe(source.payload).session
        assert fresh.owner.runtime_id == old.owner.runtime_id
        assert "executable" not in json.loads(path.read_text())
        data = core.register(target, fresh, Adapter(), 2)
        assert data["agent_id"] == first["agent_id"]
        assert core.native_session(target, data).owner.runtime_id == old.owner.runtime_id
