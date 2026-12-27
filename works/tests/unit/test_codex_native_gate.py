"""Portable regressions for the current-runtime Codex native gate; no native client."""

import ast
import json
import signal
import subprocess
import sys
import threading
import tomllib
import urllib.request
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.processes import ProcessIdentity
from tests.native.codex import capsule, protocol
from tests.support.offline_provider import Handler, offline_provider


def test_ordinary_private_profile_endpoint_fits_resolved_darwin_unix_address(monkeypatch, tmp_path):
    from tests.native import test_codex

    calls = []

    def observe(request, patched, output, workspace_root, *, ordinary):
        calls.append((request, patched, output, ordinary))
        resolved = workspace_root.resolve()
        # The same private /tmp root gains /private on Darwin; include it even
        # when this portable regression runs on Linux.
        if resolved.is_relative_to("/tmp"):
            resolved = Path("/private") / resolved.relative_to("/")
        endpoint = resolved / "custom-native-codex/app-server-control/app-server-control.sock"
        assert len(str(endpoint).encode()) < 104
        return {"result": "passed", "controller": {"ordinary_shared_daemon_gate": True}}

    monkeypatch.setattr(test_codex, "exercise", observe)
    request = object()
    test_codex.test_ordinary_shared_daemon_gate(request, monkeypatch, tmp_path)
    assert calls == [(request, monkeypatch, tmp_path / "codex-ordinary-evidence", True)]


@pytest.mark.parametrize("kind", ["fresh", "predates-case", "foreign-profile"])
def test_managed_fixture_cleanup_never_stops_preexisting_or_foreign_daemon(
    tmp_path, processes, monkeypatch, kind
):
    import os
    from contextlib import suppress

    from git_harness.harnesses.codex import registration, storage
    from git_harness.session import process_alive

    home = tmp_path.resolve() / "native-home"
    home.mkdir()
    monkeypatch.setitem(processes.workspace.environment, "CODEX_HOME", str(home))
    child = processes.spawn(
        [sys.executable, "-c", "import threading;threading.Event().wait()"],
    )
    ident = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    original = registration._snapshot

    def snapshot(process):
        facts = list(original(process))
        facts[3] = (str(facts[2]), "app-server", "--listen", "unix://")
        return tuple(facts)

    monkeypatch.setattr(registration, "_snapshot", snapshot)
    tree = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    functions = [
        n
        for n in tree.body
        if isinstance(n, ast.FunctionDef)
        and n.name in {"capture_private_daemon", "stop_managed_fixture_daemons"}
    ]
    report = {"known_native": [asdict(ident)]}

    def no_updater(*args):
        raise FileNotFoundError

    scope = dict(
        psutil=psutil,
        os=os,
        json=json,
        registration=registration,
        storage=storage,
        ProcessIdentity=ProcessIdentity,
        asdict=asdict,
        suppress=suppress,
        process_alive=process_alive,
        report=report,
        remaining=lambda: 2,
        capture_private_updater=no_updater,
        HOME=home if kind != "foreign-profile" else tmp_path,
        CONTROLLER_STARTED=ident.created_at + (1 if kind == "predates-case" else -1),
    )
    exec(compile(ast.Module(body=functions, type_ignores=[]), "<fixture cleanup>", "exec"), scope)
    if kind == "fresh":
        scope["stop_managed_fixture_daemons"]()
        assert process_alive(ident) is False
        assert report["fixture_daemon_cleanup"]["processes"] == [asdict(ident)]
    else:
        with pytest.raises(AssertionError):
            scope["stop_managed_fixture_daemons"]()
        assert child.poll() is None and "fixture_daemon_cleanup" not in report


@pytest.mark.parametrize("kind", ["external", "restored", "old-uuid", "foreign-parent"])
def test_native_timer_oracle_distinguishes_external_and_actual_parent_restored_resource(
    processes, tmp_path, kind
):
    from git_harness.cli import build_parser
    from git_harness.processes import WorkerRecord
    from git_harness.session import RuntimeOwner

    tree = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    view = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "View")
    method = next(
        n for n in view.body if isinstance(n, ast.FunctionDef) and n.name == "timer_start"
    )
    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    process = psutil.Process(child.pid)
    ident = ProcessIdentity(child.pid, process.create_time())
    core = ProcessIdentity(psutil.Process().pid, psutil.Process().create_time())
    owner = RuntimeOwner("fixture-agent", core)
    name = "new-timer" if kind == "external" else "saved-timer"
    row = {
        "id": "old" if kind == "old-uuid" else "new",
        "pid": ident.pid,
        "created_at": ident.created_at,
        "agent_id": owner.agent_id,
        "name": name,
        "cwd": str(tmp_path),
        "command": [sys.executable],
        "status": "running",
    }
    proof = {"owner": asdict(owner), "state": "running"}
    if kind != "external":
        proof["definition"] = {"name": name}
    state = {}
    calls = []

    def cli(*args):
        calls.append(args)
        parsed = build_parser().parse_args(args)
        assert parsed.command == "timer" and parsed.name == name and parsed.background
        if parsed.save:
            proof["definition"] = {"name": parsed.name}

    scope = dict(
        checkpoint=lambda *args: None,
        OUT=tmp_path,
        identity=lambda pid: ident,
        cli=cli,
        psutil=psutil,
        report={"views": [{"timer": {"id": "old"}}, state]},
        read_workers=lambda *args: [row],
        captured_worker_state=lambda *args: proof,
        ProcessIdentity=ProcessIdentity,
        WorkerRecord=WorkerRecord,
        asdict=asdict,
    )
    exec(compile(ast.Module(body=[method], type_ignores=[]), "<timer oracle>", "exec"), scope)
    case = SimpleNamespace(
        data={} if kind == "external" else {"triggers": {"timers": {name: {}}}},
        name="new-timer",
        owner=owner,
        target=SimpleNamespace(path=tmp_path / "selected.json"),
        state=state,
        core=ident if kind == "foreign-parent" else core,
    )

    def wait(predicate):
        assert predicate()

    case.wait = wait
    if kind in {"old-uuid", "foreign-parent"}:
        with pytest.raises(AssertionError):
            scope["timer_start"](case)
    else:
        scope["timer_start"](case)
        assert case.timer == ident
        assert state["timer_scope"] == (
            "fixture-external" if kind == "external" else "parent-restored"
        )
        assert bool(calls) is (kind == "external")
        if kind == "external":
            assert case.fixture_worker[0].identifier == "new"
            assert case.fixture_worker[1] is proof


def test_actual_capsule_projects_only_already_exported_target_diagnostics(tmp_path):
    import runpy

    from tests.support.codex_progress import exported_close_details
    from tests.support.native_isolation import closed_codex_hook_commands

    root = Path(__file__).parents[2]
    tree = ast.parse((root / "tests/native/codex/capsule.py").read_text())
    loop = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.For)
        and isinstance(node.target, ast.Name)
        and node.target.id == "exported"
    )
    path = tmp_path / "capsule-final/core/diagnostics.log"
    path.parent.mkdir(parents=True)
    path.write_text("git-harness: Codex final history sync failed\nSECRET\n")
    reads = []

    def capture(path):
        assert path.is_relative_to(tmp_path)
        reads.append(path)
        return exported_close_details(path)

    report = {}
    scope = {
        "out": tmp_path,
        "report": report,
        "exported_close_details": capture,
        "closed_codex_hook_commands": closed_codex_hook_commands,
        "exporter": runpy.run_path(str(root / "tests/native/codex/exporter.py")),
    }
    exec(
        compile(ast.Module(body=[loop], type_ignores=[]), "<actual existing final export>", "exec"),
        scope,
    )
    assert len(reads) == 2 and all("capsule-final" in str(p) for p in reads)
    assert (
        report["retained_target_diagnostics_unattributed"]["target_a"]["final_sync_warning"] is True
    )
    assert report["retained_target_diagnostics_unattributed"]["target_b"] == {
        "status": "unavailable"
    }
    assert report["hook_commands"] == []
    assert "SECRET" not in json.dumps(report)


def test_isolated_controller_imports_test_helper_without_changing_product_origin(tmp_path):
    import git_harness

    controller = capsule.SUPPORT / "controller.py"
    code = """import ast,sys
from pathlib import Path
from types import SimpleNamespace
path=Path(sys.argv[1])
tree=ast.parse(path.read_text())
prefix=[]
for node in tree.body:
 if isinstance(node,ast.Assert):break
 prefix.append(node)
scope={'__file__':str(path)}
exec(compile(ast.Module(body=prefix,type_ignores=[]),str(path),'exec'),scope)
assert Path(scope['git_harness'].__file__).resolve()==Path(sys.argv[2]).resolve()
scope['sys']=SimpleNamespace(platform='unsupported')
try:exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),scope)
except AssertionError:pass
else:raise AssertionError('native platform guard did not refuse')
print('isolated helper import and product origin verified')
"""
    result = subprocess.run(
        [sys.executable, "-I", "-c", code, str(controller), git_harness.__file__],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "isolated helper import and product origin verified"


@pytest.mark.parametrize(
    "system,machine,docker",
    [("darwin", "unsupported", False), ("linux", "x86_64", True), ("linux", "aarch64", False)],
)
def test_environment_guard_precedes_native_manifest_lookup(
    monkeypatch, tmp_path, system, machine, docker
):
    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform=system))
    monkeypatch.setattr(capsule, "platform", SimpleNamespace(machine=lambda: machine))
    monkeypatch.setattr(capsule, "Path", lambda *args: SimpleNamespace(is_file=lambda: docker))
    request = SimpleNamespace(
        config=SimpleNamespace(getoption=lambda *args: pytest.fail("native lookup forbidden"))
    )
    with pytest.raises(AssertionError, match="Linux ARM Docker"):
        capsule.exercise(request, monkeypatch, tmp_path / "out", tmp_path / "native")
    assert not (tmp_path / "out").exists()


def test_mac_intel_confinement_failure_precedes_native_lookup(monkeypatch, tmp_path):
    from tests.support.native_isolation import IsolationUnavailable

    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(capsule, "platform", SimpleNamespace(machine=lambda: "x86_64"))
    monkeypatch.setattr(capsule, "enable_loopback", lambda: None)

    def refused():
        raise IsolationUnavailable("synthetic confinement failure")

    monkeypatch.setattr(capsule, "verify_isolation", refused)
    request = SimpleNamespace(
        config=SimpleNamespace(getoption=lambda *args: pytest.fail("native lookup forbidden"))
    )
    with pytest.raises(AssertionError):
        capsule.exercise(request, monkeypatch, tmp_path / "out", tmp_path / "native")
    report = json.loads((tmp_path / "out/report.json").read_text())
    assert report["audited_root_invocations"] == 0
    assert "synthetic confinement failure" in report["error"]


