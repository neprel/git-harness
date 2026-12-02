"""Scoped official CLI history IO, adapted from session-migrate fefb7190.

MIT License
Copyright (c) 2026 xhluca

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

Adapted conversion.py CLI/version/private regular-file export/import patterns.
Uses our existing codec, budget and candidate receipt, never a runtime dependency.
"""

import os
import shutil
import signal
import sqlite3
import subprocess
import tempfile
import time
from contextlib import closing, suppress
from pathlib import Path

from . import origin
from .api import APIError
from .history import VERSION, HistoryConflict, decode, native_id

LIMIT = 32 * 1024 * 1024


def metadata(selected, session_id, cwd, *, immutable=False, budget=None):
    """Corroborate only native identity/location, never parse message tables."""
    path = origin.canonical(selected["database"])
    try:
        uri = path.as_uri() + "?mode=ro" + ("&immutable=1" if immutable else "")
        timeout = min(1, budget.remaining()) if budget is not None else 0
        with closing(sqlite3.connect(uri, uri=True, timeout=timeout)) as db:
            if budget is not None:
                db.set_progress_handler(lambda: time.monotonic() >= budget.deadline, 100)
            db.execute("PRAGMA query_only = ON")
            db.execute("BEGIN")
            row = db.execute(
                "SELECT id,directory,version FROM session_v2 WHERE id=?", (native_id(session_id),)
            ).fetchone()
            if budget is not None:
                budget.remaining()
    except sqlite3.Error as error:
        raise APIError("native metadata inventory is unverified") from error
    if (
        row is None
        or row[0] != session_id
        or not isinstance(row[1], str)
        or not Path(row[1]).is_absolute()
        or Path(row[1]).resolve() != cwd.resolve()
    ):
        raise APIError("native stored session identity or location is unverified")
    if row[2] != VERSION:
        raise APIError("native stored session version is unverified")


def _call(cli, arguments, environment, cwd, path, budget):
    with path.open("xb") as output, tempfile.TemporaryFile() as errors:
        path.chmod(0o600)
        child = subprocess.Popen(
            [str(cli), *arguments],
            cwd=cwd,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=errors,
            start_new_session=True,
        )
        try:
            code = child.wait(timeout=budget.remaining())
        except BaseException:
            with suppress(ProcessLookupError):
                os.killpg(child.pid, signal.SIGKILL)
            child.wait(timeout=2)
            raise APIError("native CLI history operation did not complete") from None
        finally:
            output.flush()
            os.fsync(output.fileno())
        # Native standalone owns its child via scope/EOF. Do not accept a
        # command that leaves its owned process group alive after cleanup.
        deadline = time.monotonic() + 0.5
        while True:
            try:
                os.killpg(child.pid, 0)
            except ProcessLookupError:
                break
            if time.monotonic() >= deadline:
                os.killpg(child.pid, signal.SIGKILL)
                raise APIError("native scoped helper cleanup is unverified")
            time.sleep(0.01)
        if code != 0 or output.tell() > LIMIT or errors.tell() > LIMIT:
            raise APIError("native CLI history result is unverified")
    budget.remaining()
    return path.read_bytes()


def _cli(environment):
    executable = shutil.which("opencode", path=environment.get("PATH", ""))
    if executable is None:
        home = environment.get("HOME", "")
        candidate = Path(home) / ".opencode/bin/opencode"
        if not candidate.is_file() or not os.access(candidate, os.X_OK):
            raise APIError("pinned native CLI is unavailable")
        executable = str(candidate)
    return Path(executable).resolve()


def transfer(
    selected,
    cwd,
    environment,
    budget,
    session_id,
    *,
    payload=None,
    cursor=None,
    imported_cursor=None,
):
    """One import at most, official export and exact-prefix verification."""
    if not origin.offline(selected):
        raise APIError("native named backend changed before cold IO")
    values = {
        **environment,
        "OPENCODE_DB": selected["database"],
        "OPENCODE_DISABLE_AUTOUPDATE": "true",
        "OPENCODE_DISABLE_PRUNE": "true",
    }
    cli = _cli(values)
    with tempfile.TemporaryDirectory(prefix="git-harness-opencode-") as name:
        directory = Path(name)
        directory.chmod(0o700)
        version = _call(cli, ["--version"], values, cwd, directory / "version", budget)
        if version.decode().strip().removeprefix("opencode v") != VERSION:
            raise APIError("native CLI version differs from the pin")
        try:
            if payload is not None:
                bundle = directory / "import.json"
                bundle.write_bytes(payload)
                bundle.chmod(0o600)
                result = _call(
                    cli,
                    ["session", "import", str(bundle), "--directory", str(cwd), "--standalone"],
                    values,
                    cwd,
                    directory / "import-result",
                    budget,
                )
                if result.decode().strip() != "Imported session: " + session_id:
                    raise APIError("native CLI import confirmation is unverified", ambiguous=True)
            raw = _call(
                cli,
                ["session", "export", session_id, "--standalone"],
                values,
                cwd,
                directory / "export.json",
                budget,
            )
            metadata(selected, session_id, cwd, budget=budget)
            if imported_cursor is not None:
                decode(raw, session_id, cwd, native_version=VERSION, cursor=imported_cursor)
            snapshot = decode(raw, session_id, cwd, native_version=VERSION, cursor=cursor)
            if payload is not None:
                expected = decode(payload, session_id, cwd, native_version=VERSION)
                if snapshot.cursor != expected.cursor:
                    raise APIError("native CLI import readback prefix changed", ambiguous=True)
            if not origin.offline(selected):
                raise APIError("native named backend changed during cold IO")
            budget.remaining()
            return snapshot
        except (OSError, ValueError, APIError, HistoryConflict) as error:
            if payload is None:
                raise
            raise APIError(
                "native CLI import outcome or readback is unverified", ambiguous=True
            ) from error
