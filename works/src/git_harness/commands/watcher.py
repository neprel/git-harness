"""Monitor filesystem changes and notify a target."""

import fnmatch
import glob
import json
import os
import stat
import sys
import threading
import time
from argparse import ArgumentParser, Namespace
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from watchdog.events import EventsLostEvent, FileSystemEventHandler

from ..defaults import DEFAULTS
from ..delivery import DeliveryStatus
from ..errors import ExitCode, GitHarnessError
from ..harnesses import HARNESSES
from ..options import add_worker_options, saved_start, trigger_definition, validate_remove_options
from ..presentation import delivery_message, worker_message
from ..processes import (
    WorkerSession,
    WorkerSpec,
    foreground_arguments,
    public_invocation,
    run_foreground,
    start_background,
)
from ..session import current_session, invalid, read_registration, resolve_target
from ..validation import duration, event_types, nonempty


def normalized_path(value: str, directory: Path) -> Path:
    path = Path(value)
    return (path if path.is_absolute() else directory / path).resolve(strict=False)


def glob_matches(pattern: Path, path: Path) -> bool:
    """Path-component globs, including hidden names and zero-directory **."""
    if not glob.has_magic(str(pattern)):
        return path == pattern or pattern in path.parents
    parts, names = pattern.parts, path.parts

    positions = {0}
    for component in parts:
        if component == "**":
            positions = set(range(min(positions), len(names) + 1))
        else:
            positions = {
                position + 1
                for position in positions
                if position < len(names) and fnmatch.fnmatchcase(names[position], component)
            }
        if not positions:
            return False
    return len(names) in positions


class WatchPaths:
    def __init__(
        self,
        directory: Path,
        paths: tuple[str, ...],
        ignores: tuple[str, ...] = (),
        own_log: Path | None = None,
        *,
        output_directory: Path | None = None,
    ):
        if not paths:
            raise invalid("at least one watched path is required")
        try:
            for value in (*paths, *ignores):
                nonempty(value).encode("utf-8")
        except (UnicodeError, ValueError) as error:
            raise invalid("watch patterns must be nonempty valid UTF-8 paths") from error
        self.directory = directory.resolve()
        self.output_directory = (output_directory or directory).resolve()
        self.paths = tuple(sorted({normalized_path(value, self.directory) for value in paths}))
        self.ignores = tuple(sorted({normalized_path(value, self.directory) for value in ignores}))
        self.own_log = own_log
        self.log_identity = None

    def capture_log(self) -> None:
        if self.own_log is not None:
            metadata = self.own_log.stat()
            self.log_identity = metadata.st_dev, metadata.st_ino

    def is_own_log(self, path: Path) -> bool:
        if path == self.own_log:
            return True
        if self.log_identity is not None:
            try:
                metadata = path.stat()
                return (metadata.st_dev, metadata.st_ino) == self.log_identity
            except OSError:
                pass
        return False

    def display(self, path: Path) -> str:
        try:
            return Path(os.path.relpath(path, self.output_directory)).as_posix()
        except (ValueError, OSError):
            return path.as_posix()

    def includes(self, path: Path) -> bool:
        return (
            not self.is_own_log(path)
            and any(glob_matches(pattern, path) for pattern in self.paths)
            and not any(glob_matches(pattern, path) for pattern in self.ignores)
        )

    @property
    def patterns(self) -> tuple[str, ...]:
        return tuple(self.display(path) for path in self.paths)

    def change(self, kind: str, source: str | bytes, destination: str | bytes = "") -> dict | None:
        source_path = normalized_path(os.fsdecode(source), self.directory) if source else None
        target_path = (
            normalized_path(os.fsdecode(destination), self.directory) if destination else None
        )
        if kind == "moved":
            if source_path is not None and target_path is not None:
                if self.includes(source_path) or self.includes(target_path):
                    return {
                        "type": "moved",
                        "from": self.display(source_path),
                        "to": self.display(target_path),
                    }
            elif source_path is not None:
                return self.change("deleted", source)
            elif target_path is not None:
                return self.change("created", destination)
        elif kind in DEFAULTS.events and source_path is not None and self.includes(source_path):
            return {"type": kind, "path": self.display(source_path)}
        return None

    def roots(self) -> tuple[Path, ...]:
        """Watch static prefixes, falling back to an existing ancestor on recreation."""
        roots = set()
        for pattern in self.paths:
            prefix = Path(pattern.anchor)
            for component in pattern.parts[1:]:
                if glob.has_magic(component):
                    break
                prefix /= component
            if not prefix.is_dir():
                prefix = prefix.parent
            while not prefix.is_dir():
                if prefix == prefix.parent:
                    raise OSError("no existing ancestor for watched pattern")
                prefix = prefix.parent
            roots.add(prefix)
        # A recursive ancestor already covers any nested root.
        return tuple(sorted(root for root in roots if not any(p in roots for p in root.parents)))


