"""Actual r8 graph/exit metadata regression; no Native execution or old product."""

import json
from pathlib import Path

import pytest

from git_harness.harnesses.claude import history
from tests.native.claude import channel_trace

pytestmark = pytest.mark.unit
FIXTURES = Path(__file__).parents[1] / "fixtures/claude"


def test_controlled_composer_observation_exports_structure_without_text():
    from tests.native.claude.controller import composer_facts

    lines = [""] * 40
    lines[36:40] = ["─" * 120, "❯\u00a0", "─" * 120, "private unrelated footer"]
    facts = composer_facts(
        {"text": "\n".join(lines), "fields": ["1", "0", "", "2", "37", "120", "40"]}
    )
    assert facts["composer_upper_border"] and facts["composer_empty_prompt"]
    assert facts["composer_lower_border"] and not facts["composer_known_footer"]
    assert facts["screen_cursor_x"] == 2 and facts["screen_cursor_y"] == 37
    assert facts["composer_footer_characters"] == len(lines[-1])
    assert all(type(value) in (int, bool) for value in facts.values())


def test_actual_full_channel_graph_preserves_attachments_and_canonical_user():
    graph = json.loads((FIXTURES / "channel-2.1.295-graph.json").read_text())
    extra = {
        "index",
        "line_sha256",
        "keys",
        "omitted_fields_sha256",
        "message_role",
        "content_type",
        "content_sha256",
        "synthetic_content",
    }
    records = []
    for row in graph:
        record = {key: value for key, value in row.items() if key not in extra}
        if "message_role" in row:
            # Only unrelated message bytes were redacted; every actual edge and
            # selected synthetic text survives. No linear graph is substituted.
            record["message"] = {
                "role": row["message_role"],
                "content": row.get("synthetic_content", "redacted metadata"),
            }
        records.append(record)
    raw = b"".join(json.dumps(record).encode() + b"\n" for record in records)
    user, assistant = graph[5], graph[10]
    result = history.decode(raw, user["sessionId"], Path(user["cwd"]))
    assert [event.role for event in result.events] == ["user", "assistant"]
    assert [event.provenance.record_index for event in result.events] == [5, 10]
    assert [event.provenance.source_id for event in result.events] == [
        user["uuid"],
        assistant["uuid"],
    ]
    assert result.events[0].content.text == user["synthetic_content"]
    assert result.events[1].content.text == assistant["synthetic_content"][0]["text"]
    assert all(row["type"] == "attachment" for row in graph[6:10])
    assert result.cursor.record_count == 20
    assert not history.decode(raw, user["sessionId"], Path(user["cwd"]), result.cursor).events


def test_actual_split_exit_and_original_worker_signal_survive_current_parser():
    state = json.loads((FIXTURES / "channel-2.1.295-shutdown.json").read_text())
    trace = (FIXTURES / "channel-2.1.295-shutdown.trace").read_text()
    proof = channel_trace.lifecycle_ordering(trace, state)
    assert proof["managed_hook_seconds"] == "0.731798"
    assert proof["parent_exit_syntax"].startswith("split")
    assert proof["original_worker_signalled_by_hook"]
    assert proof["stdin_eof"] == "not inferred"


def test_input_read_observer_binds_thread_fd_and_action_window():
    raw = (
        "10 0.5 read(0x0, 0xaaa, 0x100) <unfinished ...>\n"
        "99 1.1 read(0x0, 0xbbb, 0x100) = 0x3\n"
        "10 1.2 <... read resumed>) = 0x3\n"
        "10 1.3 read(0x1, 0xaaa, 0x100) = 0x3\n"
        "10 2.1 read(0x0, 0xaaa, 0x100) = 0x3\n"
    )
    assert channel_trace.stdin_read_counts(raw, [10], 10**9, 2 * 10**9) == {
        "mcp_stdin_reads_after_arrow": 1,
        "mcp_stdin_bytes_after_arrow": 3,
        "mcp_stdin_three_byte_reads": 1,
    }
    assert (
        channel_trace.stdin_read_counts(raw, [11], 10**9, 2 * 10**9)["mcp_stdin_reads_after_arrow"]
        == 0
    )
    duplicate = raw.replace("read(0x0,", "read(0x12,")
    assert (
        channel_trace.stdin_read_counts(duplicate, [10], 10**9, 2 * 10**9, fds=[0, 18])[
            "mcp_stdin_bytes_after_arrow"
        ]
        == 3
    )
    assert (
        channel_trace.stdin_read_counts(duplicate, [10], 10**9, 2 * 10**9)[
            "mcp_stdin_bytes_after_arrow"
        ]
        == 0
    )


