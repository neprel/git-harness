"""Synthetic embedded-parent facts and real Core first-target registration.

No native executable is launched. The synthetic parent uses this test process's
real PID/birth so Core liveness and descriptor ownership checks run unchanged.
"""

import json
import os
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import psutil
import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Capability, DiscoverRequest
from git_harness.harnesses.codex import registration as bridge
from git_harness.harnesses.codex.adapter import Adapter, supported_platform
from git_harness.session import Target, read_registration

pytestmark = pytest.mark.unit


@pytest.fixture
def startup(tmp_path, monkeypatch):
    work = (tmp_path / "agents/developer/1").resolve()
    work.mkdir(parents=True)
    home = (tmp_path / "private-home").resolve()
    executable = tmp_path / "synthetic-native"
    executable.write_bytes(b"not executable; synthetic test identity only")
    monkeypatch.setattr(bridge, "_supported_platform", lambda: True)
    sid = str(uuid4())
    rollout = home / "sessions/2026/11/29" / f"rollout-2026-11-29T00-00-00-{sid}.jsonl"
    rollout.parent.mkdir(parents=True)
    meta = {
        "id": sid,
        "session_id": sid,
        "cli_version": "0.165.0",
        "source": "cli",
        "thread_source": "user",
        "cwd": str(work),
    }
    rollout.write_text(json.dumps({"type": "session_meta", "payload": meta}) + "\n")
    environment = {"CODEX_HOME": str(home)}
    process = psutil.Process()
    parent = SimpleNamespace(
        pid=process.pid,
        create_time=process.create_time,
        uids=lambda: SimpleNamespace(real=os.getuid()),
        exe=lambda: str(executable),
        cmdline=lambda: [str(executable), "--no-daemon", "--no-alt-screen", "synthetic prompt"],
        cwd=lambda: str(work),
        environ=lambda: dict(environment),
    )
    monkeypatch.setattr(bridge, "_parent", lambda: parent)
    request = DiscoverRequest(
        work,
        environment,
        hook_payload={
            "hook_event_name": "SessionStart",
            "source": "startup",
            "session_id": sid,
            "cwd": str(work),
            "transcript_path": str(rollout),
        },
    )
    return SimpleNamespace(
        request=request,
        parent=parent,
        meta=meta,
        rollout=rollout,
        executable=executable,
        environment=environment,
    )


def test_first_target_and_repeated_start_use_real_core_without_predecessor(startup):
    request = startup.request
    before = dict(request.environment)
    discovered = bridge.discover_start(request).session
    assert discovered.history_path == startup.rollout
    from git_harness.harnesses.codex import read_context

    assert read_context.home(discovered) == Path(startup.environment["CODEX_HOME"])
    assert discovered.owner.process.pid == os.getpid()
    target = Target(request.launch_directory / ".harness/agent.json", request.launch_directory)
    assert not target.path.exists()
    first = bridge.register_start(request)
    assert bridge.register_start(request) == first
    assert read_registration(target) == first
    assert discovered.owner.process.pid == os.getpid()
    assert not (target.runtime_directory / "owners.json").exists()
    assert not (target.runtime_directory / "launch.json").exists()
    assert request.environment == before
    assert Adapter.capabilities.supported == (
        frozenset(Capability) if supported_platform() else frozenset()
    )
    assert Adapter.capabilities.tested_versions == (("0.165.0",) if supported_platform() else ())


@pytest.mark.parametrize("custom", [False, True])
def test_native_default_and_configured_names_preserve_actual_nested_launch(startup, custom):
    if custom:
        startup.environment.update(GIT_HARNESS_DIR="local-state", GIT_HARNESS_FILE="session")
    bridge.register_start(startup.request)
    folder, name = ("local-state", "session") if custom else (".harness", "agent.json")
    assert (startup.request.launch_directory / folder / name).is_file()
    assert not (startup.request.launch_directory.parent / folder / name).exists()


def test_exact_core_file_selection_does_not_reinterpret_its_parent_as_launch_directory(startup):
    path = startup.request.launch_directory / "chosen.json"
    startup.environment[bridge.REGISTRATION] = str(path)
    result = bridge.register_start(startup.request)
    target = Target(path, startup.request.launch_directory)
    assert read_registration(target) == result
    assert not (startup.request.launch_directory / ".harness/agent.json").exists()


@pytest.mark.parametrize("value", ["", "relative.json", "/tmp/../selected.json", "\x00"])
def test_invalid_selection_never_falls_back(startup, value):
    startup.environment[bridge.REGISTRATION] = value
    with pytest.raises(GitHarnessError, match="unverified"):
        bridge.register_start(startup.request)
    assert not (startup.request.launch_directory / ".harness").exists()


def test_conflicting_selected_file_refuses_before_mutation(startup):
    startup.environment[bridge.REGISTRATION] = str(startup.request.launch_directory / "first.json")
    request = replace(
        startup.request,
        environment={
            **startup.environment,
            bridge.REGISTRATION: str(startup.request.launch_directory / "second.json"),
        },
    )
    with pytest.raises(GitHarnessError):
        bridge.register_start(request)
    assert not list(startup.request.launch_directory.iterdir())


