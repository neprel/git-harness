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
        from ...runtime import Budget
        from ...session import Target, retained_native_sessions
        from . import cold, profile, read_context

        target = Target(path, request.launch_directory)
        origins = set()
        for native in retained_native_sessions(target, "opencode", request.session_id):
            if native.history_context is not None:
                context = read_context.parse(
                    read_context.data_only(native).history_context,
                    request.session_id,
                )
                origins.add((tuple(sorted(context.origin.items())), context.launch_directory))
        if len(origins) > 1:
            raise ValueError("native launch origins disagree")
        if origins:
            fields, captured_cwd = origins.pop()
            selected = dict(fields)
            if selected["database"] != ":memory:":
                _, routed = profile.selected(request.environment, selected)
                cold.metadata(
                    selected,
                    request.session_id,
                    captured_cwd,
                    budget=Budget(request.timeout) if request.timeout is not None else None,
                )
                environment = {**routed, REGISTRATION: str(path)}
    from .exit import prepare

    return LaunchPlan(argv, request.launch_directory, environment, prepare_exit=prepare)
