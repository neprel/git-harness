"""Focused Claude→Codex default-server/tool/context composition, no extra matrix."""

import json
import re
import sys
import time
import tomllib
import traceback
from contextlib import suppress
from dataclasses import asdict
from pathlib import Path

import psutil

from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.claude.storage import native_home
from git_harness.history import EventKind, event_record
from git_harness.history_origins import import_metadata
from git_harness.processes import (
    ProcessIdentity,
    _record,
    _resource_owner,
    _worker_state,
    read_workers,
    stop_captured_workers,
    stop_workers,
)
from git_harness.session import (
    action_endpoints,
    atomic_json,
    current_session,
    process_alive,
    read_registration,
    same_native_recipient,
)
from git_harness.tmux import TmuxTransport
from git_harness.triggers import summaries as saved_summaries
from tests.native.claude.capsule import TITLE_TOOLS_PREFIX
from tests.native.claude.controller import (
    DIAGNOSTIC_LIMIT,
    Scenario,
    owned_startup_failed,
    retain_closed_native_history,
)
from tests.native.cycle_controller import Cycle
from tests.native.cycle_protocol import CLAUDE, REPLIES, TITLE_FORMAT, USERS, State, controlled
from tests.native.mcp_tools import ARGUMENTS, NAME, config_tool, result_matches, standard_reply
from tests.native.tmux_switch import Pane, visible_owner
from tests.support.offline_provider import Handler, OfflineProvider, Step, running_provider

ORDER = ("claude", "codex")
INDICES = (1, 0)
SAVED_TIMER = "release-saved"


def stable_runtime(previous, current):
    """A real replacement keeps the label and cannot inherit runtime authority."""
    assert current.owner is not None and current.owner.agent_id
    if previous is not None:
        assert current.owner.agent_id == previous.owner.agent_id
        assert current.owner.process != previous.owner.process


def controlled_messages(body, protocol):
    messages = body["messages" if protocol == "messages" else "input"]
    normalized = []
    for message in messages:
        content = message.get("content", "")
        if isinstance(content, list):
            content = [
                block
                for block in content
                if block.get("type") in {"text", "input_text", "output_text"}
            ]
        normalized.append({"role": message.get("role"), "content": content})
    return controlled(normalized)


def current_result(body, protocol, call_id, directory):
    if not isinstance(call_id, str) or not call_id:
        return False
    if protocol == "responses":
        results = [
            item
            for item in body["input"]
            if item.get("type") == "function_call_output" and item.get("call_id") == call_id
        ]
        return len(results) == 1 and result_matches(results[0].get("output"), directory)
    results = [
        block
        for item in body["messages"]
        if item.get("role") == "user" and isinstance(item.get("content"), list)
        for block in item["content"]
        if block.get("type") == "tool_result" and block.get("tool_use_id") == call_id
    ]
    if len(results) != 1:
        return False
    failed = results[0].get("is_error")
    content = results[0].get("content")
    if isinstance(content, str):
        # Claude's actual current tool result may append its token-budget
        # metadata. Remove only this observed envelope, never arbitrary prose.
        content = re.sub(
            r"\n\n<system-reminder>\n<total_tokens>[0-9]+ tokens left</total_tokens>"
            r"\n</system-reminder>\Z",
            "",
            content,
        )
    return (failed is None or failed is False) and result_matches(content, directory)


def current_search_result(body, call_id):
    results = [
        block
        for message in body["messages"]
        if message.get("role") == "user" and isinstance(message.get("content"), list)
        for block in message["content"]
        if block.get("type") == "tool_result" and block.get("tool_use_id") == call_id
    ]
    return (
        len(results) == 1
        and (results[0].get("is_error") is None or results[0].get("is_error") is False)
        and type(results[0].get("content")) in {str, list}
        and bool(results[0]["content"])
    )


