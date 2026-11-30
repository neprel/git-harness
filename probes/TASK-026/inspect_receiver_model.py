"""Selected pinned model schema and retained known test configuration; Native0."""

import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from inspect_incoming_schema import PIN, descriptors

from git_harness.harnesses.antigravity.wire import fields, one


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    selected = {}
    wanted = {
        "ExecutorMetadata": {10, 17},
        "CortexStepGeneratorMetadata": {3},
        "CascadeConfig": {1},
        "CascadePlannerConfig": {1, 15, 28},
    }
    for name, numbers in wanted.items():
        matches = list(descriptors(raw, name))
        assert len(matches) == 1
        offset, blob, parsed = matches[0]
        result = []
        for number, kind, value in parsed:
            if (number, kind) != (2, 2):
                continue
            child = fields(value)
            field_number = one(child, 3, 0)
            if field_number not in numbers:
                continue
            result.append(
                {
                    "number": field_number,
                    "name": one(child, 1, 2).decode(),
                    "type": one(child, 5, 0),
                    "type_name": one(child, 6, 2, required=False).decode(),
                }
                if one(child, 6, 2, required=False)
                else {
                    "number": field_number,
                    "name": one(child, 1, 2).decode(),
                    "type": one(child, 5, 0),
                }
            )
        selected[name] = {
            "offset": hex(offset),
            "sha256": hashlib.sha256(blob).hexdigest(),
            "fields": result,
        }
    probe = Path(__file__).parent
    original = (probe / "reference-result/reference-native-snapshot.db").read_bytes()
    copy = bytearray(original)
    copy[18:20] = b"\x01\x01"
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(bytes(copy))
        executor = db.execute("SELECT data FROM executor_metadata WHERE idx=0").fetchone()[0]
        generator = db.execute("SELECT data FROM gen_metadata WHERE idx=0").fetchone()[0]
    config = fields(one(fields(executor), 10, 2))
    planner = fields(one(config, 1, 2))
    generated = fields(one(fields(generator), 3, 2))
    actual = {
        "plan_model": one(planner, 1, 0),
        "model_name": one(planner, 28, 2).decode(),
    }
    assert actual == {
        "plan_model": one(generated, 1, 0),
        "model_name": one(generated, 28, 2).decode(),
    }
    names = []
    for _, _, parsed in descriptors(raw, "Model"):
        for number, kind, value in parsed:
            if (number, kind) == (2, 2):
                child = fields(value)
                if one(child, 2, 0, required=False) == actual["plan_model"]:
                    names.append(one(child, 1, 2).decode())
    assert names == ["MODEL_PLACEHOLDER_M320"]
    return {
        "artifact_sha256": PIN,
        "native_executions": 0,
        "descriptors": selected,
        "known_reference": {
            "database_sha256": hashlib.sha256(original).hexdigest(),
            "executor_metadata_sha256": hashlib.sha256(executor).hexdigest(),
            "generator_metadata_sha256": hashlib.sha256(generator).hexdigest(),
            "matching_executor_generator_model": actual,
            "enum_name": names[0],
        },
        "limits": "known reference only; not a current receiver model or a portable default",
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
