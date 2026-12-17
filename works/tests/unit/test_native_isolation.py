import errno
import json
import subprocess
from types import SimpleNamespace

import pytest

from tests.support import native_isolation
from tests.support.native_isolation import IsolationUnavailable, audit_network, confinement_command

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("in_controller", [False, True])
def test_codex_command_outcomes_use_same_persisted_failure_with_only_closed_fields(
    tmp_path, in_controller
):
    output = tmp_path / "private"
    output.mkdir()
    rows = [
        {
            "event_name": "SessionEnd",
            "source": "user",
            "display_order": 17,
            "command_outcome": "completed",
        },
        {
            "event_name": "SessionStart",
            "source": "user",
            "display_order": 2,
            "command_outcome": "wait_error",
        },
    ]
    report = {"controller": {}}
    (report["controller"] if in_controller else report)["hook_commands"] = rows
    facts = native_isolation.record_failure(output, "codex", report)
    assert facts["hook_commands"] == rows
    assert json.loads((output.parent / "native-failure.json").read_text()) == facts
    assert not {"success", "exit_code", "handler", "command", "payload"} & facts.keys()
    assert "hook_commands" not in native_isolation.record_failure(output, "other", report)


@pytest.mark.parametrize(
    "value",
    [
        None,
        {},
        "SECRET",
        [None],
        ["SECRET"],
        [{"event_name": "SessionStart", "source": "user", "display_order": 0}],
        *[
            [
                {
                    "event_name": "SessionStart",
                    "source": "user",
                    "display_order": 0,
                    "command_outcome": "completed",
                    **patch,
                }
            ]
            for patch in [
                {"event_name": []},
                {"event_name": "SECRET"},
                {"source": "SECRET"},
                {"display_order": True},
                {"display_order": -1},
                {"display_order": 256},
                {"display_order": "0"},
                {"command_outcome": []},
                {"command_outcome": "SECRET"},
                {"payload": "SECRET"},
                {"exit_code": 0},
            ]
        ],
        [
            {
                "event_name": "SessionEnd",
                "source": "user",
                "display_order": 0,
                "command_outcome": "timeout",
            }
        ]
        * 33,
    ],
)
def test_codex_failure_rejects_invalid_command_projection(tmp_path, value):
    output = tmp_path / "private"
    output.mkdir()
    facts = native_isolation.record_failure(output, "codex", {"hook_commands": value})
    assert "hook_commands" not in facts
    assert "SECRET" not in (output.parent / "native-failure.json").read_text()


def test_codex_absent_or_empty_receipt_never_claims_success(tmp_path):
    output = tmp_path / "private"
    output.mkdir()
    assert "hook_commands" not in native_isolation.record_failure(output, "codex", {})
    facts = native_isolation.record_failure(output, "codex", {"hook_commands": []})
    assert facts["hook_commands"] == []
    assert "success" not in facts and "exit_code" not in facts


@pytest.mark.parametrize(
    "name", ["config", "prime", "message", "sync", "stop", "watcher", "timer", "configure"]
)
def test_failure_export_uses_only_actual_fixed_command_names(tmp_path, name):
    output = tmp_path / "private"
    output.mkdir()
    facts = native_isolation.record_failure(
        output,
        "antigravity-checkpoint",
        {"controller": {"failure_observation": {"failed_command": name, "command_returncode": 1}}},
    )
    expected = {"command_returncode": 1}
    if name != "configure":
        expected["failed_command"] = name
    assert facts["observation"] == expected


