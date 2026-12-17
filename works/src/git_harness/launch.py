"""Interactive launches, independent of native formats and target init's lock."""

import math
import subprocess
import time
from collections.abc import Callable, Mapping
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import psutil

from .errors import ExitCode, GitHarnessError
from .harnesses.base import (
    Harness,
    LaunchPlan,
    LaunchRequest,
    ProbeRequest,
    ProbeResult,
    Unsupported,
    clean_environment,
)
from .history import HistoryPin, HistoryStore, SyncRequest, _fsync_directory, synchronize
from .processes import ProcessIdentity
from .session import (
    NativeSession,
    Target,
    _complete_launch_intent,
    _digest,
    _read_json,
    _remove_launch_intent,
    atomic_json,
    local_boot,
    mutation_lock,
    native_session,
    portable_predecessor,
    process_alive,
    read_registration,
    registered_owner,
    retained_native_sessions,
    valid_boot_proof,
)


def failure(code, message, status=ExitCode.UNCERTAIN):
    return GitHarnessError(code, message, status)


def registration(target: Target):
    return read_registration(target) if target.path.exists() else None


def inactive(
    native: NativeSession,
    adapters: Mapping[str, Harness],
    timeout: float,
    *,
    registration_path: Path | None = None,
) -> None:
    """An adapter must establish inactivity; a transcript is never that proof."""
    adapter = adapters.get(native.harness)
    if adapter is None:
        raise failure("unsupported", "saved harness is unsupported", ExitCode.UNSUPPORTED)
    if adapter.name != native.harness:
        raise failure("invalid_launch", "adapter registry identity disagrees", ExitCode.CONFLICT)
    try:
        result = adapter.probe(ProbeRequest(native, timeout, registration_path=registration_path))
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        raise failure("uncertain_owner", "native activity could not be verified") from error
    if isinstance(result, Unsupported) or not isinstance(result, ProbeResult):
        raise failure("uncertain_owner", "native activity is unverified")
    if result.available is True:
        raise failure("live_owner", "native session is active", ExitCode.CONFLICT)
    if result.available is not False:
        raise failure("uncertain_owner", "native activity is unknown")


def guard(
    target: Target,
    data,
    adapters,
    timeout,
    destination=None,
    *,
    store=None,
    sources=(),
    expected_history=None,
) -> None:
    from .activation import require_settled

    require_settled(target)
    if registration(target) != data:
        raise failure("owner_changed", "target registration changed", ExitCode.CONFLICT)
    if expected_history is not None:
        store.check_pin(expected_history)
    checked = set()
    referenced_sources = set()
    deadline = time.monotonic() + timeout

    def verify(native):
        reference = (
            ("enrollment", native.enrollment)
            if native.enrollment is not None
            else ("legacy", native.harness, native.session_id, native.history_context)
        )
        if reference in checked:
            return
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise failure("uncertain_owner", "native activity proof exceeded its budget")
        inactive(native, adapters, remaining, registration_path=target.path)
        if time.monotonic() > deadline:
            raise failure("uncertain_owner", "native activity proof exceeded its budget")
        checked.add(reference)
        if native.enrollment is not None:
            referenced_sources.add((native.harness, native.session_id))

    snapshot = store.snapshot() if store is not None else None
    if data is not None and not portable_predecessor(target, data, snapshot=snapshot):
        from .activation import predecessor_enrollment, supported
        from .session import _proofs

        if supported(adapters.get(data["harness"])):
            predecessor_enrollment(
                target, data, _proofs(target).get(_digest(data)), require_verified_legacy=True
            )
        owner, alive = registered_owner(target, data)
        if alive is True:
            raise failure("live_owner", "target belongs to a live runtime", ExitCode.CONFLICT)
        native = native_session(target, data, owner)
        # A dead local process does not exclude a reachable native server/writer.
        verify(native)
    # Each retained activation can name a separate logical writer, even for one SID.
    for native in retained_native_sessions(target):
        verify(native)
    candidates = list(sources)
    from .history import SourceIdentity

    if snapshot is not None:
        if snapshot.source is not None and snapshot.source.key in snapshot.sessions:
            candidates.append(snapshot.source)
        # Retained projections can still have active writers, even when they
        # are older than the authoritative source and not the selected harness.
        candidates.extend(snapshot.sessions[key].source for key in sorted(snapshot.sessions))
    if destination and destination[1] is not None:
        from .history import SourceIdentity

        candidates.append(SourceIdentity(*destination))
    for source in candidates:
        if (
            snapshot is not None
            and snapshot.version == 2
            and source.key in snapshot.portable_sessions
            and source.key not in snapshot.sessions
        ):
            continue
        key = (source.harness, source.session_id)
        entry = snapshot.sessions.get(source.key) if snapshot is not None else None
        context = entry.history_context if entry else None
        if key not in referenced_sources or context is not None:
            retained = tuple(
                native
                for native in retained_native_sessions(target, *key)
                if native.enrollment is None and native.history_context is not None
            )
            if retained:
                for native in retained:
                    if context is not None and native.history_context not in (None, context):
                        raise failure(
                            "uncertain_owner", "native proof and checkpoint contexts disagree"
                        )
                    verify(replace(native, history_context=context or native.history_context))
            else:
                verify(NativeSession(*key, target.launch_directory, history_context=context))
    if store is not None and store.snapshot() != snapshot:
        raise failure(
            "history_changed", "canonical source changed during launch checks", ExitCode.CONFLICT
        )
    if expected_history is not None:
        store.check_pin(expected_history)
    if registration(target) != data:
        raise failure("owner_changed", "target registration changed", ExitCode.CONFLICT)


