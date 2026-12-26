"""Read a stable native prefix only through its captured live backend."""

import os
from dataclasses import replace

import psutil

from ...errors import ExitCode, GitHarnessError
from ...runtime import Budget
from ...session import process_alive
from ..base import MissingHistory, ReadHistoryResult
from . import cold, origin, read_context
from .api import APIError, SessionAbsent
from .read_context import bound_client as native_client
from .witness import reference


def _cold(request, native, selected, context, budget):
    if request.dry_run or request.poll or selected is None or selected["database"] == ":memory:":
        raise APIError("native cold read is not authorized or inactive")
    environment = dict(os.environ)
    snapshot = cold.transfer(
        selected,
        native.launch_directory,
        environment,
        budget,
        native.session_id,
        cursor=request.cursor,
        imported_cursor=context.imported_cursor if context else None,
    )
    if native.history_context is None:
        native = replace(
            native, history_context=read_context.encode(selected, native.launch_directory)
        )
    return ReadHistoryResult(
        native,
        snapshot.events,
        snapshot.cursor,
        snapshot.losses,
        context.projection if context else None,
    )


def read(request):
    native = request.session
    if native.history_context is not None:
        native = read_context.data_only(native)
    try:
        budget = Budget(request.timeout)
        context = (
            read_context.parse(native.history_context, native.session_id)
            if native.history_context is not None
            else None
        )
        selected_origin = context.origin if context else None
        if request.cache is not None and selected_origin is not None:
            from pathlib import Path

            from ..base import cached_history

            if selected_origin["database"] != ":memory:":
                return cached_history(
                    replace(request, session=native),
                    Path(selected_origin["database"]),
                    lambda: read(replace(request, cache=None)),
                )
        if native.harness != "opencode":
            raise ValueError("native history context differs")
        if native.runtime_context is not None:
            value, _ = reference(native)
            if (
                context is not None
                and value.get("origin") is not None
                and value["origin"] != context.origin
            ):
                raise ValueError("native history origin differs")
            selected_origin = value.get("origin") or selected_origin
            try:
                client, backend = native_client(native)
            except (OSError, APIError, psutil.Error):
                return _cold(request, native, selected_origin, context, budget)
        elif context is not None:
            native = replace(native, launch_directory=context.launch_directory)
            try:
                client, backend = origin.connect(context.origin, instance=context.instance)
            except (OSError, APIError, psutil.Error):
                return _cold(request, native, selected_origin, context, budget)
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
        return MissingHistory(
            native,
            "empty"
            if request.allow_empty
            and request.cursor is None
            and native.owner is not None
            and process_alive(native.owner.process) is False
            else "not_found",
        )
    return ReadHistoryResult(
        native,
        snapshot.events,
        snapshot.cursor,
        losses=snapshot.losses,
        projection=context.projection if context else None,
    )