def test_codex_failure_persists_closed_actual_view_and_unattributed_target_facts(tmp_path):
    output = tmp_path / "case" / "private"
    output.mkdir(parents=True)
    report = {
        "result": "failed",
        "controller": {
            "result": "failed",
            "views": [
                {
                    "name": "SECRET",
                    "transcript": "SECRET",
                    "exit": 5,
                    "expected_close_exit": 0,
                    "quit_echo_observed": True,
                    "quit_enter_sent": True,
                    "close_warnings": {"final_sync_warning": False, "private": "SECRET"},
                }
            ],
        },
        "retained_target_diagnostics_unattributed": {
            "target_a": {"status": "present", "final_sync_warning": True, "raw": "SECRET"},
            "SECRET": {"status": "present"},
        },
    }
    facts = native_isolation.record_failure(output, "codex", report)
    assert facts["controller_details"]["last_view"] == {
        "exit": 5,
        "exit_known": True,
        "expected_exit": 0,
        "quit_echo_observed": True,
        "quit_enter_sent": True,
        "warnings": {"final_sync_warning": False},
    }
    assert facts["retained_target_diagnostics_unattributed"] == {
        "target_a": {"status": "present", "final_sync_warning": True}
    }
    persisted = (output.parent / "native-failure.json").read_text()
    assert "SECRET" not in persisted and json.loads(persisted) == facts
    other = native_isolation.record_failure(output, "other", report)
    assert (
        "controller_details" not in other
        and "retained_target_diagnostics_unattributed" not in other
    )
    assert native_isolation.record_failure(output, "codex", {**report, "result": "passed"}) == {}


def test_failure_export_keeps_only_source_locations_and_scalar_process_facts(tmp_path):
    output = tmp_path / "case" / "private"
    output.mkdir(parents=True)
    secret = "NEVER_EXPORT_PRIVATE_BUFFER"
    facts = native_isolation.record_failure(
        output,
        "codex",
        {
            "result": "failed",
            "provider_body": secret,
            "controller": {
                "error": f"AssertionError({secret})",
                "failure_observation": {
                    "worker_started": True,
                    "private": secret,
                    "failed_command": secret,
                },
                "traceback": (
                    f'File "/private/{secret}/controller.py", line 386, in finish\n{secret}'
                ),
                "closing_worker": {
                    "pid": 71,
                    "alive": True,
                    "birth_matches": True,
                    "status": "zombie",
                    "argv": secret,
                },
            },
        },
        stderr=secret.encode(),
    )
    encoded = (output.parent / "native-failure.json").read_text()
    assert len(encoded.encode()) <= 2048 and secret not in encoded
    assert json.loads(encoded) == facts
    assert facts["observation"] == {"worker_started": True}
    assert facts["frames"] == [{"file": "controller.py", "line": 386, "function": "finish"}]
    assert facts["closing_worker"] == {
        "pid": 71,
        "alive": True,
        "birth_matches": True,
        "status": "zombie",
    }
    passed = tmp_path / "passed" / "private"
    passed.mkdir(parents=True)
    assert native_isolation.record_failure(passed, "codex", {"result": "passed"}) == {}
    assert not (passed.parent / "native-failure.json").exists()


def test_os_confinement_is_explicit_and_never_falls_back_to_unconfined():
    command = ["/python", "native.py"]
    mac = confinement_command("darwin", command, {"sandbox-exec": "/sandbox-exec"})
    assert mac[-2:] == command
    assert "(deny network*)" in mac[2]
    assert "network-bind" in mac[2]
    linux = confinement_command("linux", command, {"unshare": "/unshare"})
    assert linux == [
        "/unshare",
        "--user",
        "--map-root-user",
        "--net",
        "--pid",
        "--fork",
        "--kill-child",
        "--mount-proc",
        "--",
        *command,
    ]
    for platform in ["darwin", "linux", "win32"]:
        with pytest.raises(IsolationUnavailable):
            confinement_command(platform, command, {})


def test_hosted_privileged_namespaces_are_explicit_and_require_noninteractive_sudo():
    command = confinement_command(
        "linux", ["/python"], {"sudo": "/sudo", "unshare": "/unshare"}, linux_sudo=True
    )
    assert command[:5] == ["/sudo", "--non-interactive", "--", "/unshare", "--net"]
    assert "--kill-child" in command and "--pid" in command
    with pytest.raises(IsolationUnavailable):
        confinement_command("linux", ["/python"], {"unshare": "/unshare"}, linux_sudo=True)