def test_pending_mcp_terminal_observer_only_reads_private_tty_attributes(monkeypatch):
    import os
    import pty
    import termios
    from types import SimpleNamespace

    import psutil

    from tests.native.claude import controller as ordinary

    master, slave = pty.openpty()
    process = psutil.Process()
    monkeypatch.setattr(ordinary.shutil, "which", lambda _: process.exe())
    monkeypatch.setattr(ordinary, "tty_aliases", lambda pid, identity: [0])

    def open_tty(path, flags):
        assert path == f"/proc/{process.pid}/fd/0"
        return os.dup(slave)

    monkeypatch.setattr(
        ordinary,
        "os",
        SimpleNamespace(
            open=open_tty,
            close=os.close,
            isatty=os.isatty,
            fstat=os.fstat,
            O_RDONLY=os.O_RDONLY,
            O_NONBLOCK=os.O_NONBLOCK,
            O_NOCTTY=os.O_NOCTTY,
        ),
    )
    calls = []
    case = SimpleNamespace(
        known={process.pid: process.create_time()},
        state={"actions": []},
        phase="fresh",
        tmux=lambda *a: calls.append(a),
    )
    try:
        before = termios.tcgetattr(slave)
        ordinary.Scenario.keys(case, "select-this-managed-mcp-server", "-l", "\x1b[A")
        facts = case.state["mcp_terminal"]
        assert facts["native_pid"] == process.pid and facts["stdin_is_tty"]
        assert facts["canonical"] == bool(before[3] & termios.ICANON)
        assert termios.tcgetattr(slave) == before
        assert calls == [("send-keys", "-t", "%0", "-l", "\x1b[A")]
    finally:
        os.close(master)
        os.close(slave)


@pytest.mark.parametrize("bad", ["no_resume", "foreign_resume", "nonzero", "wrong_worker"])
def test_current_parser_rejects_missing_or_foreign_evidence(bad):
    state = json.loads((FIXTURES / "channel-2.1.295-shutdown.json").read_text())
    trace = (FIXTURES / "channel-2.1.295-shutdown.trace").read_text()
    if bad == "no_resume":
        trace = "\n".join(line for line in trace.splitlines() if "exit_group resumed" not in line)
    elif bad == "foreign_resume":
        trace = trace.replace("61    1796006551.862434", "999   1796006551.862434")
    elif bad == "nonzero":
        state["native_exit"] = 1
    else:
        state["timer"]["pid"] = 999
    with pytest.raises((AssertionError, ValueError, StopIteration)):
        channel_trace.lifecycle_ordering(trace, state)


@pytest.mark.parametrize("split", [False, True])
def test_zero_parent_wait_requires_the_exact_child_result(split):
    if split:
        raw = (
            "10 1.0 wait4(11, <unfinished ...>\n"
            "11 1.1 exit_group(0) = ?\n"
            "10 1.2 <... wait4 resumed>[{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 11\n"
        )
    else:
        raw = "10 1.2 wait4(11, [{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 11\n"
    assert str(channel_trace.wait_child_zero(channel_trace.trace_rows(raw), 10, 11)) == "1.2"


@pytest.mark.parametrize(
    "bad",
    ["foreign_parent", "foreign_child", "nonzero", "no_resume", "wrong_result", "earlier_resume"],
)
def test_split_wait_never_borrows_foreign_status_or_incomplete_evidence(bad):
    raw = (
        "10 1.0 wait4(11, <unfinished ...>\n"
        "11 1.1 exit_group(0) = ?\n"
        "10 1.2 <... wait4 resumed>[{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 11\n"
    )
    if bad == "foreign_parent":
        raw = raw.replace("10 1.2", "99 1.2")
    elif bad == "foreign_child":
        raw = raw.replace("wait4(11,", "wait4(99,")
    elif bad == "nonzero":
        raw = raw.replace("WEXITSTATUS(s) == 0", "WEXITSTATUS(s) == 1")
    elif bad == "no_resume":
        raw = "\n".join(row for row in raw.splitlines() if "resumed>" not in row)
    elif bad == "earlier_resume":
        raw = raw.replace("10 1.2", "10 0.9")
    else:
        raw = raw.replace(" = 11", " = 99")
    with pytest.raises(AssertionError):
        channel_trace.wait_child_zero(channel_trace.trace_rows(raw), 10, 11)