@pytest.mark.parametrize("linked_work", [False, True])
def test_custom_profile_capsule_configures_and_checks_same_project_hooks(workspace, linked_work):
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.harnesses.codex.configuration import hook_edit
    from git_harness.invocation import installed_invocation

    if linked_work:
        canonical = workspace.root / 'private "project" Пример'
        workspace.work.rename(canonical)
        workspace.work.symlink_to(canonical, target_is_directory=True)
    custom = workspace.root / "custom-native-codex"
    custom.mkdir()
    env = {**workspace.environment, "CODEX_HOME": str(custom)}
    config = custom / "config.toml"
    requests = []
    original = []

    def configure(arguments, **options):
        directory = Path(arguments[arguments.index("--config-dir") + 1])
        request = ConfigureRequest(
            options["cwd"], directory, options["env"], installed_invocation(module="git_harness")
        )
        requests.append(request)
        assert request.config_directory == workspace.work
        assert request.environment["CODEX_HOME"] == str(custom)
        original.append(config.read_bytes())
        seeded = tomllib.loads(original[-1].decode())
        assert seeded == {
            "model": "fixture-model",
            "model_provider": "fixture",
            "check_for_update_on_startup": False,
            "analytics": {"enabled": False},
            "feedback": {"enabled": False},
            "otel": {"exporter": "none", "trace_exporter": "none", "metrics_exporter": "none"},
            "features": {
                "hooks": True,
                "remote_models": False,
                "plugins": False,
                "remote_plugin": False,
                "recommended_plugins": False,
            },
            "model_providers": {
                "fixture": {
                    "name": "TASK011 loopback",
                    "base_url": "http://127.0.0.1:12345/v1",
                    "env_key": "FIXTURE_API_KEY",
                    "wire_api": "responses",
                    "requires_openai_auth": False,
                }
            },
            "projects": {str(workspace.work.resolve()): {"trust_level": "trusted"}},
        }
        hook_edit(request).apply()
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    source = ast.parse(Path(capsule.__file__).read_text())
    function = next(
        node
        for node in source.body
        if isinstance(node, ast.FunctionDef) and node.name == "exercise"
    )
    block = next(
        node.body
        for node in ast.walk(function)
        if isinstance(node, ast.Try)
        and any(
            isinstance(item, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == "hooks" for target in item.targets
            )
            for item in node.body
        )
    )
    start = next(
        index
        for index, node in enumerate(block)
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "config" for target in node.targets)
    )
    end = next(index for index in range(start, len(block)) if isinstance(block[index], ast.Try))
    report = {}
    scope = dict(
        workspace=workspace,
        env=env,
        config=config,
        json=json,
        Path=Path,
        sys=sys,
        subprocess=SimpleNamespace(run=configure),
        report=report,
        provider=SimpleNamespace(url="http://127.0.0.1:12345"),
    )
    exec(
        compile(ast.Module(body=block[start:end], type_ignores=[]), str(capsule.__file__), "exec"),
        scope,
    )
    assert len(requests) == 1
    assert report["whole_configuration_preserved_by_Core_config"] is True
    assert config.read_bytes() == original[0] == scope["before"]
    assert not custom.is_relative_to(workspace.work.resolve())
    assert not (custom / "hooks.json").exists()
    assert not (Path(env["HOME"]) / ".codex/hooks.json").exists()


@pytest.mark.parametrize("mode", ["normal", "timeout", "wrong-birth"])
def test_darwin_failure_cleanup_signals_only_known_current_identity(tmp_path, mode):
    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    loop = next(
        node
        for node in ast.walk(source)
        if isinstance(node, ast.For)
        and isinstance(node.target, ast.Name)
        and node.target.id == "row"
        and isinstance(node.iter, ast.Name)
        and node.iter.id == "candidates"
    )
    calls = []
    identity = ProcessIdentity(1234, 56.0)

    def wait(timeout):
        calls.append(("wait", timeout))
        if mode == "timeout" and calls.count(("wait", 1)) == 1:
            raise psutil.TimeoutExpired(timeout)

    child = SimpleNamespace(
        create_time=lambda: 57.0 if mode == "wrong-birth" else 56.0,
        terminate=lambda: calls.append("TERM"),
        kill=lambda: calls.append("KILL"),
        wait=wait,
    )

    def process(pid):
        assert pid == identity.pid
        return child

    report = {"forced_cleanup": []}
    scope = {
        "candidates": [asdict(identity)],
        "ProcessIdentity": ProcessIdentity,
        "process_alive": lambda incoming: incoming == identity,
        "sys": SimpleNamespace(platform="darwin"),
        "psutil": SimpleNamespace(Process=process, TimeoutExpired=psutil.TimeoutExpired),
        "report": report,
    }
    exec(compile(ast.Module(body=[loop], type_ignores=[]), "<owned cleanup>", "exec"), scope)
    expected = [] if mode == "wrong-birth" else ["TERM", ("wait", 1)]
    if mode == "timeout":
        expected += ["KILL", ("wait", 1)]
    assert calls == expected
    assert report["forced_cleanup"] == ([] if mode == "wrong-birth" else [asdict(identity)])


def main_body(source="user"):
    sid = "01900000-0000-7000-8000-000000000001"
    turn = {"thread_id": sid, "session_id": sid, "turn_id": "turn-1", "request_kind": "turn"}
    if source != "absent":
        turn["thread_source"] = source
    return {
        "model": "fixture-model",
        "stream": True,
        "input": [
            {
                "type": "message",
                "role": "user",
                "content": [{"type": "input_text", "text": "TASK011_CORE_IMPORTED"}],
            }
        ],
        "client_metadata": {
            "thread_id": sid,
            "session_id": sid,
            "turn_id": "turn-1",
            "x-codex-turn-metadata": json.dumps(turn),
        },
    }


def test_missing_analytics_source_requires_sealed_imported_root():
    body = main_body("absent")
    sid = body["client_metadata"]["thread_id"]
    root = {"sid": sid, "sealed_import_sid": sid}
    assert protocol.recognize(body, root)["kind"] == "main"
    with pytest.raises(ValueError):
        protocol.recognize(body, {"sid": sid})
    with pytest.raises(ValueError):
        protocol.recognize(body, {"sid": sid, "sealed_import_sid": "different"})


@pytest.mark.parametrize("source", [None, "subagent", "thread_title", "unknown"])
def test_import_label_does_not_accept_explicit_other_sources(source):
    body = main_body(source)
    sid = body["client_metadata"]["thread_id"]
    with pytest.raises(ValueError):
        protocol.recognize(body, {"sid": sid, "sealed_import_sid": sid})


def test_real_get_prevents_metadata_zero_http_claim(monkeypatch, tmp_path):
    # Extract the exact callbacks without executing the native controller/module.
    parsed = ast.parse(Path(capsule.__file__).read_text())
    parser = next(
        n for n in ast.walk(parsed) if isinstance(n, ast.FunctionDef) and n.name == "parse_request"
    )
    controller = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    functions = [
        n
        for n in controller.body
        if isinstance(n, ast.FunctionDef) and n.name in {"provider_http_count", "write_import"}
    ]
    attempts = []
    scope = {
        "original_parse": Handler.parse_request,
        "http_attempts": attempts,
        "state_lock": threading.Lock(),
        "out": tmp_path,
        "json": json,
    }
    exec(
        compile(ast.Module(body=[parser], type_ignores=[]), "<current all-method parser>", "exec"),
        scope,
    )
    monkeypatch.setattr(Handler, "parse_request", scope["parse_request"])
    with offline_provider(steps=(), max_requests=1) as provider:
        child = SimpleNamespace(pid=55, poll=lambda: 0)

        def original(*args, **kwargs):
            return child

        processes = SimpleNamespace(Popen=original)
        report = {"known_native": []}

        def write(request):
            processes.Popen(
                [
                    "/opt/native/codex",
                    "app-server",
                    "--listen",
                    "unix://" + str(Path("/tmp").resolve() / "gh-codex-import-fake/control.sock"),
                ],
                cwd=tmp_path,
            )
            with urllib.request.urlopen(provider.url + "/models") as response:
                assert response.status == 200
                response.read()
            return request

        observe = {
            "checkpoint": capsule.checkpoint,
            "import_config": SimpleNamespace(subprocess=processes),
            "report": report,
            "identity": lambda pid: ProcessIdentity(pid, 25.0),
            "asdict": asdict,
            "psutil": psutil,
            "ADAPTER": SimpleNamespace(write_history=write),
            "ProcessIdentity": ProcessIdentity,
            "process_alive": lambda x: False,
            "CLIENT": Path("/opt/native/codex"),
            "OUT": tmp_path,
            "json": json,
            "Path": Path,
            "signal": signal,
        }
        exec(
            compile(
                ast.Module(body=functions, type_ignores=[]),
                "<current metadata observation>",
                "exec",
            ),
            observe,
        )
        with pytest.raises(AssertionError):
            observe["write_import"](object())
        assert processes.Popen is original
        assert attempts == [{"method": "GET", "path": "/models"}]
        assert len(provider.requests) == 0
        assert "native_import_config_no_provider_HTTP" not in report
        provider.assert_clean()


