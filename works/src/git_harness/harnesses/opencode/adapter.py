"""OpenCode adapter; unsupported operations remain explicit."""

import platform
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
from .launch import REGISTRATION


def supported_platform() -> bool:
    return sys.platform == "linux" or (sys.platform == "darwin" and platform.machine() == "x86_64")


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
        activation_ownership=supported_platform(),
    )

    def discover(self, request: DiscoverRequest) -> DiscoverResult | Unsupported:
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

    def authorize_activation(self, request):
        from ...activation import InvocationResult

        return InvocationResult()

    def enroll_activation(self, request):
        from ...activation import VerifyResult

        return VerifyResult()

    def verify_activation(self, request):
        from .witness import verify

        return verify(request)

    def configure_options(self) -> tuple[Option, ...]:
        return (
            Option(
                "init", ("--opencode-url",), "verified OpenCode server URL; otherwise absent", "url"
            ),
        )
