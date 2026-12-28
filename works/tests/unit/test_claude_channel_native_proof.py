"""Actual r8 graph/exit metadata regression; no Native execution or old product."""

import json
from pathlib import Path

import pytest

from git_harness.harnesses.claude import history
from tests.native.claude import channel_strace, channel_trace

pytestmark = pytest.mark.unit
FIXTURES = Path(__file__).parents[1] / "fixtures/claude"


def test_channel_trace_keeps_terminal_status_and_all_payload_destination_guards():
    original = [
        "-f",
        "-qq",
        "-v",
        "-e",
        "trace=connect,sendto,sendmsg,sendmmsg",
        "-s",
        "0",
        "-o",
        "/private/synthetic.trace",
        "--",
        "/bin/true",
    ]
    result = channel_strace.arguments(original)
    assert result == [
        "/usr/bin/strace",
        "-ttt",
        "-yy",
        "-e",
        "raw=read",
        "-f",
        "-q",
        "-v",
        "-e",
        "trace=connect,sendto,sendmsg,sendmmsg,read,close,process",
        "-s",
        "0",
        "-o",
        "/private/synthetic.trace",
        "--",
        "/bin/true",
    ]
    assert original[1] == "-qq"  # The shared auditor argument list is not changed.


def managed_dialog(selected=2, server="git-harness"):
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


@pytest.mark.parametrize("bad", [None, "this", "future", "server", "options", "unselected"])
def test_owned_mode_only_declines_the_fresh_known_optional_mcp_default(bad):
    from tests.native.claude.controller import decline_managed_mcp

    text = managed_dialog()
    if bad == "this":
        text = managed_dialog(0)
    elif bad == "future":
        text = managed_dialog(1)
    elif bad == "server":
        text = managed_dialog(server="unrelated")
    elif bad == "options":
        text = text.replace("Use this MCP server", "unknown choice")
    elif bad == "unselected":
        text = text.replace("❯ ", "")
    state, actions = {}, []
    if bad:
        with pytest.raises(RuntimeError):
            decline_managed_mcp(text, state, lambda *a: actions.append(a))
        assert actions == []
    else:
        decline_managed_mcp(text, state, lambda *a: actions.append(a))
        decline_managed_mcp(text, state, lambda *a: actions.append(a))
        assert actions == [("decline-optional-managed-mcp-server", "Enter")]
        assert state["mcp_declined"] is True


@pytest.mark.parametrize("before_handoff", [False, True])
def test_optional_mcp_decline_survives_late_or_repeated_startup_frames(
    monkeypatch, before_handoff, tmp_path
):
    from types import MethodType, SimpleNamespace

    from tests.native.claude import controller as ordinary

    native = SimpleNamespace(endpoints={"socket": "/tmp/owned-inbox.sock"})
    sequence = ["Accessing workspace: /generated Yes, I trust this folder"]
    if before_handoff:
        sequence.append(managed_dialog())
    sequence += ["controlled transient startup frame", managed_dialog(), managed_dialog(), "ready"]
    screens = iter(sequence)
    current, clock, actions = [None], [0.0], []

    def screen():
        current[0] = next(screens)
        return {"text": current[0], "fields": ["1", "0", "", "2", "9", "120", "40"]}

    def probe(*, pending=False):
        assert current[0] == "ready" and actions[-1] == (
            "decline-optional-managed-mcp-server",
            "Enter",
        )
        return native, SimpleNamespace(available=True, status="idle", safe_terminal=False)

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
        target=SimpleNamespace(
            launch_directory=Path("/generated"), runtime_directory=tmp_path / "runtime"
        ),
        state={},
        screen=screen,
        keys=lambda *a: actions.append(a),
        remaining=lambda _: None,
        startup_pending=lambda observed=None: current[0] != "ready",
        view=probe,
    )
    case.development_consent = MethodType(ordinary.Scenario.development_consent, case)
    case.wait_empty = MethodType(ordinary.Scenario.wait_empty, case)
    assert ordinary.Scenario.onboard(case) is native
    assert actions == [
        ("confirm-generated-workspace-trust", "Enter"),
        ("decline-optional-managed-mcp-server", "Enter"),
    ]
    assert clock[0] < 15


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


def split_kill_trace(trace, *, after_worker_exit=True):
    original = "216   1796006551.817710 kill(188, SIGTERM) = 0"
    entry = "216 1796006551.817710 kill(188, SIGTERM <unfinished ...>"
    assert original in trace
    trace = trace.replace(original, entry)
    anchor = "188   1796006551.831304 exit_group(0)   = ?" if after_worker_exit else entry
    stamp = "1796006551.831305" if after_worker_exit else "1796006551.817711"
    return trace.replace(anchor, anchor + f"\n216 {stamp} <... kill resumed>) = 0")


