"""Direct owned Node launch with explicit generated extension and captured resume."""

import shutil
from pathlib import Path

from ...defaults import Environment
from ...history import HistoryConflict, HistoryStore, SourceIdentity
from ...invocation import installed_invocation
from ...session import NativeSession, Target, retained_native_sessions
from ..base import LaunchPlan
from . import configuration, history, native, read_context
from .history import _load, session_id
from .registration import selected_file

IDENTITY_ENVIRONMENT = (native.REGISTRATION,)


def extension_for(cwd):
    expected = configuration.render(installed_invocation())
    for directory in (cwd, *cwd.parents):
        path = directory / ".pi/extensions/git-harness.ts"
        if path.exists() or path.is_symlink():
            selected = path.resolve(strict=True)
            if native.raw_file(selected, 262144) != expected:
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


def plan(request):
    if not native.supported_platform():
        raise HistoryConflict("Pi owned launch is verified on Linux ARM only")
    cwd, environment, file = route(request)
    entry_name = shutil.which("pi", path=environment.get("PATH", ""))
    node_name = shutil.which("node", path=environment.get("PATH", ""))
    if entry_name is None or node_name is None:
        raise HistoryConflict("Pi verified native entry or Node is missing")
    node, entry = Path(node_name).resolve(strict=True), Path(entry_name).resolve(strict=True)
    native.client_files(node, entry)
    extension = extension_for(cwd)
    arguments = (str(node), str(entry), "--extension", str(extension))
    if file is not None:
        arguments += ("--session", str(file))
    return LaunchPlan(arguments, cwd, environment)
