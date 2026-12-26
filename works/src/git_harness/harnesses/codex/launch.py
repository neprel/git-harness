"""Remote TUI attachment using Native-owned backend lifetime.

Metadata checks and delivery never start a backend. Only an explicit managed
launch may request Native daemon startup or zero-turn fresh thread creation.
"""

import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...diagnostics import run_with_diagnostics, warning_scope
from ...errors import ExitCode, GitHarnessError
from ...history import HistoryConflict, HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...invocation import installed_invocation
from ...processes import ProcessIdentity
from ...runtime import Budget, peer_identity
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    mutation_lock,
    native_session,
    read_registration,
    register,
    retained_native_sessions,
    same_registration,
)
from ...validation import duration
from ..base import LaunchPlan, ReadHistoryRequest, ReadHistoryResult
from . import api, owned, read_context, registration, storage
from .history import FORMATS, _json, session_id


@dataclass(frozen=True)
class Receipt:
    target: Target
    session_id: str
    owner: RuntimeOwner
    native: NativeSession | None = None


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


def _fresh_session(request, *, budget=None, source=None):
    target = Target(request.registration_path, request.launch_directory)
    if request.session_id is None or not target.path.exists():
        return False
    snapshot = HistoryStore(target, Environment.from_environ(request.environment)).snapshot()
    if snapshot is not None and (
        snapshot.source is not None
        or snapshot.events
        or snapshot.sessions
        or snapshot.portable_sessions
        or snapshot.losses
        or snapshot.revision
        or snapshot.pending_import
    ):
        return False
    data = read_registration(target)
    if data["harness"] != "codex" or data["codex"]["session_id"] != request.session_id:
        return False
    native = source if source is not None else native_session(target, data)
    if (
        native.harness != "codex" or native.session_id != request.session_id
        or native.history_context is None
    ):
        return False
    budget = Budget(duration(DEFAULTS.timeout)) if budget is None else budget
    if not storage.absent_source(native, budget.remaining()):
        return False
    from .runtime import writer_active

    # Never replace a potentially live SID; Native may attach it instead.
    return writer_active(native, budget) is False


def plan(request):
    cwd, environment = _route(request)
    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    empty_resume = _empty_resume(request, budget, cwd=cwd, environment=environment)
    fresh = not empty_resume and _fresh_session(request, budget=budget)
    invocation = installed_invocation(module="git_harness.harnesses.codex.launch")
    argv = (
        *invocation,
        str(registration.selected_file(str(request.registration_path))),
        str(cwd),
        "" if fresh else request.session_id or "",
    )
    # Core owns the outer cwd; the captured native cwd is an explicit helper arg.
    return LaunchPlan(
        argv, request.launch_directory, environment, fresh_session=fresh,
        finalizes_history=True, empty_resume=empty_resume,
    )


def _empty_resume(request, budget, *, cwd, environment):
    """Qualify only a current, complete zero-turn root at the requested SID."""
    if request.session_id is None:
        return False
    target = Target(request.registration_path, request.launch_directory)
    if not target.path.exists():
        return False
    data = read_registration(target)
    if data["harness"] != "codex" or data["codex"]["session_id"] != request.session_id:
        return False
    snapshot = HistoryStore(target, Environment.from_environ(request.environment)).snapshot()
    if snapshot is not None and (
        snapshot.source is not None or snapshot.events or snapshot.sessions or snapshot.losses
        or snapshot.revision or snapshot.pending_import or snapshot.portable_sessions
    ):
        return False
    native = native_session(target, data)
    if native.history_context is None or not storage.absent_source(native, budget.remaining()):
        return False
    address = native.endpoints.get("socket")
    endpoint = Path(address) if address is not None else (
        read_context.home(native) / "app-server-control/app-server-control.sock"
    )
    if not endpoint.exists() and not endpoint.is_symlink():
        return False  # Cold addressing only; fresh still requires strict absent/inactive proof.
    try:
        # Existing endpoint is mandatory: metadata lookup never starts a daemon.
        with _native_backend(None, target, cwd, environment, budget, endpoint=endpoint) as (
            client, _, _, _
        ):
            loaded = client.loaded()
            if request.session_id not in loaded:
                return False  # Not loaded is not source absence; fresh rechecks the file/lock.
            if loaded.count(request.session_id) != 1:
                raise HistoryConflict("Codex selected loaded root is ambiguous")
            if not client.empty(request.session_id, cwd):
                raise HistoryConflict("Codex loaded root has no complete empty history proof")
        if not same_registration(read_registration(target), data):
            raise HistoryConflict("Codex selected empty root changed during planning")
        if not storage.absent_source(native, budget.remaining()):
            raise HistoryConflict("Codex empty Native source changed during planning")
        return True
    except (api.APIError, OSError, psutil.Error) as error:
        raise HistoryConflict("Codex existing empty root could not be verified") from error


def _identity(child):
    process = psutil.Process(child.pid)
    return ProcessIdentity(child.pid, process.create_time())