@pytest.mark.parametrize(
    "trace",
    [
        '123 connect(4, {sa_family=AF_INET, sin_addr=inet_addr("127.0.0.1")}, 16) = 0',
        '123 connect(4, {sa_family=AF_INET6, inet_pton(AF_INET6, "::1", &sin6_addr)}, 28) = 0',
        "123 connect(4, {sa_family=AF_INET6, "
        'inet_pton(AF_INET6, "::ffff:127.0.0.1", &sin6_addr)}, 28) = 0',
        '123 connect(4, {sa_family=AF_UNIX, sun_path="/tmp/synthetic/socket"}, 30) = 0',
    ],
)
def test_loopback_and_local_ipc_audit(trace):
    audit_network(trace)


@pytest.mark.parametrize(
    "trace",
    [
        "123 connect(4, {sa_family=AF_INET, "
        'sin_addr=inet_addr("198.51.100.1")}, 16) = -1 ENETUNREACH',
        '123 sendto(4, "x", 1, 0, {sa_family=AF_INET, '
        'sin_addr=inet_addr("192.0.2.53")}, 16) = -1 EPERM',
        "123 connect(4, {sa_family=AF_INET6, "
        'inet_pton(AF_INET6, "2001:db8::1", &sin6_addr)}, 28) = -1 ENETUNREACH',
        "123 connect(4, {sa_family=AF_INET, unrecognized_address}, 16) = -1",
    ],
)
def test_external_attempts_fail_even_if_the_kernel_denied_them(trace):
    with pytest.raises(IsolationUnavailable):
        audit_network(trace)


@pytest.mark.parametrize(
    "returncode,output,accepted",
    [
        (0, json.dumps({"ipv4": errno.EPERM, "ipv6": errno.EPERM, "dns": errno.EPERM}), True),
        (0, json.dumps({"ipv4": 0, "ipv6": errno.EPERM, "dns": errno.EPERM}), False),
        (0, json.dumps({"ipv4": errno.ETIMEDOUT, "ipv6": errno.EPERM, "dns": errno.EPERM}), False),
        (1, "", False),
        (0, "not json", False),
    ],
)
def test_preflight_requires_positive_child_denial_evidence(
    monkeypatch, returncode, output, accepted
):
    def child(arguments, **kwargs):
        assert "198.51.100.1" in arguments[-1]
        return subprocess.CompletedProcess(arguments, returncode, output, "")

    monkeypatch.setattr(native_isolation.subprocess, "run", child)
    if accepted:
        assert native_isolation.verify_isolation()["loopback"] == "connected"
    else:
        with pytest.raises(IsolationUnavailable):
            native_isolation.verify_isolation()


def test_no_client_process_is_launched_before_preflight(monkeypatch, workspace):
    def unavailable():
        raise IsolationUnavailable("gate failed")

    def forbidden(*args, **kwargs):
        pytest.fail("client launch preceded confinement proof")

    monkeypatch.setattr(native_isolation, "verify_isolation", unavailable)
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    with pytest.raises(IsolationUnavailable, match="gate failed"):
        native_isolation.run_audited_client(
            ["never-run"],
            environment={},
            cwd=workspace.work,
            trace=workspace.work / "trace",
            strace=None,
        )


