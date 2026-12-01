"""Antigravity adapter; local configuration verified, remaining interfaces in review."""

import hashlib
import secrets
import shutil
from dataclasses import replace
from pathlib import Path

import psutil

from ...activation import Budget
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ..base import Activity, Capabilities, Capability, ProbeResult, Unsupported
from . import delivery, native, read_context, runtime
from .history import VERSION, session_id


class Adapter:
    name = "antigravity"
    capabilities = Capabilities(
        supported=frozenset({Capability.CONFIGURE}) if native.SUPPORTED else frozenset(),
        tested_versions=(VERSION,) if native.SUPPORTED else (),
        identity_environment=(
            runtime.REGISTRATION,
            "ANTIGRAVITY_CONVERSATION_ID",
            "ANTIGRAVITY_LS_ADDRESS",
        ),
    )

    def discover(self, request):
        if not native.SUPPORTED or not isinstance(request.hook_payload, dict):
            return Unsupported(
                Capability.DISCOVER, "Antigravity requires its configured native callback"
            )
        try:
            result = runtime.observe(request.hook_payload)
            if (
                result is None
                or result.session.launch_directory != request.launch_directory.resolve()
            ):
                raise ValueError
            if request.session_id is not None and result.session.session_id != request.session_id:
                raise ValueError
            return result
        except (OSError, ValueError, KeyError, psutil.Error, GitHarnessError):
            return Unsupported(Capability.DISCOVER, "Antigravity callback origin is unverified")

    def probe(self, request):
        if not native.SUPPORTED:
            return Unsupported(Capability.PROBE, "Antigravity native platform is unverified")
        try:
            budget = Budget(request.timeout)
            imported = read_context.origin(read_context.resolve(request.session))
            if imported and request.session.owner is None:
                if (
                    request.registration_path is not None
                    and request.registration_path != imported.target.path
                ):
                    raise ValueError
                runtime.require_inactive_profile(
                    imported.target,
                    imported.home,
                    executable=imported.client,
                    budget=Budget(request.timeout),
                )
                return ProbeResult(
                    False, Activity.OFFLINE, "Antigravity imported destination is inactive"
                )
            value = runtime.context(request.session)
            if (
                request.registration_path is not None
                and str(request.registration_path) != value["target"]
            ):
                raise ValueError
            state = runtime.current(request.session, budget.remaining())
            if state.status == Activity.IDLE and request.session.endpoints.get("tmux_pane_id"):
                from .terminal import safe_input

                safe = safe_input(replace(request, timeout=budget.remaining()), state)
                after = runtime.current(request.session, budget.remaining())
                state = replace(after, safe_terminal=safe and after == state)
            return state
        except (OSError, ValueError, TypeError, KeyError, psutil.Error, GitHarnessError):
            return ProbeResult(
                None, Activity.UNKNOWN, "Antigravity current-ID/original origin is unverified"
            )

    def send(self, request):
        if not native.SUPPORTED:
            return Unsupported(Capability.SEND, "Antigravity native platform is unverified")
        if request.expected_owner != request.session.owner:
            return DeliveryResult(
                DeliveryStatus.UNAVAILABLE, "Antigravity original owner changed", "native"
            )
        try:
            budget = Budget(request.timeout)
            state = runtime.current(request.session, budget.remaining())
        except (OSError, ValueError, TypeError, KeyError, psutil.Error, GitHarnessError):
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN, "Antigravity current conversation is unverified", "native"
            )
        if state.available is False:
            return DeliveryResult(
                DeliveryStatus.UNAVAILABLE, "Antigravity native process ended", "native"
            )
        if state.available is not True or not state.safe_queue:
            return DeliveryResult(
                DeliveryStatus.DEFERRED,
                "Antigravity native input is not currently verified",
                "native",
            )
        outcome = delivery.send_configured(replace(request, timeout=budget.remaining()))
        if outcome.status == DeliveryStatus.ACCEPTED:
            try:
                after = runtime.current(request.session, budget.remaining())
                if after.available is not True:
                    raise ValueError
            except (OSError, ValueError, TypeError, KeyError, psutil.Error, GitHarnessError):
                return DeliveryResult(
                    DeliveryStatus.UNCERTAIN,
                    "Antigravity view changed after possible admission",
                    "native",
                )
        return outcome

    def launch(self, request):
        if not native.SUPPORTED:
            return Unsupported(Capability.LAUNCH, "Antigravity native platform is unverified")
        sid = session_id(request.session_id) if request.session_id is not None else None
        from .foreground import plan, route

        try:
            cwd, environment = route(request)
        except (OSError, ValueError, TypeError, GitHarnessError):
            return Unsupported(Capability.LAUNCH, "Antigravity saved native origin is unverified")
        executable = shutil.which("agy", path=environment.get("PATH"))
        if not executable:
            return Unsupported(Capability.LAUNCH, "pinned Antigravity executable is missing")
        with Path(executable).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != native.PIN:
                return Unsupported(
                    Capability.LAUNCH, "Antigravity executable version is unverified"
                )
        server, client = (
            environment.get("ANTIGRAVITY_SERVER_CSRF_TOKEN"),
            environment.get("ANTIGRAVITY_CSRF_TOKEN"),
        )
        if server is None and client is None:
            server = client = secrets.token_urlsafe(32)
        if (
            not isinstance(server, str)
            or not server
            or server.strip() != server
            or server != client
        ):
            return Unsupported(
                Capability.LAUNCH,
                "Antigravity requires matching normal native server/client configuration",
            )
        environment.update(ANTIGRAVITY_SERVER_CSRF_TOKEN=server, ANTIGRAVITY_CSRF_TOKEN=client)
        environment[runtime.REGISTRATION] = str(request.registration_path)
        from .configuration import find_local_settings

        try:
            settings = find_local_settings(cwd)
        except (OSError, ValueError, TypeError, GitHarnessError):
            return Unsupported(Capability.LAUNCH, "Antigravity local settings are unverified")
        return plan(
            request.registration_path,
            cwd,
            environment,
            Path(executable).resolve(),
            sid,
            settings,
        )

    def read_history(self, request):
        if not native.SUPPORTED:
            return Unsupported(Capability.READ_HISTORY, "Antigravity native platform is unverified")
        from .storage import read

        return read(request)

    def write_history(self, request):
        if not native.SUPPORTED:
            return Unsupported(
                Capability.WRITE_HISTORY, "Antigravity native platform is unverified"
            )
        from .write import write

        return write(request)

    def configure(self, request):
        if not native.SUPPORTED:
            return Unsupported(Capability.CONFIGURE, "Antigravity native platform is unverified")
        from .configuration import configure

        return configure(request)

    def configure_options(self):
        return ()
