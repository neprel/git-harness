"""Initial readiness waits for state while preserving original registration/owner."""

import json
from types import SimpleNamespace

import pytest

from tests.native.opencode.readiness import registration_bytes, wait_initial

pytestmark = pytest.mark.unit


@pytest.fixture
def cold_diagnostic(tmp_path):
    import ast
    import hashlib
    import os
    import re
    import stat
    from pathlib import Path
    from urllib.parse import urlsplit

    import psutil

    source = Path(__file__).parents[1] / "native/opencode/cold_controller.py"
    tree = ast.parse(source.read_text())
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "startup_diagnostic"
    )
    calls, processes, connections = [], [], []
    client = tmp_path / "official-opencode"
    client.touch()

    def net_connections(**kwargs):
        calls.append(kwargs)
        return connections

    def process(pid):
        processes.append(pid)
        return SimpleNamespace(create_time=lambda: 1.5, ppid=lambda: 12, exe=lambda: str(client))

    observer = SimpleNamespace(
        net_connections=net_connections,
        Process=process,
        Error=psutil.Error,
        CONN_LISTEN=psutil.CONN_LISTEN,
    )
    scope = dict(
        Path=Path,
        hashlib=hashlib,
        os=os,
        re=re,
        stat=stat,
        urlsplit=urlsplit,
        json=json,
        psutil=observer,
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), scope)
    config, state = tmp_path / "config/opencode", tmp_path / "state/opencode"
    config.mkdir(parents=True)
    state.mkdir(parents=True)
    return SimpleNamespace(
        observe=scope["startup_diagnostic"],
        config=config / "service.json",
        state=state / "service.json",
        environment={"XDG_CONFIG_HOME": str(config.parent), "XDG_STATE_HOME": str(state.parent)},
        client=client,
        observer=observer,
        calls=calls,
        processes=processes,
        connections=connections,
        tree=tree,
    )


def test_cold_diagnostic_does_not_guess_a_default_port_or_query_without_owned_selection(
    cold_diagnostic,
):
    case = cold_diagnostic
    facts = case.observe(case.environment, case.client)
    assert facts["status"] == "unknown_no_selected_port" and facts["port"] is None
    assert all(row["status"] == "absent" for row in facts["owned_state"].values())
    assert not case.calls and not case.processes


def test_cold_diagnostic_reads_only_current_selected_listeners_and_exports_no_credentials(
    cold_diagnostic,
):
    case = cold_diagnostic
    case.config.write_text(
        json.dumps(
            {"port": 24680, "password": "PRIVATE_PASSWORD", "env": {"PRIVATE_ENV": "PRIVATE_VALUE"}}
        )
    )
    case.state.write_text(
        json.dumps({"pid": 81, "url": "http://127.0.0.1:22222", "password": "PRIVATE_PASSWORD"})
    )
    before = case.config.read_bytes(), case.state.read_bytes(), dict(case.environment)
    for port, address, status, pid in [
        (24680, "127.0.0.1", "LISTEN", 81),
        (9999, "127.0.0.1", "LISTEN", 99),
        (24680, "192.0.2.1", "LISTEN", 83),
        (24680, "127.0.0.1", "ESTABLISHED", 82),
    ]:
        case.connections.append(
            SimpleNamespace(laddr=SimpleNamespace(port=port, ip=address), status=status, pid=pid)
        )
    facts = case.observe(case.environment, case.client)
    assert facts["port"] == 24680 and facts["port_source"] == "owned_config"
    assert facts["listeners"] == [
        {"pid": 81, "status": "observed", "birth": 1.5, "ppid": 12, "official_executable": True}
    ]
    assert case.processes == [81] and case.calls == [{"kind": "tcp"}]
    assert "PRIVATE" not in json.dumps(facts)
    assert (case.config.read_bytes(), case.state.read_bytes(), case.environment) == before
    assert "available" not in facts and "ready" not in facts


