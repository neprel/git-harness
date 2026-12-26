"""Typed harness contract. No argparse, native formats or CLI exit codes."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Literal, Protocol, runtime_checkable

from ..delivery import DeliveryResult
from ..history import JSONValue, LossCounter, NativeCursor, PortableEvent, ProjectionBoundary
from ..processes import ProcessIdentity
from ..session import NativeSession, RuntimeOwner


class Capability(StrEnum):
    DISCOVER = "discover"
    PROBE = "probe"
    LAUNCH = "launch"
    SEND = "send"
    READ_HISTORY = "read_history"
    WRITE_HISTORY = "write_history"
    CONFIGURE = "configure"


@dataclass(frozen=True)
class Capabilities:
    supported: frozenset[Capability] = frozenset()
    tested_versions: tuple[str, ...] = ()
    # Verified session/runtime variables owned by this adapter, never auth/config.
    identity_environment: tuple[str, ...] = ()
    # Adapter can observe a verified backend after the foreground owner ends.
    probe_after_exit: bool = False


@dataclass(frozen=True)
class Unsupported:
    capability: Capability
    reason: str
    user_message: str | None = None


@dataclass(frozen=True)
class DiscoverRequest:
    launch_directory: Path
    environment: Mapping[str, str]
    session_id: str | None = None
    endpoints: Mapping[str, str] | None = None
    hook_payload: Mapping[str, JSONValue] | None = None
    # Validated read location and selected target, never saved action authority.
    history_context: str | None = None
    registration_path: Path | None = None
    timeout: float | None = None
    # This command's actual Popen child, never serialized or accepted from a descriptor.
    launch_process: ProcessIdentity | None = None


@dataclass(frozen=True)
class DiscoverResult:
    session: NativeSession
    evidence: tuple[str, ...]
    # Owning discovery may observe a remote frontend distinct from its backend.
    # Launch association only; never serialized or substituted for Native owner.
    frontend: ProcessIdentity | None = None


@dataclass(frozen=True)
class ProbeRequest:
    session: NativeSession
    timeout: float
    # Terminal prompt proof: None means empty; after paste, require exactly this
    # input and no unrelated partial text. Never submit or modify input in probe.
    expected_input: str | None = None
    # Exact selected Core file; a read locator, never native ownership proof.
    registration_path: Path | None = None


class Activity(StrEnum):
    IDLE = "idle"
    BUSY = "busy"
    WAITING = "waiting"
    OFFLINE = "offline"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ProbeResult:
    available: bool | None
    status: Activity
    reason: str
    safe_queue: bool = False
    # Adapter attestation: owned foreground text prompt is idle, not a shell or
    # approval, and input equals ProbeRequest.expected_input (None means empty).
    safe_terminal: bool = False


def probe_reason(result: ProbeResult) -> str | None:
    """Adapters provide static diagnoses, never native values or exception text."""
    reason = result.reason
    return (
        reason
        if isinstance(reason, str) and 0 < len(reason) <= 320 and reason.isprintable()
        else None
    )


@dataclass(frozen=True)
class LaunchRequest:
    launch_directory: Path
    registration_path: Path
    environment: Mapping[str, str]
    session_id: str | None = None
    timeout: float | None = None


@dataclass(frozen=True)
class LaunchPlan:
    argv: tuple[str, ...]
    cwd: Path
    environment: Mapping[str, str]
    # Adapter attestation; Core permits replacement only without shared history.
    fresh_session: bool = False
    # An owning foreground helper checkpoints after its captured native child exits.
    finalizes_history: bool = False
    # One captured-session exit step; returns a read-only checkpoint guard.
    prepare_exit: Callable[[ProbeRequest], Callable[[], None]] | None = None


@dataclass(frozen=True)
class SendRequest:
    session: NativeSession
    message: str
    timeout: float
    expected_owner: RuntimeOwner
    registration_path: Path | None = None


@dataclass(frozen=True)
class ReadHistoryRequest:
    session: NativeSession
    timeout: float
    cursor: NativeCursor | None = None
    dry_run: bool = False
    allow_empty: bool = False
    # Managed opportunities never spawn a CLI helper as a fallback reader.
    poll: bool = False
    # Parent-lifetime decoded source data only; never serialized or action authority.
    cache: dict | None = None


@dataclass(frozen=True)
class ReadHistoryResult:
    """New events plus suffix losses, or explicit full-prefix cumulative losses."""

    session: NativeSession
    events: tuple[PortableEvent, ...]
    cursor: NativeCursor
    losses: tuple[LossCounter, ...] = ()
    projection: ProjectionBoundary | None = None
    losses_cumulative: bool = False


def cached_history(request, path, load, *, branch=None, verify=None):
    """Reuse a decoded source only at unchanged file/WAL and owning branch facts."""
    import copy
    import stat

    def observation():
        result = []
        for candidate in (path, Path(str(path) + "-wal"), Path(str(path) + "-shm")):
            try:
                info = candidate.lstat()
            except FileNotFoundError:
                result.append(None)
                continue
            if not stat.S_ISREG(info.st_mode):
                return None  # The actual reader retains its precise refusal.
            result.append((info.st_dev, info.st_ino, info.st_size,
                           info.st_mtime_ns, info.st_ctime_ns))
        return tuple(result) if result[0] is not None else None

    cache = (
        request.cache if request.poll and request.cursor is None and not request.dry_run else None
    )
    if cache is None:
        return load()
    before = observation()
    key = request.session, path, branch
    previous = cache.get("source")
    if before is not None and previous is not None and previous[:2] == (key, before):
        try:
            if verify is not None:
                verify()
            if observation() != before:
                from ..history import HistoryConflict

                raise HistoryConflict("Native history changed during cached observation")
        except BaseException:
            cache.clear()
            raise
        return previous[2]
    cache.clear()
    result = load()
    if before is not None and observation() == before and isinstance(result, ReadHistoryResult):
        cache.clear()  # One selected managed source, bounded by parent lifetime.
        cache["source"] = copy.deepcopy(key), before, result
    return result


@dataclass(frozen=True)
class MissingHistory:
    """Adapter attestation that this exact native history is absent, not unreachable."""

    session: NativeSession
    reason: str = "not_found"


@dataclass(frozen=True)
class WriteHistoryRequest:
    launch_directory: Path
    environment: Mapping[str, str]
    events: tuple[PortableEvent, ...]
    projection: ProjectionBoundary
    timeout: float
    dry_run: bool = False


@dataclass(frozen=True)
class WriteHistoryResult:
    session: NativeSession
    projection: ProjectionBoundary
    verified: bool
    losses: tuple[LossCounter, ...] = ()
    # Actual owning readback, retained only in RAM until its import identities
    # are saved with the destination. Never a source-progress checkpoint.
    imported_events: tuple[PortableEvent, ...] | None = None


@dataclass(frozen=True)
class ConfigureRequest:
    launch_directory: Path
    config_directory: Path
    environment: Mapping[str, str]
    executable: tuple[str, ...]
    dry_run: bool = False


@dataclass(frozen=True)
class ConfigurationChange:
    path: Path
    action: Literal["create", "update", "unchanged"]
    description: str


@dataclass(frozen=True)
class ConfigureResult:
    changes: tuple[ConfigurationChange, ...]
    warnings: tuple[str, ...] = ()
    setup_actions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Option:
    """A declarative native option; the CLI owns parser construction."""

    command: str
    flags: tuple[str, ...]
    help: str
    value_type: Literal["text", "path", "url"] = "text"
    choices: tuple[str, ...] | None = None


@runtime_checkable
class Harness(Protocol):
    name: str
    capabilities: Capabilities

    def discover(self, request: DiscoverRequest) -> DiscoverResult | Unsupported: ...
    def probe(self, request: ProbeRequest) -> ProbeResult | Unsupported: ...
    def launch(self, request: LaunchRequest) -> LaunchPlan | Unsupported: ...
    def send(self, request: SendRequest) -> DeliveryResult | Unsupported: ...
    def read_history(
        self, request: ReadHistoryRequest
    ) -> ReadHistoryResult | MissingHistory | Unsupported: ...
    def write_history(self, request: WriteHistoryRequest) -> WriteHistoryResult | Unsupported: ...
    def configure(self, request: ConfigureRequest) -> ConfigureResult | Unsupported: ...
    def configure_options(self) -> tuple[Option, ...]: ...


def clean_environment(
    adapters: Mapping[str, Harness], environment: Mapping[str, str]
) -> dict[str, str]:
    """Remove declared inherited identity only; adapters own every native key name."""
    result = dict(environment)
    if any(
        not isinstance(key, str)
        or not key
        or "=" in key
        or "\0" in key
        or not isinstance(value, str)
        or "\0" in value
        for key, value in result.items()
    ):
        raise ValueError("invalid launch environment")
    for adapter in adapters.values():
        keys = adapter.capabilities.identity_environment
        if not isinstance(keys, tuple) or any(
            not isinstance(key, str) or not key or "=" in key or "\0" in key for key in keys
        ):
            raise ValueError("invalid adapter identity environment declaration")
        for key in keys:
            result.pop(key, None)
    return result
