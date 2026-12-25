"""Private pinned native client; no public adapter/admission/lifecycle capability.

The caller must bind the actual conversation ID to this runtime independently.
Credentials come from that live configured process and never enter a descriptor.
"""

import contextlib
import http.client
import ipaddress
import json
import os
import re
import selectors
import shutil
import signal
import socket
import stat
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import psutil

from ...errors import GitHarnessError
from ...history import JSONValue
from ...processes import ProcessIdentity
from ...runtime import Budget
from ...session import NativeSession, RuntimeOwner
from .history import session_id
from .wire import bytes_field, fields, integer_field, one, text_field

SUPPORTED = sys.platform in {"linux", "darwin"}
LIMIT = 65536
_process = psutil.Process
_SERVICE = "/exa.language_server_pb.LanguageServerService/"
_MODEL_CONFIG = "GetCascadeModelConfigData"
_SEND = "SendUserCascadeMessage"
_MAX_CONFIG = 1024 * 1024


@dataclass(frozen=True)
class ConfiguredSend:
    started: bool
    confirmed: bool = False


class _CompleteLines:
    """HTTP headers/chunk framing must end with a line, not premature EOF."""

    def __init__(self, stream):
        self.stream = stream

    def readline(self, limit=-1):
        line = self.stream.readline(limit)
        if not line or not line.endswith(b"\n"):
            raise http.client.IncompleteRead(line)
        return line

    def __getattr__(self, name):
        return getattr(self.stream, name)


class _CompleteResponse(http.client.HTTPResponse):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fp = _CompleteLines(self.fp)


def _catalog_config(raw, selected):
    """Resolve only the current Native model ID; never read prior history."""
    catalog = fields(raw)
    if one(catalog, 6, 2, required=False) not in (None, b""):
        raise ValueError("native model catalog reported an error")
    matches = []
    for number, kind, value in catalog:
        if (number, kind) != (1, 2):
            continue
        entry = fields(value)
        if selected.encode("utf-8") in (
            one(entry, 21, 2, required=False),
            one(entry, 1, 2, required=False),
        ):
            matches.append(entry)
    if len(matches) != 1:
        raise ValueError("current model is missing or ambiguous")
    entry = matches[0]
    if one(entry, 4, 0, required=False) not in (None, 0):
        raise ValueError("current model is disabled")
    choice = fields(one(entry, 2, 2))
    model = one(choice, 1, 0, required=False)
    if model is None or not 0 < model < 2**31 or one(choice, 2, 0, required=False) is not None:
        raise ValueError("current native model enum is unavailable")
    # Native's status producer can emit the selected display label as model.id.
    # Resolve that exact catalog label, then use its canonical ID, never derive it.
    model_id = one(entry, 21, 2).decode("utf-8")
    if not model_id:
        raise ValueError("current native model ID is unavailable")
    return bytes_field(1, integer_field(1, model) + text_field(28, model_id))


def _unary(host, port, credential, method, payload, budget):
    """One owned Connect unary request. None body means no confirmed success."""
    if method not in {_MODEL_CONFIG, _SEND}:
        raise ValueError("unreviewed native method")
    connection = http.client.HTTPConnection(host, port, timeout=budget.remaining())
    connection.response_class = _CompleteResponse
    timer, started = None, False
    http_status, content_type = 0, None

    def unverified(error=0):
        with contextlib.suppress(OSError, ValueError):
            print(
                "git-harness: Antigravity RPC: "
                + json.dumps(
                    {
                        "phase": 1 if method == _MODEL_CONFIG else 2,
                        "status": http_status,
                        "content_type": 0
                        if content_type is None
                        else 1
                        if content_type == "application/proto"
                        else 3
                        if content_type == ""
                        else 2,
                        "error": error,
                    }
                ),
                file=sys.stderr,
            )
        return started, None

    try:
        connection.connect()
        owned_socket = connection.sock

        def expire():
            # Reuse OpenCode's total-deadline pattern: per-read socket timeouts
            # alone reset on slow header/body drips. This timer owns this socket.
            with contextlib.suppress(OSError):
                owned_socket.shutdown(socket.SHUT_RDWR)

        timer = threading.Timer(budget.remaining(), expire)
        timer.daemon = True
        timer.start()
        started = True
        connection.request(
            "POST",
            _SERVICE + method,
            body=payload,
            headers={
                "Content-Type": "application/proto",
                "Accept": "application/proto",
                "Accept-Encoding": "identity",
                "Connect-Protocol-Version": "1",
                "X-Codeium-Csrf-Token": credential,
                "Connection": "close",
            },
        )
        response = connection.getresponse()
        if (
            (http_status := response.status) != 200
            or (content_type := response.getheader("Content-Type", "").split(";", 1)[0])
            != "application/proto"
            or response.getheader("Content-Encoding", "identity") != "identity"
        ):
            return unverified()
        lengths = response.headers.get_all("Content-Length", [])
        transfers = response.headers.get_all("Transfer-Encoding", [])
        if (
            len(lengths) > 1
            or len(transfers) > 1
            or lengths
            and transfers
            or transfers
            and transfers[0].lower() != "chunked"
        ):
            return unverified()
        length = None
        if lengths:
            if not lengths[0].isascii() or not lengths[0].isdecimal():
                return unverified()
            length = int(lengths[0])
            if length > _MAX_CONFIG:
                return unverified()
        # read(amt) may return a short declared-length response without raising.
        # A validated finite Content-Length permits read() to enforce exact EOF.
        # Chunked/close-delimited bodies remain bounded and deadline-controlled.
        body = response.read() if length is not None else response.read(_MAX_CONFIG + 1)
        budget.remaining()
        if len(body) > _MAX_CONFIG or length is not None and len(body) != length:
            return unverified()
        return started, body
    except (OSError, http.client.HTTPException, GitHarnessError, ValueError) as error:
        return unverified(
            2 if isinstance(error, GitHarnessError) else 3 if isinstance(error, ValueError) else 1
        )
    finally:
        if timer is not None:
            timer.cancel()
            timer.join()
        connection.close()