@dataclass(frozen=True)
class BatchData:
    first: float
    last: float
    changes: tuple[dict, ...]
    rescan: bool

    def payload(self, paths: tuple[str, ...], message: str | None = None) -> dict:
        result = {"event": "fs.changed"}
        if self.rescan:
            result.update(rescan=True, paths=list(paths))
        else:
            result["changes"] = [dict(value) for value in self.changes]
        if message is not None:
            result["message"] = message
        return result


class PendingBatch:
    """One bounded batch shared by watchdog callbacks and the owning event loop."""

    def __init__(self, debounce: float, max_wait: float):
        self.debounce, self.max_wait = debounce, max_wait
        self._lock = threading.Lock()
        self._clear()

    def _clear(self) -> None:
        self._first = self._last = None
        self._changes = {}
        self._rescan = False

    def _touch(self, now: float) -> None:
        if self._first is None:
            self._first = now
        self._last = now

    def add(self, change: dict, now: float) -> None:
        with self._lock:
            self._touch(now)
            if self._rescan:
                return
            key = tuple(sorted(change.items()))
            self._changes.setdefault(key, dict(change))
            if len(self._changes) > DEFAULTS.max_changes:
                self._changes.clear()
                self._rescan = True

    def rescan(self, now: float) -> None:
        with self._lock:
            self._touch(now)
            self._changes.clear()
            self._rescan = True

    @property
    def deadline(self) -> float | None:
        with self._lock:
            if self._first is None:
                return None
            return min(self._last + self.debounce, self._first + self.max_wait)

    def take(self, now: float) -> BatchData | None:
        with self._lock:
            if self._first is None or now < min(
                self._last + self.debounce, self._first + self.max_wait
            ):
                return None
            result = BatchData(self._first, self._last, tuple(self._changes.values()), self._rescan)
            self._clear()
            return result

    def restore(self, previous: BatchData) -> None:
        with self._lock:
            if self._first is None:
                self._first, self._last = previous.first, previous.last
            else:
                self._first = min(previous.first, self._first)
                self._last = max(previous.last, self._last)
            if previous.rescan or self._rescan:
                self._changes.clear()
                self._rescan = True
            else:
                merged = {tuple(sorted(value.items())): dict(value) for value in previous.changes}
                merged.update(self._changes)
                self._changes = merged
                if len(merged) > DEFAULTS.max_changes:
                    self._changes.clear()
                    self._rescan = True


@dataclass(frozen=True)
class InactivityData:
    generation: int
    timestamp: float
    quiet_for: float

    def payload(self, paths: tuple[str, ...], message: str | None = None) -> dict:
        result = {
            "event": "fs.inactive",
            "timestamp": datetime.fromtimestamp(self.timestamp, UTC)
            .isoformat()
            .replace("+00:00", "Z"),
            "quiet_for": self.quiet_for,
            "paths": list(paths),
        }
        if message is not None:
            result["message"] = message
        return result


