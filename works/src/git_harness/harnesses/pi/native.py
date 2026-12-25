"""Pinned native parent and installed extension checks for the owned Pi pipe."""

import ctypes
import json
import os
import platform
import stat
import sys
from pathlib import Path

import psutil

from ...diagnostics import warn
from ...processes import ProcessIdentity
from ...session import process_alive
from . import configuration, read_context
from .history import session_id


def raw_file(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
            raise ValueError("Pi native file is not bounded regular data")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(limit + 1)
        after = os.fstat(fd)

        def stable(node):
            return (node.st_dev, node.st_ino, node.st_size, node.st_mtime_ns, node.st_ctime_ns)

        if (
            len(raw) > limit
            or stable(before) != stable(after)
            or stable(path.stat()) != stable(after)
        ):
            raise ValueError("Pi native file changed")
        return raw
    finally:
        os.close(fd)


def package(entry):
    """Bind the actual entry to its enclosing installed package's declared bin."""
    entry = entry.resolve(strict=True)
    for root in entry.parents:
        metadata_path = root / "package.json"
        if metadata_path.exists():
            metadata = json.loads(raw_file(metadata_path, 65536))
            break
    else:
        raise ValueError("Pi native package is missing")
    if not isinstance(metadata, dict) or metadata.get("name") != "@earendil-works/pi-coding-agent":
        raise ValueError("Pi native package differs")
    bins = metadata.get("bin")
    selected = bins.get("pi") if isinstance(bins, dict) else None
    if not isinstance(selected, str) or not selected or Path(selected).is_absolute():
        raise ValueError("Pi native package entry is unverified")
    declared = (root / selected).resolve(strict=True)
    if not declared.is_relative_to(root) or declared != entry or not entry.is_file():
        raise ValueError("Pi native entry differs from the installed package")
    version = metadata.get("version")
    if "version" not in metadata:
        warn("warning: Pi discover: missing optional native field package.version")
    return version if isinstance(version, str) and version and "\0" not in version else None


def _procargs_environment(raw):
    """Decode Darwin's original argc plus possibly title-overwritten argv area."""
    width = ctypes.sizeof(ctypes.c_int)
    if len(raw) <= width:
        raise ValueError("Pi native parent environment is unavailable")
    argc = int.from_bytes(raw[:width], sys.byteorder, signed=True)
    if not 0 < argc <= len(raw) - width:
        raise ValueError("Pi native parent argument count is invalid")
    end = raw.find(b"\0", width)
    if end < 0:
        raise ValueError("Pi native parent executable is incomplete")
    index = end + 1
    while index < len(raw) and raw[index] == 0:
        index += 1
    for _ in range(argc):
        end = raw.find(b"\0", index)
        if end < 0:
            raise ValueError("Pi native parent arguments are incomplete")
        index = end + 1
    # libuv replaces the original argv storage with the short title and NULs.
    # Its original argc remains; the remaining NULs are not an empty environment.
    while index < len(raw) and raw[index] == 0:
        index += 1
    environment = {}
    while index < len(raw) and raw[index] != 0:
        end = raw.find(b"\0", index)
        if end < 0:
            raise ValueError("Pi native parent environment is incomplete")
        name, separator, value = raw[index:end].partition(b"=")
        if not separator or not name:
            raise ValueError("Pi native parent environment is invalid")
        environment[os.fsdecode(name)] = os.fsdecode(value)
        index = end + 1
    if not environment or index >= len(raw):
        raise ValueError("Pi native parent environment is unavailable")
    return environment


def _darwin_environment(pid):
    # Same read-only KERN_PROCARGS2 API used by psutil; no helper-env fallback.
    capacity = os.sysconf("SC_ARG_MAX")
    if capacity <= 0:
        raise ValueError("Pi native parent argument capacity is invalid")
    data = ctypes.create_string_buffer(capacity)
    size = ctypes.c_size_t(capacity)
    mib = (ctypes.c_int * 3)(1, 49, pid)  # CTL_KERN, KERN_PROCARGS2, exact parent.
    call = ctypes.CDLL(None, use_errno=True).sysctl
    call.argtypes = [
        ctypes.POINTER(ctypes.c_int),
        ctypes.c_uint,
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_size_t),
        ctypes.c_void_p,
        ctypes.c_size_t,
    ]
    call.restype = ctypes.c_int
    if call(mib, 3, data, ctypes.byref(size), None, 0) != 0:
        raise OSError(ctypes.get_errno(), "Pi native parent environment read failed")
    if not 0 < size.value <= capacity:
        raise ValueError("Pi native parent environment size is invalid")
    return _procargs_environment(data.raw[: size.value])


def snapshot(parent):
    keys = (
        "HOME",
        "PI_CODING_AGENT_DIR",
        "GIT_HARNESS_DIR",
        "GIT_HARNESS_FILE",
        "GIT_HARNESS_HISTORY_MAX_SIZE",
        REGISTRATION,
    )
    environment = (
        _darwin_environment(parent.pid) if platform.system() == "Darwin" else parent.environ()
    )
    return (
        ProcessIdentity(parent.pid, parent.create_time()),
        parent.uids().real,
        Path(parent.exe()).resolve(),
        tuple(parent.cmdline()),
        Path(parent.cwd()).resolve(),
        {key: environment[key] for key in keys if key in environment},
    )


