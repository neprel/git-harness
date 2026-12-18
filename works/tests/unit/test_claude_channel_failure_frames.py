"""Existing owned traceback distinguishes server argument and actual inner capture."""

import json
import os
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness import runtime as activation
from git_harness.harnesses.claude import channel_binding, channel_server
from tests.native.claude import failure_projection as projection
from tests.unit.test_claude_failure_text import public


def test_previous_metadata_guard_site_survives_final_budget_error_without_new_queries(
    monkeypatch, capsys, tmp_path
):
    from git_harness.harnesses.claude import metadata
    from tests.support.native_isolation import record_failure
    from tests.unit.test_claude_failure_stdout import emit

    deny = Mock(side_effect=AssertionError("new query"))
    monkeypatch.setattr(metadata, "_process", deny)
    try:
        metadata.observe(tmp_path, -1, "PRIVATE_SID", tmp_path)
    except metadata.MetadataUnknown as error:
        previous = error
    channel_server._failure(activation.uncertain("PRIVATE_FINAL"), 4, 8, 2, previous)
    line = capsys.readouterr().err
    tag = projection._channel_tag(line.strip())
    assert tag["type"] == 3 and tag["last_type"] == 1
    assert tag["last_file"] == 12 and tag["last_line"] > 0
    assert tag["file"] is None and tag["line"] is None
    assert "PRIVATE" not in line and str(tmp_path) not in line
    path = tmp_path / "helper.stderr"
    path.write_text(line)
    observation = projection.channel_failure_facts(path)
    value = record_failure(
        tmp_path / "private",
        "claude-channels",
        {"result": "failed", "controller": {"failure_observation": observation}},
    )
    projected = json.loads(emit(monkeypatch, [value]))["native_failure_facts"][0]["observation"]
    assert projected["channel_failure_last_file"] == 12
    assert projected["channel_failure_last_line"] == tag["last_line"]
    deny.assert_not_called()


@pytest.mark.parametrize("inner", [False, True])
def test_actual_serve_and_capture_budget_expiry_keep_distinct_owned_call_chain(
    monkeypatch, capsys, tmp_path, inner
):
    clock = [0]
    ready, stopped = threading.Event(), threading.Event()
    ready.set()
    wire = SimpleNamespace(ready=ready, failed=False)
    deny = Mock(side_effect=AssertionError("no process/metadata/publish query"))

    class Ingress:
        def __init__(self, given):
            assert given is wire

        def __enter__(self):
            if not inner:
                clock[0] = 16
            return self

        def __exit__(self, *args):
            return False

    def environment():
        clock[0] = 16
        return {"HOME": str(tmp_path)}

    parent = SimpleNamespace(
        pid=os.getppid(),
        create_time=lambda: 1,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cwd=lambda: str(tmp_path),
        environ=environment,
        cmdline=lambda: ["claude", channel_binding.DEVELOPMENT_FLAG, "server:git-harness"],
    )
    child = SimpleNamespace(pid=os.getpid(), create_time=lambda: 1, ppid=lambda: parent.pid)
    monkeypatch.setattr(activation.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(channel_server, "Ingress", Ingress)
    monkeypatch.setattr(channel_binding.supervisor, "supported_platform", lambda: True)
    monkeypatch.setattr(
        channel_binding, "_process", lambda pid: child if pid == child.pid else parent
    )
    monkeypatch.setattr(channel_binding.metadata, "observe", deny)
    monkeypatch.setattr(channel_binding, "publish", deny)
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "11111111-1111-4111-8111-111111111111")
    monkeypatch.setattr(channel_server.psutil, "Process", deny)
    channel_server.serve(wire, stopped)
    assert stopped.is_set() and wire.failed
    output = capsys.readouterr()
    assert output.out == ""
    line = output.err.splitlines()[1]
    tag = projection._channel_tag(line)
    assert tag["phase"] == 3 and tag["site"] == 5 and tag["type"] == 3
    assert tag["code"] == 1 and tag["file"] == 1
    assert tag["line"] == activation.Budget.remaining.__code__.co_firstlineno + 3
    assert [file for file, _ in tag["frames"]] == ([10, 9, 1] if inner else [10, 1])
    assert len(line.encode()) < 2048 and str(tmp_path) not in line
    path = tmp_path / "known-capture"
    path.write_text(output.err)
    facts = projection.channel_failure_facts(path)
    assert facts["channel_capture_status"] == "tag-found"
    assert (
        json.loads(facts["channel_helper_lines"][-1].removeprefix(projection._CHANNEL_PREFIX))[
            "frames"
        ]
        == tag["frames"]
    )
    saved, stdout = public(monkeypatch, tmp_path, facts)
    assert (
        saved["channel_helper_lines"]
        == stdout["channel_helper_lines"]
        == facts["channel_helper_lines"]
    )
    deny.assert_not_called()


@pytest.mark.parametrize(
    "frames",
    [True, {}, [[1, True]], [[13, 1]], [[1, 0]], [[1, 1, 1]], [[1, 1]] * 65, [["PRIVATE", 1]]],
)
def test_untrusted_or_unbounded_chain_never_retained(frames):
    tag = {key: None for key in projection._CHANNEL_SCHEMA}
    tag["frames"] = frames
    assert projection._channel_tag(projection._CHANNEL_PREFIX + json.dumps(tag)) is None