def test_cold_diagnostic_can_use_owned_registration_and_actual_error_port_without_polling(
    cold_diagnostic,
):
    case = cold_diagnostic
    case.state.write_text('{"url":"http://127.0.0.1:22222","pid":81}')
    first = case.observe(case.environment, case.client)
    last = case.observe(
        case.environment,
        case.client,
        b"Managed service port 33333 on 127.0.0.1 is already in use by another process",
    )
    assert (first["port"], first["port_source"]) == (22222, "owned_registration")
    assert (last["port"], last["port_source"]) == (33333, "native_error")
    assert len(case.calls) == 2 and not case.processes
    assert first["listeners"] == last["listeners"] == []
    assert "free" not in json.dumps(last)


def test_unrelated_startup_failure_does_not_requery_an_old_owned_port(cold_diagnostic):
    case = cold_diagnostic
    case.config.write_text('{"port":24680}')
    facts = case.observe(case.environment, case.client, b"some other native startup error")
    assert facts["port"] is None and not case.calls


@pytest.mark.parametrize(
    "value", ["broken JSON", "[]", '{"port":true}', '{"port":0}', '{"port":65536}']
)
def test_malformed_or_invalid_owned_state_cannot_select_a_diagnostic_port(cold_diagnostic, value):
    case = cold_diagnostic
    case.config.write_text(value)
    facts = case.observe(case.environment, case.client)
    assert facts["port"] is None and not case.calls


def test_diagnostic_refuses_symlink_and_nonregular_owned_state(cold_diagnostic, tmp_path):
    import os

    case = cold_diagnostic
    outside = tmp_path / "outside"
    outside.write_text('{"port":24680,"password":"PRIVATE_VALUE"}')
    case.config.symlink_to(outside)
    facts = case.observe(case.environment, case.client)
    assert facts["status"] == "unknown_observation" and not case.calls
    case.config.unlink()
    os.mkfifo(case.config)
    facts = case.observe(case.environment, case.client)
    assert facts["owned_state"]["config"]["status"] == "nonregular"
    assert not case.calls and "PRIVATE" not in json.dumps(facts)


def test_optional_observer_failure_preserves_original_startup_exception(cold_diagnostic):
    import ast

    case = cold_diagnostic
    case.config.write_text('{"port":24680}')

    def unavailable(**kwargs):
        raise RuntimeError("PRIVATE_OS_DETAIL")

    case.observer.net_connections = unavailable
    native_error = RuntimeError("actual native startup failure")
    setup = next(node for node in case.tree.body if isinstance(node, ast.Try))
    controlled = ast.Try(
        body=[ast.Raise(exc=ast.Name(id="native_error", ctx=ast.Load()), cause=None)],
        handlers=setup.handlers,
        orelse=[],
        finalbody=[],
    )
    scope = dict(
        native_error=native_error,
        report={},
        startup_diagnostic=case.observe,
        base=case.environment,
        client=case.client,
        transcript=b"Managed service port 33333 on 127.0.0.1 is already in use",
    )
    exec(
        compile(
            ast.fix_missing_locations(ast.Module(body=[controlled], type_ignores=[])),
            "<actual cold failure handler>",
            "exec",
        ),
        scope,
    )
    report = scope["report"]
    assert report["error"] == repr(native_error) and report["result"] == "failed"
    assert report["startup_diagnostics"]["after_failure"]["status"] == "unknown_observation"
    assert "PRIVATE" not in json.dumps(report["startup_diagnostics"])


def test_only_two_informative_observation_sites_exist_outside_polling(cold_diagnostic):
    import ast

    tree = cold_diagnostic.tree
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "startup_diagnostic"
    ]
    assert len(calls) == 2
    for loop in (node for node in ast.walk(tree) if isinstance(node, ast.While)):
        assert not any(call in list(ast.walk(loop)) for call in calls)
    assert not any(
        isinstance(node, ast.Constant) and node.value == 49374 for node in ast.walk(tree)
    )


