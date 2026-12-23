"""Private foreground supervisor for one native server and its remote TUI.

Not selected by the public adapter until native composition has been verified.
No backend is launched by metadata checks or message delivery.
"""

import os
import queue
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...diagnostics import DiagnosticFileError, run_with_diagnostics, warning_scope
from ...errors import ExitCode, GitHarnessError
from ...history import HistoryConflict, HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...invocation import installed_invocation
from ...processes import ProcessIdentity, stop_workers
from ...runtime import Budget
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    mutation_lock,
    native_session,
    read_registration,
    register,
    registered_owner,
    retained_native_sessions,
    same_registration,
)
from ...validation import duration
from ..base import LaunchPlan
from . import api, owned, read_context, registration, storage
from .history import _json, session_id


@dataclass(frozen=True)
class Receipt:
    target: Target
    session_id: str
    owner: RuntimeOwner


def _route(request):
    environment = registration.launch_environment(request)
    cwd = request.launch_directory.resolve()
    if request.session_id is None:
        return cwd, environment
    sid = session_id(request.session_id)
    target = Target(request.registration_path, request.launch_directory)
    captured = [
        native
        for native in retained_native_sessions(target, "codex", sid)
        if native.history_context is not None
    ]
    snapshot = HistoryStore(target, Environment.from_environ(environment)).snapshot()
    entry = snapshot.sessions.get(SourceIdentity("codex", sid).key) if snapshot else None
    if entry is not None and entry.history_context is not None:
        value = _json(entry.history_context)
        if not isinstance(value, dict):
            raise api.APIError("Codex saved launch origin is unverified")
        # Parse only this adapter's existing opaque context; home() validates its
        # complete schema and SID/cwd/version before it can route any native IO.
        saved_cwd = read_context._path(value.get("launch_directory"))
        captured.append(
            NativeSession("codex", sid, saved_cwd, history_context=entry.history_context)
        )
    origins = {
        (native.launch_directory.resolve(), read_context.home(native)) for native in captured
    }
    if len(origins) != 1:
        raise api.APIError("Codex saved launch origin is missing or disagrees")
    cwd, home = origins.pop()
    return cwd, {**environment, "CODEX_HOME": str(home)}


def _fresh_session(request, *, budget=None):
    target = Target(request.registration_path, request.launch_directory)
    if request.session_id is None or not target.path.exists():
        return False
    snapshot = HistoryStore(target, Environment.from_environ(request.environment)).snapshot()
    if snapshot is not None and (
        snapshot.source is not None
        or snapshot.events
        or snapshot.sessions
        or snapshot.losses
        or snapshot.revision
        or snapshot.pending_import
    ):
        return False
    data = read_registration(target)
    if data["harness"] != "codex" or data["codex"]["session_id"] != request.session_id:
        return False
    owner, alive = registered_owner(target, data)
    if owner is None or alive is not False:
        return False
    native = native_session(target, data, owner)
    if native.history_context is None or owner.runtime_id != "codex:" + session_id(
        native.session_id
    ):
        return False
    budget = Budget(duration(DEFAULTS.timeout)) if budget is None else budget
    if not storage.absent_source(native, budget.remaining()):
        return False
    from .runtime import writer_active

    if writer_active(native, budget) is not False:
        raise api.APIError("Codex previous native writer is not inactive")
    return True


def plan(request):
    cwd, environment = _route(request)
    fresh = _fresh_session(request)
    invocation = installed_invocation(module="git_harness.harnesses.codex.launch")
    argv = (
        *invocation,
        str(registration.selected_file(str(request.registration_path))),
        str(cwd),
        "" if fresh else request.session_id or "",
    )
    # Core owns the outer cwd; the captured native cwd is an explicit helper arg.
    return LaunchPlan(
        argv, request.launch_directory, environment, fresh_session=fresh, finalizes_history=True
    )


def _identity(child):
    process = psutil.Process(child.pid)
    return ProcessIdentity(child.pid, process.create_time())


def _wait_ready(child, identity, endpoint, home, budget):
    while True:
        if child.poll() is not None:
            raise api.APIError("Codex owned server exited during startup")
        try:
            return api.Client(endpoint, identity, home, budget.remaining())
        except (FileNotFoundError, ConnectionRefusedError):
            time.sleep(min(0.02, budget.remaining()))


def _bootstrap(client, tui, backend, cwd, requested, budget):
    while True:
        budget.remaining()
        if tui.poll() is not None or backend.poll() is not None:
            raise api.APIError("Codex native child exited before registration")
        row = owned.root(client, cwd, requested)
        if row is not None:
            return row
        time.sleep(min(0.02, budget.remaining()))


