"""Wait for original fully verified BUSY without adding a fixture expiry."""

import ast
import copy
import json
import sys
from contextlib import contextmanager, nullcontext, suppress
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.base import Activity, ProbeRequest, ProbeResult
from git_harness.harnesses.claude import inbox as channel
from git_harness.harnesses.claude import managed, metadata
from tests.native.claude import controller as module


@pytest.mark.parametrize("capsule", ["capsule.py", "import_capsule.py"])
@pytest.mark.parametrize("fails", [False, True])
def test_actual_capsule_finally_releases_before_provider_cleanup(tmp_path, capsule, fails):
    source = Path(__file__).resolve().parents[1] / "native/claude" / capsule
    tree = ast.parse(source.read_text())
    scope = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.With) and "offline_provider(" in ast.unparse(node.items[0])
    )
    wrapper = copy.deepcopy(
        next(
            node
            for node in ast.walk(scope)
            if isinstance(node, ast.Try)
            and node.finalbody
            and "allow-response" in ast.unparse(node.finalbody)
        )
    )
    wrapper.body = ast.parse("operation()").body
    original = RuntimeError("controlled controller failure before response release")
    observed = []

    def operation():
        assert not (tmp_path / "allow-response").exists()
        if fails:
            raise original

    class Provider:
        rejections = []

        @property
        def requests(self):
            assert (tmp_path / "allow-response").exists()
            observed.append("released before provider facts")
            return []

        def assert_clean(self):
            assert (tmp_path / "allow-response").exists()
            observed.append("released before provider assertions")

    @contextmanager
    def cleanup_context():
        try:
            yield Provider()
        finally:
            assert (tmp_path / "allow-response").exists()
            observed.append("provider cleanup")

    program = ast.parse("with cleanup_context() as provider:\n pass")
    program.body[0].body = [wrapper]
    code = compile(ast.fix_missing_locations(program), str(source), "exec")
    namespace = dict(operation=operation, cleanup_context=cleanup_context, output=tmp_path)
    namespace.update(
        json=json,
        report={},
        classes={},
        sys=sys,
        result=None,
        state=None,
        controller_report=lambda *args: None,
        suppress=suppress,
        nullcontext=nullcontext,
    )
    if fails:
        with pytest.raises(RuntimeError) as caught:
            exec(code, namespace)
        assert caught.value is original
    else:
        exec(code, namespace)
    assert observed == [
        "released before provider facts",
        "released before provider facts",
        "released before provider assertions",
        "provider cleanup",
    ]
    assert json.loads((tmp_path / "provider-requests.json").read_text()) == []


def fixture(tmp_path, monkeypatch, until=20, controller_end=100):
    clock = [0.0]
    monkeypatch.setattr(
        module,
        "time",
        SimpleNamespace(
            monotonic=lambda: clock[0],
            sleep=lambda seconds: clock.__setitem__(0, clock[0] + seconds),
        ),
    )
    case = module.Scenario.__new__(module.Scenario)
    case.output = tmp_path
    case.deadline = controller_end
    native = SimpleNamespace(session_id="controlled", owner=SimpleNamespace(runtime_id="owned"))
    return case, native, clock, until