class QuietPeriod:
    """One notification per observed quiet period; callbacks rearm under the same lock."""

    def __init__(self, interval: float, wall_clock: Callable[[], float]):
        self.interval, self.wall_clock = interval, wall_clock
        self._lock = threading.Lock()
        self._generation = 0
        self._deadline = None
        self._timestamp = None
        self._taken = False

    def rescan(self, now: float) -> None:
        with self._lock:
            self._generation += 1
            self._deadline = now + self.interval
            self._timestamp = self.wall_clock() + self.interval
            self._taken = False

    def add(self, change: dict, now: float) -> None:
        self.rescan(now)

    @property
    def deadline(self) -> float | None:
        with self._lock:
            return None if self._taken else self._deadline

    def take(self, now: float) -> InactivityData | None:
        with self._lock:
            if self._taken or self._deadline is None or now < self._deadline:
                return None
            self._taken = True
            return InactivityData(self._generation, self._timestamp, self.interval)

    def current(self, notification: InactivityData) -> bool:
        with self._lock:
            return self._generation == notification.generation

    def restore(self, notification: InactivityData) -> None:
        with self._lock:
            if self._generation == notification.generation:
                self._taken = False


class RootChangedEvent(EventsLostEvent):
    """An FSEvents watch root changed and its stream must be rebound."""


def queue_fsevents_loss(emitter, events) -> None:
    if any(event.is_root_changed for event in events):
        emitter.queue_event(RootChangedEvent(emitter.watch.path, is_directory=True))
    elif any(
        event.must_scan_subdirs or event.is_user_dropped or event.is_kernel_dropped
        for event in events
    ):
        emitter.queue_event(EventsLostEvent(emitter.watch.path, is_directory=True))


def create_observer():
    if sys.platform == "darwin":
        from watchdog.observers.api import BaseObserver
        from watchdog.observers.fsevents import FSEventsEmitter, FSEventsObserver

        class LossAwareEmitter(FSEventsEmitter):
            def queue_events(self, timeout, events):
                queue_fsevents_loss(self, events)
                super().queue_events(timeout, events)

        class LossAwareObserver(FSEventsObserver):
            def __init__(self):
                # Preserve FSEventsObserver's Unicode path normalization; suppress
                # historical creations instead of replaying an initial inventory.
                BaseObserver.__init__(self, LossAwareEmitter, timeout=0.2, suppress_history=True)

        return LossAwareObserver()
    from watchdog.observers import Observer

    return Observer(timeout=0.2)


@dataclass(frozen=True)
class WatchSettings:
    paths: WatchPaths
    events: tuple[str, ...]
    debounce: float
    max_wait: float
    check_interval: float
    unavailable_timeout: float | None
    timeout: float
    message: str | None = None
    inactive_for: float | None = None

    def configuration(self) -> dict:
        result = {
            "cwd": str(self.paths.output_directory),
            "path": [str(path) for path in self.paths.paths],
            "ignore": [str(path) for path in self.paths.ignores],
            "events": sorted(set(self.events)),
            "debounce": self.debounce,
            "max_wait": self.max_wait,
            "check_interval": self.check_interval,
            "unavailable_timeout": self.unavailable_timeout,
            "timeout": self.timeout,
            "message": self.message,
            "inactive_for": self.inactive_for,
        }
        if self.inactive_for is not None:
            del result["debounce"], result["max_wait"]
        return result


def settings_from_definition(configuration, recipient):
    return WatchSettings(
        WatchPaths(
            recipient,
            tuple(configuration["path"]),
            tuple(configuration["ignore"]),
            normalized_path(configuration["log_file"], recipient)
            if configuration["log_file"]
            else None,
        ),
        tuple(configuration["events"]),
        configuration["debounce"],
        configuration["max_wait"],
        configuration["check_interval"],
        configuration["unavailable_timeout"],
        configuration["timeout"],
        configuration["message"],
        configuration["inactive_for"],
    )


