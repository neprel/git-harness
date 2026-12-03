"""Probe-only system-compiler feasibility; no installed dependency or Native."""

import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
from tests.support.native_isolation import confinement_command
from tests.support.workspace import Workspace

SOURCE = Path(__file__).with_name("claude_ps_compiled_candidate.c")
COMPILER = Path("/Library/Developer/CommandLineTools/usr/bin/clang")
SDK = Path("/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk")
MOCK = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <libproc.h>
static int count;
static void report(void) { fprintf(stderr,"%d\n",count); }
__attribute__((constructor)) static void init(void) { atexit(report); }
uid_t probe_uid(void) { return 10; }
int probe_info(int pid, int flavor, uint64_t arg, void *buffer, int size) {
    (void)flavor; (void)arg; (void)size;
    if (pid != 42) abort();
    count++;
    const char *kind=getenv("PROBE_CASE");
    if (!strcmp(kind,"read_error")) return 0;
    struct proc_bsdinfo *info=buffer;
    memset(info,0,sizeof(*info));
    info->pbi_ruid=(!strcmp(kind,"foreign_uid") ||
        (!strcmp(kind,"changed_uid") && count==2)) ? 11 : 10;
    info->pbi_start_tvsec=1796295600;
    info->pbi_start_tvusec=500000;
    if (!strcmp(kind,"changed_seconds") && count==2) info->pbi_start_tvsec++;
    if (!strcmp(kind,"changed_microseconds") && count==2) info->pbi_start_tvusec++;
    return sizeof(*info);
}
"""


def confined(command):
    return confinement_command("darwin", command, {"sandbox-exec": "/usr/bin/sandbox-exec"})


def main():
    assert sys.platform == "darwin" and COMPILER.is_file()
    assert all((SDK / "usr/include" / name).is_file() for name in ("libproc.h", "sys/proc_info.h"))
    records = []
    with tempfile.TemporaryDirectory(prefix="task028-compiled-ps-") as directory:
        root = Path(directory)
        executable = root / "ps"
        subprocess.run(
            [
                str(COMPILER),
                "-isysroot",
                str(SDK),
                "-std=c11",
                "-O2",
                "-Wall",
                "-Wextra",
                "-Werror",
                str(SOURCE),
                "-lproc",
                "-o",
                str(executable),
            ],
            check=True,
            capture_output=True,
            timeout=30,
        )
        executable.chmod(0o700)
        digest = hashlib.sha256(executable.read_bytes()).hexdigest()
        for fixture in ("ordinary", "channels"):
            workroot = root / fixture
            workroot.mkdir()
            workspace = Workspace(workroot)
            environment = workspace.environment.copy()
            environment.update(
                PATH=str(root)
                + ":"
                + str(Path(sys.executable).parent)
                + ":/usr/local/bin:/usr/bin:/bin",
                LC_ALL="C.UTF-8" if fixture == "channels" else "C",
                TZ="Pacific/Honolulu",
                TERM="xterm-256color",
                ANTHROPIC_API_KEY="local-dummy",
            )
            child = subprocess.Popen(
                confined(
                    [
                        sys.executable,
                        "-I",
                        "-c",
                        "import sys;print('ready',flush=True);sys.stdin.readline()",
                    ]
                ),
                env=environment,
                cwd=workspace.work,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            try:
                assert child.stdout.readline() == b"ready\n"
                before = psutil.Process(child.pid).create_time()
                argv = ["-o", "lstart=", "-p", str(child.pid)]
                oracle = subprocess.run(
                    ["/bin/ps", *argv],
                    env={**environment, "LC_ALL": "C", "TZ": "UTC"},
                    capture_output=True,
                    check=True,
                    timeout=1,
                )
                assert oracle.stdout.strip() and not oracle.stderr
                for profile in (False, True):
                    command = ["ps", *argv]
                    if profile:
                        command = confined(command)
                    started = time.monotonic()
                    value = subprocess.run(
                        command,
                        env={**environment, "LC_ALL": "C", "TZ": "UTC"},
                        cwd=workspace.work,
                        capture_output=True,
                        timeout=1,
                        check=True,
                    )
                    elapsed = time.monotonic() - started
                    assert (
                        elapsed < 1
                        and not value.stderr
                        and value.stdout.strip() == oracle.stdout.strip()
                    )
                    records.append(
                        {
                            "fixture": fixture,
                            "profile": "current" if profile else "none",
                            "exact_real_system_ps_token": True,
                            "helper_total_wall_under_one_second": True,
                            "elapsed_milliseconds": round(elapsed * 1000, 3),
                        }
                    )
                after = subprocess.run(
                    ["/bin/ps", *argv],
                    env={**environment, "LC_ALL": "C", "TZ": "UTC"},
                    capture_output=True,
                    check=True,
                    timeout=1,
                )
                assert after.stdout == oracle.stdout and not after.stderr
                assert psutil.Process(child.pid).create_time() == before
                child.communicate(b"done\n", timeout=2)
                assert child.returncode == 0
                dead = subprocess.run(
                    confined(["ps", *argv]), env=environment, capture_output=True, timeout=1
                )
                assert dead.returncode == 1 and not dead.stdout and not dead.stderr
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=2)
        shim = root / "mock.c"
        shim.write_text(MOCK)
        mock = root / "mock-ps"
        subprocess.run(
            [
                str(COMPILER),
                "-isysroot",
                str(SDK),
                "-std=c11",
                "-O2",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-Dproc_pidinfo=probe_info",
                "-Dgetuid=probe_uid",
                str(SOURCE),
                str(shim),
                "-o",
                str(mock),
            ],
            capture_output=True,
            check=True,
            timeout=30,
        )
        cases = []
        for name, reads, success in (
            ("valid", 2, True),
            ("read_error", 1, False),
            ("foreign_uid", 1, False),
            ("changed_uid", 2, False),
            ("changed_seconds", 2, False),
            ("changed_microseconds", 2, False),
        ):
            value = subprocess.run(
                [str(mock), "-o", "lstart=", "-p", "42"],
                env={**os.environ, "PROBE_CASE": name},
                capture_output=True,
                timeout=1,
            )
            assert value.stderr == f"{reads}\n".encode() and value.returncode == (
                0 if success else 1
            )
            assert value.stdout == (b"Thu Dec  3 11:00:00 2026\n" if success else b"")
            cases.append(
                {
                    "case": name,
                    "known_pid_kernel_reads": reads,
                    "refusal_or_real_shape_control": True,
                }
            )
        invalid = (
            [],
            ["-ef"],
            ["-o", "args=", "-p", "42"],
            *(
                ["-o", "lstart=", "-p", p]
                for p in ("0", "1", "-1", " 2", "2.0", "NaN", "٢", "2147483648")
            ),
        )
        for argv in invalid:
            value = subprocess.run([str(mock), *argv], capture_output=True, timeout=1)
            assert value.returncode == 2 and value.stderr == b"0\n" and not value.stdout
    print(
        json.dumps(
            {
                "compiler_already_available": True,
                "system_headers_already_available": True,
                "platform": sys.platform,
                "architecture": platform.machine(),
                "sdk": SDK.resolve().name,
                "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                "private_binary_sha256": digest,
                "ordinary_truth_cases": records,
                "negative_shim_controls": cases,
                "invalid_argv_zero_kernel_reads": len(invalid),
                "native_client_invocations": 0,
                "limits": (
                    "probe-only existing system compiler; local ARM, not selected fixture/product "
                    "implementation or hosted Intel proof; no dependency install/profile change"
                ),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