class SwitchState:
    def __init__(self, directory):
        self.directory = directory
        self.phase = 0
        self.main = [0, 0]
        self.exposed = [False, False]
        self.results = [False, False]
        self.call_ids = [None, None]
        self.searched = [False, False]
        self.search_call = None
        self.title = State()

    def begin(self, phase, sid):
        if phase not in {0, 1} or phase == 1 and not self.results[0]:
            raise ValueError("preceding tool roundtrip is incomplete")
        self.phase = phase
        self.title.phase, self.title.sid = INDICES[phase], sid

    def reply(self, body, protocol, sequence):
        phase, index = self.phase, INDICES[self.phase]
        client = ORDER[phase]
        if protocol != ("messages" if client == "claude" else "responses"):
            raise ValueError("wrong current native protocol")
        title_inputs = (
            CLAUDE["title_template"].format(payload=USERS[index]),
            TITLE_TOOLS_PREFIX
            + "\n"
            + CLAUDE["title_template"].format(payload=USERS[index].replace("\n", " ")),
        )
        if (client == "codex" and body.get("text") == TITLE_FORMAT) or (
            client == "claude"
            and any(
                body.get("messages")
                == [{"role": "user", "content": [{"type": "text", "text": value}]}]
                for value in title_inputs
            )
        ):
            return Step(text=self.title.admit(body, protocol)), None
        if body.get("model") != (CLAUDE["model"] if client == "claude" else "fixture-model"):
            raise ValueError("wrong fixture model")
        if client == "codex":
            self.title._codex_identity(body)
        wanted = [("user", USERS[1])]
        if phase:
            wanted += [("assistant", REPLIES[1]), ("user", USERS[0])]
        if controlled_messages(body, protocol) != wanted:
            raise ValueError("lost, duplicated or wrong-role receiving context")
        if self.call_ids[phase] is None:
            if self.searched[phase] and not current_search_result(body, self.search_call):
                raise ValueError("missing successful current native search result")
            try:
                name, namespace = config_tool(body, client)
            except ValueError:
                # Default Claude exposes MCP lazily. Call only the real offered
                # search tool once; its result alone never qualifies config.
                searches = [
                    tool for tool in body.get("tools", []) if tool.get("name") == "ToolSearch"
                ]
                if client != "claude" or self.searched[phase] or len(searches) != 1:
                    raise
                schema = searches[0].get("input_schema", {})
                properties = schema.get("properties", {})
                if (
                    schema.get("type") != "object"
                    or schema.get("required") != ["query"]
                    or properties.get("query", {}).get("type") != "string"
                    or properties.get("max_results", {}).get("type") != "number"
                ):
                    raise ValueError("unknown native search schema") from None
                self.searched[phase], self.search_call = True, f"call_{sequence}"
                self.main[phase] += 1
                return Step(
                    kind="tool",
                    tool_name="ToolSearch",
                    arguments=json.dumps(
                        {"query": "select:mcp__git-harness-tools__config", "max_results": 1}
                    ),
                ), None
            self.exposed[phase] = True
            self.call_ids[phase] = f"call_{sequence}"
            step = Step(kind="tool", tool_name=name, arguments=json.dumps(ARGUMENTS))
        elif not self.results[phase] and current_result(
            body, protocol, self.call_ids[phase], self.directory
        ):
            namespace, step = None, Step(text=REPLIES[index])
            self.results[phase] = True
        else:
            raise ValueError("missing actual config result or extra model request")
        self.main[phase] += 1
        return step, namespace


class SwitchHandler(Handler):
    def reply(self, body, protocol, sequence):
        try:
            with self.server.lock:
                step, namespace = self.server.state.reply(body, protocol, sequence)
        except (ValueError, KeyError, TypeError):
            return self.reject(400, "switch_tool_or_context_refused")
        return standard_reply(
            self, getattr(super(), "_" + protocol), body, step, sequence, namespace
        )

    def _messages(self, body, step, sequence):
        self.reply(body, "messages", sequence)

    def _responses(self, body, step, sequence):
        self.reply(body, "responses", sequence)


def known_pairs(events):
    return [(event.role, event.content.text) for event in events if event.kind == EventKind.MESSAGE]


