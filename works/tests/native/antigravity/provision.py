"""Resolve the official latest release and extract one verified executable as data."""

import argparse
import json
import os
import re
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

LATEST_URL = "https://api.github.com/repos/google-antigravity/antigravity-cli/releases/latest"
RELEASES_URL = "https://github.com/google-antigravity/antigravity-cli/releases/download/"


def latest_asset(platform, architecture):
    name = {
        ("linux", "aarch64"): "agy_cli_linux_arm64.tar.gz",
        ("darwin", "x86_64"): "agy_cli_mac_x64.tar.gz",
        ("darwin", "arm64"): "agy_cli_mac_arm64.tar.gz",
    }.get((platform, architecture))
    if name is None:
        raise ValueError("Antigravity platform artifact is unavailable")
    print("native provision: client=antigravity phase=metadata", file=sys.stderr, flush=True)
    headers = {
        "User-Agent": "git-harness-native-tests",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    secret = Path("/run/secrets/github_token")
    if token is None and secret.is_file():
        token = secret.read_text().strip()
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(LATEST_URL, headers=headers)
    with urllib.request.urlopen(request) as response:
        release = json.load(response)
    if (
        not isinstance(release.get("tag_name"), str)
        or not release["tag_name"]
        or release.get("draft") is not False
        or release.get("prerelease") is not False
    ):
        raise ValueError("official latest Antigravity release is unavailable")
    matches = [asset for asset in release["assets"] if asset.get("name") == name]
    if len(matches) != 1:
        raise ValueError("latest Antigravity platform artifact is unavailable")
    asset = matches[0]
    digest, url = asset.get("digest"), asset.get("browser_download_url")
    if (
        not isinstance(digest, str)
        or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None
        or not isinstance(url, str)
        or url != RELEASES_URL + release["tag_name"] + "/" + name
    ):
        raise ValueError("latest Antigravity artifact integrity is unavailable")
    return release["tag_name"], url, digest.removeprefix("sha256:")


def provision(destination, *, platform="linux", architecture="aarch64"):
    from tests.support.provisioning import download, sha256

    tag, url, checksum = latest_asset(platform, architecture)
    destination.mkdir(mode=0o700)
    archive = destination / "latest.tar.gz"
    print("native provision: client=antigravity phase=download", file=sys.stderr, flush=True)
    download(url, archive, checksum)
    binary = destination / "antigravity"
    print("native provision: client=antigravity phase=extract", file=sys.stderr, flush=True)
    with tarfile.open(archive) as source:
        members = source.getmembers()
        if (
            len(members) != 1
            or members[0].name != "antigravity"
            or not members[0].isfile()
            or members[0].size <= 0
        ):
            raise ValueError("Antigravity archive must contain one executable regular file")
        with source.extractfile(members[0]) as data, binary.open("xb") as output:
            shutil.copyfileobj(data, output)
        if binary.stat().st_size != members[0].size:
            raise ValueError("Antigravity archive member is incomplete")
    binary.chmod(0o700)
    cpu = None
    if platform == "darwin":
        cpu = {"arm64": 0x0100000C, "x86_64": 0x01000007}[architecture]
        with binary.open("rb") as stream:
            header = stream.read(16)
        if header[:4] != b"\xcf\xfa\xed\xfe" or int.from_bytes(header[4:8], "little") != cpu:
            raise ValueError("Antigravity executable CPU does not match the selected artifact")
    return {
        "version": tag.removeprefix("v"),
        "release_tag": tag,
        "source": url,
        "executable": str(binary.resolve()),
        "sha256": sha256(binary),
        "archive_file": str(archive.resolve()),
        "archive_sha256": checksum,
        "platform": platform,
        "architecture": architecture,
        **({"mach_o_cpu": cpu} if cpu is not None else {}),
    }


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    parser = argparse.ArgumentParser()
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x") as stream:
        json.dump(
            {"schema_version": 1, "clients": {"antigravity": provision(args.destination)}},
            stream,
            indent=2,
        )