def _visible_endpoints(native, tui, environment, budget):
    """Discover against our actual remote TUI, never its headless server owner.

    Only endpoint metadata is returned. The registered backend identity and
    existing lack of safe-terminal attestation remain unchanged.
    """
    from ...tmux import TmuxTransport

    if tui.poll() is not None:
        return {}
    try:
        identity = _identity(tui)
        visible = replace(native, owner=replace(native.owner, process=identity))
        endpoints = TmuxTransport().discover_current(visible, environment, budget.remaining())
        return endpoints if tui.poll() is None and _identity(tui) == identity else {}
    except (OSError, psutil.Error):
        return {}


def _stop(child, timeout):
    """Signal only our unreaped child. Forced exit is not a flushed checkpoint."""
    if child is None:
        return True
    forced = False
    deadline = time.monotonic() + timeout
    if child.poll() is None:
        child.terminate()
    try:
        child.wait(timeout=timeout * 0.8)
    except subprocess.TimeoutExpired:
        forced = True
        child.kill()
        try:
            child.wait(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            return False
    return not forced


def _endpoint_identity(endpoint):
    return owned.endpoint_identity(endpoint)


def _cleanup_endpoint(directory, endpoint, identity):
    if identity is None:
        if endpoint.exists() or endpoint.is_symlink():
            raise api.APIError("Codex unverified endpoint cleanup refused")
    else:
        owned.remove_endpoint(endpoint, identity)
    # Never recursively remove native/user files in the private directory.
    directory.rmdir()


def _empty_final_sync(receipt, adapters, environment, budget):
    """Prove no history work under the original receipt, never infer a cursor."""
    from ...launch import guard
    from ..base import LaunchRequest

    store = HistoryStore(receipt.target, Environment.from_environ(environment))
    if not store.index_path.exists():
        return False  # Preserve ordinary disabled/non-enabling synchronization.
    store._layout()
    with (
        mutation_lock(store.lock_target, budget.remaining()),
        mutation_lock(receipt.target, budget.remaining()),
    ):
        pin = store.pin()
        if pin.import_sha256 is not None:
            raise HistoryConflict("unresolved native import cannot authorize launch")
        snapshot = store.snapshot()
        if snapshot is None or (
            snapshot.source is not None
            or snapshot.events
            or snapshot.sessions
            or snapshot.portable_sessions
            or snapshot.losses
            or snapshot.revision
            or snapshot.pending_import
        ):
            return False
        data = read_registration(receipt.target)
        if (
            data["harness"] != "codex"
            or data["codex"]["session_id"] != receipt.session_id
            or registered_owner(receipt.target, data)[0] != receipt.owner
        ):
            return False
        guard(
            receipt.target,
            data,
            adapters,
            budget.remaining(),
            ("codex", receipt.session_id),
            store=store,
            expected_history=pin,
        )
        if not _fresh_session(
            LaunchRequest(
                receipt.target.launch_directory,
                receipt.target.path,
                environment,
                receipt.session_id,
            ),
            budget=budget,
        ):
            return False
        store.check_pin(pin)
        if (
            not same_registration(read_registration(receipt.target), data)
            or registered_owner(receipt.target, data)[0] != receipt.owner
        ):
            raise HistoryConflict("Codex final sync owner changed during empty-source proof")
        return True


def _final_sync_failure(error):
    """Closed facts from an already caught exception; never its message or locals."""
    kind = type(error)
    name = (
        kind.__name__
        if kind
        in {
            GitHarnessError,
            HistoryConflict,
            OSError,
            ValueError,
            RuntimeError,
            FileNotFoundError,
            PermissionError,
            TimeoutError,
            FileExistsError,
            NotADirectoryError,
            IsADirectoryError,
        }
        else "unknown"
    )
    code = error.exit_code if kind in {GitHarnessError, HistoryConflict} else None
    code = int(code) if type(code) is ExitCode else "unknown"
    location = ("unknown", "unknown", "unknown")
    package = Path(__file__).parents[2]
    trace = error.__traceback__
    while trace is not None:
        frame = trace.tb_frame.f_code
        try:
            relative = Path(frame.co_filename).relative_to(package)
        except ValueError:
            pass
        else:
            filename, function = relative.name, frame.co_name
            if (
                len(filename) <= 80
                and filename.endswith(".py")
                and filename[:-3].isascii()
                and filename[:-3].isidentifier()
                and len(function) <= 80
                and function.isascii()
                and function.isidentifier()
                and 0 < trace.tb_lineno <= 1000000
            ):
                location = (filename, function, trace.tb_lineno)
        trace = trace.tb_next
    filename, function, line = location
    return (
        f"exception_class={name}, exception_code={code}, exception_file={filename}, "
        f"exception_function={function}, exception_line={line}"
    )


def finalize(receipt, adapters, environment):
    """Only startup-captured authority; stop still runs after failed final sync."""
    succeeded = True
    try:
        budget = Budget(duration(DEFAULTS.timeout))
        if not _empty_final_sync(receipt, adapters, environment, budget):
            synchronize(
                HistoryStore(receipt.target, Environment.from_environ(environment)),
                adapters,
                environment,
                SyncRequest(
                    budget.remaining(),
                    enable=False,
                    expected_owner=receipt.owner,
                    expected_source=SourceIdentity("codex", receipt.session_id),
                    require_owner=True,
                ),
            )
    except (GitHarnessError, OSError, ValueError, RuntimeError) as error:
        succeeded = False
        print(
            f"git-harness: Codex final history sync failed ({_final_sync_failure(error)})",
            file=sys.stderr,
        )
    finally:
        try:
            stop_workers(
                receipt.target,
                duration(DEFAULTS.stop_timeout),
                agent_id=receipt.owner.agent_id,
                session_id=receipt.session_id,
                expected_owner=receipt.owner,
                adapters=adapters,
            )
        except (GitHarnessError, OSError, ValueError, RuntimeError) as error:
            succeeded = False
            print(
                "git-harness: Codex original-owner worker stop failed "
                f"(launcher_pid={os.getpid()}, {_final_sync_failure(error)})",
                file=sys.stderr,
            )
    return succeeded


@contextmanager
def _cleanup_signals():
    saved = {signum: signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)}
    try:
        for signum in saved:
            signal.signal(signum, signal.SIG_IGN)
        yield
    finally:
        for signum, handler in saved.items():
            signal.signal(signum, handler)


