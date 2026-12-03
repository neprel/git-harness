"""Pinned data-only menu source and ordinary output-only renderer counter."""

import hashlib
import json
import mmap
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.native.claude.channel_controller import Renderer
from tests.native.claude.controller import managed_mcp_selection
from tests.native.claude.failure_projection import _MCP_HEADER, _MCP_OPTIONS

path = Path(Path("/tmp/task028-static-macos-pins-location").read_text().strip()) / "claude.data"
with path.open("rb") as stream:
    binary = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
    digest = hashlib.sha256(binary).hexdigest()
    assert digest == "a6066492288585a1ef5e482cb28ad22714ab12cd48e367c0cee988b00cff724c"
    labels = [{"label": label, "offset": binary.find(label.encode(), 218030297, 218035000)} for label in _MCP_OPTIONS]
    assert [item["offset"] for item in labels] == [218033521, 218033563, 218033641]
    ranges = [(218033371, 218033826), (217939531, 217942600), (217901755, 217905700), (201440680, 201440850), (217907823, 217913800)]
    hashes = [{"start": start, "end": end, "sha256": hashlib.sha256(binary[start:end]).hexdigest()} for start, end in ranges]
    assert b'defaultFocusValue:"no",selectedValue:Hi' in binary[218033371:218033826]
    assert b'pointer:"\\u276F"' in binary[201440680:201440850]
    assert b'gap:1,children:[Te,ne,k]' in binary[217901755:217905700]

with tempfile.TemporaryDirectory(prefix="gh-claude-menu-", dir="/tmp") as temporary:
    renderer = Renderer({"HOME": temporary, "PATH": os.environ["PATH"], "TERM": "xterm-256color", "LANG": "C.UTF-8"})
    try:
        frame = _MCP_HEADER + "\r\n  " + _MCP_OPTIONS[0] + "\r\n  " + _MCP_OPTIONS[1]
        frame += "\r\n❯ " + _MCP_OPTIONS[2] + "\r\nEnter to confirm · Esc to cancel"
        raw = ("\x1b[2J\x1b[H" + frame).encode()
        split = raw.index("❯".encode()) + 2
        renderer.feed(raw[:split])
        renderer.feed(raw[split:])
        end = time.monotonic() + 2
        while True:
            captured = renderer.capture()
            try:
                selection = managed_mcp_selection(captured)
                break
            except RuntimeError:
                assert time.monotonic() < end
                time.sleep(0.02)
        assert selection == 2
    finally:
        renderer.close()

print(json.dumps({"pinned_sha256": digest, "labels": labels, "bounded_source_ranges": hashes,
                  "default_focus_no": True, "classic_pointer_U276F": True, "classic_focus_gap_columns": 1,
                  "alternate_GY_branch_uses_number_selection": True, "active_hosted_branch_proven": False,
                  "ordinary_actual_Renderer_split_UTF8_selected_index": selection,
                  "original_exact_parser_unchanged": True, "input_calls": 0, "native_invocations": 0,
                  "qualification": "pinned source and ordinary tmux renderer counter preserve all labels; actual missing selected label remains unexplained"}, indent=2))