@dataclass(frozen=True)
class PreparedLaunch:
    harness: str
    session_id: str | None
    plan: LaunchPlan | None
    migration: bool = False
    revision: int = 0
    history_pin: HistoryPin | None = None


def prepare(target, store, adapters, environment, harness, timeout, *, preview, warning):
    inspect_intent(target)
    data = registration(target)
    selected = harness or (data["harness"] if data else None)
    if selected is None:
        raise failure("invalid_launch", "a new target requires --harness", ExitCode.INVALID)
    adapter = adapters.get(selected)
    if adapter is None:
        raise failure("unsupported", "selected harness is unsupported", ExitCode.UNSUPPORTED)
    if adapter.name != selected:
        raise failure("invalid_launch", "adapter registry identity disagrees", ExitCode.CONFLICT)
    saved = data.get(selected, {}).get("session_id") if data else None
    guard(target, data, adapters, timeout, (selected, saved), store=store)
    session_id, migration, revision = saved, False, 0

    # Resolve the adapter's positively verified empty-session exception before
    # sync attempts to read an ID that never acquired native history.
    plan = None
    snapshot = store.snapshot()
    empty = snapshot is None or not (
        snapshot.source is not None
        or snapshot.events
        or snapshot.sessions
        or snapshot.losses
        or snapshot.revision
        or snapshot.pending_import
    )
    if empty and saved is not None and data["harness"] == selected:
        pin = store.pin()
        try:
            with nullcontext() if preview else store.unchanged(pin, timeout):
                candidate = adapter.launch(
                    LaunchRequest(
                        target.launch_directory,
                        target.path,
                        clean_environment(adapters, environment),
                        saved,
                    )
                )
                store.check_pin(pin)
        except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
            raise failure(
                "launch_unavailable", "native launch plan could not be prepared"
            ) from error
        if isinstance(candidate, LaunchPlan) and candidate.fresh_session is True:
            plan = candidate

    def before_materialize(source, destination):
        guard(
            target,
            data,
            adapters,
            timeout,
            (destination.harness, destination.session_id) if destination else (selected, saved),
            store=store,
            sources=(source,) if source is not None else (),
        )

    verified_empty_launch = plan is not None
    if verified_empty_launch:
        context = (
            store.preview()
            if preview
            else store.writer(
                create=True,
                timeout=timeout,
                guard=lambda: guard(
                    target, data, adapters, timeout, (selected, saved), store=store
                ),
            )
        )
        with context as writer:
            current = writer.snapshot
            if (
                current.source is not None
                or current.events
                or current.sessions
                or current.losses
                or current.revision
                or current.pending_import
            ):
                raise failure("history_changed", "empty-session history changed during planning")
            history_pin = store.pin()
        session_id = None
    else:
        result = synchronize(
            store,
            adapters,
            environment,
            SyncRequest(timeout, harness=selected, dry_run=preview, enable=True),
            warning=warning,
            before_materialize=before_materialize,
        )
        history_pin = result.history_pin
        if result.history_status != "disabled":
            session_id, migration, revision = (
                result.target_session_id,
                result.would_materialize,
                result.revision,
            )
            if result.source_missing and not revision:
                raise failure(
                    "no_history",
                    "saved native context is missing and no canonical history exists",
                    ExitCode.UNAVAILABLE,
                )
            if result.native_missing and not revision:
                raise failure(
                    "no_history",
                    "requested native context is missing and cannot be restored",
                    ExitCode.UNAVAILABLE,
                )
    store.check_pin(history_pin)
    guard(
        target,
        data,
        adapters,
        timeout,
        (selected, session_id),
        store=store,
        expected_history=history_pin,
    )
    if migration and preview:
        return data, PreparedLaunch(selected, None, None, True, revision, history_pin)
    try:
        if plan is None:
            cleaned = clean_environment(adapters, environment)
            plan = adapter.launch(
                LaunchRequest(target.launch_directory, target.path, cleaned, session_id)
            )
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        raise failure("launch_unavailable", "native launch plan could not be prepared") from error
    if isinstance(plan, Unsupported):
        raise failure("unsupported", "native launch is unsupported", ExitCode.UNSUPPORTED)
    if (
        not isinstance(plan, LaunchPlan)
        or type(plan.fresh_session) is not bool
        or not isinstance(plan.argv, tuple)
        or not plan.argv
        or any(not isinstance(v, str) or "\0" in v for v in plan.argv)
        or not plan.argv[0]
        or not isinstance(plan.cwd, Path)
        or plan.cwd.resolve() != target.launch_directory
    ):
        raise failure(
            "invalid_launch", "adapter returned an invalid launch plan", ExitCode.CONFLICT
        )
    if plan.fresh_session:
        if not verified_empty_launch or migration or saved is None or data["harness"] != selected:
            raise failure("invalid_launch", "fresh launch cannot replace shared history")
        session_id = None
    try:
        # Validate without removing intentional identity freshly supplied by the adapter.
        clean_environment({}, plan.environment)
    except (ValueError, TypeError) as error:
        raise failure(
            "invalid_launch", "adapter launch environment is invalid", ExitCode.CONFLICT
        ) from error
    if registration(target) != data:
        raise failure("owner_changed", "target changed during launch planning", ExitCode.CONFLICT)
    store.check_pin(history_pin)
    if plan.fresh_session:
        warning(f"{selected} has no saved native history; starting a new empty session")
    return data, PreparedLaunch(selected, session_id, plan, migration, revision, history_pin)


