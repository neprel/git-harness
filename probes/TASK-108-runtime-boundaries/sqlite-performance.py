"""Generated SQLite/WAL through the owning reader and common RAM-cached collector.

Run from works: uv run python ../probes/TASK-108-runtime-boundaries/sqlite-performance.py
No Native executable/model runs. Timings are observations, never a speed gate or UI proof.
"""

import json
import sqlite3
import tempfile
import time
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

from git_harness import history, history_origins, session
from git_harness.harnesses.antigravity import history as codec
from git_harness.harnesses.antigravity import read_context, storage
from git_harness.harnesses.base import Capabilities, Capability, NativeSession, Unsupported

SID = "11111111-1111-4111-8111-111111111111"
TRAJECTORY = "22222222-2222-4222-8222-222222222222"
TIME = "2026-12-01T00:00:00Z"


class Reader:
    name = "antigravity"
    capabilities = Capabilities()

    def discover(self, request):
        return Unsupported(Capability.DISCOVER, "controlled cold source")

    def read_history(self, request):
        return storage.read(request)


def events(count):
    for index in range(count):
        provenance = history.Provenance("measurement", "source", index)
        yield history.PortableEvent(
            history.canonical_event_id(provenance),
            provenance,
            history.EventKind.MESSAGE,
            history.MessageContent("generated SQLite context " + "content " * 48),
            history.Role.USER if index % 2 == 0 else history.Role.ASSISTANT,
            (datetime(2026, 12, 1, tzinfo=UTC) + timedelta(seconds=index)).isoformat(),
        )


def measure(count):
    with tempfile.TemporaryDirectory(prefix="gh108-sqlite-") as directory:
        root = Path(directory).resolve()
        home = root / "profile"
        path = home / ".gemini/antigravity-cli/conversations" / (SID + ".db")
        path.parent.mkdir(parents=True)
        raw, _ = codec.serialize_candidate(tuple(events(count)), SID, TRAJECTORY, root, TIME)
        path.write_bytes(raw)
        native = NativeSession("antigravity", SID, root, history_path=path)
        native = replace(native, history_context=read_context.encode(native, home))
        target = session.Target(root / "state/agent.json", root)
        target.path.parent.mkdir()
        data = {
            "agent_id": "measurement",
            "harness": "antigravity",
            "antigravity": {"session_id": SID},
        }
        session.atomic_json(target.path, history_origins.preserve(target, native, data=data))
        store, readers = history.HistoryStore(target), {"antigravity": Reader()}
        observed = {"backup_bytes": 0, "common_bytes": 0}
        reports = []
        original_sqlite, original_common = storage.sqlite3, history._read_regular

        class Connection:
            def __init__(self, *args, **kwargs):
                self.actual = sqlite3.connect(*args, **kwargs)

            def __getattr__(self, name):
                return getattr(self.actual, name)

            def backup(self, destination, **kwargs):
                return self.actual.backup(destination.actual, **kwargs)

            def serialize(self):
                data = self.actual.serialize()
                observed["backup_bytes"] += len(data)
                return data

        def common(path):
            data = original_common(path)
            observed["common_bytes"] += len(data)
            return data

        def collect(label, repeats=1):
            before = dict(observed)
            started, cpu = time.perf_counter(), time.process_time()
            for _ in range(repeats):
                result = history.synchronize(
                    store, readers, {}, history.SyncRequest(60), _poll=True
                )
            reports.append(
                {
                    "stage": label,
                    "repetitions": repeats,
                    "elapsed_s": round(time.perf_counter() - started, 4),
                    "cpu_s": round(time.process_time() - cpu, 4),
                    "added": result.added_count,
                    **{key: value - before[key] for key, value in observed.items()},
                }
            )

        with closing(sqlite3.connect(path)) as writer:
            assert writer.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
            writer.execute("PRAGMA wal_autocheckpoint=0")
            writer.execute("SELECT count(*) FROM steps").fetchone()
            storage.sqlite3 = SimpleNamespace(connect=Connection, Error=sqlite3.Error)
            history._read_regular = common
            try:
                collect("startup")
                collect("unchanged", 5)
                assert reports[-1]["backup_bytes"] == reports[-1]["common_bytes"] == 0, reports
                for label, new_count in (
                    ("small WAL append", count + 2),
                    ("large WAL catch-up", count + 1002),
                ):
                    before_stat = path.stat()
                    with closing(sqlite3.connect(":memory:")) as generated:
                        data, _ = codec.serialize_candidate(
                            tuple(events(new_count)),
                            SID,
                            TRAJECTORY,
                            root,
                            TIME,
                        )
                        generated.deserialize(data)
                        existing = writer.execute("SELECT * FROM steps ORDER BY rowid").fetchall()
                        rows = generated.execute("SELECT * FROM steps ORDER BY rowid").fetchall()
                        assert rows[: len(existing)] == existing
                        writer.executemany(
                            "INSERT INTO steps VALUES(?,?,?,?,?,?,?,?,?,?,?)", rows[len(existing) :]
                        )
                        writer.commit()
                    assert path.stat().st_mtime_ns == before_stat.st_mtime_ns
                    assert Path(str(path) + "-wal").stat().st_size > 0
                    collect(label)
                    assert len(store.snapshot().events) == new_count
                collect("unchanged after catch-up", 3)
                assert reports[-1]["backup_bytes"] == reports[-1]["common_bytes"] == 0, reports
            finally:
                storage.sqlite3, history._read_regular = original_sqlite, original_common
        snapshot = store.snapshot()
        assert len(snapshot.events) == count + 1002
        assert not store.runtime.exists() and not target.runtime_directory.exists()
        return {
            "initial_events": count,
            "events": len(snapshot.events),
            "database_bytes": path.stat().st_size,
            "stages": reports,
            "runtime_families_absent": True,
        }


if __name__ == "__main__":
    print(json.dumps([measure(100), measure(10000)], indent=2))