@pytest.mark.parametrize("ready", [True, False])
def test_ordinary_known_consent_requires_actual_empty_probe_without_footer(ready):
    import time
    from types import SimpleNamespace

    from tests.native.claude import controller as ordinary

    screens = iter(
        [
            {
                "text": "Accessing workspace: /generated Yes, I trust this folder",
                "fields": ["1", "0"],
            },
            {"text": "controlled composer without the old footer", "fields": ["1", "0"]},
        ]
    )
    actions, probes = [], []
    expected = object()

    def probe(*, startup):
        probes.append(startup)
        if not ready:
            raise TimeoutError("exact empty input remains unverified")
        return expected

    case = SimpleNamespace(
        deadline=time.monotonic() + 1,
        launch_started=time.monotonic(),
        target=SimpleNamespace(launch_directory=Path("/generated")),
        state={},
        screen=lambda: next(screens),
        keys=lambda *args: actions.append(args),
        wait_empty=probe,
    )
    if ready:
        assert ordinary.Scenario.onboard(case) is expected
    else:
        with pytest.raises(TimeoutError, match="unverified"):
            ordinary.Scenario.onboard(case)
    assert actions == [("confirm-generated-workspace-trust", "Enter")]
    assert probes == [True]


def test_managed_mcp_consent_checks_each_transition_and_never_resends(monkeypatch):
    import time
    from types import SimpleNamespace

    from tests.native.claude import controller as ordinary

    options = [
        "Use this MCP server",
        "Use this and all future MCP servers in this project",
        "Continue without using this MCP server",
    ]

    def dialog(selected, server="git-harness"):
        return "\n".join(
            [
                "New MCP server found in this project: " + server,
                *[("❯ " if i == selected else "") + option for i, option in enumerate(options)],
            ]
        )

    monkeypatch.setattr(
        ordinary, "time", SimpleNamespace(monotonic=time.monotonic, sleep=lambda _: None)
    )
    rows = iter(
        [
            "Accessing workspace: /generated Yes, I trust this folder",
            *[dialog(i) for i in (2, 2, 1, 1, 0, 0)],
            "? for shortcuts",
        ]
    )
    actions = []
    case = SimpleNamespace(
        deadline=time.monotonic() + 1,
        launch_started=time.monotonic(),
        target=SimpleNamespace(launch_directory=Path("/generated")),
        state={},
        screen=lambda: {"text": next(rows), "fields": ["1", "0"]},
        keys=lambda *a: actions.append(a),
        wait_empty=lambda **_: "verified empty",
    )
    assert ordinary.Scenario.onboard(case) == "verified empty"
    assert actions == [
        ("confirm-generated-workspace-trust", "Enter"),
        ("select-this-managed-mcp-server", "-l", "\x1b[A"),
        ("select-this-managed-mcp-server", "-l", "\x1b[A"),
        ("confirm-this-managed-mcp-server", "Enter"),
    ]
    with pytest.raises(RuntimeError, match="server"):
        ordinary.managed_mcp_selection(dialog(0, "unrelated"))
    with pytest.raises(RuntimeError, match="selection"):
        ordinary.managed_mcp_selection(dialog(0).replace("❯ ", ""))
    with pytest.raises(RuntimeError, match="options"):
        ordinary.managed_mcp_selection(dialog(0).replace(options[1], "unknown option"))


@pytest.mark.parametrize("bad", ["initial_future", "skipped_future", "unknown_server"])
def test_managed_mcp_consent_never_confirms_an_unverified_transition(monkeypatch, bad):
    import time
    from types import SimpleNamespace

    from tests.native.claude import controller as ordinary

    def dialog(selected, server="git-harness"):
        options = [
            "Use this MCP server",
            "Use this and all future MCP servers in this project",
            "Continue without using this MCP server",
        ]
        return "\n".join(
            [
                "New MCP server found in this project: " + server,
                *[("❯ " if i == selected else "") + value for i, value in enumerate(options)],
            ]
        )

    rows = iter(
        [dialog(1)]
        if bad == "initial_future"
        else [dialog(2), dialog(0)]
        if bad == "skipped_future"
        else [dialog(2, "unknown")]
    )
    actions = []
    monkeypatch.setattr(
        ordinary, "time", SimpleNamespace(monotonic=time.monotonic, sleep=lambda _: None)
    )
    case = SimpleNamespace(
        deadline=time.monotonic() + 1,
        launch_started=time.monotonic(),
        target=SimpleNamespace(launch_directory=Path("/generated")),
        state={},
        screen=lambda: {"text": next(rows), "fields": ["1", "0"]},
        keys=lambda *a: actions.append(a),
    )
    with pytest.raises(RuntimeError):
        ordinary.Scenario.onboard(case)
    assert all(action[-1] != "Enter" for action in actions)
    assert len(actions) == (1 if bad == "skipped_future" else 0)