def test_actual_four_case_layout_keeps_independent_history_and_exact_file_selection(tmp_path):
    import ast
    from pathlib import Path

    from git_harness.defaults import DEFAULTS
    from git_harness.history import HistoryStore
    from git_harness.session import Target

    source = Path(__file__).parents[1] / "native/opencode/cases_controller.py"
    setup = next(node for node in ast.parse(source.read_text()).body if isinstance(node, ast.Try))
    start = next(
        i
        for i, node in enumerate(setup.body)
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "first_directory"
    )
    end = next(
        i
        for i, node in enumerate(setup.body)
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "resumed"
    )
    calls, stores = [], []
    report = {"cases": []}

    def launch_case(label, cwd, argument, selected, names):
        cwd.mkdir(parents=True)
        target = Target(selected, cwd)
        store = HistoryStore(target)
        assert store.snapshot() is None
        assert not selected.exists() and not target.runtime_directory.exists()
        # Publish a real empty first store. A later case sharing its root would
        # see it, even though its descriptor and owner runtime have other names.
        store.enable()
        selected.write_text(label)
        target.runtime_directory.mkdir()
        (target.runtime_directory / "owners.json").write_text(label + " owner")
        calls.append((label, cwd, argument, selected, names))
        stores.append(store)
        report["cases"].append({"target": str(selected), "session_id": label, "backend_pid": 123})
        return target, {}

    namespace = dict(
        root=tmp_path,
        launch_case=launch_case,
        DEFAULTS=DEFAULTS,
        report=report,
        Path=Path,
        registration_bytes=registration_bytes,
    )
    exec(
        compile(ast.Module(body=setup.body[start:end], type_ignores=[]), str(source), "exec"),
        namespace,
    )
    assert calls == [
        (
            "first-explicit",
            tmp_path / "explicit-first",
            tmp_path / "explicit-first/one.json",
            tmp_path / "explicit-first/one.json",
            {},
        ),
        (
            "second-explicit",
            tmp_path / "explicit-second",
            tmp_path / "explicit-second/two.json",
            tmp_path / "explicit-second/two.json",
            {},
        ),
        (
            "default-directory",
            tmp_path / "agents/default/1",
            ".",
            tmp_path / "agents/default/1" / DEFAULTS.session_dir / DEFAULTS.session_file,
            {},
        ),
        (
            "custom-directory",
            tmp_path / "agents/custom/1",
            ".",
            tmp_path / "agents/custom/1/state/record",
            {"GIT_HARNESS_DIR": "state", "GIT_HARNESS_FILE": "record"},
        ),
    ]
    assert len({store.root for store in stores}) == 4
    assert all(store.snapshot().events == () for store in stores)


@pytest.fixture
def case(tmp_path, monkeypatch):
    target = SimpleNamespace(path=tmp_path / "record", runtime_directory=tmp_path / "runtime")
    target.runtime_directory.mkdir()
    data = {
        "agent_id": "controlled-agent",
        "harness": "opencode",
        "opencode": {"session_id": "controlled-session"},
    }
    target.path.write_text(json.dumps(data))
    (target.runtime_directory / "owners.json").write_text("original owner")
    original = target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes()
    monkeypatch.setattr("tests.native.opencode.readiness.time.sleep", lambda delay: None)
    payload = dict(
        target=str(target.path),
        agent_id=data["agent_id"],
        harness="opencode",
        session_id="controlled-session",
        available=True,
        status="idle",
    )

    def wait(check, *, idle=False):
        return wait_initial(target, data, "controlled-session", original, check, idle=idle)

    return SimpleNamespace(target=target, payload=payload, wait=wait)


@pytest.mark.parametrize("idle", [False, True])
@pytest.mark.parametrize("first", [(5, None, "unknown"), (3, False, "offline")])
def test_readiness_awaits_required_state_without_a_runner_speed_limit(case, first, idle):
    calls = []

    def check():
        calls.append(True)
        code, available, status = first if len(calls) < 400 else (0, True, "idle")
        return SimpleNamespace(
            returncode=code,
            stdout=json.dumps({**case.payload, "available": available, "status": status}),
        )

    assert case.wait(check, idle=idle).returncode == 0
    assert len(calls) == 400


