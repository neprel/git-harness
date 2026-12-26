"""OpenCode adapter; unsupported operations remain explicit."""

import sys

from ...delivery import DeliveryResult
from ...errors import ExitCode, GitHarnessError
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
from .launch import REGISTRATION


def supported_platform() -> bool:
    return sys.platform in {"linux", "darwin"}


class Adapter:
    name = "opencode"
    capabilities = Capabilities(
        frozenset(
            {
                Capability.PROBE,
                Capability.CONFIGURE,
                Capability.SEND,
                Capability.LAUNCH,
                Capability.READ_HISTORY,
                Capability.WRITE_HISTORY,
            }
        )
        if supported_platform()
        else frozenset(),
        ("2.0.23",) if supported_platform() else (),
        identity_environment=(REGISTRATION,),
        probe_after_exit=True,
    )

    def prepare_read_origin(self, selected, target, timeout):
        from .read_context import data_only

        return data_only(selected), lambda: None

    def discover(self, request: DiscoverRequest) -> DiscoverResult | Unsupported:
        if (
            request.registration_path is not None
            or request.history_context is not None
            or request.launch_process is not None
        ):
            from . import witness

            try:
                return witness.discover(request)
            except (
                OSError,
                ValueError,
                TypeError,
                KeyError,
                RuntimeError,
                NotImplementedError,
                GitHarnessError,
                witness.APIError,
                witness.psutil.Error,
            ):
                return Unsupported(Capability.DISCOVER, "OpenCode current frontend is unavailable")
        if request.session_id and self.capabilities.supported:
            raise GitHarnessError(
                "unsupported",
                "OpenCode registration requires its native plugin",
                ExitCode.UNSUPPORTED,
            )
        return Unsupported(Capability.DISCOVER, "opencode discover is not implemented")

    def probe(self, request: ProbeRequest) -> ProbeResult | Unsupported:
        from .witness import WitnessAdapter

        return WitnessAdapter().probe(request)

    def launch(self, request: LaunchRequest) -> LaunchPlan | Unsupported:
        if supported_platform():
            from .launch import plan

            return plan(request)
        return Unsupported(Capability.LAUNCH, "opencode launch is not implemented")

    def send(self, request: SendRequest) -> DeliveryResult | Unsupported:
        from .send import send

        return send(request)

    def legacy_import_evidence(self, native, timeout):
        from .read_context import legacy_import_evidence

        return legacy_import_evidence(native, timeout)

    def read_history(
        self, request: ReadHistoryRequest
    ) -> ReadHistoryResult | MissingHistory | Unsupported:
        if supported_platform():
            from .read import read

            return read(request)
        return Unsupported(Capability.READ_HISTORY, "opencode read_history is not implemented")

    def write_history(self, request: WriteHistoryRequest) -> WriteHistoryResult | Unsupported:
        if supported_platform():
            from .write import write

            return write(request)
        return Unsupported(Capability.WRITE_HISTORY, "opencode write_history is not implemented")

    def configure(self, request: ConfigureRequest) -> ConfigureResult | Unsupported:
        from .configuration import configure

        return configure(request)

    def configure_options(self) -> tuple[Option, ...]:
        return (
            Option(
                "init", ("--opencode-url",), "verified OpenCode server URL; otherwise absent", "url"
            ),
        )