def test_callback_without_confirmed_frontend_cannot_retarget_another_sid(startup):
    first = bridge.register_start(startup.request)
    sid = str(uuid4())
    startup.meta.update(id=sid, session_id=sid)
    startup.rollout.write_text(json.dumps({"type": "session_meta", "payload": startup.meta}) + "\n")
    request = replace(
        startup.request, hook_payload={**startup.request.hook_payload, "session_id": sid}
    )
    with pytest.raises(GitHarnessError, match="another selected frontend"):
        bridge.register_start(request)
    target = Target(request.launch_directory / ".harness/agent.json", request.launch_directory)
    assert read_registration(target) == first


def test_explicit_resume_uses_saved_sid_and_fresh_parent_identity(startup):
    sid = startup.request.hook_payload["session_id"]
    startup.parent.cmdline = lambda: [
        str(startup.executable),
        "--no-daemon",
        "resume",
        sid,
        "--no-alt-screen",
        "synthetic resumed prompt",
    ]
    request = replace(
        startup.request, hook_payload={**startup.request.hook_payload, "source": "resume"}
    )
    assert bridge.discover_start(request).session.session_id == sid


@pytest.mark.parametrize(
    "field,value",
    [
        ("source", "vscode"),
        ("id", str(uuid4())),
        ("session_id", str(uuid4())),
        ("cwd", "/different"),
        ("cwd", "relative"),
        ("thread_source", "subagent"),
        ("history_base", "other"),
        ("subagent_history_start_ordinal", 1),
    ],
)
def test_unverified_native_metadata_refuses(startup, field, value):
    startup.meta[field] = value
    startup.rollout.write_text(json.dumps({"type": "session_meta", "payload": startup.meta}) + "\n")
    with pytest.raises(GitHarnessError):
        bridge.discover_start(startup.request)


@pytest.mark.parametrize(
    "raw", [b"[]\n", b"{}\n", b"null\n", b"not JSON\n", b"{}", b"x" * (bridge.LIMIT + 1) + b"\n"]
)
def test_malformed_or_incomplete_metadata_is_bounded_and_refused(startup, raw):
    startup.rollout.write_bytes(raw)
    with pytest.raises(GitHarnessError):
        bridge.discover_start(startup.request)


@pytest.mark.parametrize(
    "change", ["executable", "uid", "birth", "mode", "platform", "cwd", "profile"]
)
def test_unverified_parent_facts_refuse(startup, monkeypatch, change):
    if change == "executable":
        startup.executable.unlink()
    elif change == "uid":
        startup.parent.uids = lambda: SimpleNamespace(real=os.getuid() + 1)
    elif change == "birth":
        startup.parent.create_time = lambda: 1.0
    elif change == "mode":
        startup.parent.cmdline = lambda: ["codex", "app-server"]
    elif change == "platform":
        monkeypatch.setattr(bridge, "_supported_platform", lambda: False)
    elif change == "cwd":
        startup.parent.cwd = lambda: "/different"
    else:
        startup.parent.environ = lambda: {"CODEX_HOME": "/different"}
    with pytest.raises(GitHarnessError):
        bridge.register_start(startup.request)
    assert not (startup.request.launch_directory / ".harness").exists()


@pytest.mark.parametrize(
    "payload",
    [
        None,
        {},
        {"hook_event_name": "SessionEnd"},
        {"hook_event_name": "SessionStart", "session_id": "invalid"},
    ],
)
def test_manual_or_end_payload_is_not_start_authority(startup, payload):
    with pytest.raises(GitHarnessError):
        bridge.discover_start(replace(startup.request, hook_payload=payload))


def test_parent_identity_is_rechecked_after_native_root_read(startup):
    original = startup.parent.create_time
    values = iter([original(), original() + 1])
    startup.parent.create_time = lambda: next(values)
    with pytest.raises(GitHarnessError):
        bridge.discover_start(startup.request)


@pytest.mark.parametrize("kind", ["directory", "symlink", "fifo"])
def test_selected_file_rejects_noncanonical_or_nonregular_path(startup, kind):
    path = startup.request.launch_directory / "chosen.json"
    if kind == "directory":
        path.mkdir()
    elif kind == "symlink":
        path.symlink_to(startup.rollout)
    else:
        os.mkfifo(path)
    startup.environment[bridge.REGISTRATION] = str(path)
    with pytest.raises(GitHarnessError):
        bridge.register_start(startup.request)


def test_child_handoff_copies_environment_without_changing_launch_mode(startup):
    from git_harness.harnesses.base import LaunchRequest

    original = dict(startup.environment)
    path = startup.request.launch_directory / "selected.json"
    environment = bridge.launch_environment(
        LaunchRequest(startup.request.launch_directory, path, startup.environment)
    )
    assert environment == {**original, bridge.REGISTRATION: str(path)}
    assert startup.environment == original


def test_unpaired_end_reaches_stop_guard_after_sync_refusal(startup, monkeypatch, capsys):
    first = bridge.register_start(startup.request)
    target = Target(
        startup.request.launch_directory / ".harness/agent.json", startup.request.launch_directory
    )
    before = {path: path.read_bytes() for path in target.path.parent.iterdir() if path.is_file()}
    operations = []
    guard = bridge._unpaired_end_guard

    def recorded(operation):
        operations.append(operation)
        guard(operation)

    monkeypatch.setattr(bridge, "_unpaired_end_guard", recorded)
    assert bridge.end() == 5
    assert operations == ["history sync", "trigger stop"]
    assert read_registration(target) == first
    assert all(path.read_bytes() == raw for path, raw in before.items())
    output = capsys.readouterr()
    assert output.out == ""
    assert "history sync refused" in output.err and "trigger stop refused" in output.err