@pytest.mark.parametrize(
    "code,gone,mode",
    [
        (0, True, "success"),
        (-signal.SIGTERM, True, "success"),
        (7, True, "success"),
        (-signal.SIGINT, True, "success"),
        (None, False, "success"),
        (-signal.SIGTERM, False, "success"),
        (-signal.SIGTERM, True, "write-failure"),
        (-signal.SIGTERM, True, "extra-child"),
        (-signal.SIGTERM, True, "wrong-argv"),
    ],
)
def test_successful_import_helper_exit_oracle_is_scoped_to_completed_write(
    tmp_path, code, gone, mode
):
    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    functions = [
        node
        for node in source.body
        if isinstance(node, ast.FunctionDef)
        and node.name in {"provider_http_count", "write_import"}
    ]
    child = SimpleNamespace(pid=55, poll=lambda: code)

    def original(*args, **kwargs):
        return child

    processes = SimpleNamespace(Popen=original)
    report = {"known_native": []}

    def write(request):
        arguments = [
            "/opt/native/codex",
            "app-server",
            "--listen",
            "unix://" + str(Path("/tmp").resolve() / "gh-codex-import-fake/control.sock"),
        ]
        if mode == "wrong-argv":
            arguments[1] = "other-command"
        processes.Popen(arguments, cwd=tmp_path)
        if mode == "extra-child":
            processes.Popen(arguments, cwd=tmp_path)
        if mode == "write-failure":
            raise RuntimeError("controlled failed history write")
        return request

    scope = {
        "checkpoint": capsule.checkpoint,
        "import_config": SimpleNamespace(subprocess=processes),
        "report": report,
        "identity": lambda pid: ProcessIdentity(pid, 25.0),
        "asdict": asdict,
        "psutil": psutil,
        "ADAPTER": SimpleNamespace(write_history=write),
        "ProcessIdentity": ProcessIdentity,
        "process_alive": lambda incoming: not gone,
        "CLIENT": Path("/opt/native/codex"),
        "OUT": tmp_path,
        "json": json,
        "Path": Path,
        "signal": signal,
    }
    exec(
        compile(ast.Module(body=functions, type_ignores=[]), "<existing import oracle>", "exec"),
        scope,
    )
    request = object()
    accepted = mode == "success" and gone and code in {0, -signal.SIGTERM}
    if accepted:
        assert scope["write_import"](request) is request
        assert report["native_import_config_no_provider_HTTP"] is True
    else:
        with pytest.raises(RuntimeError if mode == "write-failure" else AssertionError):
            scope["write_import"](request)
        assert "native_import_config_no_provider_HTTP" not in report
    assert processes.Popen is original
    assert len(report["native_import_config_children"]) == (2 if mode == "extra-child" else 1)


@pytest.mark.parametrize("change", [None, "sender", "text", "sid", "missing-target"])
def test_ordinary_queue_classifier_requires_exact_unicode_from_and_selected_main(change):
    body = main_body()
    sid = body["client_metadata"]["thread_id"]
    root = {"sid": sid, "target": "/tmp/private-fixture/selected/agent.json"}
    text = protocol.user_text("TASK068_ORDINARY", root["target"])
    if change == "sender":
        text = text.replace("/tmp/private-fixture/selected/agent.json", "/tmp/other.json")
    elif change == "text":
        text += " changed"
    elif change == "sid":
        root["sid"] = "01900000-0000-7000-8000-000000000002"
    elif change == "missing-target":
        root.pop("target")
    body["input"][0]["content"][0]["text"] = text
    if change:
        with pytest.raises(ValueError):
            protocol.recognize(body, root)
    else:
        value = protocol.recognize(body, root)
        assert value["kind"] == "main" and value["marker"] == "TASK068_ORDINARY"
        assert value["last_user_text"] == text and "世界" in text and "\\n" in text


@pytest.mark.parametrize(
    "change",
    [
        None,
        "missing-Working",
        "early-response",
        "unknown",
        "cleanup",
        "postexit-loaded",
        "postexit-unknown",
        "tui-still-alive",
        "backend-dead",
        "exit-nonzero",
        "missing-registration",
        "registration-after-release",
        "queue-before-registration",
    ],
)
def test_ordinary_public_observation_cannot_turn_unknown_or_failed_order_into_pass(change):
    import runpy

    clock = 10**18  # Ordering is relative, independent of wall-clock magnitude.
    source = Path(capsule.__file__).with_name("exporter.py")
    function = runpy.run_path(str(source))["ordinary_gate_observation"]
    events = []
    for index, marker in enumerate(("TASK011_CORE_IDLE", "TASK011_CORE_BUSY", "TASK068_ORDINARY")):
        offset = clock + index * 10
        events.extend(
            [
                dict(
                    event="Working_while_response_pending",
                    marker=marker,
                    provider_pending_ns=offset + 1,
                    monotonic_ns=offset + 2,
                    screen_sha256="a" * 64,
                ),
                dict(event="mock_response_release", marker=marker, monotonic_ns=offset + 3),
                dict(
                    event="first_mock_response_write",
                    marker=marker,
                    monotonic_ns=offset + 5,
                    write_returned_monotonic_ns=offset + 4,
                ),
                dict(event="receiving_turn_completed", marker=marker, monotonic_ns=offset + 6),
            ]
        )
    events.extend(
        [
            dict(event="separate_Enter", marker="TASK011_CORE_IDLE", monotonic_ns=clock),
            dict(event="canonical_registered", view="ordinary-fresh", monotonic_ns=clock + 2),
            dict(event="native_queue_admission", monotonic_ns=clock + 20),
        ]
    )
    controller = dict(
        ordinary_shared_daemon_gate=True,
        forced_cleanup=[],
        remaining_known_native=[],
        views=[
            dict(
                exit=0,
                after_TUI_exit=dict(
                    tui_exited=True, backend_alive=True, loaded=False, activity="notLoaded"
                ),
            )
            for _ in range(2)
        ],
        fixture_daemon_cleanup=dict(signal="SIGTERM"),
        ordering=events,
    )
    if change == "missing-Working":
        events.pop(0)
    elif change == "early-response":
        events[2]["write_returned_monotonic_ns"] = 1
    elif change == "unknown":
        events[0]["monotonic_ns"] = None
    elif change == "cleanup":
        controller["forced_cleanup"] = [dict(pid=1)]
    elif change in {"postexit-loaded", "postexit-unknown"}:
        state = controller["views"][0]["after_TUI_exit"]
        state["loaded"] = True if change == "postexit-loaded" else None
        state["activity"] = "idle" if change == "postexit-loaded" else "unknown"
    elif change == "tui-still-alive":
        controller["views"][0]["after_TUI_exit"]["tui_exited"] = False
    elif change == "backend-dead":
        controller["views"][0]["after_TUI_exit"]["backend_alive"] = False
    elif change == "exit-nonzero":
        controller["views"][0]["exit"] = 1
    elif change == "missing-registration":
        events.pop(-2)
    elif change == "registration-after-release":
        events[-2]["monotonic_ns"] = clock + 4
    elif change == "queue-before-registration":
        events[-1]["monotonic_ns"] = clock + 1
    if change and change not in {"postexit-loaded", "postexit-unknown"}:
        with pytest.raises(AssertionError):
            function(controller)
    else:
        value = function(controller)
        assert value["gate"] and value["timing_threshold"] is None
        assert value["canonical_registration_before_response_release"] is True
        assert (
            value["after_exit"][0]["native_loaded"]
            is controller["views"][0]["after_TUI_exit"]["loaded"]
        )
        assert (
            value["after_exit"][0]["activity"]
            == controller["views"][0]["after_TUI_exit"]["activity"]
        )
        assert len(value["progress"]) == 3 and len(json.dumps(value).encode()) <= 2048


@pytest.mark.parametrize(
    "state",
    [
        "current",
        "absent",
        "duplicate",
        "target",
        "home",
        "cwd",
        "sid",
        "root-birth",
        "ended",
        "argv0",
        "extra-entry",
    ],
)
def test_native_fixture_matches_one_actual_helper_in_captured_core_tree(
    workspace,
    processes,
    state,
):
    from pathlib import Path
    from types import SimpleNamespace

    from git_harness.session import Target, process_alive

    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    function = next(
        node
        for node in source.body
        if isinstance(node, ast.FunctionDef) and node.name == "captured_launch"
    )
    parent = psutil.Process()
    core = ProcessIdentity(parent.pid, parent.create_time())
    home = Path(workspace.environment["CODEX_HOME"])
    home.mkdir(parents=True, exist_ok=True)
    target = Target(workspace.work / "selected.json", workspace.work)
    script = "import os,threading;"
    if state == "cwd":
        script += "os.chdir(" + repr(str(workspace.root)) + ");"
    script += "print('ready',flush=True);threading.Event().wait()"
    prefix = (sys.executable, "-I", "-c", script)
    argv = (
        *prefix,
        str(target.path) + (".other" if state == "target" else ""),
        str(workspace.work),
        "other" if state == "sid" else "",
    )
    if state == "argv0":
        argv = (str(Path(sys.executable).with_name("foreign-python")), *argv[1:])
    elif state == "extra-entry":
        argv = (*argv, "foreign-entry")
    children = []
    if state != "absent":
        for _ in range(2 if state == "duplicate" else 1):
            prior = workspace.environment["CODEX_HOME"]
            workspace.environment["CODEX_HOME"] = str(workspace.root if state == "home" else home)
            try:
                child = processes.spawn(argv, executable=parent.exe())
            finally:
                workspace.environment["CODEX_HOME"] = prior
            assert child.stdout.readline() == b"ready\n"
            children.append(child)
    if state == "ended":
        children[0].terminate()
        children[0].wait(timeout=2)
    if state == "root-birth":
        core = ProcessIdentity(core.pid, core.created_at + 1)

    class Parent:
        def __getattr__(self, name):
            return getattr(parent, name)

        def environ(self):
            return {"CODEX_HOME": str(home)}

    observed = SimpleNamespace(**vars(psutil))
    observed.Process = lambda pid: Parent() if pid == parent.pid else psutil.Process(pid)
    scope = dict(
        ProcessIdentity=ProcessIdentity,
        process_alive=process_alive,
        psutil=observed,
        Path=Path,
        os=__import__("os"),
        read_context=None,
        installed_invocation=lambda **kwargs: prefix,
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), "<captured helper>", "exec"), scope)
    result = scope["captured_launch"](target, core)
    if state == "current":
        actual = psutil.Process(children[0].pid)
        assert result == ProcessIdentity(actual.pid, actual.create_time())
    else:
        assert result is None
    assert not target.runtime_directory.exists() and not target.path.exists()


def test_native_worker_diagnostic_reads_current_single_pid_record(workspace):
    from uuid import uuid4

    from git_harness.processes import WorkerRecord, _worker_state
    from git_harness.session import Target

    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    function = next(
        node
        for node in source.body
        if isinstance(node, ast.FunctionDef) and node.name == "captured_worker_state"
    )
    scope = dict(WorkerRecord=WorkerRecord, _worker_state=_worker_state)
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "<actual worker diagnostic>", "exec"),
        scope,
    )
    target = Target(workspace.work / "selected.json", workspace.work)
    process = psutil.Process()
    value = dict(
        id=uuid4().hex,
        pid=process.pid,
        created_at=process.create_time(),
        agent_id="captured-original",
        cwd=str(workspace.work),
        command=[sys.executable],
    )
    directory = target.path.parent / "timers"
    directory.mkdir()
    expected = dict(state="closed", owner=dict(agent_id="captured-original"))
    (directory / (value["id"] + ".pid")).write_text(json.dumps({**value, "runtime": expected}))
    assert scope["captured_worker_state"](target, value) == expected
    assert not (target.runtime_directory / "workers").exists()


