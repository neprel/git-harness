"""Run from works with uv run python ../probes/TASK-110-simple-history/performance.py.

Synthetic Claude JSONL through the actual owning file decoder and Core collector.
The echo child is owned Python, not a Native client or a model responsiveness claim.
"""

import json
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

from git_harness import history, history_origins, session
from git_harness.harnesses.base import Capabilities, Capability, Unsupported, WriteHistoryRequest
from git_harness.harnesses.claude import read_context, storage
from git_harness.harnesses.claude.history import serialize


class Reader:
    name = "claude"
    capabilities = Capabilities()

    def __init__(self, environment):
        self.environment = environment

    def discover(self, request):
        return Unsupported(Capability.DISCOVER, "controlled cold source")

    def read_history(self, request):
        return storage.read(request, self.environment)


def events(start, count):
    for index in range(start, start + count):
        origin = history.Provenance("measurement", "source", index)
        yield history.PortableEvent(
            history.canonical_event_id(origin), origin, history.EventKind.MESSAGE,
            history.MessageContent("literal generated context " + "content " * 48),
            history.Role.USER if index % 2 == 0 else history.Role.ASSISTANT,
            (datetime(2026, 12, 1, tzinfo=UTC) + timedelta(seconds=index)).isoformat(),
        )


def measure(size):
    with tempfile.TemporaryDirectory(prefix="task110-performance-") as name:
        root = Path(name).resolve()
        environment = {"CLAUDE_CONFIG_DIR": str(root / "profile")}
        incoming = tuple(events(0, size))
        written = storage.materialize(WriteHistoryRequest(
            root, environment, incoming, history.ProjectionBoundary(1, size, incoming[-1].event_id),
            60,
        ))
        native = replace(written.session, history_context=read_context.encode(
            written.session, root / "profile",
        ))
        target = session.Target(root / "state/agent.json", root)
        target.path.parent.mkdir()
        data = {"agent_id": "measurement", "harness": "claude",
                "claude": {"session_id": native.session_id}}
        session.atomic_json(target.path, history_origins.preserve(target, native, data=data))
        store, readers = history.HistoryStore(target), {"claude": Reader(environment)}
        child = subprocess.Popen(
            [sys.executable, "-I", "-c",
             "import sys\nfor line in sys.stdin: print(line,end='',flush=True)"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, cwd=root,
        )
        done, latencies, reports = threading.Event(), [], []
        io = {"native_bytes": 0, "common_bytes": 0}
        original_native, original_common = storage._regular_file, history._read_regular

        @contextmanager
        def native_file(path):
            with original_native(path) as stream:
                def read(size=-1):
                    raw = stream.read(size)
                    io["native_bytes"] += len(raw)
                    return raw
                yield SimpleNamespace(read=read, fileno=stream.fileno)

        def common_file(path):
            raw = original_common(path)
            io["common_bytes"] += len(raw)
            return raw

        storage._regular_file, history._read_regular = native_file, common_file

        def echo():
            while not done.is_set():
                start = time.perf_counter()
                child.stdin.write(b"tick\n")
                child.stdin.flush()
                assert child.stdout.readline() == b"tick\n"
                latencies.append(time.perf_counter() - start)
                done.wait(0.01)

        thread = threading.Thread(target=echo)
        thread.start()
        try:
            def run(label, repeats=1):
                start, cpu = time.perf_counter(), time.process_time()
                before_io = dict(io)
                for _ in range(repeats):
                    result = history.synchronize(
                        store, readers, environment, history.SyncRequest(60), _poll=True,
                    )
                reports.append(dict(stage=label, repetitions=repeats,
                                    elapsed_s=round(time.perf_counter() - start, 4),
                                    cpu_s=round(time.process_time() - cpu, 4),
                                    events=len(store.snapshot().events),
                                    added=result.added_count,
                                    **{key: value - before_io[key] for key, value in io.items()}))

            run("startup")
            run("unchanged", 5)
            for label, count, offset in (("small append", 2, size), ("catch-up", 1000, size + 2)):
                raw, _ = serialize(tuple(events(offset, count)), native.session_id, root)
                rows = [json.loads(line) for line in raw.splitlines()]
                previous = json.loads(native.history_path.read_bytes().splitlines()[-1])
                rows[0]["parentUuid"] = previous["uuid"]
                with native.history_path.open("ab") as output:
                    output.write(b"".join(json.dumps(row).encode() + b"\n" for row in rows))
                run(label)
            run("unchanged after catch-up", 3)
        finally:
            storage._regular_file, history._read_regular = original_native, original_common
            done.set()
            thread.join(timeout=2)
            child.stdin.close()
            child.wait(timeout=2)
            assert not thread.is_alive() and child.returncode == 0
        return dict(initial_events=size, source_bytes=native.history_path.stat().st_size,
                    segments=len(store.snapshot().segments), stages=reports,
                    echo_samples=len(latencies), max_echo_s=round(max(latencies), 4),
                    runtime_families_absent=not store.runtime.exists()
                    and not target.runtime_directory.exists())


if __name__ == "__main__":
    print(json.dumps([measure(100), measure(10000)], indent=2))