def test_available_busy_is_ready_for_cases_and_family_but_send_waits_for_idle(case):
    calls = []

    def check():
        calls.append(True)
        return SimpleNamespace(
            returncode=0,
            stdout=json.dumps({**case.payload, "status": "busy" if len(calls) < 3 else "idle"}),
        )

    case.wait(check)
    assert len(calls) == 1
    calls.clear()
    case.wait(check, idle=True)
    assert len(calls) == 3


@pytest.mark.parametrize(
    "kind",
    [
        "bad-json",
        "list",
        "missing",
        "status",
        "availability",
        "exit",
        "target",
        "agent_id",
        "harness",
        "session_id",
        "registration",
        "owner",
    ],
)
def test_malformed_or_foreign_state_fails_before_any_message_or_second_check(case, kind):
    calls = []

    def check():
        calls.append(True)
        value = dict(case.payload)
        if kind == "registration":
            case.target.path.write_text("changed")
        elif kind == "owner":
            (case.target.runtime_directory / "owners.json").write_text("changed")
        elif kind == "missing":
            del value["available"]
        elif kind in {"target", "agent_id", "harness", "session_id", "status"}:
            value[kind] = "foreign"
        elif kind == "availability":
            value["available"] = 1
        stdout = "not JSON" if kind == "bad-json" else json.dumps([] if kind == "list" else value)
        return SimpleNamespace(returncode=5 if kind == "exit" else 0, stdout=stdout)

    with pytest.raises((AssertionError, json.JSONDecodeError, KeyError)):
        case.wait(check)
    assert calls == [True]


@pytest.mark.parametrize("fixture", ["cases", "family"])
def test_actual_initial_prefix_waits_for_verified_available_busy_without_message(
    case, tmp_path, monkeypatch, fixture
):
    import ast
    from pathlib import Path
    from unittest.mock import Mock

    source = Path(__file__).parents[1] / f"native/opencode/{fixture}_controller.py"
    function = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.FunctionDef)
        and n.name == ("launch_case" if fixture == "cases" else "exercise")
    )
    start = next(
        i
        for i, n in enumerate(function.body)
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "data"
    )
    end = next(
        i
        for i, n in enumerate(function.body)
        if isinstance(n, ast.Assign)
        and ast.unparse(n.targets[0]) == ("connection" if fixture == "cases" else "timer")
    )
    prefix = ast.Module(body=function.body[start:end], type_ignores=[])
    calls = []

    def cli(arguments, *unused):
        calls.append(arguments)
        if fixture == "family":
            assert json.loads((tmp_path / "progress.json").read_text())["phase"] == "readiness"
        assert arguments == ["check", "--target", str(case.target.path), "--json"]
        return SimpleNamespace(
            returncode=5 if len(calls) == 1 else 0,
            stdout=json.dumps(
                {
                    **case.payload,
                    "available": None if len(calls) == 1 else True,
                    "status": "unknown" if len(calls) == 1 else "busy",
                }
            ),
        )

    data = json.loads(case.target.path.read_text())
    owner = SimpleNamespace(process=SimpleNamespace(pid=123))
    captured = SimpleNamespace(owner=owner, launch_directory=tmp_path)
    current_session = Mock(return_value=captured)
    (case.target.runtime_directory / "owners.json").unlink()
    namespace = dict(
        target=case.target,
        selected=case.target.path,
        cwd=tmp_path,
        env={},
        environment={},
        native={"pid": 123},
        record={},
        a="controlled-session",
        data=data,
        read_registration=lambda target: data,
        current_session=current_session,
        HARNESSES={},
        pid=123,
        registration_bytes=registration_bytes,
        reference=lambda native: ({"view": "/tmp/view", "url": "http://127.0.0.1"}, "backend"),
        wait_initial=wait_initial,
        cli=cli,
    )
    if fixture == "family":
        from scripts.run_native import write_incomplete_report

        progress_function = next(
            n
            for n in ast.parse(source.read_text()).body
            if isinstance(n, ast.FunctionDef) and n.name == "progress"
        )
        namespace.update(
            progress_report=tmp_path / "progress.json",
            write_incomplete_report=write_incomplete_report,
        )
        exec(
            compile(ast.Module(body=[progress_function], type_ignores=[]), str(source), "exec"),
            namespace,
        )
    exec(compile(prefix, str(source), "exec"), namespace)
    assert len(calls) == 2
    current_session.assert_called_once_with(case.target, namespace["HARNESSES"], 15, data=data)
    if fixture == "family":
        assert json.loads((tmp_path / "progress.json").read_text()) == {
            "result": "incomplete",
            "case": "opencode-family",
            "phase": "timer",
        }