def publish_intent(target, intent):
    atomic_json(intent_path(target), intent)
    _fsync_directory(target.runtime_directory)


def intent_path(target):
    return target.runtime_directory / "launch.json"


def inspect_intent(target) -> None:
    """Never retry an unknown spawn outcome or a surviving owned child."""
    path = intent_path(target)
    if not path.exists():
        return
    try:
        data = _read_json(path)
        if (
            type(data.get("version")) is not int
            or data["version"] != 1
            or not valid_boot_proof(data["boot"])
        ):
            raise ValueError
        if data["boot"] != local_boot():
            return  # Proof from a different boot cannot represent a live child.
        child = data.get("child")
        if child is None:
            raise failure("uncertain_launch", "a previous launch outcome is unverified")
        if set(child) != {"pid", "created_at"}:
            raise ValueError
        identity = ProcessIdentity(**child)
        if (
            type(identity.pid) is not int
            or identity.pid <= 0
            or type(identity.created_at) not in {int, float}
            or not math.isfinite(identity.created_at)
            or identity.created_at <= 0
        ):
            raise ValueError
        alive = process_alive(identity)
        if alive is True:
            raise failure("live_launch", "a previous launched process is active", ExitCode.CONFLICT)
        if alive is None:
            raise failure("uncertain_launch", "a previous launched process is unverified")
    except (KeyError, ValueError, TypeError) as error:
        raise failure("uncertain_launch", "local launch proof is invalid") from error


@contextmanager
def launch_lease(target: Target):
    # Different OS lease from target mutation: the child init hook must be able
    # to acquire the target lock while this parent waits interactively.
    # mkdir(parents=True) below applies its private mode only to the leaf.
    target.runtime_directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    lease_target = Target(target.runtime_directory / "launch-lease.json", target.launch_directory)
    with ExitStack() as stack:
        try:
            stack.enter_context(mutation_lock(lease_target, 0))
        except GitHarnessError as error:
            if error.code == "lock_timeout":
                raise failure(
                    "launch_busy", "another launch is in progress", ExitCode.CONFLICT
                ) from error
            raise
        inspect_intent(target)
        yield


def _associated(owner, child: ProcessIdentity | None) -> bool:
    if owner is None or child is None:
        return False
    if owner.process == child:
        return True
    try:
        process = psutil.Process(owner.process.pid)
        return process.create_time() == owner.process.created_at and any(
            p.pid == child.pid and p.create_time() == child.created_at for p in process.parents()
        )
    except psutil.Error:
        return False


