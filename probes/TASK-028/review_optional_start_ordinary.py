"""Actual ordinary Python identity/file units; synthetic executable pin, no Native."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import patch

import psutil

from git_harness.activation import Budget
from git_harness.harnesses.claude import import_activity, metadata


def main():
    pid = os.getpid()
    process = psutil.Process(pid)
    birth = process.create_time()
    checksum = hashlib.sha256(Path(process.exe()).read_bytes()).hexdigest()
    cwd = Path.cwd().resolve()
    sid = "10000000-0000-4000-8000-000000000000"
    results = {}
    with tempfile.TemporaryDirectory(prefix="review-ordinary-generation-") as temporary:
        home = Path(temporary).resolve()
        folder = home / "sessions"
        folder.mkdir(mode=0o700)
        publication = folder / f"{pid}.json"
        record = dict(pid=pid, version=metadata.VERSION, kind="interactive", entrypoint="cli",
                      sessionId=sid, pidDomain="darwin", cwd=str(cwd), status="idle",
                      startedAt=time.time_ns() // 1_000_000)
        native = SimpleNamespace(session_id=sid, launch_directory=cwd)
        with patch.object(metadata, "executable_hashes", return_value={checksum}), patch.object(
            metadata, "platform", SimpleNamespace(machine=lambda: "x86_64")
        ):
            def publish():
                publication.write_text(json.dumps(record))

            def observe():
                return metadata.observe(home, pid, sid, cwd)

            def unknown():
                try:
                    observe()
                except metadata.MetadataUnknown:
                    return True
                return False

            publish()
            before = publication.read_bytes(), publication.stat()
            observed = observe()
            results["actual_macos_epoch_ms_generation_and_ns_file_stamps_accept"] = observed.pid == pid
            results["record_bytes_and_stats_unmodified"] = before == (publication.read_bytes(), publication.stat())
            kernel = metadata._process(pid, time.monotonic() + 5)
            results["full_kernel_birth_preserved"] = kernel[4] == birth
            oracle = subprocess.run(["/bin/ps", "-o", "lstart=", "-p", str(pid)],
                                    env={**os.environ, "LC_ALL":"C", "TZ":"UTC"},
                                    capture_output=True, check=True, timeout=1)
            results["ordinary_system_ps_exact_token"] = observed.proc_start == oracle.stdout.decode().strip()
            registry = import_activity._published(home, Budget(5))
            writers = import_activity._writers(registry, native, Budget(5))
            results["live_import_writer_preserves_full_birth"] = writers == ((pid, kernel, True),)
            record["startedAt"] = int(birth * 1000) - 1000
            publish()
            results["real_same_PID_old_generation_refuses_with_current_write"] = unknown()
            record["startedAt"] = time.time_ns() // 1_000_000
            record["procStart"] = None
            publish()
            results["present_null_never_falls_back"] = unknown()
            record["procStart"] = observed.proc_start
            del record["startedAt"]
            publish()
            results["present_exact_token_does_not_require_generation"] = observe().proc_start == observed.proc_start
    assert all(results.values()), results
    print(json.dumps({"checks":results, "Native_client_invocations":0,
                      "scope":"ordinary local macOS ARM Python process; synthetic Python pin and platform gate only; not Native acceptance"}, indent=2))


if __name__ == "__main__":
    main()
