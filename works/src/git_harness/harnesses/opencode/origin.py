"""Noncredential managed history locators; read-only native process discovery."""

from __future__ import annotations

import math
import os
import re
from pathlib import Path

import psutil

from ...activation import _private_read
from ...processes import ProcessIdentity
from ...session import process_alive
from .api import APIError, Client, Endpoint
from .history import VERSION


def canonical(value):
    if not isinstance(value, str) or not value or "\0" in value:
        raise ValueError("invalid native origin path")
    path = Path(value)
    if not path.is_absolute() or str(path.resolve()) != value:
        raise ValueError("native origin path is not canonical")
    return path


def identity(value):
    if not isinstance(value, dict) or set(value) != {"pid", "created_at"}:
        raise ValueError("invalid native origin process")
    process = ProcessIdentity(**value)
    if (
        type(process.pid) is not int
        or process.pid <= 0
        or type(process.created_at) not in (int, float)
        or not math.isfinite(process.created_at)
        or process.created_at <= 0
    ):
        raise ValueError("invalid native origin process")
    return process


def validate(value):
    if (
        not isinstance(value, dict)
        or set(value) != {"version", "mode", "service_file", "database"}
        or type(value["version"]) is not int
        or value["version"] != 1
        or value["mode"] != "managed"
    ):
        raise ValueError("invalid managed native origin")
    canonical(value["service_file"])
    if value["database"] != ":memory:":
        canonical(value["database"])
    return value


def _root(environment, name, fallback):
    value = environment.get(name)
    if value:
        path = Path(value)
    else:
        home = environment.get("HOME")
        if not home or not Path(home).is_absolute():
            raise APIError("native profile is unverified")
        path = Path(home) / fallback
    if not path.is_absolute():
        raise APIError("native profile is unverified")
    return (path / "opencode").resolve()


def _process(backend):
    if process_alive(backend) is not True:
        raise APIError("native history process is unverified")
    process = psutil.Process(backend.pid)
    if (
        process.create_time() != backend.created_at
        or process.uids().real != os.getuid()
        or Path(process.exe()).name != "opencode"
    ):
        raise APIError("native history process changed")
    return process


def inspect(backend, url=None):
    """Capture actual open database identity, including native channel filenames."""
    process = _process(backend)
    args = process.cmdline()
    if len(args) < 3 or args[1] != "serve" or "--service" not in args[2:]:
        return None, None
    environment = process.environ()
    service_file = _root(environment, "XDG_STATE_HOME", ".local/state") / "service.json"
    info = _private_read(service_file)
    if (
        type(info.get("pid")) is not int
        or info["pid"] != backend.pid
        or info.get("version") != VERSION
        or (url is not None and info.get("url") != url)
        or not isinstance(info.get("password"), str)
        or not info["password"]
    ):
        raise APIError("native origin connection is unverified")
    Endpoint(info.get("url"), password=info["password"])
    database = environment.get("OPENCODE_DB")
    if database != ":memory:":
        data = _root(environment, "XDG_DATA_HOME", ".local/share")
        opened = {Path(item.path).resolve() for item in process.open_files()}
        if database is not None:
            selected = (data / database).resolve()
        elif environment.get("OPENCODE_DISABLE_CHANNEL_DB") in ("1", "true"):
            selected = data / "opencode.db"
        else:
            # The pinned native uses opencode.db or a sanitized channel suffix.
            # Select the actual opened file, not an assumed compiled channel.
            candidates = {
                path
                for path in opened
                if path.parent == data
                and re.fullmatch(r"opencode(?:-[A-Za-z0-9._-]+)?\.db", path.name)
            }
            if len(candidates) != 1:
                raise APIError("native effective database is unverified")
            selected = candidates.pop()
        if selected not in opened or not selected.is_file():
            raise APIError("native effective database is unverified")
        database = str(selected)
    _process(backend)
    return validate(
        {
            "version": 1,
            "mode": "managed",
            "service_file": str(service_file),
            "database": database,
        }
    ), info


def capture(backend, url):
    return inspect(backend, url)[0]


def offline(value):
    """Positive absence/death of this named managed registration, never a spawn.

    False means a live PID still needs ordinary verified origin/activity checks.
    Malformed, unreadable and ambiguous state raises instead of becoming offline.
    """
    validate(value)
    if value["database"] == ":memory:":
        raise APIError("in-memory history has no cold origin")
    try:
        info = _private_read(canonical(value["service_file"]))
    except FileNotFoundError:
        return True
    if (
        type(info.get("pid")) is not int
        or info["pid"] <= 0
        or info.get("version") != VERSION
        or not isinstance(info.get("password"), str)
        or not info["password"]
    ):
        raise APIError("native named registration is unverified")
    Endpoint(info.get("url"), password=info["password"])
    try:
        process = psutil.Process(info["pid"])
        backend = ProcessIdentity(process.pid, process.create_time())
    except psutil.NoSuchProcess:
        return True
    state = process_alive(backend)
    if state is None:
        raise APIError("native named process state is unknown")
    if state is False:
        try:
            current = psutil.Process(info["pid"])
            if current.create_time() != backend.created_at:
                raise APIError("native named PID was reused")
        except psutil.NoSuchProcess:
            return True
    return state is False


def connect(value, *, instance=None):
    """Locate an already running matching service. Never ensure/start a service."""
    validate(value)
    if value["database"] == ":memory:" and instance is None:
        raise APIError("in-memory history has no cold origin")
    info = _private_read(canonical(value["service_file"]))
    if type(info.get("pid")) is not int or info["pid"] <= 0:
        raise APIError("native origin process is unverified")
    process = psutil.Process(info["pid"])
    backend = ProcessIdentity(process.pid, process.create_time())
    if instance is not None and backend != instance:
        raise APIError("native in-memory instance changed")
    actual, connection = inspect(backend)
    if actual != value:
        raise APIError("native history origin changed")
    return Client(
        Endpoint(connection["url"], password=connection["password"]), backend.pid
    ), backend


def destination(environment):
    """Resolve only the requested existing native profile for a fresh import."""
    path = _root(environment, "XDG_STATE_HOME", ".local/state") / "service.json"
    info = _private_read(path)
    if type(info.get("pid")) is not int or info["pid"] <= 0:
        raise APIError("native destination process is unverified")
    process = psutil.Process(info["pid"])
    backend = ProcessIdentity(process.pid, process.create_time())
    selected, _ = inspect(backend)
    if selected is None or selected["service_file"] != str(path):
        raise APIError("native destination profile differs")
    client, backend = connect(selected, instance=backend)
    return selected, client, backend


def recheck(value, backend, client):
    actual, info = inspect(backend, client.endpoint.url)
    if actual != validate(value) or info["pid"] != backend.pid:
        raise APIError("native history origin changed during read")