@pytest.mark.parametrize("change", ["dead", "owner", "pid", "cwd"])
def test_actual_launch_case_refuses_foreign_current_owner_before_readiness(case, tmp_path, change):
    import ast
    from pathlib import Path

    source = Path(__file__).parents[1] / "native/opencode/cases_controller.py"
    function = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name == "launch_case"
    )
    start = next(
        i
        for i, n in enumerate(function.body)
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "data"
    )
    end = next(
        i
        for i, n in enumerate(function.body)
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and ast.unparse(n.value.func) == "wait_initial"
    )
    from git_harness.errors import GitHarnessError

    owner = SimpleNamespace(process=SimpleNamespace(pid=124 if change == "pid" else 123))
    captured = SimpleNamespace(
        owner=None if change == "owner" else owner,
        launch_directory=tmp_path / "foreign" if change == "cwd" else tmp_path,
    )
    (case.target.runtime_directory / "owners.json").unlink()

    def current(*args, **kwargs):
        if change == "dead":
            raise GitHarnessError("owner_unavailable", "synthetic Native unavailable")
        return captured

    scope = dict(
        target=case.target,
        selected=case.target.path,
        cwd=tmp_path,
        native={"pid": 123},
        record={},
        read_registration=lambda target: json.loads(case.target.path.read_text()),
        current_session=current,
        HARNESSES={},
        registration_bytes=registration_bytes,
    )
    with pytest.raises((AssertionError, GitHarnessError)):
        exec(
            compile(
                ast.Module(body=function.body[start:end], type_ignores=[]), str(source), "exec"
            ),
            scope,
        )


@pytest.mark.parametrize("state", ["ended", "different-root", "same-root", "unknown"])
def test_retirement_after_real_receipt_queries_current_root_without_retrying_queue(
    tmp_path, monkeypatch, state
):
    import ast
    import contextlib
    import os
    from pathlib import Path

    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    function = next(
        n
        for n in ast.walk(ast.parse(source.read_text()))
        if isinstance(n, ast.FunctionDef) and n.name == "wrapped_client"
    )
    route = tmp_path / "route"
    monkeypatch.setenv("TASK013_ROUTE_HOME", str(route))
    captured = SimpleNamespace(session_id="selected")
    target = SimpleNamespace(path=tmp_path / "agent.json")
    result = SimpleNamespace(status=SimpleNamespace(value="accepted"))
    queues, roots, attempts, report = [], [], [], {}

    def queue(*args):
        queues.append(args)
        return result

    def pump():
        if len(roots) >= 2:
            raise RuntimeError("existing operation ended without verified retirement")

    def current(native, timeout, *, target):
        assert native is captured and queues and route.is_file()
        roots.append(target)
        return {
            "state": "root" if state in {"same-root", "different-root"} else state,
            "session_id": "other" if state == "different-root" else "selected",
        }

    scope = dict(
        original=lambda native: (SimpleNamespace(queue=queue), "backend"),
        current=current,
        pump=pump,
        attempts=attempts,
        report=report,
        target=target,
        Path=Path,
        os=os,
        contextlib=contextlib,
        write_private=lambda: None,
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), scope)
    client, backend = scope["wrapped_client"](captured)
    if state in {"same-root", "unknown"}:
        with pytest.raises(RuntimeError, match="without verified retirement"):
            client.queue("exact 世界\ntext")
        assert report == {"transition_native_api_attempts": 1}
    else:
        assert client.queue("exact 世界\ntext") is result
        assert report["actual_view_revoked_after_real_receipt"] is True
    assert queues == [("exact 世界\ntext",)] and attempts == ["accepted"]
    assert backend == "backend" and roots and all(p == target.path for p in roots)


