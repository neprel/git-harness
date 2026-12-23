"""Exact registration selection for an owned OpenCode child startup."""

from pathlib import Path

from ..base import LaunchPlan
from .history import native_id

REGISTRATION = "_GIT_HARNESS_OPENCODE_REGISTRATION"


def selected_file(value: str) -> Path:
    """Consume a canonical file selection; never run path completion again."""
    path = Path(value)
    if (
        not value
        or "\0" in value
        or not path.is_absolute()
        or str(path.resolve()) != value
        or (path.exists() and not path.is_file())
    ):
        raise ValueError("OpenCode startup registration file is invalid")
    return path


def plan(request):
    path = selected_file(str(request.registration_path))
    argv = ("opencode",)
    if request.session_id is not None:
        native_id(request.session_id)
        argv += ("--session", request.session_id)
    environment = {**request.environment, REGISTRATION: str(path)}
    if request.session_id is not None:
        from ...history import HistoryStore, SourceIdentity
        from ...session import Target, native_session, read_registration
        from . import cold, origin, profile, read_context
        from .witness import reference

        target = Target(path, request.launch_directory)
        selected = None
        captured_cwd = request.launch_directory
        if path.is_file():
            data = read_registration(target)
            if (
                data["harness"] == "opencode"
                and data["opencode"]["session_id"] == request.session_id
            ):
                native = native_session(target, data)
                if native.runtime_context is not None:
                    selected = reference(native)[0].get("origin")
                    captured_cwd = native.launch_directory
        snapshot = HistoryStore(target).snapshot()
        entry = (
            snapshot.sessions.get(SourceIdentity("opencode", request.session_id).key)
            if snapshot is not None
            else None
        )
        if entry is not None and entry.history_context is not None:
            context = read_context.parse(entry.history_context, request.session_id)
            if selected is not None and selected != context.origin:
                raise ValueError("native launch origin disagrees with selected proof")
            selected, captured_cwd = context.origin, context.launch_directory
        if selected is not None and selected["database"] != ":memory:":
            _, routed = profile.selected(request.environment, selected)
            if origin.offline(selected) and entry is None:
                # A pure plan cannot run native recovery/migrations. Refuse an
                # uncheckpointed store rather than ignore a possibly pending WAL.
                wal = Path(selected["database"] + "-wal")
                if wal.exists() and wal.stat().st_size:
                    raise ValueError("native storage needs a verified actual history read")
                cold.metadata(selected, request.session_id, captured_cwd, immutable=True)
            environment = {**routed, REGISTRATION: str(path)}
    from .exit import prepare

    return LaunchPlan(argv, request.launch_directory, environment, prepare_exit=prepare)