@pytest.mark.parametrize(
    "arguments,source",
    [
        (["--no-daemon", "resume"], "resume"),
        (["--no-daemon", "resume", str(uuid4())], "resume"),
        (["--no-daemon", "--unknown"], "startup"),
        (["--no-daemon", "--", "--no-daemon"], "startup"),
        (["--no-daemon", "one", "two"], "startup"),
        (["--no-daemon"], "resume"),
    ],
)
def test_unobserved_or_conflicting_tui_forms_are_not_guessed(startup, arguments, source):
    startup.parent.cmdline = lambda: [str(startup.executable), *arguments]
    request = replace(
        startup.request, hook_payload={**startup.request.hook_payload, "source": source}
    )
    with pytest.raises(GitHarnessError):
        bridge.discover_start(request)


def test_rollout_fifo_is_rejected_without_blocking(startup):
    startup.rollout.unlink()
    os.mkfifo(startup.rollout)
    with pytest.raises(GitHarnessError):
        bridge.discover_start(startup.request)


def test_relative_rollout_and_unmatched_explicit_sid_refuse(startup):
    for request in (
        replace(startup.request, session_id=str(uuid4())),
        replace(
            startup.request,
            hook_payload={**startup.request.hook_payload, "transcript_path": "relative.jsonl"},
        ),
    ):
        with pytest.raises(GitHarnessError):
            bridge.discover_start(request)


@pytest.mark.parametrize(
    "raw", [b"{}", b"[]", b"null", b'{"secret":"never print me"}', b"x" * (bridge.LIMIT + 1)]
)
def test_private_entry_refuses_malformed_payload_without_echoing_it(raw, monkeypatch, capsys):
    import io

    monkeypatch.setattr(bridge.sys, "stdin", io.TextIOWrapper(io.BytesIO(raw)))
    assert bridge.main() != 0
    output = capsys.readouterr()
    assert output.out == ""
    assert "never print me" not in output.err
    assert "refused" in output.err


def test_private_start_entry_dispatches_request_without_stdout(startup, monkeypatch, capsys):
    import io

    monkeypatch.chdir(startup.request.launch_directory)
    for key, value in startup.environment.items():
        monkeypatch.setenv(key, value)
    # Isolated fixture HOME is a helper/native routing value too.
    startup.environment["HOME"] = os.environ["HOME"]
    monkeypatch.setattr(
        bridge.sys,
        "stdin",
        io.TextIOWrapper(io.BytesIO(json.dumps(startup.request.hook_payload).encode())),
    )
    assert bridge.main() == 0
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("flags", [(), ("--managed-daemon",)])
@pytest.mark.parametrize("kind", ["first", "cross-sid", "unverified"])
def test_actual_shared_start_entry_uses_discovery_without_helper_ack_or_takeover(
    startup, monkeypatch, capsys, flags, kind
):
    import io

    from git_harness.harnesses.codex import owned
    from git_harness.session import atomic_json

    target = Target(
        startup.request.launch_directory / "chosen.json", startup.request.launch_directory
    )
    startup.environment.update(HOME=os.environ["HOME"], **{bridge.REGISTRATION: str(target.path)})
    monkeypatch.chdir(startup.request.launch_directory)
    for key, value in startup.environment.items():
        monkeypatch.setenv(key, value)
    startup.parent.cmdline = lambda: [
        str(startup.executable),
        "app-server",
        "--listen",
        "unix://",
        *flags,
    ]
    monkeypatch.setattr(owned, "server", lambda *args: None)
    if kind == "cross-sid":
        data = bridge.register_start(startup.request)
        atomic_json(target.path, {**data, "codex": {"session_id": str(uuid4())}})
        before = target.path.read_bytes()
        with pytest.raises(GitHarnessError) as refusal:
            bridge.register_start(startup.request)
        assert refusal.value.code == "owner_changed"
    elif kind == "unverified":
        startup.parent.uids = lambda: SimpleNamespace(real=os.getuid() + 1)
    monkeypatch.setattr(
        bridge.sys,
        "stdin",
        io.TextIOWrapper(io.BytesIO(json.dumps(startup.request.hook_payload).encode())),
    )
    assert bridge.main() == (5 if kind == "unverified" else 0)
    if kind == "first":
        assert read_registration(target)["codex"]["session_id"] == startup.meta["id"]
    elif kind == "cross-sid":
        assert target.path.read_bytes() == before
    else:
        assert not target.path.exists()
    output = capsys.readouterr()
    assert output.out == ""
    assert ("select this Codex conversation explicitly" in output.err) is (kind == "cross-sid")


def test_global_no_daemon_flag_does_not_make_native_app_server_a_tui(startup):
    startup.parent.cmdline = lambda: [str(startup.executable), "--no-daemon", "app-server"]
    with pytest.raises(GitHarnessError):
        bridge.discover_start(startup.request)


def test_missing_transcript_path_is_refused(startup):
    request = replace(
        startup.request, hook_payload={**startup.request.hook_payload, "transcript_path": None}
    )
    with pytest.raises(GitHarnessError):
        bridge.discover_start(request)


