"""Pinned native parent and installed extension checks for the owned Pi pipe."""

import hashlib
import json
import os
import platform
import stat
from pathlib import Path

import psutil

from ...invocation import installed_invocation
from ...processes import ProcessIdentity
from ...session import process_alive
from . import configuration, read_context
from .history import VERSION, session_id

NODE_SHA256 = "79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f"
MAC_NODE_SHA256 = "8dfcb31593f4a20818bdf4484e025fe3a55602cf68a3028fad9bffc07acf5133"
ENTRY_SHA256 = "af302f231437eaf6f37691bce4b34234fcb626bcb5eb3910d4fc3f6519bf78ca"
# Aggregate of the 165 exact npm root dist/*.js records retained in the accepted
# TASK-014 native-initial.py EXPECTED_MODULES, sorted by package-relative path.
MODULES_SHA256 = "db6de2432c870d28a9c06d19a9fda92c5b06fd93230c1d6468f3d3367b311052"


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
    if entry.name != "cli.js" or entry.parent.name != "dist":
        raise ValueError("Pi native entry is unverified")
    root = entry.parent.parent
    metadata = json.loads(raw_file(root / "package.json", 65536))
    if (
        not isinstance(metadata, dict)
        or metadata.get("name") != "@earendil-works/pi-coding-agent"
        or metadata.get("version") != VERSION
    ):
        raise ValueError("Pi native package differs")
    records = [
        (str(path.relative_to(root)), hashlib.sha256(raw_file(path, 4 * 1024 * 1024)).hexdigest())
        for path in sorted(
            (root / "dist").rglob("*.js"), key=lambda path: str(path.relative_to(root))
        )
    ]
    digest = hashlib.sha256(json.dumps(records, separators=(",", ":")).encode()).hexdigest()
    if len(records) != 165 or digest != MODULES_SHA256:
        raise ValueError("Pi native modules differ from the verified build")


def snapshot(parent):
    keys = (
        "HOME",
        "PI_CODING_AGENT_DIR",
        "GIT_HARNESS_DIR",
        "GIT_HARNESS_FILE",
        "GIT_HARNESS_HISTORY_MAX_SIZE",
        REGISTRATION,
    )
    environment = parent.environ()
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
    return (platform.system(), platform.machine()) in {("Linux", "aarch64"), ("Darwin", "x86_64")}


def client_files(executable, entry):
    node_sha256 = (
        MAC_NODE_SHA256
        if (platform.system(), platform.machine()) == ("Darwin", "x86_64")
        else NODE_SHA256
    )
    if hashlib.sha256(raw_file(executable, 200 * 1024 * 1024)).hexdigest() != node_sha256:
        raise ValueError("Pi native Node build differs")
    if hashlib.sha256(raw_file(entry, 4 * 1024 * 1024)).hexdigest() != ENTRY_SHA256:
        raise ValueError("Pi native CLI build differs")
    package(entry)


def validate_context(value):
    if not isinstance(value, dict) or set(value) != {
        "client_version",
        "client_entry",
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
    if value["client_version"] != VERSION or type(value["pid"]) is not int or value["pid"] <= 0:
        raise ValueError("Pi native version/process differs")
    read_context.path(value["client_entry"])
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


def verify(value, extension):
    validate_context(value)
    if not supported_platform():
        raise ValueError("Pi native parent requires Linux ARM or macOS Intel")
    parent = psutil.Process(os.getppid())
    captured = snapshot(parent)
    identity, uid, executable, arguments, cwd, environment = captured
    selected = read_context.path(extension)
    if (
        value["pid"] != identity.pid
        or uid != os.getuid()
        or process_alive(identity) is not True
        or cwd != Path.cwd().resolve()
        or str(cwd) != value["launch_directory"]
        or str(read_context.agent_directory(environment, cwd)) != value["agent_directory"]
    ):
        raise ValueError("Pi native parent identity differs")
    entry = read_context.path(value["client_entry"])
    # The pinned CLI sets process.title before main(), replacing OS argv on
    # Linux. SDK facts come from the installed native-owned pipe; the kernel
    # parent, Node/CLI bytes, cwd/profile and installed resource remain checks.
    titled = tuple(argument for argument in arguments if argument) == ("pi",)
    if not titled and (len(arguments) < 2 or Path(arguments[1]).resolve() != entry):
        raise ValueError("Pi native parent command differs")
    client_files(executable, entry)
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
    if not (value["explicit_extension"] or configured) or any(
        arg in {"--print", "-p", "--mode", "--export", "--no-session"} for arg in arguments[2:]
    ):
        raise ValueError("Pi native interactive extension route is unverified")
    if raw_file(selected, 262144) != configuration.render(installed_invocation()):
        raise ValueError("Pi installed extension differs")
    if snapshot(parent) != captured or process_alive(identity) is not True:
        raise ValueError("Pi native parent changed")
    return identity, environment
