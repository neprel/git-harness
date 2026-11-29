"""Source/fake preflight only: Python PTYs, never Node/Pi/SDK/model execution."""

import ast
import contextlib
import hashlib
import importlib
import importlib.util
import json
import os
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.cli import build_parser


@pytest.mark.parametrize("wrong_sid", [False, True])
def test_restored_B_uses_actual_checkpoint_cwd_without_borrowing_A(wrong_sid, tmp_path):
    from git_harness.history import HistoryConflict

    probe = Path(__file__).parent
    result = probe / "remaining-b-native-result"
    former = json.loads((result / "controller.json").read_text())["former"]
    index = json.loads((result / "project-final/selected/history/index.json").read_text())
    checkpoint = next(
        value for value in index["sessions"].values() if value["import_id"] is not None
    )
    sid = checkpoint["source"]["session_id"]
    context = checkpoint["history_context"]
    assert json.loads(context)["launch_directory"] != former["launch_directory"]
    # Only this in-memory test copy is rebased: macOS /tmp is a symlink.
    synthetic = json.loads(context)
    for name in ("launch_directory", "agent_directory", "session_directory", "session_file"):
        synthetic[name] = str(tmp_path.resolve() / Path(synthetic[name]).relative_to("/tmp"))
    context = json.dumps(synthetic)
    if wrong_sid:
        with pytest.raises(HistoryConflict):
            driver_b_identity(former["session_id"], context)
        return
    receiving, prefix = driver_b_identity(sid, context)
    assert receiving.session_id == sid
    assert str(receiving.launch_directory) == json.loads(context)["launch_directory"]
    assert receiving.history_context == context
    assert not receiving.endpoints
    assert receiving.owner is receiving.invocation is receiving.enrollment is None
    assert str(prefix) == json.loads(context)["session_file"]


def driver_b_identity(sid, context):
    from git_harness.harnesses.pi import read_context
    from git_harness.session import NativeSession

    tree = ast.parse(Path(__file__).with_name("remaining-b-controller.py").read_text())
    body = next(node.body for node in tree.body if isinstance(node, ast.Try))
    assignments = [
        node
        for node in body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id in {"origin_b", "bare_b", "prefix_path"}
            for target in node.targets
        )
    ]
    assert len(assignments) == 3
    namespace = dict(
        globals(),
        NativeSession=NativeSession,
        read_context=read_context,
        sid_b=sid,
        checkpoint_b=SimpleNamespace(history_context=context),
    )
    code = compile(ast.Module(body=assignments, type_ignores=[]), "restored-B-identity", "exec")
    exec(code, namespace)
    return namespace["bare_b"], namespace["prefix_path"]


@pytest.fixture
def core_scope(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "works"))
    from tests.support.workspace import Processes, Workspace
    from tests.unit.test_pi_managed import scope

    workspace = Workspace(tmp_path.resolve())
    processes = Processes(workspace)
    try:
        yield scope.__wrapped__(workspace, monkeypatch), workspace, processes
    finally:
        processes.close()


