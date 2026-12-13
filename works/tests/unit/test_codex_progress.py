"""Ordinary controls for optional pre-cleanup Codex fixture diagnostics."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from tests.support import codex_progress as progress


@pytest.mark.parametrize("code", [None, 0, 5, -9])
def test_last_view_exit_is_distinct_from_missing_and_has_no_identity(code):
    state = {
        "result": "failed",
        "views": [
            {
                "exit": code,
                "expected_close_exit": 0,
                "pid": 123,
                "target": "PRIVATE",
                "close_warnings": {
                    "owner_stop_warning": True,
                    "final_sync_warning": False,
                    "shutdown_uncertain_warning": False,
                    "private": "PRIVATE",
                },
            }
        ],
    }
    value = progress.controller_details(state)
    assert value["last_view"] == {
        "exit": code,
        "exit_known": code is not None,
        "expected_exit": 0,
        "warnings": {
            "owner_stop_warning": True,
            "final_sync_warning": False,
            "shutdown_uncertain_warning": False,
        },
    }
    assert progress.closed_controller_details(value) == value
    assert "PRIVATE" not in json.dumps(value) and "pid" not in json.dumps(value)


def test_absent_exit_is_not_fabricated_as_observed_none_or_success():
    value = progress.controller_details({"views": [{"expected_close_exit": 0}]})
    assert value["last_view"] == {"expected_exit": 0}
    assert "exit" not in value["last_view"] and "exit_known" not in value["last_view"]


def test_invalid_exit_expected_and_warning_values_stay_unknown():
    assert (
        progress.closed_controller_details(
            {
                "last_view": {
                    "exit": True,
                    "exit_known": True,
                    "expected_exit": False,
                    "warnings": {"owner_stop_warning": "PRIVATE", "private": True},
                },
            }
        )
        == {}
    )
    assert progress.closed_controller_details({"last_view": {"exit": 256}}) == {}


@pytest.mark.parametrize("actual,expected", [(5, 0), (0, 0), (5, 5)])
def test_actual_finish_records_exit_expectation_and_existing_warning_flags_before_assert(
    tmp_path, actual, expected
):
    import ast
    import copy
    import re
    from types import SimpleNamespace

    source = Path(__file__).resolve().parents[1] / "native/codex/controller.py"
    cls = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.ClassDef) and n.name == "View"
    )
    fn = copy.deepcopy(
        next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "finish")
    )
    index = next(
        i
        for i, n in enumerate(fn.body)
        if isinstance(n, ast.Assert) and ast.unparse(n.test) == "self.state['exit'] == expected"
    )
    fn.body = fn.body[: index + 1]
    clock = [0.0]
    view = SimpleNamespace(
        master=123,
        state={},
        status=None,
        transcript=bytearray(
            b"Codex original-owner worker stop failed\n"
            b"Codex final history sync failed\nCodex shutdown is uncertain\n"
        ),
    )

    def pump():
        clock[0] += 0.1
        if actual is not None and b"\r" in writes:
            view.status = actual << 8

    view.pump = pump
    writes = []

    def write(fd, raw):
        writes.append(raw)
        if raw == b"/quit":
            view.transcript.extend(raw)

    scope = {
        "re": re,
        "checkpoint": lambda *args: None,
        "OUT": tmp_path,
        "os": SimpleNamespace(
            write=write,
            waitstatus_to_exitcode=os.waitstatus_to_exitcode,
        ),
        "time": SimpleNamespace(
            monotonic=lambda: clock[0], sleep=lambda delay: clock.__setitem__(0, clock[0] + delay)
        ),
        "remaining": lambda cap: min(cap, 1),
        "TIMING": {"close": 35},
    }
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), "exec"), scope)
    if actual == expected:
        scope["finish"](view, expected)
    else:
        with pytest.raises(AssertionError):
            scope["finish"](view, expected)
    value = progress.controller_details({"views": [view.state]})["last_view"]
    assert value["exit"] == actual and value["expected_exit"] == expected
    assert value["exit_known"] is (actual is not None)
    assert set(value["warnings"]) == {
        "owner_stop_warning",
        "final_sync_warning",
        "shutdown_uncertain_warning",
    }
    assert all(value["warnings"].values())
    assert writes == [b"/quit", b"\r"]


@pytest.mark.parametrize(
    "marker,events,seen,codes,native",
    [
        (b"hook failed", {"SessionStart": 0, "SessionEnd": 5}, (True, True), (0, 5), (None, None)),
        (
            b"hook exited with code",
            {"SessionStart": 5, "SessionEnd": 0},
            (True, True),
            (5, 0),
            (None, None),
        ),
        (b"codex hook registration refused", {}, (False, False), (None, None), (None, None)),
        (b"hook failed", "missing", (None, None), (None, None), (None, None)),
        (b"hook failed", "invalid-json", (None, None), (None, None), (None, None)),
        (b"hook failed", "PRIVATE_UNKNOWN_EVENTS", (None, None), (None, None), (None, None)),
        (
            b"hook failed",
            {"SessionStart": True, "SessionEnd": 999},
            (True, True),
            (None, None),
            (None, None),
        ),
        (b"", {"SessionStart": 0, "SessionEnd": 0}, (True, True), (0, 0), (None, None)),
        (b"hook failed\nhook exited with code 1", {}, (False, False), (None, None), (1, 1)),
        (
            b"hook failed\nhook exited with code 5\nhook exited with code 1",
            {},
            (False, False),
            (None, None),
            (None, 1),
        ),
        (
            b"hook failed\nhook process terminated without an exit code",
            {},
            (False, False),
            (None, None),
            (None, 2),
        ),
        (
            b"hook failed\nhook returned invalid session start json output",
            {},
            (False, False),
            (None, None),
            (None, 3),
        ),
        (b"hook failed\nhook exited with code 999", {}, (False, False), (None, None), (None, None)),
        (
            b"hook failed\nhook exited with code 1\nhook exited without a status code",
            {},
            (False, False),
            (None, None),
            (1, None),
        ),
    ],
)
def test_finish_hook_failure_facts_retain_closed_codes_and_markers_without_private_text(
    tmp_path, marker, events, seen, codes, native
):
    import ast
    import copy
    import re
    from types import SimpleNamespace

    from tests.support.native_isolation import record_failure

    source = Path(__file__).resolve().parents[1] / "native/codex/controller.py"
    cls = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.ClassDef) and n.name == "View"
    )
    fn = copy.deepcopy(
        next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "finish")
    )
    index = next(
        i
        for i, node in enumerate(fn.body)
        if isinstance(node, ast.Assert)
        and isinstance(node.msg, ast.Constant)
        and node.msg.value == "configured managed hook failed"
    )
    fn.body = fn.body[: index + 1]
    hooks = tmp_path / "executed-hooks.json"
    if events == "invalid-json":
        hooks.write_text("PRIVATE_INVALID_JSON")
    elif events != "missing":
        hooks.write_text(
            json.dumps({"completed_hook_events": events, "command": "PRIVATE_COMMAND_PAYLOAD"})
        )
    view = SimpleNamespace(
        master=123,
        state={},
        status=None,
        transcript=bytearray(b"PRIVATE_TRANSCRIPT \x1b[31m" + marker.upper() + b"\x1b[0m\n"),
    )
    writes = []

    def write(fd, raw):
        writes.append(raw)
        if raw == b"/quit":
            view.transcript.extend(raw)

    def pump():
        if b"\r" in writes:
            view.status = 0

    view.pump = pump
    report = {}
    scope = {
        "re": re,
        "json": json,
        "report": report,
        "checkpoint": lambda *args: None,
        "OUT": tmp_path,
        "os": SimpleNamespace(write=write, waitstatus_to_exitcode=os.waitstatus_to_exitcode),
    }
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), "exec"), scope)
    if marker:
        with pytest.raises(AssertionError, match="configured managed hook failed"):
            scope["finish"](view)
    else:
        scope["finish"](view)
    expected = {
        "hook_failed_marker": b"hook failed" in marker,
        "hook_exit_marker": b"hook exited with code" in marker,
        "hook_refused_marker": b"codex hook registration refused" in marker,
        "hook_native_exit_code": native[0],
        "hook_native_reason": native[1],
        "hook_start_seen": seen[0],
        "hook_start_code": codes[0],
        "hook_end_seen": seen[1],
        "hook_end_code": codes[1],
    }
    assert report["failure_observation"] == expected
    report.update(result="failed", error="AssertionError('PRIVATE_EXCEPTION')")
    facts = record_failure(tmp_path / "native", "codex", {"controller": report})
    assert facts["observation"] == expected
    assert json.loads((tmp_path / "native-failure.json").read_text()) == facts
    assert "PRIVATE" not in json.dumps(facts)
    assert writes == [b"/quit", b"\r"]


@pytest.fixture
def generated_codex_observer():
    import ast

    source = Path(__file__).resolve().parents[1] / "native/codex/capsule.py"
    assignment = next(
        node
        for node in ast.walk(ast.parse(source.read_text()))
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "observer" for target in node.targets)
    )
    code = compile(ast.Expression(assignment.value), str(source), "eval")
    return lambda event: eval(code, {"event": event})


@pytest.mark.parametrize(
    "fault,main_code",
    [
        ("open", 0),
        ("lock", 0),
        ("load", 0),
        ("seek", 0),
        ("dump", 0),
        ("truncate", 0),
        ("close", 0),
        ("open", 5),
        ("none", 5),
        ("main", 0),
    ],
)
def test_generated_observer_failure_preserves_main_outcome_and_missing_facts_fail(
    tmp_path, monkeypatch, generated_codex_observer, fault, main_code
):
    import ast
    import fcntl

    monkeypatch.setenv("GIT_HARNESS_NATIVE_EVIDENCE", str(tmp_path))
    path = tmp_path / "executed-hooks.json"
    path.write_text("PRIVATE_INVALID_JSON" if fault == "load" else '{"completed_hook_events":{}}')
    opened, calls = [], []
    original_error = ValueError("PRIVATE_MAIN_ERROR")

    class Stream:
        def __init__(self):
            self.file = path.open("r+", encoding="utf-8")

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.file.close()
            if fault == "close":
                raise OSError("PRIVATE_CLOSE")

        def __getattr__(self, name):
            return getattr(self.file, name)

        def seek(self, *args):
            if fault == "seek":
                raise OSError("PRIVATE_SEEK")
            return self.file.seek(*args)

        def write(self, text):
            if fault == "dump":
                raise OSError("PRIVATE_DUMP")
            return self.file.write(text)

        def truncate(self):
            if fault == "truncate":
                raise OSError("PRIVATE_TRUNCATE")
            return self.file.truncate()

    class Evidence:
        def __truediv__(self, name):
            assert name == "executed-hooks.json"
            return self

        def open(self, *args, **kwargs):
            opened.append(True)
            if fault == "open":
                raise OSError("PRIVATE_OPEN")
            return Stream()

    if fault == "lock":

        def broken(*args):
            raise OSError("PRIVATE_LOCK")

        monkeypatch.setattr(fcntl, "flock", broken)

    def main():
        calls.append(True)
        if fault == "main":
            raise original_error
        return main_code

    scope = {"main": main, "Path": lambda value: Evidence(), "json": json}
    if fault == "main":
        with pytest.raises(ValueError) as error:
            exec(generated_codex_observer("SessionStart"), scope)
        assert error.value is original_error and not opened
    else:
        with pytest.raises(SystemExit) as error:
            exec(generated_codex_observer("SessionStart"), scope)
        assert error.value.code == main_code and opened == [True]
    assert calls == [True]
    if fault in {"open", "lock", "seek", "dump", "main"}:
        controller = Path(__file__).resolve().parents[1] / "native/codex/controller.py"
        predicate = next(
            node
            for node in ast.walk(ast.parse(controller.read_text()))
            if isinstance(node, ast.Assert)
            and ast.unparse(node.test)
            == "hooks.get('completed_hook_events', {}).get('SessionStart') == 0"
        )
        with pytest.raises(AssertionError):
            exec(
                compile(ast.Module(body=[predicate], type_ignores=[]), str(controller), "exec"),
                {"hooks": json.loads(path.read_text())},
            )
    elif fault == "load":
        with pytest.raises(ValueError):
            json.loads(path.read_text())


def test_generated_observer_retains_actual_both_zero_and_sticky_failure(
    tmp_path, monkeypatch, generated_codex_observer
):
    import ast

    monkeypatch.setenv("GIT_HARNESS_NATIVE_EVIDENCE", str(tmp_path))
    path = tmp_path / "executed-hooks.json"
    path.write_text('{"completed_hook_events":{}}')
    for event in ("SessionStart", "SessionEnd"):
        with pytest.raises(SystemExit) as error:
            exec(generated_codex_observer(event), {"main": lambda: 0, "Path": Path, "json": json})
        assert error.value.code == 0
    source = Path(__file__).resolve().parents[1] / "native/codex/capsule.py"
    predicate = next(
        node
        for node in ast.walk(ast.parse(source.read_text()))
        if isinstance(node, ast.Assert)
        and ast.unparse(node.test)
        == "observed.get('completed_hook_events') == {'SessionStart': 0, 'SessionEnd': 0}"
    )
    code = compile(ast.Module(body=[predicate], type_ignores=[]), str(source), "exec")
    observed = json.loads(path.read_text())
    exec(code, {"observed": observed})
    observed["completed_hook_events"]["SessionStart"] = 5
    path.write_text(json.dumps(observed))
    with pytest.raises(SystemExit) as error:
        exec(
            generated_codex_observer("SessionStart"),
            {"main": lambda: 0, "Path": Path, "json": json},
        )
    assert error.value.code == 0
    with pytest.raises(AssertionError):
        exec(code, {"observed": json.loads(path.read_text())})


@pytest.mark.parametrize("premature", [0, 5])
def test_old_quit_text_or_premature_exit_cannot_trigger_enter_without_fresh_echo(
    tmp_path, premature
):
    import ast
    import copy
    import re
    from types import SimpleNamespace

    source = Path(__file__).resolve().parents[1] / "native/codex/controller.py"
    cls = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.ClassDef) and n.name == "View"
    )
    fn = copy.deepcopy(
        next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "finish")
    )
    index = next(
        i
        for i, n in enumerate(fn.body)
        if isinstance(n, ast.Assert) and ast.unparse(n.test) == "self.state['exit'] == expected"
    )
    fn.body = fn.body[: index + 1]
    clock, writes = [0.0], []
    view = SimpleNamespace(master=123, state={}, status=None, transcript=bytearray(b"old /quit\n"))

    def pump():
        clock[0] += 0.1
        if premature is not None:
            view.status = premature << 8

    view.pump = pump
    scope = {
        "re": re,
        "checkpoint": lambda *args: None,
        "OUT": tmp_path,
        "os": SimpleNamespace(
            write=lambda fd, raw: writes.append(raw),
            waitstatus_to_exitcode=os.waitstatus_to_exitcode,
        ),
        "time": SimpleNamespace(monotonic=lambda: clock[0]),
        "remaining": lambda cap: min(cap, 0.4),
        "TIMING": {"close": 35},
    }
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), "exec"), scope)
    with pytest.raises(AssertionError):
        scope["finish"](view)
    assert writes == [b"/quit"] and view.state["quit_echo_observed"] is False
    assert view.state["quit_enter_sent"] is False
    assert view.state["exit"] == premature and clock[0] <= 0.4


def test_precleanup_projection_retains_failure_site_and_counts_without_private_state():
    private = "PRIVATE_SESSION_PID_TOKEN_TRANSCRIPT_MESSAGE"
    state = {
        "result": "failed",
        "error": f"AssertionError({private!r})",
        "traceback": f'File "/private/{private}/controller.py", line 789, in exercise\n{private}',
        "views": [private] * 4,
        "commands": [private] * 3,
        "known_native": [{"pid": private}] * 2,
        "forced_cleanup": [],
        "private": private,
    }
    before = json.dumps(state)
    details = progress.controller_details(state)
    assert details == {
        "result_before_cleanup": "failed",
        "error_type": "AssertionError",
        "frames": [{"file": "controller.py", "line": 789, "function": "exercise"}],
        "counts": {"views": 4, "commands": 3, "known_native": 2, "forced_cleanup": 0},
    }
    assert private not in json.dumps(details) and json.dumps(state) == before


@pytest.mark.parametrize(
    "value",
    [None, [], {"result_before_cleanup": []}, {"frames": [None]}, {"counts": []}],
)
def test_malformed_prior_cannot_become_a_result_or_raw_export(value):
    assert progress.closed_controller_details(value) == {}


def test_closed_prior_filters_unknown_fields_paths_booleans_and_oversize_counts():
    assert progress.closed_controller_details(
        {
            "result_before_cleanup": "passed",
            "private": "PRIVATE_RAW",
            "error_type": "PRIVATE message",
            "frames": [
                {"file": "/private/controller.py", "line": 2, "function": "run"},
                {"file": "controller.py", "line": True, "function": "run"},
                {"file": "controller.py", "line": 1, "function": "PRIVATE\n"},
            ],
            "counts": {"known_native": True, "views": 1000001, "private": 1},
        }
    ) == {"result_before_cleanup": "passed"}


@pytest.mark.parametrize("stage", ["before_cleanup_export", "cleanup", "after_cleanup_export"])
def test_existing_controller_markers_retain_bounded_incomplete_prior(monkeypatch, tmp_path, stage):
    from types import SimpleNamespace

    monkeypatch.setattr(progress, "sys", SimpleNamespace(platform="darwin"))
    out = output(tmp_path)
    progress.checkpoint(
        out,
        "controller",
        stage,
        report={"result": "failed", "error": "ValueError('PRIVATE')", "views": []},
    )
    value = json.loads((out / "controller.json").read_text())
    assert value == {
        "incomplete": True,
        "stage": stage,
        "prior": {
            "result_before_cleanup": "failed",
            "error_type": "ValueError",
            "counts": {"views": 0},
        },
    }
    assert len((out / "controller.json").read_bytes()) <= progress.LIMIT
    assert progress.recover(tmp_path) == [{"controller": value}]
    assert "PRIVATE" not in json.dumps(value) and "result" not in value


def test_projection_failure_stays_optional_and_does_not_skip_callers_cleanup(monkeypatch, tmp_path):
    from types import SimpleNamespace

    monkeypatch.setattr(progress, "sys", SimpleNamespace(platform="darwin"))

    def broken(_report):
        raise RuntimeError("optional projection failed")

    monkeypatch.setattr(progress, "controller_details", broken)
    state = {"result": "failed", "error": "AssertionError('original')"}
    original = AssertionError("original")
    cleaned = []
    with pytest.raises(AssertionError) as caught:
        try:
            raise original
        finally:
            progress.checkpoint(tmp_path, "controller", "cleanup", report=state)
            cleaned.append("original cleanup")
    assert caught.value is original and cleaned == ["original cleanup"]
    assert state == {"result": "failed", "error": "AssertionError('original')"}
    assert not (tmp_path / "controller.json").exists()


@pytest.mark.parametrize("prior_result", ["passed", "failed"])
def test_actual_finally_preserves_prior_while_ordinary_cleanup_blocks_then_fails(
    tmp_path, prior_result
):
    import ast
    import select

    out = output(tmp_path)
    root = Path(__file__).resolve().parents[2]
    code = r"""
