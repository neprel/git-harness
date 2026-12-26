"""Private pinned public-API protocol; no CLI, daemon discovery or owner authority.

The caller must establish endpoint/OS/runtime provenance separately. The PID
assertions below are protocol consistency checks, not authentication of
an HTTP peer or a logical-session writer. No method starts or retries a service.
"""

from __future__ import annotations

import base64
import http.client
import ipaddress
import math
import socket
import sys
import threading
import time
from contextlib import suppress
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from ...delivery import DeliveryResult, DeliveryStatus
from ...history import HistoryConflict
from .history import _clock, _dump, _load, _same_cwd, _warn_fields, decode, native_id

_MAX_RESPONSE = 32 * 1024 * 1024


class APIError(Exception):
    """Content-free protocol failure; ambiguous mutations must never be retried."""

    def __init__(self, reason, *, status=None, ambiguous=False):
        super().__init__(reason)
        self.status = status
        self.ambiguous = ambiguous


class SessionAbsent(APIError):
    """Pinned exact-ID row absence, distinct from a failed or generic404 request."""

    def __init__(self, session_id):
        super().__init__("OpenCode exact native session is absent", status=404)
        self.session_id = session_id


@dataclass(frozen=True)
class Endpoint:
    url: str
    username: str = field(default="opencode", repr=False)
    password: str | None = field(default=None, repr=False)

    def __post_init__(self):
        try:
            value = urlsplit(self.url)
            address = ipaddress.ip_address(value.hostname)
            if (
                value.scheme != "http"
                or not address.is_loopback
                or value.port is None
                or value.port <= 0
                or value.username is not None
                or value.password is not None
                or value.path not in {"", "/"}
                or value.query
                or value.fragment
                or any(c.isspace() for c in self.url)
                or not isinstance(self.username, str)
                or not self.username
                or any(c in self.username for c in ":\r\n\0")
                or (
                    self.password is not None
                    and (
                        not isinstance(self.password, str)
                        or any(c in self.password for c in "\r\n\0")
                    )
                )
            ):
                raise ValueError
            self.username.encode("utf-8")
            if self.password is not None:
                self.password.encode("utf-8")
        except (ValueError, TypeError, AttributeError, UnicodeError) as error:
            raise APIError(
                "OpenCode endpoint must be an explicit literal loopback HTTP origin"
            ) from error


def _deadline(timeout):
    if type(timeout) not in {int, float} or not math.isfinite(timeout) or timeout <= 0:
        raise APIError("OpenCode API time budget must be positive and finite")
    return time.monotonic() + timeout


