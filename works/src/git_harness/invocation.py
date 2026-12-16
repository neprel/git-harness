"""Installed isolated callbacks and guarded private owned-launch invocations."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from . import __version__
from .defaults import DEFAULTS
from .errors import ExitCode, GitHarnessError
from .validation import duration

COMMAND_MARKER = "# git-harness:managed-command:v1"
# Keep package resolution isolated from cwd/PYTHONPATH. Verify before importing
# product code or dispatching an operation. Native command quoting stays adapter-owned.
GUARD = (
    COMMAND_MARKER
    + """
import hashlib,json,sys
from pathlib import Path
from importlib import metadata,util
try:
    version,origin,expected=sys.argv[1:4]
    spec=util.find_spec("git_harness")
    if metadata.version("git-harness") != version or spec is None or spec.origin is None:
        raise ValueError()
    actual=Path(spec.origin).resolve()
    if str(actual) != origin:
        raise ValueError()
    files=sorted(p for p in actual.parent.rglob("*") if p.is_file() and p.suffix in {".py",".ts"})
    records=[(str(p.relative_to(actual.parent)),hashlib.sha256(p.read_bytes()).hexdigest())
             for p in files]
    digest=hashlib.sha256(json.dumps(records,separators=(",",":")).encode()).hexdigest()
    if digest != expected:
        raise ValueError()
except (ValueError,TypeError,OSError,ImportError,AttributeError):
    print("installation_changed: configured git-harness is missing or changed; "
          "reinstall the pinned version and rerun config",file=sys.stderr)
    raise SystemExit(4)
from git_harness.cli import main
raise SystemExit(main(sys.argv[4:]))
"""
)


def installed_invocation(*, module: str | None = None) -> tuple[str, ...]:
    # Do not resolve the executable symlink: doing so can escape a virtualenv.
    executable = Path(sys.executable).absolute()
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise GitHarnessError(
            "executable_unavailable", "installed Python is unavailable", ExitCode.UNAVAILABLE
        )
    if module is not None:
        return (str(executable), "-I", "-B", "-m", module)
    origin = Path(__file__).resolve().parent / "__init__.py"
    files = sorted(
        p for p in origin.parent.rglob("*") if p.is_file() and p.suffix in {".py", ".ts"}
    )
    records = [
        (str(p.relative_to(origin.parent)), hashlib.sha256(p.read_bytes()).hexdigest())
        for p in files
    ]
    digest = hashlib.sha256(json.dumps(records, separators=(",", ":")).encode()).hexdigest()
    return (str(executable), "-I", "-B", "-c", GUARD, __version__, str(origin), digest)


def module_invocation(executable: tuple[str, ...], module: str) -> tuple[str, ...]:
    """Select an adapter's existing module on the configured isolated Python."""
    if len(executable) != 5 or executable[1:] != ("-I", "-B", "-m", "git_harness"):
        raise GitHarnessError(
            "invalid_configuration",
            "hooks require an installed module invocation",
            ExitCode.INVALID,
        )
    return (*executable[:4], module)


def same_executable(value: str, configured: str) -> bool:
    """Configuration ownership: actual file identity, including verified aliases."""
    try:
        return Path(value).is_absolute() and Path(value).samefile(configured)
    except (OSError, TypeError, ValueError):
        return False


def verify_invocation(executable: tuple[str, ...], directory: Path) -> None:
    direct = len(executable) == 5 and executable[1:] == ("-I", "-B", "-m", "git_harness")
    try:
        result = subprocess.run(
            (*executable, "prime" if direct else "--version"),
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
    if (
        result.returncode
        or result.stderr
        or not direct
        and result.stdout.strip() != f"git-harness {__version__}"
    ):
        raise GitHarnessError(
            "installation_changed",
            "installed invocation failed verification; check the installation and rerun config"
            if direct
            else "installed hook invocation failed verification; reinstall and rerun config",
            ExitCode.UNSUPPORTED,
        )