def _wait_native(tui, backend):
    """Wait on the two owned children without polling their lifetime.

    Each waiter reaps only its captured Popen child. A backend exit wakes the
    supervisor even while the TUI is still running; no unrelated child is reaped.
    The normal finally path stops and reaps any surviving child.
    """
    ended = queue.Queue()

    def wait(child):
        while True:
            try:
                ended.put((child, child.wait(timeout=None), None))
                return
            except KeyboardInterrupt:
                continue
            except Exception as error:
                ended.put((child, None, error))
                return

    for child in (tui, backend):
        threading.Thread(target=wait, args=(child,), daemon=True).start()
    while True:
        try:
            child, code, error = ended.get()
        except KeyboardInterrupt:
            # Native Ctrl+C cancels a turn; the children own that behavior.
            continue
        if error is not None:
            raise error
        if child is tui:
            return code
        if tui.poll() is None:
            raise api.APIError("Codex owned backend exited before its TUI")


def run(target, cwd, environment, requested, adapters):
    """Startup bounded; native interactive lifetime unbounded; cleanup bounded."""
    budget = Budget(duration(DEFAULTS.timeout))
    fresh_request = None
    if requested is None and target.path.exists():
        from ..base import LaunchRequest

        data = read_registration(target)
        if data["harness"] == "codex":
            fresh_request = LaunchRequest(
                cwd, target.path, environment, data["codex"]["session_id"]
            )
            if not _fresh_session(fresh_request):
                raise api.APIError("Codex empty-session launch conditions changed")
    candidate = shutil.which("codex", path=environment.get("PATH", ""))
    if candidate is None:
        raise api.APIError("Codex native executable is unavailable")
    binary = owned.executable(candidate, budget)
    home = storage.native_home(environment)
    directory = Path(tempfile.mkdtemp(prefix="gh-codex-", dir="/tmp")).resolve()
    endpoint = directory / "control.sock"
    backend = tui = receipt = endpoint_identity = None
    tui_stop = backend_stop = final_sync = None
    code, clean = int(ExitCode.UNCERTAIN), True
    try:
        backend = subprocess.Popen(
            (str(binary), "app-server", "--listen", "unix://" + str(endpoint)),
            cwd=cwd,
            env=dict(environment),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=sys.stderr,
            start_new_session=True,
            close_fds=True,
        )
        identity = _identity(backend)
        owned.server(identity, endpoint, cwd, home, budget, selected=target.path)
        with _wait_ready(backend, identity, endpoint, home, budget) as client:
            endpoint_identity = _endpoint_identity(endpoint)
            argv = (str(binary), "--remote", "unix://" + str(endpoint))
            if requested is not None:
                argv += ("resume", session_id(requested))
            tui = subprocess.Popen(argv, cwd=cwd, env=dict(environment), close_fds=True)
            row = _bootstrap(client, tui, backend, cwd, requested, budget)
            owned.server(identity, endpoint, cwd, home, budget, selected=target.path)
            if _endpoint_identity(endpoint) != endpoint_identity:
                raise api.APIError("Codex owned endpoint changed during bootstrap")
            if fresh_request is not None and not _fresh_session(fresh_request):
                raise api.APIError("Codex empty-session source changed during startup")
            native = owned.native(row, endpoint, identity, home)
            native = replace(
                native,
                endpoints={
                    **native.endpoints,
                    **_visible_endpoints(native, tui, environment, budget),
                },
            )
            from .handoff import RegistrationAdapter

            registration_adapter = RegistrationAdapter(target, native, budget)
            registered = register(
                target,
                native,
                registration_adapter,
                budget.remaining(),
                adapters={**adapters, "codex": registration_adapter},
                return_receipt=True,
            )
            receipt = Receipt(
                target,
                row.session_id,
                replace(native.owner, agent_id=registered.descriptor["agent_id"]),
            )
        code = _wait_native(tui, backend)
        code = code if code >= 0 else 128 - code
    finally:
        with _cleanup_signals():
            # Native graceful shutdown flushes threads before the final history read.
            # A forced/failed shutdown is explicitly uncertain, even if sync can read.
            try:
                tui_stop = _stop(tui, duration(DEFAULTS.stop_timeout))
                clean = tui_stop and clean
            finally:
                try:
                    backend_stop = _stop(backend, duration(DEFAULTS.stop_timeout))
                    clean = backend_stop and clean
                    if backend is not None and backend.returncode != 0:
                        clean = False
                finally:
                    try:
                        if receipt is not None:
                            final_sync = finalize(receipt, adapters, environment)
                            clean = final_sync and clean
                    finally:
                        if all(
                            child is None or child.poll() is not None for child in (tui, backend)
                        ):
                            try:
                                _cleanup_endpoint(directory, endpoint, endpoint_identity)
                            except (OSError, api.APIError):
                                clean = False
                        else:
                            clean = False
            if not clean:
                returncode = backend.returncode if backend is not None else None
                print(
                    "git-harness: Codex shutdown is uncertain"
                    f" (tui_stop={tui_stop}, backend_stop={backend_stop}, "
                    f"final_sync={final_sync}, backend_reaped={returncode is not None}, "
                    f"backend_returncode={returncode if returncode is not None else 'unknown'})",
                    file=sys.stderr,
                )
    return code if clean else int(ExitCode.UNCERTAIN)