class WatchEvents(FileSystemEventHandler):
    def __init__(self, runtime):
        self.runtime = runtime

    def on_any_event(self, event):
        runtime = self.runtime
        if runtime.stopped:
            return
        now = runtime.clock()
        if isinstance(event, EventsLostEvent):
            runtime.pending.rescan(now)
            if isinstance(event, RootChangedEvent) or runtime.settings.inactive_for is not None:
                runtime.rebind.set()
            runtime.wakeup.set()
            return
        try:
            change = runtime.settings.paths.change(
                event.event_type, event.src_path, event.dest_path
            )
            if change is not None and change["type"] in runtime.settings.events:
                for value in change.values():
                    value.encode("utf-8")
                runtime.pending.add(change, now)
                runtime.wakeup.set()
        except (OSError, UnicodeError, ValueError):
            # A missing/undecodable path cannot support a precise event identity.
            runtime.pending.rescan(now)
            runtime.wakeup.set()


def stop_observer(observer, timeout: float) -> None:
    """Bound even watchdog's internal, otherwise unbounded emitter joins."""
    errors = []

    def close():
        try:
            observer.stop()
            if observer.ident is not None:
                observer.join(timeout)
        except Exception as error:
            errors.append(error)

    closer = threading.Thread(target=close, daemon=True)
    closer.start()
    closer.join(timeout)
    if closer.is_alive() or observer.is_alive() or errors:
        raise GitHarnessError(
            "watcher_shutdown_uncertain",
            "filesystem observer did not stop within budget",
            ExitCode.UNCERTAIN,
        )


