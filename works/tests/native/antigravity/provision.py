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
MAC_ARCHIVE_URL = (
    "https://github.com/google-antigravity/antigravity-cli/releases/download/"
    "1.5.20/agy_cli_mac_x64.tar.gz"
)
MAC_ARCHIVE_SHA256 = "57f24d7068cf49f023759a3f930cd9aabc40e973b754d300d2a7191bbec1e13a"
MAC_BINARY_SIZE = 239817072


def pin_path(platform="linux", architecture="aarch64"):
    if (platform, architecture) == ("linux", "aarch64"):
        return Path(__file__).with_name("pin.json")
    if (platform, architecture) == ("darwin", "x86_64"):
        return Path(__file__).with_name("pin-macos-x64.json")
    raise ValueError("Antigravity pinned OS/CPU is unavailable")


def provision(destination, *, platform="linux", architecture="aarch64"):
    """Reuse the verified official OS archive; extract data without an installer."""
    from tests.support.provisioning import download

    pin_path(platform, architecture)
    mac = platform == "darwin"
    url = MAC_ARCHIVE_URL if mac else ARCHIVE_URL
    digest = MAC_ARCHIVE_SHA256 if mac else ARCHIVE_SHA256
    size = MAC_BINARY_SIZE if mac else BINARY_SIZE
    destination.mkdir(mode=0o700)
    archive = destination / ("cli_mac_x64.tar.gz" if mac else "cli_linux_arm64.tar.gz")
    download(url, archive, digest)
    binary = destination / "antigravity"
    with tarfile.open(archive) as source:
        members = source.getmembers()
        if (
            len(members) != 1
            or members[0].name != "antigravity"
            or not members[0].isfile()
            or members[0].size != size
        ):
            raise ValueError("Antigravity archive differs from the verified artifact")
        with source.extractfile(members[0]) as data, binary.open("xb") as output:
            shutil.copyfileobj(data, output)
    verified = (
        manifest(binary, platform=platform, architecture=architecture) if mac else manifest(binary)
    )
    record = verified["clients"]["antigravity"]
    binary.chmod(0o700)
    return record


def manifest(binary, *, platform="linux", architecture="aarch64"):
    path = pin_path(platform, architecture)
    pin = json.loads(path.read_text())
    binary = binary.resolve(strict=True)
    with binary.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == pin["sha256"]
    return {
        "schema_version": 1,
        "clients": {
            "antigravity": {
                **pin,
                "executable": str(binary),
                "pin_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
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
