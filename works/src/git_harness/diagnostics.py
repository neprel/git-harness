"""Target-local Python diagnostics while an owned Native TUI uses the terminal."""

import os
import stat
import sys
from contextlib import redirect_stderr

from .errors import ExitCode, GitHarnessError
from .session import _runtime_directory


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