@contextmanager
def _native_backend(binary, target, cwd, environment, budget, *, endpoint=None):
    """Join an existing server or ask Native to own its normal daemon lifetime.

    No backend Popen, stop, update, restart or socket removal belongs to this
    context. Native start prepares only a missing local CLI package; it can refuse.
    """
    home = storage.native_home(environment)
    if endpoint is None:
        if binary is None:
            raise api.APIError("Codex Native startup requires an explicit executable")
        try:
            result = subprocess.run(
                (str(binary), "app-server", "daemon", "start"),
                cwd=cwd, env=dict(environment), stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=sys.stderr, timeout=budget.remaining(),
                check=False, close_fds=True,
            )
        except subprocess.TimeoutExpired as error:
            raise api.APIError("Codex Native daemon startup result is unknown") from error
        if result.returncode != 0 or len(result.stdout) > api.LIMIT:
            raise api.APIError("Codex Native daemon startup failed")
        value = _json(result.stdout.decode("utf-8"))
        endpoint = home / "app-server-control/app-server-control.sock"
        if (
            not isinstance(value, dict)
            or value.get("status") not in {"started", "alreadyRunning"}
            or value.get("socketPath") != str(endpoint)
        ):
            raise api.APIError("Codex Native daemon startup result is unverified")
    endpoint = Path(endpoint)
    captured = owned.endpoint_identity(endpoint)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(captured.physical))
        pid, uid = peer_identity(connection)
        if uid != os.getuid():
            raise api.APIError("Codex Native backend belongs to another user")
        process = psutil.Process(pid)
        identity = ProcessIdentity(pid, process.create_time())
        owned.server(identity, endpoint, cwd, home, budget, selected=target.path)
        if peer_identity(connection) != (pid, uid):
            raise api.APIError("Codex Native backend changed during connection")
    with api.Client(captured.physical, identity, home, budget.remaining()) as client:
        if owned.endpoint_identity(endpoint) != captured:
            raise api.APIError("Codex Native endpoint changed during connection")
        _provider_environment(client, identity, cwd, environment)
        yield client, identity, endpoint, home
        owned.server(identity, endpoint, cwd, home, budget, selected=target.path)
        if owned.endpoint_identity(endpoint) != captured:
            raise api.APIError("Codex Native endpoint changed during lookup")