class _Termination(BaseException):
    pass


@warning_scope(new=True)
def main(arguments=None):
    """Installed private helper. No current descriptor lookup during finalization."""
    previous = signal.getsignal(signal.SIGTERM)

    def terminate(signum, frame):
        raise _Termination

    signal.signal(signal.SIGTERM, terminate)
    try:
        arguments = sys.argv[1:] if arguments is None else arguments
        if len(arguments) != 3:
            raise api.APIError("Codex private launch arguments differ")
        selected, directory, requested = arguments
        path = registration.selected_file(selected)
        cwd = Path(directory)
        if not cwd.is_absolute() or cwd.resolve() != cwd:
            raise api.APIError("Codex private launch directory differs")
        if os.environ.get(registration.REGISTRATION) != str(path):
            raise api.APIError("Codex selected-file context differs")
        from .. import HARNESSES
        from .runtime import OwnedAdapter

        sid = session_id(requested) if requested else None
        target = Target(path, cwd)
        return run_with_diagnostics(
            target,
            lambda: run(target, cwd, dict(os.environ), sid, {**HARNESSES, "codex": OwnedAdapter()}),
        )
    except DiagnosticFileError as error:
        print(f"{error.code}: {error}", file=sys.stderr)
        return int(ExitCode.FAILURE)
    except KeyboardInterrupt:
        return 130
    except _Termination:
        return 143
    except GitHarnessError as error:
        print(
            f"git-harness: Codex owned launch refused or failed: {error.code}: {error}",
            file=sys.stderr,
        )
        return int(ExitCode.UNCERTAIN)
    except api.APIError as error:
        print(f"git-harness: Codex owned launch refused or failed: {error}", file=sys.stderr)
        return int(ExitCode.UNCERTAIN)
    except (OSError, ValueError, RuntimeError, psutil.Error) as error:
        print(
            f"git-harness: Codex owned launch refused or failed ({type(error).__name__})",
            file=sys.stderr,
        )
        return int(ExitCode.UNCERTAIN)
    finally:
        signal.signal(signal.SIGTERM, previous)


if __name__ == "__main__":
    raise SystemExit(main())