REGISTRATION = "_GIT_HARNESS_PI_REGISTRATION"


def supported_platform():
    return platform.system() in {"Linux", "Darwin"}


def client_files(executable, entry):
    for path in (executable, entry):
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        try:
            node = os.fstat(fd)
            if not stat.S_ISREG(node.st_mode) or node.st_size <= 0:
                raise ValueError("Pi native executable/entry is not regular data")
        finally:
            os.close(fd)
    return package(entry)


def validate_context(value):
    if not isinstance(value, dict) or set(value) != {
        "client_version",
        "client_entry",
        "client_executable",
        "explicit_extension",
        "mode",
        "pid",
        "session_id",
        "launch_directory",
        "agent_directory",
        "session_directory",
        "session_file",
        "leaf_id",
        "idle",
        "pending",
        "closing",
    }:
        raise ValueError("Pi native context fields differ")
    if (
        value["client_version"] is not None
        and (
            not isinstance(value["client_version"], str)
            or not value["client_version"]
            or "\0" in value["client_version"]
        )
    ) or (type(value["pid"]) is not int or value["pid"] <= 0):
        raise ValueError("Pi native version/process differs")
    read_context.path(value["client_entry"])
    read_context.path(value["client_executable"])
    if value["mode"] != "tui":
        raise ValueError("Pi native interactive mode differs")
    if type(value["explicit_extension"]) is not bool:
        raise ValueError("Pi native extension selection is unverified")
    session_id(value["session_id"])
    for name in ("idle", "pending", "closing"):
        if type(value[name]) is not bool:
            raise ValueError("Pi native state must be explicit")
    leaf = value["leaf_id"]
    if leaf is not None and (
        not isinstance(leaf, str)
        or len(leaf) != 8
        or any(c not in "0123456789abcdef" for c in leaf)
    ):
        raise ValueError("Pi native active leaf is unverified")
    for name in ("launch_directory", "agent_directory", "session_directory", "session_file"):
        read_context.path(value[name])
    if Path(value["session_file"]).parent != Path(value["session_directory"]):
        raise ValueError("Pi native session directory differs")
    return value


def _inspect(value, parent, expected_cwd, selected):
    validate_context(value)
    if not supported_platform():
        raise ValueError("Pi native parent requires Linux or macOS interfaces")
    captured = snapshot(parent)
    identity, uid, executable, arguments, cwd, environment = captured
    if (
        value["pid"] != identity.pid
        or uid != os.getuid()
        or process_alive(identity) is not True
        or cwd != expected_cwd.resolve()
        or str(cwd) != value["launch_directory"]
        or str(read_context.agent_directory(environment, cwd)) != value["agent_directory"]
    ):
        raise ValueError("Pi native parent identity differs")
    entry = read_context.path(value["client_entry"])
    # The pinned CLI sets process.title before main(), replacing OS argv on
    # Linux. SDK facts come from the installed native-owned pipe; the kernel
    # parent, actual executable/entry, cwd/profile and installed resource remain checks.
    titled = tuple(argument for argument in arguments if argument) == ("pi",)
    if not titled and (len(arguments) < 2 or Path(arguments[1]).resolve() != entry):
        raise ValueError("Pi native parent command differs")
    if not read_context.path(value["client_executable"]).samefile(executable):
        raise ValueError("Pi native actual executable differs")
    client_files(executable, entry)
    if any(arg in {"--print", "-p", "--mode", "--export", "--no-session"}
           for arg in arguments[2:]):
        raise ValueError("Pi native interactive mode is unverified")
    if selected is not None:
        # Pi discovers project extensions in its actual cwd. An ancestor's resource
        # requires explicit loading; a cwd-local link resolves to the same resource.
        extensions = [
            arguments[i + 1] for i, arg in enumerate(arguments[:-1]) if arg in {"-e", "--extension"}
        ]
        explicit = [(cwd / name).resolve() for name in extensions]
        if not titled and (selected in explicit) != value["explicit_extension"]:
            raise ValueError("Pi native interactive extension route is unverified")
        local = cwd / ".pi/extensions/git-harness.ts"
        configured = local.is_file() and local.resolve() == selected
        if not (value["explicit_extension"] or configured):
            raise ValueError("Pi native interactive extension route is unverified")
        if not raw_file(selected, 262144).startswith(configuration.SIGNATURE):
            raise ValueError("Pi installed extension differs")
    if snapshot(parent) != captured or process_alive(identity) is not True:
        raise ValueError("Pi native parent changed")
    return identity, environment


def verify(value, extension):
    """The Native startup pipe must name its actual configured resource."""
    return _inspect(
        value, psutil.Process(os.getppid()), Path.cwd(), read_context.path(extension)
    )


def observe(value, process, cwd):
    """An already connected Native SDK peer supplies current process/session facts."""
    return _inspect(value, process, cwd, None)
