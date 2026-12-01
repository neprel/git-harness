"""Make a test manifest from an already downloaded official pin; never execute it."""

import argparse
import hashlib
import json
from pathlib import Path


def manifest(binary):
    pin_path = Path(__file__).with_name("pin.json")
    pin = json.loads(pin_path.read_text())
    binary = binary.resolve(strict=True)
    with binary.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == pin["sha256"]
    return {
        "schema_version": 1,
        "clients": {
            "antigravity": {
                **pin,
                "executable": str(binary),
                "pin_sha256": hashlib.sha256(pin_path.read_bytes()).hexdigest(),
            }
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x") as stream:
        json.dump(manifest(args.binary), stream, indent=2)
