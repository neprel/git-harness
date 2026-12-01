"""Current pinned Step.error and model-facing CortexErrorDetails fields; data only."""

import hashlib
import json
import sys
from pathlib import Path

from inspect_incoming_schema import PIN, descriptors

from git_harness.harnesses.antigravity.wire import fields, one


def inspect(path, *, error_numbers=(1, 9)):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    result = []
    for name, numbers in (("Step", {31}), ("CortexErrorDetails", set(error_numbers))):
        matches = list(descriptors(raw, name))
        if name == "Step":
            matches = [m for m in matches if b"CortexStepGeneric" in m[1]]
        assert len(matches) == 1
        offset, blob, parsed = matches[0]
        selected = []
        for n, k, v in parsed:
            if (n, k) != (2, 2):
                continue
            child = fields(v)
            number = one(child, 3, 0)
            if number not in numbers:
                continue
            item = {"name": one(child, 1, 2).decode(), "number": number, "type": one(child, 5, 0)}
            kind = one(child, 6, 2, required=False)
            if kind:
                item["type_name"] = kind.decode()
            selected.append(item)
        result.append(
            {
                "name": name,
                "offset": hex(offset),
                "bytes": len(blob),
                "sha256": hashlib.sha256(blob).hexdigest(),
                "fields": selected,
            }
        )
    return {"artifact_sha256": PIN, "native_executions": 0, "descriptors": result}


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