def saved_timer_execution(target, native, definition):
    data = read_registration(target)
    if (
        not same_native_recipient(current_session(target, HARNESSES, 15, data=data), native)
        or data.get("triggers", {}).get("timers", {}).get(SAVED_TIMER) != definition
    ):
        return None
    reports = {kind: read_workers(target, kind) for kind in ("timers", "watchers")}
    workers = reports["timers"]
    if len(workers) != 1 or workers[0].get("status") != "running":
        return None
    expected = {"name": SAVED_TIMER, "status": "running", "worker_ids": [workers[0]["id"]]}
    if saved_summaries(target, data, reports).get("timers") != [expected]:
        return None
    return ProcessIdentity(workers[0]["pid"], workers[0]["created_at"])


class Switch(Cycle):
    def __init__(self, root, out, manifest, server):
        super().__init__(root, out, manifest, server)
        self.pane = Pane(self.env)
        self.server.state = SwitchState(self.cwd)
        self.report = {"scope": "Claude→Codex default MCP in real native tmux", "phases": []}

    def progress(self, phase):
        self.report["stage"] = phase
        with suppress(Exception):
            self.capture_report()

    def visible_selection(self, facts):
        assert len(json.dumps(facts).encode()) <= DIAGNOSTIC_LIMIT
        self.report["visible_selection"] = facts
        atomic_json(self.out / "controller.json", self.report)

    def capture_saved_worker(self, native, worker, definition, parent_created, previous_id=None):
        rows = read_workers(self.target, "timers")
        assert len(rows) == 1 and rows[0]["status"] == "running"
        original = rows[0]
        assert ProcessIdentity(original["pid"], original["created_at"]) == worker
        record = _record(original, "timers")
        proof = _worker_state(self.target, record)
        assert _resource_owner(proof["owner"]) == native.owner
        assert proof["definition"] == {"name": SAVED_TIMER, "configuration": definition}
        assert proof["recipient"] == {
            "harness": native.harness,
            "session_id": native.session_id,
            "endpoints": {
                key: value
                for key, value in native.endpoints.items()
                if key in {"socket", "url", "api_address"}
            },
        }
        if parent_created:
            assert previous_id and original["id"] != previous_id, "restored worker UUID was reused"
            core = ProcessIdentity(self.pane.pid, self.pane.birth)
            assert process_alive(core) is True and process_alive(worker) is True
            process = psutil.Process(worker.pid)
            assert process.create_time() == worker.created_at and process.ppid() == core.pid
        return original, (record, proof)

    def finish_saved_worker(self, native, worker, original, captured, parent_created):
        descriptor, pin = self.target.path.read_bytes(), self.store.pin()
        facts = {
            "original": original,
            "original_proof": captured[1],
            "parent_created": parent_created,
            "worker_alive": process_alive(worker),
            "native_alive": process_alive(native.owner.process),
        }
        try:
            rows = read_workers(self.target, "timers")
            facts.update(current=rows[:2], row_count=len(rows))
            if rows:
                facts["current_proof"] = _worker_state(self.target, captured[0])
        finally:
            with suppress(Exception):
                assert len(json.dumps(facts).encode()) <= DIAGNOSTIC_LIMIT
                self.report["worker_observation"] = facts
                atomic_json(self.out / "controller.json", self.report)
        assert type(facts["worker_alive"]) is bool and facts["native_alive"] is False
        data = read_registration(self.target)
        assert data["agent_id"] == native.owner.agent_id and data["harness"] == native.harness
        assert data[native.harness]["session_id"] == native.session_id
        assert dict(native.endpoints) == {
            **action_endpoints(data[native.harness]),
            **{f"tmux_{key}": value for key, value in data.get("tmux", {}).items()},
        }
        assert _resource_owner(captured[1]["owner"]) == native.owner
        assert self.target.path.read_bytes() == descriptor and self.store.pin() == pin
        if parent_created:
            assert facts["worker_alive"] is False and rows == [], "restored worker survived parent"
            return "parent_restored"
        assert len(rows) <= 1 and all(
            {key: value for key, value in row.items() if key != "status"}
            == {key: value for key, value in original.items() if key != "status"}
            for row in rows
        ), "captured fixture worker record changed"
        assert rows or facts["worker_alive"] is False
        if rows:
            proof = facts["current_proof"]
            assert rows[0]["status"] == ("running" if facts["worker_alive"] else "stale")
            assert proof["state"] in {"running", "closed"}
            assert {key: value for key, value in proof.items() if key != "state"} == {
                key: value for key, value in captured[1].items() if key != "state"
            }
        assert self.target.path.read_bytes() == descriptor and self.store.pin() == pin
        assert stop_captured_workers(self.target, [captured], 15) == [original["id"]]
        assert process_alive(worker) is False and read_workers(self.target, "timers") == []
        assert self.target.path.read_bytes() == descriptor and self.store.pin() == pin
        return "external_fixture"

    def verify_postexit_history(self, client, native, after, baseline, prior, wanted, call_id):
        with suppress(Exception):
            facts = {
                "prior": [event_record(event) for event in prior],
                "after": [event_record(event) for event in after.events],
                "native": asdict(native),
                "source": asdict(after.source) if after.source else None,
                "losses": [asdict(loss) for loss in after.losses],
                "prior_losses": [asdict(loss) for loss in baseline.losses],
            }
            encoded = json.dumps(facts, default=str)
            assert len(encoded.encode()) <= DIAGNOSTIC_LIMIT
            self.report["postexit_history"] = json.loads(encoded)
            atomic_json(self.out / "controller.json", self.report)
        try:
            assert known_pairs(after.events) == wanted, "postexit canonical conversation incomplete"
            assert after.events[: len(prior)] == prior
            addition = after.events[len(prior) :]
            calls = [event for event in addition if event.kind == EventKind.TOOL_CALL]
            results = [event for event in addition if event.kind == EventKind.TOOL_RESULT]
            calls = [event for event in calls if event.content.call_id == call_id]
            results = [event for event in results if event.content.call_id == call_id]
            assert len(calls) == len(results) == 1, "postexit current config pair missing"
            assert calls[0].content.arguments == ARGUMENTS and not results[0].content.is_error
            assert all(
                event.provenance.harness == client
                and event.provenance.session_id == native.session_id
                for event in after.events[len(prior) :]
            )
        except BaseException:
            if client == "claude":
                with suppress(Exception):
                    retain_closed_native_history(
                        native, after, baseline, native_home(self.env), self.out
                    )
            raise
        self.report.pop("postexit_history", None)
        with suppress(Exception):
            atomic_json(self.out / "controller.json", self.report)

    def trust_disposable_project(self):
        """Same exact-project prerequisite as the accepted Codex fixture."""
        root, cwd = self.workspace.root.resolve(), self.cwd.resolve()
        home = Path(self.env["HOME"]).resolve()
        assert cwd == self.workspace.work.resolve() and cwd.is_relative_to(root)
        assert home == (root / "home").resolve() and home.is_relative_to(root)
        assert "CODEX_HOME" not in self.env, "unexpected fixture profile override"
        path = home / ".codex/config.toml"
        assert path.resolve().is_relative_to(root) and not path.is_symlink()
        original = path.read_text()
        data = tomllib.loads(original)
        projects = data.get("projects", {})
        assert isinstance(projects, dict)
        selected = projects.get(str(cwd))
        if selected is not None:
            assert isinstance(selected, dict) and selected.get("trust_level") == "trusted", (
                "explicit project decision must remain"
            )
        else:
            path.write_text(
                original
                + "\n[projects."
                + json.dumps(str(cwd), ensure_ascii=False)
                + ']\ntrust_level = "trusted"\n'
            )
        self.report["fixture_exact_project_trust"] = True

    def run(self):
        for client in ORDER:
            self.cli("config", "--harness", client)
        path = self.cwd / ".claude/settings.json"
        settings = json.loads(path.read_text())
        settings.update(enabledMcpjsonServers=[NAME], disabledMcpjsonServers=["git-harness"])
        settings["permissions"] = {"allow": ["mcp__git-harness-tools__config"]}
        path.write_text(json.dumps(settings))
        path = self.cwd / ".codex/config.toml"
        path.write_text(
            path.read_text()
            + '\n[mcp_servers.git-harness-tools.tools.config]\napproval_mode="approve"\n'
        )
        selected = tomllib.loads(path.read_text())["mcp_servers"][NAME]
        assert (
            not {"required", "startup_readiness", "enabled", "disabled_tools", "enabled_tools"}
            & selected.keys()
        )
        self.trust_disposable_project()
        prior, predecessor = (), None
        timer_definition = previous_worker = previous_native = previous_worker_id = None
        for phase, client in enumerate(ORDER):
            self.report.pop("completion_observation", None)
            row = {"harness": client, "stage": "starting"}
            self.report["phases"].append(row)
            self.view, self.responses = self.pane, set()
            self.pane.start(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    "-m",
                    "git_harness",
                    "run",
                    *(["--verbose"] if client == "codex" else []),
                    "--target",
                    str(self.cwd),
                    "--harness",
                    client,
                ],
                self.cwd,
            )
            actions, seen = [], {}
            self.progress("registration-wait")
            native = self.wait(
                client, actions, seen, lambda frame, client=client: self.current(client)
            )
            stable_runtime(previous_native, native)
            visible = visible_owner(
                native,
                self.pane,
                self.manifest["clients"][client]["executable"],
                self.target,
                self.visible_selection,
            )
            if predecessor:
                assert process_alive(predecessor.owner.process) is False
                assert TmuxTransport()._pane(predecessor, 15) is None
                assert visible.owner.process != predecessor.owner.process
            row.update(
                actual_visible_owner=True,
                backend_is_distinct=visible.owner != native.owner,
                predecessor_not_reused=True,
            )
            self.server.state.begin(phase, native.session_id)
            snapshot = self.store.snapshot()
            assert snapshot.events == prior
            if phase:
                identity = import_metadata(read_registration(self.target)[client])["imports"][
                    native.session_id
                ]
                assert identity["canonical"] == [event.event_id for event in prior]
                assert identity["native"]
            if phase == 0:
                self.cli(
                    "timer",
                    "--target",
                    str(self.cwd),
                    "--every",
                    "1h",
                    "--check-interval",
                    "1h",
                    "--name",
                    SAVED_TIMER,
                    "--save",
                    "--background",
                )
                timer_definition = read_registration(self.target)["triggers"]["timers"][SAVED_TIMER]
            worker = self.wait(
                client,
                actions,
                seen,
                lambda frame, native=native, definition=timer_definition: saved_timer_execution(
                    self.target, native, definition
                ),
            )
            original_worker, worker_handle = self.capture_saved_worker(
                native, worker, timer_definition, phase > 0, previous_worker_id
            )
            if previous_worker is not None:
                assert worker != previous_worker and process_alive(previous_worker) is False
                with suppress(GitHarnessError):
                    stop_workers(
                        self.target,
                        15,
                        expected_owner=previous_native.owner,
                        session_id=previous_native.session_id,
                    )
                assert process_alive(worker) is True
                assert saved_timer_execution(self.target, native, timer_definition) == worker
            self.enter(client, actions, seen, USERS[INDICES[phase]])
            self.progress("tool-and-history-wait")
            wanted = [("user", USERS[1]), ("assistant", REPLIES[1])]
            if phase:
                wanted += [("user", USERS[0]), ("assistant", REPLIES[0])]

            def completed(frame, client=client, native=native, phase=phase):
                result = self.server.state.results[phase]
                facts = {
                    "tool_result": result if type(result) is bool else None,
                    "reply_visible": None,
                    "receiving_idle": None,
                }
                with suppress(Exception):
                    self.report["completion_observation"] = facts
                if not result:
                    return result
                reply = REPLIES[INDICES[phase]] in frame
                facts["reply_visible"] = reply
                if not reply:
                    return reply
                idle = self.receiving_idle(native)
                facts["receiving_idle"] = idle if type(idle) is bool else None
                return idle

            self.wait(client, actions, seen, completed)
            assert self.server.state.results[phase] and not (self.cwd / "tool-preview").exists()
            self.progress("normal-close")
            self.close_normally(client, actions, seen)
            assert process_alive(native.owner.process) is False
            assert process_alive(visible.owner.process) is False
            assert (
                read_registration(self.target)["triggers"]["timers"][SAVED_TIMER]
                == timer_definition
            )
            after = self.store.snapshot()
            # Normal managed exit checkpoints the Native AFTER its child exits.
            # Live last-prompt selection can lag a completed tool/reply chain.
            self.verify_postexit_history(
                client, native, after, snapshot, prior, wanted, self.server.state.call_ids[phase]
            )
            row["worker_cleanup"] = self.finish_saved_worker(
                native, worker, original_worker, worker_handle, phase > 0
            )
            prior, predecessor = after.events, visible
            previous_worker, previous_native = worker, native
            previous_worker_id = original_worker["id"]
            row.update(
                stage="closed",
                foreground_exit=0,
                native_owner_gone=True,
                visible_owner_gone=True,
                worker_gone=True,
                canonical_prefix_preserved=True,
                actual_tool_preview=True,
            )
            self.progress("closed")
        self.cli("timer", "--target", str(self.cwd), "--remove", SAVED_TIMER)
        assert not read_registration(self.target).get("triggers", {}).get("timers")
        assert read_workers(self.target, "timers") == []
        self.server.assert_clean()
        self.report.update(
            result="passed",
            mock_main=self.server.state.main,
            tool_exposed=self.server.state.exposed,
            actual_results=self.server.state.results,
            native_search=self.server.state.searched,
            fixture_approval="named tools in disposable project",
            consent_menu_coverage=False,
            generated_startup_defaults=True,
            real_native_tmux=True,
            saved_timer_restored=True,
            saved_timer_removed=True,
            stable_logical_id=True,
            native_association_changed=True,
            stale_worker_cleanup_refused=True,
        )