@pytest.mark.parametrize("timeout", [False, True])
def test_mac_confined_python_runner_cleans_owned_child_without_fabricating_trace(
    workspace, monkeypatch, timeout
):
    import sys

    from tests.support.workspace import Processes

    checks, children = [], []
    monkeypatch.setattr(native_isolation, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(native_isolation, "verify_isolation", lambda: checks.append(True))
    spawn = Processes.spawn

    def observed_spawn(self, argv, **kwargs):
        assert checks == [True]
        child = spawn(self, argv, **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(Processes, "spawn", observed_spawn)
    program = (
        "import time;import threading;threading.Event().wait()"
        if timeout
        else "print('private Python control')"
    )
    trace = workspace.work / "not-a-syscall-trace"
    arguments = dict(
        environment=workspace.environment,
        cwd=workspace.work,
        trace=trace,
        strace=None,
        timeout=0.05 if timeout else None,
    )
    if timeout:
        with pytest.raises(subprocess.TimeoutExpired):
            native_isolation.run_audited_client([sys.executable, "-I", "-c", program], **arguments)
    else:
        result = native_isolation.run_audited_client(
            [sys.executable, "-I", "-c", program], **arguments
        )
        assert result.returncode == 0 and result.stdout == b"private Python control\n"
    assert len(children) == 1 and children[0].poll() is not None
    assert not trace.exists()


@pytest.mark.parametrize("address,accepted", [("127.0.0.1", True), ("198.51.100.1", False)])
@pytest.mark.parametrize("exit_code", [0, 7])
def test_audit_enforced_after_client_cleanup(monkeypatch, workspace, address, accepted, exit_code):
    monkeypatch.setattr(native_isolation, "verify_isolation", lambda: {})
    monkeypatch.setattr(native_isolation, "verify_audit", lambda **_: {})
    monkeypatch.setattr(native_isolation, "sys", SimpleNamespace(platform="linux"))
    line = f'connect(4, {{sa_family=AF_INET, sin_addr=inet_addr("{address}")}}, 16) = -1 EPERM'
    tracer = workspace.executable(
        "strace",
        "import pathlib,sys\n"
        "options=sys.argv[1:sys.argv.index('--')]\n"
        "assert options.count('-s')==1 and options[options.index('-s')+1]=='0'\n"
        "assert options.count('-v')==1\n"
        "assert sys.argv[-3:]==['synthetic-client','-s','native-session']\n"
        "pathlib.Path(sys.argv[sys.argv.index('-o')+1]).write_text(" + repr(line) + ")\n"
        "print('client output',flush=True)\n"
        "print('client error',file=sys.stderr,flush=True)\n"
        f"raise SystemExit({exit_code})",
    )
    arguments = dict(
        environment=workspace.environment,
        cwd=workspace.work,
        trace=workspace.work / "client.trace",
        strace=str(tracer),
    )
    if accepted:
        result = native_isolation.run_audited_client(
            ["synthetic-client", "-s", "native-session"], **arguments
        )
        assert result.returncode == exit_code
        assert result.stdout == b"client output\n" and result.stderr == b"client error\n"
    else:
        with pytest.raises(IsolationUnavailable, match="non-loopback"):
            native_isolation.run_audited_client(
                ["synthetic-client", "-s", "native-session"], **arguments
            )


@pytest.mark.parametrize("mode", ["captured", "empty", "wrong-port", "failed-child"])
def test_positive_audit_requires_real_child_network_capture_before_native_launch(
    workspace, monkeypatch, mode
):
    import re
    import sys

    calls = []
    monkeypatch.setattr(native_isolation, "verify_isolation", lambda: {})
    monkeypatch.setattr(
        native_isolation, "sys", SimpleNamespace(platform="linux", executable=sys.executable)
    )

    def traced(argv, **kwargs):
        calls.append(argv)
        if argv == ["native-client"]:
            return subprocess.CompletedProcess(argv, 0, b"native fixed", b"")
        assert "subprocess.run" in argv[-1] and "'-I'" in argv[-1]
        port = int(re.search(r"127\.0\.0\.1[^0-9]+(\d+)", argv[-1])[1])
        line = (
            f"123 connect(4, {{sa_family=AF_INET, sin_port=htons({port + (mode == 'wrong-port')}), "
            'sin_addr=inet_addr("127.0.0.1")}, 16) = 0\n'
        )
        kwargs["trace"].write_text("" if mode == "empty" else line)
        return subprocess.CompletedProcess(
            argv, 1 if mode == "failed-child" else 0, b"GIT_HARNESS_AUDIT_CONTROL\n", b""
        )

    monkeypatch.setattr(native_isolation, "_run_traced", traced)
    arguments = dict(
        environment={}, cwd=workspace.work, trace=workspace.work / "native.trace", strace="/strace"
    )
    if mode == "captured":
        assert native_isolation.run_audited_client(["native-client"], **arguments).returncode == 0
        assert len(calls) == 2 and calls[-1] == ["native-client"]
    else:
        with pytest.raises(IsolationUnavailable, match="(control failed|missed child)"):
            native_isolation.run_audited_client(["native-client"], **arguments)
        assert len(calls) == 1 and calls[0] != ["native-client"]


def test_missing_audit_file_is_not_a_successful_empty_trace(workspace):
    tracer = workspace.executable("no-trace", "pass")
    with pytest.raises(IsolationUnavailable, match="not produced"):
        native_isolation._run_traced(
            ["synthetic-only"],
            environment=workspace.environment,
            cwd=workspace.work,
            trace=workspace.work / "missing.trace",
            strace=str(tracer),
        )


@pytest.mark.parametrize("failure", ["missing-tracer", "spool"])
def test_prelaunch_errors_are_not_replaced_by_missing_audit(workspace, monkeypatch, failure):
    from tests.support import workspace as process_support

    audits = []
    monkeypatch.setattr(native_isolation, "audit_network", lambda value: audits.append(value))
    tracer = workspace.work / "missing-tracer"
    expected = FileNotFoundError
    if failure == "spool":
        tracer = workspace.executable("unused-tracer", "pass")
        expected = PermissionError

        def denied(*args, **kwargs):
            raise PermissionError("synthetic capture-file failure before spawn")

        monkeypatch.setattr(process_support, "tempfile", SimpleNamespace(TemporaryFile=denied))
    trace = workspace.work / "not-started.trace"
    with pytest.raises(expected):
        native_isolation._run_traced(
            ["synthetic-only"],
            environment=workspace.environment,
            cwd=workspace.work,
            trace=trace,
            strace=str(tracer),
        )
    assert not trace.exists() and not audits


@pytest.mark.parametrize("flags", [0, 1])
def test_loopback_already_up_needs_no_privileged_mutation(monkeypatch, flags):
    import struct

    calls = []

    def ioctl(control, operation, data):
        calls.append(operation)
        if operation == 0x8913:
            return struct.pack("16sH14x", b"lo", flags)
        assert operation == 0x8914 and struct.unpack("16sH14x", data)[1] & 1
        return data

    monkeypatch.setattr(native_isolation, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setitem(__import__("sys").modules, "fcntl", SimpleNamespace(ioctl=ioctl))
    native_isolation.enable_loopback()
    assert calls == ([0x8913] if flags else [0x8913, 0x8914])


@pytest.mark.parametrize(
    "external",
    [
        'sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("198.51.100.1")',
        'sa_family=AF_INET6, sin6_port=htons(53), inet_pton(AF_INET6, "2001:db8::1", &sin6_addr)',
    ],
)
def test_sendmmsg_later_external_destination_refuses_even_after_partial_success(external):
    # Actual -v/-s0 shape: return1 still exposes the second attempted destination.
    first = 'sa_family=AF_INET, sin_port=htons(12345), sin_addr=inet_addr("127.0.0.1")'
    trace = (
        "123 sendmmsg(4, [{msg_hdr={msg_name={"
        + first
        + '}, msg_iov=[{iov_base=""..., iov_len=23}]}, msg_len=23}, '
        "{msg_hdr={msg_name={"
        + external
        + '}, msg_iov=[{iov_base=""..., iov_len=23}]}}], 2, 0) = 1'
    )
    with pytest.raises(IsolationUnavailable, match="non-loopback"):
        audit_network(trace)


def test_family_fixture_never_exposes_partial_command_to_its_native_reader(tmp_path, monkeypatch):
    import ast
    import os
    import time
    from pathlib import Path

    source = Path(__file__).parents[1] / "native/opencode/family_controller.py"
    module = ast.parse(source.read_text())
    function = next(
        node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == "route"
    )
    namespace = {
        "Path": Path,
        "os": os,
        "time": time,
        "json": json,
        "out": tmp_path,
        "closed": False,
    }
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), namespace)
    command = tmp_path / "command.json"
    command.write_text(json.dumps({"phase": "initial"}))
    (tmp_path / "routes.jsonl").write_text(json.dumps({"phase": "child"}) + "\n")
    monkeypatch.setenv("TASK013_FAMILY_ROUTE", str(command))
    observations = []

    def interrupted_write(path, data, **kwargs):
        # Observe at the actual truncate-before-write boundary that caused EOF.
        with path.open("w") as stream:
            observations.append(json.loads(command.read_text()))
            return stream.write(data)

    monkeypatch.setattr(Path, "write_text", interrupted_write)
    namespace["route"]("child", "fixture-sid", ["root", "child"])
    assert observations == [{"phase": "initial"}]
    assert json.loads(command.read_text()) == {
        "phase": "child",
        "sid": "fixture-sid",
        "hydrate": ["root", "child"],
    }


def test_junit_fallback_retains_only_bounded_source_locations(tmp_path):
    import json
    from xml.etree import ElementTree

    from tests.support.native_isolation import junit_failure_locations

    root = ElementTree.Element("testsuite")
    failure = ElementTree.SubElement(root, "failure", message="private profile/body")
    failure.text = (
        "private raw buffer\n/tmp/private/test_capsule.py:87: FileNotFoundError\n"
        "private authentication payload"
    )
    path = tmp_path / "junit.xml"
    ElementTree.ElementTree(root).write(path)
    facts = junit_failure_locations(path)
    assert facts == [
        {"error_type": "FileNotFoundError", "frames": [{"file": "test_capsule.py", "line": 87}]}
    ]
    assert "private" not in json.dumps(facts)


def test_failure_report_file_limit_includes_newline_and_keeps_filters(tmp_path):
    folder = tmp_path / "private"
    folder.mkdir()
    report = {
        "controller": {
            "failure_observation": {
                "private_text": "SECRET",
                "known_false": False,
                "known_zero": 0,
                "pending": None,
                **{f"counter_{chr(97 + i // 26)}{chr(97 + i % 26)}": -(2**63) for i in range(194)},
            }
        }
    }
    facts = native_isolation.record_failure(folder, "antigravity-delivery", report)
    path = folder.parent / "native-failure.json"
    assert 2048 < path.stat().st_size < native_isolation.FAILURE_REPORT_LIMIT
    assert "SECRET" not in path.read_text()
    assert facts["observation"]["known_false"] is False
    assert facts["observation"]["known_zero"] == 0 and facts["observation"]["pending"] is None
    # Controlled case names are internal input; vary its length to exercise the
    # exact file boundary without new runtime value restrictions.
    empty = {"controller": {}}
    native_isolation.record_failure(folder, "", empty)
    size = path.stat().st_size
    near = "c" * (native_isolation.FAILURE_REPORT_LIMIT - size)
    native_isolation.record_failure(folder, near, empty)
    assert path.stat().st_size == native_isolation.FAILURE_REPORT_LIMIT
    with pytest.raises(AssertionError):
        native_isolation.record_failure(folder, near + "c", empty)
    assert path.stat().st_size == native_isolation.FAILURE_REPORT_LIMIT


@pytest.mark.parametrize("state", ["owned", "vanished", "owned-denied"])
def test_opencode_cold_observer_filters_foreign_uid_but_keeps_owned_errors(state):
    import ast
    from pathlib import Path

    import psutil

    source = Path(__file__).parents[1] / "native/opencode/cold_controller.py"
    function = next(
        node
        for node in ast.walk(ast.parse(source.read_text()))
        if isinstance(node, ast.FunctionDef) and node.name == "native_processes"
    )
    inspected = []

    def foreign_exe():
        pytest.fail("foreign UID process executable must not be inspected")

    def owned_exe():
        inspected.append(42)
        if state == "owned-denied":
            raise psutil.AccessDenied(42)
        if state == "vanished":
            raise psutil.NoSuchProcess(42)
        return "/private/fixture/bin/opencode"

    def process(pid, uid, exe):
        return SimpleNamespace(
            pid=pid,
            uids=lambda: SimpleNamespace(real=uid),
            is_running=lambda: True,
            status=lambda: psutil.STATUS_RUNNING,
            exe=exe,
        )

    candidates = [process(3, 0, foreign_exe), process(42, 1000, owned_exe)]
    namespace = {
        "os": SimpleNamespace(getpid=lambda: 1, getuid=lambda: 1000),
        "psutil": SimpleNamespace(
            process_iter=lambda: iter(candidates),
            STATUS_ZOMBIE=psutil.STATUS_ZOMBIE,
            NoSuchProcess=psutil.NoSuchProcess,
        ),
        "Path": Path,
    }
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), namespace)
    if state == "owned-denied":
        with pytest.raises(psutil.AccessDenied):
            namespace["native_processes"]()
    else:
        assert namespace["native_processes"]() == ([42] if state == "owned" else [])
    assert inspected == [42]


