"""Native Claude operations; Inbox submission is separate from model completion."""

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
from . import IDENTITY_ENVIRONMENT
from .metadata import VERSION
from .supervisor import supported_platform


class Adapter:
    name = "claude"
    capabilities = Capabilities(
        frozenset(
            {
                Capability.DISCOVER,
                Capability.PROBE,
                Capability.LAUNCH,
                Capability.SEND,
                Capability.READ_HISTORY,
                Capability.WRITE_HISTORY,
                Capability.CONFIGURE,
            }
        )
        if supported_platform()
        else frozenset(),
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
        from .managed import ManagedAdapter

        return ManagedAdapter().discover(request)

    def probe(self, request: ProbeRequest) -> ProbeResult | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().probe(request)

    def launch(self, request: LaunchRequest) -> LaunchPlan | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().launch(request)

    def send(self, request: SendRequest) -> DeliveryResult | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().send(request)

    def legacy_import_evidence(self, native, timeout):
        from .storage import legacy_import_evidence

        return legacy_import_evidence(native, timeout)

    def read_history(
        self, request: ReadHistoryRequest
    ) -> ReadHistoryResult | MissingHistory | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().read_history(request)

    def cursor_lineage(self, previous, current) -> bool:
        from .history import cursor_lineage

        return cursor_lineage(previous, current)

    def write_history(self, request: WriteHistoryRequest) -> WriteHistoryResult | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().write_history(request)

    def configure(self, request: ConfigureRequest) -> ConfigureResult | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().configure(request)

    def configure_options(self) -> tuple[Option, ...]:
        return (
            Option(
                "init", ("--claude-socket",), "verified Claude endpoint; otherwise absent", "path"
            ),
        )