@pytest.mark.parametrize(
    "change", [None, "home", "uid", "old", "relocated", "updater-mode", "changed"]
)
def test_private_cleanup_inventory_requires_actual_fixture_process_context(
    tmp_path, monkeypatch, change
):
    import os

    from git_harness.harnesses.codex import registration, storage
    from git_harness.session import process_alive

    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    function = next(
        n
        for n in source.body
        if isinstance(n, ast.FunctionDef) and n.name == "capture_private_daemon"
    )
    home = tmp_path / "private-home"
    home.mkdir()
    started = psutil.Process().create_time()
    child = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(60)"],
        env={**os.environ, "CODEX_HOME": str(home)},
    )
    original = registration._snapshot
    calls = []
    outsider = tmp_path / "other-binary"
    outsider.touch()

    def snapshot(process):
        facts = list(original(process))
        facts[3] = (sys.executable, "app-server", "daemon", "pid-update-loop")
        if change == "home":
            facts[5] = {"CODEX_HOME": str(tmp_path)}
        elif change == "uid":
            facts[1] += 1
        elif change == "relocated":
            facts[2] = outsider
        elif change == "updater-mode":
            facts[3] += ("--unknown",)
        elif change == "changed" and calls:
            facts[4] = tmp_path / "changed"
        calls.append(True)
        return tuple(facts)

    monkeypatch.setattr(registration, "_snapshot", snapshot)
    report = {"known_native": []}
    scope = dict(
        psutil=psutil,
        registration=registration,
        os=os,
        storage=storage,
        HOME=home,
        CLIENT=Path(sys.executable),
        process_alive=process_alive,
        asdict=asdict,
        report=report,
    )
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "<private inventory>", "exec"), scope
    )
    try:
        if change not in (None, "relocated"):
            with pytest.raises(AssertionError):
                scope["capture_private_daemon"](
                    child.pid,
                    psutil.Process(child.pid).create_time() + 1 if change == "old" else started,
                    updater=True,
                )
            assert report["known_native"] == []
        else:
            actual = scope["capture_private_daemon"](child.pid, started, updater=True)
            assert actual == ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
            assert report["known_native"] == [asdict(actual)]
    finally:
        child.terminate()
        child.wait(timeout=5)


@pytest.mark.parametrize("rejection", ["mode", "relocated-entry"])
def test_failed_native_mode_validation_keeps_backend_and_updater_for_actual_cleanup(
    tmp_path, monkeypatch, processes, rejection
):
    import os
    import select
    import socket

    from git_harness.harnesses.codex import api, owned, registration, storage
    from git_harness.session import process_alive

    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    functions = [
        n
        for n in source.body
        if isinstance(n, ast.FunctionDef)
        and n.name in {"capture_private_daemon", "capture_private_updater"}
    ]
    backend_function = next(
        n
        for n in ast.walk(source)
        if isinstance(n, ast.FunctionDef) and n.name == "private_backend"
    )
    home = tmp_path / "private-home"
    (home / "app-server-daemon").mkdir(parents=True)
    started = psutil.Process().create_time()
    processes.workspace.environment["CODEX_HOME"] = str(home)
    children = [
        processes.spawn(
            [
                sys.executable,
                "-c",
                "import threading; print('ready', flush=True); threading.Event().wait()",
            ],
            stdout=subprocess.PIPE,
        )
        for _ in range(2)
    ]
    backend, updater = children
    relocated = home / "packages/app-server-daemon/releases/observed-native/bin/codex"
    relocated.parent.mkdir(parents=True)
    relocated.touch()
    (home / "app-server-daemon/daemon-updater.pid").write_text(json.dumps({"pid": updater.pid}))
    original = registration._snapshot

    def snapshot(process):
        facts = list(original(process))
        facts[3] = (
            (sys.executable, "app-server", "daemon", "pid-update-loop")
            if process.pid == updater.pid
            else (sys.executable, "app-server", "--listen", "unix://", "--new-unrecognized-mode")
        )
        if rejection == "relocated-entry":
            facts[2] = relocated
            if process.pid == backend.pid:
                facts[3] = (
                    sys.executable,
                    "app-server",
                    "--listen",
                    "unix://",
                    "--analytics-default-enabled",
                    "--managed-daemon",
                )
        return tuple(facts)

    monkeypatch.setattr(registration, "_snapshot", snapshot)
    report = {"known_native": [], "forced_cleanup": []}
    private_daemons = []

    def rejected(*args):
        assert len(report["known_native"]) == 1
        if rejection == "relocated-entry":
            return owned.server(*args)
        raise api.APIError("controlled native predicate rejection")

    class Peer:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def connect(self, path):
            assert path == str(home / "app-server-control/app-server-control.sock")

    scope = dict(
        psutil=psutil,
        registration=registration,
        os=os,
        storage=storage,
        HOME=home,
        CLIENT=Path(sys.executable),
        process_alive=process_alive,
        asdict=asdict,
        report=report,
        json=json,
        current=SimpleNamespace(state={}),
        socket=SimpleNamespace(
            socket=lambda *args: Peer(), AF_UNIX=socket.AF_UNIX, SOCK_STREAM=socket.SOCK_STREAM
        ),
        endpoint=home / "app-server-control/app-server-control.sock",
        api=SimpleNamespace(_peer=lambda peer: (backend.pid, os.getuid(), None)),
        owned=SimpleNamespace(endpoint_identity=lambda endpoint: None, server=rejected),
        started=started,
        private_daemons=private_daemons,
        WORK=tmp_path,
        Budget=lambda value: value,
        remaining=lambda: 1,
        sys=sys,
        ProcessIdentity=ProcessIdentity,
        select=select,
        signal=signal,
    )
    exec(
        compile(
            ast.Module(body=functions + [backend_function], type_ignores=[]),
            "<actual private readiness>",
            "exec",
        ),
        scope,
    )
    try:
        # The mocked peer can return a PID before the intended child program
        # enters. Establish that precondition before reading real OS metadata.
        for child in children:
            assert child.stdout.readline() == b"ready\n"
        with pytest.raises(
            api.APIError, match="controlled native predicate|process context differs"
        ):
            scope["private_backend"]()
        assert [p.pid for p in private_daemons] == [backend.pid]
        # Execute actual best-effort finally inventory after the failed server oracle.
        inventory = next(
            n
            for n in ast.walk(source)
            if isinstance(n, ast.Try)
            and n.body
            and isinstance(n.body[0], ast.Expr)
            and ast.unparse(n.body[0]) == "capture_private_updater(started)"
        )
        exec(
            compile(ast.Module(body=[inventory], type_ignores=[]), "<updater inventory>", "exec"),
            scope,
        )
        assert len(report["known_native"]) == 2
        # Execute the existing finally cleanup loop against these actual Python
        # children. No Codex process or native provider is launched.
        cleanup = next(
            n
            for n in ast.walk(source)
            if isinstance(n, ast.For)
            and isinstance(n.target, ast.Name)
            and n.target.id == "row"
            and isinstance(n.iter, ast.Name)
            and n.iter.id == "candidates"
        )
        scope["candidates"] = list(reversed(report["known_native"]))
        exec(
            compile(ast.Module(body=[cleanup], type_ignores=[]), "<actual cleanup>", "exec"), scope
        )
        assert [row["pid"] for row in report["forced_cleanup"]] == [updater.pid, backend.pid]
        assert all(process_alive(ProcessIdentity(**row)) is False for row in report["known_native"])
    finally:
        for child in children:
            if child.poll() is None:
                child.kill()
            child.wait(timeout=5)
            child.stdout.close()


@pytest.mark.parametrize("age", [-0.01, 0, 0.01])
def test_private_inventory_uses_one_birth_clock_even_when_wall_epoch_is_ahead(tmp_path, age):
    import os

    from git_harness.harnesses.codex import registration, storage

    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    ordinary = next(
        n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == "ordinary_gate"
    )
    boundary = next(
        n
        for n in ordinary.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "started" for t in n.targets)
    )
    # Model Linux's integer boot-time offset explicitly: the wall epoch can be
    # ahead of an actual newly born process's reported create_time(). No sleep or
    # time padding is permitted to make a process enter cleanup inventory.
    process = SimpleNamespace(create_time=lambda: 100.0)
    clocks = dict(
        psutil=SimpleNamespace(Process=lambda: process), time=SimpleNamespace(time=lambda: 100.999)
    )
    exec(
        compile(ast.Module(body=[boundary], type_ignores=[]), "<actual fixture boundary>", "exec"),
        clocks,
    )
    assert clocks["started"] == 100.0
    actual = ProcessIdentity(1234, 100.0 + age)
    binary = Path(sys.executable).resolve()
    arguments = (str(binary), "app-server", "daemon", "pid-update-loop")
    facts = (actual, os.getuid(), binary, arguments, tmp_path, {"CODEX_HOME": str(tmp_path)})
    assert actual.created_at < clocks["time"].time()
    report = {"known_native": []}
    helper = next(
        n
        for n in source.body
        if isinstance(n, ast.FunctionDef) and n.name == "capture_private_daemon"
    )
    scope = dict(
        psutil=SimpleNamespace(Process=lambda pid: process),
        registration=SimpleNamespace(
            _snapshot=lambda p: facts, entry_matches=registration.entry_matches
        ),
        os=os,
        storage=storage,
        HOME=tmp_path,
        CLIENT=binary,
        process_alive=lambda value: True,
        asdict=asdict,
        report=report,
    )
    exec(
        compile(ast.Module(body=[helper], type_ignores=[]), "<actual private capture>", "exec"),
        scope,
    )
    if age < 0:
        with pytest.raises(AssertionError):
            scope["capture_private_daemon"](actual.pid, clocks["started"], updater=True)
        assert not report["known_native"]
    else:
        assert (
            scope["capture_private_daemon"](actual.pid, clocks["started"], updater=True) == actual
        )
        assert report["known_native"] == [asdict(actual)]


@pytest.mark.parametrize("prior", [None, "original failure"])
def test_partial_updater_pid_json_in_finally_preserves_the_primary_result(prior):
    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    ordinary = next(
        n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == "ordinary_gate"
    )
    block = next(n for n in ordinary.body if isinstance(n, ast.Try))

    def incomplete(_started):
        json.loads('{"pid":')

    scope = dict(
        renderer=None,
        capture_private_updater=incomplete,
        started=100.0,
        psutil=psutil,
        json=json,
        report={},
    )
    body = ast.parse("raise RuntimeError('original failure')" if prior else "completed=True").body
    guarded = ast.Try(body=body, handlers=[], orelse=[], finalbody=block.finalbody)
    code = compile(
        ast.fix_missing_locations(ast.Module(body=[guarded], type_ignores=[])),
        "<actual ordinary finally>",
        "exec",
    )
    if prior:
        with pytest.raises(RuntimeError, match=prior):
            exec(code, scope)
    else:
        exec(code, scope)
        assert scope["completed"] is True
    assert scope["report"] == {}


