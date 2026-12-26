"""Settle only the captured managed SID before Core's guarded checkpoint."""

import time

import psutil

from ...errors import ExitCode, GitHarnessError
from ...runtime import Budget
from ...session import (
    Target,
    process_alive,
    read_registration,
    same_registration,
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
            or native.harness != "opencode"
            or native.owner is None
            or process_alive(native.owner.process) is not False
        ):
            raise unavailable()
        target = Target(request.registration_path, native.launch_directory)
        before = read_registration(target)
        if (
            before["agent_id"] != native.owner.agent_id
            or before["harness"] != "opencode"
            or before["opencode"].get("session_id") != native.session_id
            or any(
                before["opencode"].get(key) != native.endpoints.get(key)
                for key in ("socket", "url")
            )
        ):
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
            if (
                not same_registration(data, before)
                or process_alive(native.owner.process) is not False
                or process_alive(backend) is not True
            ):
                raise unavailable()
            origin.recheck(selected, backend, client)
            if not same_registration(read_registration(target), before):
                raise unavailable()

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
