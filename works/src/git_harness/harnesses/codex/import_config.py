"""Native destination settings for an actual history write, never a preview/probe.

FEATURE-005 R5 permits this temporary scoped backend. It creates no TUI/thread
and uses the same pinned process, peer and rendezvous checks as owned run.
"""

import shutil
import signal
import subprocess
import tempfile
import threading
import time
from contextlib import nullcontext
from pathlib import Path

import psutil

from ...activation import Budget
from ...errors import GitHarnessError
from ...history import HistoryConflict
from . import api, launch, owned, storage


def provider(cwd, environment, deadline):
    """Resolve native layers, then reap our exact child within the write budget."""
    storage._budget(deadline)
    # Reserve part of the caller's existing deadline for owned-child cleanup.
    budget = Budget(max(0, deadline - time.monotonic()) * 0.8)
    child = endpoint_identity = identity = None
    directory = endpoint = None
    configuration_verified = False
    try:
        candidate = shutil.which("codex", path=environment.get("PATH", ""))
        if candidate is None:
            raise api.APIError("Codex import configuration executable is unavailable")
        binary = owned.executable(candidate, budget)
        home = storage.native_home(environment)
        directory = Path(tempfile.mkdtemp(prefix="gh-codex-import-", dir="/tmp")).resolve()
        endpoint = directory / "control.sock"
        child = subprocess.Popen(
            (str(binary), "app-server", "--listen", "unix://" + str(endpoint)),
            cwd=cwd,
            env=dict(environment),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            close_fds=True,
        )
        identity = launch._identity(child)
        owned.server(identity, endpoint, cwd, home, budget)
        with launch._wait_ready(child, identity, endpoint, home, budget) as client:
            endpoint_identity = owned.endpoint_identity(endpoint)
            selected = client.configured_provider(cwd)
            observed_version = client.client_version
            owned.server(identity, endpoint, cwd, home, budget)
        configuration_verified = True
    except (api.APIError, GitHarnessError, OSError, ValueError, psutil.Error) as error:
        raise HistoryConflict("Codex destination configuration could not be verified") from error
    finally:
        if child is not None:
            # Adapter history methods may also be called from a library thread;
            # Python permits changing signal handlers only in the main thread.
            signals = (
                launch._cleanup_signals
                if threading.current_thread() is threading.main_thread()
                else nullcontext
            )
            with signals():
                # Even initialization failure may leave our verified native alias.
                if (
                    identity is not None
                    and endpoint_identity is None
                    and (endpoint.exists() or endpoint.is_symlink())
                ):
                    try:
                        owned.server(
                            identity,
                            endpoint,
                            cwd,
                            home,
                            Budget(max(0, deadline - time.monotonic())),
                        )
                        endpoint_identity = owned.endpoint_identity(endpoint)
                    except (api.APIError, GitHarnessError, OSError, psutil.Error):
                        pass
                try:
                    try:
                        clean = launch._stop(child, max(0, deadline - time.monotonic()))
                    finally:
                        if child.poll() is not None:
                            launch._cleanup_endpoint(directory, endpoint, endpoint_identity)
                    if not clean or (
                        child.returncode != 0
                        and not (configuration_verified and child.returncode == -signal.SIGTERM)
                    ):
                        returncode = child.returncode
                        raise HistoryConflict(
                            "Codex import configuration shutdown is uncertain"
                            f" (stop_result={clean}, reaped={returncode is not None}, "
                            f"returncode={returncode if returncode is not None else 'unknown'}, "
                            f"configuration_verified={configuration_verified})"
                        )
                except (api.APIError, OSError, psutil.Error) as error:
                    raise HistoryConflict(
                        "Codex import configuration cleanup is unverified"
                    ) from error
        elif directory is not None:
            directory.rmdir()
    storage._budget(deadline)
    return selected, observed_version