@pytest.mark.parametrize(
    "main_failed,cleanup_state,observer_failed",
    [
        (True, "ended", False),
        (True, "unknown", False),
        (True, None, True),
        (False, "ended", False),
        (False, None, False),
    ],
)
def test_actual_controller_report_precedes_cleanup_and_exit_remains_authoritative(
    tmp_path, main_failed, cleanup_state, observer_failed
):
    import copy
    import os
    from contextlib import suppress
    from unittest.mock import Mock

    from git_harness.session import atomic_json
    from tests.native.codex import exporter

    tree = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    actual = next(
        node
        for node in tree.body
        if isinstance(node, ast.Try)
        and any(
            isinstance(item, ast.For)
            and isinstance(item.iter, ast.Name)
            and item.iter.id == "candidates"
            for item in node.finalbody
        )
    )
    body = ast.parse(
        "raise RuntimeError('PRIMARY_FIXTURE_FAILURE')"
        if main_failed
        else "report['result']='passed'"
    ).body
    guarded = ast.Try(
        body=body,
        handlers=copy.deepcopy(actual.handlers),
        orelse=[],
        finalbody=copy.deepcopy(actual.finalbody),
    )
    final_exit = next(
        node
        for node in tree.body
        if isinstance(node, ast.Raise)
        and isinstance(node.exc, ast.Call)
        and isinstance(node.exc.func, ast.Name)
        and node.exc.func.id == "SystemExit"
    )
    out, work, home = (
        tmp_path / name for name in ("report-evidence", "report-work", "report-home")
    )
    for path in (out, work, home):
        path.mkdir(mode=0o700)
    (work / "original.txt").write_bytes(b"unchanged private Native fixture")
    report = {
        "result": "failed",
        "views": [],
        "known_native": [{"pid": 99999999, "created_at": 1.0}],
        "forced_cleanup": [],
    }
    publication, observed_before_cleanup, identity_checks = [], [], []
    signals = Mock(side_effect=AssertionError("unconfirmed resource must not be signaled"))

    def publish(path, data):
        publication.append(path)
        if observer_failed:
            raise PermissionError("OBSERVER_PRIVATE")
        atomic_json(path, data)

    def export(roots, destination):
        if destination.name == "before-cleanup":
            path = out / "controller.json"
            observed_before_cleanup.append(json.loads(path.read_text()) if path.exists() else None)
        return exporter.export_roots(roots, destination)

    def alive(identity):
        identity_checks.append(identity)
        if cleanup_state is None:
            return False
        return True if len(identity_checks) == 1 else False if cleanup_state == "ended" else None

    scope = dict(
        OUT=out,
        WORK=work,
        HOME=home,
        report=report,
        json=json,
        active=None,
        atomic_json=publish,
        suppress=suppress,
        checkpoint=lambda *args, **kwargs: None,
        export_roots=export,
        ProcessIdentity=ProcessIdentity,
        process_alive=alive,
        sys=SimpleNamespace(platform="linux"),
        os=SimpleNamespace(
            pidfd_open=lambda pid: os.open(work / "original.txt", os.O_RDONLY), close=os.close
        ),
        signal=SimpleNamespace(pidfd_send_signal=signals),
    )
    code = compile(
        ast.fix_missing_locations(
            ast.Module(body=[guarded, copy.deepcopy(final_exit)], type_ignores=[])
        ),
        "<actual controller report and cleanup>",
        "exec",
    )
    if cleanup_state is not None:
        with pytest.raises(AssertionError):
            exec(code, scope)
        status = 1  # Actual uncaught controller assertion is a nonzero process exit.
    else:
        with pytest.raises(SystemExit) as ended:
            exec(code, scope)
        status = ended.value.code
    assert len(publication) == 1
    assert len(observed_before_cleanup) == 1
    if observer_failed:
        assert observed_before_cleanup == [None]
    else:
        early = observed_before_cleanup[0]
        assert early["result"] == ("failed" if main_failed else "passed")
        assert "after_cleanup_export" not in early
        if main_failed:
            assert "PRIMARY_FIXTURE_FAILURE" in early["error"]
    saved = json.loads((out / "controller.json").read_text())
    assert "OBSERVER_PRIVATE" not in json.dumps(saved)
    if main_failed:
        assert "PRIMARY_FIXTURE_FAILURE" in saved["error"]
        assert "RuntimeError" in saved["traceback"] and status != 0
    if cleanup_state is None:
        assert saved["after_cleanup_export"]["complete_regular_files"]
        assert status == (1 if main_failed else 0)
    signals.assert_not_called()
    assert (work / "original.txt").read_bytes() == b"unchanged private Native fixture"

    wrapper = ast.parse(Path(capsule.__file__).read_text())
    actual_assertion = next(
        node
        for node in ast.walk(wrapper)
        if isinstance(node, ast.Assert)
        and isinstance(node.test, ast.BoolOp)
        and ast.unparse(node.test).startswith("result.returncode == 0 and report['controller']")
    )
    check = compile(
        ast.Module(body=[actual_assertion], type_ignores=[]),
        "<actual capsule completion guard>",
        "exec",
    )
    completed = dict(result=SimpleNamespace(returncode=status), report={"controller": saved})
    if main_failed or cleanup_state is not None:
        with pytest.raises(AssertionError):
            exec(check, completed)
    else:
        exec(check, completed)


def test_retention_copies_regular_socket_names_and_links_but_skips_ephemeral_endpoints(
    tmp_path, monkeypatch, capsys
):
    import os
    import socket
    import stat
    import tempfile

    from scripts.run_native import retain_private_evidence

    with tempfile.TemporaryDirectory(prefix="gh-ret-", dir="/tmp") as short:
        source = Path(short) / "case"
        source.mkdir()
        (source / "regular.sock").write_bytes(b"preserved evidence")
        (source / "directory.sock").mkdir()
        (source / "directory.sock" / "state").write_bytes(b"directory retained")
        os.mkfifo(source / "pipe-state")
        (source / "fake-device").touch()
        (source / "outside-link").symlink_to(tmp_path / "outside")
        (tmp_path / "outside").write_text("not followed")
        original = Path.lstat

        def lstat(path, *args, **kwargs):
            value = original(path, *args, **kwargs)
            if path == source / "fake-device":
                return os.stat_result((stat.S_IFCHR | 0o600, *value[1:]))
            return value

        monkeypatch.setattr(Path, "lstat", lstat)
        saved = tmp_path / "retained"
        with socket.socket(socket.AF_UNIX) as endpoint:
            endpoint.bind(str(source / "unrelated-extension"))
            (source / "socket-link").symlink_to(source / "unrelated-extension")
            retain_private_evidence(source, saved)
        assert (saved / "regular.sock").read_bytes() == b"preserved evidence"
        assert (saved / "directory.sock" / "state").read_bytes() == b"directory retained"
        assert (saved / "outside-link").is_symlink()
        assert (saved / "outside-link").readlink() == tmp_path / "outside"
        assert (saved / "socket-link").is_symlink()
        assert (saved / "socket-link").readlink() == source / "unrelated-extension"
        assert not any(
            (saved / name).exists() for name in ("pipe-state", "fake-device", "unrelated-extension")
        )
        assert "omitted 3 non-regular endpoints" in capsys.readouterr().err


@pytest.mark.parametrize("error_kind", ["io", "copytree"])
def test_retention_io_failure_preserves_primary_result_public_report_and_partial_bytes(
    tmp_path, monkeypatch, capsys, error_kind
):
    import shutil

    from scripts import run_native

    report = tmp_path / "client.json"
    report.write_text('{"tests":3,"failures":1,"exit":1}\n')
    source = tmp_path / "source"
    source.mkdir()
    destination = report.with_suffix(".private")

    def failed_copy(*args, **kwargs):
        assert kwargs["symlinks"] is True and callable(kwargs["ignore"])
        destination.mkdir()
        (destination / "partial").write_bytes(b"actual retained bytes")
        if error_kind == "io":
            raise PermissionError("private path not exported")
        raise shutil.Error([("private source", "private target", "copy failed")])

    monkeypatch.setattr(run_native.shutil, "copytree", failed_copy)
    assert run_native.retain_private_evidence(source, destination) is None
    assert json.loads(report.read_text())["exit"] == 1
    assert (destination / "partial").read_bytes() == b"actual retained bytes"
    warning = capsys.readouterr().err
    assert "retention incomplete:" in warning and "private" not in warning


@pytest.mark.parametrize(
    "label,state_oversized", [("native", False), ("native", True), ("core", False)]
)
def test_native_release_cache_inventory_does_not_hide_incomplete_session_state(
    tmp_path, label, state_oversized
):
    import runpy

    export = runpy.run_path(str(capsule.SUPPORT / "exporter.py"))["export_roots"]
    root = tmp_path / "private-home"
    binary = root / "packages/app-server-daemon/releases/future-release/bin/any-binary"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"cache exceeds test limit")
    state = root / "sessions/session.jsonl"
    state.parent.mkdir()
    state.write_bytes(b"state-too-large" if state_oversized else b"{}")
    destination = tmp_path / "exported"
    result = export({label: root}, destination, max_file=4)
    items = {item["path"]: item for item in result["files"]}
    assert items[str(binary.relative_to(root))]["result"] == (
        "native_tool_cache_excluded" if label == "native" else "size_limit_not_read"
    )
    assert not (destination / label / binary.relative_to(root)).exists()
    assert result["complete_regular_files"] is (label == "native" and not state_oversized)
    if not state_oversized:
        assert (destination / label / state.relative_to(root)).read_bytes() == b"{}"


