"""Read a stable native prefix only through its captured live backend."""

from dataclasses import replace
from pathlib import Path

import psutil

from ...activation import Budget, namespace
from ...errors import ExitCode, GitHarnessError
from ...session import local_boot, process_alive
from ..base import MissingHistory, ReadHistoryResult
from . import origin, read_context
from .api import APIError, SessionAbsent
from .read_context import enrolled_client as native_client
from .witness import reference


def read(request):
    native = request.session
    try:
        budget = Budget(request.timeout)
        enrolled = native.enrollment
        context = (
            read_context.parse(native.history_context, native.session_id)
            if native.history_context is not None
            else None
        )
        selected_origin = context.origin if context else None
        if native.harness != "opencode":
            raise ValueError("native history context differs")
        if enrolled is not None:
            key = enrolled.owner.key
            if (
                key.harness != native.harness
                or key.session_id != native.session_id
                or Path(key.launch_directory) != native.launch_directory.resolve()
                or key.boot != local_boot()
                or key.namespace != namespace()
                or (context is not None and context.launch_directory != native.launch_directory)
            ):
                raise ValueError("native history context differs")
            value, _ = reference(enrolled)
            captured = value.get("origin")
            if captured is not None:
                if selected_origin is not None and selected_origin != captured:
                    raise ValueError("native history origin differs")
                selected_origin = captured
            client, backend = native_client(enrolled)
        elif context is not None:
            native = replace(native, launch_directory=context.launch_directory)
            client, backend = origin.connect(context.origin, instance=context.instance)
        else:
            raise ValueError("native history has no saved context")
        if context is not None and context.instance is not None and context.instance != backend:
            raise ValueError("native in-memory instance differs")
        prefix = (
            {"imported_cursor": context.imported_cursor}
            if context and context.imported_cursor
            else {}
        )
        missing = False
        try:
            snapshot = client.export(
                native.session_id,
                native.launch_directory,
                budget.remaining(),
                cursor=request.cursor,
                **prefix,
            )
        except SessionAbsent as error:
            if error.session_id != native.session_id:
                raise
            missing = True
        if process_alive(backend) is not True:
            raise ValueError("native history backend changed")
        if selected_origin is not None:
            origin.recheck(selected_origin, backend, client)
            if native.history_context is None:
                native = replace(
                    native,
                    history_context=read_context.encode(
                        selected_origin, native.launch_directory, backend=backend
                    ),
                )
        budget.remaining()
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        psutil.Error,
        APIError,
    ) as error:
        # A transport error or generic404 is not an attestation of missing history.
        raise GitHarnessError(
            "native_history_unavailable",
            "OpenCode history context or export is unverified",
            ExitCode.UNCERTAIN,
        ) from error
    if missing:
        return MissingHistory(native)
    return ReadHistoryResult(
        native,
        snapshot.events,
        snapshot.cursor,
        losses=snapshot.losses,
        projection=context.projection if context else None,
    )
