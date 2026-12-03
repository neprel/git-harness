"""Closed failure diagnostics survive an unavailable report transport."""

import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import run_native

PRODUCT = Path(__file__).resolve().parents[2]


def fact():
    return {
        "case": "claude-channels",
        "error_type": "TimeoutError",
        "error_file": "channel_controller.py",
        "error_line": 629,
        "controller_exit": 1,
        "audited_exit": None,
        "frames": [{"file": "channel_controller.py", "line": 629, "function": "onboard"}],
        "observation": {
            "selection_error_at_call": 4,
            "selection_reject_predicate": None,
            "selection_error_group": 4,
            "selection_missing_file_cause": True,
            "selection_observed": False,
            "wait_call_line": 608,
        },
    }


def emit(monkeypatch, facts):
    with tempfile.TemporaryFile(mode="w+b") as stream:
        monkeypatch.setattr(run_native.sys, "stdout", stream)
        run_native.emit_claude_failure_facts(facts)
        stream.seek(0)
        return stream.read()


def test_projection_preserves_only_closed_existing_values_and_deduplicates(monkeypatch):
    private = "PRIVATE_NATIVE_PATH_TOKEN_PID_CONTENT"
    value = fact()
    value.update(private=private, closing_worker={"pid": 12345, "status": private})
    value["frames"][0].update(private=private, function=private)
    value["observation"].update(native_owner_pid=12345, private=private, reply=private)
    before = copy.deepcopy(value)
    raw = emit(monkeypatch, [value, copy.deepcopy(value)])
    decoded = json.loads(raw)
    expected = fact()
    expected["frames"] = [{"file": "channel_controller.py", "line": 629}]
    assert decoded == {"native_failure_facts": [expected]}
    assert private.encode() not in raw and b"12345" not in raw
    assert value == before and len(raw) <= 16384


@pytest.mark.parametrize(
    "value", [None, {}, "PRIVATE", [None], [{"case": "PRIVATE"}], [{"case": []}], [fact()] * 12]
)
def test_unavailable_or_over_case_limit_produces_no_diagnostic(monkeypatch, value):
    assert emit(monkeypatch, value) == b""


def test_conflicting_duplicate_or_over_aggregate_bound_is_unavailable(monkeypatch):
    other = fact()
    other["observation"]["selection_error_at_call"] = 3
    assert emit(monkeypatch, [fact(), other]) == b""
    monkeypatch.setattr(run_native, "FAILURE_REPORT_LIMIT", 10)
    assert emit(monkeypatch, [fact()]) == b""


@pytest.mark.parametrize(
    "key,value",
    [
        ("selection_error_at_call", 0),
        ("selection_error_at_call", 5),
        ("selection_error_at_call", True),
        ("selection_reject_predicate", 8),
        ("selection_error_group", "PRIVATE"),
        ("wait_call_line", 1000001),
        ("selection_missing_file_cause", 1),
        ("selection_observed", "PRIVATE"),
    ],
)
def test_invalid_closed_selection_value_remains_unknown(monkeypatch, key, value):
    row = fact()
    row["observation"][key] = value
    output = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]
    assert key not in output["observation"]
    assert b"PRIVATE" not in json.dumps(output).encode()


def test_nulls_are_unknown_and_source_fields_cannot_export_private_paths(monkeypatch):
    row = fact()
    row.update(error_type="PRIVATE_TOKEN", error_file="/private/PRIVATE.py", error_line="PRIVATE")
    row["frames"] = [
        {"file": "/private/PRIVATE.py", "line": 123},
        {"file": "PRIVATE_TOKEN.py", "line": 123},
        {"file": "capsule.py", "line": True},
    ]
    row["observation"] = {key: None for key in row["observation"]}
    decoded = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]
    assert decoded["error_type"] == "unknown" and decoded["frames"] == []
    assert "error_file" not in decoded and "error_line" not in decoded
    assert all(value is None for value in decoded["observation"].values())
    assert "PRIVATE" not in json.dumps(decoded)


@pytest.mark.parametrize("fault", ["encoding", "write", "partial", "descriptor"])
def test_optional_output_fault_is_contained(monkeypatch, fault):
    if fault == "encoding":
        monkeypatch.setattr(
            run_native.json, "dumps", lambda *a, **k: (_ for _ in ()).throw(ValueError("ordinary"))
        )
    elif fault == "write":
        monkeypatch.setattr(
            run_native.os, "write", lambda *a: (_ for _ in ()).throw(BrokenPipeError("ordinary"))
        )
    elif fault == "partial":
        monkeypatch.setattr(run_native.os, "write", lambda *a: 1)
    else:
        monkeypatch.setattr(
            run_native.sys,
            "stdout",
            SimpleNamespace(fileno=lambda: (_ for _ in ()).throw(OSError("ordinary"))),
        )
        run_native.emit_claude_failure_facts([fact()])
        return
    assert emit(monkeypatch, [fact()]) == b""


