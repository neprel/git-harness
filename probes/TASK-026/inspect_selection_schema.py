"""Selected1.5.20 summary/map/root/enum facts, pinned ELF as data only."""

import hashlib
import json
import sys
from pathlib import Path

from inspect_incoming_schema import PIN, descriptors

from git_harness.harnesses.antigravity.wire import fields, one


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    wanted = {
        "CascadeTrajectorySummary": {1, 2, 3, 4, 5, 7, 9, 10, 15, 16, 17, 20, 22},
        "CortexTrajectoryMetadata": {1, 2, 6, 7, 18},
        "GetAllCascadeTrajectoriesResponse": {1},
    }
    result = []
    for name, numbers in wanted.items():
        matches = list(descriptors(raw, name))
        assert len(matches) == 1
        offset, blob, parsed = matches[0]
        selected = []
        nested = []
        for number, kind, value in parsed:
            if (number, kind) == (3, 2):
                message = fields(value)
                if one(message, 1, 2) == b"TrajectorySummariesEntry":
                    nested = [fields(v) for n, k, v in message if (n, k) == (2, 2)]
            if (number, kind) != (2, 2):
                continue
            child = fields(value)
            field = one(child, 3, 0)
            if field not in numbers:
                continue
            item = {"name": one(child, 1, 2).decode(), "number": field, "type": one(child, 5, 0)}
            type_name = one(child, 6, 2, required=False)
            if type_name:
                item["type_name"] = type_name.decode()
            selected.append(item)
        entry = {
            "name": name,
            "offset": hex(offset),
            "bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
            "fields": selected,
        }
        if nested:
            entry["map_entry"] = [
                {
                    "name": one(item, 1, 2).decode(),
                    "number": one(item, 3, 0),
                    "type": one(item, 5, 0),
                }
                for item in nested
            ]
        result.append(entry)
    for name, value in [
        ("CascadeRunStatus", 1),
        ("CortexTrajectorySource", 17),
        ("CortexTrajectoryType", 4),
    ]:
        offset, blob, parsed = next(descriptors(raw, name))
        values = [fields(v) for n, k, v in parsed if (n, k) == (2, 2)]
        matched = [item for item in values if one(item, 2, 0) == value]
        assert len(matched) == 1
        result.append(
            {
                "name": name,
                "offset": hex(offset),
                "bytes": len(blob),
                "sha256": hashlib.sha256(blob).hexdigest(),
                "value": value,
                "value_name": one(matched[0], 1, 2).decode(),
            }
        )
    return {
        "artifact_sha256": PIN,
        "native_executions": 0,
        "descriptors": result,
        "legacy_cache_filename_present": b"jetbox_summaries_proto.pb" in raw,
        "cache_runtime_use_verified": False,
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