def test_default_parent_lookup_and_platform_are_read_only(monkeypatch):
    parent = bridge._parent()
    assert parent.pid == os.getppid()
    monkeypatch.setattr(bridge.platform, "system", lambda: "Linux")
    monkeypatch.setattr(bridge.platform, "machine", lambda: "aarch64")
    assert bridge._supported_platform()
    monkeypatch.setattr(bridge.platform, "machine", lambda: "x86_64")
    assert bridge._supported_platform()


@pytest.mark.parametrize(
    "system,machine,supported",
    [
        ("Linux", "aarch64", True),
        ("Linux", "x86_64", True),
        ("Darwin", "x86_64", True),
        ("Darwin", "arm64", True),
        ("Windows", "AMD64", False),
    ],
)
def test_os_interfaces_not_cpu_choose_support(monkeypatch, system, machine, supported):
    monkeypatch.setattr(
        bridge, "platform", SimpleNamespace(system=lambda: system, machine=lambda: machine)
    )
    assert bridge._supported_platform() is supported


@pytest.mark.parametrize("release", ["future-release", "old-release", None])
def test_changed_release_and_binary_preserve_actual_startup_provenance(startup, release):
    startup.meta["cli_version"] = release
    startup.rollout.write_text(json.dumps({"type": "session_meta", "payload": startup.meta}) + "\n")
    startup.executable.write_bytes(b"a different native build; never executed")
    native = bridge.discover_start(startup.request).session
    assert native.session_id == startup.request.hook_payload["session_id"]
    assert json.loads(native.history_context)["client_version"] == release


def test_different_actual_executable_cannot_use_original_entry_argv(startup):
    other = startup.executable.with_name("different-actual-executable")
    other.write_bytes(b"different regular executable")
    other.chmod(0o700)
    startup.parent.exe = lambda: str(other)
    with pytest.raises(GitHarnessError):
        bridge.register_start(startup.request)
    assert not list(startup.request.launch_directory.rglob("agent.json"))


@pytest.mark.parametrize("mode", ["absolute_alias", "relative_alias", "path_alias"])
def test_canonical_native_entry_aliases_preserve_registration(startup, mode):
    alias = startup.request.launch_directory / "native-alias"
    alias.symlink_to(startup.executable)
    startup.executable.chmod(0o700)
    entry = (
        str(alias)
        if mode == "absolute_alias"
        else "./native-alias"
        if mode == "relative_alias"
        else "native-alias"
    )
    arguments = startup.parent.cmdline()
    startup.parent.cmdline = lambda: [entry, *arguments[1:]]
    startup.environment["PATH"] = "."
    assert (
        bridge.discover_start(startup.request).session.session_id
        == startup.request.hook_payload["session_id"]
    )


def test_bare_native_entry_cannot_use_observer_path(startup, monkeypatch):
    alias = startup.request.launch_directory / "native-alias"
    alias.symlink_to(startup.executable)
    startup.executable.chmod(0o700)
    arguments = startup.parent.cmdline()
    startup.parent.cmdline = lambda: ["native-alias", *arguments[1:]]
    startup.environment.pop("PATH", None)
    monkeypatch.setenv("PATH", str(alias.parent))
    with pytest.raises(GitHarnessError):
        bridge.discover_start(startup.request)


def test_end_private_entry_reaches_both_guards(monkeypatch, capsys):
    import io

    monkeypatch.setattr(
        bridge.sys, "stdin", io.TextIOWrapper(io.BytesIO(b'{"hook_event_name":"SessionEnd"}'))
    )
    assert bridge.main() == 5
    output = capsys.readouterr()
    assert output.out == ""
    assert "history sync refused" in output.err and "trigger stop refused" in output.err


def test_callback_cannot_borrow_retired_launch_receipt(workspace, processes, monkeypatch):
    import sys

    import git_harness.session as core
    from git_harness.harnesses import HARNESSES
    from git_harness.processes import ProcessIdentity
    from tests.support.history_harness import HistoryHarness

    target = Target(workspace.work / "chosen.json", workspace.work)
    previous_adapter = HistoryHarness("previous", workspace.root / "native")
    monkeypatch.setitem(HARNESSES, previous_adapter.name, previous_adapter)
    old = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    core.register(
        target,
        core.NativeSession(
            "previous",
            "old-session",
            workspace.work,
            owner=core.RuntimeOwner(
                "", ProcessIdentity(old.pid, psutil.Process(old.pid).create_time())
            ),
        ),
        previous_adapter,
        1,
    )
    old.terminate()
    old.wait()
    before = target.path.read_bytes()
    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    native = core.NativeSession(
        "codex",
        str(uuid4()),
        workspace.work,
        owner=core.RuntimeOwner(
            "", ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        ),
    )
    retired = target.runtime_directory / "launch.json"
    retired.parent.mkdir(parents=True, exist_ok=True)
    retired.write_text('{"version":1,"harness":"codex","session_id":"retired"}\n')
    retired_bytes = retired.read_bytes()
    monkeypatch.setattr(
        previous_adapter, "probe", lambda request: pytest.fail("borrowed previous runtime proof")
    )
    monkeypatch.setattr(bridge, "discover_start", lambda request: SimpleNamespace(session=native))
    request = DiscoverRequest(workspace.work, {bridge.REGISTRATION: str(target.path)})
    with pytest.raises(GitHarnessError, match="another selected frontend"):
        bridge.register_start(request)
    assert target.path.read_bytes() == before
    assert retired.read_bytes() == retired_bytes
    assert not (target.runtime_directory / "owners.json").exists()


