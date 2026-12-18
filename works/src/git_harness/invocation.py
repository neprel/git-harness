"""Direct installed module entries, without build or package attestation."""

import os
import re
import subprocess
import sys
from pathlib import Path

from .defaults import DEFAULTS
from .errors import ExitCode, GitHarnessError
from .validation import duration

COMMAND_MARKER = "# git-harness:managed-command:v1"
# Retained only to recognize existing recorded inline workers during manual cleanup.


def installed_invocation(*, module: str | None = None) -> tuple[str, ...]:
    # Do not resolve the executable symlink: doing so can escape a virtualenv.
    executable = Path(sys.executable).absolute()
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise GitHarnessError(
            "executable_unavailable", "installed Python is unavailable", ExitCode.UNAVAILABLE
        )
    return (str(executable), "-I", "-B", "-m", module or "git_harness")


def module_invocation(executable: tuple[str, ...], module: str) -> tuple[str, ...]:
    """Select an adapter's existing module on the configured isolated Python."""
    if len(executable) != 5 or executable[1:] != ("-I", "-B", "-m", "git_harness"):
        raise GitHarnessError(
            "invalid_configuration",
            "hooks require an installed module invocation",
            ExitCode.INVALID,
        )
    return (*executable[:4], module)


def python_interpreter_path(value: object) -> bool:
    """Recognize an absolute Python-named location without reading or running it."""
    return (
        isinstance(value, str)
        and "\0" not in value
        and Path(value).is_absolute()
        and re.fullmatch(
            r"(?:pythonw?|pypy)(?:\d+(?:\.\d+)*)?(?:\.exe)?", Path(value).name, re.IGNORECASE
        )
        is not None
    )


def same_executable(value: str, configured: str) -> bool:
    """Configuration ownership: actual file identity, including verified aliases."""
    try:
        return Path(value).is_absolute() and Path(value).samefile(configured)
    except (OSError, TypeError, ValueError):
        return False


def verify_invocation(executable: tuple[str, ...], directory: Path) -> None:
    direct = len(executable) == 5 and executable[1:] == ("-I", "-B", "-m", "git_harness")
    if not direct:
        raise GitHarnessError(
            "invalid_configuration", "installed module invocation is required", ExitCode.INVALID
        )
    try:
        result = subprocess.run(
            (*executable, "prime"),
            cwd=directory,
            capture_output=True,
            text=True,
            timeout=duration(DEFAULTS.timeout),
            check=False,
        )
    except (OSError, UnicodeError, subprocess.SubprocessError) as error:
        raise GitHarnessError(
            "executable_unavailable", "installed hook invocation cannot run", ExitCode.UNAVAILABLE
        ) from error
    if result.returncode:
        raise GitHarnessError(
            "executable_unavailable", "installed module invocation failed", ExitCode.UNAVAILABLE
        )
    if result.stderr or not result.stdout.startswith("# Git Harness\n"):
        raise GitHarnessError(
            "invalid_configuration", "installed module response is invalid", ExitCode.UNSUPPORTED
        )