@pytest.mark.parametrize("started_before_handoff", [False, True])
def test_late_managed_mcp_dialog_reuses_state_in_actual_startup_wait(
    monkeypatch, started_before_handoff
):
    from types import MethodType, SimpleNamespace

    from tests.native.claude import controller as ordinary

    options = [
        "Use this MCP server",
        "Use this and all future MCP servers in this project",
        "Continue without using this MCP server",
    ]

    def dialog(selected):
        return "\n".join(
            [
                "New MCP server found in this project: git-harness",
                *[("❯ " if i == selected else "") + value for i, value in enumerate(options)],
            ]
        )

    sequence = ["Accessing workspace: /generated Yes, I trust this folder"]
    if started_before_handoff:
        sequence.append(dialog(2))
    sequence += [
        "controlled transient startup frame",
        dialog(2),
        dialog(2),
        dialog(1),
        dialog(1),
        dialog(0),
        dialog(0),
        "ready",
    ]
    screens = iter(sequence)
    current, clock, actions, probes = [None], [0.0], [], []

    def screen():
        current[0] = next(screens)
        return {"text": current[0], "fields": ["1", "0", "", "2", "9", "120", "40"]}

    def probe():
        assert current[0] == "ready" and actions[-1] == ("confirm-this-managed-mcp-server", "Enter")
        probes.append(True)
        return "verified native", SimpleNamespace(available=True, safe_terminal=True)

    monkeypatch.setattr(
        ordinary,
        "time",
        SimpleNamespace(
            monotonic=lambda: clock[0], sleep=lambda n: clock.__setitem__(0, clock[0] + n)
        ),
    )
    case = SimpleNamespace(
        deadline=60,
        launch_started=0,
        target=SimpleNamespace(launch_directory=Path("/generated")),
        state={},
        screen=screen,
        keys=lambda *a: actions.append(a),
        remaining=lambda _: None,
        startup_pending=lambda: current[0] != "ready",
        view=probe,
    )
    case.wait_empty = MethodType(ordinary.Scenario.wait_empty, case)
    assert ordinary.Scenario.onboard(case) == "verified native"
    assert actions == [
        ("confirm-generated-workspace-trust", "Enter"),
        ("select-this-managed-mcp-server", "-l", "\x1b[A"),
        ("select-this-managed-mcp-server", "-l", "\x1b[A"),
        ("confirm-this-managed-mcp-server", "Enter"),
    ]
    assert probes == [True] and clock[0] < 15


def test_pi_fixture_retries_only_a_positively_changed_descriptor(tmp_path):
    import ast
    from types import SimpleNamespace

    from git_harness.errors import ExitCode, GitHarnessError

    source = Path(__file__).parents[1] / "native/pi/controller.py"
    tree = ast.parse(source.read_text())
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "state")
    code = compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec")
    path = tmp_path / "selected"
    path.touch()
    for changed, error_code in (
        (True, "invalid_registration"),
        (False, "invalid_registration"),
        (True, "owner_changed"),
    ):
        error = GitHarnessError(error_code, "controlled snapshot refusal", ExitCode.INVALID)
        values = iter([{"generation": 1}, {"generation": 2 if changed else 1}])

        def refuse(*args, captured=error):
            raise captured

        namespace = {
            "target": SimpleNamespace(path=path),
            "read_registration": lambda target, values=values: next(values),
            "registered_owner": lambda *args: (object(), True),
            "native_session": refuse,
            "GitHarnessError": GitHarnessError,
        }
        exec(code, namespace)
        if changed and error_code == "invalid_registration":
            assert namespace["state"]() is None
        else:
            with pytest.raises(GitHarnessError) as raised:
                namespace["state"]()
            assert raised.value is error
