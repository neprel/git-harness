"""Current pinned embedded-image schema facts only; no Native execution or URI access."""

import hashlib
import json
import sys
from pathlib import Path

from inspect_incoming_schema import PIN, descriptors

from git_harness.harnesses.antigravity.wire import fields, one


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    selected = []
    for name, wanted in (
        ("CortexStepUserInput", {5, 9}),
        ("CortexStepPlannerResponse", {20}),
        ("GenericStepResult", {4}),
        ("CortexStepMcpTool", {5, 6}),
        ("ImageData", {1, 2, 3, 4}),
        ("Media", {1, 2, 3, 5}),
    ):
        matches = list(descriptors(raw, name))
        if name == "Media":
            matches = [
                m
                for m in matches
                if b"inline_data" in m[1] and b".exa.codeium_common_pb.Blobref" in m[1]
            ]
        assert len(matches) == 1
        offset, blob, parsed = matches[0]
        facts = []
        for n, k, value in parsed:
            if (n, k) != (2, 2):
                continue
            item = fields(value)
            number = one(item, 3, 0)
            if number not in wanted:
                continue
            fact = {
                "name": one(item, 1, 2).decode(),
                "number": number,
                "type": one(item, 5, 0),
                "label": one(item, 4, 0),
            }
            type_name = one(item, 6, 2, required=False)
            if type_name is not None:
                fact["type_name"] = type_name.decode()
            group = one(item, 9, 0, required=False)
            if group is not None:
                fact["oneof_index"] = group
            facts.append(fact)
        selected.append(
            {
                "name": name,
                "offset": hex(offset),
                "bytes": len(blob),
                "sha256": hashlib.sha256(blob).hexdigest(),
                "fields": facts,
            }
        )
    return {
        "artifact_sha256": PIN,
        "native_executions": 0,
        "image_runtime_verified": False,
        "descriptors": selected,
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
