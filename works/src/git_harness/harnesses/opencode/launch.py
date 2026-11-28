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
    return LaunchPlan(argv, request.launch_directory, environment)
