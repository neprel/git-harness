"""Pi read-origin equality excludes old process and diagnostic-only fields."""

from . import read_context


def origin(session):
    return {
        key: value for key, value in read_context.decode(session).items()
        if key not in {"import", "backend", "client_version"}
    }


def unlaunched_import(request, budget):
    """Qualify only Core's exact pending sealed file, never a current SDK view."""
    import os
    from dataclasses import asdict

    from ...history import HistoryConflict, HistoryStore, SourceIdentity, _boundary
    from ...session import Target, read_registration, same_registration
    from ..base import ReadHistoryRequest
    from . import storage

    native = request.session
    context = read_context.decode(native)
    if (native.owner is not None or native.endpoints or native.runtime_context is not None
            or "backend" in context or "import" not in context
            or request.registration_path is None):
        raise HistoryConflict("Pi unlaunched import has no exact candidate association")
    target = Target(read_context.path(str(request.registration_path)), native.launch_directory)
    store = HistoryStore(target)
    pin, data = store.pin(), read_registration(target)
    snapshot, pending = store.snapshot(), store._pending()
    source = SourceIdentity("pi", native.session_id)
    candidate = pending.get("candidate") if pending else None
    if (snapshot is None or pending is None or pending["harness"] != "pi"
            or candidate is None or candidate["source"] != asdict(source)
            or candidate.get("history_context") != native.history_context
            or pending["boundary"] != asdict(snapshot.boundary)
            or context["import"]["projection"] != pending["boundary"]
            or source.key in snapshot.sessions or source.key in snapshot.portable_sessions
            or data.get("pi", {}).get("session_id") == native.session_id):
        raise HistoryConflict("Pi sealed candidate differs from its pending import")
    path = context["session_file"]
    before = path.stat()
    if before.st_uid != os.getuid() or before.st_size != context["import"]["byte_offset"]:
        raise HistoryConflict("Pi candidate is not its complete sealed projection")
    result = storage.read_import(ReadHistoryRequest(native, budget.remaining()))
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    if (any(getattr(before, key) != getattr(after, key) for key in fields)
            or result.projection != _boundary(pending["boundary"])
            or not same_registration(read_registration(target), data)):
        raise HistoryConflict("Pi sealed candidate changed during observation")
    store.check_pin(pin)
    budget.remaining()
    return True
