"""Native callback/Core/config/contract tests with no native executable calls."""

import json
import os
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
    Harness,
    LaunchRequest,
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

SID = "11111111-1111-4111-8111-111111111111"
OTHER = "22222222-2222-4222-8222-222222222222"


@pytest.fixture
def source(monkeypatch, tmp_path):
    work, home = tmp_path / "work", tmp_path / "home"
    work.mkdir(exist_ok=True)
    home.mkdir(exist_ok=True)
    executable = tmp_path / "native"
    with executable.open("wb") as stream:
        stream.truncate(263738080)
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
    monkeypatch.setattr(
        runtime.hashlib, "file_digest", lambda *a: SimpleNamespace(hexdigest=lambda: native.PIN)
    )
    config = home / ".gemini/antigravity-cli/settings.json"
    config.parent.mkdir(parents=True)
    config.write_text(
        json.dumps({"statusLine": {"command": runtime.MARKER + "test", "enabled": True}})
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
        json.dumps({"statusLine": {"enabled": False, "command": runtime.MARKER}})
    )
    with pytest.raises(HistoryConflict, match="disabled"):
        runtime.current(session, 1)


def test_adapter_contract_and_unknown_owner_refuse_without_native_input(source, monkeypatch):
    from git_harness.delivery import DeliveryStatus

    adapter = Adapter()
    assert isinstance(adapter, Harness)
    assert adapter.capabilities.supported <= {Capability.CONFIGURE}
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
    assert storage.read(ReadHistoryRequest(session, 1, result.cursor)).events == ()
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
    monkeypatch.setattr(runtime, "observe", disappeared)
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

    def failed(*args):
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

    from git_harness.activation import Budget
    from git_harness.harnesses.antigravity import registration

    raw = json.dumps(source.payload).encode()
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))
    monkeypatch.setattr(registration, "Budget", lambda timeout: Budget(0))
    monkeypatch.setattr(runtime, "observe", lambda *a: pytest.fail("expired callback"))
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
    request = ConfigureRequest(work, work, {"HOME": str(home)}, installed_invocation())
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


def test_actual_delegate_exec_preserves_stdin_and_user_stdout(tmp_path):
    import subprocess
    import sys

    code = """import os,tempfile
# Linux uses real memfd. The portable test supplies an anonymous fd on macOS;
# exec/dup2/user stdin/stdout behavior remains actual, not mocked.
if not hasattr(os,"memfd_create"):
    keep=[]
    def allocate(*args):
        file=tempfile.TemporaryFile();keep.append(file)
        return os.dup(file.fileno())
    os.memfd_create=allocate
    os.MFD_CLOEXEC=0
from git_harness.harnesses.antigravity.registration import delegate
delegate('/bin/cat', b'exact native input\\n')
"""
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", code], capture_output=True, timeout=2
    )
    assert result.returncode == 0 and result.stdout == b"exact native input\n"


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
            source.work, source.work, {"HOME": str(source.home)}, installed_invocation()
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
            source.work, source.work, {"HOME": str(source.home)}, installed_invocation()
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
        '--settings={"statusLine":{"command":"' + runtime.MARKER.replace("\n", "\\n") + 'test"}}',
    ]
    session = runtime.observe(source.payload).session
    assert runtime.current(session, 1).available is True
    local = source.work / "selected.json"
    local.write_bytes(source.config.read_bytes())
    source.parent.cmdline = lambda: [str(source.executable), "--settings", "selected.json"]
    assert runtime.current(session, 1).available is True


def test_only_verified_configuration_is_advertised_on_the_pinned_native_platform():
    assert Adapter.capabilities == Capabilities(
        supported=frozenset({Capability.CONFIGURE}) if native.SUPPORTED else frozenset(),
        tested_versions=(history.VERSION,) if native.SUPPORTED else (),
        identity_environment=(
            runtime.REGISTRATION,
            "ANTIGRAVITY_CONVERSATION_ID",
            "ANTIGRAVITY_LS_ADDRESS",
        ),
    )
