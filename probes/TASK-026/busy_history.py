"""Current product codec witness; export only exact known controlled text.

The raw source/backup remains private inside the disposable capsule. Generic
row/blob facts use the existing collector, not a new whole database export.
"""

import hashlib
import sqlite3
from contextlib import closing
from dataclasses import asdict

from busy_fixture import REPLY, SECOND, SECOND_REPLY, SEED
from send_history import snapshot as row_snapshot

from git_harness.harnesses.antigravity.history import decode
from git_harness.history import NativeCursor


def snapshot(path, prefix=None):
    report = row_snapshot(path)
    with (
        closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source,
        closing(sqlite3.connect(":memory:")) as backup,
    ):
        source.backup(backup)
        raw = backup.serialize()
    current = decode(raw, path.stem)
    if prefix is not None:
        decode(raw, path.stem, NativeCursor(**prefix))
    allowed = {SEED, REPLY, SECOND, SECOND_REPLY}
    events = []
    for event in current.events:
        assert event.content.text in allowed, "unexpected native text; no export"
        events.append({"role": event.role.value, "text": event.content.text})
    report["codec"] = {
        "events": events,
        "record_count": current.cursor.record_count,
        "prefix_sha256": current.cursor.prefix_sha256,
        "format": current.cursor.format_version,
        "cursor": asdict(current.cursor),
        "provided_prefix_verified": prefix is not None,
        "backup_sha256": hashlib.sha256(raw).hexdigest(),
        "losses": [{"reason": loss.reason, "count": loss.count} for loss in current.losses],
    }
    return report
