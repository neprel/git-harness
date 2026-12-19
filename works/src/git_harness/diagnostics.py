"""Target-local Python diagnostics while an owned Native TUI uses the terminal."""

import os
import stat
import sys
import threading
from contextlib import contextmanager, redirect_stderr
from contextvars import ContextVar
from pathlib import Path

from .errors import ExitCode, GitHarnessError
from .session import _runtime_directory

_field_scope = ContextVar("native_field_warning_scope", default=None)


@contextmanager
def warning_scope(*, new=False):
    """Keep field observations in one command/helper lifetime, never on disk."""
    if not new and _field_scope.get() is not None:
        yield
        return
    token = _field_scope.set((set(), threading.Lock()))
    try:
        yield
    finally:
        _field_scope.reset(token)


def warn_native(harness, operation, field, message):
    # Do not consume a warning before diagnostics become available, or open a log.
    if not isinstance(sys.stderr, _Stream):
        return
    state = _field_scope.get()
    if state is None:
        warn(message)
        return
    seen, lock = state
    key = harness, operation, field
    with lock:
        if key not in seen:
            warn(message)
            seen.add(key)


def native_fields(harness, value, known, optional=(), *, operation="read_history"):
    for field in sorted(set(value) - set(known)):
        warn_native(
            harness,
            operation,
            field,
            f"warning: {harness} {operation}: additional native field {field!a:.80}",
        )
    for field in optional:
        if field not in value:
            warn_native(
                harness,
                operation,
                field,
                f"warning: {harness} {operation}: missing optional native field {field}",
            )


class DiagnosticFileError(GitHarnessError):
    def __init__(self, path):
        super().__init__("operation_failed", f"cannot open diagnostic file: {path}")


class _Stream:
    def __init__(self, file):
        self.file, self.failed = file, False

    def __getattr__(self, name):
        return getattr(self.file, name)

    def write(self, text):
        try:
            if self.file.write(text) != len(text):
                self.failed = True
        except (OSError, UnicodeError, ValueError):
            self.failed = True
        return len(text)

    def flush(self):
        try:
            self.file.flush()
        except (OSError, UnicodeError, ValueError):
            self.failed = True

    def close(self):
        try:
            self.file.close()
        except (OSError, UnicodeError, ValueError):
            self.failed = True


def warn(message):
    """Retain nonfatal warnings only in an already active diagnostic stream."""
    if isinstance(sys.stderr, _Stream):
        print(message, file=sys.stderr)


def warn_exception(message, error):
    """Closed caught-error facts in an active log; no message, locals or console."""
    if not isinstance(sys.stderr, _Stream):
        return
    name = type(error).__name__
    name = name if name.isascii() and name.isidentifier() and len(name) <= 80 else "unknown"
    code = error.exit_code if isinstance(error, GitHarnessError) else None
    code = int(code) if type(code) is ExitCode else "unknown"
    location = ("unknown", "unknown", "unknown")
    trace = error.__traceback__
    while trace is not None:
        frame = trace.tb_frame.f_code
        try:
            filename = Path(frame.co_filename).relative_to(Path(__file__).parent).name
        except ValueError:
            pass
        else:
            function = frame.co_name
            if (
                filename.endswith(".py")
                and filename[:-3].isascii()
                and filename[:-3].isidentifier()
                and len(filename) <= 80
                and function.isascii()
                and function.isidentifier()
                and len(function) <= 80
            ):
                location = (filename, function, trace.tb_lineno)
        trace = trace.tb_next
    filename, function, line = location
    errno = error.errno if isinstance(error, OSError) and type(error.errno) is int else "unknown"
    warn(
        f"{message} (launcher_pid={os.getpid()}, exception_class={name}, "
        f"exception_code={code}, exception_errno={errno}, exception_file={filename}, "
        f"exception_function={function}, exception_line={line})"
    )


@warning_scope()
def run_with_diagnostics(target, operation):
    """Keep diagnostic I/O failures outside the original operation and cleanup."""
    path = target.runtime_directory / "diagnostics.log"
    try:
        _runtime_directory(target)
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
        flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        descriptor = os.open(path, flags, 0o600)
        try:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise OSError("diagnostic destination is not a regular file")
            file = os.fdopen(descriptor, "a", encoding="utf-8", buffering=1)
        except BaseException:
            os.close(descriptor)
            raise
    except (OSError, ValueError) as error:
        raise DiagnosticFileError(path) from error
    stream = _Stream(file)
    try:
        with redirect_stderr(stream):
            result = operation()
    finally:
        stream.flush()
        stream.close()
        if stream.failed:
            print(
                f"operation_failed: diagnostic file write or flush failed: {path}", file=sys.stderr
            )
    return result if result or not stream.failed else ExitCode.FAILURE