@pytest.fixture
def owned_hook(workspace, monkeypatch):
    import sys

    from git_harness.processes import ProcessIdentity

    target = workspace.work / "selected.json"
    environment = {**workspace.environment, bridge.REGISTRATION: str(target)}
    for key, value in environment.items():
        monkeypatch.setenv(key, value)
    executable = workspace.work / "synthetic-native"
    executable.write_text("not an executable; no Native invocation")
    native = SimpleNamespace(ppid=lambda: 12346)
    helper = SimpleNamespace(
        pid=12346,
        create_time=lambda: helper_facts[0].created_at,
        uids=lambda: SimpleNamespace(real=helper_facts[1]),
        environ=lambda: helper_facts[5],
    )
    helper_args = (
        sys.executable,
        "-I",
        "-B",
        "-m",
        "git_harness.harnesses.codex.launch",
        str(target),
        str(workspace.work),
        "",
    )
    facts = [
        ProcessIdentity(12345, 1.0),
        os.getuid(),
        executable,
        (str(executable), "app-server", "--listen", "unix:///tmp/synthetic-control.sock"),
        workspace.work,
        environment,
    ]
    helper_facts = [
        ProcessIdentity(12346, 2.0),
        os.getuid(),
        Path(sys.executable),
        helper_args,
        workspace.work,
        environment,
    ]
    monkeypatch.setattr(bridge, "_parent", lambda: native)
    monkeypatch.setattr(
        bridge, "_snapshot", lambda process: tuple(facts if process is native else helper_facts)
    )
    monkeypatch.setattr(bridge.psutil, "Process", lambda pid: helper)
    monkeypatch.setattr(bridge, "process_alive", lambda identity: True)
    monkeypatch.setattr(
        bridge, "register_start", lambda *args: pytest.fail("owned callback registered")
    )
    return SimpleNamespace(target=target, facts=facts, helper=helper_facts, environment=environment)


@pytest.mark.parametrize("remote", [False, True])
@pytest.mark.parametrize("event", ["SessionStart", "SessionEnd"])
def test_owned_callbacks_acknowledge_without_reading_or_changing_current_state(
    owned_hook, workspace, monkeypatch, capsys, remote, event
):
    import io

    case = owned_hook
    if remote:
        case.facts[3] = (
            str(case.facts[2]),
            "--remote",
            "unix:///tmp/synthetic-control.sock",
            "resume",
            "10000000-0000-4000-8000-000000000001",
        )
    # Arbitrary prior descriptor is not parsed to borrow an owner or callback receipt.
    case.target.write_bytes(b"previous descriptor must remain untouched")
    monkeypatch.setattr(
        "git_harness.invocation.installed_invocation", lambda: pytest.fail("rehash")
    )
    payload = {
        "hook_event_name": event,
        "session_id": "10000000-0000-4000-8000-000000000001",
        "cwd": str(workspace.work),
    }
    for _ in range(2):
        monkeypatch.setattr(
            bridge.sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(payload).encode()))
        )
        assert bridge.main() == 0
    assert case.target.read_bytes() == b"previous descriptor must remain untouched"
    assert not list(workspace.work.rglob("diagnostics.log"))
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("change", [None, "uid", "profile", "dead"])
def test_shared_end_entry_acknowledges_only_native_observation_without_state_access(
    owned_hook, monkeypatch, capsys, change
):
    import io

    case = owned_hook
    case.facts[3] = (str(case.facts[2]), "app-server", "--listen", "unix://", "--managed-daemon")
    case.target.write_bytes(b"unrelated current target must not be parsed")
    if change == "uid":
        case.facts[1] += 1
    elif change == "profile":
        case.facts[5] = {**case.facts[5], "CODEX_HOME": "/foreign"}
    elif change == "dead":
        monkeypatch.setattr(bridge, "process_alive", lambda *args: False)
    monkeypatch.setattr(bridge, "read_registration", lambda *args: pytest.fail("borrowed target"))
    monkeypatch.setattr(bridge, "end", lambda: pytest.fail("retired End guard"))
    monkeypatch.setattr(
        bridge.sys, "stdin", io.TextIOWrapper(io.BytesIO(b'{"hook_event_name":"SessionEnd"}'))
    )
    assert bridge.main() == (0 if change is None else 5)
    assert case.target.read_bytes() == b"unrelated current target must not be parsed"
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    "form",
    [
        "start",
        "end-minimal",
        "start-extra",
        "end-extra",
        "missing-session",
        "missing-cwd",
        "missing-event",
    ],
)
def test_supported_hook_forms_survive_optional_evolution_without_borrowing_authority(
    owned_hook, workspace, monkeypatch, capsys, form
):
    import io

    payload = {
        "hook_event_name": "SessionStart",
        "session_id": "10000000-0000-4000-8000-000000000001",
        "cwd": str(workspace.work),
    }
    if form.startswith("end"):
        payload = {"hook_event_name": "SessionEnd"}
    if form.endswith("extra"):
        payload["futureField"] = "PRIVATE_NATIVE_VALUE"
    missing = {
        "missing-session": "session_id",
        "missing-cwd": "cwd",
        "missing-event": "hook_event_name",
    }.get(form)
    if missing:
        del payload[missing]
    owned_hook.target.write_bytes(b"original owner state")
    monkeypatch.setattr(
        bridge.sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(payload).encode()))
    )
    assert bridge.main() == (5 if missing else 0)
    assert owned_hook.target.read_bytes() == b"original owner state"
    captured = capsys.readouterr()
    assert not captured.out and "PRIVATE_NATIVE_VALUE" not in captured.err
    if missing:
        assert missing in captured.err
    elif form.endswith("extra"):
        assert not captured.err
    else:
        assert not captured.err


