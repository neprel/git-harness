"""Read-only native synthetic-history metadata; no profiles/private content export.

Wire subset adapted from xhluca/session-migrate formats/antigravity.py,
fefb719088dc0157b16f071065daa30434a0b980, copyright(c)2026 xhluca, MIT;
see upstream/LICENSE. This probe does not claim1.5 schema compatibility.
"""

import hashlib
import sqlite3

from send_fixture import REPLY, SECOND, SECOND_REPLY, SEED


def fields(data):
    if len(data) > 2 * 1024 * 1024:
        raise ValueError("wire bound")
    offset, result = 0, []

    def varint():
        nonlocal offset
        value = 0
        for shift in range(0, 70, 7):
            if offset >= len(data):
                raise ValueError("short varint")
            byte = data[offset]
            offset += 1
            value |= (byte & 127) << shift
            if not byte & 128:
                return value
        raise ValueError("long varint")

    while offset < len(data):
        if len(result) >= 1024:
            raise ValueError("field bound")
        tag = varint()
        number, wire = tag >> 3, tag & 7
        if not number:
            raise ValueError("zero field")
        if wire == 0:
            value = varint()
        elif wire in (1, 2, 5):
            size = varint() if wire == 2 else (8 if wire == 1 else 4)
            if offset + size > len(data):
                raise ValueError("short field")
            value = data[offset : offset + size]
            offset += size
        else:
            raise ValueError("unknown wire")
        result.append((number, wire, value))
    return result


def payload_metadata(raw):
    rows, synthetic = [], []
    for number, wire, value in fields(raw):
        row = {"number": number, "wire": wire}
        if isinstance(value, bytes):
            row.update(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())
            # Only known visible text fields and exact controlled strings.
            if wire == 2 and number in (19, 20):
                for child, kind, text in fields(value):
                    if (
                        kind == 2
                        and child == (2 if number == 19 else 1)
                        and text
                        in (SEED.encode(), REPLY.encode(), SECOND.encode(), SECOND_REPLY.encode())
                    ):
                        synthetic.append(
                            {"role": "user" if number == 19 else "assistant", "text": text.decode()}
                        )
        else:
            row["varint"] = value
        rows.append(row)
    return {"wire_fields": rows, "synthetic": synthetic}


def snapshot(path):
    assert path.is_file() and path.stat().st_size <= 64 * 1024 * 1024
    with (
        sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as source,
        sqlite3.connect(":memory:") as db,
    ):
        source.backup(db)
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        names = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        assert len(names) <= 32
        report = {
            "snapshot_sha256": hashlib.sha256(db.serialize()).hexdigest(),
            "source_file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "tables": {},
        }
        for name in names:
            quoted = '"' + name.replace('"', '""') + '"'
            report["tables"][name] = {
                "columns": db.execute("PRAGMA table_info(" + quoted + ")").fetchall(),
                "count": db.execute("SELECT count(*) FROM " + quoted).fetchone()[0],
            }
        if "steps" not in names:
            return report
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT * FROM steps ORDER BY idx LIMIT 65").fetchall()
        assert len(rows) <= 64
        report["steps"] = []
        for row in rows:
            keys = tuple(row.keys())
            item = {
                key: row[key]
                for key in ("idx", "step_type", "status", "step_format")
                if key in keys
            }
            item["blobs"] = {
                key: {"bytes": len(row[key]), "sha256": hashlib.sha256(row[key]).hexdigest()}
                for key in keys
                if isinstance(row[key], bytes)
            }
            if "step_payload" in keys and isinstance(row["step_payload"], bytes):
                try:
                    item.update(payload_metadata(row["step_payload"]))
                except ValueError:
                    item["payload_unrecognized"] = True
            report["steps"].append(item)
        return report
