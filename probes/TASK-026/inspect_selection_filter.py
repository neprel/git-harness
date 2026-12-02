"""Read-only pinned ELF proof of the existing-database version gate.

From works/: PATH=/opt/homebrew/bin:$PATH uv run --locked python
../probes/TASK-026/inspect_selection_filter.py ELF
No Native execution; emits sparse instructions, names and known fixture facts.
"""

import hashlib
import json
import sqlite3
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64"


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    phoff = struct.unpack_from("<Q", raw, 32)[0]
    phsize, phnum = struct.unpack_from("<HH", raw, 54)
    segments = [struct.unpack_from("<IIQQQQQQ", raw, phoff + i * phsize) for i in range(phnum)]

    def read(address, size):
        for segment in segments:
            if (
                segment[0] == 1
                and segment[3] <= address
                and address + size <= segment[3] + segment[5]
            ):
                start = segment[2] + address - segment[3]
                return raw[start : start + size]
        raise ValueError("unmapped ELF range")

    literals = {
        0x678BB36: b"PRAGMA user_version",
        0x68493CC: b"trajectory db is not initialized",
        0x664F646: b"cache",
        0x6802EBA: b"conversation_metadata.json",
    }
    for address, expected in literals.items():
        assert read(address, len(expected)) == expected
    spans = {
        # .db -> Load, no optional parameters.
        0x9BDC934: "e4031faae5031faae6031faae02341f9e12741f9a2abc397",
        # Load -> openSQLiteStore, optional parameters zero.
        0x8CC7884: "e2031faae3031faae4031faa882a0094",
        # Existing path: create false -> getUserVersion; zero -> error.
        0x8CD2574: "e1c34439c100003779130094a11400b5c01200b4e03740f9e1c34439",
        # Zero version returns error interface from 0xd688930.
        0x8CD27DC: "bb4d02d07bc32491600740a9ff2f00f9",
        # Package init: uninitialized message -> same error interface.
        0x8CC631C: "01dcfef021300f91e2037bb2aeeac4971b4e02d0609b04f9",
        # getUserVersion passes exact 19-byte pragma to GORM Raw.
        0x8CD7390: "a1d5fe9021d82c91620280d2e3031faae4031faae5031faa9a6cfe97",
    }
    for address, expected in spans.items():
        assert read(address, len(bytes.fromhex(expected))).hex() == expected
    source = Path(__file__).with_name("inspect_agentapi.go").read_text()
    start = source.index("for _, pc := range []uint64{")
    end = source.index("} {", start)
    pcs = (0x9BDC860, 0x8CC77D0, 0x8CD22B0, 0x8CD7360, 0x8C72610, 0x7E00DE0)
    source = (
        source[:start]
        + "for _, pc := range []uint64{"
        + ",".join(hex(pc) for pc in pcs)
        + "} {"
        + source[end + 3 :]
    )
    with tempfile.TemporaryDirectory(prefix="task026-selection-filter-") as directory:
        program = Path(directory) / "main.go"
        program.write_text(source)
        result = subprocess.run(
            ["go", "run", str(program), str(path)], capture_output=True, check=True, timeout=30
        )
    targets = json.loads(result.stdout)["call_targets"]
    suffixes = (
        ".loadSummaryFromFile",
        ".Load",
        ".openSQLiteStore",
        ".getUserVersion",
        ".Raw",
        ".NewWithDepth",
    )
    for target, suffix in zip(targets, suffixes, strict=True):
        assert target["function"].endswith(suffix), target
    databases = {}
    for label, relative in {
        "native_reference": "reference-result/reference-native-snapshot.db",
        "candidate_original": "initialized-result/candidate.db",
        "candidate_after_native": "initialized-result/admission-final-native-snapshot.db",
    }.items():
        artifact = Path(__file__).parent / relative
        original = artifact.read_bytes()
        # Normalize only COPY of complete WAL-mode SQLite backup for deserialize.
        copy = bytearray(original)
        copy[18:20] = b"\x01\x01"
        db = sqlite3.connect(":memory:")
        try:
            db.deserialize(bytes(copy))
            version = db.execute("PRAGMA user_version").fetchone()[0]
            assert version == int.from_bytes(original[60:64], "big")
            tables = {}
            for name, sql in db.execute(
                "SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ):
                tables[name] = {
                    "rows": db.execute('SELECT count(*) FROM "' + name + '"').fetchone()[0],
                    "declaration_sha256": hashlib.sha256(sql.encode()).hexdigest(),
                }
            databases[label] = {
                "path": relative,
                "sha256": hashlib.sha256(original).hexdigest(),
                "bytes": len(original),
                "user_version": version,
                "application_id": db.execute("PRAGMA application_id").fetchone()[0],
                "tables": tables,
            }
        finally:
            db.close()
    assert databases["native_reference"]["user_version"] == 1
    assert databases["candidate_original"]["user_version"] == 0
    assert databases["candidate_after_native"]["user_version"] == 0
    return {
        "artifact_sha256": PIN,
        "native_executions": 0,
        "call_targets": targets,
        "literals": {hex(a): value.decode() for a, value in literals.items()},
        "sparse_instructions": {hex(a): value for a, value in spans.items()},
        "databases": databases,
        "finding": "existing .db loading rejects user_version zero before trajectory loading",
        "limits": (
            "static pinned-path evidence plus retained snapshots; "
            "no corrected Native admission or sole-cause claim"
        ),
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