@pytest.mark.parametrize("changed", [False, True])
def test_root_family_checks_actual_session_continuity_and_original_worker(case, changed):
    import ast
    from pathlib import Path

    source = Path(__file__).parents[1] / "native/opencode/family_controller.py"
    function = next(
        n
        for n in ast.walk(ast.parse(source.read_text()))
        if isinstance(n, ast.FunctionDef) and n.name == "same_family"
    )
    captured = SimpleNamespace(owner="original", session_id="selected")
    current = SimpleNamespace(owner="successor", session_id="selected") if changed else captured
    calls = []
    scope = dict(
        first=(
            case.target.path.read_bytes(),
            (case.target.runtime_directory / "owners.json").read_bytes(),
        ),
        target=case.target,
        captured=captured,
        read_registration=lambda _: case.payload,
        current_session=lambda *args, **kwargs: current,
        HARNESSES={},
        registration_bytes=registration_bytes,
        worker_id="original-worker",
        read_workers=lambda *args: [{"id": "original-worker", "status": "running"}],
        a="selected",
        caller={},
        check=lambda *args: calls.append(args),
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), scope)
    if changed:
        with pytest.raises(AssertionError):
            scope["same_family"]()
        assert not calls
    else:
        scope["same_family"]()
        assert calls == [(case.target, "selected", {})]


@pytest.mark.parametrize(
    "available,safe", [(False, False), (None, False), (True, False), (None, True)]
)
def test_cold_resumed_view_cannot_adopt_old_native_owner_as_available(available, safe):
    import ast
    from pathlib import Path

    from git_harness.harnesses.base import Activity

    source = Path(__file__).parents[1] / "native/opencode/cold_controller.py"
    setup = next(n for n in ast.parse(source.read_text()).body if isinstance(n, ast.Try))
    index = next(
        i
        for i, n in enumerate(setup.body)
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "old_state"
    )
    checks = setup.body[index : index + 3]
    result = SimpleNamespace(
        available=available,
        safe_queue=safe,
        safe_terminal=False,
        status=Activity.OFFLINE if available is False else Activity.UNKNOWN,
    )
    calls, report = [], {}
    old, target = object(), SimpleNamespace(path=Path("/tmp/original.json"))
    scope = dict(
        old=old,
        target=target,
        report=report,
        ProbeRequest=lambda *args, **kwargs: (args, kwargs),
        HARNESSES={
            "opencode": SimpleNamespace(probe=lambda request: calls.append(request) or result)
        },
    )
    if available is True or safe:
        with pytest.raises(AssertionError):
            exec(compile(ast.Module(body=checks, type_ignores=[]), str(source), "exec"), scope)
        assert not report
    else:
        exec(compile(ast.Module(body=checks, type_ignores=[]), str(source), "exec"), scope)
        assert report["old_view_after_resume"]["available"] is available
    assert len(calls) == 1 and calls[0][0][0] is old


def test_readiness_preserves_absent_retired_file_without_creating_it(case):
    retired = case.target.runtime_directory / "owners.json"
    retired.unlink()
    original = registration_bytes(case.target)
    calls = []

    def check():
        calls.append(True)
        return SimpleNamespace(returncode=0, stdout=json.dumps(case.payload))

    result = wait_initial(
        case.target,
        json.loads(original[0]),
        "controlled-session",
        original,
        check,
    )
    assert result.returncode == 0 and calls == [True]
    assert original[1] is None and not retired.exists()
