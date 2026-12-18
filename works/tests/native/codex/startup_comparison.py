"""TASK059 only: two sequential private views; no replacement/offline queue target."""

import hashlib
import json
import os
import pty
import re
import socket
import struct
import sys
import time
from dataclasses import asdict
from pathlib import Path

import psutil

from tests.native.claude.channel_controller import Renderer


def run(g):
    assert os.environ.get("GIT_HARNESS_TASK059_COMPARISON") == "1"
    assert sys.platform == "linux" and Path("/.dockerenv").is_file()
    View, out, home, work = g["View"], g["OUT"], g["HOME"], g["WORK"]
    report = g["report"]
    report.update(
        research="TASK059",
        native_views_limit=2,
        native_turn_limit=5,
        timing_threshold=None,
        ordering=[],
        observer_rpc_methods=[],
    )
    api, identity, alive = g["api"], g["identity"], g["process_alive"]
    client = g["CLIENT"]
    original_request = api.Client._request

    def request(peer, method, params):
        report["observer_rpc_methods"].append(method)
        return original_request(peer, method, params)

    api.Client._request = request  # Test process only; delegates unchanged arguments/checks.

    def stamp(mode, event, **facts):
        report["ordering"].append(
            dict(
                mode=mode,
                event=event,
                monotonic_ns=time.monotonic_ns(),
                wall_ns=time.time_ns(),
                **facts,
            )
        )
        (out / "comparison-order.json").write_text(json.dumps(report["ordering"], indent=2))

    def monitor(view, mode):
        renderer = Renderer(dict(os.environ))
        old = view.pump
        state = {"offset": 0, "working": None, "phase": "idle", "marker": None}

        def pump():
            old()
            raw = bytes(view.transcript[state["offset"] :])
            state["offset"] = len(view.transcript)
            if raw:
                renderer.feed(raw)
            screen = renderer.capture()
            if state["phase"] == "submitted" and state["working"] is None:
                visible = re.search(r"\bWorking\b", screen) is not None
                if not visible:
                    state["absence_observed"] = True
                elif state["absence_observed"]:
                    stamp(
                        mode,
                        "first_observed_Working",
                        marker=state["marker"],
                        phase=state["phase"],
                        baseline_Working=state["baseline_working"],
                        observed_transition=True,
                    )
                    state["working"] = True

        view.pump = pump
        return renderer, state

    def pending_frames(view, mode, marker, state):
        pending = out / f"comparison-{marker}-pending.json"
        release = out / f"comparison-{marker}-release"
        first_write = out / f"comparison-{marker}-first-write.json"
        view.wait(pending.exists)
        request = json.loads(pending.read_text())
        assert request["marker"] == marker and not release.exists() and not first_write.exists()
        stamp(mode, "actual_HTTP_pending", marker=marker, provider=request)
        budget = g["Budget"](g["remaining"]())
        frames, previous = [], None
        while True:
            view.pump()
            screen = renderer.capture()
            assert not release.exists() and not first_write.exists()
            if screen != previous:
                destination = out / f"comparison-{marker}-pending-{len(frames):04d}.txt"
                destination.write_text(screen)
                frame = dict(
                    marker=marker,
                    screen_file=destination.name,
                    screen_sha256=hashlib.sha256(screen.encode()).hexdigest(),
                    transcript_bytes=len(view.transcript),
                    Working_observed=state["working"],
                )
                stamp(mode, "terminal_frame_while_HTTP_pending", **frame)
                frames.append(frame)
                previous = screen
            # Existing action budget bounds collection only.
            # No Working requirement or elapsed-time PASS.
            if state["working"] is True or time.monotonic() >= budget.deadline:
                break
            assert view.status is None, "TUI exited while mock response pending"
        assert frames
        stamp(
            mode,
            "pending_capture_acknowledged",
            marker=marker,
            frames=len(frames),
            Working_visibility="observed_transition" if state["working"] is True else "UNKNOWN",
        )
        stamp(mode, "response_release_intent", marker=marker)
        release.touch(exist_ok=False)
        view.wait(first_write.exists)
        stamp(mode, "first_server_response_write", **json.loads(first_write.read_text()))

    def finite_wait(view):
        original = view.wait

        def wait(predicate):
            budget = g["Budget"](g["remaining"]())

            def observe():
                budget.remaining()  # Existing collection limit; never a performance verdict.
                return predicate()

            return original(observe)

        view.wait = wait

    def composer(view, mode, *, require_startup_consent=False, screen=None):
        if screen is None:
            screen = renderer.capture()
        compact = "".join(screen.split())
        if require_startup_consent and not (
            view.state.get("normal_fixture_startup_hook_consent") and view.trust_confirmed
        ):
            return False
        # Current screen only: an earlier composer can remain behind a later permission dialog.
        if any(
            token in compact.lower() for token in ("trustallandcontinue", "hooksareneworchanged")
        ):
            return False
        if "?forshortcuts" not in compact:
            return False
        destination = out / f"comparison-{mode}-first-composer.txt"
        destination.write_text(screen)
        stamp(
            mode,
            "first_visible_composer",
            screen_file=destination.name,
            screen_sha256=hashlib.sha256(screen.encode()).hexdigest(),
            transcript_bytes=len(view.transcript),
        )
        return True

    def submit_turn(view, mode, marker, state):
        state.update(working=None, phase="pre-submit", marker=marker)
        before = g["request_count"]()
        stamp(mode, "paste", marker=marker)
        os.write(view.master, marker.encode())
        view.wait(lambda: marker in renderer.capture())
        baseline = re.search(r"\bWorking\b", renderer.capture()) is not None
        state.update(baseline_working=baseline, absence_observed=not baseline)
        stamp(mode, "pre_submit_baseline", marker=marker, Working_visible=baseline)
        stamp(mode, "separate_Enter", marker=marker)
        os.write(view.master, b"\r")
        state["phase"] = "submitted"
        return before, baseline

    def finish_turn(view, mode, marker, state, before, baseline, *, captured=False):
        if not captured:
            pending_frames(view, mode, marker, state)
        view.wait(lambda: complete(view, marker, mode))
        state["phase"] = "completed"
        stamp(
            mode,
            "completed_native_history",
            marker=marker,
            main_requests=g["request_count"]() - before,
            Working_observed=state["working"],
            Working_visibility=(
                "observed_transition"
                if state["working"] is True
                else "unknown_stale_baseline"
                if baseline and not state["absence_observed"]
                else "unknown_not_observed_before_completion"
            ),
        )
        assert g["request_count"]() == before + 1

    def text_turn(view, mode, marker, state):
        before, baseline = submit_turn(view, mode, marker, state)
        finish_turn(view, mode, marker, state, before, baseline)

    def complete(view, marker, mode):
        if mode == "managed":
            return g["completed"](view, [marker])
        result = g["ADAPTER"].read_history(g["ReadHistoryRequest"](view.native, g["remaining"]()))
        users = [
            e
            for e in result.events
            if e.kind == g["EventKind"].MESSAGE
            and e.role == g["Role"].USER
            and e.content.text == marker
        ]
        replies = [
            e
            for e in result.events
            if e.kind == g["EventKind"].MESSAGE
            and e.role == g["Role"].ASSISTANT
            and e.content.text == g["REPLIES"][marker]
        ]
        assert all(e.provenance.session_id == view.native.session_id for e in users + replies)
        with api.Client(endpoint, daemon, home, g["remaining"]()) as peer:
            row = peer.thread(view.native.session_id, work)
            pending = peer._request("thread/queue/list", {"threadId": view.native.session_id})
        return len(users) == len(replies) == 1 and row.status == "idle" and pending["data"] == []

    ordinary = None
    renderer = None
    state = None
    daemon = None
    try:
        first = {}

        def early_managed(view):
            nonlocal renderer, state
            finite_wait(view)
            startup_budget = g["Budget"](g["remaining"]())
            renderer, state = monitor(view, "managed")
            base_pump = view.pump
            armed = True
            display_sampled = False

            def pump():
                nonlocal armed, display_sampled
                if armed:
                    startup_budget.remaining()  # Bound collection before required consent/composer.
                base_pump()
                if not armed:
                    return
                screen = renderer.capture()
                if not display_sampled and "?forshortcuts" in "".join(screen.split()):
                    display_sampled = True
                    destination = out / "comparison-managed-initial-composer.txt"
                    destination.write_text(screen)
                    stamp(
                        "managed",
                        "initial_composer_sample",
                        screen_file=destination.name,
                        screen_sha256=hashlib.sha256(screen.encode()).hexdigest(),
                        transcript_bytes=len(view.transcript),
                        required_consent_seen=bool(
                            view.state.get("normal_fixture_startup_hook_consent")
                        ),
                        normal_consent_Enter_sent=view.trust_confirmed,
                        scope="sample only, not input readiness or Native paint time",
                    )
                if composer(view, "managed", require_startup_consent=True, screen=screen):
                    armed = False
                    view.review_fixture_hooks()  # Normal private consent before model input.
                    first["turn"] = submit_turn(view, "managed", "TASK011_CORE_IDLE", state)
                    view.state["comparison_first_submitted"] = True
                    pending_frames(view, "managed", "TASK011_CORE_IDLE", state)
                    view.pump = base_pump

            view.pump = pump

        managed = View(
            g["Target"](work / "comparison-managed.json", work),
            "comparison-managed",
            comparison=early_managed,
        )
        stamp("managed", "registered_after_first_Enter", sid=managed.native.session_id)
        assert (
            json.loads((out / "comparison-TASK011_CORE_IDLE-pending.json").read_text())["sid"]
            == managed.native.session_id
        )
        stamp(
            "managed",
            "first_request_identity_validated_after_Enter",
            sid=managed.native.session_id,
            marker="TASK011_CORE_IDLE",
        )
        finish_turn(managed, "managed", "TASK011_CORE_IDLE", state, *first["turn"], captured=True)
        text_turn(managed, "managed", "TASK011_CORE_UNCERTAIN", state)
        managed.finish()
        renderer.close()
        renderer = None
        stamp("managed", "normal_exit")

        # The same private config file is used. No -c/--profile/--no-daemon override.
        ordinary = object.__new__(View)
        ordinary.target = g["Target"](work / "comparison-ordinary-unused.json", work)
        ordinary.name, ordinary.cwd = "comparison-ordinary", work
        ordinary.transcript, ordinary.status, ordinary.proof = bytearray(), None, None
        ordinary.trust_seen = ordinary.trust_selected = None
        ordinary.trust_confirmed = False
        ordinary.state = {"name": ordinary.name, "mode": "ordinary-default-daemon"}
        report["views"].append(ordinary.state)
        ordinary.pid, ordinary.master = pty.fork()
        if ordinary.pid == 0:
            os.execve(str(client), [str(client)], dict(os.environ))
        ordinary.core = identity(ordinary.pid)
        ordinary.tui = ordinary.core
        g["active"] = ordinary
        report["known_native"].append(asdict(ordinary.core))
        base_wait = ordinary.wait

        def observed_wait(predicate):
            budget = g["Budget"](g["remaining"]())

            def observe():
                # Existing finite action budget is a collection limit, not a responsiveness claim.
                budget.remaining()
                if any(
                    marker in ordinary.transcript.lower()
                    for marker in (
                        b"hook failed",
                        b"hook exited with code",
                        b"codex hook registration refused",
                    )
                ):
                    report["ordinary_boundary"] = "native lifecycle hook refusal observed"
                    raise RuntimeError(report["ordinary_boundary"])
                return predicate()

            return base_wait(observe)

        ordinary.wait = observed_wait
        g["fcntl"].ioctl(
            ordinary.master, g["termios"].TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0)
        )
        renderer, state = monitor(ordinary, "ordinary")
        # Drop only our prior fixture-selection record; never registration/proof/native state.
        (out / "selected-root.json").unlink()
        stamp("ordinary", "private_TUI_spawned", tui=asdict(ordinary.core))
        ordinary.wait(lambda: composer(ordinary, "ordinary"))
        first_turn = submit_turn(ordinary, "ordinary", "TASK011_CORE_RESUME", state)
        pending_frames(ordinary, "ordinary", "TASK011_CORE_RESUME", state)
        endpoint = home / "app-server-control/app-server-control.sock"
        # No socket-only authority: derive OS peer, exact home/binary, then unique loaded root.
        ordinary.wait(lambda: endpoint.exists())
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.connect(str(endpoint))
            pid, uid, _ = api._peer(connection)
        assert uid == os.getuid()
        daemon = identity(pid)
        process = psutil.Process(pid)
        assert process.environ().get("CODEX_HOME") == str(home)
        assert (
            hashlib.sha256(Path(process.exe()).read_bytes()).digest()
            == hashlib.sha256(client.read_bytes()).digest()
        )
        report["known_native"].append(asdict(daemon))

        def root():
            assert alive(ordinary.core) is True and alive(daemon) is True
            with api.Client(endpoint, daemon, home, g["remaining"]()) as peer:
                return g["owned"].root(peer, work)

        ordinary.wait(lambda: root() is not None)
        row = root()
        assert row is not None and row.path is not None
        ordinary.native = g["owned"].native(row, endpoint, daemon, home)
        ordinary.path, ordinary.owner = row.path, ordinary.native.owner
        stamp(
            "ordinary",
            "unique_loaded_root",
            sid=row.session_id,
            backend=asdict(daemon),
            tui=asdict(ordinary.core),
            scope="fresh private profile; one TUI; no switch commands",
        )
        (out / "selected-root.json").write_text(
            json.dumps(
                {"sid": row.session_id, "cwd": str(work), "target": str(ordinary.target.path)}
            )
        )
        # Ordinary hooks may refuse this broader native mode; retain rather than erase that fact.
        assert (
            json.loads((out / "comparison-TASK011_CORE_RESUME-pending.json").read_text())["sid"]
            == ordinary.native.session_id
        )
        stamp(
            "ordinary",
            "first_request_identity_validated_after_Enter",
            sid=ordinary.native.session_id,
            marker="TASK011_CORE_RESUME",
        )
        finish_turn(ordinary, "ordinary", "TASK011_CORE_RESUME", state, *first_turn, captured=True)
        text_turn(ordinary, "ordinary", "TASK011_CORE_IMPORTED", state)
        before = g["request_count"]()
        assert root().session_id == row.session_id
        queue_baseline = re.search(r"\bWorking\b", renderer.capture()) is not None
        state.update(
            working=None,
            phase="queue-pending",
            marker="TASK011_CORE_QUEUED",
            baseline_working=queue_baseline,
            absence_observed=not queue_baseline,
        )
        stamp(
            "ordinary", "pre_queue_baseline", marker=state["marker"], Working_visible=queue_baseline
        )
        stamp("ordinary", "native_queue_once", sid=row.session_id)
        result = g["subprocess"].run(
            [str(client), "queue", "--thread", row.session_id, "--message", "TASK011_CORE_QUEUED"],
            cwd=work,
            env=dict(os.environ),
            capture_output=True,
        )
        (out / "native-queue.stdout").write_bytes(result.stdout)
        (out / "native-queue.stderr").write_bytes(result.stderr)
        ordinary.state["queue_exit"] = result.returncode
        stamp("ordinary", "native_queue_command_return", exit=result.returncode, sid=row.session_id)
        # Never repeat an uncertain operation, resume, or create an embedded replacement.
        assert result.returncode == 0 and root().session_id == row.session_id
        state["phase"] = "submitted"
        pending_frames(ordinary, "ordinary", "TASK011_CORE_QUEUED", state)
        ordinary.wait(lambda: complete(ordinary, "TASK011_CORE_QUEUED", "ordinary"))
        ordinary.wait(lambda: "TASK011_CORE_QUEUED_REPLY" in renderer.capture())
        assert g["request_count"]() == before + 1
        state["phase"] = "completed"
        stamp(
            "ordinary",
            "queue_consumed_same_TUI",
            sid=row.session_id,
            marker=state["marker"],
            Working_observed=state["working"],
            Working_visibility="observed_transition" if state["working"] is True else "UNKNOWN",
        )
        mark = len(ordinary.transcript)
        os.write(ordinary.master, b"/quit")
        ordinary.wait(lambda: b"/quit" in ordinary.transcript[mark:])
        stamp("ordinary", "quit_separate_Enter")
        os.write(ordinary.master, b"\r")
        ordinary.wait(lambda: ordinary.status is not None)
        ordinary.state["exit"] = os.waitstatus_to_exitcode(ordinary.status)
        assert ordinary.state["exit"] == 0
        (out / "ordinary-terminal.bin").write_bytes(ordinary.transcript)
        os.close(ordinary.master)
        ordinary.master = -1
        g["active"] = None
        stamp("ordinary", "normal_TUI_exit")
        # Default native daemon intentionally survives its TUI. End only this captured private peer.
        assert alive(daemon) is True and process.create_time() == daemon.created_at
        process.terminate()
        report["fixture_daemon_cleanup"] = {
            "identity": asdict(daemon),
            "signal": "SIGTERM",
            "returncode": process.wait(timeout=5),
        }
        assert alive(daemon) is False
        report["result"] = "passed"
        report["visibility_limits"] = [
            "Working is first renderer observation, not exact native draw time.",
            "RPC inventory covers this observer's reads, not all internal TUI RPCs.",
            "Lock acquire/release times are not exposed by the unchanged network-only audit.",
            "No original owner Enter/Working clock is reconstructed.",
            "Native shared daemon may outlive its TUI; exact owned cleanup is separate.",
        ]
    finally:
        api.Client._request = original_request
        if renderer is not None:
            renderer.close()
        # The existing controller finally owns captured-process cleanup and retained exports.
        # Do not claim daemon natural exit or signal an uncaptured/shared owner process here.
