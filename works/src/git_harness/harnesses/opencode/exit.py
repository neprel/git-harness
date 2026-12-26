"""Validate a detached frontend before checkpointing its retained source."""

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
    """Read-only guards; view exit never interrupts server-owned session work."""
    native = request.session
    budget = Budget(request.timeout)

    def unavailable():
        return GitHarnessError(
            "native_exit_unavailable",
            "original native view could not be verified for checkpoint",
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

        associated()

        def guard():
            try:
                associated()
            except (APIError, OSError, ValueError, psutil.Error) as error:
                raise unavailable() from error

        return guard
    except (APIError, OSError, ValueError, psutil.Error) as error:
        raise unavailable() from error
