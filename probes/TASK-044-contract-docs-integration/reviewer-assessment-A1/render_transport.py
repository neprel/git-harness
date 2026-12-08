"""Data-only existing-renderer transport control; zero native harness calls."""

import hashlib
import json
import os
import tempfile
import termios
import time
from pathlib import Path

from tests.native.claude.channel_controller import Renderer


def main(capture):
    frames = json.loads((capture / "view-0-frames.json").read_text())
    recorded = frames["watch"]
    raw = (capture / "view-0.bin").read_bytes()[: recorded["stream_offset"]]
    results = []
    with tempfile.TemporaryDirectory(prefix="review-output-only-") as directory:
        environment = {
            "PATH": "/opt/homebrew/bin:/usr/bin:/bin",
            "HOME": directory,
            "TERM": "xterm-256color",
            "LANG": "en_US.UTF-8",
        }
        for mode in ["existing", "output_raw"]:
            renderer = Renderer(environment)
            try:
                tty = renderer.tmux("display-message", "-p", "-t", "render", "#{pane_tty}").strip()
                descriptor = os.open(tty, os.O_RDWR | os.O_NOCTTY)
                try:
                    flags = termios.tcgetattr(descriptor)
                    before = {
                        "OPOST": bool(flags[1] & termios.OPOST),
                        "ONLCR": bool(flags[1] & termios.ONLCR),
                    }
                    if mode == "output_raw":
                        flags[1] &= ~termios.OPOST
                        termios.tcsetattr(descriptor, termios.TCSANOW, flags)
                finally:
                    os.close(descriptor)
                renderer.feed(raw)
                time.sleep(0.2)
                frame = renderer.capture()
                results.append(
                    {
                        "mode": mode,
                        "original_output_flags": before,
                        "frame_sha256": hashlib.sha256(frame.encode()).hexdigest(),
                        "matches_original_capture": frame == recorded["frame"],
                        "watch_exact_rows": sum(
                            row.strip() == "TASK026_WATCH_NATIVE_REPLY" for row in frame.splitlines()
                        ),
                        "watch_related_rows": [
                            row for row in frame.splitlines() if "NATIVE_REPLY" in row
                        ],
                    }
                )
            finally:
                renderer.close()
    print(json.dumps({"data_only": True, "native_harness_calls": 0,
                      "raw_prefix_bytes": len(raw), "results": results}, indent=2))


if __name__ == "__main__":
    import sys
    main(Path(sys.argv[1]))