class WatchRuntime:
    def __init__(
        self,
        settings: WatchSettings,
        session: WorkerSession,
        *,
        observer_factory: Callable = create_observer,
        clock: Callable[[], float] = time.monotonic,
        wall_clock: Callable[[], float] = time.time,
        verbose: bool = False,
        quiet: bool = False,
    ):
        self.settings, self.session = settings, session
        self.observer_factory, self.clock = observer_factory, clock
        self.verbose, self.quiet = verbose, quiet
        self.pending = (
            PendingBatch(settings.debounce, settings.max_wait)
            if settings.inactive_for is None
            else QuietPeriod(settings.inactive_for, wall_clock)
        )
        self.wakeup, self.rebind = threading.Event(), threading.Event()
        self.handler = WatchEvents(self)
        self.observer = None
        self.signature = ()
        self.stopped = False
        self.next_check = 0
        self.retry_at = 0
        self.shutdown_timeout = duration(DEFAULTS.stop_timeout)

    def _signature(self) -> tuple:
        for attempt in range(2):
            try:
                result = []
                for path in self.settings.paths.roots():
                    metadata = path.stat()
                    if not stat.S_ISDIR(metadata.st_mode):
                        raise FileNotFoundError("watched directory changed type")
                    result.append((path, metadata.st_dev, metadata.st_ino))
                return tuple(result)
            except FileNotFoundError:
                self.pending.rescan(self.clock())
                if attempt:
                    raise
        raise AssertionError("unreachable watch signature")

    def _start_observer(self, signature: tuple) -> None:
        for attempt in range(2):
            observer = self.observer_factory()
            try:
                for path, _, _ in signature:
                    observer.schedule(self.handler, str(path), recursive=True)
                observer.start()
            except BaseException as error:
                stop_observer(observer, self.shutdown_timeout)
                if isinstance(error, FileNotFoundError) and not attempt:
                    signature = self._signature()
                    self.pending.rescan(self.clock())
                    continue
                raise
            old = self.observer
            self.observer, self.signature = observer, signature
            if old is not None:
                stop_observer(old, self.shutdown_timeout)
            return

    def initialize(self) -> None:
        self.session.check()
        # Shared foreground/background logging opens the selected file before
        # initialization. Keep excluding that same open file after a rename.
        self.settings.paths.capture_log()
        self._start_observer(self._signature())
        if isinstance(self.pending, QuietPeriod):
            self.pending.rescan(self.clock())
        self.next_check = self.clock() + self.settings.check_interval
        if self.settings.paths.own_log is not None:
            print(f"excluding own log: {self.settings.paths.own_log}", file=sys.stderr, flush=True)
        if not self.quiet:
            print(f"watching {len(self.settings.paths.paths)} patterns", flush=True)

    def reconcile(self) -> None:
        signature = self._signature()
        forced = self.rebind.is_set()
        self.rebind.clear()
        alive = (
            self.observer is not None
            and self.observer.is_alive()
            and all(emitter.is_alive() for emitter in tuple(self.observer.emitters))
        )
        if forced or signature != self.signature or not alive:
            self._start_observer(signature)
            self.pending.rescan(self.clock())
            if not self.quiet:
                print(
                    "filesystem watch reconciled; fresh quiet baseline"
                    if isinstance(self.pending, QuietPeriod)
                    else "filesystem watch reconciled; rescan pending",
                    flush=True,
                )

    def tick(self) -> None:
        if self.stopped:
            return
        self.session.check_owner()
        now = self.clock()
        if now >= self.next_check or self.rebind.is_set():
            self.reconcile()
        if now >= self.next_check:
            self.session.check()
            self.next_check = self.clock() + self.settings.check_interval
        deadline = self.pending.deadline
        if deadline is None or now < max(deadline, self.retry_at):
            return
        batch = self.pending.take(now)
        if batch is None:
            return
        payload = json.dumps(
            batch.payload(self.settings.paths.patterns, self.settings.message),
            ensure_ascii=False,
            separators=(",", ":"),
        )
        if not self.quiet:
            if isinstance(batch, InactivityData):
                print(f"inactivity: {batch.quiet_for:g} seconds", flush=True)
            elif batch.rescan:
                print("batch: rescan", flush=True)
            else:
                for change in batch.changes:
                    print("change: " + json.dumps(change, ensure_ascii=False), flush=True)
                print(f"batch: {len(batch.changes)} changes", flush=True)
        if isinstance(batch, InactivityData) and not self.pending.current(batch):
            return
        result = self.session.send(payload)
        if result.status == DeliveryStatus.ACCEPTED:
            self.retry_at = 0
        else:
            self.pending.restore(batch)
            self.retry_at = self.clock() + self.settings.check_interval
        if not self.quiet or result.status != DeliveryStatus.ACCEPTED:
            stream = sys.stdout if result.status == DeliveryStatus.ACCEPTED else sys.stderr
            print(delivery_message(result), file=stream, flush=True)
            if self.verbose:
                print(
                    f"send: {result.status} via {result.transport or 'none'}: {result.reason}",
                    file=stream,
                    flush=True,
                )

    def wait_duration(self) -> float:
        now = self.clock()
        deadline = self.pending.deadline
        next_action = self.next_check
        if deadline is not None:
            next_action = min(next_action, max(deadline, self.retry_at))
        return max(0, min(0.2, next_action - now))

    def run(self, record=None) -> None:
        while not self.stopped:
            self.wakeup.clear()
            self.tick()
            self.wakeup.wait(self.wait_duration())

    def stop(self) -> None:
        self.stopped = True
        self.wakeup.set()
        observer, self.observer = self.observer, None
        if observer is not None:
            stop_observer(observer, self.shutdown_timeout)


