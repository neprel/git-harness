"""Verified npm/managed-wrapper launch with explicit extension and captured resume."""

import os
import re
import shutil
from pathlib import Path

from ...defaults import DEFAULTS, Environment
from ...history import HistoryConflict, HistoryStore, SourceIdentity
from ...session import NativeSession, Target, retained_native_sessions
from ...validation import duration
from ..base import LaunchPlan
from . import configuration, history, native, read_context
from .history import _load, session_id
from .registration import selected_file

IDENTITY_ENVIRONMENT = (native.REGISTRATION,)


def extension_for(cwd):
    for directory in (cwd, *cwd.parents):
        path = directory / ".pi/extensions/git-harness.ts"
        if path.exists() or path.is_symlink():
            selected = path.resolve(strict=True)
            if not native.raw_file(selected, 262144).startswith(configuration.SIGNATURE):
                raise HistoryConflict("Pi configured extension is missing or changed; rerun config")
            return selected
    raise HistoryConflict("Pi explicit installed extension is missing; run config")


def route(request):
    environment = {
        key: value for key, value in request.environment.items() if key not in IDENTITY_ENVIRONMENT
    }
    target = selected_file(str(request.registration_path))
    environment[native.REGISTRATION] = str(target)
    cwd = read_context.path(str(request.launch_directory.resolve()))
    if request.session_id is None:
        return cwd, environment, None
    sid = session_id(request.session_id)
    selected = Target(target, cwd)
    captured = [
        session
        for session in retained_native_sessions(selected, "pi", sid)
        if session.history_context is not None
    ]
    snapshot = HistoryStore(selected, Environment.from_environ(environment)).snapshot()
    entry = snapshot.sessions.get(SourceIdentity("pi", sid).key) if snapshot else None
    if entry is not None and entry.history_context is not None:
        value = _load(entry.history_context.encode())
        directory = read_context.path(value["launch_directory"])
        captured.append(NativeSession("pi", sid, directory, history_context=entry.history_context))
    if entry is not None and entry.history_context is not None:
        captured = [read_context.validate_match(
            session, entry.history_context, duration(DEFAULTS.timeout),
        ) for session in captured]
    contexts = {session.history_context for session in captured}
    if len(contexts) != 1:
        raise HistoryConflict("Pi saved origin is missing or disagrees")
    origins = [read_context.decode(session) for session in captured]
    origin = origins[0]
    if any(value != origin for value in origins):
        raise HistoryConflict("Pi saved origin paths disagree")
    file = origin["session_file"]
    # Never let native --session turn an absent captured file into a fresh SID.
    raw = native.raw_file(file, 256 * 1024**2)
    header = _load(raw.split(b"\n", 1)[0])
    if (
        not isinstance(header, dict)
        or header.get("type") != "session"
        or (
            type(header.get("version")) is not int
            or header["version"] != 3
            or header.get("id") != sid
            or header.get("cwd") != str(origin["launch_directory"])
        )
    ):
        raise HistoryConflict("Pi captured resume header differs")
    if entry is not None:
        cursor = entry.cursor
        if cursor.byte_offset != len(raw):
            raise HistoryConflict("Pi saved native file differs from its known checkpoint")
        history.decode(
            raw,
            sid,
            origin["launch_directory"],
            native_version=origin["client_version"],
            leaf_id=cursor.branch_head,
            cursor=cursor,
        )
        # Pinned SessionManager._buildIndex selects the last physical entry on
        # cold load. A known different active leaf cannot be silently replaced.
        if cursor.branch_head != cursor.last_record_id:
            raise HistoryConflict("Pi cold resume cannot restore its captured active branch")
    return (
        origin["launch_directory"],
        {**environment, "PI_CODING_AGENT_DIR": str(origin["agent_directory"])},
        file,
    )


