"""Portable current Pi suite oracles and Python PTYs; no native client or inference."""

import ast
import contextlib
import copy
import hashlib
import importlib
import importlib.util
import json
import os
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("fails", [False, True])
def test_actual_capsule_finally_releases_before_provider_cleanup(tmp_path, fails):
    source = Path(__file__).resolve().parents[1] / "native/pi/capsule.py"
    tree = ast.parse(source.read_text())
    scope = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.With) and "offline_provider(" in ast.unparse(node.items[0])
    )
    wrapper = copy.deepcopy(next(node for node in scope.body if isinstance(node, ast.Try)))
    wrapper.body = ast.parse("operation()").body
    original = RuntimeError("controlled controller failure before response release")
    observed = []

    def operation():
        assert not (tmp_path / "release-main-1").exists()
        if fails:
            raise original

    class Provider:
        rejections = []

        @property
        def requests(self):
            assert (tmp_path / "release-main-1").exists()
            observed.append("released before provider facts")
            return []

    @contextlib.contextmanager
    def cleanup_context():
        try:
            yield Provider()
        finally:
            assert (tmp_path / "release-main-1").exists()
            observed.append("provider cleanup")

    program = ast.parse("with cleanup_context() as provider:\n pass")
    program.body[0].body = [wrapper]
    code = compile(ast.fix_missing_locations(program), str(source), "exec")
    namespace = dict(operation=operation, cleanup_context=cleanup_context, out=tmp_path, json=json)
    if fails:
        with pytest.raises(RuntimeError) as caught:
            exec(code, namespace)
        assert caught.value is original
    else:
        exec(code, namespace)
    assert observed == ["released before provider facts", "provider cleanup"]
    assert json.loads((tmp_path / "provider-requests.json").read_text()) == []
    assert json.loads((tmp_path / "provider-rejections.json").read_text()) == []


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
        DEFAULT_TIMEOUT=15,
        OUT=tmp_path,
        env=dict(os.environ),
        suppress=contextlib.suppress,
        deadline=time.monotonic() + 15,
        cleaning_up=False,
        report={"actions": [], "views": [], "forced_kill": False, "failure_observation": {}},
    )
    namespace.update(
        {
            name: importlib.import_module(name)
            for name in (
                "errno",
                "fcntl",
                "json",
                "pty",
                "psutil",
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
        view.wait(lambda: b"READY" in view.output)
        view.quit()
    finally:
        view.close()
    assert view.record["normal_exit"] and view.record["exit"] == 0
    assert not view_class["report"]["forced_kill"]
    assert (view_class["OUT"] / "fake-tui.bin").is_file()


def test_owned_python_pty_failed_case_is_reaped_and_marked_failed(view_class):
    view = view_class["View"](
        "fake",
        [
            sys.executable,
            "-I",
            "-c",
            "import time;print('READY',flush=True);import threading;threading.Event().wait()",
        ],
    )
    view.wait(lambda: b"READY" in view.output)
    view.close()
    assert view_class["report"]["forced_kill"]
    assert view.record["exit"] != 0 and not view.record["normal_exit"]
    with pytest.raises(ChildProcessError):
        os.waitpid(view.pid, os.WNOHANG)


def test_reload_endpoint_does_not_imply_restored_native_editor(view_class):
    marker = "Reloaded keybindings, extensions, skills, prompts, themes, and context files"
    incoming, release = os.pipe()
    os.set_inheritable(incoming, True)
    fixture = (
        "import os,select,sys;print('NEW_ENDPOINT',flush=True);"
        "assert os.read(int(sys.argv[1]),1)==b'R';"
        "assert not select.select([sys.stdin],[],[],0)[0];"
        f"print({marker!r},flush=True);assert input() == '/quit'"
    )
    view = view_class["View"]("reload", [sys.executable, "-I", "-c", fixture, str(incoming)])
    os.close(incoming)
    checked = []
    original_wait = view.wait

    def wait(predicate):
        checked.append(predicate())
        assert checked == [False]  # The endpoint alone cannot satisfy native completion.
        os.write(release, b"R")
        return original_wait(predicate)

    try:
        view.wait(lambda: b"NEW_ENDPOINT" in view.output)
        view.wait = wait
        view.wait_reload_complete(0)
        view.wait = original_wait
        assert checked == [False]
        view.quit()
    finally:
        os.close(release)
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
    descriptor = view.master = os.open(os.devnull, os.O_WRONLY)
    view.output, view.record = bytearray(b"partial before failure"), {"normal_exit": False}
    with pytest.raises(ChildProcessError):
        view.close()
    assert (view_class["OUT"] / "reap-error-tui.bin").read_bytes() == b"partial before failure"
    with pytest.raises(OSError):
        os.fstat(descriptor)
    assert view.master == -1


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
        view.wait(lambda: b"READY" in view.output)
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
os._exit(7)
"""
    view = view_class["View"]("no-echo", [sys.executable, "-I", "-c", fixture])
    view.wait(lambda: b"READY" in view.output)
    view_class["deadline"] = time.monotonic() + 0.2
    try:
        with pytest.raises((AssertionError, TimeoutError)):
            view.command("/quit")
    finally:
        view_class["cleaning_up"] = True
        view.close()
    assert view.record["input_uncertain"]
    assert not any(action.get("native-command") for action in view_class["report"]["actions"])
    assert not view.record["normal_exit"]
    assert view.record["exit"] == 7


def test_current_runtime_is_the_current_package_and_all_resources():
    import git_harness
    from tests.native.pi import capsule

    value = capsule.current_runtime()
    package = Path(git_harness.__file__).resolve()
    assert value["package"] == str(package) and value["files"]
    assert {"session.py", "runtime.py", "cli.py"} <= value["files"].keys()
    assert all(
        hashlib.sha256((package.parent / name).read_bytes()).hexdigest() == digest
        for name, digest in value["files"].items()
    )


@pytest.mark.parametrize(
    "os_name,machine,docker,allowed",
    [
        ("darwin", "x86_64", False, True),
        ("linux", "aarch64", True, True),
        ("darwin", "arm64", False, True),
        ("darwin", "unsupported", False, False),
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


@pytest.mark.parametrize("architecture,cpu", [("arm64", 0x0100000C), ("x86_64", 0x01000007)])
@pytest.mark.parametrize("mismatched_cpu", [False, True])
def test_capsule_validates_optional_darwin_addon_before_workspace(
    tmp_path, monkeypatch, architecture, cpu, mismatched_cpu
):
    from tests.native.pi import capsule
    from tests.support.provisioning import NODE_ARCHIVES, NODE_BINARIES, sha256

    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(capsule.platform, "machine", lambda: architecture)
    monkeypatch.setattr(capsule, "enable_loopback", lambda: None)
    monkeypatch.setattr(capsule, "verify_isolation", lambda: {})
    monkeypatch.setattr(capsule, "record_failure", lambda *args: {})
    node = tmp_path / "node/bin/node"
    node.parent.mkdir(parents=True)
    node.write_text("synthetic Node data; never executed")
    node_sha = sha256(node)
    monkeypatch.setitem(NODE_BINARIES, ("darwin", architecture), node_sha)
    entry = tmp_path / "pi-entry"
    entry.write_text("synthetic Pi entry; never executed")
    lock = tmp_path / "package-lock.json"
    lock.write_text("synthetic lock")
    addon = tmp_path / "clipboard.node"
    addon.write_text("synthetic addon; never loaded")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "node": {
                    "directory": str(node.parent.parent),
                    "version": "22.19.0",
                    "sha256": node_sha,
                    "archive_sha256": NODE_ARCHIVES[("darwin", architecture)][1],
                },
                "clients": {
                    "pi": {
                        "version": "1.10.0",
                        "architecture": architecture,
                        "executable": str(entry),
                        "sha256": sha256(entry),
                        "lock_file": str(lock),
                        "lock_sha256": sha256(lock),
                        "optional_darwin_addon": {
                            "path": str(addon),
                            "sha256": sha256(addon),
                            "mach_o_cpu": (cpu ^ 0xB) if mismatched_cpu else cpu,
                        },
                    }
                },
            }
        )
    )
    reached = []

    class WorkspaceBoundary(BaseException):
        pass

    def workspace(_root):
        reached.append("workspace")
        raise WorkspaceBoundary

    monkeypatch.setattr(capsule, "Workspace", workspace)
    request = SimpleNamespace(
        config=SimpleNamespace(
            getoption=lambda name: "pi" if name == "--native-client" else manifest
        )
    )
    with pytest.raises(AssertionError if mismatched_cpu else WorkspaceBoundary):
        capsule.exercise(request, monkeypatch, tmp_path / "out", tmp_path / "native")
    assert reached == ([] if mismatched_cpu else ["workspace"])


@pytest.mark.parametrize(
    "present,owner,alive,available,status,expected",
    [
        (False, False, None, None, "unknown", None),
        (True, False, None, None, "unknown", None),
        (True, True, False, None, "unknown", None),
        (True, True, True, None, "unknown", None),
        (True, True, True, False, "unknown", None),
        (True, True, True, True, "busy", False),
        (True, True, True, True, "idle", True),
    ],
)
def test_existing_state_facts_preserve_unknown_results_and_exact_query_order(
    tmp_path, present, owner, alive, available, status, expected
):
    path = Path(__file__).parents[1] / "native/pi/controller.py"
    parsed = ast.parse(path.read_text())
    functions = [
        n for n in parsed.body if isinstance(n, ast.FunctionDef) and n.name in {"state", "idle"}
    ]
    calls = []
    requests = []
    target = SimpleNamespace(path=SimpleNamespace(exists=lambda: calls.append("exists") or present))
    probe = SimpleNamespace(available=available, status=status)
    native_session = SimpleNamespace(owner=SimpleNamespace(process=object()) if owner else None)
    namespace = {
        "target": target,
        "report": {"failure_observation": {"frame_stable": False, "probe_error_phase": 2}},
        "read_registration": lambda value: calls.append("read") or {"private": "PRIVATE_PAYLOAD"},
        "current_session": lambda *args, **kwargs: calls.append("session") or native_session,
        "process_alive": lambda *args: calls.append("alive") or alive,
        "process_descends": lambda *args: calls.append("ancestry") or True,
        "ProcessIdentity": lambda *args: args,
        "views": [SimpleNamespace(pid=10, birth=1.0, status=None)],
        "env": {},
        "HARNESSES": {
            "pi": SimpleNamespace(
                probe=lambda request: requests.append(request) or calls.append("probe") or probe
            )
        },
        "budget": lambda seconds: seconds,
        "DEFAULT_TIMEOUT": 15,
        "_with_pty_pump": lambda callback, *args, **options: callback(*args, **options),
        "GitHarnessError": RuntimeError,
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    result = namespace["state"]()
    assert result == (
        (native_session, probe)
        if present and owner and alive is True and available is True
        else None
    )
    assert calls == (
        ["exists"]
        + (["read", "session"] if present else [])
        + (["alive"] if present and owner else [])
        + (["ancestry", "probe"] if present and owner and alive is True else [])
    )
    assert len(requests) == (1 if present and owner and alive is True else 0)
    assert all(
        request.timeout == 15 and request.registration_path is target.path for request in requests
    )
    facts = namespace["report"]["failure_observation"]
    assert facts["target_present"] is present
    assert facts["owner_present"] is (owner if present else None)
    assert facts["owner_alive"] is (alive if present else None)
    assert facts["probe_available"] is (available if present and owner and alive is True else None)
    assert facts["probe_idle"] is expected
    assert facts["frame_stable"] is False and "PRIVATE_PAYLOAD" not in json.dumps(facts)
    assert facts["probe_error_phase"] is None


def test_pump_exports_only_existing_closed_warning_and_trust_facts(view_class, tmp_path):
    from tests.support.native_isolation import record_failure

    fixture = (
        "print('startup did not verify Core registration [native_command] PRIVATE_PAYLOAD',"
        "flush=True);assert input()=='/quit'"
    )
    view = view_class["View"]("fake", [sys.executable, "-I", "-c", fixture])
    try:
        view.wait(lambda: b"PRIVATE_PAYLOAD" in view.output)
        facts = dict(view_class["report"]["failure_observation"])
        assert facts["warn_native_command"] is True
        assert facts["warn_native_build"] is False and facts["warn_startup"] is False
        assert facts["trust_prompt_seen"] is False and facts["trusted"] is False
        assert facts["view_exited"] is False
        exported = record_failure(
            tmp_path / "out",
            "pi",
            {"result": "failed", "controller": {"failure_observation": facts}},
        )
        assert exported["observation"] == facts and "PRIVATE_PAYLOAD" not in json.dumps(exported)
    finally:
        view.close()
    source = (Path(__file__).parents[2] / "src/git_harness/harnesses/pi/extension.ts").read_text()
    import re

    codes = set(
        re.findall(
            r'"([a-z_]+)"',
            re.search(r"const failureCodes = new Set\(\[([^]]+)\]\)", source).group(1),
        )
    ) | {"startup"}
    assert {name.removeprefix("warn_") for name in facts if name.startswith("warn_")} == codes


def test_failure_snapshot_before_cleanup_preserves_original_renderer_and_unknown_facts(tmp_path):
    path = Path(__file__).parents[1] / "native/pi/controller.py"
    parsed = ast.parse(path.read_text())
    final = next(n for n in parsed.body if isinstance(n, ast.Try)).finalbody
    original = {
        "target_present": False,
        "owner_present": None,
        "probe_available": None,
        "frame_stable": False,
        "cursor_row": 0,
        "probe_error_phase": 2,
        "probe_error_kind": 14,
        "probe_error_site": 6,
        "probe_error_line": 151,
    }
    report = {"result": "failed", "failure_observation": dict(original)}
    clocks = []

    def close():
        report["failure_observation"].update(
            target_present=True,
            probe_available=True,
            frame_stable=True,
            cursor_row=9,
            renderer_failed=True,
            probe_error_phase=3,
            probe_error_kind=8,
            probe_error_site=4,
            probe_error_line=999,
        )

    namespace = {
        "report": report,
        "time": SimpleNamespace(monotonic=lambda: clocks.append(1) or 100),
        "views": [SimpleNamespace(close=close)],
        "OUT": tmp_path,
        "json": json,
    }
    exec(compile(ast.Module(body=final, type_ignores=[]), str(path), "exec"), namespace)
    assert report["failure_observation"] == original
    assert json.loads((tmp_path / "controller.json").read_text())["failure_observation"] == original
    assert not clocks and namespace["cleaning_up"] is True


@pytest.mark.parametrize("renderer_fails", [False, True])
def test_existing_renderer_facts_merge_without_overwriting_false_zero_unknown(
    view_class, monkeypatch, renderer_fails, tmp_path
):
    from tests.support.native_isolation import record_failure

    calls = []

    class Renderer:
        def __init__(self, env):
            if renderer_fails:
                raise RuntimeError("PRIVATE_PAYLOAD")

        def feed(self, value):
            calls.append("feed")

        def capture(self):
            calls.append("capture")
            return "PRIVATE_PAYLOAD"

        def cursor(self):
            calls.append("cursor")
            return 4, 9

        def close(self):
            calls.append("close")

    monkeypatch.setitem(
        sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(Renderer=Renderer)
    )
    view_class["os"] = SimpleNamespace(write=lambda *args: calls.append("write"))
    original = {"probe_available": None, "frame_stable": False, "cursor_row": 0}
    view_class["report"]["failure_observation"] = dict(original)

    def fail_wait(*args, **kwargs):
        raise ValueError("fixed input observation failure")

    view = SimpleNamespace(
        status=None, output=bytearray(b"PRIVATE_PAYLOAD"), master=99, record={}, wait=fail_wait
    )
    with pytest.raises(ValueError, match="fixed input observation failure"):
        view_class["View"].command(view, "fixed")
    facts = view_class["report"]["failure_observation"]
    assert all(
        facts[key] is value if value is None or isinstance(value, bool) else facts[key] == value
        for key, value in original.items()
    )
    assert calls == (
        ["write"] if renderer_fails else ["write", "feed", "capture", "capture", "cursor", "close"]
    )
    if renderer_fails:
        assert facts["renderer_failed"] is True
    public = record_failure(
        tmp_path / "out", "pi", {"result": "failed", "controller": {"failure_observation": facts}}
    )
    assert "PRIVATE_PAYLOAD" not in json.dumps(public)
    assert public["observation"]["probe_available"] is None
    assert (
        public["observation"]["frame_stable"] is False and public["observation"]["cursor_row"] == 0
    )


def test_existing_scalar_filter_rejects_malformed_new_fields_and_keeps_false_zero_null(tmp_path):
    from tests.support.native_isolation import FAILURE_REPORT_LIMIT, record_failure

    observation = {
        "probe_available": None,
        "probe_idle": False,
        "warn_native_command": 0,
        "target_present": "PRIVATE_PAYLOAD",
        "bad/key": True,
        "owner_present": ["PRIVATE_PAYLOAD"],
    }
    public = record_failure(
        tmp_path / "out",
        "pi",
        {"result": "failed", "controller": {"failure_observation": observation}},
    )
    assert public["observation"] == {
        "probe_available": None,
        "probe_idle": False,
        "warn_native_command": 0,
    }
    assert "PRIVATE_PAYLOAD" not in json.dumps(public)
    assert (tmp_path / "native-failure.json").stat().st_size <= FAILURE_REPORT_LIMIT


@pytest.mark.parametrize("mode", ["ordinary", "changed", "same"])
def test_state_observation_keeps_existing_exception_and_reload_read_rules(mode):
    from git_harness.errors import GitHarnessError

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    function = next(
        n
        for n in ast.parse(path.read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name == "state"
    )
    calls = []
    data = {"revision": 1, "private": "PRIVATE_PAYLOAD"}
    error = GitHarnessError(
        "operation_failed" if mode == "ordinary" else "invalid_registration", "PRIVATE_PAYLOAD"
    )

    def read(target):
        calls.append("read")
        return {**data, "revision": 2} if mode == "changed" and calls.count("read") == 2 else data

    def session(*args, **kwargs):
        calls.append("session")
        raise error

    namespace = {
        "target": SimpleNamespace(
            path=SimpleNamespace(exists=lambda: calls.append("exists") or True)
        ),
        "report": {"failure_observation": {}},
        "read_registration": read,
        "current_session": session,
        "_with_pty_pump": lambda callback, *args, **kwargs: callback(*args, **kwargs),
        "env": {},
        "budget": lambda value: value,
        "DEFAULT_TIMEOUT": 15,
        "GitHarnessError": GitHarnessError,
        "HARNESSES": {
            "pi": SimpleNamespace(probe=lambda request: pytest.fail("unexpected extra probe"))
        },
    }
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    if mode == "changed":
        assert namespace["state"]() is None
    else:
        with pytest.raises(GitHarnessError) as result:
            namespace["state"]()
        assert result.value is error
    assert calls == ["exists", "read", "session"] + ([] if mode == "ordinary" else ["read"])
    facts = namespace["report"]["failure_observation"]
    assert facts["probe_available"] is None and facts["probe_idle"] is None
    assert "PRIVATE_PAYLOAD" not in json.dumps(facts)


@pytest.mark.parametrize(
    "suffix,expected",
    [
        ("1,5,2,73,1,218", (1, 5, 2, 73, 1, 218)),
        ("0,0,0,0,0,0", (None,) * 6),
        ("1,14,2,73,1,218", (None,) * 6),
        ("1,5,12,73,1,218", (None,) * 6),
        ("1,5,2,73,12,218", (None,) * 6),
        ("1,5,2,-1,1,218", (None,) * 6),
        ("PRIVATE_PAYLOAD", (None,) * 6),
    ],
)
def test_pump_parses_only_bounded_fixed_helper_metadata(view_class, suffix, expected):
    message = "startup did not verify Core registration [native_operation] [d:" + suffix + "]"
    fixture = f"print({message!r},flush=True);assert input()=='/quit'"
    view = view_class["View"]("fake", [sys.executable, "-I", "-c", fixture])
    try:
        view.wait(lambda: b"startup did not" in view.output)
        facts = view_class["report"]["failure_observation"]
        keys = (
            "helper_operation",
            "helper_kind",
            "helper_site",
            "helper_line",
            "helper_caller",
            "helper_caller_line",
        )
        assert tuple(facts[key] for key in keys) == expected
        assert facts["warn_native_operation"] is True
        assert "PRIVATE_PAYLOAD" not in json.dumps(facts)
    finally:
        view.close()


@pytest.fixture
def probe_observation():
    from git_harness.harnesses.pi import protocol, registration

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    functions = [
        node
        for node in ast.parse(path.read_text()).body
        if isinstance(node, ast.FunctionDef)
        and node.name in {"_probe_error_metadata", "_observe_probe_call"}
    ]
    namespace = {
        "registration": registration,
        "protocol": protocol,
        "report": {"failure_observation": {}},
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def test_probe_observer_preserves_exact_return_arguments_and_order(probe_observation):
    calls = []
    marker = object()

    def callback(*arguments, **options):
        calls.append((arguments, options))
        return marker

    wrapped = probe_observation["_observe_probe_call"](2, callback)
    argument = object()
    assert wrapped(argument, phase="synthetic") is marker
    assert calls == [((argument,), {"phase": "synthetic"})]
    assert probe_observation["report"]["failure_observation"] == {}


@pytest.mark.parametrize(
    "error",
    [ValueError("PRIVATE_PAYLOAD"), OSError("PRIVATE_PAYLOAD"), RuntimeError("PRIVATE_PAYLOAD")],
)
def test_probe_observer_rethrows_same_exception_and_retains_first_only(probe_observation, error):
    def failure():
        raise error

    callback = probe_observation["_observe_probe_call"](2, failure)
    with pytest.raises(type(error)) as caught:
        callback()
    assert caught.value is error
    facts = probe_observation["report"]["failure_observation"]
    first = dict(facts)
    second_error = KeyError("SECOND_PRIVATE_PAYLOAD")

    def later():
        raise second_error

    with pytest.raises(KeyError) as second:
        probe_observation["_observe_probe_call"](3, later)()
    assert second.value is second_error and facts == first
    assert facts["probe_error_phase"] == 2
    assert "PRIVATE_PAYLOAD" not in json.dumps(facts)
    assert len(json.dumps(facts)) < 256


def test_probe_observer_metadata_failure_cannot_replace_original(probe_observation):
    error = ValueError("PRIVATE_PAYLOAD")

    def failure():
        raise error

    def failed_metadata(*arguments):
        raise RuntimeError("PRIVATE_METADATA")

    probe_observation["_probe_error_metadata"] = failed_metadata
    with pytest.raises(ValueError) as caught:
        probe_observation["_observe_probe_call"](1, failure)()
    assert caught.value is error
    facts = probe_observation["report"]["failure_observation"]
    assert facts["probe_error_phase"] == 1
    assert all(value is None for key, value in facts.items() if key != "probe_error_phase")
    assert "PRIVATE" not in json.dumps(facts)


def test_probe_observer_broken_observation_sink_cannot_replace_original(probe_observation):
    class Broken(dict):
        def update(self, *arguments, **options):
            raise OSError("PRIVATE_SINK")

    probe_observation["report"]["failure_observation"] = Broken()
    error = RuntimeError("PRIVATE_PAYLOAD")

    def failure():
        raise error

    with pytest.raises(RuntimeError) as caught:
        probe_observation["_observe_probe_call"](3, failure)()
    assert caught.value is error


@pytest.mark.parametrize(
    "filename,error,kind,site",
    [
        ("/synthetic/git_harness/harnesses/pi/managed.py", "history", 8, 12),
        ("/synthetic/git_harness/harnesses/pi/protocol.py", "protocol", 14, 6),
        ("/synthetic/git_harness/harnesses/pi/activity.py", "unknown", None, 4),
        ("/PRIVATE_PAYLOAD/unrelated.py", "unknown", None, None),
    ],
)
def test_probe_caught_metadata_is_closed_and_source_only(
    probe_observation, filename, error, kind, site
):
    from git_harness.harnesses.pi import protocol
    from git_harness.history import HistoryConflict

    errors = {
        "history": HistoryConflict("PRIVATE_PAYLOAD"),
        "protocol": protocol.ProtocolError("PRIVATE_PAYLOAD"),
        "unknown": Exception("PRIVATE_PAYLOAD"),
    }
    namespace = {"error": errors[error]}
    exec(compile("def fail():\n    raise error\n", filename, "exec"), namespace)
    with pytest.raises(type(errors[error])) as caught:
        probe_observation["_observe_probe_call"](2, namespace["fail"])()
    assert caught.value is errors[error]
    facts = probe_observation["report"]["failure_observation"]
    assert facts["probe_error_kind"] == kind
    assert facts["probe_error_site"] == site
    assert facts["probe_error_line"] == (2 if site else None)
    assert "PRIVATE" not in json.dumps(facts)


@pytest.mark.parametrize(
    "metadata",
    [
        (0, 1, 1, 1000000, 0, 0),
        (0, 15, 1, 10, 0, 0),
        (0, 1, 13, 10, 0, 0),
        (0, 1, 1, "PRIVATE_PAYLOAD", 0, 0),
        (0, True, 1, 10, 0, 0),
        (0, 0, 0, 0, 0, 0),
    ],
)
def test_probe_malformed_or_unknown_metadata_never_leaks_or_invents(
    probe_observation, monkeypatch, metadata
):
    monkeypatch.setattr(probe_observation["registration"], "_error_diagnostic", lambda *a: metadata)
    result = probe_observation["_probe_error_metadata"](Exception("PRIVATE_PAYLOAD"))
    assert result == (None,) * 5


def test_probe_truncated_traceback_never_invents_managed_site(probe_observation):
    namespace = {"error": RuntimeError("PRIVATE_PAYLOAD")}
    exec(
        compile(
            "def recurse(n):\n    if n: return recurse(n-1)\n    raise error\n",
            "/synthetic/git_harness/harnesses/pi/managed.py",
            "exec",
        ),
        namespace,
    )
    try:
        namespace["recurse"](40)
    except RuntimeError as error:
        result = probe_observation["_probe_error_metadata"](error)
    assert result == (13, None, None, None, None)


def test_positive_core_invocation_uses_default_and_separate_startup_grace():
    arguments, expected = ("check", "--json"), 0
    from git_harness.defaults import DEFAULTS

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    function = next(
        n
        for n in ast.parse(path.read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name == "core"
    )
    calls, limits = [], []
    result = SimpleNamespace(returncode=expected, stdout="synthetic-result", stderr="")

    def run(argv, **options):
        calls.append((argv, options))
        return result

    namespace = {
        "sys": SimpleNamespace(executable="/synthetic/python"),
        "target": SimpleNamespace(path="/synthetic/target"),
        "DEFAULTS": DEFAULTS,
        "budget": lambda maximum: limits.append(maximum) or maximum,
        "DEFAULT_TIMEOUT": 15,
        "run_process": run,
        "report": {"actions": []},
    }
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    assert namespace["core"](*arguments, expected=expected) == result.stdout
    assert not limits and len(calls) == 1
    argv, options = calls[0]
    assert argv == [
        "/synthetic/python",
        "-I",
        "-m",
        "git_harness",
        *arguments,
        "--target",
        "/synthetic/target",
        "--timeout",
        "15s",
    ]
    assert options == {"input": "", "capture_output": True, "text": True}
    assert namespace["report"]["actions"][0]["exit"] == expected


@pytest.mark.parametrize("exit_code", [0, 5])
def test_busy_cli_uses_default_grace_literal_stdin_and_completed_submission_oracle(exit_code):
    from git_harness.defaults import DEFAULTS

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    main = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.Try))
    index = next(
        i
        for i, n in enumerate(main.body)
        if isinstance(n, ast.Assign)
        and isinstance(n.value, ast.Call)
        and isinstance(n.value.func, ast.Name)
        and n.value.func.id == "run_process"
    )
    calls = []

    def run(argv, **options):
        calls.append((argv, options))
        return SimpleNamespace(
            returncode=exit_code,
            stdout="Message sent.\n" if exit_code == 0 else "",
            stderr="Message status unknown.\n" if exit_code == 5 else "",
        )

    namespace = {
        "sys": SimpleNamespace(executable="/synthetic/python"),
        "target": SimpleNamespace(path="/synthetic/target"),
        "DEFAULTS": DEFAULTS,
        "budget": lambda maximum: maximum,
        "run_process": run,
        "FOLLOWUP": "/gh-literal synthetic-followup",
        "report": {"actions": []},
    }
    code = compile(
        ast.Module(body=main.body[index : index + 3], type_ignores=[]), str(path), "exec"
    )
    if exit_code == 0:
        exec(code, namespace)
    else:
        with pytest.raises(AssertionError):
            exec(code, namespace)
    assert len(calls) == 1
    argv, options = calls[0]
    assert argv[-2:] == ["--timeout", "15s"]
    assert options == {
        "input": "/gh-literal synthetic-followup",
        "text": True,
        "capture_output": True,
    }


def test_receiving_core_launch_uses_default_startup_without_interactive_session_cap():
    from git_harness.defaults import DEFAULTS
    from git_harness.session import Target

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    main = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.Try))
    launches = sorted(
        (
            n
            for n in ast.walk(main)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "View"
        ),
        key=lambda n: n.lineno,
    )
    calls = []
    namespace = {
        "sys": SimpleNamespace(executable="/synthetic/python"),
        "target": Target(Path("/synthetic/target/record.json"), Path("/synthetic/target")),
        "DEFAULTS": DEFAULTS,
        "View": lambda *arguments: calls.append(arguments),
    }
    eval(compile(ast.Expression(launches[1]), str(path), "eval"), namespace)
    assert calls == [
        (
            "B",
            [
                "/synthetic/python",
                "-I",
                "-m",
                "git_harness",
                "run",
                "--harness",
                "pi",
                "--target",
                "/synthetic/target",
                "--timeout",
                "15s",
            ],
        )
    ]


@pytest.mark.parametrize("sequence,release,expected", [(1, True, True), (2, False, True)])
def test_fixed_provider_hold_admits_composed_path_and_still_refuses_expiry(
    native_checks, tmp_path, sequence, release, expected
):

    path = Path(__file__).parents[1] / "native/pi/capsule.py"
    function = next(
        n
        for n in ast.walk(ast.parse(path.read_text()))
        if isinstance(n, ast.FunctionDef) and n.name == "fixed_chat"
    )
    calls, sleeps, ticks = [], [], []

    def clock():
        ticks.append(True)
        return 100 if len(ticks) == 1 else 174 if release else 175

    def sleep(seconds):
        sleeps.append(seconds)
        assert seconds == 0.02
        if release:
            (tmp_path / "release-main-1").write_text("release fixed first response")

    namespace = dict(
        native_checks,
        OUT=tmp_path,
        out=tmp_path,
        report={},
        time=SimpleNamespace(monotonic=clock, sleep=sleep),
        original_chat=lambda *arguments: calls.append(arguments) or "fixed-response",
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    handler = SimpleNamespace(
        path="/v1/chat/completions", reject=lambda *arguments: pytest.fail("unexpected rejection")
    )
    arguments = (handler, main_body(sequence), object(), sequence)
    if expected:
        assert namespace["fixed_chat"](*arguments) == "fixed-response"
        assert calls == [arguments]
    else:
        with pytest.raises(AssertionError, match="fixed provider release deadline"):
            namespace["fixed_chat"](*arguments)
        assert not calls and not sleeps
    assert (tmp_path / "provider-count").read_text() == str(sequence)
    if sequence == 1:
        assert (tmp_path / "provider-held").exists()
        assert not ticks
    else:
        assert not ticks and not sleeps and not (tmp_path / "provider-held").exists()


@pytest.fixture
def pumping_call():
    path = Path(__file__).parents[1] / "native/pi/controller.py"
    functions = [
        n
        for n in ast.parse(path.read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name in {"_with_pty_pump", "run_process"}
    ]
    namespace = {
        "threading": threading,
        "views": [],
        "subprocess": importlib.import_module("subprocess"),
        "report": {"actions": []},
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def test_pumping_call_runs_once_exact_arguments_returns_identity_and_joins(pumping_call):
    release = threading.Event()
    calls, workers, pumps = [], [], []
    main = threading.current_thread()
    marker, argument = object(), object()

    def callback(value, *, timeout):
        workers.append(threading.current_thread())
        calls.append((value, timeout))
        assert release.wait()
        return marker

    def pump():
        assert threading.current_thread() is main
        pumps.append(True)
        release.set()

    pumping_call["views"] = [SimpleNamespace(status=None, master=10, pump=pump)]
    assert pumping_call["_with_pty_pump"](callback, argument, timeout=15) is marker
    assert calls == [(argument, 15)] and pumps
    assert len(workers) == 1 and workers[0] is not main and not workers[0].is_alive()


def test_pumping_call_services_all_live_owned_views_skips_dead_and_closed(pumping_call):
    release = threading.Event()
    pumped, workers = [], []

    def pump(name):
        pumped.append(name)
        if {"A", "B"}.issubset(pumped):
            release.set()

    pumping_call["views"] = [
        SimpleNamespace(status=None, master=10, pump=lambda: pump("A")),
        SimpleNamespace(status=0, master=11, pump=lambda: pytest.fail("dead view pumped")),
        SimpleNamespace(
            status=None, master=-1, pump=lambda: pytest.fail("closed descriptor pumped")
        ),
        SimpleNamespace(status=None, master=12, pump=lambda: pump("B")),
    ]

    def callback():
        workers.append(threading.current_thread())
        assert release.wait()
        return "same-result"

    assert pumping_call["_with_pty_pump"](callback) == "same-result"
    assert pumped[:2] == ["A", "B"] and not workers[0].is_alive()


@pytest.mark.parametrize("error", [ValueError("PRIVATE_PAYLOAD"), KeyboardInterrupt()])
def test_pumping_call_rethrows_same_worker_error_once_after_join(pumping_call, error):
    release = threading.Event()
    calls, workers = [], []

    def callback():
        workers.append(threading.current_thread())
        calls.append(True)
        assert release.wait()
        raise error

    pumping_call["views"] = [SimpleNamespace(status=None, master=10, pump=release.set)]
    with pytest.raises(type(error)) as caught:
        pumping_call["_with_pty_pump"](callback)
    assert caught.value is error and calls == [True]
    assert not workers[0].is_alive()


@pytest.mark.parametrize("callback_fails", [False, True])
def test_main_pump_failure_joins_worker_before_error_and_cannot_false_pass(
    pumping_call, callback_fails
):
    release = threading.Event()
    pump_error = RuntimeError("synthetic pump failure")
    callback_error = OSError("synthetic callback failure")
    workers, effects = [], []

    def callback():
        workers.append(threading.current_thread())
        assert release.wait()
        effects.append("callback finished")
        if callback_fails:
            raise callback_error
        return "must-not-hide-pump-failure"

    def pump():
        release.set()
        raise pump_error

    pumping_call["views"] = [SimpleNamespace(status=None, master=10, pump=pump)]
    with pytest.raises(OSError if callback_fails else RuntimeError) as caught:
        pumping_call["_with_pty_pump"](callback)
    assert caught.value is (callback_error if callback_fails else pump_error)
    assert effects == ["callback finished"] and not workers[0].is_alive()


def test_worker_start_failure_makes_no_callback_or_pump_attempt(pumping_call):
    error = RuntimeError("controlled thread startup failure")

    class Worker:
        def __init__(self, **options):
            assert options["name"] == "pi-fixture-call"

        def start(self):
            raise error

        def join(self):
            pytest.fail("unstarted worker joined")

    pumping_call["threading"] = SimpleNamespace(Event=threading.Event, Thread=Worker)
    with pytest.raises(RuntimeError) as caught:
        pumping_call["_with_pty_pump"](lambda: pytest.fail("callback unexpectedly called"))
    assert caught.value is error


def test_pumped_run_process_preserves_timeout_exception_partial_private_action_and_once(
    pumping_call,
):
    import subprocess

    release = threading.Event()
    calls, workers = [], []
    argv = ["synthetic-cli", "check"]
    error = subprocess.TimeoutExpired(argv, 20, output=b"PRIVATE_STDOUT", stderr=b"PRIVATE_STDERR")

    def run(arguments, **options):
        workers.append(threading.current_thread())
        calls.append((arguments, options))
        assert release.wait()
        raise error

    pumping_call["subprocess"] = SimpleNamespace(run=run, TimeoutExpired=subprocess.TimeoutExpired)
    pumping_call["views"] = [SimpleNamespace(status=None, master=10, pump=release.set)]
    with pytest.raises(subprocess.TimeoutExpired) as caught:
        pumping_call["run_process"](argv, timeout=20, input="", capture_output=True)
    assert caught.value is error
    assert calls == [(argv, {"timeout": 20, "input": "", "capture_output": True})]
    assert calls[0][0] is argv and not workers[0].is_alive()
    assert pumping_call["report"]["actions"] == [
        {"timed_out": argv, "stdout": "PRIVATE_STDOUT", "stderr": "PRIVATE_STDERR"}
    ]


@pytest.mark.parametrize(
    "output,expected", [(b"synthetic output", []), (b"output\x1b[6n", [b"\x1b[1;1R"])]
)
def test_waiting_callback_reuses_existing_pump_without_extra_user_input(
    pumping_call, view_class, output, expected
):
    release = threading.Event()
    pending = [output]
    writes = []
    view_class["os"] = SimpleNamespace(
        read=lambda *arguments: pending.pop(),
        write=lambda fd, data: writes.append(data),
        waitpid=lambda *arguments: (0, 0),
        WNOHANG=os.WNOHANG,
    )
    view_class["select"] = SimpleNamespace(
        select=lambda *arguments: ([10], [], []) if pending else ([], [], [])
    )
    view = view_class["View"].__new__(view_class["View"])
    view.master, view.pid, view.status = 10, 12345, None
    view.output, view.record = bytearray(), {}
    view.trust_at, view.trusted = None, True

    def pump():
        view.pump()
        release.set()

    pumping_call["views"] = [SimpleNamespace(status=None, master=10, pump=pump)]
    assert pumping_call["_with_pty_pump"](lambda: release.wait()) is True
    assert writes == expected and view.output == output
    assert view_class["report"]["actions"] == []


def test_no_live_views_waits_for_same_completion_without_new_poll_or_deadline(pumping_call):
    release = threading.Event()
    waits, workers = [], []

    class Completion:
        def __init__(self):
            self.inner = threading.Event()

        def set(self):
            self.inner.set()

        def is_set(self):
            return self.inner.is_set()

        def wait(self, timeout):
            waits.append(timeout)
            release.set()
            return self.inner.wait(timeout)

    pumping_call["threading"] = SimpleNamespace(Event=Completion, Thread=threading.Thread)
    pumping_call["views"] = [
        SimpleNamespace(status=None, master=-1, pump=lambda: pytest.fail("closed view pumped"))
    ]

    def callback():
        workers.append(threading.current_thread())
        assert release.wait()
        return "unchanged"

    assert pumping_call["_with_pty_pump"](callback) == "unchanged"
    assert waits and all(value == 0.02 for value in waits) and not workers[0].is_alive()


@pytest.mark.parametrize(
    "change",
    ["current", "root-birth", "foreign-root", "duplicate", "absent", "ended", "native-birth"],
)
def test_current_state_requires_one_actual_captured_core_tree(workspace, processes, change):
    import psutil

    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner, process_alive, process_descends

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    tree = ast.parse(path.read_text())
    function = next(
        node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "state"
    )
    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    root = psutil.Process()
    root_identity = ProcessIdentity(root.pid, root.create_time())
    if change == "root-birth":
        root_identity = ProcessIdentity(root.pid, root.create_time() + 1)
    elif change == "foreign-root":
        other = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
        root_identity = ProcessIdentity(other.pid, psutil.Process(other.pid).create_time())
    if change == "ended":
        child.terminate()
        child.wait(timeout=2)
    if change == "native-birth":
        identity = ProcessIdentity(identity.pid, identity.created_at + 1)
    selected = NativeSession(
        "pi", "synthetic", workspace.work, owner=RuntimeOwner("stable", identity)
    )
    view = SimpleNamespace(pid=root_identity.pid, birth=root_identity.created_at, status=None)
    views = [] if change == "absent" else [view] * (2 if change == "duplicate" else 1)
    target_path = workspace.work / "selected.json"
    target_path.touch()
    target = SimpleNamespace(path=target_path)
    requests = []
    namespace = dict(
        report={"failure_observation": {}},
        target=target,
        views=views,
        env={},
        read_registration=lambda target: {},
        current_session=lambda *args, **kwargs: selected,
        ProcessIdentity=ProcessIdentity,
        process_alive=process_alive,
        process_descends=process_descends,
        HARNESSES={
            "pi": SimpleNamespace(
                probe=lambda request: (
                    requests.append(request) or ProbeResult(True, Activity.IDLE, "synthetic SDK")
                )
            )
        },
        budget=lambda value: value,
        DEFAULT_TIMEOUT=15,
        GitHarnessError=GitHarnessError,
        _with_pty_pump=lambda callback, *args, **kwargs: callback(*args, **kwargs),
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    result = namespace["state"]()
    assert (result is not None) is (change == "current")
    assert len(requests) == (1 if change == "current" else 0)
    if requests:
        assert requests[0].session is selected
    assert not (workspace.work / ".selected.json.runtime").exists()


@pytest.mark.parametrize("payload", ["SEED", "NEW"])
@pytest.mark.parametrize("exit_code,text", [(0, "Message sent.\n"), (5, ""), (0, "unknown\n")])
def test_seed_and_resumed_message_consume_actual_completed_cli_output(payload, exit_code, text):
    from git_harness.defaults import DEFAULTS

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    tree = ast.parse(path.read_text())
    core = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "core")
    assertion = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Assert)
        and isinstance(n.test, ast.Compare)
        and isinstance(n.test.left, ast.Call)
        and isinstance(n.test.left.func, ast.Name)
        and n.test.left.func.id == "core"
        and len(n.test.left.args) == 2
        and isinstance(n.test.left.args[1], ast.Name)
        and n.test.left.args[1].id == payload
    )
    calls = []

    def run(argv, **options):
        calls.append((argv, options))
        return SimpleNamespace(returncode=exit_code, stdout=text, stderr="")

    namespace = {
        "sys": SimpleNamespace(executable="/synthetic/python"),
        "target": SimpleNamespace(path="/synthetic/target"),
        "DEFAULTS": DEFAULTS,
        "run_process": run,
        "report": {"actions": []},
        payload: "literal-" + payload,
    }
    program = compile(ast.Module(body=[core, assertion], type_ignores=[]), str(path), "exec")
    if exit_code == 0 and text == "Message sent.\n":
        exec(program, namespace)
    else:
        with pytest.raises(AssertionError):
            exec(program, namespace)
    assert len(calls) == 1 and calls[0][0][4:6] == ["message", "literal-" + payload]


@pytest.mark.parametrize("ready", [True, False])
def test_reload_completion_precedes_new_sdk_query_and_is_not_readiness(ready):
    path = Path(__file__).parents[1] / "native/pi/controller.py"
    main = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.Try))
    start = next(
        i
        for i, n in enumerate(main.body)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "reload_offset" for t in n.targets)
    )
    end = next(
        i
        for i, n in enumerate(main.body[start:], start)
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and isinstance(n.value.func, ast.Attribute)
        and n.value.func.attr == "quit"
    )
    events = []
    native = SimpleNamespace(session_id="same", owner="same", endpoints={"socket": "old"})

    def completion(offset):
        assert events == ["command"] and offset == 3
        events.append("complete")

    def idle():
        assert events == ["command", "complete"]
        events.append("sdk")
        if not ready:
            raise RuntimeError("actual SDK unavailable after completion")
        return native, object()

    namespace = {
        "a": SimpleNamespace(
            output=b"old",
            command=lambda command: events.append("command"),
            wait_reload_complete=completion,
            wait=lambda callback: callback(),
        ),
        "initial": SimpleNamespace(session_id="same", owner="same", endpoints={"socket": "old"}),
        "idle": idle,
        "original_endpoint": SimpleNamespace(exists=lambda: True),
        "read_workers": lambda *args: ["exact-worker"],
        "target": object(),
        "workers": ["exact-worker"],
        "asdict": lambda value: {},
        "report": {},
    }
    program = compile(ast.Module(body=main.body[start:end], type_ignores=[]), str(path), "exec")
    if ready:
        exec(program, namespace)
    else:
        with pytest.raises(RuntimeError, match="actual SDK unavailable"):
            exec(program, namespace)
    assert events == ["command", "complete", "sdk"]


@pytest.mark.parametrize("mode", ["complete", "bad-pair", "live", "replaced", "history-change"])
def test_postexit_pair_precedes_exact_external_fixture_cleanup(mode):
    from git_harness.history import SourceIdentity

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    main = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.Try))
    start = next(
        i
        for i, n in enumerate(main.body)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "post_exit" for t in n.targets)
    )
    end = next(
        i
        for i, n in enumerate(main.body[start + 1 :], start + 1)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "snapshot" for t in n.targets)
    )
    events = [
        SimpleNamespace(role=role, content=SimpleNamespace(text=text))
        for role, text in [
            ("user", "seed"),
            ("assistant", "TASK014_INSTALLED_REPLY_1"),
            ("user", "follow"),
            ("assistant", "TASK014_INSTALLED_REPLY_2"),
        ]
    ]
    if mode == "bad-pair":
        events.pop(0)
    snapshot = SimpleNamespace(events=events, source=SourceIdentity("pi", "same"))
    state = {"snapshot": snapshot, "cleaned": False}
    calls = []
    capture = (object(), {"exact": "proof"})

    def ended(identity):
        calls.append("ended")
        if mode == "live":
            raise RuntimeError("original process not ended")
        return True

    def cleanup(target, captures, timeout):
        assert captures == [capture] and timeout == 3
        calls.append("cleanup")
        if mode == "replaced":
            raise RuntimeError("captured resource changed")
        state["cleaned"] = True
        if mode == "history-change":
            state["snapshot"] = object()
        return True

    namespace = {
        "store": SimpleNamespace(snapshot=lambda: state["snapshot"]),
        "SEED": "seed",
        "FOLLOWUP": "follow",
        "SourceIdentity": SourceIdentity,
        "initial": SimpleNamespace(session_id="same"),
        "ended_timer": ended,
        "timer_identity": object(),
        "report": {},
        "asdict": lambda value: {},
        "timer_record": SimpleNamespace(identifier="captured"),
        "timer_capture": capture,
        "read_workers": lambda *args: [] if state["cleaned"] else [{"id": "captured"}],
        "stop_captured_workers": cleanup,
        "target": object(),
        "budget": lambda seconds: seconds,
    }
    program = compile(ast.Module(body=main.body[start:end], type_ignores=[]), str(path), "exec")
    if mode == "complete":
        exec(program, namespace)
    else:
        with pytest.raises((AssertionError, RuntimeError)):
            exec(program, namespace)
    assert calls == (
        [] if mode == "bad-pair" else ["ended"] if mode == "live" else ["ended", "cleanup"]
    )


@pytest.mark.parametrize(
    "change",
    [
        None,
        "selection",
        "history",
        "process",
        "receiving-foreign",
        "receiving-map",
        "receiving-action",
        "receiving-ended",
        "receiving-sdk-error",
        "receiving-old-loss",
        "receiving-foreign-loss",
        "receiving-canonical",
        "receiving-read-map",
        "receiving-parent-catchup",
        "receiving-idle-callback",
        "receiving-idle-sdk-callback",
        "receiving-sdk-sid",
        "receiving-idle-selection",
        "receiving-idle-action",
        "receiving-idle-import",
        "receiving-idle-source",
        "receiving-idle-profile",
        "receiving-idle-file",
        "receiving-idle-config",
        "receiving-underbaseline",
        "receiving-overread",
        "receiving-unknown-loss",
        "receiving-projection-loss",
    ],
)
def test_saved_choice_uses_real_core_pty_and_refuses_changed_basis(view_class, workspace, change):
    import textwrap

    from git_harness.cli import build_parser
    from git_harness.defaults import DEFAULTS, Environment
    from git_harness.history import HistoryConflict, HistoryStore, LossCounter, SourceIdentity
    from git_harness.history_origins import import_metadata
    from git_harness.processes import ProcessIdentity
    from git_harness.session import atomic_json, process_alive, read_registration, resolve_target

    environment = {
        **workspace.environment,
        "GIT_HARNESS_DIR": "state",
        "GIT_HARNESS_FILE": "record.json",
    }
    target = resolve_target(".", workspace.work, Environment.from_environ(environment), create=True)
    store = HistoryStore(target, Environment.from_environ(environment))
    path = Path(__file__).parents[1] / "native/pi/controller.py"
    tree = ast.parse(path.read_text())
    assignment = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "b" for t in n.targets)
        and isinstance(n.value, ast.Call)
        and isinstance(n.value.func, ast.Name)
        and n.value.func.id == "View"
    )
    emitted = dict(View=lambda name, argv: argv, target=target, sys=sys, DEFAULTS=DEFAULTS)
    exec(compile(ast.Module(body=[assignment], type_ignores=[]), str(path), "exec"), emitted)
    actual_arguments = emitted["b"][4:]
    parsed = build_parser().parse_args(actual_arguments)
    program = textwrap.dedent("""
        import json,os,sys,time
        from pathlib import Path
        sys.path.insert(0,sys.argv[1])
        from git_harness import launch
        from git_harness.history import (HistoryStore, SyncRequest, synchronize,
            PortableEvent, Provenance, MessageContent, EventKind, Role)
        from git_harness.harnesses.base import LaunchPlan
        from git_harness.cli import build_parser
        from git_harness.defaults import Environment
        from git_harness.session import atomic_json,resolve_target
        from git_harness.harnesses.base import Capability,Unsupported
        from git_harness.harnesses.pi.adapter import Adapter
        from git_harness.harnesses.pi import history,storage,read_context
        from git_harness.history_origins import preserve
        from git_harness.session import NativeSession
        root=Path.cwd()
        target=resolve_target('.',root,Environment.from_environ(os.environ),create=True)
        adapter=Adapter()
        adapter.discover=lambda req:Unsupported(Capability.DISCOVER,'file-only fixture')
        adapter.launch=lambda req:LaunchPlan((sys.executable,'-c','pass'),root,req.environment)
        sid_a='10000000-0000-4000-8000-000000000001'
        events=[PortableEvent('seed',Provenance('fixture','seed',0),
            EventKind.MESSAGE,MessageContent('saved context'),Role.USER),
            PortableEvent('reply',Provenance('fixture','seed',1),
            EventKind.MESSAGE,MessageContent('saved reply'),Role.ASSISTANT)]
        agent=read_context.agent_directory(os.environ,root)
        folder=storage.session_directory(agent,root)
        storage._directory(folder)
        path=folder/('2026-12-26T00-00-00-000Z_'+sid_a+'.jsonl')
        path.write_bytes(history.serialize(events,sid_a,root).data);path.chmod(0o600)
        native=NativeSession('pi',sid_a,root,history_path=path)
        from dataclasses import replace
        native=replace(native,history_context=read_context.encode(native,
            agent_dir=agent,session_file=path,session_dir=folder))
        target.path.parent.mkdir(parents=True,exist_ok=True)
        atomic_json(target.path,preserve(target,native,data={
            'agent_id':'chosen','harness':'pi','pi':{'session_id':sid_a}}))
        store=HistoryStore(target)
        synchronize(store,{'pi':adapter},dict(os.environ),SyncRequest(3))
        path.unlink()
        writes=[]
        original_write=adapter.write_history
        def delayed_write(request):
            (root/'import-entered').touch()
            while not (root/'allow-import').exists():time.sleep(.01)
            result=original_write(request);writes.append(result.session.session_id)
            return result
        adapter.write_history=delayed_write
        original_read=adapter.read_history
        def delayed_read(request):
            if request.session.session_id!=sid_a:
                (root/'readback-entered').touch()
                while not (root/'allow-readback').exists():time.sleep(.01)
            return original_read(request)
        adapter.read_history=delayed_read
        print('CHOICE_READY',flush=True)
        arguments=build_parser().parse_args(sys.argv[2:])
        requested=resolve_target(arguments.target,root,Environment.from_environ(os.environ))
        _,prepared=launch.prepare(requested,HistoryStore(requested),{'pi':adapter},dict(os.environ),
            'pi',3,preview=False,warning=lambda text:None)
        (root/'result.json').write_text(json.dumps({'sid':prepared.session_id,
            'writes':len(writes)}))
        while not (root/'finish').exists():time.sleep(.01)
    """)
    from git_harness.harnesses.pi import native

    view_class.update(
        env=environment,
        target=target,
        store=store,
        ProcessIdentity=ProcessIdentity,
        process_alive=process_alive,
        read_registration=read_registration,
        import_metadata=import_metadata,
        # Reuse the actual process-environment reader, no Native query/input.
        runtime_environment=lambda identity: (
            native._darwin_environment(identity.pid)
            if sys.platform == "darwin"
            else __import__("psutil").Process(identity.pid).environ()
        ),
    )
    root = str(Path(__file__).parents[2])
    view = view_class["View"]("B", [sys.executable, "-I", "-c", program, root, *actual_arguments])
    born = view.birth
    try:
        view.wait(lambda: b"CHOICE_READY" in view.output)
        resolved = resolve_target(
            parsed.target, workspace.work, Environment.from_environ(environment)
        )
        assert (
            resolved.path == target.path and resolved.launch_directory == target.launch_directory
        ), "emitted B target changed the Native cwd"
        prompt = b"Latest Native history is unavailable. Continue from saved history? [y/N] "
        view.wait(lambda: prompt in view.output)
        data, pin = read_registration(target), store.pin()
        if change == "selection":
            atomic_json(target.path, {**data, "pi": {**data["pi"], "session_id": "foreign"}})
        elif change == "history":
            with store.writer() as writer:
                writer.collect(SourceIdentity("pi", "other"), (), losses=(LossCounter("extra", 1),))
        elif change == "process":
            view.birth += 1
        if change is None or change.startswith("receiving-"):
            from dataclasses import asdict, replace

            from git_harness import launch
            from git_harness.errors import GitHarnessError
            from git_harness.harnesses.base import (
                Activity,
                Capability,
                DiscoverResult,
                ProbeResult,
                ReadHistoryResult,
                Unsupported,
            )
            from git_harness.harnesses.pi.adapter import Adapter
            from git_harness.session import NativeSession, RuntimeOwner, current_session, register

            baseline = store.snapshot()
            baseline_index = store._index()
            view.choose_saved_history(data, pin)
            view.wait(lambda: (workspace.work / "import-entered").exists())
            calls = {
                "old": False,
                "candidate": False,
                "copied": False,
                "published": False,
                "sdk": 0,
                "read": 0,
            }
            original_read = read_registration
            registration_observations = []
            sdk_observation_end = []
            original_pump = view.pump
            adapter = Adapter()
            owning_read = adapter.read_history

            def read_receiving(request):
                calls["read"] += 1
                result = owning_read(
                    replace(request, session=replace(request.session, owner=None, endpoints={}))
                )
                if not isinstance(result, ReadHistoryResult):
                    return result
                assert result.losses
                if change == "receiving-read-map":
                    changed = original_read(target)
                    metadata = import_metadata(changed["pi"])
                    copied = metadata["imports"][changed["pi"]["session_id"]]
                    copied["native"][next(iter(copied["native"]))] = "0" * 64
                    changed["pi"]["history_import"] = json.dumps(metadata)
                    atomic_json(target.path, changed)
                if change == "receiving-idle-sdk-callback":
                    return replace(
                        result,
                        session=replace(request.session, history_path=result.session.history_path),
                    )
                return replace(result, session=request.session)

            adapter.read_history = read_receiving
            view_class["HARNESSES"] = {"pi": adapter}

            def observe(target):
                registration_observations.append(None)
                selected = original_read(target)
                if selected["pi"]["session_id"] == data["pi"]["session_id"]:
                    calls["old"] = True
                elif import_metadata(selected["pi"])["unresolved"] is not None:
                    calls["candidate"] = True
                else:
                    calls["copied"] = True
                return selected

            view_class["read_registration"] = observe

            def discovery(request):
                selected = original_read(target)
                if request.launch_process is None and not request.endpoints:
                    return Unsupported(Capability.DISCOVER, "not published")
                return DiscoverResult(
                    NativeSession(
                        "pi",
                        selected["pi"]["session_id"],
                        workspace.work,
                        {"socket": str(workspace.work / "current.sock")},
                        owner=RuntimeOwner("chosen", ProcessIdentity(view.pid, born)),
                        history_context=selected["pi"]["history_context"],
                        history_path=(
                            None
                            if change == "receiving-idle-sdk-callback"
                            else Path(selected["pi"]["history_path"])
                        ),
                    ),
                    ("actual owned Python frontend",),
                )

            adapter.discover = discovery

            def publish_after_observation():
                original_pump()
                if calls["old"]:
                    (workspace.work / "allow-import").touch()
                if calls["candidate"]:
                    (workspace.work / "allow-readback").touch()
                if (
                    not calls["copied"]
                    or calls["published"]
                    or not (workspace.work / "result.json").exists()
                ):
                    return
                selected = original_read(target)
                sid = selected["pi"]["session_id"]
                if (
                    change == "receiving-idle-sdk-callback"
                    and not (workspace.work / "result.json").exists()
                ):
                    return  # Real launch cannot publish its frontend before prepare returns.
                # Native may append context after Core's import readback, before its next tick.
                native_path = Path(selected["pi"]["history_path"])
                records = [json.loads(line) for line in native_path.read_text().splitlines()]
                assert all(record.get("id") != "c0ffee01" for record in records)
                context = {
                    "type": "thinking_level_change",
                    "id": "c0ffee01",
                    "parentId": records[-1]["id"],
                    "timestamp": records[-1]["timestamp"],
                    "thinkingLevel": "low",
                }
                with native_path.open("ab") as stream:
                    stream.write((json.dumps(context) + "\n").encode())
                observed = discovery(
                    SimpleNamespace(launch_process=ProcessIdentity(view.pid, born))
                )
                # Callback cannot select a new action endpoint; the owning parent must publish it.
                with pytest.raises(GitHarnessError) as rejected:
                    register(target, observed.session, adapter, 3, select=False)
                assert rejected.value.code == "owner_changed"
                assert original_read(target) == selected
                child = SimpleNamespace(poll=lambda: view.status)
                captured = launch.wait_registration(
                    target,
                    selected,
                    SimpleNamespace(harness="pi", session_id=sid),
                    child,
                    ProcessIdentity(view.pid, born),
                    adapters={"pi": adapter},
                    environment=environment,
                    timeout=3,
                )
                assert captured.session_id == sid and captured.owner.process.pid == view.pid
                calls["published"] = True
                if change in {"receiving-parent-catchup", "receiving-idle-sdk-callback"}:
                    before_checkpoint = original_read(target)
                    launch.checkpoint_running(
                        target,
                        store,
                        {"pi": adapter},
                        environment,
                        captured,
                        ProcessIdentity(view.pid, born),
                        3,
                    )
                    assert original_read(target) == before_checkpoint
                changed = original_read(target)
                if change == "receiving-foreign":
                    changed["pi"]["session_id"] = "third"
                elif change == "receiving-map":
                    metadata = import_metadata(changed["pi"])
                    metadata["imports"][sid]["canonical"] = ["different"]
                    changed["pi"]["history_import"] = json.dumps(metadata)
                elif change == "receiving-action":
                    changed["pi"]["unexpected_action"] = "foreign"
                elif change == "receiving-old-loss":
                    index = store._index()
                    original_key = SourceIdentity("pi", data["pi"]["session_id"]).key
                    index["sessions"][original_key]["source_losses"][0]["count"] += 1
                    atomic_json(store.index_path, index)
                elif change == "receiving-foreign-loss":
                    with store.writer() as writer:
                        writer.collect(
                            SourceIdentity("pi", "foreign"),
                            (),
                            losses=(LossCounter("unexpected", 1),),
                        )
                elif change in {
                    "receiving-underbaseline",
                    "receiving-overread",
                    "receiving-unknown-loss",
                    "receiving-projection-loss",
                }:
                    from collections import Counter

                    index = store._index()
                    current = index["sessions"][SourceIdentity("pi", sid).key]
                    if change == "receiving-projection-loss":
                        current["projection_losses"][0]["count"] += 1
                    elif change == "receiving-unknown-loss":
                        current["source_losses"].append({"reason": "pi.unknown_loss", "count": 1})
                    else:
                        current["source_losses"][0]["count"] += (
                            -1 if change == "receiving-underbaseline" else 1
                        )
                    counters = Counter(
                        {loss["reason"]: loss["count"] for loss in baseline_index["losses"]}
                    )
                    counters.update(
                        {loss["reason"]: loss["count"] for loss in current["source_losses"]}
                    )
                    index["losses"] = [
                        {"reason": reason, "count": count}
                        for reason, count in sorted(counters.items())
                    ]
                    atomic_json(store.index_path, index)
                elif change == "receiving-canonical":
                    from git_harness.history import (
                        EventKind,
                        MessageContent,
                        PortableEvent,
                        Provenance,
                        Role,
                        canonical_event_id,
                    )

                    provenance = Provenance("fixture", "foreign", 0)
                    with store.writer() as writer:
                        writer.collect(
                            SourceIdentity("fixture", "foreign"),
                            (
                                PortableEvent(
                                    canonical_event_id(provenance),
                                    provenance,
                                    EventKind.MESSAGE,
                                    MessageContent("foreign"),
                                    Role.USER,
                                ),
                            ),
                        )
                elif change == "receiving-ended":
                    (workspace.work / "finish").touch()
                    while view.status is None:
                        original_pump()
                if change in {"receiving-foreign", "receiving-map", "receiving-action"}:
                    atomic_json(target.path, changed)

            def actual_idle():
                calls["sdk"] += 1
                if change == "receiving-sdk-error":
                    raise RuntimeError("actual SDK error remains fatal")
                selected = original_read(target)
                captured = current_session(
                    target, {"pi": adapter}, 3, data=selected, environment=environment
                )
                if change == "receiving-idle-sdk-callback":
                    before_callback = original_read(target)
                    from git_harness.harnesses.pi import read_context, registration

                    # Execute the real callback's pure session construction.
                    # Its endpoint transport qualification is controlled here;
                    # the owning registration suite covers that boundary itself.
                    callback_tree = ast.parse(Path(registration.__file__).read_text())
                    callback_function = next(
                        node
                        for node in callback_tree.body
                        if isinstance(node, ast.FunctionDef) and node.name == "registration"
                    )
                    construction = [
                        node
                        for node in callback_function.body
                        if isinstance(node, ast.Assign)
                        and any(
                            isinstance(name, ast.Name) and name.id == "session"
                            for name in node.targets
                        )
                    ]
                    producer = dict(
                        vars(registration),
                        context={
                            key: str(value) if isinstance(value, Path) else value
                            for key, value in read_context.decode(captured).items()
                        },
                        path=Path(captured.endpoints["socket"]),
                        target=target,
                        identity=captured.owner.process,
                    )
                    exec(
                        compile(
                            ast.Module(body=construction, type_ignores=[]),
                            registration.__file__,
                            "exec",
                        ),
                        producer,
                    )
                    assert (
                        producer["session"].history_path
                        == read_context.decode(captured)["session_file"]
                    )
                    register(target, producer["session"], adapter, 3, select=False)
                    after_callback = original_read(target)
                    assert set(after_callback["pi"]) - set(before_callback["pi"]) == {
                        "history_path"
                    }
                    assert {
                        key: value
                        for key, value in after_callback["pi"].items()
                        if key != "history_path"
                    } == before_callback["pi"]
                    assert after_callback["pi"]["history_path"] == str(
                        read_context.decode(captured)["session_file"]
                    )
                if change == "receiving-idle-callback":
                    before_callback = original_read(target)
                    register(target, captured, adapter, 3, select=False)
                    assert original_read(target) == before_callback, (
                        "owning callback changed the verified receiving basis"
                    )
                if change == "receiving-idle-selection":
                    changed = original_read(target)
                    changed["pi"]["session_id"] = "foreign"
                    atomic_json(target.path, changed)
                if change in {
                    "receiving-idle-action",
                    "receiving-idle-import",
                    "receiving-idle-source",
                    "receiving-idle-profile",
                    "receiving-idle-file",
                    "receiving-idle-config",
                }:
                    changed = original_read(target)
                    if change == "receiving-idle-action":
                        changed["pi"]["socket"] += ".foreign"
                    elif change == "receiving-idle-import":
                        metadata = import_metadata(changed["pi"])
                        imported = metadata["imports"][captured.session_id]
                        imported["native"][next(iter(imported["native"]))] = "0" * 64
                        changed["pi"]["history_import"] = json.dumps(metadata)
                    elif change == "receiving-idle-source":
                        changed["pi"]["history_path"] += ".foreign"
                    elif change in {"receiving-idle-profile", "receiving-idle-file"}:
                        origin = json.loads(changed["pi"]["history_context"])
                        if change == "receiving-idle-profile":
                            origin["agent_directory"] += ".foreign"
                        else:
                            origin["session_file"] += ".foreign"
                            changed["pi"]["history_path"] = origin["session_file"]
                        changed["pi"]["history_context"] = json.dumps(origin)
                    else:
                        changed["unrelated"] = {"session_id": "foreign"}
                    atomic_json(target.path, changed)
                sdk_observation_end.append(len(registration_observations))
                return (
                    replace(captured, session_id="foreign")
                    if change == "receiving-sdk-sid"
                    else captured,
                    ProbeResult(True, Activity.IDLE, "owning current observation"),
                )

            view.pump = publish_after_observation
            view_class["idle"] = actual_idle
            if change in {
                None,
                "receiving-parent-catchup",
                "receiving-idle-callback",
                "receiving-idle-sdk-callback",
            }:
                receiving_call = next(
                    n
                    for n in ast.walk(ast.parse(path.read_text()))
                    if isinstance(n, ast.Assign)
                    and isinstance(n.targets[0], ast.Tuple)
                    and any(
                        isinstance(t, ast.Name) and t.id == "receiving" for t in n.targets[0].elts
                    )
                )
                consumer = dict(
                    view_class,
                    b=view,
                    chosen=data,
                    choice_pin=pin,
                    snapshot=baseline,
                    choice_index=baseline_index,
                )
                exec(
                    compile(ast.Module(body=[receiving_call], type_ignores=[]), str(path), "exec"),
                    consumer,
                )
                receiving, result = consumer["receiving"], consumer["_"]
                assert receiving.owner.process.pid == view.pid and result.available is True
                if change == "receiving-idle-sdk-callback":
                    facts = view_class["report"]["failure_observation"]
                    assert facts["receiving_registration_matches"] is False
                    assert facts["receiving_source_matches"] is False
                    assert facts["receiving_source_equivalent"] is True
                    assert facts["receiving_read_registration_matches"] is False
                    assert facts["receiving_read_source_equivalent"] is True
                assert calls == {
                    "old": True,
                    "candidate": True,
                    "copied": True,
                    "published": True,
                    "sdk": 1,
                    "read": 2
                    if change in {"receiving-parent-catchup", "receiving-idle-sdk-callback"}
                    else 1,
                }
                from git_harness.history import SyncRequest, synchronize

                adapter.write_history = lambda request: pytest.fail("receiving B recreated")
                synced = synchronize(
                    store, {"pi": adapter}, environment, SyncRequest(3, harness="pi")
                )
                settled, settled_pin = store.snapshot(), store.pin()
                repeated = synchronize(
                    store, {"pi": adapter}, environment, SyncRequest(3, harness="pi")
                )
                assert (
                    synced.target_session_id == repeated.target_session_id == receiving.session_id
                )
                assert synced.added_count == repeated.added_count == 0 and not repeated.changed
                assert store.snapshot() == settled and store.pin() == settled_pin
                assert store._index()["sessions"][SourceIdentity("pi", receiving.session_id).key][
                    "source_losses"
                ] == [asdict(loss) for loss in consumer["receiving_losses"]]
                with pytest.raises(HistoryConflict):
                    store.check_pin(pin)  # Actual required Pi omission losses changed the index.
                rows = store._index()["sessions"]
                assert all(rows[key] == row for key, row in baseline_index["sessions"].items())
                result = json.loads((workspace.work / "result.json").read_text())
                assert (
                    result["sid"] == receiving.session_id != data["pi"]["session_id"]
                    and result["writes"] == 1
                )
                (workspace.work / "finish").touch()
                view.wait(lambda: view.status is not None)
                assert os.waitstatus_to_exitcode(view.status) == 0
            else:
                with pytest.raises(
                    RuntimeError if change == "receiving-sdk-error" else AssertionError
                ):
                    view.wait_receiving(data, pin, baseline, baseline_index)
                assert calls["published"]
                assert calls["sdk"] == (
                    1
                    if change
                    in {
                        "receiving-sdk-error",
                        "receiving-sdk-sid",
                        "receiving-idle-selection",
                        "receiving-idle-action",
                        "receiving-idle-import",
                        "receiving-idle-source",
                        "receiving-idle-profile",
                        "receiving-idle-file",
                        "receiving-idle-config",
                        "receiving-read-map",
                        "receiving-overread",
                        "receiving-unknown-loss",
                    }
                    else 0
                )
                assert calls["read"] == (
                    1
                    if change
                    in {"receiving-read-map", "receiving-overread", "receiving-unknown-loss"}
                    else 0
                )
                facts = view_class["report"]["failure_observation"]
                if change == "receiving-sdk-sid":
                    assert facts["receiving_sid_matches"] is False
                    assert "receiving_registration_matches" not in facts
                    assert len(registration_observations) == sdk_observation_end[-1]
                elif change == "receiving-idle-selection":
                    assert facts["receiving_sid_matches"] is True
                    assert facts["receiving_registration_matches"] is False
                    assert facts["receiving_selected_sid_matches"] is False
                    assert (
                        facts["receiving_actions_match"]
                        is facts["receiving_source_matches"]
                        is True
                    )
                elif change in {
                    "receiving-idle-action",
                    "receiving-idle-import",
                    "receiving-idle-source",
                    "receiving-idle-profile",
                    "receiving-idle-file",
                    "receiving-idle-config",
                }:
                    assert facts["receiving_sid_matches"] is True
                    assert facts["receiving_registration_matches"] is False
                    component = {
                        "receiving-idle-action": "receiving_actions_match",
                        "receiving-idle-import": "receiving_import_matches",
                        "receiving-idle-source": "receiving_source_matches",
                        "receiving-idle-profile": "receiving_source_matches",
                        "receiving-idle-file": "receiving_source_matches",
                        "receiving-idle-config": "receiving_top_matches",
                    }[change]
                    assert facts[component] is False
                if change == "receiving-sdk-sid" or change.startswith("receiving-idle-"):
                    from tests.support.native_isolation import record_failure

                    public = record_failure(
                        workspace.root, "pi", {"controller": view_class["report"]}
                    )
                    assert (
                        public["observation"]["receiving_sid_matches"]
                        is facts["receiving_sid_matches"]
                    )
                    assert all(
                        type(value) is bool
                        for key, value in public["observation"].items()
                        if key.startswith("receiving_")
                    )
                    assert "foreign" not in json.dumps(public) and str(
                        target.path
                    ) not in json.dumps(public)
            assert view_class["report"]["actions"] == [
                {"saved-history-choice": "B", "answer": "yes"}
            ]
        else:
            with pytest.raises(HistoryConflict if change == "history" else AssertionError):
                view.choose_saved_history(data, pin)
            assert not (workspace.work / "result.json").exists()
            assert view_class["report"]["actions"] == []
            assert list(Path(data["pi"]["history_path"]).parent.glob("*.jsonl")) == []
    finally:
        view.birth = born
        view_class["cleaning_up"] = True
        view.close()


@pytest.mark.parametrize(
    "published", [False, True, "publishing", "publishing-outer", "corrupt", "identity-conflict"]
)
def test_managed_common_turns_are_required_before_explicit_sync(tmp_path, monkeypatch, published):
    from dataclasses import replace

    from git_harness.errors import GitHarnessError
    from git_harness.history import (
        EventKind,
        HistoryConflict,
        HistoryStore,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
        SourceIdentity,
        canonical_event_id,
        encode_event,
    )
    from git_harness.session import Target

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    main = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.Try))
    start = next(
        i
        for i, n in enumerate(main.body)
        if isinstance(n, ast.FunctionDef) and n.name == "managed_completed_turns"
    )
    end = next(
        i
        for i, n in enumerate(main.body[start:], start)
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and isinstance(n.value.func, ast.Name)
        and n.value.func.id == "core"
        and n.value.args[0].value == "timer"
    )
    target = Target(tmp_path / "agent.json", tmp_path)
    store = HistoryStore(target)
    store.enable()
    sid = "10000000-0000-4000-8000-000000000001"
    texts = ("seed", "TASK014_INSTALLED_REPLY_1", "followup", "TASK014_INSTALLED_REPLY_2")
    if published:
        events = tuple(
            PortableEvent(
                canonical_event_id(Provenance("pi", sid, i)),
                Provenance("pi", sid, i),
                EventKind.MESSAGE,
                MessageContent(text),
                Role.USER if i % 2 == 0 else Role.ASSISTANT,
            )
            for i, text in enumerate(texts)
        )
        with store.writer(create=True) as writer:
            writer.collect(
                SourceIdentity("pi", sid),
                events[:2] if published in {"publishing", "publishing-outer"} else events,
            )
    publisher = store
    store = HistoryStore(target)
    observation = {"calls": 0, "published": False}
    if published in {"publishing", "publishing-outer"}:
        original_observation = store._observation

        def concurrent_publication():
            observation["calls"] += 1
            boundary = 2 if published == "publishing-outer" else 3
            if observation["calls"] == boundary:
                with publisher.writer(create=True) as writer:
                    writer.collect(SourceIdentity("pi", sid), events)
                observation["published"] = True
            return original_observation()

        monkeypatch.setattr(store, "_observation", concurrent_publication)
    elif published == "corrupt":
        next(store.index_path.parent.glob("*.jsonl")).write_bytes(b"{corrupt\n")
    elif published == "identity-conflict":
        path = next(store.index_path.parent.glob("*.jsonl"))
        with path.open("ab") as stream:
            stream.write(
                encode_event(replace(events[0], content=MessageContent("changed payload")))
            )
    calls = []

    def wait(callback):
        value = callback()
        if published in {"publishing", "publishing-outer"}:
            assert value is None and observation["published"]
            value = callback()
        if value is None:
            raise TimeoutError("managed publication never arrived")
        return value

    def core(*args):
        assert args == ("sync", "--json")
        assert len(store.snapshot().events) == 4
        calls.append("explicit-repeat")

    namespace = dict(
        store=store,
        initial=SimpleNamespace(session_id=sid),
        SEED="seed",
        FOLLOWUP="followup",
        a=SimpleNamespace(wait=wait),
        core=core,
        report={},
        HistoryConflict=HistoryConflict,
    )
    program = compile(ast.Module(body=main.body[start:end], type_ignores=[]), str(path), "exec")
    if published in {"corrupt", "identity-conflict"}:
        with pytest.raises(GitHarnessError) as caught:
            exec(program, namespace)
        assert caught.value.code == (
            "invalid_history" if published == "corrupt" else "history_conflict"
        )
        assert not calls
    elif published:
        exec(program, namespace)
        assert (
            calls == ["explicit-repeat"]
            and namespace["report"]["managed_history_before_explicit_sync"] == 4
        )
    else:
        with pytest.raises(TimeoutError, match="managed publication"):
            exec(program, namespace)
        assert not calls


@pytest.mark.parametrize("sid_matches", [False, True])
def test_receiving_guard_diagnostic_failure_preserves_short_circuit_and_primary(sid_matches):
    from git_harness.session import HISTORY_FIELDS, action_endpoints

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    tree = ast.parse(path.read_text())
    wait = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "wait_receiving"
    )
    ready = next(
        node for node in wait.body if isinstance(node, ast.FunctionDef) and node.name == "ready"
    )
    start = next(
        index
        for index, node in enumerate(ready.body)
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "receiving" for target in node.targets
        )
    )
    end = next(
        index
        for index, node in enumerate(ready.body[start:], start)
        if isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Attribute)
        and node.value.func.attr == "current_process"
    )

    class FailedObserver(dict):
        def setdefault(self, *args):
            raise OSError("PRIVATE_OBSERVER_FAILURE")

    expected = {
        "agent_id": "expected",
        "harness": "pi",
        "pi": {"session_id": "expected", "socket": "one"},
    }
    reads = []

    def current(target):
        reads.append(target)
        return {**expected, "pi": {"session_id": "expected", "socket": "different"}}

    namespace = dict(
        result=(SimpleNamespace(session_id="expected" if sid_matches else "foreign"), None),
        same_source_registration=lambda *args: False,
        sid="expected",
        report=FailedObserver(),
        suppress=contextlib.suppress,
        read_registration=current,
        target=object(),
        data=expected,
        section=expected["pi"],
        addresses=action_endpoints(expected["pi"]),
        HISTORY_FIELDS=HISTORY_FIELDS,
        action_endpoints=action_endpoints,
    )
    with pytest.raises(AssertionError) as primary:
        exec(
            compile(ast.Module(body=ready.body[start:end], type_ignores=[]), str(path), "exec"),
            namespace,
        )
    assert primary.value.__context__ is None
    assert len(reads) == int(sid_matches)
