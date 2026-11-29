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


@pytest.fixture
def view_class(tmp_path):
    path = Path(__file__).with_name("reconcile-b-controller.py")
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
        "reconcile-b-controller.py",
        "reconcile-b-native.py",
        "run-reconcile-b-native.py",
    ):
        path = Path(__file__).with_name(name)
        compile(path.read_text(), str(path), "exec")


@pytest.mark.parametrize("tamper, primary_timeout", [(False, False), (False, True), (True, False)])
def test_launcher_removes_owned_container_after_evidence_export_timeout(
    tmp_path, monkeypatch, tamper, primary_timeout
):
    source = Path(__file__).with_name("run-reconcile-b-native.py")
    spec = importlib.util.spec_from_file_location("fixture_native_launcher", source)
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    work = tmp_path / "works"
    artifacts = work / "dist/task014-former-origin"
    artifacts.mkdir(parents=True)
    (artifacts / "fixture.whl").write_bytes(b"not installed: fake Docker transport")
    (work / "pyproject.toml").write_text("fixture")
    fixture_archive = work / "dist/task014-reconcile-b-fixture/source-B.tar"
    fixture_archive.parent.mkdir(parents=True)
    fixture_archive.write_bytes(b"fake archive, not extracted by fake Docker")
    probe = tmp_path / "probes/TASK-014"
    probe.mkdir(parents=True)
    for name in ("reconcile-b-controller.py", "reconcile-b-native.py"):
        (probe / name).write_text("not executed")
    (probe / source.name).write_bytes(source.read_bytes())
    frozen = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in probe.iterdir()}
    frozen["source-B.tar"] = hashlib.sha256(fixture_archive.read_bytes()).hexdigest()
    frozen["fixture.whl"] = hashlib.sha256((artifacts / "fixture.whl").read_bytes()).hexdigest()
    (probe / "reconcile-b-preflight-hashes.json").write_text(json.dumps(frozen))
    calls = []

    def fake_run(argv, **options):
        calls.append(argv)
        if argv[:2] == ["docker", "create"]:
            output = "owned-fixture-container\n"
        elif argv[:2] == ["docker", "inspect"]:
            output = json.dumps([{"Mounts": [], "HostConfig": {"NetworkMode": "none"}}])
        elif "/tmp/reconcile-b-native.py" in argv and primary_timeout:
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
        (probe / "reconcile-b-controller.py").write_text("changed after frozen hash")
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
        assert "/tmp/reconcile-b-native.py" in report["error"]
        first = timeouts[0]["partial_ordinal"]
        assert (probe / f"fake-result/timeout-{first}.stdout").read_text() == "primary-out"
        assert (probe / f"fake-result/timeout-{first}.stderr").read_text() == "primary-err"
    ordinal = timeouts[-1]["partial_ordinal"]
    assert (probe / f"fake-result/timeout-{ordinal}.stdout").read_text() == "partial-out"
    assert (probe / f"fake-result/timeout-{ordinal}.stderr").read_text() == "partial-err"


@pytest.fixture
def native_checks():
    path = Path(__file__).with_name("reconcile-b-native.py")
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


def test_every_request_is_rejected_in_zero_HTTP_scope(native_checks, tmp_path):
    path = Path(__file__).with_name("reconcile-b-native.py")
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
    assert len(rejected) == 2 and not fixed


@pytest.fixture
def installed_fixture(native_checks, tmp_path, monkeypatch):
    from importlib import metadata

    source = Path(__file__).parents[2] / "works/dist/task014-former-origin"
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
    path = Path(__file__).with_name("reconcile-b-controller.py")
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

    tree = ast.parse(Path(__file__).with_name("reconcile-b-controller.py").read_text())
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
def test_qualified_B_fixture_copies_exact_metadata_and_native_bytes(
    native_checks, tmp_path, tamper
):
    archive = Path(__file__).parents[2] / "works/dist/task014-reconcile-b-fixture/source-B.tar"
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
        assert len(copied) == 15
        assert (tmp_path / "work/selected/agent.json").read_bytes() == metadata.read_bytes()
        for name, expected in copied.items():
            assert hashlib.sha256((fixture / name).read_bytes()).hexdigest() == expected


def test_zero_request_mock_refuses_even_a_valid_prior_turn(tmp_path, monkeypatch):
    from urllib.error import HTTPError
    from urllib.request import Request, urlopen

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "works"))
    from tests.support.offline_provider import offline_provider

    with offline_provider(steps=(), max_requests=0) as provider:
        request = Request(
            provider.url + "/v1/chat/completions",
            data=json.dumps(main_body(3)).encode(),
            headers={"Content-Type": "application/json"},
        )
        with pytest.raises(HTTPError) as rejected:
            urlopen(request, timeout=2)
        rejected.value.close()
        assert not provider.requests and provider.rejections
        with pytest.raises(AssertionError):
            provider.assert_clean()
