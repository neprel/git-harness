"""Make a test manifest from an already downloaded official pin; never execute it."""

import argparse
import hashlib
import json
import shutil
import tarfile
from pathlib import Path

ARCHIVE_URL = (
    "https://storage.googleapis.com/antigravity-public/antigravity-cli/"
    "1.5.20-6722198040346624/linux-arm/cli_linux_arm64.tar.gz"
)
ARCHIVE_SHA256 = "561694715657ff8d3e790fd723de0a5e8be624e95f8b839f171cbafdf334ab9b"
BINARY_SIZE = 263738080


def provision(destination):
    """Reuse TASK-026's exact official archive; extract data without an installer."""
    from tests.support.provisioning import download

    destination.mkdir(mode=0o700)
    archive = destination / "cli_linux_arm64.tar.gz"
    download(ARCHIVE_URL, archive, ARCHIVE_SHA256)
    binary = destination / "antigravity"
    with tarfile.open(archive) as source:
        members = source.getmembers()
        if (
            len(members) != 1
            or members[0].name != "antigravity"
            or not members[0].isfile()
            or members[0].size != BINARY_SIZE
        ):
            raise ValueError("Antigravity archive differs from the verified artifact")
        with source.extractfile(members[0]) as data, binary.open("xb") as output:
            shutil.copyfileobj(data, output)
    record = manifest(binary)["clients"]["antigravity"]
    binary.chmod(0o700)
    return record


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
