"""One Claude-owned MCP child, serialized loopback ingress, no cleanup on MCP EOF."""

import sys
import threading
import uuid
from contextlib import suppress
from contextvars import copy_context
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import TCPServer

import psutil

from ...defaults import DEFAULTS
from ...diagnostics import warning_scope
from ...runtime import Budget
from ...validation import duration
from . import channel, channel_binding, channel_wire
from .history import _dump, _json


class Ingress(HTTPServer):
    allow_reuse_address = False
    request_queue_size = 1

    def server_bind(self):
        TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]

    def __init__(self, wire):
        super().__init__(("127.0.0.1", 0), Handler)
        self.timeout = 0.1
        self.wire = wire
        self.binding = self.native = None
        child = psutil.Process()
        self.path = (
            f"/claude-channel/v1/{child.pid}/{child.create_time().hex()}/" + uuid.uuid4().hex
        )
        self.url = f"http://127.0.0.1:{self.server_port}{self.path}"

    def dispatch(self, operation, body, timeout):
        from dataclasses import asdict

        budget = Budget(timeout)
        native, binding = self.native, self.binding
        if (
            native is None
            or binding is None
            or not self.wire.ready.is_set()
            or body.get("owner") != asdict(native.owner)
            or body.get("session_id") != native.session_id
            or body.get("target") != str(binding.target.path)
        ):
            return "unavailable"
        try:
            state = channel_binding.current(binding, native, self.url, budget.remaining())
            if operation == "probe":
                return state.status
            # Busy queuing is not accepted by source/portable evidence.
            text = body.get("message")
            if (
                state.status != "idle"
                or not isinstance(text, str)
                or not text.strip()
                or "\0" in text
            ):
                return "unavailable"
            # Encoding/size errors are definite before any stdout write.
            channel_wire.frame(
                {
                    "jsonrpc": "2.0",
                    "method": "notifications/claude/channel",
                    "params": {"content": text},
                }
            )
            if (
                channel_binding.current(binding, native, self.url, budget.remaining()).status
                != "idle"
            ):
                return "unavailable"
        except channel.ERRORS:
            return "unavailable"
        with suppress(channel.ERRORS):
            self.wire.channel(text, budget.remaining())
        return "uncertain"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def handle(self):
        timeout = duration(DEFAULTS.timeout)
        self.request.settimeout(timeout)
        with (
            channel.connection_deadline(self.request, timeout),
            suppress(OSError, ValueError, TypeError),
        ):
            super().handle()

    def do_POST(self):
        timeout = duration(DEFAULTS.timeout)
        budget = Budget(timeout)
        status = "unavailable"
        try:
            operation = self.path.removeprefix(self.server.path + "/")
            length = self.headers.get("Content-Length", "")
            if (
                self.path != self.server.path + "/" + operation
                or operation not in {"probe", "send"}
                or self.headers.get("Transfer-Encoding") is not None
                or self.headers.get_content_type() != "application/json"
                or not length.isascii()
                or not length.isdecimal()
                or not 0 < int(length) <= channel_wire.LIMIT
            ):
                raise ValueError("Claude channel request is invalid")
            raw = self.rfile.read(int(length))
            if len(raw) != int(length):
                raise ValueError("Claude channel request is incomplete")
            body = _json(raw)
            if not isinstance(body, dict):
                raise ValueError("Claude channel request must be an object")
            # A dispatch exception cannot establish that no channel write occurred.
            status = "uncertain"
            status = self.server.dispatch(operation, body, budget.remaining())
        except channel.ERRORS:
            pass
        raw = _dump({"status": status}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)
        self.close_connection = True


def serve(wire, stopped):
    """Wait for normal handshake/publication; no registration adoption after SID change."""
    timeout = duration(DEFAULTS.timeout)
    budget = Budget(2 * timeout)
    startup_deadline = budget.deadline + timeout
    phase, site = 1, 1
    last_callback = last_error = None
    try:
        while True:
            site = 1
            remaining = budget.remaining()
            site = 2
            if wire.ready.wait(min(0.1, remaining)):
                break
            if stopped.is_set():
                return
        if stopped.is_set():
            return
        phase, site = 2, 3
        budget.remaining()  # Readiness must still be inside its overall cap.
        budget = Budget(timeout)
        budget.deadline = min(budget.deadline, startup_deadline)
        from .. import HARNESSES

        site = 4
        with Ingress(wire) as server:
            binding = None
            phase = 3
            while not stopped.is_set() and binding is None:
                site = 5
                try:
                    binding = channel_binding.capture(budget.remaining())
                except channel.metadata.MetadataUnknown as error:
                    last_callback, last_error = 1, error
                    # MCP initialization can precede Native's PID publication.
                    site = 6
                    stopped.wait(min(0.1, budget.remaining()))
            if binding is None:
                return
            server.binding = binding
            phase = 4
            while not stopped.is_set():
                site = 7
                callback = False
                try:
                    arguments = (binding, server.url, HARNESSES["claude"], HARNESSES)
                    remaining = budget.remaining()
                    callback = True
                    server.native = channel_binding.publish(*arguments, remaining)
                    break
                except channel.ERRORS as error:
                    if callback:
                        last_callback, last_error = 2, error
                    site = 8
                    budget.remaining()
                    stopped.wait(min(0.1, budget.remaining()))
            phase, site = 5, 9
            while not stopped.is_set():
                server.handle_request()
    except channel.ERRORS as error:
        if not stopped.is_set():
            wire.failed = True
            print("git-harness: Claude channel parent/publication is unverified", file=sys.stderr)
            with suppress(Exception):
                _failure(error, phase, site, last_callback, last_error)
    finally:
        stopped.set()