@pytest.mark.parametrize("registered_turn", [False, True])
def test_actual_core_explicit_file_restore_distinct_cwd_exercises_driver(
    core_scope, monkeypatch, registered_turn
):
    from dataclasses import replace

    import psutil

    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.pi import read_context
    from git_harness.history import (
        HistoryConflict,
        HistoryStore,
        SourceIdentity,
        SyncRequest,
        synchronize,
    )
    from git_harness.processes import ProcessIdentity
    from git_harness.session import Target, local_boot, register

    scope, workspace, processes = core_scope
    session, value, file, calls = scope
    monkeypatch.chdir(workspace.work)
    for key, value_env in workspace.environment.items():
        monkeypatch.setenv(key, value_env)
    selected = workspace.work / "selected"
    selected.mkdir()
    target = Target(selected / "agent.json", workspace.work)
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(30)"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=identity))
    session = replace(
        session, history_context=read_context.with_backend(session, identity, local_boot())
    )
    value["pid"] = child.pid
    adapter = HARNESSES["pi"]
    register(target, session, adapter, 2)
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    child.terminate()
    child.wait(timeout=2)
    file.rename(file.with_suffix(".preserved"))
    observed = len(calls)
    command = ["sync", "--harness", "pi", "--target", str(target.path), "--timeout", "5s"]
    assert main(command) == 0
    snapshot = store.snapshot()
    checkpoint = next(v for v in snapshot.sessions.values() if v.import_id is not None)
    sid = checkpoint.source.session_id
    assert sid != session.session_id
    receiving, prefix = driver_b_identity(sid, checkpoint.history_context)
    assert receiving.launch_directory == selected != session.launch_directory
    assert prefix.is_file()
    with pytest.raises(HistoryConflict):
        read_context.decode(
            replace(session, session_id=sid, history_context=checkpoint.history_context)
        )
    index = store.index_path.read_bytes()
    assert main(command) == 0
    assert store.index_path.read_bytes() == index
    assert store.snapshot().sessions[SourceIdentity("pi", sid).key] == checkpoint
    assert len(calls) == observed
    if not registered_turn:
        return
    # Simulate only SDK replies/native file records, then use actual Core register
    # and sync. The original A backend and checkpoint stay unchanged.
    receiving = replace(
        receiving,
        endpoints=scope[0].endpoints,
        owner=replace(scope[0].owner, runtime_id="pi:" + sid),
    )
    leaf = checkpoint.cursor.branch_head
    with prefix.open("ab") as stream:
        for ident, role, text in [
            ("bbbb0001", "user", "restored new turn"),
            ("bbbb0002", "assistant", "restored reply"),
        ]:
            record = {
                "type": "message",
                "id": ident,
                "parentId": leaf,
                "timestamp": "2026-01-02T00:00:00.000Z",
                "message": {
                    "role": role,
                    "content": [{"type": "text", "text": text}],
                    "timestamp": 1767312000000,
                },
            }
            if role == "assistant":
                record["message"].update(
                    stopReason="stop", api="openai-completions", provider="mock", model="mock"
                )
            stream.write(json.dumps(record).encode() + b"\n")
            leaf = ident
    value.update(
        session_id=sid,
        pid=receiving.owner.process.pid,
        launch_directory=str(receiving.launch_directory),
        agent_directory=str(read_context.decode(receiving)["agent_directory"]),
        session_directory=str(prefix.parent),
        session_file=str(prefix),
        leaf_id=leaf,
    )
    register(target, receiving, adapter, 2)
    observed_origins = []
    actual_decode = read_context.decode

    def traced_decode(native):
        context = json.loads(native.history_context)
        observed_origins.append(
            (native.session_id, str(native.launch_directory), context["launch_directory"])
        )
        return actual_decode(native)

    monkeypatch.setattr(read_context, "decode", traced_decode)
    assert main(command) == 0, observed_origins
    settled = store.snapshot()
    assert settled.events[: len(snapshot.events)] == snapshot.events
    assert [event.content.text for event in settled.events[len(snapshot.events) :]] == [
        "restored new turn",
        "restored reply",
    ]
    assert settled.source == SourceIdentity("pi", sid)