import ast,copy,json,sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,sys.argv[1])
from tests.support import codex_progress as progress
progress.sys=SimpleNamespace(platform='darwin')
source=Path(sys.argv[1])/'tests/native/codex/controller.py'
tree=ast.parse(source.read_text())
node=copy.deepcopy(next(
 n for n in tree.body if isinstance(n,ast.Try) and any(
  isinstance(x,ast.Call) and isinstance(x.func,ast.Name)
  and x.func.id=='checkpoint' and len(x.args)>2
  and isinstance(x.args[2],ast.Constant) and x.args[2].value=='cleanup'
  for statement in n.finalbody for x in ast.walk(statement)
 )
))
node.body=ast.parse('operation()').body
report={'views':[],'commands':[],'known_native':[{'pid':123,'created_at':1.0}],'forced_cleanup':[]}
def operation():
 if sys.argv[3]=='failed':raise AssertionError('PRIVATE_ORIGINAL_FAILURE')
 report['result']='passed'
def process_alive(_identity):
 print('ORDINARY_CLEANUP_BLOCKED',flush=True)
 sys.stdin.buffer.read(1)
 raise RuntimeError('controlled cleanup failure')
scope={
 'operation':operation,'report':report,
 'OUT':Path(sys.argv[2]),'WORK':Path(sys.argv[2]),'HOME':Path(sys.argv[2]),
 'checkpoint':progress.checkpoint,
 'export_roots':lambda *args:{'complete_regular_files':True},
 'active':None,'ProcessIdentity':SimpleNamespace,'process_alive':process_alive,
}
exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(source),'exec'),scope)
"""
    child = subprocess.Popen(
        [sys.executable, "-I", "-c", code, str(root), str(out), prior_result],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        assert select.select([child.stdout], [], [])[0]
        assert child.stdout.readline() == b"ORDINARY_CLEANUP_BLOCKED\n"
        assert child.poll() is None
        value = json.loads((out / "controller.json").read_text())
        assert value["incomplete"] is True and value["stage"] == "cleanup"
        assert value["prior"]["result_before_cleanup"] == prior_result
        assert value["prior"]["counts"]["known_native"] == 1
        if prior_result == "failed":
            assert value["prior"]["error_type"] == "AssertionError"
            assert value["prior"]["frames"][-1]["file"] == "controller.py"
        assert "PRIVATE" not in json.dumps(value) and "pid" not in json.dumps(value)
        # Execute the existing capsule's first success gate unchanged.
        capsule = ast.parse((root / "tests/native/codex/capsule.py").read_text())
        gate = next(
            n
            for n in ast.walk(capsule)
            if isinstance(n, ast.Assert)
            and ast.unparse(n.test)
            == "result.returncode == 0 and report['controller']['result'] == 'passed'"
        )
        with pytest.raises(KeyError):
            exec(
                compile(ast.Module(body=[gate], type_ignores=[]), "original-capsule-gate", "exec"),
                {
                    "result": type("Result", (), {"returncode": 0})(),
                    "report": {"controller": value},
                },
            )
        child.communicate(input=b"x")
        assert child.returncode != 0
        assert json.loads((out / "controller.json").read_text()) == value
        assert progress.recover(tmp_path) == [{"controller": value}]
    finally:
        if child.poll() is None:
            child.kill()
        child.communicate()


def output(root):
    path = root / "native-tests-ordinary/test_owned_core_composition0/codex-evidence"
    path.mkdir(parents=True)
    return path


def write(path, value):
    path.write_text(json.dumps(value))


def test_checkpoints_precede_operation_and_final_report_replaces_them(monkeypatch, tmp_path):
    monkeypatch.setattr(progress.sys, "platform", "darwin")
    out = output(tmp_path)
    observed = []
    progress.checkpoint(out, "controller", "view_new_a")
    observed.append(progress.recover(tmp_path))
    # The ordinary operation has not yet run. A checkpoint is not completion.
    (out / "ordinary-operation").touch()
    progress.checkpoint(out, "controller", "normal_close")
    observed.append(progress.recover(tmp_path))
    assert [case[0]["controller"]["stage"] for case in observed] == ["view_new_a", "normal_close"]
    final = {"result": "passed", "private": "NATIVE_PRIVATE_VALUE"}
    write(out / "controller.json", final)
    assert progress.recover(tmp_path) == []
    assert json.loads((out / "controller.json").read_text()) == final


@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_other_platforms_do_not_write(monkeypatch, tmp_path, platform):
    monkeypatch.setattr(progress.sys, "platform", platform)
    before = set(tmp_path.iterdir())
    progress.checkpoint(tmp_path, "controller", "setup")
    assert set(tmp_path.iterdir()) == before


def test_optional_write_failure_and_invalid_stage_leave_result_alone(monkeypatch, tmp_path):
    monkeypatch.setattr(progress.sys, "platform", "darwin")
    for scope, stage in [("controller", "PRIVATE"), ("unknown", "setup"), ("capsule", "setup")]:
        progress.checkpoint(tmp_path / "missing", scope, stage)
    assert not (tmp_path / "missing").exists()


def test_only_closed_values_and_counts_exported_with_alias_once(tmp_path):
    out = output(tmp_path)
    private = "NATIVE_PRIVATE_ROOT_SESSION_PID_TOKEN"
    write(out / "controller.json", {"incomplete": True, "stage": "wait", "private": private})
    write(out / "report.json", {"incomplete": True, "stage": "controller_wait", "private": private})
    write(
        out / "provider-state.json", {"main": [private] * 6, "title": [private] * 6, "unknown": []}
    )
    (out.parent.parent / "test_owned_core_compositioncurrent").symlink_to(
        out.parent, target_is_directory=True
    )
    assert progress.recover(tmp_path) == [
        {
            "capsule": {"incomplete": True, "stage": "controller_wait"},
            "controller": {"incomplete": True, "stage": "wait"},
            "recognized_requests": {"main": 6, "title": 6, "unknown": 0},
        }
    ]
    assert private not in json.dumps(progress.recover(tmp_path))


@pytest.mark.parametrize(
    "value",
    [
        None,
        [],
        {"stage": "wait"},
        {"incomplete": 1, "stage": "wait"},
        {"incomplete": True, "stage": "PRIVATE"},
        {"incomplete": True, "stage": []},
        {"incomplete": True, "stage": "controller_wait"},
        {"result": "passed"},
    ],
)
def test_missing_or_invalid_controller_code_is_unknown(tmp_path, value):
    out = output(tmp_path)
    write(out / "controller.json", value)
    assert progress.recover(tmp_path) == []


@pytest.mark.parametrize(
    "value",
    [
        None,
        [],
        {},
        {"main": [], "title": [], "unknown": ""},
        {"main": [0] * 7, "title": [], "unknown": []},
        {"main": [], "title": [0] * 7, "unknown": []},
        {"main": [0] * 6, "title": [0] * 6, "unknown": [0]},
    ],
)
def test_invalid_or_over_limit_counts_are_unknown(tmp_path, value):
    out = output(tmp_path)
    write(out / "provider-state.json", value)
    assert progress.recover(tmp_path) == []


@pytest.mark.parametrize(
    "kind", ["missing", "malformed", "oversize", "fifo", "directory", "outside"]
)
def test_optional_reader_never_blocks_or_exports_unknown_file(tmp_path, kind):
    out = output(tmp_path)
    path = out / "controller.json"
    if kind == "malformed":
        path.write_text("{PRIVATE")
    elif kind == "oversize":
        path.write_text(" " * (progress.LIMIT + 1))
    elif kind == "fifo":
        os.mkfifo(path)
    elif kind == "directory":
        path.mkdir()
    elif kind == "outside":
        path.symlink_to("/etc/passwd")
    assert progress.recover(tmp_path) == []


def test_case_bound_and_escaped_directory_are_unknown(tmp_path):
    out = output(tmp_path)
    write(out / "controller.json", {"incomplete": True, "stage": "wait"})
    parent = out.parent.parent
    for i in range(11):
        (parent / f"test_owned_core_composition{i + 1}" / "codex-evidence").mkdir(parents=True)
    assert progress.recover(tmp_path) == []
    assert progress.recover(tmp_path / "absent") == []


def test_reader_close_error_is_optional(monkeypatch, tmp_path):
    out = output(tmp_path)
    write(out / "controller.json", {"incomplete": True, "stage": "wait"})
    original = progress.os.close

    def close(descriptor):
        original(descriptor)
        raise OSError("PRIVATE_CLOSE_ERROR")

    monkeypatch.setattr(progress.os, "close", close)
    assert progress.recover(tmp_path) == []


@pytest.mark.parametrize("reader_error", [False, True])
def test_actual_runner_recovers_before_temp_cleanup_without_changing_original_error(
    monkeypatch, tmp_path, capsys, reader_error
):
    from scripts import run_native

    root = Path(__file__).resolve().parents[2]
    monkeypatch.chdir(root)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "confinement_command", lambda *a, **k: ["unexecuted"])
    original = subprocess.TimeoutExpired(["ordinary"], 1134, output=b"PRIVATE_OUTPUT")
    original.__cause__ = ValueError("PRIVATE_CAUSE")
    paths, errors = [], []

    class Processes:
        def __init__(self, workspace):
            self.workspace = workspace

        def capture(self, argv, *, timeout=None):
            assert timeout is None
            out = output(Path(self.workspace.environment["TMPDIR"]))
            paths.append(out)
            progress.checkpoint(out, "controller", "normal_close")
            write(out / "provider-state.json", {"main": [], "title": [], "unknown": []})
            raise original

    monkeypatch.setattr(run_native, "Processes", Processes)
    original_recover = progress.recover

    def recover(path):
        # Called inside the live directory and the original except handler.
        import sys

        errors.append(sys.exception())
        assert paths[0].is_dir()
        if reader_error:
            raise OSError("PRIVATE_READER_ERROR")
        return original_recover(path)

    monkeypatch.setattr(progress, "recover", recover)
    report = tmp_path / "error.json"
    assert (
        run_native.main(
            [
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(report),
            ]
        )
        == 4
    )
    assert errors == [original] and errors[0] is original
    assert original.__cause__.args == ("PRIVATE_CAUSE",)
    assert not paths[0].exists()
    facts = json.loads(report.read_text())
    assert facts["error_type"] == "TimeoutExpired" and facts["timeout_seconds"] == 1134
    assert not {"tests", "failures", "errors", "skipped"} & facts.keys()
    assert ("progress" in facts) is (not reader_error)
    if not reader_error:
        assert facts["progress"] == {
            "incomplete": True,
            "cases": [
                {
                    "controller": {"incomplete": True, "stage": "normal_close"},
                    "recognized_requests": {"main": 0, "title": 0, "unknown": 0},
                }
            ],
        }
    assert "PRIVATE" not in report.read_text() + capsys.readouterr().out


@pytest.mark.parametrize("fails", [False, True])
def test_actual_capsule_checkpoint_runs_before_provider_exit_on_success_and_error(
    monkeypatch, tmp_path, fails
):
    import ast
    import copy

    monkeypatch.setattr(progress.sys, "platform", "darwin")
    source = Path(__file__).resolve().parents[1] / "native/codex/capsule.py"
    tree = ast.parse(source.read_text())
    provider = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.With)
        and isinstance(node.items[0].context_expr, ast.Call)
        and isinstance(node.items[0].context_expr.func, ast.Name)
        and node.items[0].context_expr.func.id == "offline_provider"
    )
    wrapper = copy.deepcopy(provider.body[0])
    assert isinstance(wrapper, ast.Try) and not wrapper.handlers and not wrapper.orelse
    # Run the exact new finally around an ordinary controlled operation/error.
    wrapper.body = ast.parse("operation()").body
    original = RuntimeError("ordinary operation failed")
    seen = []

    def operation():
        progress.checkpoint(tmp_path, "capsule", "oracles")
        if fails:
            raise original

    class Provider:
        def __enter__(self):
            return self

        def __exit__(self, kind, error, traceback):
            seen.append(error)
            assert json.loads((tmp_path / "report.json").read_text()) == {
                "incomplete": True,
                "stage": "provider_teardown",
            }

    wrapped = ast.With(
        items=[
            ast.withitem(
                context_expr=ast.Call(
                    func=ast.Name(id="Provider", ctx=ast.Load()), args=[], keywords=[]
                )
            )
        ],
        body=[wrapper],
    )
    code = compile(
        ast.fix_missing_locations(ast.Module(body=[wrapped], type_ignores=[])), "<ordinary>", "exec"
    )
    environment = {
        "Provider": Provider,
        "operation": operation,
        "checkpoint": progress.checkpoint,
        "out": tmp_path,
    }
    if fails:
        with pytest.raises(RuntimeError) as caught:
            exec(code, environment)
        assert caught.value is original and seen == [original]
    else:
        exec(code, environment)
        assert seen == [None]


def test_successful_runner_does_not_recover_or_change_original_output(
    monkeypatch, tmp_path, capsys
):
    from scripts import run_native

    monkeypatch.chdir(Path(__file__).resolve().parents[2])
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "confinement_command", lambda *a, **k: ["unexecuted"])

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, arguments, *, timeout=None):
            assert timeout is None
            return subprocess.CompletedProcess(arguments, 0, b"ordinary-out", b"ordinary-err")

    def unexpected(_root):
        pytest.fail("progress reader called on normal return")

    monkeypatch.setattr(run_native, "Processes", Processes)
    monkeypatch.setattr(progress, "recover", unexpected)
    report = tmp_path / "not-written.json"
    assert (
        run_native.main(
            [
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(report),
            ]
        )
        == 0
    )
    output = capsys.readouterr()
    assert output.out == "ordinary-out" and output.err == "ordinary-err"
    assert not report.exists()


def test_outer_timeout_retains_closed_precleanup_failure_without_a_success_receipt(
    monkeypatch, tmp_path, capsys
):
    from scripts import run_native

    monkeypatch.chdir(Path(__file__).resolve().parents[2])
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "confinement_command", lambda *args, **kwargs: ["unexecuted"])
    original = subprocess.TimeoutExpired(["ordinary"], 1134)
    expected = {
        "result_before_cleanup": "failed",
        "error_type": "AssertionError",
        "counts": {"views": 3, "forced_cleanup": 0},
    }

    class Processes:
        def __init__(self, workspace):
            self.workspace = workspace

        def capture(self, argv, *, timeout=None):
            assert timeout is None
            out = output(Path(self.workspace.environment["TMPDIR"]))
            progress.checkpoint(
                out,
                "controller",
                "cleanup",
                report={
                    "result": "failed",
                    "error": "AssertionError('PRIVATE')",
                    "views": [1] * 3,
                    "forced_cleanup": [],
                },
            )
            raise original

    monkeypatch.setattr(run_native, "Processes", Processes)
    destination = tmp_path / "outer.json"
    assert (
        run_native.main(
            [
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(destination),
            ]
        )
        == 4
    )
    result = json.loads(destination.read_text())
    assert result["exit"] == 4 and result["error_type"] == "TimeoutExpired"
    assert result["timeout_seconds"] == 1134
    assert not {"tests", "failures", "errors", "skipped"} & result.keys()
    assert result["progress"] == {
        "incomplete": True,
        "cases": [{"controller": {"incomplete": True, "stage": "cleanup", "prior": expected}}],
    }
    assert "PRIVATE" not in destination.read_text() + capsys.readouterr().out