def _remaining(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise APIError("OpenCode API time budget expired")
    return remaining


def _data(value):
    if not isinstance(value, dict) or "data" not in value:
        print("error: OpenCode API response requires native field data", file=sys.stderr)
        raise APIError("OpenCode API operation requires native field data")
    _warn_fields(value, {"data"}, operation="API response")
    return value["data"]


class Client:
    def __init__(self, endpoint: Endpoint, expected_pid: int):
        if not isinstance(endpoint, Endpoint) or type(expected_pid) is not int or expected_pid <= 0:
            raise APIError("OpenCode explicit peer reference is invalid")
        self.endpoint = endpoint
        self.expected_pid = expected_pid

    def _request(self, path, deadline, body=None, *, method=None):
        if method not in {None, "POST"}:
            raise APIError("OpenCode request method is unsupported")
        mutation = body is not None or method == "POST"
        value = urlsplit(self.endpoint.url)
        connection = http.client.HTTPConnection(
            value.hostname, value.port, timeout=_remaining(deadline)
        )
        timer = None
        started = False
        try:
            # Literal origins, direct HTTPConnection: no environment proxy,
            # redirects, cookies, discovery, command execution or retry handler.
            headers = {"Accept": "application/json"}
            if self.endpoint.password is not None:
                credential = (self.endpoint.username + ":" + self.endpoint.password).encode()
                headers["Authorization"] = "Basic " + base64.b64encode(credential).decode("ascii")
            raw = None if body is None else _dump(body).encode("utf-8")
            if raw is not None:
                if len(raw) > _MAX_RESPONSE:
                    raise APIError("OpenCode API request exceeds the private size bound")
                headers["Content-Type"] = "application/json"
            connection.connect()
            owned_socket = connection.sock

            def expire():
                # A socket timeout alone resets on each drip of header/body
                # bytes. Shutdown the exact owned socket at the total deadline.
                with suppress(OSError):
                    owned_socket.shutdown(socket.SHUT_RDWR)

            timer = threading.Timer(_remaining(deadline), expire)
            timer.daemon = True
            timer.start()
            started = True
            connection.request("POST" if mutation else "GET", path, body=raw, headers=headers)
            response = connection.getresponse()
            # Only these read-only paths can attest the exact requested ID.
            absence_route = not mutation and (
                path.startswith("/api/session/ses_")
                or path.startswith("/api/experimental/session/ses_")
                and path.endswith("/export")
            )
            if response.status != 200 and not (response.status == 404 and absence_route):
                raise APIError("OpenCode API refused the request", status=response.status)
            if response.getheader("Content-Encoding", "identity") != "identity":
                raise APIError("OpenCode API response encoding is unsupported")
            raw = response.read(_MAX_RESPONSE + 1)
            _remaining(deadline)
            if len(raw) > _MAX_RESPONSE:
                raise APIError("OpenCode API response exceeds the private size bound")
            result = _load(raw)
            _remaining(deadline)
            if response.status == 404:
                if (
                    isinstance(result, dict)
                    and set(result) == {"_tag", "sessionID", "message"}
                    and result["_tag"] == "SessionNotFoundError"
                    and isinstance(result["sessionID"], str)
                    and result["message"] == "Session not found: " + result["sessionID"]
                    and path
                    in (
                        "/api/session/" + result["sessionID"],
                        "/api/experimental/session/" + result["sessionID"] + "/export",
                    )
                ):
                    try:
                        native_id(result["sessionID"])
                    except HistoryConflict as error:
                        raise APIError(
                            "OpenCode absence identity is malformed", status=404
                        ) from error
                    raise SessionAbsent(result["sessionID"])
                raise APIError("OpenCode API refused the request", status=404)
            return result
        except APIError as error:
            error.ambiguous = error.ambiguous or (mutation and started)
            raise
        except (
            OSError,
            http.client.HTTPException,
            ValueError,
            TypeError,
            UnicodeError,
            RecursionError,
        ) as error:
            raise APIError(
                "OpenCode API transport or JSON response is unverified",
                ambiguous=mutation and started,
            ) from error
        finally:
            # Cleanup cannot replace a consumed response or its primary error.
            with suppress(Exception):
                if timer is not None:
                    timer.cancel()
                    timer.join()
            with suppress(Exception):
                connection.close()

    def _info(self, deadline):
        value = self._request("/api/info", deadline)
        if (
            not isinstance(value, dict)
            or type(value.get("pid")) is not int
            or value["pid"] != self.expected_pid
        ):
            raise APIError("OpenCode API peer PID changed")
        _warn_fields(value, {"pid", "version"}, ("version",), operation="info")
        release = value.get("version")
        return release if isinstance(release, str) and release and "\0" not in release else None

    def _session(self, session_id, cwd, deadline):
        native_id(session_id)
        if not isinstance(cwd, Path) or not cwd.is_absolute():
            raise APIError("OpenCode API launch directory is invalid")
        value = _data(self._request("/api/session/" + session_id, deadline))
        if (
            not isinstance(value, dict)
            or value.get("id") != session_id
            or not isinstance(value.get("location"), dict)
            or not _same_cwd(value["location"].get("directory"), cwd)
        ):
            raise APIError("OpenCode API session identity or location changed")

    def busy(self, session_id, cwd: Path, timeout: float) -> bool:
        """Read pinned native activity, independently of TUI view/epoch state."""
        deadline = _deadline(timeout)
        self._info(deadline)
        # Row absence is not activity evidence. A drain can still exist.
        with suppress(SessionAbsent):
            self._session(session_id, cwd, deadline)
        active = _data(self._request("/api/session/active", deadline))
        if not isinstance(active, dict):
            raise APIError("OpenCode active-session response is malformed")
        for key, state in active.items():
            native_id(key)
            if not isinstance(state, dict) or state != {"type": "running"}:
                raise APIError("OpenCode active-session state is unsupported")
        self._info(deadline)
        return session_id in active

    def interrupt(self, session_id, cwd: Path, timeout: float) -> bool:
        """One SID-wide execution stop, never a retry, queue deletion or pause.

        Protocol: OpenCode v2.6.7 packages/protocol/src/groups/session.ts:842–855.
        No payload; resume=false is a query parameter. Acceptance is not idle.
        """
        deadline = _deadline(timeout)
        self._info(deadline)
        self._session(session_id, cwd, deadline)
        submitted = False
        try:
            submitted = True
            value = self._request(
                "/api/session/" + session_id + "/interrupt?resume=false",
                deadline,
                method="POST",
            )
            if not isinstance(value, dict) or type(value.get("interrupted")) is not bool:
                raise APIError("OpenCode interrupt acknowledgement is unverified")
            _warn_fields(value, {"interrupted"}, operation="interrupt")
            self._info(deadline)
            return value["interrupted"]
        except APIError as error:
            error.ambiguous = error.ambiguous or submitted
            raise

    def export(self, session_id, cwd: Path, timeout: float, *, cursor=None, imported_cursor=None):
        deadline = _deadline(timeout)
        version = self._info(deadline)
        native_id(session_id)
        try:
            value = _data(
                self._request("/api/experimental/session/" + session_id + "/export", deadline)
            )
        except SessionAbsent:
            self._info(deadline)
            raise
        payload = _dump(value).encode()
        if imported_cursor is not None:
            decode(payload, session_id, cwd, native_version=version, cursor=imported_cursor)
        snapshot = decode(payload, session_id, cwd, native_version=version, cursor=cursor)
        self._info(deadline)
        return snapshot

    def queue(self, session_id, cwd: Path, text: str, timeout: float) -> DeliveryResult:
        """One queued admission attempt. Any unverified admission is uncertain."""
        if not isinstance(text, str) or not text.strip() or "\0" in text:
            raise APIError("OpenCode message must be nonempty text without NUL")
        try:
            deadline = _deadline(timeout)
            self._info(deadline)
            self._session(session_id, cwd, deadline)
            value = _data(
                self._request(
                    "/api/session/" + session_id + "/prompt",
                    deadline,
                    {"text": text, "delivery": "queue"},
                )
            )
            if isinstance(value, dict):
                for field in ("id", "sessionID", "type", "delivery", "payload"):
                    if field not in value:
                        print(
                            f"error: OpenCode queue requires native field {field}", file=sys.stderr
                        )
                        raise APIError("OpenCode queued admission receipt is incomplete")
            if (
                not isinstance(value, dict)
                or value.get("sessionID") != session_id
                or value.get("type") != "user"
                or value.get("delivery") != "queue"
                or not isinstance(value.get("payload"), dict)
                or value["payload"].get("text") != text
            ):
                raise APIError("OpenCode queued admission is unverified")
            _warn_fields(
                value,
                {"id", "sessionID", "type", "delivery", "payload", "time"},
                ("time",),
                operation="queue",
            )
            native_id(value.get("id"), "msg")
            if "time" in value:
                if not isinstance(value["time"], dict):
                    raise APIError("OpenCode queue native field time is malformed")
                _warn_fields(value["time"], {"created"}, ("created",), operation="queue")
                if "created" in value["time"]:
                    _clock(value["time"]["created"])
        except (APIError, HistoryConflict):
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN, "OpenCode queued admission is unverified", "native"
            )
        return DeliveryResult(
            DeliveryStatus.ACCEPTED, "OpenCode queued follow-up admitted", "native"
        )

    def import_history(self, payload: bytes, cwd: Path, timeout: float):
        """Official fresh import/readback only; ambiguity can leave an orphan.

        This does not publish projection metadata or attest missing history.
        Existing IDs must return conflict; there is no replacement/delete/retry.
        """
        deadline = _deadline(timeout)
        try:
            value = _load(payload)
            session_id = native_id(value["info"]["id"])
            initial = decode(payload, session_id, cwd, native_version=None)
            if initial.cursor.record_count != len(value["messages"]) or not initial.events:
                raise APIError("OpenCode import requires supported settled replay content")
        except (
            KeyError,
            TypeError,
            ValueError,
            UnicodeError,
            AttributeError,
            RecursionError,
        ) as error:
            raise APIError("OpenCode import payload is malformed") from error
        version = self._info(deadline)
        attempted = False
        try:
            attempted = True
            imported = _data(
                self._request(
                    "/api/experimental/session/import",
                    deadline,
                    {
                        "info": value["info"],
                        "messages": value["messages"],
                        "location": {"directory": str(cwd.resolve())},
                    },
                )
            )
            if not isinstance(imported, dict) or imported.get("id") != session_id:
                raise APIError("OpenCode imported identity is unverified")
            readback = _data(
                self._request("/api/experimental/session/" + session_id + "/export", deadline)
            )
            result = decode(_dump(readback).encode(), session_id, cwd, native_version=version)
            if result.cursor != initial.cursor:
                raise APIError("OpenCode import readback prefix changed")
            self._info(deadline)
            return result
        except APIError as error:
            error.ambiguous = error.ambiguous or attempted
            raise
        except HistoryConflict as error:
            raise APIError(
                "OpenCode imported history is unverified", ambiguous=attempted
            ) from error
