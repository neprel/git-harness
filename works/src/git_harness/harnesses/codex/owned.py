"""Private identities on an explicitly owned native server, never a daemon lookup.

Separate from the embedded SessionStart guard: these exact standalone argv and
RPC facts do not broaden that guard or establish optional activation ownership.
"""

import hashlib
import os
from dataclasses import replace
from pathlib import Path

import psutil

from ...session import NativeSession, RuntimeOwner, process_alive
from . import api, read_context, registration, storage


def executable(path, budget):
    """Verify bytes without executing version/help or loading native user state."""
    if not registration._supported_platform():
        raise api.APIError("Codex owned-server platform is unverified")
    path = Path(path).resolve(strict=True)
    if not os.access(path, os.X_OK):
        raise api.APIError("Codex owned-server executable is unavailable")
    digest = hashlib.sha256()
    with storage._regular_file(path) as stream:
        while True:
            budget.remaining()
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    if digest.hexdigest() != registration.NATIVE_SHA256:
        raise api.APIError("Codex owned-server executable is unverified")
    return path


def server(identity, endpoint, cwd, home, budget, *, selected=None):
    """Exact existing native process, not a process-name or socket-only proof."""
    if process_alive(identity) is not True:
        raise api.APIError("Codex owned server is not current")
    process = psutil.Process(identity.pid)
    facts = registration._snapshot(process)
    actual, uid, binary, arguments, native_cwd, environment = facts
    endpoint = Path(endpoint)
    if (
        actual != identity
        or uid != os.getuid()
        or not endpoint.is_absolute()
        or str(endpoint.resolve()) != str(endpoint)
        or arguments != (str(binary), "app-server", "--listen", "unix://" + str(endpoint))
        or native_cwd != cwd.resolve()
        or storage.native_home(environment) != home.resolve()
        or (selected is not None and environment.get(registration.REGISTRATION) != str(selected))
    ):
        raise api.APIError("Codex owned-server process context differs")
    executable(binary, budget)
    if registration._snapshot(process) != facts or process_alive(identity) is not True:
        raise api.APIError("Codex owned-server process changed")


def root(client, cwd, requested=None):
    """None means native TUI has not yet loaded its root; ambiguity refuses."""
    identities = client.loaded()
    if not identities:
        return None
    if len(identities) != 1 or requested not in (None, identities[0]):
        raise api.APIError("Codex owned endpoint has an unexpected loaded root")
    row = client.thread(identities[0], cwd)
    if (
        not row.loaded
        or not row.direct_input
        or row.parent_id is not None
        or row.ephemeral
        or row.status not in {"idle", "active"}
    ):
        raise api.APIError("Codex owned endpoint has no available direct root")
    return row


def native(row, endpoint, identity, home):
    result = NativeSession(
        "codex",
        row.session_id,
        row.cwd,
        endpoints={"socket": str(endpoint)},
        history_path=row.path,
        owner=RuntimeOwner("", identity, "codex:" + row.session_id),
    )
    return replace(result, history_context=read_context.encode(result, home))