def _failure_type(error):
    if error is None:
        return None
    for code, kinds in enumerate(
        (
            channel.metadata.MetadataUnknown,
            channel.supervisor.OwnedUnknown,
            channel.GitHarnessError,
            psutil.Error,
            OSError,
            (ValueError, TypeError, KeyError),
            (RuntimeError, channel.http.client.HTTPException),
        ),
        1,
    ):
        if isinstance(error, kinds):
            return code
    return 8


def _failure_details(error):
    """Closed code and deepest known owned frame, from the existing error only."""
    values = dict(code=None, file=None, line=None, frames=None)
    with suppress(Exception):
        code = error.code if isinstance(error, channel.GitHarnessError) else None
        if type(code) is str:
            values["code"] = {
                "uncertain_owner": 1,
                "history_conflict": 2,
                "invalid_environment": 3,
                "invalid_registration": 4,
            }.get(code)
        files = {
            ("git_harness", "runtime.py"): 1,
            ("git_harness", "history.py"): 2,
            ("git_harness", "harnesses", "claude", "history.py"): 3,
            ("git_harness", "harnesses", "claude", "read_context.py"): 4,
            ("git_harness", "harnesses", "claude", "storage.py"): 5,
            ("git_harness", "harnesses", "claude", "launch.py"): 6,
            ("git_harness", "defaults.py"): 7,
            ("git_harness", "session.py"): 8,
            ("git_harness", "harnesses", "claude", "channel_binding.py"): 9,
            ("git_harness", "harnesses", "claude", "channel_server.py"): 10,
            ("git_harness", "validation.py"): 11,
            ("git_harness", "harnesses", "claude", "metadata.py"): 12,
        }
        frame = error.__traceback__
        frames = []
        valid = True
        for _ in range(64):
            if frame is None:
                break
            parts = Path(frame.tb_frame.f_code.co_filename).parts
            for suffix, number in files.items():
                if parts[-len(suffix) :] == suffix:
                    values["file"], values["line"] = (
                        (number, frame.tb_lineno)
                        if 1 <= frame.tb_lineno <= 1_000_000
                        else (None, None)
                    )
                    if values["line"] is None:
                        valid = False
                    else:
                        frames.append([number, frame.tb_lineno])
            frame = frame.tb_next
        if frame is not None:
            values["file"] = values["line"] = None
        elif valid:
            values["frames"] = frames
    return values


def _failure(error, phase, site, last_callback=None, last_error=None):
    """One closed private stderr tag, never MCP output or session authority."""
    previous = (
        _failure_details(last_error)
        if isinstance(last_error, channel.metadata.MetadataUnknown)
        else {}
    )
    print(
        "git-harness: Claude channel failure "
        + _dump(
            dict(
                phase=phase,
                type=_failure_type(error),
                site=site,
                last_callback=last_callback,
                last_type=_failure_type(last_error),
                last_file=previous.get("file"),
                last_line=previous.get("line"),
                **_failure_details(error),
            )
        ),
        file=sys.stderr,
    )


@warning_scope(new=True)
def main():
    stopped = threading.Event()
    selected = channel_binding.parent_opted_in()
    wire = channel_wire.Wire(channel_wire.Output(sys.stdout.fileno()), channel_enabled=selected)
    thread = None
    if selected:
        thread = threading.Thread(
            target=copy_context().run, args=(serve, wire, stopped), name="claude-channel-ingress"
        )
        thread.start()
    code = 0
    try:
        channel_wire.consume(sys.stdin.fileno(), wire, stopped, duration(DEFAULTS.timeout))
    except channel.ERRORS as error:
        print("git-harness: Claude MCP transport closed or invalid", file=sys.stderr)
        with suppress(Exception):
            _failure(error, 6, 10)
        code = 1
    finally:
        stopped.set()
        # EOF only closes this child's ingress. Cleanup belongs to the original
        # owned helper or a separately verified direct Native SessionEnd pair.
        if thread is not None:
            thread.join(timeout=duration(DEFAULTS.timeout) + 1)
            if thread.is_alive():
                code = 1
        if wire.failed:
            code = 1
    return code


if __name__ == "__main__":
    raise SystemExit(main())