def _assert_opencode_directory_readiness(controller, function_name):
    import ast
    from pathlib import Path

    source = Path(__file__).parents[1] / "native/opencode" / controller
    function = next(
        node
        for node in ast.parse(source.read_text()).body
        if isinstance(node, ast.FunctionDef) and node.name == function_name
    )
    assignment = next(
        node
        for node in function.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "native" for target in node.targets)
    )
    # Execute the actual readiness lambda, without launching the controller/client.
    rows = [{"pid": 42}]
    namespace = {"rows": lambda: rows}
    ready = eval(compile(ast.Expression(assignment.value.args[0]), str(source), "eval"), namespace)
    assert ready() is None
    rows.append({"pid": 42, "directory": "/private/fixture"})
    assert ready() is rows[1]
    check = next(
        node
        for node in function.body
        if isinstance(node, ast.Assert) and node.lineno > assignment.lineno
    )
    parents = []
    namespace.update(
        native=rows[1],
        cwd=Path("/private/fixture"),
        target=SimpleNamespace(launch_directory=Path("/private/fixture")),
        pid=41,
        psutil=SimpleNamespace(
            Process=lambda pid: (parents.append(pid), SimpleNamespace(ppid=lambda: 41))[1]
        ),
    )
    expression = compile(ast.Expression(check.test), str(source), "eval")
    assert eval(expression, namespace)
    if controller == "cold_controller.py":
        parent_check = next(
            node
            for node in function.body
            if isinstance(node, ast.Assert) and node.lineno > check.lineno
        )
        assert eval(compile(ast.Expression(parent_check.test), str(source), "eval"), namespace)
    assert parents == [42]
    rows[1]["directory"] = "/private/wrong"
    assert not eval(expression, namespace) and parents == [42]