@pytest.mark.parametrize("kill_form", ["complete", "split_before_exit", "split_after_exit"])
@pytest.mark.parametrize("exit_form", ["resumed", "terminal"])
def test_actual_split_exit_and_original_worker_signal_survive_current_parser(kill_form, exit_form):
    state = json.loads((FIXTURES / "channel-2.1.295-shutdown.json").read_text())
    trace = (FIXTURES / "channel-2.1.295-shutdown.trace").read_text()
    if kill_form != "complete":
        trace = split_kill_trace(trace, after_worker_exit=kill_form == "split_after_exit")
    if exit_form == "terminal":
        trace = trace.replace(
            "216   1796006551.842465 exit_group(0)   = ?",
            "216 1796006551.842464 exit_group(0 <unfinished ...>\n"
            "216 1796006551.842465 +++ exited with 0 +++",
        ).replace(
            "61    1796006551.862434 <... exit_group resumed>) = ?",
            "61 1796006551.862434 +++ exited with 0 +++",
        )
    proof = channel_trace.lifecycle_ordering(trace, state)
    assert proof["managed_hook_seconds"] == "0.731798"
    assert proof["parent_exit_syntax"].startswith("split")
    assert proof["original_worker_signalled_by_hook"]
    assert proof["stdin_eof"] == "not inferred"


@pytest.mark.parametrize(
    "change",
    [
        "valid",
        "missing_entry",
        "foreign_entry",
        "nonzero_entry",
        "missing_terminal",
        "foreign_terminal",
        "nonzero_terminal",
        "killed",
        "terminal_before_entry",
        "terminal_at_entry",
        "nonzero_confirmed",
    ],
)
def test_split_hook_parent_exit_requires_independent_exact_zero_termination(change):
    entry = "10 2.0 exit_group(0 <unfinished ...>"
    terminal = "10 3.0 +++ exited with 0 +++"
    status = 0
    if change == "missing_entry":
        entry = ""
    elif change == "foreign_entry":
        entry = entry.replace("10 ", "11 ")
    elif change == "nonzero_entry":
        entry = entry.replace("exit_group(0", "exit_group(1")
    elif change == "missing_terminal":
        terminal = ""
    elif change == "foreign_terminal":
        terminal = terminal.replace("10 ", "11 ")
    elif change == "nonzero_terminal":
        terminal = terminal.replace("with 0", "with 1")
    elif change == "killed":
        terminal = "10 3.0 +++ killed by SIGTERM +++"
    elif change == "terminal_before_entry":
        terminal = terminal.replace("3.0", "1.0")
    elif change == "terminal_at_entry":
        terminal = terminal.replace("3.0", "2.0")
    elif change == "nonzero_confirmed":
        status = 1
    rows = channel_trace.trace_rows(entry + "\n" + terminal)
    if change == "valid":
        stamp, form = channel_trace.exit_zero(rows, 10, confirmed_status=status)
        assert stamp == 3 and "terminal" in form
    else:
        with pytest.raises(AssertionError):
            channel_trace.exit_zero(rows, 10, confirmed_status=status)


@pytest.mark.parametrize(
    "change",
    [
        "valid",
        "no_resume",
        "foreign_resume",
        "no_terminal",
        "foreign_terminal",
        "nonzero_terminal",
        "nonzero_argument",
        "no_entry",
        "foreign_entry",
        "terminal_before_entry",
        "terminal_at_entry",
        "entry_before_signal",
        "after_hook",
    ],
)
def test_split_worker_exit_requires_exact_zero_termination_and_existing_order(change):
    state = json.loads((FIXTURES / "channel-2.1.295-shutdown.json").read_text())
    original = (FIXTURES / "channel-2.1.295-shutdown.trace").read_text()
    split = (
        "188 1796006551.831304 exit_group(0 <unfinished ...>\n"
        "188 1796006551.831305 <... exit_group resumed>) = ?\n"
        "188 1796006551.831306 +++ exited with 0 +++"
    )
    if change == "no_resume":
        split = "\n".join(line for line in split.splitlines() if "resumed" not in line)
    elif change == "foreign_resume":
        split = split.replace("188 1796006551.831305", "999 1796006551.831305")
    elif change == "no_terminal":
        split = "\n".join(line for line in split.splitlines() if "+++" not in line)
    elif change == "foreign_terminal":
        split = split.replace("188 1796006551.831306", "999 1796006551.831306")
    elif change == "nonzero_terminal":
        split = split.replace("exited with 0", "exited with 1")
    elif change == "nonzero_argument":
        split = split.replace("exit_group(0", "exit_group(1")
    elif change == "no_entry":
        split = "\n".join(line for line in split.splitlines() if "unfinished" not in line)
    elif change == "foreign_entry":
        split = split.replace("188 1796006551.831304", "999 1796006551.831304")
    elif change == "terminal_before_entry":
        split = split.replace("1796006551.831306", "1796006551.831303")
    elif change == "terminal_at_entry":
        split = split.replace("1796006551.831306", "1796006551.831304")
    elif change == "entry_before_signal":
        split = split.replace("1796006551.831304", "1796006551.817709")
    elif change == "after_hook":
        split = split.replace("1796006551.831306", "1796006551.842466")
    trace = original.replace("188   1796006551.831304 exit_group(0)   = ?", split)
    assert trace != original
    if change in {"valid", "no_resume", "foreign_resume"}:
        assert channel_trace.lifecycle_ordering(trace, state)["original_worker_signalled_by_hook"]
    else:
        with pytest.raises((AssertionError, ValueError)):
            channel_trace.lifecycle_ordering(trace, state)


