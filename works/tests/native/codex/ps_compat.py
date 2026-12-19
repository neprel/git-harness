"""Owner-approved, fixture-only macOS process query for ordinary Codex.

The generated private PATH helper reads actual OS state with the existing psutil
library. It supports only Codex's observed stat/lstart query, not a general ps.
"""

import hashlib
import math
import os
import sys
import time
from pathlib import Path

import psutil

STATES = {
    psutil.STATUS_IDLE: "I",
    psutil.STATUS_RUNNING: "R",
    psutil.STATUS_SLEEPING: "S",
    psutil.STATUS_STOPPED: "T",
    psutil.STATUS_ZOMBIE: "Z",
}


def process_fields(pid):
    process = psutil.Process(pid)
    with process.oneshot():
        uids = process.uids()
        if uids.real != os.getuid() or uids.effective != os.geteuid():
            raise ValueError("process is outside the fixture user")
        status = process.status()
        created = process.create_time()
    if not process.is_running():
        raise psutil.NoSuchProcess(pid)
    if status not in STATES or type(created) not in (int, float):
        raise ValueError("unknown process observation")
    if not math.isfinite(created) or created <= 0:
        raise ValueError("unknown process birth")
    # Native checks the Z prefix and lstart equality. Preserve psutil's actual
    # state letter; a live R can differ from system ps's S.
    return STATES[status], time.ctime(created)


def main(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    try:
        if sys.platform != "darwin":
            raise ValueError("fixture helper requires macOS")
        if (
            len(arguments) != 6
            or arguments[0] != "-p"
            or arguments[2:] != ["-o", "stat=", "-o", "lstart="]
            or not arguments[1].isascii()
            or not arguments[1].isdecimal()
        ):
            raise ValueError("unsupported fixture query")
        pid = int(arguments[1])
        if pid <= 0 or str(pid) != arguments[1]:
            raise ValueError("unsupported fixture PID")
        status, created = process_fields(pid)
        print(status, created)
        return 0
    except (psutil.Error, OSError, ValueError, OverflowError) as error:
        print(f"fixture process query refused: {type(error).__name__}", file=sys.stderr)
        return 1


def install(workspace):
    path = workspace.bin / "ps"
    if path.exists() or path.is_symlink():
        raise FileExistsError("private process helper already exists")
    source = Path(__file__).resolve()
    workspace.executable(
        "ps", f"import runpy\nrunpy.run_path({str(source)!r}, run_name='__main__')"
    )
    return {
        "name": "fixture_psutil_status_birth",
        "psutil_version": psutil.__version__,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    }


if __name__ == "__main__":
    raise SystemExit(main())