def test_opencode_launch_waits_for_native_directory_then_preserves_exact_parent_assertion():
    _assert_opencode_directory_readiness("cases_controller.py", "launch_case")


def test_opencode_cold_view_waits_for_native_directory_then_preserves_exact_parent_assertion():
    _assert_opencode_directory_readiness("cold_controller.py", "start_view")


def test_worker_bootstrap_publication_waits_for_parent_consumption_without_fixture_expiry(
    tmp_path,
):
    import ast
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import Mock

    source = Path(__file__).parents[1] / "support/worker_program.py"
    replace = next(
        n
        for n in ast.walk(ast.parse(source.read_text()))
        if isinstance(n, ast.FunctionDef) and n.name == "replace"
    )
    bootstrap = tmp_path / "publication"
    states = iter([True] * 5 + [False])
    sleeps, clock = [], Mock(side_effect=AssertionError("fixture clock must not gate readiness"))

    class Parent:
        def exists(self):
            return next(states)

    selected = SimpleNamespace(parent=Parent())
    original = Mock()
    namespace = dict(
        original_replace=original,
        args=SimpleNamespace(worker_bootstrap=selected),
        Path=lambda value: selected,
        time=SimpleNamespace(monotonic=clock, sleep=sleeps.append),
    )
    exec(compile(ast.Module(body=[replace], type_ignores=[]), str(source), "exec"), namespace)
    namespace["replace"](tmp_path / "pending", bootstrap)
    original.assert_called_once_with(tmp_path / "pending", bootstrap)
    assert sleeps == [0.001] * 5
    clock.assert_not_called()