@pytest.mark.parametrize("physical_text", [None, "Вопрос 世界\nliteral second line"])
@pytest.mark.parametrize("advertisement", [b"\x1b[?2004h", b"", b"\x1b[?2004h\x1b[?2004l"])
def test_first_real_enter_defers_registration_check_until_mock_response_is_pending(
    tmp_path, physical_text, advertisement
):
    import hashlib
    import re

    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    function = next(
        n for n in ast.walk(source) if isinstance(n, ast.FunctionDef) and n.name == "turn"
    )
    marker = "TASK011_CORE_IDLE"
    sid = "01900000-0000-7000-8000-000000000001"
    pending = tmp_path / f"ordinary-{marker}-pending.json"
    release = tmp_path / f"ordinary-{marker}-release"
    first = tmp_path / f"ordinary-{marker}-first-write.json"
    target = SimpleNamespace(path=tmp_path / "selected.json")
    state = dict(count=0, text="", working=False)
    calls = []
    current = SimpleNamespace(master=12345, transcript=bytearray(advertisement))

    def write(_master, data):
        calls.append(data)
        if data == b"\r":
            assert not hasattr(current, "native") and state["count"] == 0
            state.update(count=1, working=True)
            pending.write_text(
                json.dumps(dict(sid=sid, last_user_text=state["text"], pending_monotonic_ns=1))
            )
        else:
            assert data.startswith(b"\x1b[200~") and data.endswith(b"\x1b[201~")
            state["text"] = data[len(b"\x1b[200~") : -len(b"\x1b[201~")].decode()
        return len(data)

    def registered():
        assert pending.exists() and not release.exists() and not first.exists()
        calls.append("registered-while-pending")
        current.native = SimpleNamespace(session_id=sid)
        return True

    def wait(predicate):
        if release.exists() and not first.exists():
            first.write_text(json.dumps(dict(marker=marker, write_returned_monotonic_ns=4)))
            state["working"] = False
        assert predicate()

    current.wait, current.registered = wait, registered
    events = []
    native_protocol = dict(vars(protocol))
    if physical_text is not None:
        native_protocol["user_text"] = lambda *args: physical_text
    scope = dict(
        request_count=lambda: state["count"],
        renderer=SimpleNamespace(
            capture=lambda: ("Working " if state["working"] else "") + state["text"]
        ),
        protocol=native_protocol,
        target=target,
        os=SimpleNamespace(write=write),
        stamp=lambda event, **fields: events.append(event),
        OUT=tmp_path,
        json=json,
        re=re,
        hashlib=hashlib,
        publish_registered=lambda view: calls.append("published"),
        completed=lambda *args, **kwargs: release.exists() and first.exists(),
        cli=lambda *args: pytest.fail("first turn must not submit a bootstrap queue command"),
    )
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "<actual ordinary turn>", "exec"),
        scope,
    )
    if advertisement != b"\x1b[?2004h":
        with pytest.raises(AssertionError, match="bracketed paste is not enabled"):
            scope["turn"](current, marker)
        assert calls == [] and state["count"] == 0 and not pending.exists()
        return
    scope["turn"](current, marker)
    expected_text = native_protocol["user_text"](marker, target.path)
    assert calls == [
        b"\x1b[200~" + expected_text.encode() + b"\x1b[201~",
        b"\r",
        "registered-while-pending",
        "published",
    ]
    assert events.count("separate_Enter") == 1
    assert events.index("Working_while_response_pending") < events.index("mock_response_release")
    assert state["count"] == 1


@pytest.mark.parametrize(
    "trusted,screen,ready",
    [
        (False, "? for shortcuts", False),
        (True, "? for shortcuts Hooks need review", False),
        (True, "? for shortcuts Trusting hooks", False),
        (True, "? for shortcuts", True),
    ],
)
def test_first_physical_input_waits_for_normal_hook_consent_to_finish(trusted, screen, ready):
    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    function = next(
        n for n in ast.walk(source) if isinstance(n, ast.FunctionDef) and n.name == "ready"
    )
    scope = dict(
        renderer=SimpleNamespace(capture=lambda: screen),
        sid=None,
        current=SimpleNamespace(trust_confirmed=trusted),
    )
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "<actual ordinary ready>", "exec"),
        scope,
    )
    assert scope["ready"]() is ready


@pytest.mark.parametrize(
    "state",
    [
        "loaded",
        "unloaded",
        "unknown",
        "api-error",
        "tui-alive",
        "backend-dead",
        "exit-nonzero",
        "no-paste-mode",
        "disabled-paste-mode",
        "history-only",
        "wrong-text",
        "wrong-cursor",
    ],
)
def test_ordinary_close_requires_actual_tui_exit_and_preserves_backend_metadata(tmp_path, state):
    import re
    from contextlib import contextmanager

    from git_harness.harnesses.codex import api

    tree = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    gate = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "ordinary_gate"
    )
    close = next(n for n in gate.body if isinstance(n, ast.FunctionDef) and n.name == "close")
    close.body = [
        ast.copy_location(ast.Global(names=n.names), n) if isinstance(n, ast.Nonlocal) else n
        for n in close.body
    ]
    loaded = True if state == "loaded" else False if state == "unloaded" else None
    activity = "idle" if loaded is True else "notLoaded" if loaded is False else "unknown"
    writes, events, closed, requests = [], [], [], []
    current = SimpleNamespace(
        master=5,
        status=256 if state == "exit-nonzero" else 0,
        backend="backend",
        tui="tui",
        name="fresh",
        state={},
        native=SimpleNamespace(session_id="selected"),
        transcript=b"\x1b[?2004h/quit",
    )
    current.wait = lambda predicate: require(predicate())

    def require(value):
        assert value

    @contextmanager
    def connection(native, budget):
        requests.append(native)
        if state == "api-error":
            raise api.APIError("unverified metadata")
        peer = SimpleNamespace(
            loaded=lambda: ["selected"] if loaded is True else [],
            thread=lambda *args: SimpleNamespace(status=activity, direct_input=True),
        )
        yield peer

    if state == "no-paste-mode":
        current.transcript = b"/quit"
    elif state == "disabled-paste-mode":
        current.transcript += b"\x1b[?2004l"
    screen = "› /quit"
    cursor = (7, 0)
    if state == "history-only":
        screen, cursor = "› /quit\n› unrelated", (11, 1)
    elif state == "wrong-text":
        screen, cursor = "› /quit extra", (13, 0)
    elif state == "wrong-cursor":
        cursor = (2, 0)
    renderer = SimpleNamespace(
        capture=lambda: screen, cursor=lambda: cursor, close=lambda: closed.append(True)
    )
    scope = dict(
        re=re,
        os=SimpleNamespace(
            write=lambda *args: writes.append(args),
            waitstatus_to_exitcode=lambda status: status >> 8,
        ),
        process_alive=lambda identity: (
            state != "backend-dead" if identity == "backend" else state == "tui-alive"
        ),
        renderer=renderer,
        runtime=SimpleNamespace(connection=connection),
        Budget=lambda timeout: timeout,
        remaining=lambda: 1,
        WORK=tmp_path,
        OUT=tmp_path,
        stamp=lambda event, **facts: events.append(dict(event=event, **facts)),
        api=api,
    )
    exec(
        compile(ast.Module(body=[close], type_ignores=[]), "<actual ordinary close>", "exec"), scope
    )
    refused_input = state in {
        "no-paste-mode",
        "disabled-paste-mode",
        "history-only",
        "wrong-text",
        "wrong-cursor",
    }
    if refused_input or state in {"tui-alive", "backend-dead", "exit-nonzero"}:
        with pytest.raises(AssertionError):
            scope["close"](current)
        assert not closed and not requests
    else:
        scope["close"](current)
        assert closed == [True] and len(requests) == 1
        actual = current.state["after_TUI_exit"]
        assert actual["tui_exited"] is True and actual["backend_alive"] is True
        if state == "api-error":
            assert actual["loaded"] is None and actual["activity"] == "unknown"
            assert actual["read_status"] == "unverified"
        else:
            assert actual["loaded"] is (loaded is True)
            assert actual["activity"] == activity
        assert events[-1]["event"] == "ordinary_TUI_exit_shared_backend_preserved"
        assert (tmp_path / "fresh-terminal.bin").read_bytes() == current.transcript
    expected = (
        []
        if state in {"no-paste-mode", "disabled-paste-mode"}
        else [(5, b"\x1b[200~/quit\x1b[201~")]
    )
    if not refused_input:
        expected.append((5, b"\r"))
        assert [event["event"] for event in events[:3]] == [
            "ordinary_quit_text_written",
            "ordinary_quit_text_visible",
            "ordinary_quit_Enter",
        ]
    assert writes == expected


@pytest.mark.parametrize("fault", [None, "missing", "refused", "permission", "endpoint", "server"])
def test_ordinary_backend_retries_only_connect_and_never_waits_for_updater(
    fault, tmp_path, monkeypatch
):
    import os
    import socket

    from git_harness.harnesses.codex import api

    source = ast.parse(
        (Path(__file__).resolve().parents[1] / "native/codex/controller.py").read_text()
    )
    function = next(
        n
        for n in ast.walk(source)
        if isinstance(n, ast.FunctionDef) and n.name == "private_backend"
    )
    from tests.support import codex_progress as progress

    monkeypatch.setattr(progress, "sys", SimpleNamespace(platform="darwin"))
    out = tmp_path / "native-tests-live/test_ordinary_shared_daemon_g0/codex-ordinary-evidence"
    out.mkdir(parents=True)
    calls = []
    current = SimpleNamespace(
        state={},
        name="ordinary-fresh",
        core=ProcessIdentity(43, 1.0),
        status=None,
        transcript=bytearray(b"Error: controlled startup (os error 1) token=SECRET\n"),
    )
    backend = ProcessIdentity(42, 1.5)
    error = {
        "missing": FileNotFoundError(2, "private"),
        "refused": ConnectionRefusedError(61, "private"),
        "permission": PermissionError(1, "private"),
        "endpoint": FileNotFoundError(2, "private"),
        "server": api.APIError("private"),
    }.get(fault)

    class Peer:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def connect(self, path):
            calls.append("connect")
            if fault in {"missing", "refused", "permission"}:
                raise error

    def endpoint_identity(path):
        calls.append("endpoint")
        if fault == "endpoint":
            raise error

    def server(*args):
        calls.append("server")
        if fault == "server":
            raise error

    scope = dict(
        current=current,
        sys=SimpleNamespace(platform="darwin"),
        OUT=out,
        report={"views": [current.state]},
        checkpoint=progress.checkpoint,
        ordinary_endpoint_state=progress.ordinary_endpoint_state,
        ordinary_startup_details=progress.ordinary_startup_details,
        asdict=asdict,
        sid=None,
        socket=SimpleNamespace(
            socket=lambda *args: Peer(), AF_UNIX=socket.AF_UNIX, SOCK_STREAM=socket.SOCK_STREAM
        ),
        endpoint=tmp_path / "socket",
        api=SimpleNamespace(_peer=lambda peer: (42, os.getuid(), None)),
        os=os,
        owned=SimpleNamespace(endpoint_identity=endpoint_identity, server=server),
        capture_private_daemon=lambda *args: backend,
        started=1.0,
        private_daemons=[],
        capture_private_updater=lambda *args: pytest.fail("updater is not readiness"),
        WORK=tmp_path,
        HOME=tmp_path,
        Budget=lambda value: value,
        remaining=lambda: 15,
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), "<actual readiness>", "exec"), scope)
    if fault in {"missing", "refused"}:
        assert scope["private_backend"]() is False
        assert calls == ["connect"]
        assert current.state["readiness"]["connect_succeeded"] is False
        recovered = progress.recover(tmp_path)
        assert len(recovered) == 1 and recovered[0]["fixture_mode"] == "ordinary"
        observed = recovered[0]["controller"]["prior"]["last_view"]
        assert observed["readiness"] == current.state["readiness"]
        assert observed["endpoint_state"]["alias_exists"] is False
        snapshot = observed["startup_failure"]
        assert snapshot["process"] == asdict(current.core) and snapshot["exit"] is None
        assert snapshot["output_bytes"] == len(current.transcript)
        assert "os error 1" in snapshot["output"] and "SECRET" not in json.dumps(snapshot)
    elif error is not None:
        with pytest.raises(type(error)) as caught:
            scope["private_backend"]()
        assert caught.value is error
        assert len(calls) == (1 if fault == "permission" else 2 if fault == "endpoint" else 3)
    else:
        assert scope["private_backend"]() is True
        assert calls == ["connect", "endpoint", "server"]
    assert current.state["readiness"]["attempts"] == 1
    if fault in {None, "server"}:
        assert scope["private_daemons"] == [backend]


