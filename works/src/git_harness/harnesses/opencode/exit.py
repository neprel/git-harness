"""Settle only the captured managed SID before Core's guarded checkpoint."""

import time

import psutil

from ... import local_state
from ...errors import ExitCode, GitHarnessError
from ...runtime import Budget
from ...session import (
    Target,
    local_boot,
    native_session,
    process_alive,
    read_registration,
    registered_owner,
)
from . import origin, read_context, witness
from .api import APIError


def prepare(request):
    """One optional interrupt, then read-only guards; never pause a shared server."""
    native = request.session
    budget = Budget(request.timeout)

    def unavailable():
        return GitHarnessError(
            "native_exit_unavailable",
            "original native session could not be settled for checkpoint",
            ExitCode.UNCERTAIN,
        )

    try:
        if (
            request.registration_path is None
            or native.owner is None
            or not native.owner.generation
            or process_alive(native.owner.process) is not False
        ):
            raise unavailable()
        target = Target(request.registration_path, native.launch_directory)
        reservation = local_state.launch_record(target)
        parent = psutil.Process()
        if reservation is None or reservation["parent"] != {
            "pid": parent.pid,
            "created_at": parent.create_time(),
        }:
            raise unavailable()
        value, backend = witness.reference(native)
        selected = value.get("origin")
        if selected is None:
            raise unavailable()
        client, actual = read_context.bound_client(native)
        if actual != backend:
            raise unavailable()

        def associated():
            budget.remaining()
            data = read_registration(target)
            captured = local_state.launch_record(target)
            if (
                registered_owner(target, data)[0] != native.owner
                or native_session(target, data, native.owner) != native
                or captured is None
                or captured != reservation
                or process_alive(native.owner.process) is not False
                or captured["boot"] != local_boot()
                or captured.get("finalizing") is not True
                or captured.get("receipt") is None
                or local_state.native(target, captured["receipt"]) != native
                or process_alive(local_state.identity(captured["parent"])) is not True
                or process_alive(backend) is not True
            ):
                raise unavailable()
            origin.recheck(selected, backend, client)

        def busy():
            associated()
            active = client.busy(native.session_id, native.launch_directory, budget.remaining())
            associated()
            if type(active) is not bool:
                raise unavailable()
            return active

        if busy():
            # Acceptance is not settlement. Never retry an ambiguous POST.
            client.interrupt(native.session_id, native.launch_directory, budget.remaining())
            while busy():
                time.sleep(min(0.01, budget.remaining()))

        def guard():
            try:
                if busy():
                    raise unavailable()  # Observed restart never gets a second interrupt.
            except (APIError, OSError, ValueError, psutil.Error) as error:
                raise unavailable() from error

        return guard
    except (APIError, OSError, ValueError, psutil.Error) as error:
        raise unavailable() from error
