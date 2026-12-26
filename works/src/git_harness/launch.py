"""Interactive launches, independent of native formats and target init's lock."""

import subprocess
from collections.abc import Callable, Mapping
from contextlib import suppress
from dataclasses import dataclass, replace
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
    RuntimeOwner,
    Target,
    mutation_lock,
    native_session,
    process_descends,
    read_registration,
    same_registration,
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
    """Recheck publication/data boundaries; old liveness never admits a launch."""
    if not same_registration(registration(target), data):
        raise failure("owner_changed", "target registration changed", ExitCode.CONFLICT)
    if expected_history is not None:
        store.check_pin(expected_history)


def confirm_running(target, adapters, environment, timeout):
    """One advisory from current Native discovery, before configuration/history writes."""
    import sys

    from .session import current_session

    before = registration(target)
    if before is None:
        return True
    try:
        current_session(target, adapters, timeout, data=before, environment=environment)
    except (OSError, ValueError, GitHarnessError) as error:
        if isinstance(error, GitHarnessError) and error.code == "owner_changed":
            raise
        return True  # Unconfirmed/stale addressing is not a permanent run veto.
    if not same_registration(registration(target), before):
        raise failure("owner_changed", "selected session changed", ExitCode.CONFLICT)
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise GitHarnessError(
            "live_session",
            "a Native session is already open",
            ExitCode.CONFLICT,
            user_message="This session is open. Run interactively to choose whether to continue.",
        )
    try:
        answer = input("This session is open. Continue? [y/N] ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    if answer not in {"y", "yes"}:
        return False
    if not same_registration(registration(target), before):
        raise failure("owner_changed", "selected session changed during choice", ExitCode.CONFLICT)
    return True


@dataclass(frozen=True)
class PreparedLaunch:
    harness: str
    session_id: str | None
    plan: LaunchPlan | None
    migration: bool = False
    revision: int = 0
    history_pin: HistoryPin | None = None


def prepare(target, store, adapters, environment, harness, timeout, *, preview, warning):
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
        or snapshot.portable_sessions
        or snapshot.losses
        or snapshot.revision
        or snapshot.pending_import
    )
    if empty and saved is not None and data["harness"] == selected:
        pin = store.pin()
        try:
            candidate = adapter.launch(
                LaunchRequest(
                    target.launch_directory,
                    target.path,
                    clean_environment(adapters, environment),
                    saved,
                    timeout=timeout,
                )
            )
            store.check_pin(pin)
        except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
            raise failure(
                "launch_unavailable", "native launch plan could not be prepared"
            ) from error
        if isinstance(candidate, LaunchPlan):
            if (
                type(candidate.fresh_session) is not bool
                or type(candidate.empty_resume) is not bool
                or (candidate.fresh_session and candidate.empty_resume)
            ):
                raise failure(
                    "invalid_launch",
                    "adapter returned contradictory empty launch modes",
                    ExitCode.CONFLICT,
                )
            if candidate.fresh_session or candidate.empty_resume:
                plan = candidate

    def before_materialize(source, destination, selected_data):
        nonlocal data
        data = selected_data  # Exact own metadata publication, not another selection.
        guard(
            target,
            data,
            adapters,
            timeout,
            (destination.harness, destination.session_id) if destination else (selected, saved),
            store=store,
            sources=(source,) if source is not None else (),
        )

    saved_pin = None
    saved_source = None

    def saved_context(source):
        nonlocal saved_source
        if saved_pin is None:
            saved_source = source
            raise failure("saved_history_required", "latest Native history is unavailable")
        if source != saved_source:
            raise failure("history_changed", "unavailable Native source changed after choice")
        store.check_pin(saved_pin)
        if not same_registration(registration(target), data):
            raise failure("owner_changed", "selection changed after saved-history choice")

    # Discover unavailable data with the existing read-only transaction before
    # asking anything. Neither the choice nor cancellation holds a writer lock
    # or creates a destination. Actual sync revalidates the chosen snapshot.
    if not preview and snapshot is not None and snapshot.events:
        choice_pin = store.pin()
        try:
            synchronize(
                store,
                adapters,
                environment,
                SyncRequest(timeout, harness=selected, dry_run=True),
                _read_dry_run=False,
                _before_saved_context=saved_context,
            )
        except GitHarnessError as error:
            if error.code != "saved_history_required":
                raise
            import sys

            store.check_pin(choice_pin)
            if not same_registration(registration(target), data):
                raise failure(
                    "owner_changed", "selection changed before saved-history choice"
                ) from error
            if not (sys.stdin.isatty() and sys.stdout.isatty()):
                raise GitHarnessError(
                    "saved_history_required",
                    "latest Native history is unavailable",
                    ExitCode.UNAVAILABLE,
                    user_message="Run interactively to choose continuation from saved history.",
                ) from error
            try:
                answer = (
                    input(
                        "Latest Native history is unavailable. Continue from saved history? [y/N] "
                    )
                    .strip()
                    .lower()
                )
            except (EOFError, KeyboardInterrupt):
                answer = "no"
            if answer not in {"y", "yes"}:
                raise failure(
                    "cancelled", "saved-history continuation cancelled", ExitCode.SUCCESS
                ) from error
            store.check_pin(choice_pin)
            if not same_registration(registration(target), data):
                raise failure(
                    "owner_changed", "selection changed during saved-history choice"
                ) from error
            saved_pin = choice_pin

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
                or current.portable_sessions
                or current.losses
                or current.revision
                or current.pending_import
            ):
                raise failure("history_changed", "empty-session history changed during planning")
            history_pin = store.pin()
        session_id = None if plan.fresh_session else saved
    else:
        result = synchronize(
            store,
            adapters,
            environment,
            SyncRequest(timeout, harness=selected, dry_run=preview, enable=True),
            warning=warning,
            before_materialize=before_materialize,
            _before_saved_context=saved_context if not preview else None,
        )
        if not preview and result.registration is not None:
            data = result.registration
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
                LaunchRequest(
                    target.launch_directory, target.path, cleaned, session_id, timeout=timeout
                )
            )
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        raise failure("launch_unavailable", "native launch plan could not be prepared") from error
    if isinstance(plan, Unsupported):
        raise failure("unsupported", plan.reason, ExitCode.UNSUPPORTED)
    if (
        not isinstance(plan, LaunchPlan)
        or type(plan.fresh_session) is not bool
        or type(plan.empty_resume) is not bool
        or (plan.fresh_session and plan.empty_resume)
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
    if plan.empty_resume and (
        not verified_empty_launch
        or migration
        or saved is None
        or session_id != saved
        or data["harness"] != selected
    ):
        raise failure("invalid_launch", "empty resume cannot replace or import shared history")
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


def _associated(owner, child: ProcessIdentity | None) -> bool:
    if not isinstance(owner, RuntimeOwner) or not isinstance(child, ProcessIdentity):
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


def wait_registration(target, before, prepared, child, identity, *, adapters, environment, timeout):
    """Capture this command's actual child through Native discovery; retain only in memory."""
    from .harnesses.base import DiscoverRequest, DiscoverResult
    from .runtime import Budget
    from .session import current_session, register, same_native_recipient

    adapter = adapters[prepared.harness]
    while child.poll() is None:
        try:
            budget = Budget(timeout)
            data = registration(target)
            current = None
            if data is not None and data["harness"] == prepared.harness:
                with suppress(OSError, ValueError, GitHarnessError):
                    current = current_session(
                        target, adapters, budget.remaining(), data=data, environment=environment
                    )
                if (
                    current is not None
                    and _associated(current.owner, identity)
                    and (prepared.session_id is None or current.session_id == prepared.session_id)
                ):
                    return current
            origin = None
            if (
                data is not None
                and data["harness"] == prepared.harness
                and data[data["harness"]].get("session_id") is not None
            ):
                with suppress(OSError, ValueError, GitHarnessError):
                    origin = native_session(target, data).history_context
            result = adapter.discover(
                DiscoverRequest(
                    target.launch_directory,
                    environment,
                    prepared.session_id,
                    history_context=origin,
                    registration_path=target.path,
                    timeout=budget.remaining(),
                    launch_process=identity,
                )
            )
            if isinstance(result, DiscoverResult) and result.evidence:
                native = result.session
                if not isinstance(native, NativeSession):
                    raise failure("uncertain_owner", "launched Native result is invalid")
                if (
                    native.harness != prepared.harness
                    or native.launch_directory.resolve() != target.launch_directory
                    or not (
                        _associated(native.owner, identity)
                        if result.frontend is None
                        else process_descends(result.frontend, identity)
                    )
                    or (
                        prepared.session_id is not None and native.session_id != prepared.session_id
                    )
                ):
                    raise failure("uncertain_owner", "launched Native selection differs")
                if not same_registration(data, before):
                    if (
                        current is not None
                        and current.owner is not None
                        and native.owner is not None
                    ):
                        native = replace(
                            native, owner=replace(native.owner, agent_id=current.owner.agent_id)
                        )
                    if current is not None and same_native_recipient(native, current):
                        return current  # Our helper already published this actual frontend.
                    return None  # Never republish a superseded launch.
                committed = register(
                    target,
                    native,
                    adapter,
                    budget.remaining(),
                    adapters=adapters,
                    expected_registration=before,
                )
                native = replace(
                    native, owner=replace(native.owner, agent_id=committed["agent_id"])
                )
                selected = current_session(
                    target, adapters, budget.remaining(), data=committed, environment=environment
                )
                if same_native_recipient(native, selected):
                    return selected
                return None
            if not same_registration(data, before):
                return None
        except (OSError, ValueError, GitHarnessError, psutil.Error):
            if not same_registration(registration(target), before):
                return None
        except KeyboardInterrupt:
            pass  # Native shares terminal signals; no invented exit or repeated submission.
        with suppress(subprocess.TimeoutExpired, KeyboardInterrupt):
            child.wait(timeout=1)
    return None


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
    clean = True
    try:
        if normal:
            checkpoint_guard = None
            remaining = timeout
            if prepare_exit is not None:
                from .runtime import Budget

                budget = Budget(timeout)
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
    return clean


def checkpoint_running(
    target, store, adapters, environment, captured, identity, timeout, *, fresh=False
):
    """One bounded read from this foreground view, never adopt another selection."""
    from .harnesses.base import DiscoverRequest, DiscoverResult
    from .runtime import Budget
    from .session import current_session, process_alive, same_native_recipient

    budget = Budget(timeout)
    before = registration(target)
    if (
        before is None
        or before["harness"] != captured.harness
        or before["agent_id"] != captured.owner.agent_id
    ):
        raise failure("owner_changed", "managed history selection was superseded")
    selected = current_session(
        target, adapters, budget.remaining(), data=before, environment=environment
    )
    observed = adapters[captured.harness].discover(
        DiscoverRequest(
            target.launch_directory,
            environment,
            selected.session_id,
            selected.endpoints,
            history_context=selected.history_context,
            registration_path=target.path,
            timeout=budget.remaining(),
            launch_process=identity,
        )
    )
    if not isinstance(observed, DiscoverResult) or not observed.evidence:
        raise failure("uncertain_owner", "managed frontend is unavailable for checkpoint")
    native = observed.session
    if not isinstance(native, NativeSession) or native.owner is None:
        raise failure("uncertain_owner", "managed frontend association is unavailable")
    native = replace(native, owner=replace(native.owner, agent_id=before["agent_id"]))
    frontend = observed.frontend or native.owner.process
    if not process_descends(frontend, identity) or not same_native_recipient(native, selected):
        raise failure("owner_changed", "another frontend owns the history selection")

    def guard():
        if not same_registration(registration(target), before):
            raise failure("owner_changed", "managed history selection changed")
        if process_alive(frontend) is not True or process_alive(identity) is not True:
            raise failure("uncertain_owner", "managed frontend lifetime is unavailable")
        budget.remaining()

    guard()
    return synchronize(
        store,
        adapters,
        environment,
        SyncRequest(
            budget.remaining(),
            enable=False,
            require_owner=True,
            expected_owner=selected.owner,
            expected_source=SourceIdentity(selected.harness, selected.session_id),
            allow_empty=fresh and selected.session_id == captured.session_id,
        ),
        _checkpoint_guard=guard,
        _captured_read_source=selected,
        _poll=True,
    )


def wait_with_checkpoints(child, checkpoint, *, warning):
    """Serialized five-second opportunities; slow work never creates a backlog."""
    stopped, warned = False, False
    while True:
        try:
            return child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            if stopped:
                continue
            try:
                checkpoint()
            except (OSError, ValueError, GitHarnessError, psutil.Error) as error:
                from .diagnostics import warn_exception

                stopped = isinstance(error, GitHarnessError) and error.code == "owner_changed"
                warn_exception("warning: managed history checkpoint failed", error)
                if not warned:
                    warning("managed history checkpoint unavailable; Native UI continues")
                    warned = True
            except KeyboardInterrupt:
                pass  # A terminal signal during a read also belongs to Native.
            else:
                warned = False
        except KeyboardInterrupt:
            continue  # Native owns the shared terminal signal and exit status.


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
    try:
        data, prepared = prepare(
            target, store, adapters, environment, harness, timeout, preview=False, warning=warning
        )
    except GitHarnessError as error:
        if error.code == "cancelled":
            return 0
        raise
    guard(target, data, adapters, timeout, store=store, expected_history=prepared.history_pin)
    if prepared.plan.empty_resume:
        # Fresh owning IO is outside all publication locks; pin/CAS follows it.
        rechecked = adapters[prepared.harness].launch(
            LaunchRequest(
                target.launch_directory,
                target.path,
                clean_environment(adapters, environment),
                prepared.session_id,
                timeout=timeout,
            )
        )
        if rechecked != prepared.plan or not rechecked.empty_resume or rechecked.fresh_session:
            raise failure("history_changed", "empty Native resume changed before launch")
        store.check_pin(prepared.history_pin)
    elif prepared.history_pin.index_sha256 is not None and not prepared.plan.fresh_session:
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
                "history_changed", "native context changed after planning", ExitCode.CONFLICT
            )
    # Only the final pure checks/spawn are serialized; no Native API under this lock.
    with store.unchanged(prepared.history_pin, timeout), mutation_lock(target, timeout):
        guard(target, data, adapters, timeout, store=store, expected_history=prepared.history_pin)
        child = subprocess.Popen(
            prepared.plan.argv,
            cwd=prepared.plan.cwd,
            env=dict(prepared.plan.environment),
            close_fds=True,
        )
    identity = None
    try:
        process = psutil.Process(child.pid)
        identity = ProcessIdentity(process.pid, process.create_time())
    except psutil.Error:
        warning("launched process association is unavailable")
    captured = None
    created_workers = []
    if identity is not None:
        try:
            captured = wait_registration(
                target,
                data,
                prepared,
                child,
                identity,
                adapters=adapters,
                environment=environment,
                timeout=timeout,
            )
        except (
            OSError,
            ValueError,
            TypeError,
            RuntimeError,
            GitHarnessError,
            psutil.Error,
        ) as error:
            from .diagnostics import warn_exception

            warn_exception("warning: launched Native discovery failed", error)
            warning("launched Native selection could not be observed")
    if captured is not None and any(data.get("triggers", {}).values() if data else ()):
        from .triggers import restore

        try:
            restore(target, captured, child, warning=warning, created=created_workers)
        except (OSError, ValueError, GitHarnessError) as error:
            code = error.code if isinstance(error, GitHarnessError) else type(error).__name__
            warning(f"saved triggers restore failed ({code})")
        except KeyboardInterrupt:
            pass

    def checkpoint():
        if captured is not None and identity is not None:
            checkpoint_running(
                target,
                store,
                adapters,
                environment,
                captured,
                identity,
                timeout,
                fresh=(prepared.session_id is None and not prepared.migration)
                or prepared.plan.empty_resume,
            )

    code = wait_with_checkpoints(child, checkpoint, warning=warning)
    clean = True
    if not prepared.plan.finalizes_history:
        if captured is None:
            clean = False
            warning("Native integration did not confirm the launched selection")
        else:
            clean = checkpoint_exit(
                target,
                store,
                adapters,
                environment,
                captured,
                timeout,
                warning=warning,
                fresh=prepared.session_id is None and not prepared.migration,
                normal=code == 0,
                prepare_exit=prepared.plan.prepare_exit,
            )
    if created_workers:
        from .processes import stop_captured_workers

        try:
            stop_captured_workers(target, created_workers, timeout)
        except (OSError, ValueError, GitHarnessError):
            clean = False
            warning("original restored worker cleanup failed")
    return (code if clean or code else 1) if code >= 0 else 128 - code