def initialized(target, before, prepared, child) -> bool:
    """Require fresh local runtime proof associated with this exact child."""
    data = registration(target)
    if data is None or data == before or data["harness"] != prepared.harness:
        return False
    if (
        prepared.session_id is not None
        and data[prepared.harness]["session_id"] != prepared.session_id
    ):
        return False
    owner, _ = registered_owner(target, data)
    return _associated(owner, child)


def interactive(
    target: Target,
    store: HistoryStore,
    adapters: Mapping[str, Harness],
    environment: Mapping[str, str],
    harness: str | None,
    timeout: float,
    *,
    warning: Callable[[str], None],
) -> int:
    with launch_lease(target):
        data, prepared = prepare(
            target, store, adapters, environment, harness, timeout, preview=False, warning=warning
        )
        with store.unchanged(prepared.history_pin, timeout), mutation_lock(target, timeout):
            guard(
                target,
                data,
                adapters,
                timeout,
                (prepared.harness, prepared.session_id),
                store=store,
                expected_history=prepared.history_pin,
            )
            if prepared.history_pin.index_sha256 is not None and not prepared.plan.fresh_session:
                verification = synchronize(
                    store,
                    adapters,
                    environment,
                    SyncRequest(
                        timeout,
                        harness=prepared.harness,
                        session_id=prepared.session_id,
                        dry_run=True,
                        enable=False,
                    ),
                    _read_dry_run=False,
                )
                if verification.changed or verification.target_session_id != prepared.session_id:
                    raise failure(
                        "history_changed",
                        "native context changed after launch planning",
                        ExitCode.CONFLICT,
                    )
                guard(
                    target,
                    data,
                    adapters,
                    timeout,
                    (prepared.harness, prepared.session_id),
                    store=store,
                    expected_history=prepared.history_pin,
                )
            parent = psutil.Process()
            intent = {
                "version": 1,
                "boot": local_boot(),
                "parent": asdict(ProcessIdentity(parent.pid, parent.create_time())),
                "child": None,
                "previous": _digest(data) if data is not None else None,
                "harness": prepared.harness,
                "session_id": prepared.session_id,
            }
            publish_intent(target, intent)
            try:
                child = subprocess.Popen(
                    prepared.plan.argv,
                    cwd=prepared.plan.cwd,
                    env=dict(prepared.plan.environment),
                    close_fds=True,
                )  # Inherited terminal I/O and process group, never shell=True.
            except OSError:
                intent_path(target).unlink(missing_ok=True)
                raise
            identity = None
            try:
                process = psutil.Process(child.pid)
                identity = ProcessIdentity(child.pid, process.create_time())
                intent["child"] = asdict(identity)
                publish_intent(target, intent)
            except (psutil.Error, OSError):
                # Spawn succeeded: preserve its native exit status even if proof
                # publication failed. Unknown intent blocks an unsafe later retry.
                warning("launched process ownership could not be recorded")
        deadline, registered, warned = time.monotonic() + timeout, False, False
        while True:
            try:
                if not registered:
                    try:
                        with mutation_lock(target, 0):
                            registered = initialized(target, data, prepared, identity)
                            if registered:
                                published = registration(target)
                                native = native_session(
                                    target, published, registered_owner(target, published)[0]
                                )
                                _complete_launch_intent(
                                    target, data, native, published, intent, native.enrollment
                                )
                    except (GitHarnessError, OSError):
                        registered = False
                code = child.poll()
                if (
                    not registered
                    and not warned
                    and (time.monotonic() >= deadline or code is not None)
                ):
                    warning(
                        "native integration did not confirm init; "
                        "configure its first-start hook or extension"
                    )
                    warned = True
                if code is not None:
                    # The foreground child's lifetime is independent of the init budget.
                    if identity is not None:
                        try:
                            with mutation_lock(target, 0):
                                removed = _remove_launch_intent(target, intent)
                                path = intent_path(target)
                                if not removed and (path.exists() or path.is_symlink()):
                                    warning("completed launch proof could not be removed")
                        except (OSError, ValueError, GitHarnessError):
                            warning("completed launch proof could not be removed")
                    return code if code >= 0 else 128 - code
                time.sleep(0.01)
            except KeyboardInterrupt:
                # The inherited terminal group receives Ctrl+C together. Wait for
                # the child's native status instead of returning the parent's.
                continue