@pytest.mark.parametrize(
    "change", ["native-argv", "helper-uid", "helper-target", "home", "birth", "payload-cwd"]
)
def test_owned_callback_unrecognized_context_still_refuses(
    owned_hook, workspace, monkeypatch, capsys, change
):
    import io

    case = owned_hook
    payload = {
        "hook_event_name": "SessionStart",
        "session_id": "10000000-0000-4000-8000-000000000001",
        "cwd": str(workspace.work),
    }
    if change == "native-argv":
        case.facts[3] += ("unknown",)
    elif change == "helper-uid":
        case.helper[1] += 1
    elif change == "helper-target":
        case.helper[5] = {
            **case.environment,
            bridge.REGISTRATION: str(workspace.work / "other.json"),
        }
    elif change == "home":
        case.helper[5] = {**case.environment, "CODEX_HOME": str(workspace.work / "other-home")}
    elif change == "birth":
        monkeypatch.setattr(bridge, "process_alive", lambda identity: None)
    else:
        payload["cwd"] = "relative"
    monkeypatch.setattr(
        bridge.sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(payload).encode()))
    )
    assert bridge.main() == 5
    assert not case.target.exists()
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("different_cwd", [False, True])
@pytest.mark.parametrize("source_hint", ["cli", "vscode", "native-future-label"])
@pytest.mark.parametrize(
    "flags",
    [
        (),
        ("--analytics-default-enabled",),
        ("--managed-daemon",),
        ("--analytics-default-enabled", "--managed-daemon"),
        ("--managed-daemon", "--analytics-default-enabled"),
    ],
)
def test_shared_daemon_hook_uses_verified_session_cwd_and_fixed_native_endpoint(
    startup, monkeypatch, different_cwd, flags, source_hint
):
    from git_harness.harnesses.codex import owned

    request = startup.request
    startup.meta["source"] = source_hint
    startup.rollout.write_text(json.dumps({"type": "session_meta", "payload": startup.meta}) + "\n")
    startup.parent.cmdline = lambda: [
        str(startup.executable),
        "app-server",
        "--listen",
        "unix://",
        *flags,
    ]
    if different_cwd:
        startup.parent.cwd = lambda: str(request.launch_directory.parent)
    calls = []
    monkeypatch.setattr(owned, "server", lambda *args: calls.append(args))
    native = bridge.discover_start(request).session
    expected = (
        Path(startup.environment["CODEX_HOME"]) / "app-server-control/app-server-control.sock"
    )
    assert native.endpoints == {"socket": str(expected)}
    assert (
        native.history_path == startup.rollout
        and native.launch_directory == request.launch_directory
    )
    assert calls[0][0] == native.owner.process and calls[0][1] == expected
    assert calls[0][2] == request.launch_directory
    target = Target(request.launch_directory / ".harness/agent.json", request.launch_directory)
    bridge.register_start(request)
    assert read_registration(target)["codex"]["socket"] == str(expected)


def test_shared_daemon_hook_cannot_publish_without_actual_protected_endpoint(startup, monkeypatch):
    from git_harness.harnesses.codex import api, owned

    startup.parent.cmdline = lambda: [str(startup.executable), "app-server", "--listen", "unix://"]

    def unavailable(*args):
        raise api.APIError("native endpoint identity differs")

    monkeypatch.setattr(owned, "server", unavailable)
    with pytest.raises(GitHarnessError):
        bridge.register_start(startup.request)
    assert not (startup.request.launch_directory / ".harness").exists()


def test_shared_hook_native_entry_alias_is_resolved_in_actual_daemon_cwd(startup, monkeypatch):
    from git_harness.harnesses.codex import owned

    parent_cwd = startup.request.launch_directory.parent
    (parent_cwd / "native-alias").symlink_to(startup.executable)
    startup.parent.cwd = lambda: str(parent_cwd)
    startup.parent.cmdline = lambda: ["./native-alias", "app-server", "--listen", "unix://"]
    monkeypatch.setattr(owned, "server", lambda *args: None)
    actual = bridge.discover_start(startup.request).session
    assert actual.session_id == startup.request.hook_payload["session_id"]
    assert actual.launch_directory != parent_cwd and "socket" in actual.endpoints