def test_ordinary_view_uses_original_event_wait_without_added_phase_budget():
    source = ast.parse(
        (Path(__file__).resolve().parents[1] / "native/codex/controller.py").read_text()
    )
    ordinary = next(
        n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == "ordinary_gate"
    )
    view = next(n for n in ordinary.body if isinstance(n, ast.FunctionDef) and n.name == "view")
    # The original View.wait pumps native/process/provider events; API calls retain their budgets.
    assert not any(isinstance(n, ast.FunctionDef) and n.name == "wait" for n in view.body)
    assert not any(
        isinstance(n, ast.Assign) and any(ast.unparse(t) == "current.wait" for t in n.targets)
        for n in view.body
    )


@pytest.mark.parametrize(
    "failure_stage", ["root_lookup", "recognition", "admission", "response", None]
)
def test_actual_provider_callback_records_rejection_stage_without_relaxing_contract(
    tmp_path, failure_stage
):
    import hashlib
    from dataclasses import replace

    from tests.support import codex_progress
    from tests.support.offline_provider import Step

    tree = ast.parse(Path(capsule.__file__).read_text())
    callback = next(
        n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "response"
    )
    body = main_body()
    root = {"sid": body["client_metadata"]["thread_id"]}
    if failure_stage != "root_lookup":
        (tmp_path / "selected-root.json").write_text(json.dumps(root))
    if failure_stage == "recognition":
        body["model"] = "PRIVATE-SECRET"
    state = {"main": [], "title": [], "unknown": []}
    if failure_stage == "admission":
        state["main"].append({"marker": "TASK011_CORE_IMPORTED"})

    def deliver(*args):
        if failure_stage == "response":
            raise BrokenPipeError("PRIVATE-SECRET")
        return "delivered"

    scope = dict(
        out=tmp_path,
        json=json,
        comparison=False,
        ordinary=False,
        protocol={"recognize": protocol.recognize},
        state=state,
        state_lock=threading.Lock(),
        hashlib=hashlib,
        original_responses=deliver,
        replace=replace,
    )
    exec(
        compile(ast.Module(body=[callback], type_ignores=[]), "<actual provider callback>", "exec"),
        scope,
    )
    rejected = []
    server = SimpleNamespace(path="/v1/responses", reject=lambda *args: rejected.append(args))
    result = scope["response"](server, body, Step(), 1)
    if failure_stage is None:
        assert result == "delivered" and not rejected and not state["unknown"]
        return
    assert rejected == [(422, "unrecognized_or_excess_fixture_request")]
    saved = state["unknown"][0]
    assert saved["stage"] == failure_stage and saved["sequence"] == 1
    facts = codex_progress.controller_details(dict(result="failed", first_provider_failure=saved))
    failure = facts["first_provider_failure"]
    assert failure["stage"] == failure_stage and failure["sequence"] == 1
    assert (
        failure["error_type"]
        == {
            "root_lookup": "FileNotFoundError",
            "recognition": "ValueError",
            "admission": "AssertionError",
            "response": "BrokenPipeError",
        }[failure_stage]
    )
    assert (
        failure["reason"]
        == {
            "root_lookup": "unknown",
            "recognition": "model_stream_body",
            "admission": "main_admission",
            "response": "unknown",
        }[failure_stage]
    )
    assert "PRIVATE" not in json.dumps(facts) and "raw_file" not in json.dumps(facts)
    # The real saved request stays private and unchanged for an offline contract replay.
    assert json.loads((tmp_path / "provider-live/01.json").read_text()) == body


@pytest.mark.parametrize("controller_file", ["present", "missing", "malformed"])
def test_provider_rejection_retains_controller_before_actual_assert_clean(
    tmp_path, controller_file
):
    from tests.support.native_isolation import record_failure
    from tests.support.offline_provider import OfflineProvider

    tree = ast.parse(Path(capsule.__file__).read_text())
    guarded = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Try)
        and any(
            isinstance(s, ast.Expr)
            and isinstance(s.value, ast.Call)
            and isinstance(s.value.func, ast.Attribute)
            and s.value.func.attr == "assert_clean"
            for s in n.finalbody
        )
    )
    first = dict(sequence=1, stage="recognition", error="ValueError('unrecognized input shape')")
    report = {}
    controller = dict(result="failed", error="AssertionError", first_provider_failure=first)
    path = tmp_path / "controller.json"
    if controller_file == "present":
        path.write_text(json.dumps(controller))
    elif controller_file == "malformed":
        path.write_text("{invalid")
    provider = SimpleNamespace(requests=[{}], rejections=[(422, "saved request refused")])
    provider.assert_clean = lambda: OfflineProvider.assert_clean(provider)
    scope = dict(
        out=tmp_path, report=report, provider=provider, state={"unknown": [first]}, json=json
    )
    with pytest.raises(AssertionError, match="unexpected provider requests") as caught:
        exec(
            compile(
                ast.Module(body=guarded.finalbody, type_ignores=[]),
                "<actual post-controller finally>",
                "exec",
            ),
            scope,
        )
    report.update(result="failed", error=repr(caught.value))
    facts = record_failure(tmp_path, "codex", report)
    persisted = json.loads((tmp_path.parent / "native-failure.json").read_text())
    assert persisted == facts
    failure = facts["controller_details"]["first_provider_failure"]
    assert failure == dict(
        sequence=1, stage="recognition", error_type="ValueError", reason="input_shape"
    )
    if controller_file == "present":
        assert report["controller"] == controller
        assert facts["controller_details"]["result_before_cleanup"] == "failed"
    assert provider.rejections and report["result"] == "failed"


def test_actual_view_failed_connect_retains_captured_tui_and_pin_on_outer_interrupt(
    tmp_path, workspace, processes, monkeypatch
):
    import os
    import pty
    import re
    import select
    import socket

    from scripts import run_native
    from tests.support import codex_progress as progress

    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    public = tmp_path / "public.json"
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "clients": {
                    "codex": dict(
                        version="0.179.0",
                        sha256="a" * 64,
                        lock_sha256="b" * 64,
                        platform="darwin",
                        architecture="x86_64",
                        executable="/PRIVATE",
                    )
                }
            }
        )
    )
    monkeypatch.setenv("GIT_HARNESS_NATIVE_PROGRESS_REPORT", str(public))
    monkeypatch.setenv("GIT_HARNESS_NATIVE_MANIFEST", str(manifest))
    out = tmp_path / "codex-ordinary-evidence"
    out.mkdir()
    master, slave = pty.openpty()
    reader, writer = os.pipe()
    program = (
        "import os,sys;os.write(1,b'Error: controlled startup (os error 1) token=SECRET\\n');"
        "os.write(int(sys.argv[1]),b'R');os.close(int(sys.argv[1]));sys.stdin.readline()"
    )
    child = processes.spawn(
        [sys.executable, "-I", "-c", program, str(writer)],
        stdin=slave,
        stdout=slave,
        stderr=slave,
        pass_fds=(writer,),
    )
    os.close(slave)
    os.close(writer)
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    try:
        assert os.read(reader, 1) == b"R"
        tree = ast.parse((capsule.SUPPORT / "controller.py").read_text())
        view = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "View")
        functions = [
            n for n in view.body if isinstance(n, ast.FunctionDef) and n.name in {"pump", "wait"}
        ]
        functions.append(
            next(
                n
                for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef) and n.name == "private_backend"
            )
        )
        current = SimpleNamespace(
            name="ordinary-fresh",
            core=identity,
            helper=None,
            trust_seen=None,
            trust_selected=None,
            trust_confirmed=False,
            state={},
            status=None,
            master=master,
            pid=child.pid,
            transcript=bytearray(),
        )

        class Peer:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def connect(self, path):
                raise FileNotFoundError(2, "controlled absent socket")

        scope = dict(
            current=current,
            time=__import__("time"),
            select=select,
            os=os,
            re=re,
            OUT=out,
            report={"views": [current.state], "commands": []},
            checkpoint=progress.checkpoint,
            provider_state=lambda: {"unknown": []},
            socket=SimpleNamespace(
                socket=lambda *args: Peer(), AF_UNIX=socket.AF_UNIX, SOCK_STREAM=socket.SOCK_STREAM
            ),
            endpoint=tmp_path / "socket",
            sid=None,
            sys=sys,
            ordinary_startup_details=progress.ordinary_startup_details,
            asdict=asdict,
        )
        exec(
            compile(
                ast.Module(body=functions, type_ignores=[]), "<actual View and connect>", "exec"
            ),
            scope,
        )
        current.pump = lambda: scope["pump"](current)

        class Observed(Exception):
            pass

        def predicate():
            assert scope["private_backend"]() is False
            raise Observed

        class Capture:
            def __init__(self, workspace):
                pass

            def capture(self, argv, *, timeout=None):
                with pytest.raises(Observed):
                    scope["wait"](current, predicate)
                raise run_native.NativeInterrupted(signal.SIGTERM)

        monkeypatch.setattr(run_native, "Processes", Capture)
        monkeypatch.setattr(run_native, "confinement_command", lambda *a, **k: ["unexecuted"])
        assert (
            run_native.main(
                [
                    "--client",
                    "codex",
                    "--suite",
                    "acceptance",
                    "--manifest",
                    str(manifest),
                    "--report",
                    str(public),
                ]
            )
            == 143
        )
        value = json.loads(public.read_text())
        assert value["pin"] == run_native.codex_manifest_pin(manifest)
        snapshot = value["inner_progress"]["controller"]["last_view"]["startup_failure"]
        assert snapshot["process"] == asdict(identity)
        assert snapshot["wait_status"] is None and snapshot["exit"] is None
        assert snapshot["output_bytes"] == len(current.transcript) > 0
        assert "os error 1" in snapshot["output"] and "SECRET" not in public.read_text()
        assert value["error_type"] == "NativeInterrupted" and "result_before_cleanup" not in value
        assert child.poll() is None  # snapshot/cancellation is not an owned cleanup claim
    finally:
        os.close(reader)
        os.write(master, b"release\n")
        child.wait()
        os.close(master)