@pytest.mark.parametrize(
    "bad",
    [
        "no_resume",
        "foreign_resume",
        "nonzero",
        "wrong_worker",
        "kill_no_resume",
        "kill_foreign_resume",
        "kill_foreign_entry",
        "kill_wrong_worker",
        "kill_wrong_signal",
        "kill_nonzero_result",
        "kill_intervening_call",
        "kill_intervening_kill",
        "kill_wrong_resume_kind",
        "kill_resume_not_later",
        "kill_resume_at_hook_exit",
        "kill_resume_after_hook_exit",
    ],
)
def test_current_parser_rejects_missing_or_foreign_evidence(bad):
    state = json.loads((FIXTURES / "channel-2.1.295-shutdown.json").read_text())
    trace = (FIXTURES / "channel-2.1.295-shutdown.trace").read_text()
    if bad.startswith("kill_"):
        trace = split_kill_trace(trace)
        entry = "216 1796006551.817710 kill(188, SIGTERM <unfinished ...>"
        resumed = "216 1796006551.831305 <... kill resumed>) = 0"
        if bad == "kill_no_resume":
            trace = trace.replace(resumed, "")
        elif bad == "kill_foreign_resume":
            trace = trace.replace(resumed, resumed.replace("216 ", "999 ", 1))
        elif bad == "kill_foreign_entry":
            trace = trace.replace(entry, entry.replace("216 ", "999 ", 1))
        elif bad == "kill_wrong_worker":
            trace = trace.replace(entry, entry.replace("kill(188,", "kill(999,"))
        elif bad == "kill_wrong_signal":
            trace = trace.replace(entry, entry.replace("SIGTERM", "SIGKILL"))
        elif bad == "kill_nonzero_result":
            trace = trace.replace(resumed, resumed.replace("= 0", "= -1 ESRCH"))
        elif bad in {"kill_intervening_call", "kill_intervening_kill"}:
            call = "getpid() = 216" if bad == "kill_intervening_call" else "kill(999, SIGTERM) = 0"
            trace = trace.replace(entry, entry + "\n216 1796006551.817711 " + call)
        elif bad == "kill_wrong_resume_kind":
            trace = trace.replace(resumed, resumed.replace("kill resumed", "wait4 resumed"))
        else:
            stamp = {
                "kill_resume_not_later": "1796006551.817710",
                "kill_resume_at_hook_exit": "1796006551.842465",
                "kill_resume_after_hook_exit": "1796006551.842466",
            }[bad]
            trace = trace.replace(resumed, resumed.replace("1796006551.831305", stamp))
    elif bad == "no_resume":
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
    from types import MethodType, SimpleNamespace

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
        remaining=lambda maximum: maximum,
    )
    case.development_consent = MethodType(ordinary.Scenario.development_consent, case)
    if ready:
        assert ordinary.Scenario.onboard(case) is expected
    else:
        with pytest.raises(TimeoutError, match="unverified"):
            ordinary.Scenario.onboard(case)
    assert actions == [("confirm-generated-workspace-trust", "Enter")]
    assert probes == [True]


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

        def refuse(*args, captured=error, **kwargs):
            raise captured

        namespace = {
            "report": {"failure_observation": {}},
            "target": SimpleNamespace(path=path),
            "read_registration": lambda target, values=values: next(values),
            "current_session": refuse,
            "_with_pty_pump": lambda callback, *args, **kwargs: callback(*args, **kwargs),
            "HARNESSES": {},
            "budget": lambda value: value,
            "DEFAULT_TIMEOUT": 15,
            "env": {},
            "GitHarnessError": GitHarnessError,
        }
        exec(code, namespace)
        if changed and error_code == "invalid_registration":
            assert namespace["state"]() is None
        else:
            with pytest.raises(GitHarnessError) as raised:
                namespace["state"]()
            assert raised.value is error