def test_shared_backend_pid_cannot_replace_another_live_sid_in_selected_target(
    startup, monkeypatch
):
    from git_harness.harnesses.codex import owned

    startup.parent.cmdline = lambda: [str(startup.executable), "app-server", "--listen", "unix://"]
    monkeypatch.setattr(owned, "server", lambda *args: None)
    original = bridge.register_start(startup.request)
    selected = startup.request.launch_directory / ".harness/agent.json"
    before = selected.read_bytes()
    other = str(uuid4())
    meta = {**startup.meta, "id": other, "session_id": other}
    path = startup.rollout.with_name(
        startup.rollout.name.replace(startup.request.hook_payload["session_id"], other)
    )
    path.write_text(json.dumps({"type": "session_meta", "payload": meta}) + "\n")
    payload = {**startup.request.hook_payload, "session_id": other, "transcript_path": str(path)}
    other_request = replace(startup.request, hook_payload=payload)
    assert bridge.discover_start(other_request).session.session_id == other
    with pytest.raises(GitHarnessError):
        bridge.register_start(other_request)
    assert selected.read_bytes() == before
    assert json.loads(before)["agent_id"] == original["agent_id"]

    # Explicit selection, unlike a callback, can choose the second root.
    import git_harness.session as core

    target = Target(selected, startup.request.launch_directory)
    actual = bridge.discover_start(other_request).session
    chosen = core.register(target, actual, Adapter(), 1)
    assert bridge.register_start(other_request) == chosen
    assert not (target.runtime_directory / "owners.json").exists()


def test_shared_callback_cannot_overwrite_selection_changed_before_commit(startup, monkeypatch):
    import git_harness.session as core
    from git_harness.harnesses.codex import owned

    startup.parent.cmdline = lambda: [str(startup.executable), "app-server", "--listen", "unix://"]
    monkeypatch.setattr(owned, "server", lambda *args: None)
    bridge.register_start(startup.request)
    target = Target(
        startup.request.launch_directory / ".harness/agent.json", startup.request.launch_directory
    )
    native = bridge.discover_start(startup.request).session
    successor = replace(native, session_id=str(uuid4()), history_context=None, history_path=None)
    published = []
    register = bridge.register

    def changed(*args, **kwargs):
        published.append(core.register(target, successor, Adapter(), 1))
        return register(*args, **kwargs)

    monkeypatch.setattr(bridge, "register", changed)
    with pytest.raises(GitHarnessError, match="changed before publication"):
        bridge.register_start(startup.request)
    assert read_registration(target) == published[0]
    assert read_registration(target)["codex"]["session_id"] == successor.session_id


@pytest.mark.parametrize(
    "tail",
    [
        ("--unknown",),
        ("--managed-daemon", "--managed-daemon"),
        ("--analytics-default-enabled", "--analytics-default-enabled"),
        ("--managed-daemon=false",),
        ("--analytics-default-enabled=true",),
        ("--managed-daemon", "false"),
        ("resume",),
        ("--listen", "unix://"),
    ],
)
def test_shared_mode_rejects_unknown_duplicate_or_value_bearing_options(startup, tail):
    startup.parent.cmdline = lambda: [
        str(startup.executable),
        "app-server",
        "--listen",
        "unix://",
        *tail,
    ]
    assert not bridge.shared_mode(startup.parent.cmdline())
    with pytest.raises(GitHarnessError):
        bridge.register_start(startup.request)
    assert not (startup.request.launch_directory / ".harness").exists()


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", str(uuid4())),
        ("session_id", str(uuid4())),
        ("cwd", "/different"),
        ("thread_source", "subagent"),
        ("history_base", "other"),
    ],
)
def test_shared_metadata_hint_does_not_relax_sid_root_or_user_identity(
    startup, monkeypatch, field, value
):
    from git_harness.harnesses.codex import owned

    startup.parent.cmdline = lambda: [str(startup.executable), "app-server", "--listen", "unix://"]
    startup.meta.update(source="vscode", **{field: value})
    startup.rollout.write_text(json.dumps({"type": "session_meta", "payload": startup.meta}) + "\n")
    monkeypatch.setattr(owned, "server", lambda *args: None)
    with pytest.raises(GitHarnessError):
        bridge.register_start(startup.request)
    assert not (startup.request.launch_directory / ".harness").exists()


@pytest.mark.parametrize("state", ["current", "absent", "dead", "alias", "wrong-cwd"])
def test_first_provider_root_comes_from_actual_core_registration(startup, monkeypatch, state):
    from git_harness.harnesses.codex import owned
    from tests.native.codex import capsule

    startup.parent.cmdline = lambda: [str(startup.executable), "app-server", "--listen", "unix://"]
    startup.meta["source"] = "vscode"
    startup.rollout.write_text(json.dumps({"type": "session_meta", "payload": startup.meta}) + "\n")
    monkeypatch.setattr(owned, "server", lambda *args: None)
    target = Target(
        startup.request.launch_directory / ".harness/agent.json", startup.request.launch_directory
    )
    if state != "absent":
        data = bridge.register_start(startup.request)
    if state == "alias":
        alias = startup.request.launch_directory.parent / "work-alias"
        alias.symlink_to(startup.request.launch_directory, target_is_directory=True)
        target = Target(alias / ".harness/agent.json", alias)
    elif state == "wrong-cwd":
        target = Target(target.path, startup.request.launch_directory.parent)
    observed = bridge.discover_start(startup.request).session
    from dataclasses import replace

    from git_harness.errors import ExitCode

    def current(target, *args, **kwargs):
        if state == "dead":
            raise GitHarnessError(
                "owner_unavailable",
                "synthetic ended Native",
                ExitCode.UNAVAILABLE,
            )
        return replace(observed, owner=replace(observed.owner, agent_id=data["agent_id"]))

    monkeypatch.setattr(capsule, "current_session", current)
    if state not in {"current", "alias"}:
        with pytest.raises((GitHarnessError, AssertionError, OSError)):
            capsule.ordinary_registered_root(target)
    else:
        root = capsule.ordinary_registered_root(target)
        assert root["sid"] == startup.request.hook_payload["session_id"]
        assert root["sid"] != data["agent_id"]
        assert root["target"] == str(target.path.resolve()) and root["cwd"] == str(
            target.launch_directory.resolve()
        )