class WatcherCommand:
    name = "watcher"
    description = "Monitor filesystem changes and notify a target."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--path",
            action="append",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="path/glob to monitor; repeatable, no default",
        )
        parser.add_argument(
            "--ignore",
            action="append",
            type=nonempty,
            default=list(DEFAULTS.empty),
            help="excluded glob; repeatable",
        )
        parser.add_argument(
            "--events",
            type=event_types,
            default=DEFAULTS.events,
            help="comma-separated event types",
        )
        parser.add_argument(
            "--debounce", type=duration, default=DEFAULTS.debounce, help="delay after last change"
        )
        parser.add_argument(
            "--max-wait",
            type=duration,
            default=DEFAULTS.max_wait,
            help="maximum delay after first change",
        )
        parser.add_argument(
            "--inactive-for",
            type=duration,
            default=DEFAULTS.automatic,
            help="quiet duration; omitted: change events, otherwise one-shot inactivity only",
        )
        add_worker_options(parser)

    def execute(self, args: Namespace) -> int:
        if args.worker_bootstrap is not None and args.background:
            raise invalid("a worker bootstrap cannot start another background worker")
        target = resolve_target(args.target, args.launch_directory, args.environment)
        if args.remove is not None:
            from ..triggers import remove

            try:
                validate_remove_options(args)
            except ValueError as error:
                raise invalid(str(error)) from error
            changed = remove(target, "watchers", args.remove, args.timeout)
            if not args.quiet:
                print(f"watchers: {args.remove} {'removed' if changed else 'not saved'}")
            return ExitCode.SUCCESS
        if not args.path:
            raise invalid("at least one --path is required")
        if args.save and args.name is None:
            raise invalid("--save requires --name")
        data = read_registration(target)
        native = current_session(target, HARNESSES, args.timeout, data=data)
        owner = native.owner
        recipient = native.launch_directory
        settings = settings_from_args(args, output_directory=recipient)
        log_file = normalized_path(args.log_file, args.launch_directory) if args.log_file else None
        definition = None
        existing = None
        if args.save:
            from ..triggers import require_definition, save

            configuration = trigger_definition(args, "watchers", recipient)
            definition = {"name": args.name, "configuration": configuration}
            if args.worker_bootstrap is None:
                existing = save(
                    target, "watchers", args.name, configuration, owner, args.timeout, native=native
                )
            else:
                require_definition(target, "watchers", definition)
            settings = settings_from_definition(configuration, recipient)
        if existing is not None:
            if not args.quiet:
                print(worker_message("watchers", args.name, existing["id"], existing=True))
            return ExitCode.SUCCESS
        invocation = tuple(sys.orig_argv)
        spec = WorkerSpec(
            target,
            "watchers",
            owner,
            settings.configuration(),
            public_invocation(invocation),
            args.name,
            definition,
            native,
        )
        if args.background:
            child = foreground_arguments(invocation, args.application_arguments)
            with saved_start(definition):
                report = start_background(
                    spec, child, args.timeout, log_file=log_file, cwd=args.launch_directory
                )
            if log_file is not None:
                print(f"excluding own log: {log_file}", file=sys.stderr, flush=True)
            if not args.quiet:
                print(
                    worker_message(
                        "watchers",
                        report["record"].get("name"),
                        report["id"],
                        existing=report.get("duplicate", False),
                    )
                )
            if args.verbose:
                print(f"worker {report['id']} PID {report['record']['pid']}")
            return ExitCode.SUCCESS
        session = WorkerSession(spec, HARNESSES, args.timeout, args.unavailable_timeout)
        runtime = WatchRuntime(settings, session, verbose=args.verbose, quiet=args.quiet)
        try:
            with saved_start(definition) as mark_started:

                def run(record):
                    mark_started()
                    runtime.run(record)

                run_foreground(
                    spec,
                    runtime.initialize,
                    runtime.run if definition is None else run,
                    timeout=args.timeout,
                    bootstrap=Path(args.worker_bootstrap) if args.worker_bootstrap else None,
                    quiet=args.quiet,
                    verbose=args.verbose,
                    adapters=HARNESSES,
                    # Detached stdout/stderr already append to the parent's log FD.
                    log_file=log_file if args.worker_bootstrap is None else None,
                )
        finally:
            try:
                runtime.stop()
            finally:
                session.finish()
        return ExitCode.SUCCESS


def settings_from_args(args: Namespace, *, output_directory: Path | None = None) -> WatchSettings:
    if args.message is not None:
        try:
            args.message.encode("utf-8")
        except UnicodeError as error:
            raise invalid("watcher message must contain valid UTF-8 text") from error
    return WatchSettings(
        WatchPaths(
            args.launch_directory,
            tuple(args.path),
            tuple(args.ignore),
            normalized_path(args.log_file, args.launch_directory) if args.log_file else None,
            output_directory=output_directory,
        ),
        tuple(args.events),
        args.debounce,
        args.max_wait,
        args.check_interval,
        args.unavailable_timeout,
        args.timeout,
        args.message,
        args.inactive_for,
    )
