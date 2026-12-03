"""One Claude-owned MCP child, serialized loopback ingress, no cleanup on MCP EOF."""

import sys
import threading
import uuid
from contextlib import suppress
from http.server import BaseHTTPRequestHandler, HTTPServer

import psutil

from ...activation import Budget
from ...defaults import DEFAULTS
from ...validation import duration
from . import channel, channel_binding, channel_wire
from .history import _dump, _json


class Ingress(HTTPServer):
    allow_reuse_address = False
    request_queue_size = 1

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
    try:
        while not wire.ready.wait(min(0.1, budget.remaining())):
            if stopped.is_set():
                return
        if stopped.is_set():
            return
        budget.remaining()  # Readiness must still be inside its overall cap.
        budget = Budget(timeout)
        budget.deadline = min(budget.deadline, startup_deadline)
        from .. import HARNESSES

        with Ingress(wire) as server:
            binding = None
            while not stopped.is_set() and binding is None:
                try:
                    binding = channel_binding.capture(budget.remaining())
                except channel.metadata.MetadataUnknown:
                    # MCP initialization can precede Native's PID publication.
                    stopped.wait(min(0.1, budget.remaining()))
            if binding is None:
                return
            server.binding = binding
            while not stopped.is_set():
                try:
                    server.native = channel_binding.publish(
                        binding, server.url, HARNESSES["claude"], HARNESSES, budget.remaining()
                    )
                    break
                except channel.ERRORS:
                    budget.remaining()
                    stopped.wait(min(0.1, budget.remaining()))
            while not stopped.is_set():
                server.handle_request()
    except channel.ERRORS:
        if not stopped.is_set():
            wire.failed = True
            print("git-harness: Claude channel parent/publication is unverified", file=sys.stderr)
    finally:
        stopped.set()


def main():
    stopped = threading.Event()
    wire = channel_wire.Wire(channel_wire.Output(sys.stdout.fileno()))
    thread = threading.Thread(target=serve, args=(wire, stopped), name="claude-channel-ingress")
    thread.start()
    code = 0
    try:
        channel_wire.consume(sys.stdin.fileno(), wire, stopped, duration(DEFAULTS.timeout))
    except channel.ERRORS:
        print("git-harness: Claude MCP transport closed or invalid", file=sys.stderr)
        code = 1
    finally:
        stopped.set()
        # EOF only closes this child's ingress. Cleanup belongs to the original
        # owned helper or a separately verified direct Native SessionEnd pair.
        thread.join(timeout=duration(DEFAULTS.timeout) + 1)
        if thread.is_alive():
            code = 1
        if wire.failed:
            code = 1
    return code