def test_real_broken_pipe_does_not_change_original_process_failure_exit():
    read, write = os.pipe()
    os.close(read)
    script = (
        "import sys;sys.path.insert(0,sys.argv[1]);"
        "from scripts.run_native import emit_claude_failure_facts;"
        'emit_claude_failure_facts([{"case":"claude-channels","error_type":"TimeoutError"}]);'
        "raise SystemExit(1)"
    )
    try:
        child = subprocess.run(
            [sys.executable, "-I", "-B", "-c", script, str(PRODUCT)],
            stdout=write,
            stderr=subprocess.PIPE,
            timeout=5,
        )
    finally:
        os.close(write)
    assert child.returncode == 1 and child.stderr == b""


def run_inside(
    monkeypatch,
    tmp_path,
    *,
    os_name="darwin",
    client="claude",
    suite="acceptance",
    result=1,
    write_fault=False,
    error=None,
):
    from tests.support import acceptance

    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native.sys, "platform", os_name)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(acceptance, "acceptance_nodes", lambda _client: ["ordinary-node"])
    monkeypatch.setattr(
        acceptance, "integration_nodes", lambda: ["ordinary-synthetic", "ordinary-cycle"]
    )
    roots = []

    def pytest_main(arguments):
        root = Path(arguments[arguments.index("--basetemp") + 1])
        roots.append(root)
        if error is not None:
            raise error
        case = root / "ordinary"
        case.mkdir()
        (case / "native-failure.json").write_text(json.dumps(fact()))
        junit = Path(arguments[arguments.index("--junitxml") + 1])
        junit.write_text(
            "<testsuites><testsuite><testcase><failure/></testcase></testsuite></testsuites>"
        )
        return result

    monkeypatch.setitem(sys.modules, "pytest", SimpleNamespace(main=pytest_main))
    if write_fault:
        monkeypatch.setattr(
            run_native.os, "write", lambda *a: (_ for _ in ()).throw(BrokenPipeError("ordinary"))
        )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "clients": {client: {"version": "fixture", "sha256": "fixture"}},
                "node": {"version": "fixture", "sha256": "fixture", "archive_sha256": "fixture"},
            }
        )
    )
    report = tmp_path / "report.json"
    with tempfile.TemporaryFile(mode="w+") as stream:
        monkeypatch.setattr(sys, "stdout", stream)
        returned = run_native.main(
            [
                "--inside",
                "--client",
                client,
                "--suite",
                suite,
                "--manifest",
                str(manifest),
                "--report",
                str(report),
            ]
        )
        stream.seek(0)
        raw = stream.read()
    assert not roots[0].exists()
    return returned, json.loads(report.read_text()), raw


@pytest.mark.parametrize(
    "os_name,client,suite,result,emitted",
    [
        ("darwin", "claude", "acceptance", 1, True),
        ("darwin", "claude", "adapter", 1, True),
        ("linux", "claude", "acceptance", 1, False),
        ("darwin", "codex", "acceptance", 1, False),
        ("darwin", "claude", "foundation", 1, False),
        ("darwin", "claude", "cycle", 1, False),
        ("darwin", "claude", "acceptance", 0, False),
    ],
)
def test_actual_runner_emits_only_the_selected_failure_branch(
    monkeypatch, tmp_path, os_name, client, suite, result, emitted
):
    returned, report, raw = run_inside(
        monkeypatch, tmp_path, os_name=os_name, client=client, suite=suite, result=result
    )
    assert returned == result and report["exit"] == result and report["failure_facts"] == [fact()]
    assert raw.count("native_failure_facts") == int(emitted)


def test_actual_runner_broken_stdout_keeps_original_report_exit_and_cleanup(monkeypatch, tmp_path):
    returned, report, raw = run_inside(monkeypatch, tmp_path, write_fault=True)
    assert returned == 1 and report["exit"] == 1 and report["failure_facts"] == [fact()]
    assert "native_failure_facts" not in raw


def test_original_pytest_exception_identity_cause_and_cleanup_remain(monkeypatch, tmp_path):
    original = RuntimeError("ordinary original failure")
    original.__cause__ = ValueError("ordinary original cause")
    temporary = run_native.tempfile.TemporaryDirectory
    roots = []

    def directory(*args, **kwargs):
        value = temporary(*args, **kwargs)
        roots.append(Path(value.name))
        return value

    monkeypatch.setattr(run_native.tempfile, "TemporaryDirectory", directory)
    with pytest.raises(RuntimeError) as caught:
        run_inside(monkeypatch, tmp_path, error=original)
    assert caught.value is original and original.__cause__.args == ("ordinary original cause",)
    assert roots and all(not path.exists() for path in roots)
