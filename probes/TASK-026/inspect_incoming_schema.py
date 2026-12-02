"""Read bounded protobuf descriptor facts from the pinned ELF, without execution.

Run from works/: uv run --locked python ../probes/TASK-026/inspect_incoming_schema.py ELF
Only selected names/numbers/types and descriptor digests are emitted.
"""

import hashlib
import json
import sys
from pathlib import Path

from git_harness.harnesses.antigravity.wire import fields, one, varint
from git_harness.history import HistoryConflict

PIN = "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64"


def descriptors(raw, name):
    needle = b"\x0a" + varint(len(name)) + name.encode()
    offset = 0
    while (offset := raw.find(needle, offset)) >= 0:
        for back in range(2, 7):
            start = offset - back
            if raw[start] not in (0x22, 0x2A):
                continue
            length = raw[start + 1 : offset]
            size = sum((byte & 127) << (7 * i) for i, byte in enumerate(length))
            if not 0 < size <= 65536 or varint(size) != length:
                continue
            blob = raw[offset : offset + size]
            try:
                parsed = fields(blob)
                if one(parsed, 1, 2) == name.encode():
                    yield offset, blob, parsed
            except HistoryConflict:
                continue
        offset += len(needle)


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN, "unreviewed artifact"
    result = []
    for name in ("Step", "CortexStepType", "CortexStepSystemMessage", "AgentMessage"):
        for offset, blob, parsed in descriptors(raw, name):
            selected = []
            for number, kind, value in parsed:
                if (number, kind) != (2, 2):
                    continue
                child = fields(value)
                if name == "CortexStepType":
                    if one(child, 2, 0) == 101:
                        selected.append({"name": one(child, 1, 2).decode(), "number": 101})
                else:
                    field_number = one(child, 3, 0)
                    if name == "Step" and field_number != 114:
                        continue
                    item = {
                        "name": one(child, 1, 2).decode(),
                        "number": field_number,
                        "type": one(child, 5, 0),
                    }
                    type_name = one(child, 6, 2, required=False)
                    if type_name is not None:
                        item["type_name"] = type_name.decode()
                    oneof = one(child, 9, 0, required=False)
                    if oneof is not None:
                        item["oneof_index"] = oneof
                    selected.append(item)
            if selected:
                result.append(
                    {
                        "name": name,
                        "offset": hex(offset),
                        "size": len(blob),
                        "sha256": hashlib.sha256(blob).hexdigest(),
                        "fields": selected,
                    }
                )
    assert len(result) == 4 and all(item["fields"] for item in result), result
    return {"artifact_sha256": PIN, "native_executions": 0, "descriptors": result}


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
