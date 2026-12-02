"""Portable current Pi suite oracles and Python PTYs; no native client or inference."""

import ast
import contextlib
import hashlib
import importlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.cli import build_parser

pytestmark = pytest.mark.unit


@pytest.fixture(autouse=True)
def current_test_imports(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2]))


@pytest.fixture
def view_class(tmp_path):
    path = Path(__file__).resolve().parents[1] / "native/pi/controller.py"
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


def test_reload_endpoint_does_not_imply_restored_native_editor(view_class):
    marker = "Reloaded keybindings, extensions, skills, prompts, themes, and context files"
    fixture = (
        "import select,sys,time;print('NEW_ENDPOINT',flush=True);"
        "assert not select.select([sys.stdin],[],[],0.2)[0];"
        f"print({marker!r},flush=True);assert input() == '/quit'"
    )
    view = view_class["View"]("reload", [sys.executable, "-I", "-c", fixture])
    try:
        view.wait(lambda: b"NEW_ENDPOINT" in view.output, seconds=3)
        view.wait_reload_complete(0)
        view.quit()
    finally:
        view.close()
    assert view.record["normal_exit"]
    assert not view_class["report"]["forced_kill"]


def test_reload_completion_must_follow_the_current_command(view_class):
    calls = []
    marker = b"Reloaded keybindings, extensions, skills, prompts, themes, and context files"

    def wait(predicate):
        calls.append(predicate())
        raise TimeoutError("no current native reload completion")

    view = SimpleNamespace(output=marker + b"NEW_ENDPOINT", wait=wait)
    with pytest.raises(TimeoutError, match="no current"):
        view_class["View"].wait_reload_complete(view, len(marker))
    assert calls == [False]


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
    for name in ("controller.py", "capsule.py"):
        path = Path(__file__).resolve().parents[1] / "native/pi" / name
        compile(path.read_text(), str(path), "exec")


@pytest.fixture
def native_checks():
    path = Path(__file__).resolve().parents[1] / "native/pi/capsule.py"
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
    path = Path(__file__).resolve().parents[1] / "native/pi/capsule.py"
    parsed = ast.parse(path.read_text())
    function = next(
        node
        for node in ast.walk(parsed)
        if isinstance(node, ast.FunctionDef) and node.name == "fixed_chat"
    )
    fixed = []
    rejected = []
    namespace = dict(
        native_checks,
        OUT=tmp_path,
        out=tmp_path,
        report={},
        original_chat=lambda *args: fixed.append(args),
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    handler = SimpleNamespace(
        path="/v1/chat/completions", reject=lambda *args: rejected.append(args)
    )
    namespace["fixed_chat"](handler, main_body(3), None, 1)
    assert rejected and not fixed
    namespace["fixed_chat"](handler, main_body(3), None, 3)
    assert len(fixed) == 1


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
    path = Path(__file__).resolve().parents[1] / "native/pi/controller.py"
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

    tree = ast.parse((Path(__file__).resolve().parents[1] / "native/pi/controller.py").read_text())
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


def test_current_runtime_is_the_current_package_and_all111_resources():
    import git_harness
    from tests.native.pi import capsule

    value = capsule.current_runtime()
    package = Path(git_harness.__file__).resolve()
    assert value["package"] == str(package) and len(value["files"]) == 111
    assert all(
        hashlib.sha256((package.parent / name).read_bytes()).hexdigest() == digest
        for name, digest in value["files"].items()
    )


@pytest.mark.parametrize(
    "os_name,machine,docker,allowed",
    [
        ("darwin", "x86_64", False, True),
        ("linux", "aarch64", True, True),
        ("darwin", "arm64", False, False),
        ("linux", "x86_64", True, False),
        ("linux", "aarch64", False, False),
    ],
)
def test_capsule_requires_supported_private_os_and_isolation_before_manifest(
    tmp_path, monkeypatch, os_name, machine, docker, allowed
):
    from tests.native.pi import capsule

    calls = []

    class ManifestBoundary(BaseException):
        pass

    def lookup(name):
        calls.append("manifest")
        raise ManifestBoundary

    is_file = Path.is_file
    monkeypatch.setattr(
        Path, "is_file", lambda path: docker if path == Path("/.dockerenv") else is_file(path)
    )
    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform=os_name))
    monkeypatch.setattr(capsule.platform, "machine", lambda: machine)
    monkeypatch.setattr(capsule, "enable_loopback", lambda: calls.append("loopback"))
    monkeypatch.setattr(capsule, "verify_isolation", lambda: calls.append("isolated") or {})
    monkeypatch.setattr(capsule, "record_failure", lambda *args: {})
    request = SimpleNamespace(config=SimpleNamespace(getoption=lookup))
    with pytest.raises(ManifestBoundary if allowed else AssertionError):
        capsule.exercise(request, monkeypatch, tmp_path / "out", tmp_path / "native")
    assert calls == (["loopback", "isolated", "manifest"] if allowed else [])
