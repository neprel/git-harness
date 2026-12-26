"""Pi read-origin equality excludes old process and diagnostic-only fields."""

from . import read_context


def origin(session):
    return {
        key: value for key, value in read_context.decode(session).items()
        if key not in {"import", "backend", "client_version"}
    }