@pytest.fixture
def view_class(tmp_path):
    path = Path(__file__).with_name("remaining-b-controller.py")
    parsed = ast.parse(path.read_text())
    view = next(
        node for node in parsed.body if isinstance(node, ast.ClassDef) and node.name == "View"
    )
    namespace = dict(
        globals(),
        OUT=tmp_path,
        env=dict(os.environ),
        suppress=contextlib.suppress,
        deadline=time.monotonic() + 15,
        cleanup_deadline=None,
        report={"actions": [], "views": [], "forced_kill": False},
    )
    namespace.update(
        {
            name: importlib.import_module(name)
            for name in (
                "errno",
                "fcntl",
                "json",
                "pty",
                "re",
                "select",
                "signal",
                "struct",
                "termios",
            )
        }
    )
    # Execute only the View class, not the native objective's top-level body.
    helpers = [
        node
        for node in parsed.body
        if isinstance(node, ast.FunctionDef) and node.name in {"phase_end", "budget", "ended_timer"}
    ]
    exec(compile(ast.Module(body=[*helpers, view], type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def test_private_python_pty_normal_quit_uses_separate_submission(view_class):
    fixture = "print('READY',flush=True); assert input() == '/quit'"
    view = view_class["View"]("fake", [sys.executable, "-I", "-c", fixture])
    try:
        view.wait(lambda: b"READY" in view.output, seconds=3)
        view.quit()
    finally:
        view.close()
    assert view.record["normal_exit"] and view.record["exit"] == 0
    assert not view_class["report"]["forced_kill"]
    assert (view_class["OUT"] / "fake-tui.bin").is_file()


def test_owned_python_pty_failed_case_is_reaped_and_marked_failed(view_class):
    view = view_class["View"](
        "fake", [sys.executable, "-I", "-c", "import time;print('READY',flush=True);time.sleep(30)"]
    )
    view.wait(lambda: b"READY" in view.output, seconds=3)
    view.close()
    assert view_class["report"]["forced_kill"]
    assert view.record["exit"] != 0 and not view.record["normal_exit"]
    with pytest.raises(ChildProcessError):
        os.waitpid(view.pid, os.WNOHANG)


@pytest.mark.parametrize(
    "arguments",
    [
        ["message", "TASK014_INSTALLED_SEED 世界\nsecond line"],
        ["message", "TASK014_RESTORED_NEW_TURN"],
        ["sync", "--json"],
        ["sync", "--harness", "pi", "--json"],
        ["timer", "--every", "3600s", "--background", "--name", "native-reload-preservation"],
        ["run", "--harness", "pi"],
    ],
)
def test_controller_commands_match_actual_common_parser(arguments):
    parsed = build_parser().parse_args(
        [*arguments, "--target", "/tmp/fixture/agent.json", "--timeout", "5s"]
    )
    assert parsed.target == "/tmp/fixture/agent.json" and parsed.timeout == 5


def test_all_exact_scripts_compile_without_executing_native_entrypoints():
    for name in (
        "remaining-b-controller.py",
        "remaining-b-native.py",
        "run-remaining-b-native.py",
    ):
        path = Path(__file__).with_name(name)
        compile(path.read_text(), str(path), "exec")


@pytest.mark.parametrize("tamper, primary_timeout", [(False, False), (False, True), (True, False)])
def test_launcher_removes_owned_container_after_evidence_export_timeout(
    tmp_path, monkeypatch, tamper, primary_timeout
):
    source = Path(__file__).with_name("run-remaining-b-native.py")
    spec = importlib.util.spec_from_file_location("fixture_native_launcher", source)
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    work = tmp_path / "works"
    artifacts = work / "dist/task014-startup-parent"
    artifacts.mkdir(parents=True)
    (artifacts / "fixture.whl").write_bytes(b"not installed: fake Docker transport")
    (work / "pyproject.toml").write_text("fixture")
    fixture_archive = work / "dist/task014-remaining-b-fixture/source-A.tar"
    fixture_archive.parent.mkdir(parents=True)
    fixture_archive.write_bytes(b"fake archive, not extracted by fake Docker")
    probe = tmp_path / "probes/TASK-014"
    probe.mkdir(parents=True)
    for name in ("remaining-b-controller.py", "remaining-b-native.py"):
        (probe / name).write_text("not executed")
    (probe / source.name).write_bytes(source.read_bytes())
    frozen = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in probe.iterdir()}
    frozen["source-A.tar"] = hashlib.sha256(fixture_archive.read_bytes()).hexdigest()
    frozen["fixture.whl"] = hashlib.sha256((artifacts / "fixture.whl").read_bytes()).hexdigest()
    (probe / "remaining-b-preflight-hashes.json").write_text(json.dumps(frozen))
    calls = []

    def fake_run(argv, **options):
        calls.append(argv)
        if argv[:2] == ["docker", "create"]:
            output = "owned-fixture-container\n"
        elif argv[:2] == ["docker", "inspect"]:
            output = json.dumps([{"Mounts": [], "HostConfig": {"NetworkMode": "none"}}])
        elif "/tmp/remaining-b-native.py" in argv and primary_timeout:
            raise subprocess.TimeoutExpired(argv, 180, output=b"primary-out", stderr=b"primary-err")
        elif argv[:2] == ["docker", "cp"] and ":/evidence/." in argv[2]:
            raise subprocess.TimeoutExpired(argv, 30, output=b"partial-out", stderr=b"partial-err")
        else:
            output = ""
        return subprocess.CompletedProcess(argv, 0, output, "")

    monkeypatch.chdir(work)
    monkeypatch.setattr(sys, "argv", [str(source), "fake-result", "--execute"])
    monkeypatch.setattr(
        launcher.subprocess, "check_output", lambda *args, **kwargs: "works/pyproject.toml\n"
    )
    monkeypatch.setattr(launcher.subprocess, "run", fake_run)
    if tamper:
        (probe / "remaining-b-controller.py").write_text("changed after frozen hash")
        with pytest.raises(AssertionError):
            launcher.main()
        assert not calls
        return
    assert launcher.main() == 1  # An export timeout cannot produce acceptance.
    report = json.loads((probe / "fake-result/driver.json").read_text())
    assert report["container_removed"] and "evidence_export_error" in report
    assert ["docker", "rm", "--force", "owned-fixture-container"] in calls
    timeouts = [
        entry
        for entry in json.loads((probe / "fake-result/commands.json").read_text())
        if "timeout" in entry
    ]
    assert len(timeouts) == (2 if primary_timeout else 1)
    if primary_timeout:
        assert "/tmp/remaining-b-native.py" in report["error"]
        first = timeouts[0]["partial_ordinal"]
        assert (probe / f"fake-result/timeout-{first}.stdout").read_text() == "primary-out"
        assert (probe / f"fake-result/timeout-{first}.stderr").read_text() == "primary-err"
    ordinal = timeouts[-1]["partial_ordinal"]
    assert (probe / f"fake-result/timeout-{ordinal}.stdout").read_text() == "partial-out"
    assert (probe / f"fake-result/timeout-{ordinal}.stderr").read_text() == "partial-err"


@pytest.fixture
def native_checks():
    path = Path(__file__).with_name("remaining-b-native.py")
    parsed = ast.parse(path.read_text())
    names = {"digest", "conversation", "verify_main", "attest_install", "copy_fixture"}
    functions = [
        node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    namespace = dict(globals(), shutil=importlib.import_module("shutil"))
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def main_body(sequence):
    messages = [
        ("user", "TASK014_INSTALLED_SEED 世界\nsecond line"),
        ("assistant", "TASK014_INSTALLED_REPLY_1"),
        ("user", "/gh-literal TASK014_INSTALLED_FOLLOWUP"),
        ("assistant", "TASK014_INSTALLED_REPLY_2"),
        ("user", "TASK014_RESTORED_NEW_TURN"),
    ]
    return {
        "model": "test",
        "stream": True,
        "messages": [
            {"role": role, "content": text} for role, text in messages[: 2 * sequence - 1]
        ],
    }


@pytest.mark.parametrize("sequence", [1, 2, 3])
@pytest.mark.parametrize("parts", [False, True])
def test_exact_ordered_main_payload_and_documented_text_forms(native_checks, sequence, parts):
    body = main_body(sequence)
    if parts:
        for message in body["messages"]:
            text = message["content"]
            message["content"] = [
                {"type": "text", "text": text[:5]},
                {"type": "text", "text": text[5:]},
            ]
    native_checks["verify_main"](body, sequence)


@pytest.mark.parametrize(
    "change",
    [
        "reverse",
        "one-user-substrings",
        "wrong-role",
        "newline",
        "aux-model",
        "duplicate",
        "extra-message",
    ],
)
def test_wrong_order_roles_payload_and_aux_do_not_pass_receiving_oracle(native_checks, change):
    body = main_body(3)
    if change == "reverse":
        body["messages"].reverse()
    elif change == "one-user-substrings":
        body["messages"] = [
            {
                "role": "user",
                "content": " ".join(message["content"] for message in reversed(body["messages"])),
            }
        ]
    elif change == "wrong-role":
        body["messages"][1]["role"] = "user"
    elif change == "newline":
        body["messages"][0]["content"] = body["messages"][0]["content"].replace("\n", " ")
    elif change == "aux-model":
        body["model"] = "title-aux"
    elif change == "duplicate":
        body = main_body(1)
    else:
        body["messages"].append({"role": "user", "content": "extra request"})
    with pytest.raises(AssertionError):
        native_checks["verify_main"](body, 3)


def test_wrong_main_is_rejected_before_any_fixed_response(native_checks, tmp_path):
    path = Path(__file__).with_name("remaining-b-native.py")
    parsed = ast.parse(path.read_text())
    function = next(
        node
        for node in ast.walk(parsed)
        if isinstance(node, ast.FunctionDef) and node.name == "fixed_chat"
    )
    fixed = []
    rejected = []
    namespace = dict(
        native_checks, OUT=tmp_path, report={}, original_chat=lambda *args: fixed.append(args)
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    handler = SimpleNamespace(
        path="/v1/chat/completions", reject=lambda *args: rejected.append(args)
    )
    namespace["fixed_chat"](handler, main_body(1), None, 1)
    assert rejected and not fixed
    namespace["fixed_chat"](handler, main_body(3), None, 1)
    assert len(fixed) == 1


@pytest.fixture
def installed_fixture(native_checks, tmp_path, monkeypatch):
    from importlib import metadata

    source = Path(__file__).parents[2] / "works/dist/task014-startup-parent"
    wheel = next(source.glob("*.whl"))
    site = tmp_path / "site-packages"
    with zipfile.ZipFile(wheel) as archive:
        archive.extractall(site)
    dist = SimpleNamespace(version="1.0.0", locate_file=lambda name: site / name)
    monkeypatch.setattr(metadata, "distribution", lambda name: dist)
    for name, module in list(sys.modules.items()):
        if (name == "git_harness" or name.startswith("git_harness.")) and getattr(
            module, "__file__", None
        ):
            relative = name.replace(".", "/")
            file = site / (relative + ".py")
            if not file.exists():
                file = site / relative / "__init__.py"
            monkeypatch.setattr(module, "__file__", str(file))
    return wheel, site, dist


def test_actual_wheel_all91_runtime_bytes_and_installed_origin_are_attested(
    native_checks, installed_fixture
):
    wheel, _, _ = installed_fixture
    result = native_checks["attest_install"](wheel, hashlib.sha256(wheel.read_bytes()).hexdigest())
    assert len(result["runtime_files"]) == 91 and "site-packages" in result["origin"]


@pytest.mark.parametrize(
    "change", ["runtime-bytes", "source-origin", "wheel-hash", "metadata-version"]
)
def test_wrong_runtime_or_source_origin_cannot_reach_native_start(
    native_checks, installed_fixture, monkeypatch, change
):
    import git_harness

    wheel, site, dist = installed_fixture
    expected = hashlib.sha256(wheel.read_bytes()).hexdigest()
    if change == "runtime-bytes":
        (site / "git_harness/harnesses/pi/extension.ts").write_text("different installed resource")
    elif change == "source-origin":
        monkeypatch.setattr(git_harness, "__file__", "/source/git_harness/__init__.py")
    elif change == "wheel-hash":
        expected = "0" * 64
    else:
        dist.version = "0.1.0"
    with pytest.raises(AssertionError):
        native_checks["attest_install"](wheel, expected)


def test_unreaped_owned_pty_never_uses_blocking_wait(view_class):
    ticks = iter(index / 4 for index in range(100))
    view_class.update(
        time=SimpleNamespace(monotonic=lambda: next(ticks), sleep=lambda _: None), deadline=100
    )
    waits = []
    view_class["os"] = SimpleNamespace(
        killpg=lambda *args: None,
        waitpid=lambda pid, flags: waits.append((pid, flags)) or (0, 0),
        WNOHANG=os.WNOHANG,
        close=os.close,
    )
    view = view_class["View"].__new__(view_class["View"])
    view.name, view.pid, view.status = "unreaped", 12345, None
    view.master = os.open(os.devnull, os.O_WRONLY)
    view.output, view.record = bytearray(b"partial TTY"), {"normal_exit": False}
    view.close()
    assert waits and all(flags == os.WNOHANG for _, flags in waits)
    assert view.record["unreaped"] and view.record["exit"] is None
    assert view_class["report"]["forced_kill"]
    assert (view_class["OUT"] / "unreaped-tui.bin").read_bytes() == b"partial TTY"


def test_one_view_cleanup_error_does_not_skip_other_view_or_partial_report(tmp_path):
    path = Path(__file__).with_name("remaining-b-controller.py")
    tree = ast.parse(path.read_text())
    final = next(node.finalbody for node in tree.body if isinstance(node, ast.Try))
    healthy = SimpleNamespace(record={}, close=lambda: healthy.record.update(closed=True))

    def fail():
        raise OSError("fixture TTY export failure")

    broken = SimpleNamespace(record={}, close=fail)
    namespace = dict(globals(), views=[healthy, broken], report={"result": "passed"}, OUT=tmp_path)
    exec(compile(ast.Module(body=final, type_ignores=[]), str(path), "exec"), namespace)
    assert healthy.record["closed"] and "cleanup_error" in broken.record
    assert json.loads((tmp_path / "controller.json").read_text())["result"] == "failed"


@pytest.mark.parametrize("change", [None, "prefix", "order", "suffix-source", "source"])
def test_canonical_values_order_and_exact_new_suffix_source_are_required(change):
    from dataclasses import replace

    from git_harness.history import (
        EventKind,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
        SourceIdentity,
    )

    tree = ast.parse(Path(__file__).with_name("remaining-b-controller.py").read_text())
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "verify_history"
    )
    namespace = dict(
        globals(),
        EventKind=EventKind,
        SourceIdentity=SourceIdentity,
        NEW="TASK014_RESTORED_NEW_TURN",
    )
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "canonical-oracle", "exec"), namespace
    )
    prefix = PortableEvent(
        "old", Provenance("pi", "A", 0), EventKind.MESSAGE, MessageContent("preserved"), Role.USER
    )
    user = PortableEvent(
        "new",
        Provenance("pi", "B", 0),
        EventKind.MESSAGE,
        MessageContent("TASK014_RESTORED_NEW_TURN"),
        Role.USER,
    )
    assistant = PortableEvent(
        "reply",
        Provenance("pi", "B", 1),
        EventKind.MESSAGE,
        MessageContent("TASK014_INSTALLED_REPLY_3"),
        Role.ASSISTANT,
    )
    before = SimpleNamespace(events=(prefix,))
    after = SimpleNamespace(events=(prefix, user, assistant), source=SourceIdentity("pi", "B"))
    if change == "prefix":
        after.events = (replace(prefix, content=MessageContent("changed")), user, assistant)
    elif change == "order":
        after.events = (prefix, assistant, user)
    elif change == "suffix-source":
        after.events = (prefix, replace(user, provenance=Provenance("pi", "other", 0)), assistant)
    elif change == "source":
        after.source = SourceIdentity("pi", "A")
    if change:
        with pytest.raises(AssertionError):
            namespace["verify_history"](before, after, "B")
    else:
        namespace["verify_history"](before, after, "B")


def test_reap_error_still_exports_partial_tty_and_closes_descriptor(view_class):
    def failed_wait(*args):
        raise ChildProcessError("fixture reap failure")

    view_class["os"] = SimpleNamespace(
        killpg=lambda *args: None, waitpid=failed_wait, WNOHANG=os.WNOHANG, close=os.close
    )
    view = view_class["View"].__new__(view_class["View"])
    view.name, view.pid, view.status = "reap-error", 12345, None
    view.master = os.open(os.devnull, os.O_WRONLY)
    view.output, view.record = bytearray(b"partial before failure"), {"normal_exit": False}
    with pytest.raises(ChildProcessError):
        view.close()
    assert (view_class["OUT"] / "reap-error-tui.bin").read_bytes() == b"partial before failure"
    with pytest.raises(OSError):
        os.fstat(view.master)


def test_quit_waits_for_observed_new_echo_beyond_old_fixed_delay(view_class):
    fixture = """import os,termios,time
attrs=termios.tcgetattr(0)
attrs[3] &= ~(termios.ECHO|termios.ICANON)
termios.tcsetattr(0,termios.TCSANOW,attrs)
print('READY',flush=True)
data=b''
while len(data)<5:data+=os.read(0,5-len(data))
assert data==b'/quit'
time.sleep(.7)
print('/quit',flush=True)
assert os.read(0,1)==b'\\n'
"""
    view = view_class["View"]("delayed", [sys.executable, "-I", "-c", fixture])
    try:
        view.wait(lambda: b"READY" in view.output, seconds=3)
        view.quit()
    finally:
        view.close()
    assert view.record["normal_exit"] and not view_class["report"]["forced_kill"]


def test_unknown_typed_input_gets_no_enter_or_cleanup_retyping(view_class):
    fixture = """import os,termios,time
attrs=termios.tcgetattr(0)
attrs[3] &= ~(termios.ECHO|termios.ICANON)
termios.tcsetattr(0,termios.TCSANOW,attrs)
print('READY',flush=True)
os.read(0,5)
time.sleep(30)
"""
    view = view_class["View"]("no-echo", [sys.executable, "-I", "-c", fixture])
    view.wait(lambda: b"READY" in view.output, seconds=3)
    view_class["deadline"] = time.monotonic() + 0.2
    try:
        with pytest.raises((AssertionError, TimeoutError)):
            view.command("/quit")
    finally:
        view_class["cleanup_deadline"] = time.monotonic() + 3
        view.close()
    assert view.record["input_uncertain"]
    assert not any(action.get("native-command") for action in view_class["report"]["actions"])
    assert view_class["report"]["forced_kill"] and not view.record["normal_exit"]


@pytest.mark.parametrize("tamper", [False, True])
def test_qualified_A_fixture_copies_exact_metadata_and_native_bytes(
    native_checks, tmp_path, tamper
):
    archive = Path(__file__).parents[2] / "works/dist/task014-remaining-b-fixture/source-A.tar"
    fixture = tmp_path / "fixture"
    fixture.mkdir()
    with tarfile.open(archive) as source:
        source.extractall(fixture, filter="data")
    manifest = json.loads((fixture / "source-files.json").read_text())
    metadata = fixture / "project-final/selected/agent.json"
    if tamper:
        metadata.write_bytes(metadata.read_bytes() + b" ")
        with pytest.raises(AssertionError):
            native_checks["copy_fixture"](
                fixture, tmp_path / "work", tmp_path / "profile", manifest
            )
    else:
        copied = native_checks["copy_fixture"](
            fixture, tmp_path / "work", tmp_path / "profile", manifest
        )
        assert len(copied) == 12
        assert (tmp_path / "work/selected/agent.json").read_bytes() == metadata.read_bytes()
        for name, expected in copied.items():
            assert hashlib.sha256((fixture / name).read_bytes()).hexdigest() == expected