def send_configured(session, message, expected_owner, timeout):
    """Normal TUI native request with CURRENT launch model; no inference/bootstrap."""
    from . import runtime

    started, stage, budget, reply_kind = False, 0, None, 0

    def unverified(error=0):
        # Private source categories only. Diagnostic I/O must not replace outcome.
        with contextlib.suppress(OSError, ValueError):
            print(
                "git-harness: Antigravity native send: "
                + json.dumps(
                    {
                        "stage": stage,
                        "error": error,
                        "started": started,
                        "reply_kind": reply_kind,
                        "budget_expired": budget is not None
                        and time.monotonic() >= budget.deadline,
                    }
                ),
                file=sys.stderr,
            )
        return ConfiguredSend(started)

    try:
        budget = Budget(timeout)
        if (
            not SUPPORTED
            or session.harness != "antigravity"
            or session.owner is None
            or expected_owner != session.owner
            or not isinstance(message, str)
            or not message.strip()
            or "\0" in message
        ):
            return unverified()
        session_id(session.session_id)
        stage = 1
        selected = runtime.selected_model(session, budget.remaining())
        stage = 2
        process = _process(session.owner.process.pid)
        if not _same(process, session):
            return unverified()
        stage = 3
        environment = process.environ()
        credential = environment.get("ANTIGRAVITY_CSRF_TOKEN")
        if not credential:
            return unverified()
        stage = 4
        address = _address(process, session, Path(environment["HOME"]))
        port = int(address.rsplit(":", 1)[1])
        stage = 5
        hosts = sorted(
            {
                row.laddr.ip
                for row in process.net_connections(kind="inet")
                if row.status == psutil.CONN_LISTEN
                and row.laddr.port == port
                and ipaddress.ip_address(row.laddr.ip).is_loopback
            },
            key=lambda value: (":" in value, value),
        )
        if not hosts:
            return unverified()
        stage = 6
        _, catalog = _unary(hosts[0], port, credential, _MODEL_CONFIG, b"", budget)
        if catalog is None:
            return unverified()
        stage = 7
        config = _catalog_config(catalog, selected)
        stage = 8
        if runtime.selected_model(session, budget.remaining()) != selected:
            return unverified()
        stage = 9
        if not _same(process, session):
            return unverified()
        stage = 10
        payload = (
            text_field(1, session.session_id)
            + bytes_field(2, text_field(1, message))
            + bytes_field(5, config)
        )
        started, response = _unary(hosts[0], port, credential, _SEND, payload, budget)
        reply_kind = 1 if response is None else 2 if response == b"" else 3
        # The scoped LS response is empty. This is native method success, not
        # the unrelated remote-proxy response or the old recipient/content echo.
        if response != b"":
            return unverified()
        stage = 11
        if runtime.selected_model(session, budget.remaining()) != selected:
            return unverified()
        stage = 12
        if not _same(process, session):
            return unverified()
        return ConfiguredSend(started, True)
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        UnicodeError,
        psutil.Error,
        GitHarnessError,
    ) as error:
        classes = (
            "OSError",
            "ValueError",
            "TypeError",
            "KeyError",
            "UnicodeError",
            "AccessDenied",
            "NoSuchProcess",
            "GitHarnessError",
            "HistoryConflict",
            "TimeoutError",
            "FileNotFoundError",
            "PermissionError",
            "ProcessLookupError",
        )
        code = next((i for i, name in enumerate(classes, 1) if type(error).__name__ == name), 99)
        return unverified(code)


