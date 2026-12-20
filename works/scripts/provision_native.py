"""Provision latest native tests in a new private directory, without user tools.

Run from works/: uv run --locked python scripts/provision_native.py --destination
/tmp/NEW_DIRECTORY --client codex. Node bootstraps from a checked official archive;
npm ci verifies a fresh integrity lock for the resolved latest release. No client is executed.
Use --node-only to validate prerequisites on macOS without claiming client support.
"""

import argparse
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.support.provisioning import (  # noqa: E402
    CLIENTS,
    NODE_ARCHIVES,
    NODE_VERSION,
    client_executable,
    download,
    extract_node,
    install_client,
    sha256,
    verify_node,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--client", choices=(*CLIENTS, "all"))
    parser.add_argument("--node-only", action="store_true")
    args = parser.parse_args()
    if Path.cwd() != ROOT:
        parser.error("run product commands from works/")
    if not args.node_only and not args.client:
        parser.error("select --client or --node-only")
    native_platform = (sys.platform, platform.machine())
    if native_platform not in NODE_ARCHIVES:
        parser.error("pinned Node archive is unavailable for this OS/CPU")
    if args.client == "all" and native_platform not in {
        ("linux", "aarch64"),
        ("darwin", "x86_64"),
        ("darwin", "arm64"),
    }:
        parser.error("combined acceptance requires Linux arm64 or macOS")
    if args.client and args.client != "all":
        try:
            client_executable(Path("."), args.client, sys.platform, architecture=platform.machine())
        except ValueError as error:
            parser.error(str(error))
    destination = args.destination.resolve()
    destination.mkdir(mode=0o700)  # Refuse existing directories; preserve configuration.
    suffix, digest = NODE_ARCHIVES[native_platform]
    archive = destination / ("node-" + suffix)
    print("native provision: client=node phase=download", file=sys.stderr, flush=True)
    download(
        f"https://nodejs.org/dist/v{NODE_VERSION}/node-v{NODE_VERSION}-{suffix}", archive, digest
    )
    print("native provision: client=node phase=extract", file=sys.stderr, flush=True)
    node = extract_node(archive, destination)
    manifest = {
        "schema_version": 1,
        "platform": sys.platform,
        "architecture": platform.machine(),
        "node": {
            "version": NODE_VERSION,
            "directory": str(node),
            "sha256": sha256(node / "bin/node"),
            "archive_sha256": digest,
        },
        "clients": {},
    }
    verify_node(manifest["node"], *native_platform)
    print("native provision: client=node phase=complete", file=sys.stderr, flush=True)
    selected = tuple(CLIENTS) if args.client == "all" else ((args.client,) if args.client else ())
    for client in selected:
        record = install_client(
            node,
            destination / client,
            client,
            architecture=platform.machine(),
            platform=sys.platform,
        )
        manifest["clients"][client] = record
        print(f"native provision: client={client} phase=platform", file=sys.stderr, flush=True)
        if sys.platform == "darwin" and (args.client == "all" or client == "pi"):
            record["architecture"] = platform.machine()
            mac_cpu = {"arm64": 0x0100000C, "x86_64": 0x01000007}[platform.machine()]
            if client != "pi":
                with Path(record["executable"]).open("rb") as stream:
                    header = stream.read(16)
                assert header[:4] == b"\xcf\xfa\xed\xfe"
                assert int.from_bytes(header[4:8], "little") == mac_cpu
                record["mach_o_cpu"] = mac_cpu
            else:
                entry = Path(record["executable"])
                label = "arm64" if platform.machine() == "arm64" else "x64"
                addon = entry.parents[1] / (
                    f"node_modules/@mariozechner/clipboard-darwin-{label}/"
                    f"clipboard.darwin-{label}.node"
                )
                if addon.exists():
                    digest = sha256(addon)
                    with addon.open("rb") as stream:
                        header = stream.read(16)
                    assert header[:4] == b"\xcf\xfa\xed\xfe"
                    assert int.from_bytes(header[4:8], "little") == mac_cpu
                    record["optional_darwin_addon"] = {
                        "path": str(addon),
                        "sha256": digest,
                        "mach_o_cpu": mac_cpu,
                    }
        elif args.client == "all" or (
            native_platform == ("linux", "aarch64") and client == "claude"
        ):
            record["architecture"] = "aarch64"
            if client == "claude":
                with Path(record["executable"]).open("rb") as stream:
                    header = stream.read(64)
                assert header[:6] == b"\x7fELF\x02\x01"
                assert int.from_bytes(header[18:20], "little") == 183
                record["elf_machine"] = 183
            elif client == "pi":
                entry = Path(record["executable"])
                addon = entry.parents[1] / (
                    "node_modules/@mariozechner/clipboard-linux-arm64-gnu/"
                    "clipboard.linux-arm64-gnu.node"
                )
                if addon.exists():
                    digest = sha256(addon)
                    with addon.open("rb") as stream:
                        header = stream.read(64)
                    assert header[:6] == b"\x7fELF\x02\x01"
                    assert int.from_bytes(header[18:20], "little") == 183
                    record["optional_arm_addon"] = {
                        "path": str(addon),
                        "sha256": digest,
                        "elf_machine": 183,
                    }
        print(f"native provision: client={client} phase=complete", file=sys.stderr, flush=True)
    if args.client == "all":
        from tests.native.antigravity.provision import provision

        manifest["clients"]["antigravity"] = provision(
            destination / "antigravity", platform=sys.platform, architecture=platform.machine()
        )
        print("native provision: client=antigravity phase=complete", file=sys.stderr, flush=True)
    path = destination / "manifest.json"
    print(
        f"native provision: client={args.client or 'node'} phase=manifest",
        file=sys.stderr,
        flush=True,
    )
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"manifest": str(path), "clients": list(manifest["clients"])}))


if __name__ == "__main__":
    main()