@pytest.mark.parametrize("title_first", [True, False])
def test_ordinary_provider_alias_keeps_actual_main_with_auxiliary_ordering(
    startup, monkeypatch, title_first
):
    import ast
    import hashlib
    import threading
    from dataclasses import replace

    from git_harness.harnesses.codex import owned
    from tests.native.codex import capsule, protocol
    from tests.support.offline_provider import Step

    startup.parent.cmdline = lambda: [str(startup.executable), "app-server", "--listen", "unix://"]
    startup.meta["source"] = "vscode"
    startup.rollout.write_text(json.dumps({"type": "session_meta", "payload": startup.meta}) + "\n")
    monkeypatch.setattr(owned, "server", lambda *args: None)
    data = bridge.register_start(startup.request)
    observed = bridge.discover_start(startup.request).session
    captured = replace(observed, owner=replace(observed.owner, agent_id=data["agent_id"]))
    monkeypatch.setattr(capsule, "current_session", lambda *args, **kwargs: captured)
    alias = startup.request.launch_directory.parent / "callback-work-alias"
    alias.symlink_to(startup.request.launch_directory, target_is_directory=True)
    output = startup.request.launch_directory / "provider-evidence"
    output.mkdir()
    canonical = data["codex"]["session_id"]

    def body(title):
        sid = str(uuid4()) if title else canonical
        metadata = dict(thread_id=sid, session_id=sid, turn_id="fixture-turn")
        turn = {
            **metadata,
            "request_kind": "turn",
            "thread_source": "thread_title" if title else "user",
        }
        value = dict(
            model="fixture-model",
            stream=True,
            client_metadata={**metadata, "x-codex-turn-metadata": json.dumps(turn)},
            input=[
                dict(
                    type="message",
                    role="user",
                    content=[
                        dict(
                            type="input_text",
                            text=(protocol.TITLE_PREFIX if title else "") + "TASK011_CORE_IDLE",
                        )
                    ],
                )
            ],
        )
        if title:
            value["text"] = protocol.TITLE_FORMAT
        return value

    tree = ast.parse(Path(capsule.__file__).read_text())
    callback = next(
        n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "response"
    )
    state = {"main": [], "title": [], "unknown": []}
    scope = dict(
        out=output,
        json=json,
        comparison=False,
        ordinary=True,
        ordinary_registered_root=capsule.ordinary_registered_root,
        Target=Target,
        workspace=SimpleNamespace(work=alias),
        env={"GIT_HARNESS_DIR": ".harness", "GIT_HARNESS_FILE": "agent.json"},
        protocol={"recognize": protocol.recognize},
        state=state,
        state_lock=threading.Lock(),
        hashlib=hashlib,
        replace=replace,
        original_responses=lambda *a: "auxiliary",
        comparison_response=lambda *a: "main",
    )
    exec(
        compile(ast.Module(body=[callback], type_ignores=[]), "<actual ordinary provider>", "exec"),
        scope,
    )
    rejected = []
    server = SimpleNamespace(path="/v1/responses", reject=lambda *a: rejected.append(a))
    for index, title in enumerate((title_first, not title_first), 1):
        assert scope["response"](server, body(title), Step(), index) == (
            "auxiliary" if title else "main"
        )
    assert not rejected and not state["unknown"]
    assert len(state["main"]) == len(state["title"]) == 1
    assert state["main"][0]["sid"] == canonical and state["title"][0]["sid"] != canonical
    wrong = body(False)
    claimed = str(uuid4())
    wrong["client_metadata"].update(thread_id=claimed, session_id=claimed)
    turn = json.loads(wrong["client_metadata"]["x-codex-turn-metadata"])
    turn.update(thread_id=claimed, session_id=claimed)
    wrong["client_metadata"]["x-codex-turn-metadata"] = json.dumps(turn)
    assert scope["response"](server, wrong, Step(), 3) is None
    assert rejected == [(422, "unrecognized_or_excess_fixture_request")]
    assert state["unknown"][0]["stage"] == "recognition"
    assert read_registration(Target(alias / ".harness/agent.json", alias)) == data


def test_embedded_hook_rediscovers_tmux_on_each_current_registration(startup, monkeypatch):
    from git_harness.tmux import TmuxTransport

    calls = []

    def discover(self, native, environment, timeout):
        assert native.owner.process.pid == startup.parent.pid
        assert environment["TMUX_PANE"] == "%7"
        calls.append(native)
        return (
            {"tmux_pane_id": "%7", "tmux_socket": "/private/verified.sock"}
            if len(calls) == 1
            else {}
        )

    startup.environment["TMUX_PANE"] = "%7"
    monkeypatch.setattr(TmuxTransport, "discover_current", discover)
    first = bridge.register_start(startup.request)
    second = bridge.register_start(startup.request)
    assert first["tmux"]["pane_id"] == "%7" and "tmux" not in second
    assert first["agent_id"] == second["agent_id"]
