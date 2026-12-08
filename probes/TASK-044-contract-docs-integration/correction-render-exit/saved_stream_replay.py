"""One ordinary-data replay of captured prefixes through the existing renderer."""

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.native.antigravity.protocol import TIMER_REPLY, WATCH_REPLY
from tests.native.claude.channel_controller import Renderer

root = Path(sys.argv[1])
index = json.loads((root / "index.json").read_text())
results = []
for item in index:
    stem = item["stem"]
    raw = (root / (stem + ".bin")).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == item["sha256"]
    events = json.loads((root / (stem + "-events.json")).read_text())
    frames = json.loads((root / (stem + "-frames.json")).read_text())
    for name, observed in frames.items():
        limit = observed["stream_offset"]
        assert 0 <= limit <= len(raw)
        marker = WATCH_REPLY if name == "watch" else TIMER_REPLY
        temporary = tempfile.TemporaryDirectory(prefix="task044-fixed-replay-")
        renderer = Renderer({"HOME": temporary.name, "PATH": os.environ["PATH"], "TERM": "xterm-256color", "LANG": "en_US.UTF-8"})
        cursors = []
        try:
            for event in events:
                if event["offset"] > limit:
                    break
                if event["kind"] == "chunk":
                    start, length = event["start"], event["length"]
                    assert 0 <= start <= start + length <= limit
                    renderer.feed(raw[start : start + length])
                elif event["kind"] == "cursor_return":
                    actual = list(renderer.cursor())
                    cursors.append({"offset": event["offset"], "original": event["cursor"], "replay": actual, "same": actual == event["cursor"]})
            current = renderer.capture()
            results.append({
                "view": stem, "marker": name, "offset": limit,
                "complete_stream": item["stream_complete"],
                "diagnostic_overflow": item["diagnostic_record_overflow"],
                "raw_contiguous_marker": marker.encode() in raw[:limit],
                "original_exact_current_row": observed["rendered"],
                "replay_exact_current_row": sum(line.strip() == marker for line in current.splitlines()) == 1,
                "original_frame_sha256": hashlib.sha256(observed["frame"].encode()).hexdigest(),
                "replay_frame_sha256": hashlib.sha256(current.encode()).hexdigest(),
                "cursor_observations": cursors,
                "current_controlled_rows": [line for line in current.splitlines() if marker in line],
            })
        finally:
            renderer.close()
            temporary.cleanup()
Path(__file__).with_name("saved-stream-replay.json").write_text(json.dumps({
    "native_client_invocations": 0, "data_replay_only": True,
    "completion_authority": False, "results": results,
}, indent=2) + "\n")
