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
    probe_reason,
)
from .history import HistoryPin, HistoryStore, SourceIdentity, SyncRequest, synchronize
from .processes import ProcessIdentity
from .session import (
    NativeSession,
    Target,
    _digest,
    _read_json,
    _remove_launch_intent,
    local_boot,
    mutation_lock,
    native_session,
    portable_predecessor,
    process_alive,
    read_registration,
    registered_owner,
    retained_native_sessions,
    same_registration,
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
    reason = probe_reason(result)
    detail = f": {reason}" if reason else ""
    if result.available is True:
        raise GitHarnessError(
            "live_owner",
            "native session is active" + detail,
            ExitCode.CONFLICT,
            user_message=(
                "Cannot switch: the session is still active. "
                "Finish or interrupt its work in the client, then retry."
            ),
        )
    if result.available is not False:
        raise failure("uncertain_owner", "native activity is unknown" + detail)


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
    if not same_registration(registration(target), data):
        raise failure("owner_changed", "target registration changed", ExitCode.CONFLICT)
    if expected_history is not None:
        store.check_pin(expected_history)
    checked = set()
    referenced_sources = set()
    deadline = time.monotonic() + timeout

    def verify(native):
        reference = (
            native.harness,
            native.session_id,
            native.history_context,
            native.runtime_context,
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
        referenced_sources.add((native.harness, native.session_id))

    snapshot = store.snapshot() if store is not None else None
    if data is not None and not portable_predecessor(target, data, snapshot=snapshot):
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
                if native.history_context is not None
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
    if not same_registration(registration(target), data):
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
        raise failure("unsupported", plan.reason, ExitCode.UNSUPPORTED)
    if (
        not isinstance(plan, LaunchPlan)
        or type(plan.fresh_session) is not bool
        or type(plan.finalizes_history) is not bool
        or (
            plan.prepare_exit is not None
            and (not callable(plan.prepare_exit) or plan.finalizes_history)
        )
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
    if not same_registration(registration(target), data):
        raise failure("owner_changed", "target changed during launch planning", ExitCode.CONFLICT)
    store.check_pin(history_pin)
    if plan.fresh_session:
        warning(f"{selected} has no saved native history; starting a new empty session")
    return data, PreparedLaunch(selected, session_id, plan, migration, revision, history_pin)


def publish_intent(target, intent):
    from . import local_state

    prior = local_state.launch_record(target)
    if (
        prior is not None
        and intent.get("child") is not None
        and prior["parent"] == intent["parent"]
    ):
        intent = {**prior, **intent}
    local_state.write_launch(target, intent)


def intent_path(target):
    return target.runtime_directory / "launch.json"


def inspect_intent(target) -> None:
    """Never retry an unknown spawn outcome or a surviving owned child."""
    from . import local_state

    data = local_state.launch_record(target)
    legacy = data is None
    path = intent_path(target)  # Existing old launch files remain read-only compatibility input.
    if data is None and not path.exists():
        return
    try:
        data = data if data is not None else _read_json(path)
        if (
            legacy and (type(data.get("version")) is not int or data["version"] != 1)
        ) or not valid_boot_proof(data["boot"]):
            raise ValueError
        if data["boot"] != local_boot():
            return  # Proof from a different boot cannot represent a live child.
        child = data.get("native_child") or data.get("helper") or data.get("child")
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
    from . import local_state

    data = registration(target)
    if data is None or data["harness"] != prepared.harness or child is None:
        return False
    if (
        prepared.session_id is not None
        and data[prepared.harness]["session_id"] != prepared.session_id
    ):
        return False
    owner, alive = registered_owner(target, data)
    captured = local_state.launch_record(target)
    return bool(
        owner is not None
        and owner.generation
        and alive is True
        and _associated(owner, child)
        and captured is not None
        and captured["boot"] == local_boot()
        and captured.get("child") == asdict(child)
        and (
            same_registration(captured.get("previous"), before)
            if isinstance(captured.get("previous"), dict) or before is None
            else captured.get("previous") == _digest(before)
        )
        and captured.get("receipt") is not None
        and local_state.native(target, captured["receipt"]) == native_session(target, data, owner)
    )


def wait_registration(target, before, prepared, child, identity, intent):
    """Observe only until a fresh committed receipt/current owner or child exit."""
    from . import local_state

    while child.poll() is None:
        try:
            captured = local_state.launch_record(target)
            if (
                captured is not None
                and captured["parent"] == intent["parent"]
                and captured.get("child") == intent.get("child")
                and captured["boot"] == local_boot()
                and captured.get("receipt") is not None
                and initialized(target, before, prepared, identity)
            ):
                receipt = local_state.native(target, captured["receipt"])
                data = read_registration(target)
                owner, alive = registered_owner(target, data)
                if (
                    owner is not None
                    and alive is True
                    and owner == receipt.owner
                    and local_state.generation(asdict(owner))
                    != local_state.pending_generation(target, local_state.load(target))
                    and data["harness"] == receipt.harness
                    and data[receipt.harness]["session_id"] == receipt.session_id
                ):
                    native = native_session(target, data, owner)
                    if native.launch_directory == receipt.launch_directory:
                        return native
        except (OSError, ValueError, GitHarnessError):
            pass  # An in-progress publication is not a completed registration.
        except KeyboardInterrupt:
            continue
        try:
            child.wait(timeout=0.05)
        except subprocess.TimeoutExpired:
            pass
        except KeyboardInterrupt:
            continue  # The native foreground group also received the signal.
    return None


def reserve_exit(target, native, timeout):
    """Reserve the existing managed receipt; never hold its lock during native I/O."""
    from . import local_state

    with mutation_lock(target, timeout):
        captured = local_state.launch_record(target)
        process = psutil.Process()
        identity = ProcessIdentity(process.pid, process.create_time())
        data = read_registration(target)
        if (
            native.owner is None
            or not native.owner.generation
            or captured is None
            or captured["boot"] != local_boot()
            or captured["parent"] != asdict(identity)
            or captured.get("receipt") is None
            or local_state.native(target, captured["receipt"]) != native
            or registered_owner(target, data)[0] != native.owner
            or native_session(target, data, native.owner) != native
        ):
            raise failure(
                "owner_changed", "original managed exit receipt changed", ExitCode.CONFLICT
            )
        local_state.write_launch(target, {**captured, "finalizing": True})


def checkpoint_exit(
    target,
    store,
    adapters,
    environment,
    native,
    timeout,
    *,
    warning,
    fresh,
    normal,
    prepare_exit=None,
):
    """Checkpoint only the captured original source after foreground child exit."""
    from .processes import stop_workers

    clean = True
    try:
        if normal:
            checkpoint_guard = None
            remaining = timeout
            if prepare_exit is not None:
                from .runtime import Budget

                budget = Budget(timeout)
                reserve_exit(target, native, budget.remaining())
                checkpoint_guard = prepare_exit(
                    ProbeRequest(native, budget.remaining(), registration_path=target.path)
                )
                if not callable(checkpoint_guard):
                    raise failure("invalid_launch", "adapter exit guard is unverified")
                checkpoint_guard()
                remaining = budget.remaining()
            synchronize(
                store,
                adapters,
                environment,
                SyncRequest(
                    remaining,
                    enable=False,
                    require_owner=True,
                    expected_owner=native.owner,
                    expected_source=SourceIdentity(native.harness, native.session_id),
                    allow_empty=fresh,
                ),
                _checkpoint_guard=checkpoint_guard,
            )
            if checkpoint_guard is not None:
                checkpoint_guard()
    except (OSError, ValueError, GitHarnessError) as error:
        from .diagnostics import warn_exception

        clean = False
        warn_exception("warning: original native history checkpoint failed", error)
        warning("original native history checkpoint failed")
    finally:
        try:
            stop_workers(
                target,
                timeout,
                expected_owner=native.owner,
                agent_id=native.owner.agent_id,
                session_id=native.session_id,
                adapters=adapters,
            )
        except (OSError, ValueError, GitHarnessError):
            clean = False
            warning("original native worker cleanup failed")
    return clean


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
                "previous": data,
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
                _remove_launch_intent(target, intent)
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
        restoration_native = None
        if data is not None and any(data.get("triggers", {}).values()):
            restoration_native = wait_registration(target, data, prepared, child, identity, intent)
            if restoration_native is not None:
                from .triggers import restore

                try:
                    restore(target, restoration_native, child, warning=warning)
                except (OSError, ValueError, GitHarnessError) as error:
                    code = (
                        error.code if isinstance(error, GitHarnessError) else type(error).__name__
                    )
                    warning(f"saved triggers restore failed ({code})")
                except KeyboardInterrupt:
                    pass  # No retry of an interrupted restoration.
        while True:
            try:
                code = child.wait()
                break
            except KeyboardInterrupt:
                # The inherited terminal group receives Ctrl+C together. Wait
                # for the real child exit, rather than treating input cancel as exit.
                continue
        clean = True
        # A self-finalizing wrapper can exit while detached initialization is
        # completing. Once starts are settled, stop only this captured owner.
        if restoration_native is not None and prepared.plan.finalizes_history:
            from .processes import stop_workers

            try:
                stop_workers(
                    target,
                    timeout,
                    expected_owner=restoration_native.owner,
                    agent_id=restoration_native.owner.agent_id,
                    session_id=restoration_native.session_id,
                    adapters=adapters,
                )
            except (OSError, ValueError, GitHarnessError):
                clean = False
                warning("original restored worker cleanup failed")
        try:
            if not prepared.plan.finalizes_history:
                from . import local_state

                captured = local_state.launch_record(target)
                if (
                    captured is not None
                    and captured["parent"] == intent["parent"]
                    and captured.get("child") == intent.get("child")
                    and captured["boot"] == local_boot()
                    and captured.get("receipt") is not None
                ):
                    receipt = captured["receipt"]
                    if local_state.generation(
                        receipt.get("owner")
                    ) == local_state.pending_generation(target, local_state.load(target)):
                        raise failure("uncertain_owner", "launch receipt is unpublished")
                    native = local_state.native(target, receipt)
                    if native.owner is None:
                        raise failure("uncertain_owner", "launch receipt has no original owner")
                    clean = checkpoint_exit(
                        target,
                        store,
                        adapters,
                        environment,
                        native,
                        timeout,
                        warning=warning,
                        fresh=prepared.session_id is None and not prepared.migration,
                        normal=code == 0,
                        prepare_exit=prepared.plan.prepare_exit,
                    )
        except (OSError, ValueError, GitHarnessError):
            clean = False
            warning("original launch receipt could not be verified after exit")
        try:
            with mutation_lock(target, timeout):
                from . import local_state

                captured = local_state.launch_record(target)
                if (
                    captured is not None
                    and captured["parent"] == intent["parent"]
                    and captured.get("child") == intent.get("child")
                    and captured.get("receipt") is None
                ):
                    warning(
                        "native integration did not confirm init; "
                        "configure its first-start hook or extension"
                    )
                if (
                    not _remove_launch_intent(target, intent)
                    and local_state.launch_record(target) is not None
                ):
                    warning("completed launch state could not be removed")
        except (OSError, ValueError, GitHarnessError):
            warning("completed launch state could not be removed")
        return (code if clean or code else 1) if code >= 0 else 128 - code
