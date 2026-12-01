"""Pinned1.5.20 linked generic-tool descriptor shapes, artifact data only."""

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
        "Step": {5, 14, 20, 28, 47, 127, 140},
        "CortexStepMetadata": {4},
        "CortexStepPlannerResponse": {1, 6, 7},
        "ChatToolCall": {1, 2, 3, 4, 5, 6, 7},
        "CortexStepGeneric": {1, 2},
        "GenericStepResult": {1, 2, 4, 10, 11},
        "CortexStepRunCommand": {4, 5, 21, 26},
        "RunCommandOutput": {1, 2, 3},
        "CortexStepViewFile": {4, 9},
        "CortexStepShellExec": {3, 4},
        "CortexStepMcpTool": {2, 3, 8},
    }
    result = []
    for name, numbers in wanted.items():
        matches = list(descriptors(raw, name))
        if name == "Step":
            matches = [m for m in matches if b"CortexStepGeneric" in m[1]]
        assert len(matches) == 1
        offset, blob, parsed = matches[0]
        selected = []
        for number, kind, value in parsed:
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
        result.append(entry)
    for name, value in [
        ("CortexStepType", 15),
        ("CortexStepType", 132),
        ("CortexStepType", 8),
        ("CortexStepType", 21),
        ("CortexStepType", 38),
        ("CortexStepType", 112),
        ("CortexStepStatus", 3),
        ("CortexStepStatus", 7),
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
        "tool_shapes_only": True,
        "native_import_runtime_verified": False,
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
