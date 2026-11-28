"""Pinned native receiving-profile selection, without initialization or edits."""

from pathlib import Path

from ...activation import _private_read
from . import origin
from .api import APIError


def selected(environment, expected=None):
    """Apply the native service env overlay before selecting its managed store."""
    values = dict(environment)
    config = values.get("OPENCODE_CONFIG_DIR")
    config = (
        origin.canonical(config) if config else origin._root(values, "XDG_CONFIG_HOME", ".config")
    )
    try:
        settings = _private_read(config / "service.json")
    except FileNotFoundError:
        settings = {}
    if settings.get("disabled", False) is not False:
        raise APIError("native receiving mode is not managed")
    overlay = settings.get("env", {})
    if not isinstance(overlay, dict) or any(
        not isinstance(k, str) or not isinstance(v, str) or "\0" in k + v
        for k, v in overlay.items()
    ):
        raise APIError("native receiving environment is unverified")
    effective = {**values, **overlay}
    # Native managed registration is selected before its child overlay applies.
    # Redirecting the global roots would make that child a different profile.
    for name, fallback in (
        ("XDG_STATE_HOME", ".local/state"),
        ("XDG_DATA_HOME", ".local/share"),
        ("XDG_CONFIG_HOME", ".config"),
    ):
        if origin._root(values, name, fallback) != origin._root(effective, name, fallback):
            raise APIError("native service overlay redirects the receiving profile")
    if effective.get("OPENCODE_CONFIG_DIR") != values.get("OPENCODE_CONFIG_DIR"):
        raise APIError("native service overlay redirects configuration")
    data = origin._root(effective, "XDG_DATA_HOME", ".local/share")
    database = effective.get("OPENCODE_DB")
    if database == ":memory:":
        raise APIError("in-memory history requires its existing live backend")
    if database is None:
        # Official pinned 2.0.23 release uses the standard channel filename.
        # A known captured filename is retained rather than replacing its store.
        standard = effective.get("OPENCODE_DISABLE_CHANNEL_DB") in ("1", "true")
        database = Path(expected["database"]).name if expected and not standard else "opencode.db"
    database = str((data / database).resolve())
    result = origin.validate(
        {
            "version": 1,
            "mode": "managed",
            "service_file": str(
                origin._root(effective, "XDG_STATE_HOME", ".local/state") / "service.json"
            ),
            "database": database,
        }
    )
    if expected is not None and result != origin.validate(expected):
        raise APIError("native receiving profile differs from saved origin")
    return result, {**effective, "OPENCODE_DB": database}