def capture_failure(case, error):
    """Reuse actual owned child metadata before pane/profile cleanup."""
    case.report.update(
        result="failed", error_type=type(error).__name__, traceback=traceback.format_exc()
    )
    case.report.pop("retained_target_diagnostics_unattributed", None)
    phases = case.report.get("phases", [])
    if phases and phases[-1]["harness"] == "claude":
        owned_startup_failed(case.target, case.report)
        # Existing selected-owner metadata observer; no system-wide enumeration.
        with suppress(Exception):
            snapshot = object.__new__(Scenario)
            snapshot.target, snapshot.output = case.target, case.out
            snapshot.home, snapshot.state = native_home(case.env), case.report
            snapshot.started, snapshot.known = time.monotonic(), {}
            snapshot.pane, snapshot.previous = case.pane.pid, None
            root = psutil.Process(case.pane.pid)
            if root.create_time() != case.pane.birth:
                raise ValueError("owned pane foreground identity changed")
            for process in [root, *root.children(recursive=True)]:
                with suppress(psutil.NoSuchProcess):
                    snapshot.track(process.pid, process.create_time())
            snapshot.capture_metadata(time.monotonic() + 0.5, startup=True)
    elif phases and phases[-1]["harness"] == "codex":
        from tests.support.codex_progress import exported_close_details

        with suppress(Exception):
            case.report["retained_target_diagnostics_unattributed"] = {
                "target_a": exported_close_details(case.target.path.parent / "diagnostics.log")
            }


def main():
    root, out, manifest = map(Path, sys.argv[1:4])
    out.mkdir(parents=True)
    server = OfflineProvider((), 4 * 1024**2, 7)  # One actual default-Claude search, at most.
    server.RequestHandlerClass = SwitchHandler
    case = None
    primary = None
    try:
        with running_provider(server):
            case = Switch(root, out, json.loads(manifest.read_text()), server)
            try:
                case.run()
            except BaseException as error:
                primary = error
                capture_failure(case, error)
                (out / "provider-requests.json").write_text(json.dumps(server.requests))
                raise
    except BaseException as error:
        if primary is None:
            primary = error
            if case is not None:
                with suppress(Exception):
                    case.report.update(result="failed", error_type=type(error).__name__)
        raise primary from primary.__cause__
    finally:
        if case is not None:
            with suppress(Exception):
                case.capture_report()
            try:
                case.pane.dispose()
            except Exception as error:
                case.report["cleanup_failed"] = type(error).__name__
                if primary is None:
                    primary = error
                    raise
            finally:
                if primary is None:
                    case.capture_report()
                else:
                    with suppress(Exception):
                        case.capture_report()


if __name__ == "__main__":
    main()