@pytest.mark.parametrize("backend_fails", [False, True])
def test_actual_backend_wait_retires_only_successful_preconnect_snapshot(tmp_path, backend_fails):
    from tests.support import codex_progress as progress
    from tests.support.native_isolation import record_failure

    tree = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    gate = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "ordinary_gate"
    )
    view = next(n for n in gate.body if isinstance(n, ast.FunctionDef) and n.name == "view")
    index = next(
        i
        for i, n in enumerate(view.body)
        if isinstance(n, ast.Try)
        and n.body
        and isinstance(n.body[0], ast.Expr)
        and ast.unparse(n.body[0]).startswith("current.wait(private_backend)")
    )
    block = view.body[index : index + 3]
    assert all(isinstance(n, ast.Expr) for n in block[1:])
    snapshot = progress.ordinary_startup_details(
        "ordinary-fresh",
        {"pid": 123, "created_at": 4.0},
        tmp_path / "socket",
        None,
        None,
        b"Error: pre-connect snapshot",
    )
    current = SimpleNamespace(
        name="ordinary-fresh",
        core=ProcessIdentity(123, 4.0),
        state={"startup_failure": snapshot, "endpoint_state": {"alias_exists": False}},
        status=None,
        master=7,
        transcript=bytearray(b"Error: real failed wait"),
    )

    def wait(predicate):
        if backend_fails:
            raise AssertionError("backend failed")
        current.state["readiness"] = dict(stage="server_check", attempts=2, connect_succeeded=True)

    current.wait = wait
    scope = dict(
        current=current,
        private_backend=object(),
        select=SimpleNamespace(select=lambda *a: ([], [], [])),
        os=SimpleNamespace(waitstatus_to_exitcode=lambda status: None),
        ordinary_startup_details=progress.ordinary_startup_details,
        asdict=asdict,
        endpoint=tmp_path / "socket",
        sid=None,
    )
    code = compile(ast.Module(body=block, type_ignores=[]), "<actual wait and lifetime>", "exec")
    if backend_fails:
        with pytest.raises(AssertionError, match="backend failed"):
            exec(code, scope)
        assert current.state["startup_failure"]["output_bytes"] == len(current.transcript)
        assert "endpoint_state" in current.state
    else:
        exec(code, scope)
        assert "startup_failure" not in current.state and "endpoint_state" not in current.state
        assert current.state["readiness"]["connect_succeeded"] is True
    later = dict(
        result="failed",
        error="AssertionError",
        views=[current.state],
        first_provider_failure=dict(
            sequence=1, stage="recognition", error="ValueError('missing client metadata')"
        ),
    )
    facts = record_failure(tmp_path / "case", "codex", {"result": "failed", "controller": later})
    closed = facts["controller_details"]
    assert closed["first_provider_failure"]["reason"] == "missing_metadata"
    assert ("startup_failure" in closed["last_view"]) is backend_fails
    assert ("endpoint_state" in closed["last_view"]) is backend_fails


@pytest.mark.parametrize(
    "destination, expected",
    [
        ("raw.githubusercontent.com:443", True),
        ("ab.chatgpt.com:443", True),
        ("unrelated.invalid:443", False),
        ("ab.chatgpt.com.attacker.invalid:443", False),
        ("ab.chatgpt.com:80", False),
    ],
)
def test_offline_proxy_denies_every_connect_and_keeps_exact_observed_hosts(destination, expected):
    import http.client
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    tree = ast.parse(Path(capsule.__file__).read_text())
    handler = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef) and node.name == "RejectProxy"
    )
    assertion = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assert)
        and isinstance(node.test, ast.Call)
        and any(
            isinstance(part, ast.Name) and part.id == "proxy_requests" for part in ast.walk(node)
        )
    )
    rows = []
    scope = {"BaseHTTPRequestHandler": BaseHTTPRequestHandler, "proxy_requests": rows}
    exec(compile(ast.Module(body=[handler], type_ignores=[]), capsule.__file__, "exec"), scope)
    server = ThreadingHTTPServer(("127.0.0.1", 0), scope["RejectProxy"])
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    try:
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port)
        try:
            connection.request("CONNECT", destination)
            response = connection.getresponse()
            assert response.status == 503
            response.read()
        finally:
            connection.close()
        assert rows == [{"destination": destination, "action": "rejected_without_tunnel"}]
        code = compile(ast.Module(body=[assertion], type_ignores=[]), capsule.__file__, "exec")
        if expected:
            exec(code, scope)
        else:
            with pytest.raises(AssertionError):
                exec(code, scope)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


@pytest.mark.parametrize(
    "requested,change",
    [
        (None, None),
        ("selected", None),
        (None, "sibling"),
        (None, "profile"),
        ("selected", "target"),
        ("other", "sid"),
        (None, "birth"),
        (None, "duplicate"),
    ],
)
def test_private_view_capture_keeps_backend_distinct_without_resume_only_assumption(
    workspace, processes, monkeypatch, requested, change
):
    import os

    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.codex import registration, storage
    from git_harness.session import NativeSession, RuntimeOwner, Target, process_alive

    parent = psutil.Process()
    helper = ProcessIdentity(parent.pid, parent.create_time())
    backend = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    owner = ProcessIdentity(backend.pid, psutil.Process(backend.pid).create_time())
    target = Target(workspace.work / "selected.json", workspace.work)
    endpoint = workspace.root / "control.sock"
    client = workspace.bin / "codex"
    home = Path(workspace.environment["CODEX_HOME"])
    native = NativeSession(
        "codex",
        "selected",
        workspace.work,
        {"socket": str(endpoint)},
        owner=RuntimeOwner("chosen", owner),
    )
    children = [
        processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    ]
    if change == "duplicate":
        children.append(
            processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
        )
    if change == "sibling":
        helper = ProcessIdentity(children[0].pid, psutil.Process(children[0].pid).create_time())
    if change == "birth":
        helper = ProcessIdentity(helper.pid, helper.created_at + 1)
    original = registration._snapshot

    def snapshot(process):
        if process.pid not in {child.pid for child in children}:
            return original(process)
        identity = ProcessIdentity(process.pid, process.create_time())
        args = (str(client), "--remote", "unix://" + str(endpoint))
        if requested is not None:
            args += ("resume", "selected")
        environment = {
            **workspace.environment,
            registration.REGISTRATION: str(target.path) + (".other" if change == "target" else ""),
        }
        if change == "profile":
            environment["CODEX_HOME"] = str(workspace.root / "other-home")
        return identity, os.getuid(), client, args, workspace.work, environment

    monkeypatch.setattr(registration, "_snapshot", snapshot)
    function = next(
        n
        for n in ast.parse((capsule.SUPPORT / "controller.py").read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name == "captured_private_tui"
    )
    namespace = dict(
        psutil=psutil,
        process_alive=process_alive,
        os=os,
        CLIENT=client,
        storage=storage,
        registration=registration,
        HOME=home,
        GitHarnessError=GitHarnessError,
    )
    exec(
        compile(ast.Module(body=[function], type_ignores=[]), "<actual private capture>", "exec"),
        namespace,
    )
    observed = namespace["captured_private_tui"](target, helper, native, requested)
    if change is None:
        assert observed == ProcessIdentity(
            children[0].pid, psutil.Process(children[0].pid).create_time()
        )
        assert observed != native.owner.process
    else:
        assert observed is None
    assert backend.poll() is None and not target.path.exists()


@pytest.mark.parametrize(
    "shape", ["actual", "existing-empty", "missing-frontend", "integer-frontend"]
)
def test_actual_reopen_producer_matches_capsule_closed_observation(tmp_path, shape):
    controller = Path(__file__).parents[1] / "native/codex/controller.py"
    tree = ast.parse(controller.read_text())
    produced = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Assign)
        and any(
            isinstance(t, ast.Subscript)
            and isinstance(t.slice, ast.Constant)
            and t.slice.value == "zero_turn_same_target_reopen"
            for t in n.targets
        )
    )
    scope = dict(
        report={},
        absent_b=True,
        replace_empty=True,
        b=SimpleNamespace(native=SimpleNamespace(session_id="new")),
        first_b=SimpleNamespace(session_id="old"),
    )
    if shape == "existing-empty":
        scope["absent_b"] = scope["replace_empty"] = False
        scope["b"].native.session_id = scope["first_b"].session_id
    exec(compile(ast.Module(body=[produced], type_ignores=[]), str(controller), "exec"), scope)
    reopen = scope["report"]["zero_turn_same_target_reopen"]
    if shape == "missing-frontend":
        del reopen["new_frontend"]
    elif shape == "integer-frontend":
        reopen["new_frontend"] = 1
    source = Path(capsule.__file__)
    tree = ast.parse(source.read_text())
    projection = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.If)
        and any(
            isinstance(x, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "reopen" for t in x.targets)
            for x in n.body
        )
    )
    out = tmp_path / "evidence"
    out.mkdir()
    scope = dict(
        report={"result": "passed", "controller": scope["report"]},
        ordinary=False,
        out=out,
        json=json,
    )
    program = compile(ast.Module(body=[projection], type_ignores=[]), str(source), "exec")
    path = tmp_path / "native-observation.json"
    if shape in {"actual", "existing-empty"}:
        exec(program, scope)
        assert json.loads(path.read_text()) == reopen
        if shape == "existing-empty":
            assert reopen["source_absent"] is False and reopen["fresh_sid"] is False
            assert reopen["warning_recorded"] is False and reopen["new_frontend"] is True
        assert set(reopen) == {
            "source_absent",
            "fresh_sid",
            "new_frontend",
            "same_registration",
            "no_inference",
            "warning_recorded",
        }
    elif shape == "missing-frontend":
        with pytest.raises(KeyError, match="new_frontend"):
            exec(program, scope)
        assert not path.exists()
    else:
        with pytest.raises(AssertionError):
            exec(program, scope)
        assert not path.exists()
