"""Read the retained exact public binary from an UNSTARTED image; never execute it."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

IMAGE = "sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a"
DIGEST = "cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b"
PATTERNS = (
    "notifications/claude/channel",
    "dangerously-load-development-channels",
    "channelsEnabled",
    "CLAUDE_CODE_SESSION_ID",
    "claude/channel",
    "channel_session",
    "2025-11-25",
    "2026-07-28",
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--at", type=int, action="append", default=[])
    parser.add_argument("--needle", action="append", default=[])
    parser.add_argument("--module-of", type=int, action="append", default=[])
    parser.add_argument("--span", type=int, default=1200)
    args = parser.parse_args()
    assert not args.report.exists() and 0 < args.span <= 3000 and len(args.at) <= 6
    report = {"image": IMAGE, "native_invocations": 0, "container_started": False}
    container = None
    try:
        with tempfile.TemporaryDirectory(prefix="task027-static-") as directory:
            root = Path(directory)
            container = subprocess.check_output(
                ["docker", "create", "--network", "none", "--entrypoint", "/bin/true", IMAGE],
                text=True,
                timeout=30,
            ).strip()
            state = json.loads(
                subprocess.check_output(["docker", "inspect", container], timeout=30)
            )[0]
            assert state["State"]["Running"] is False
            subprocess.run(
                [
                    "docker",
                    "cp",
                    container + ":/opt/native/manifest.json",
                    str(root / "manifest.json"),
                ],
                check=True,
                capture_output=True,
                timeout=30,
            )
            pin = json.loads((root / "manifest.json").read_text())["clients"]["claude"]
            assert pin["version"] == "2.1.295" and pin["sha256"] == DIGEST
            subprocess.run(
                ["docker", "cp", container + ":" + pin["executable"], str(root / "binary")],
                check=True,
                capture_output=True,
                timeout=30,
            )
            raw = (root / "binary").read_bytes()
            assert hashlib.sha256(raw).hexdigest() == DIGEST
            report.update(binary_sha256=DIGEST, binary_bytes=len(raw), version=pin["version"])
            matches = {}
            for text in (*PATTERNS, *args.needle):
                positions, start = [], 0
                needle = text.encode()
                while (position := raw.find(needle, start)) >= 0:
                    positions.append(position)
                    start = position + len(needle)
                matches[text] = positions
            report["offsets"] = matches
            for needle in args.needle:
                print("MATCH", needle, matches[needle])
            # Source excerpts are transient inspection output, not copied product
            # or retained proprietary source. Only offsets/hashes are recorded.
            for offset in args.at:
                assert 0 <= offset < len(raw)
                print("OFFSET", offset)
                print(raw[offset : offset + args.span].decode("utf-8", "replace"))
            for offset in args.module_of:
                start = raw.rfind(b"// Version: 2.1.295\n", 0, offset)
                assert start >= 0
                print("MODULE", start)
                print(raw[start : start + args.span].decode("utf-8", "replace"))
            report["result"] = "passed"
    finally:
        if container:
            subprocess.run(["docker", "rm", container], check=True, capture_output=True, timeout=30)
            report["container_removed"] = True
        args.report.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
