"""Verified Linux ARM Pi operations; native submission remains uncertain."""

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
from . import native
from .history import VERSION


class Adapter:
    name = "pi"
    capabilities = Capabilities(
        frozenset(Capability) if native.supported_platform() else frozenset(),
        tested_versions=(VERSION,) if native.supported_platform() else (),
        identity_environment=(native.REGISTRATION,),
    )

    def validate_read_context(self, selected, canonical, timeout):
        from .read_context import validate_match

        return validate_match(selected, canonical, timeout)

    def prepare_read_origin(self, selected, target, timeout):
        from .read_context import prepare_publication

        return prepare_publication(selected, target, timeout)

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

    def write_history(self, request: WriteHistoryRequest) -> WriteHistoryResult | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().write_history(request)

    def configure(self, request: ConfigureRequest) -> ConfigureResult | Unsupported:
        from .managed import ManagedAdapter

        return ManagedAdapter().configure(request)

    def configure_options(self) -> tuple[Option, ...]:
        return (Option("init", ("--pi-socket",), "verified Pi endpoint; otherwise absent", "path"),)
