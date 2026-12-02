"""Docker image preparation only: verified package data, no Native client execution."""

import json
import platform
import sys
from pathlib import Path

assert Path.cwd() == Path("/workspace/works")
assert sys.platform == "linux" and platform.machine() == "aarch64"
sys.path.insert(0, str(Path.cwd()))

from git_harness.harnesses.pi.native import client_files  # noqa: E402
from tests.support.provisioning import (  # noqa: E402
    CLIENTS,
    NODE_ARCHIVES,
    NODE_VERSION,
    download,
    extract_node,
    install_client,
    sha256,
)

destination = Path("/opt/task015/native")
destination.mkdir(mode=0o700)
suffix, archive_sha = NODE_ARCHIVES[(sys.platform, platform.machine())]
archive = destination / ("node-" + suffix)
download(
    f"https://nodejs.org/dist/v{NODE_VERSION}/node-v{NODE_VERSION}-{suffix}", archive, archive_sha
)
node = extract_node(archive, destination)
manifest = {
    "schema_version": 1,
    "platform": "linux",
    "architecture": "aarch64",
    "node": {
        "version": NODE_VERSION,
        "directory": str(node),
        "sha256": sha256(node / "bin/node"),
        "archive_sha256": archive_sha,
    },
    "clients": {},
}
for name in CLIENTS:
    manifest["clients"][name] = install_client(
        node, destination / name, name, Path("tests/native/locks"), architecture="aarch64"
    )
    manifest["clients"][name]["architecture"] = "aarch64"
client_files(node / "bin/node", Path(manifest["clients"]["pi"]["executable"]))
pin_path = Path("tests/native/antigravity/pin.json")
pin = json.loads(pin_path.read_text())
binary = Path("/opt/task015/antigravity")
assert sha256(binary) == pin["sha256"]
manifest["clients"]["antigravity"] = {
    **pin,
    "executable": str(binary),
    "pin_sha256": sha256(pin_path),
}
path = Path("/opt/task015/manifest.json")
path.write_text(json.dumps(manifest, indent=2) + "\n")
print(
    json.dumps(
        {"manifest": str(path), "clients": list(manifest["clients"]), "native_invocations": 0}
    )
)