def test_actual_probe_unknown_then_fully_verified_busy_with_original_owner(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(managed.supervisor, "supported_platform", lambda: True)
    monkeypatch.setattr(channel, "probe", lambda request: None)
    import os

    monkeypatch.setattr(managed, "process_alive", lambda value: True)
    monkeypatch.setattr(managed.read_context, "home", lambda value: tmp_path)
    monkeypatch.setattr(managed.storage, "native_home", lambda environment: tmp_path)
    monkeypatch.setattr(
        managed,
        "_process",
        lambda pid: SimpleNamespace(
            environ=lambda: {},
            create_time=lambda: 100,
            cwd=lambda: str(tmp_path),
            uids=lambda: SimpleNamespace(real=os.geteuid()),
        ),
    )
    monkeypatch.setattr(
        metadata,
        "observe",
        Mock(
            side_effect=[
                metadata.MetadataUnknown("controlled transition, not hosted cause"),
                SimpleNamespace(pid=123, session_id="controlled", status="busy", created_at=100),
            ]
        ),
    )
    native.owner.process = SimpleNamespace(pid=123, created_at=100)
    native.launch_directory = tmp_path
    requests, results = [], []

    def view(*, timeout=15, pending=False):
        request = ProbeRequest(native, timeout)
        requests.append(request)
        result = managed.probe(request)
        results.append(result)
        clock[0] += 1
        return native, result

    case.view = view
    assert case.wait_busy(native) == (native, results[-1])
    assert results[0].available is None and results[0].status is Activity.UNKNOWN
    assert results[1].available is True and results[1].status is Activity.BUSY
    assert all(request.session is native and request.timeout == 15 for request in requests)
    assert len(requests) == 2 and clock[0] == 2.05 and case.deadline == 100 and until == 20


@pytest.mark.parametrize(
    "available,status,safe",
    [
        (None, Activity.UNKNOWN, False),
        (False, Activity.OFFLINE, False),
        (True, Activity.IDLE, True),
        (True, Activity.BUSY, True),
        (None, Activity.BUSY, False),
    ],
)
def test_nonverified_busy_never_passes_before_controlled_observation_ends(
    tmp_path, monkeypatch, available, status, safe
):
    case, native, clock, until = fixture(tmp_path, monkeypatch, until=2)
    calls = []

    def view(*, timeout=15, pending=False):
        calls.append(timeout)
        if len(calls) == 2:
            raise RuntimeError("controlled observation ended")
        clock[0] += 0.5
        return native, ProbeResult(available, status, "controlled", safe_terminal=safe)

    case.view = view
    with pytest.raises(RuntimeError, match="controlled observation"):
        case.wait_busy(native)
    assert len(calls) == 2 and case.deadline == 100


@pytest.mark.parametrize("late,controller_end", [(True, 100), (False, 0)])
def test_ready_busy_ignores_obsolete_fixture_time_markers(
    tmp_path, monkeypatch, late, controller_end
):
    case, native, clock, until = fixture(tmp_path, monkeypatch, controller_end=controller_end)
    calls = []

    def view(*, timeout=15, pending=False):
        calls.append(timeout)
        clock[0] = until + 1
        return native, ProbeResult(True, Activity.BUSY, "late")

    case.view = view
    assert case.wait_busy(native)[0] is native
    assert calls == [15]


@pytest.mark.parametrize("field", ["owner", "session_id"])
def test_busy_wait_cannot_adopt_a_different_session_or_owner(tmp_path, monkeypatch, field):
    case, native, clock, until = fixture(tmp_path, monkeypatch)
    other = SimpleNamespace(**vars(native))
    setattr(other, field, "different")
    case.view = Mock(return_value=(other, ProbeResult(True, Activity.BUSY, "other")))
    with pytest.raises(AssertionError):
        case.wait_busy(native)
    case.view.assert_called_once()


def test_original_view_error_is_not_swallowed_or_retried(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch)
    error = RuntimeError("original observation error")
    case.view = Mock(side_effect=error)
    with pytest.raises(RuntimeError) as caught:
        case.wait_busy(native)
    assert caught.value is error
    case.view.assert_called_once()


@pytest.mark.parametrize(
    "negative,timeout,expected",
    [
        (False, None, 15),
        (True, None, 5),
        (False, 0.25, 0.25),
        (True, 10, 5),
        (False, 100, 15),
    ],
)
def test_actual_view_retains_default_negative_budgets_and_clamps_only_supplied_bound(
    tmp_path, monkeypatch, negative, timeout, expected
):
    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner, Target

    target = Target(tmp_path / "agent.json", tmp_path)
    target.path.write_text("{}")
    target.runtime_directory.mkdir(exist_ok=True)
    (target.runtime_directory / "owners.json").write_text("{}")
    owner = RuntimeOwner("controlled", ProcessIdentity(11, 101.0))
    native = SimpleNamespace(
        owner=owner,
        session_id="controlled",
        endpoints={"socket": "actual-native-inbox"},
    )
    case = module.Scenario.__new__(module.Scenario)
    case.target, case.socket, case.pane = target, "controlled", 10
    case.known = {10: 100.0, 12: 102.0}
    case.output, case.phase, case.state = tmp_path, "controlled", {"views": []}
    case.started = module.time.monotonic()
    case.track = Mock()
    requests = []

    def probe(request):
        requests.append(request)
        return ProbeResult(True, Activity.IDLE, "controlled", safe_terminal=True)

    case.adapter = SimpleNamespace(probe=probe)
    monkeypatch.setattr(
        module,
        "read_registration",
        lambda value: {
            "agent_id": owner.agent_id,
            "harness": "claude",
            "claude": {"session_id": native.session_id, **native.endpoints},
        },
    )
    monkeypatch.setattr(module, "current_session", lambda *args, **kwargs: native)
    monkeypatch.setattr(module, "process_alive", lambda *args: True)
    monkeypatch.setattr(module, "captured_launch", lambda *args: ProcessIdentity(12, 102.0))
    case.home, case.previous = tmp_path, None
    case.owned_pane = Mock(return_value=("%0", "controlled"))
    monkeypatch.setattr(module, "process_descends", lambda *args: True)
    assert case.view(negative=negative, timeout=timeout)[0] is native
    assert len(requests) == 1 and requests[0].session is native and requests[0].timeout == expected
    assert requests[0].registration_path == target.path
    case.owned_pane.assert_called_once_with(native, expected)


def test_busy_proof_uses_product_default_without_fixture_clamping(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch, controller_end=0.6)
    calls = []

    def view(*, timeout=15, pending=False):
        calls.append(timeout)
        clock[0] += 0.1
        return native, ProbeResult(
            True if len(calls) == 2 else None,
            Activity.BUSY if len(calls) == 2 else Activity.UNKNOWN,
            "controlled",
        )

    case.view = view
    assert case.wait_busy(native)[0] is native
    assert calls == [15, 15] and clock[0] == pytest.approx(0.25)
    assert case.deadline == 0.6 and until == 20


def test_obsolete_fixture_expiry_does_not_refuse_ready_busy(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch, until=0)
    case.view = Mock(return_value=(native, ProbeResult(True, Activity.BUSY, "ready")))
    assert case.wait_busy(native)[0] is native
    case.view.assert_called_once()


@pytest.mark.parametrize("capsule", ["capsule.py", "import_capsule.py"])
def test_gateway_request_observer_does_not_reclassify_normal_policy_routes(tmp_path, capsule):
    source = Path(__file__).resolve().parents[1] / "native/claude" / capsule
    tree = ast.parse(source.read_text())
    parse = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "parse"
    )

    class Gateway:
        command = "POST"
        path = "/v1/messages"

    class Normal(Gateway):
        command = "GET"
        path = "/api/hello"

    rows = []
    namespace = dict(
        original_parse=lambda _: True,
        Handler=Gateway,
        all_http=rows,
        output=tmp_path,
        json=json,
        fixture={"path": "/v1/messages"},
    )
    exec(
        compile(
            ast.fix_missing_locations(ast.Module(body=[parse], type_ignores=[])),
            str(source),
            "exec",
        ),
        namespace,
    )
    assert namespace["parse"](Gateway())
    assert namespace["parse"](Normal())
    assert rows == [{"method": "POST", "path": "/v1/messages"}]
    assert not (tmp_path / "unexpected-request").exists()
    gateway = Gateway()
    gateway.path = "/unknown-model-route"
    assert namespace["parse"](gateway)
    assert (tmp_path / "unexpected-request").exists()