@dataclass(frozen=True)
class Result:
    started: bool
    complete: bool
    returncode: int | None = None
    response: JSONValue | None = None
    error: str | None = None

    @property
    def ok(self):
        """Native command success only; not delivery, active-TUI or End proof."""
        return self.started and self.complete and self.returncode == 0 and self.error is None


def selected_executable(path):
    selected = Path(path).resolve(strict=True)
    if (
        not stat.S_ISREG(selected.stat().st_mode)
        or selected.stat().st_size <= 0
        or not os.access(selected, os.X_OK)
    ):
        raise ValueError("Antigravity selected executable is unavailable")
    return selected


def executable(process):
    """Actual native CLI entry in its process context, never the first ancestor."""
    actual = Path(process.exe()).resolve(strict=True)
    if not stat.S_ISREG(actual.stat().st_mode) or actual.stat().st_size <= 0:
        raise ValueError("Antigravity executable is not regular data")
    arguments = process.cmdline()
    if not arguments or not isinstance(arguments[0], str) or not arguments[0]:
        raise ValueError("Antigravity native command is unavailable")
    cwd = Path(process.cwd()).resolve(strict=True)
    environment = process.environ()
    search = environment.get("PATH")
    if isinstance(search, str):
        search = os.pathsep.join(str((cwd / part).resolve()) for part in search.split(os.pathsep))
    entry = Path(arguments[0])
    if not entry.is_absolute():
        if "/" in arguments[0]:
            entry = cwd / entry
        else:
            found = shutil.which(arguments[0], path=search) if search is not None else None
            if found is None:
                raise ValueError("Antigravity actual entry is unavailable")
            entry = Path(found)
    if not actual.samefile(entry):
        raise ValueError("Antigravity actual executable differs from its entry")
    # Official standalone entry, or the actual process's installed agy alias.
    # Shell/helper ancestors do not qualify merely because they are regular files.
    alias = shutil.which("agy", path=search) if search is not None else None
    if entry.name not in {"agy", "antigravity"} and not (alias and actual.samefile(alias)):
        raise ValueError("Antigravity native CLI entry is unverified")
    return actual


def _same(process, native, executable=None):
    if native.owner is None or process.pid != native.owner.process.pid:
        return False
    # psutil caches create_time/exe on a Process object; sample a fresh object.
    current = _process(process.pid)
    return (
        ProcessIdentity(current.pid, current.create_time()) == native.owner.process
        and (executable is None or Path(current.exe()).resolve(strict=True) == executable)
        and current.uids().real == os.geteuid()
        and Path(current.cwd()).resolve(strict=True) == native.launch_directory.resolve(strict=True)
    )


def _address(process, native, home):
    address = native.endpoints.get("api_address") if native is not None else None
    if address is None:
        directory = (home / ".gemini/antigravity-cli/log").resolve(strict=True)
        logs = {
            Path(row.path)
            for row in process.open_files()
            if Path(row.path).parent.resolve(strict=True) == directory
            and Path(row.path).name.startswith("cli-")
            and Path(row.path).suffix == ".log"
        }
        if len(logs) != 1:
            raise ValueError("current native log unavailable")
        # The startup header remains usable after a long conversation grows the log.
        with logs.pop().open("rb") as stream:
            header = stream.read(LIMIT).decode(errors="replace")
        pids = re.findall(r"Starting language server process with pid (\d+)(?:\n|$)", header)
        hosts = re.findall(r"Language server will attempt to listen on host ([^\n]+)", header)
        ports = re.findall(
            r"Language server listening on random port at (\d+) for HTTP(?:\n|$)", header
        )
        if pids != [str(process.pid)] or hosts != ["localhost"] or len(ports) != 1:
            raise ValueError("current native endpoint unavailable")
        address = "localhost:" + ports[0]
    match = re.fullmatch(r"localhost:([0-9]{1,5})", address)
    if match is None or not 0 < int(match[1]) < 65536:
        raise ValueError("invalid native endpoint")
    if not any(
        row.status == psutil.CONN_LISTEN
        and row.laddr.port == int(match[1])
        and ipaddress.ip_address(row.laddr.ip).is_loopback
        for row in process.net_connections(kind="inet")
    ):
        raise ValueError("native endpoint is not currently owned")
    return address


def _redact(text, environment):
    for name, value in environment.items():
        if value and re.search(
            r"(?:_TOKEN|_API_KEY|_SECRET|_PASSWORD|_CREDENTIALS?|AUTHORIZATION)$", name, re.I
        ):
            text = text.replace(value, "[credential redacted]")
    return text[:4096]