# One supported installer recipe, not a shell parser or executable preflight.
# Ignore comments/indentation only; all executable lines must still agree.
_MANAGED_RECIPE = r"""#!/bin/sh
case "$0" in
*/*) pi_launcher="$0" ;;
*) pi_launcher=$(command -v "$0") || exit 127 ;;
esac
while [ -L "$pi_launcher" ]; do
pi_link=$(readlink "$pi_launcher") || exit 1
case "$pi_link" in
/*) pi_launcher="$pi_link" ;;
*) pi_launcher=${pi_launcher%/*}/$pi_link ;;
esac
done
pi_bin_dir=${pi_launcher%/*}
pi_agent_dir=${pi_bin_dir%/*}
pi_current_file=$pi_agent_dir/install/current-version
if ! IFS= read -r pi_current_version < "$pi_current_file"; then
printf 'Could not read managed Pi version from %s.\n' "$pi_current_file" >&2
exit 1
fi
case "$pi_current_version" in
""|.|..|*[!0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz._+-]*)
printf 'Managed Pi version file is invalid: %s\n' "$pi_current_file" >&2
exit 1
;;
esac
pi_release_dir=$pi_agent_dir/install/releases/$pi_current_version
pi_release_bin=$pi_release_dir/node_modules/.bin/pi
if [ ! -x "$pi_release_bin" ]; then
printf 'Managed Pi executable is missing: %s\n' "$pi_release_bin" >&2
exit 1
fi
pi_node_bin=${XDG_DATA_HOME:-$HOME/.local/share}/pi-node/current/bin
if [ -x "$pi_node_bin/node" ]; then
PATH=$pi_node_bin:$PATH
export PATH
fi
PI_MANAGED_INSTALL_ROOT=$pi_agent_dir/install
export PI_MANAGED_INSTALL_ROOT
exec "$pi_release_bin" "$@"
"""


def _recipe(raw):
    return tuple(
        line.strip()
        for line in raw.splitlines()
        if line.strip() and (not line.lstrip().startswith("#") or line == "#!/bin/sh")
    )


def _which(name, environment, cwd):
    search = os.pathsep.join(
        str(cwd / part) for part in environment.get("PATH", "").split(os.pathsep)
    )
    return shutil.which(name, path=search)


def _managed_command(entry, environment, cwd):
    raw = native.raw_file(entry, 65536).decode("utf-8")
    if not raw.startswith("#!/bin/sh\n") or _recipe(raw) != _recipe(_MANAGED_RECIPE):
        raise HistoryConflict("Pi managed launcher recipe is unverified")
    install = entry.parent.parent / "install"
    pointer = native.raw_file(install / "current-version", 256)
    if not re.fullmatch(rb"[0-9A-Za-z._+-]+\n", pointer) or pointer[:-1] in {b".", b".."}:
        raise HistoryConflict("Pi managed launcher version pointer is invalid")
    releases = (install / "releases").resolve(strict=True)
    release = (releases / pointer[:-1].decode("ascii")).resolve(strict=True)
    if release.parent != releases:
        raise HistoryConflict("Pi managed launcher release escapes its installation")
    binary = release / "node_modules/.bin/pi"
    selected = binary.resolve(strict=True)
    if not os.access(binary, os.X_OK) or not selected.is_relative_to(release):
        raise HistoryConflict("Pi managed launcher package entry is unverified")
    data_home = environment.get("XDG_DATA_HOME") or str(Path(environment["HOME"]) / ".local/share")
    managed_node = cwd / data_home / "pi-node/current/bin/node"
    node = managed_node if os.access(managed_node, os.X_OK) else _which("node", environment, cwd)
    if node is None:
        raise HistoryConflict("Pi managed launcher Node is missing")
    try:
        native.client_files(Path(node).resolve(strict=True), selected)
    except (OSError, ValueError) as error:
        raise HistoryConflict("Pi managed launcher package or Node is unverified") from error
    return (str(entry),)


def _command(environment, cwd):
    entry_name = _which("pi", environment, cwd)
    node_name = _which("node", environment, cwd)
    if entry_name is None:
        raise HistoryConflict("Pi verified native entry or Node is missing")
    entry = Path(entry_name).resolve(strict=True)
    if node_name is not None:
        node = Path(node_name).resolve(strict=True)
        try:
            native.client_files(node, entry)
        except (OSError, ValueError):
            pass
        else:
            return str(node), str(entry)
    if entry.name != "pi" or entry.parent.name != "bin":
        if node_name is None:
            raise HistoryConflict("Pi verified native entry or Node is missing")
        raise HistoryConflict("Pi native package or declared entry is unverified")
    try:
        return _managed_command(entry, environment, cwd)
    except HistoryConflict:
        raise
    except (OSError, ValueError, KeyError) as error:
        raise HistoryConflict("Pi managed launcher inputs are missing or changed") from error


def plan(request):
    if not native.supported_platform():
        raise HistoryConflict("Pi managed launch requires verified Linux or macOS interfaces")
    cwd, environment, file = route(request)
    command = _command(environment, cwd)
    extension = extension_for(cwd)
    arguments = (*command, "--extension", str(extension))
    if file is not None:
        arguments += ("--session", str(file))
    return LaunchPlan(arguments, cwd, environment)
