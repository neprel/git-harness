"""Codex operations through required Linux/macOS contracts."""

import sys

from ...delivery import DeliveryResult
from ..base import (
    Capabilities,
    Capability,
    ConfigureRequest,
    ConfigureResult,
    DiscoverRequest,
    DiscoverResult,
    LaunchPlan,
    LaunchRequest,
    MissingHistory,
    Option,
    ProbeRequest,
    ProbeResult,
    ReadHistoryRequest,
    ReadHistoryResult,
    SendRequest,
    Unsupported,
    WriteHistoryRequest,
    WriteHistoryResult,
)
from .history import VERSION

IDENTITY_ENVIRONMENT = ("_GIT_HARNESS_CODEX_REGISTRATION", "CODEX_THREAD_ID")


def supported_platform():
    return sys.platform in {"linux", "darwin"}


def unavailable(capability):
    return Unsupported(capability, "Codex integration requires Linux or macOS interfaces")


class Adapter:
    name = "codex"
    capabilities = Capabilities(
        frozenset(Capability) if supported_platform() else frozenset(),
        tested_versions=(VERSION,) if supported_platform() else (),
        identity_environment=IDENTITY_ENVIRONMENT,
    )

    def prepare_read_origin(self, selected, target, timeout):
        from dataclasses import replace

        from . import read_context

        if selected.history_context is None:
            return selected, lambda: None
        # Client release is observation data, not part of a source location.
        return replace(
            selected, history_context=read_context.encode(selected, read_context.home(selected))
        ), lambda: None

    def discover(self, request: DiscoverRequest) -> DiscoverResult | Unsupported:
        if not supported_platform():
            return unavailable(Capability.DISCOVER)
        if request.registration_path is not None or request.history_context is not None:
            from . import api, runtime

            try:
                return runtime.discover(request)
            except (OSError, ValueError, TypeError, KeyError, api.APIError, runtime.psutil.Error):
                return Unsupported(Capability.DISCOVER, "Codex current Native root is unavailable")
        if (
            not isinstance(request.hook_payload, dict)
            or request.hook_payload.get("hook_event_name") != "SessionStart"
        ):
            return Unsupported(
                Capability.DISCOVER,
                "Codex automatic discovery requires a verified SessionStart context",
            )
        from .registration import discover_start

        return discover_start(request)

    def probe(self, request: ProbeRequest) -> ProbeResult | Unsupported:
        if not supported_platform():
            return unavailable(Capability.PROBE)
        from .runtime import OwnedAdapter

        return OwnedAdapter().probe(request)

    def launch(self, request: LaunchRequest) -> LaunchPlan | Unsupported:
        if not supported_platform():
            return unavailable(Capability.LAUNCH)
        from .launch import plan

        return plan(request)

    def send(self, request: SendRequest) -> DeliveryResult | Unsupported:
        if not supported_platform():
            return unavailable(Capability.SEND)
        from .runtime import OwnedAdapter

        return OwnedAdapter().send(request)

    def legacy_import_evidence(self, native, timeout):
        from .storage import legacy_import_evidence

        return legacy_import_evidence(native, timeout)

    def read_history(
        self, request: ReadHistoryRequest
    ) -> ReadHistoryResult | MissingHistory | Unsupported:
        if not supported_platform():
            return unavailable(Capability.READ_HISTORY)
        from .runtime import OwnedAdapter

        return OwnedAdapter().read_history(request)

    def write_history(self, request: WriteHistoryRequest) -> WriteHistoryResult | Unsupported:
        if not supported_platform():
            return unavailable(Capability.WRITE_HISTORY)
        from .runtime import OwnedAdapter

        return OwnedAdapter().write_history(request)

    def configure(self, request: ConfigureRequest) -> ConfigureResult | Unsupported:
        if not supported_platform():
            return unavailable(Capability.CONFIGURE)
        from .configuration import configure

        return configure(request)

    def configure_options(self) -> tuple[Option, ...]:
        return ()
