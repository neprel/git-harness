"""Replay retained synthetic terminal OUTPUT only; never starts Native."""

import argparse
import hashlib
import json
import os
import re
import shutil
import termios
import time
from pathlib import Path

from observation_controller import Renderer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--destination", required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--without-echo", action="store_true")
    mode.add_argument("--with-echo", action="store_true")
    parser.add_argument("--recorded-chunks", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).parent
    assert Path(args.destination).name == args.destination
    output = source / args.destination
    output.mkdir()
    home = output / "home"
    home.mkdir()
    tmux = shutil.which("tmux")
    assert tmux, "existing tmux required; do not install automatically"
    environment = {
        "HOME": str(home),
        "PATH": str(Path(tmux).parent) + os.pathsep + os.defpath,
        "TERM": "xterm-256color",
    }
    raw = source.joinpath("observation-native-result-r4/terminal.bin").read_bytes()
    report = {"native_client_invocations": 0, "terminal_sha256": hashlib.sha256(raw).hexdigest()}
    renderer = Renderer(environment)
    try:
        tty = renderer.tmux("display-message", "-p", "-t", "render", "#{pane_tty}").strip()
        descriptor = os.open(tty, os.O_RDWR | os.O_NOCTTY)
        try:
            attributes = termios.tcgetattr(descriptor)
            report["initial_echo"] = bool(attributes[3] & termios.ECHO)
            if args.without_echo:
                attributes[3] &= ~(termios.ECHO | termios.ECHONL)
                termios.tcsetattr(descriptor, termios.TCSANOW, attributes)
            elif args.with_echo:
                attributes[3] |= termios.ECHO
                termios.tcsetattr(descriptor, termios.TCSANOW, attributes)
            report["active_echo"] = bool(termios.tcgetattr(descriptor)[3] & termios.ECHO)
        finally:
            os.close(descriptor)
        if args.recorded_chunks:
            trace = source.joinpath("observation-native-result-r4/observation.trace").read_text()
            pid = re.search(r'(\d+)\s+[\d.]+ execve\("/workspace/works/.venv/bin/python"', trace)[1]
            chunks = re.findall(
                rf"^{pid}\s+([\d.]+)\s+read\(0x4, 0x[0-9a-f]+, 0x10000\) = (0x[0-9a-f]+)",
                trace,
                re.MULTILINE,
            )
            sizes = [int(count, 16) for _, count in chunks]
            assert sum(sizes) == len(raw), "retained read boundaries differ"
            report["recorded_read_sizes"] = sizes
            start, previous = 0, float(chunks[0][0])
            for index, ((stamp, _), size) in enumerate(zip(chunks, sizes, strict=True)):
                time.sleep(min(1, max(0, float(stamp) - previous)))
                renderer.feed(raw[start : start + size])
                time.sleep(0.03)
                output.joinpath(f"chunk-{index}.txt").write_text(renderer.capture())
                start, previous = start + size, float(stamp)
        else:
            start = 0
            # Let device queries settle before replaying subsequent frames.
            for match in re.finditer(rb"\x1b\[(?:>0q|c)", raw):
                renderer.feed(raw[start : match.end()])
                time.sleep(0.1)
                start = match.end()
            renderer.feed(raw[start:])
        time.sleep(0.15)
        frame = renderer.capture()
        output.joinpath("frame.txt").write_text(frame)
        compact = "".join(frame.split())
        report.update(
            api_key_question="DoyouwanttousethisAPIkey?" in compact,
            no_selected="❯No" in compact,
            renderer_reply_visible="tmux" in frame or "^[" in frame,
            frame_sha256=hashlib.sha256(frame.encode()).hexdigest(),
        )
    finally:
        renderer.close()
        report["renderer_removed"] = True
        output.joinpath("report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
