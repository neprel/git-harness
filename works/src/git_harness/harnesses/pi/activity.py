"""Exact selected Core records and known Pi writers; no census or native launch."""

from dataclasses import dataclass

import psutil

from ...activation import _pair_equal, read_pair
from ...defaults import Environment
from ...errors import GitHarnessError
from ...history import HistoryConflict, HistoryStore, SourceIdentity
from ...session import (
    Target,
    _native_contexts,
    local_boot,
    owner_from_entry,
    process_alive,
    retained_native_sessions,
)
from ..base import ReadHistoryRequest
from . import protocol, read_context, storage


def origin(session):
    return {
        key: value
        for key, value in read_context.decode(session).items()
        if key not in {"import", "backend", "client_version"}
    }


@dataclass(frozen=True)
class Selection:
    target: Target
    store: HistoryStore
    pin: object
    pair: tuple
    references: tuple

    def unchanged(self):
        self.store.check_pin(self.pin)
        if not _pair_equal(read_pair(self.target), self.pair) or (
            retained_native_sessions(self.target, "pi") != self.references
        ):
            raise HistoryConflict("Pi selected owner/replacement records changed")


def select(request):
    session = request.session
    path = read_context.path(str(request.registration_path))
    if path.exists() and not path.is_file():
        raise HistoryConflict("Pi activity selector is not a registration file")
    target = Target(path, session.launch_directory)
    store = HistoryStore(target, Environment.from_environ({}))
    pin, pair = store.pin(), read_pair(target)
    snapshot, pending = store.snapshot(), store._pending()
    references = retained_native_sessions(target, "pi")
    selected = Selection(target, store, pin, pair, references)
    expected_origin = origin(session)
    matching = [reference for reference in references if reference.session_id == session.session_id]
    for reference in references:
        origin(reference)  # Malformed required context never becomes absence.
    for reference in matching:
        if origin(reference) != expected_origin or reference.enrollment is not None:
            raise HistoryConflict("Pi known writer has a different or unverified origin")
    if session.owner is not None:
        # The selector cannot repair/reconstruct the requested owner. Require its
        # exact existing target-bound Core proof, including captured endpoint.
        associated = any(
            reference.owner == session.owner
            and dict(reference.endpoints) == dict(session.endpoints)
            and reference.history_context == session.history_context
            for reference in matching
        )
    else:
        key = SourceIdentity("pi", session.session_id).key
        checkpoint = snapshot.sessions.get(key) if snapshot else None
        candidate = pending.get("candidate") if pending else None
        # One configured registration per target folder. Require the exact
        # existing selected descriptor plus its matching import/checkpoint;
        # an absent sibling file cannot borrow the parent's history alone.
        associated = pair[0] is not None and bool(
            checkpoint is not None
            and checkpoint.history_context == session.history_context
            or candidate is not None
            and candidate["source"] == {"harness": "pi", "session_id": session.session_id}
            and candidate.get("history_context") == session.history_context
        )
    if not associated:
        raise HistoryConflict("Pi requested native origin has no exact selected Core association")
    selected.unchanged()
    return selected


def known_activity(request, selected, budget, current):
    """Each required reference is independently live, ended, or unresolved."""
    session = request.session
    active, unresolved = False, False
    for reference in selected.references:
        budget.remaining()
        if reference.enrollment is not None:
            unresolved = True
            continue
        if reference.owner is None:
            data, proof = selected.pair
            slot = _native_contexts(selected.target, data, proof).get("pi") if data else None
            if (
                slot is None
                or slot["descriptor"]["pi"]["session_id"] != reference.session_id
                or owner_from_entry(slot["descriptor"], slot)[1] is not False
            ):
                unresolved = True
            continue
        alive = process_alive(reference.owner.process)
        if alive is False:
            # The verified installed writer/backend is this exact Node process.
            # Current/retained replacement records are checked independently.
            continue
        if alive is not True:
            unresolved = True
            continue
        try:
            current(reference, budget)
            active |= reference.session_id == session.session_id
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            RuntimeError,
            GitHarnessError,
            psutil.Error,
            protocol.ProtocolError,
        ):
            # Retiring its view/socket does not establish Node writer death.
            unresolved = True
    context = read_context.decode(session)
    backend = context.get("backend")
    if backend is not None:
        alive = False if backend["boot"] != local_boot() else process_alive(backend["process"])
        if alive is not False and not any(
            reference.owner is not None
            and reference.owner.process == backend["process"]
            and reference.session_id == session.session_id
            for reference in selected.references
        ):
            unresolved = True
        if alive is None:
            unresolved = True
    elif session.owner is None and "import" not in context:
        unresolved = True
    if session.owner is None and not active and "import" in context:
        # A projection receipt identifies a file, not its writer. Only after the
        # exact Core association/known references have been inspected can sealed
        # bytes support a fresh-import absence observation.
        storage.read_import(ReadHistoryRequest(session, budget.remaining()))
    selected.unchanged()
    budget.remaining()
    if active:
        return True
    if unresolved:
        raise HistoryConflict("Pi known writer or replacement remains unresolved")
    return False