def test_imported_required_report_error_still_releases_provider_latch(tmp_path):
    from tests.native.claude import import_capsule

    tree = ast.parse(Path(import_capsule.__file__).read_text())
    scope = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.With) and "offline_provider(" in ast.unparse(node.items[0])
    )
    wrapper = copy.deepcopy(
        next(
            node
            for node in ast.walk(scope)
            if isinstance(node, ast.Try)
            and node.finalbody
            and "allow-response" in ast.unparse(node.finalbody)
        )
    )
    wrapper.body = [ast.Pass()]
    failure = ValueError("PRIVATE_REQUIRED_REPORT")

    def read(*args):
        raise failure

    @contextmanager
    def cleanup_context():
        try:
            yield SimpleNamespace(requests=[], rejections=[], assert_clean=lambda: None)
        finally:
            assert (tmp_path / "allow-response").exists()

    program = ast.parse("with cleanup_context() as provider:\n pass")
    program.body[0].body = [wrapper]
    namespace = dict(
        sys=sys,
        json=json,
        output=tmp_path,
        report={},
        classes=[],
        state=None,
        result=SimpleNamespace(returncode=0),
        controller_report=read,
        suppress=suppress,
        nullcontext=nullcontext,
        cleanup_context=cleanup_context,
    )
    with pytest.raises(ValueError) as caught:
        exec(
            compile(ast.fix_missing_locations(program), import_capsule.__file__, "exec"), namespace
        )
    assert caught.value is failure


@pytest.mark.parametrize(
    "pending,code", [(True, "owner_changed"), (False, "owner_changed"), (True, "other")]
)
def test_view_only_defers_owner_changed_from_readonly_current_get(
    tmp_path, monkeypatch, pending, code
):
    from git_harness.errors import GitHarnessError

    case = module.Scenario.__new__(module.Scenario)
    case.target = object()
    error = GitHarnessError(code, "controlled getter conflict")
    read = Mock(return_value={})
    get = Mock(side_effect=error)
    monkeypatch.setattr(module, "read_registration", read)
    monkeypatch.setattr(module, "current_session", get)
    if pending and code == "owner_changed":
        assert case.view(pending=True) is None
    else:
        with pytest.raises(GitHarnessError) as caught:
            case.view(pending=pending)
        assert caught.value is error
    read.assert_called_once_with(case.target)
    get.assert_called_once()


def test_busy_receive_wait_requires_fresh_positive_after_pending_get(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch, controller_end=0.6)
    case.view = Mock(side_effect=[None, (native, ProbeResult(True, Activity.BUSY, "controlled"))])
    assert case.wait_busy(native)[0] is native
    assert case.view.call_args_list == [(((), {"pending": True})), (((), {"pending": True}))]