def _run(argv, environment, cwd, budget):
    try:
        budget.remaining()
        process = subprocess.Popen(
            argv,
            env=environment,
            cwd=cwd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
    except (OSError, ValueError, GitHarnessError):
        return Result(False, False, error="native client could not start")
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    complete = False
    cleanup_failed = False
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ, "stdout")
            selector.register(process.stderr, selectors.EVENT_READ, "stderr")
            while selector.get_map():
                ready = selector.select(budget.remaining())
                if not ready:
                    raise TimeoutError
                for key, _ in ready:
                    raw = os.read(key.fileobj.fileno(), 4096)
                    if not raw:
                        selector.unregister(key.fileobj)
                    else:
                        buffers[key.data].extend(raw)
                        if sum(map(len, buffers.values())) > LIMIT:
                            raise ValueError("native reply exceeded bound")
            process.wait(timeout=budget.remaining())
            complete = True
    except (TimeoutError, subprocess.TimeoutExpired, GitHarnessError, ValueError, OSError):
        complete = False
    finally:
        # Descendants can keep the pipes open after the group leader exits.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except (OSError, ValueError, GitHarnessError):
            cleanup_failed = True
        try:
            process.wait(timeout=0.5)
        except (OSError, ValueError, GitHarnessError, subprocess.TimeoutExpired):
            cleanup_failed = True
        for stream in (process.stdout, process.stderr):
            try:
                stream.close()
            except (OSError, ValueError, GitHarnessError):
                cleanup_failed = True
    if cleanup_failed:
        return Result(True, False, process.returncode, error="native client cleanup unconfirmed")
    if not complete:
        return Result(True, False, process.returncode, error="native reply incomplete")
    try:
        value = json.loads(buffers["stdout"])
        if not isinstance(value, dict) or "response" not in value:
            raise ValueError
        error = value.get("error")
        if error is not None and not isinstance(error, str):
            raise ValueError
    except (ValueError, UnicodeError):
        diagnostic = buffers["stderr"].decode(errors="replace") if process.returncode else ""
        return Result(
            True,
            True,
            process.returncode,
            error=_redact(diagnostic or "invalid native reply", environment),
        )
    if process.returncode != 0 and not error:
        error = buffers["stderr"].decode(errors="replace") or "native command failed"
    return Result(
        True,
        True,
        process.returncode,
        value["response"],
        _redact(error, environment) if error else None,
    )


def invoke(
    native: NativeSession,
    command: Literal["get-conversation-metadata", "send-message"],
    timeout: float,
    *,
    message: str | None = None,
    expected_owner: RuntimeOwner | None = None,
) -> Result:
    """One native child, no model/agent launch, retry or credential persistence.

    send-message is a source candidate until actual send acceptance. Results
    report command behavior; callers own current-ID and admission decisions.
    """
    if not SUPPORTED:
        return Result(False, False, error="native platform unverified")
    if command not in {"get-conversation-metadata", "send-message"}:
        return Result(False, False, error="native operation unsupported")
    if expected_owner is not None and expected_owner != native.owner:
        return Result(False, False, error="native owner differs from expected owner")
    if command == "send-message" and (
        expected_owner is None
        or expected_owner != native.owner
        or not isinstance(message, str)
        or not message.strip()
        or "\0" in message
    ):
        return Result(False, False, error="native send context invalid")
    try:
        budget = Budget(timeout)
        if native.harness != "antigravity" or native.owner is None:
            raise ValueError
        session_id(native.session_id)
        process = _process(native.owner.process.pid)
        if not _same(process, native):
            raise ValueError
        client = executable(process)
        environment = process.environ()
        home = Path(environment["HOME"])
        if not home.is_absolute() or not environment.get("ANTIGRAVITY_CSRF_TOKEN"):
            raise ValueError
        home = home.resolve(strict=True)
        environment["ANTIGRAVITY_LS_ADDRESS"] = _address(process, native, home)
        if (
            not _same(process, native, client)
            or process.environ().get("ANTIGRAVITY_CSRF_TOKEN")
            != environment["ANTIGRAVITY_CSRF_TOKEN"]
        ):
            raise ValueError
        budget.remaining()
    except (OSError, psutil.Error, ValueError, KeyError, GitHarnessError):
        return Result(False, False, error="native owner or configuration unverified")
    argv = [str(client), "agentapi", command, native.session_id]
    if command == "send-message":
        argv.append(message)
    try:
        result = _run(argv, environment, native.launch_directory, budget)
    except (OSError, ValueError, GitHarnessError):
        return Result(True, False, error="native reply incomplete")
    except subprocess.TimeoutExpired:
        return Result(True, False, error="native client cleanup unconfirmed")
    try:
        if not _same(process, native, client):
            return Result(True, False, result.returncode, error="native owner changed")
    except (OSError, psutil.Error):
        return Result(True, False, result.returncode, error="native owner unavailable")
    return result