def _provider_environment(client, identity, cwd, environment):
    """A warm daemon keeps its own environment; never silently replace credentials."""
    config = client.configuration(cwd)
    provider = config.get("model_provider")
    if provider is None:
        provider = "openai"
    providers = config.get("model_providers", {})
    if not isinstance(provider, str) or not isinstance(providers, dict):
        raise api.APIError("Codex receiving provider configuration is unverified")
    selected = providers.get(provider, {})
    if not isinstance(selected, dict):
        raise api.APIError("Codex receiving provider configuration is unverified")
    headers = selected.get("env_http_headers", {})
    if headers is None:
        headers = {}
    if not isinstance(headers, dict):
        raise api.APIError("Codex receiving provider headers are unverified")
    names = list(headers.values())
    if selected.get("env_key") is not None:
        names.append(selected["env_key"])
    if any(not isinstance(key, str) or not key or "\0" in key for key in names):
        raise api.APIError("Codex receiving provider environment is unverified")
    keys = set(names)
    if provider == "openai":
        keys.update(("OPENAI_API_KEY", "OPENAI_BASE_URL"))
    actual = psutil.Process(identity.pid).environ()
    if any(actual.get(key) != environment.get(key) for key in keys):
        raise api.APIError("Codex receiving backend environment differs")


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
        if tui.poll() is not None or (backend is not None and backend.poll() is not None):
            raise api.APIError("Codex native child exited before registration")
        row = owned.root(client, cwd, requested, pending=True)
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

    if receipt.native is not None and (
        receipt.native.harness != "codex"
        or receipt.native.session_id != receipt.session_id
        or receipt.native.launch_directory != receipt.target.launch_directory
        or receipt.native.owner != receipt.owner
    ):
        raise HistoryConflict("Codex final source differs from captured recipient")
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
            or data["agent_id"] != receipt.owner.agent_id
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
    from .runtime import connection, writer_active

    live_empty = False
    if receipt.native is not None and writer_active(receipt.native, budget) is True:
        if storage.absent_source(receipt.native, budget.remaining()):
            with connection(receipt.native, budget, selected=receipt.target.path) as client:
                live_empty = client.empty(receipt.session_id, receipt.target.launch_directory)
        if not live_empty:
            return False
    else:
        if not _fresh_session(
            LaunchRequest(
                receipt.target.launch_directory,
                receipt.target.path,
                environment,
                receipt.session_id,
            ),
            budget=budget, source=receipt.native,
        ):
            return False
    with (
        mutation_lock(store.lock_target, budget.remaining()),
        mutation_lock(receipt.target, budget.remaining()),
    ):
        store.check_pin(pin)
        if (
            not same_registration(read_registration(receipt.target), data)
            or read_registration(receipt.target)["agent_id"] != receipt.owner.agent_id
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
    """Checkpoint the captured source; resource cleanup belongs to its creator."""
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


def _wait_native(tui):
    """Wait only for our remote frontend; Native owns the backend lifetime."""
    while True:
        try:
            return tui.wait()
        except KeyboardInterrupt:
            continue  # Native owns Ctrl+C turn cancellation.


def _start_fresh(client, cwd, home, budget):
    """Verify Native's persisted zero-turn source before independent remote attach."""
    created = client.start(cwd)
    sid = created.session_id
    native = NativeSession("codex", sid, cwd, history_path=created.path)
    native = replace(native, history_context=read_context.encode(native, home))
    result = storage.read(ReadHistoryRequest(native, budget.remaining()), {"CODEX_HOME": str(home)})
    if (
        not isinstance(result, ReadHistoryResult)
        or result.session.session_id != sid or result.session.launch_directory != cwd
        or result.session.history_path is None or result.events or result.losses
        or result.projection is not None
        or result.cursor.format_version != FORMATS["paginated"]
        or result.cursor.record_count <= 0 or not result.cursor.byte_offset
        or result.cursor.byte_offset != result.session.history_path.stat().st_size
    ):
        raise api.APIError("Codex fresh persisted history is unverified")
    budget.remaining()
    return sid


def run(target, cwd, environment, requested, adapters):
    """Bounded attachment to a Native-owned backend; no shared-backend cleanup."""
    budget = Budget(duration(DEFAULTS.timeout))
    before = read_registration(target) if target.path.exists() else None
    fresh_request = None
    if requested is None and before is not None and before["harness"] == "codex":
        from ..base import LaunchRequest

        fresh_request = LaunchRequest(cwd, target.path, environment, before["codex"]["session_id"])
        if not _fresh_session(fresh_request):
            raise api.APIError("Codex empty-session launch conditions changed")
    candidate = shutil.which("codex", path=environment.get("PATH", ""))
    if candidate is None:
        raise api.APIError("Codex native executable is unavailable")
    binary = owned.executable(candidate, budget)
    endpoint = None
    if requested is not None and before is not None and before["harness"] == "codex":
        saved = native_session(target, before)
        address = saved.endpoints.get("socket")
        if saved.session_id == requested and isinstance(address, str):
            hint = Path(address)
            if hint.exists() or hint.is_symlink():
                endpoint = hint
    tui = receipt = None
    code, clean = int(ExitCode.UNCERTAIN), True
    try:
        with _native_backend(binary, target, cwd, environment, budget, endpoint=endpoint) as (
            client, identity, endpoint, home
        ):
            endpoint_identity = _endpoint_identity(endpoint)
            # Explicit fresh intent only; Continue/resume never creates a thread.
            sid = (
                _start_fresh(client, cwd, home, budget)
                if requested is None else session_id(requested)
            )
            argv = (str(binary), "--remote", "unix://" + str(endpoint), "resume", sid)
            tui = subprocess.Popen(argv, cwd=cwd, env=dict(environment), close_fds=True)
            row = _bootstrap(client, tui, None, cwd, sid, budget)
            owned.server(identity, endpoint, cwd, home, budget, selected=target.path)
            if _endpoint_identity(endpoint) != endpoint_identity:
                raise api.APIError("Codex Native endpoint changed during bootstrap")
            if fresh_request is not None and not _fresh_session(fresh_request):
                raise api.APIError("Codex empty-session source changed during startup")
            native = owned.native(row, endpoint, identity, home)
            native = replace(native, endpoints={
                **native.endpoints, **_visible_endpoints(native, tui, environment, budget)
            })
            from ...session import current_session, same_native_recipient
            from .runtime import OwnedAdapter

            adapter = adapters.get("codex", OwnedAdapter())
            latest = read_registration(target) if target.path.exists() else None
            publish = same_registration(latest, before)
            if not publish and latest is not None:
                try:
                    current = current_session(target, {**adapters, "codex": adapter},
                                              budget.remaining(), data=latest,
                                              environment=environment)
                    publish = same_native_recipient(
                        replace(native, owner=replace(
                            native.owner, agent_id=current.owner.agent_id
                        )),
                        current,
                    )
                except (GitHarnessError, OSError, ValueError, psutil.Error):
                    publish = False
            if publish:
                registered = register(
                    target, native, adapter, budget.remaining(),
                    adapters={**adapters, "codex": adapter}, expected_registration=latest,
                )
                captured = replace(native, owner=replace(
                    native.owner, agent_id=registered["agent_id"]
                ))
                receipt = Receipt(target, sid, captured.owner, native=captured)
        code = _wait_native(tui)
        code = code if code >= 0 else 128 - code
    finally:
        with _cleanup_signals():
            # Only the exact foreground child is ours. No daemon stop, endpoint
            # unlink, conversation deletion or assumption of backend exclusivity.
            try:
                clean = _stop(tui, duration(DEFAULTS.stop_timeout)) and clean
            finally:
                if receipt is not None:
                    clean = finalize(receipt, adapters, environment) and clean
            if not clean:
                print("git-harness: Codex frontend cleanup or final history sync failed",
                      file=sys.stderr)
    return code if code != 0 or clean else int(ExitCode.UNCERTAIN)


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
