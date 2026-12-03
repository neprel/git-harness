"""Pinned paste condition, retained composer observations, partial-menu counter."""

import hashlib
import json
import mmap
import os
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
from git_harness.harnesses.claude.composer import match_visible
from tests.native.claude.channel_controller import Renderer
from tests.native.claude import controller
from tests.native.claude.controller import PAYLOAD, decline_managed_mcp, managed_mcp_selection
from tests.native.claude.failure_projection import _MCP_HEADER, _MCP_OPTIONS, _consent_region

path = Path(Path("/tmp/task028-static-macos-pins-location").read_text().strip()) / "claude.data"
with path.open("rb") as stream:
    binary = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
    digest = hashlib.sha256(binary).hexdigest()
    assert digest == "a6066492288585a1ef5e482cb28ad22714ab12cd48e367c0cee988b00cff724c"
    assert b"var TK=800" in binary[207744030:207744070]
    assert b"rows:Kr}=Ae()" in binary[223800680:223800760]
    assert b"Math.max(0,Math.min(Kr-10,2))" in binary[223820700:223820950]
    assert b"Ym.length>TK||aq>AN||sq" in binary[223820700:223820950]
    assert b"function h9r(e){return null?.isSetupGuideLink(e)??!1}" in binary[201868300:201868400]
    ranges = [(207744030,207744070), (223800680,223800760), (223820430,223821300),
              (201868300,201868400), (200472730,200472950)]
    hashes = [{"start": a, "end": b, "sha256": hashlib.sha256(binary[a:b]).hexdigest()} for a,b in ranges]

fixture = Path("tests/fixtures/claude/composer/observations.json")
records = json.loads(fixture.read_text())["records"]
multiline = []
for record in records:
    keys = ("text", "width", "height", "cursor_x", "cursor_y")
    result = match_visible(**{key: record[key] for key in keys}, expected_input=record["expected"])
    assert (result is not None) == record["visible"]
    if record["visible"] and record["expected"] and "\n" in record["expected"]:
        multiline.append({"source":record["source"], "source_sha256":record["source_sha256"],
                          "selector":record["selector"], "exact_match":True})
assert len(PAYLOAD) == 33 and PAYLOAD.count("\n") == 1
assert not (len(PAYLOAD) > 800 or PAYLOAD.count("\n") > max(0, min(40-10,2)))

with tempfile.TemporaryDirectory(prefix="gh-claude-partial-", dir="/tmp") as temporary:
    renderer = Renderer({"HOME":temporary, "PATH":os.environ["PATH"], "TERM":"xterm-256color", "LANG":"C.UTF-8"})
    def captured(predicate):
        end = time.monotonic() + 2
        while True:
            frame = renderer.capture()
            if predicate(frame):
                return frame
            assert time.monotonic() < end
            time.sleep(0.02)
    try:
        text = _MCP_HEADER + "\r\n  " + _MCP_OPTIONS[0] + "\r\n  " + _MCP_OPTIONS[1]
        text += "\r\n❯ " + _MCP_OPTIONS[2] + "\r\nEnter to confirm · Esc to cancel"
        renderer.feed(("\x1b[2J\x1b[H" + text).encode())
        full = captured(lambda frame: _MCP_OPTIONS[2] in frame)
        assert managed_mcp_selection(full) == 2
        renderer.feed(b"\x1b[4;1H\x1b[2K")
        partial = captured(lambda frame: _MCP_OPTIONS[2] not in frame)
        state, actions = {}, []
        assert decline_managed_mcp(partial, state, lambda *args: actions.append(args)) is False
        assert not actions
        region = _consent_region(partial.splitlines())
        assert len(region) == 4
        renderer.feed(("\x1b[4;1H❯ " + _MCP_OPTIONS[2]).encode())
        restored = captured(lambda frame: _MCP_OPTIONS[2] in frame)
        assert managed_mcp_selection(restored) == 2
        loop_results = []
        for completes in (False, True):
            renderer.feed(("\x1b[2J\x1b[H" + text.replace("❯ " + _MCP_OPTIONS[2], "")).encode())
            captured(lambda frame: _MCP_HEADER in frame and _MCP_OPTIONS[2] not in frame)
            clock, seen, keys = [0], [], []
            case = controller.Scenario.__new__(controller.Scenario)
            case.started, case.launch_started, case.deadline = 0, 0, 1
            case.output, case.phase, case.state = Path(temporary), "ordinary-counter", {}
            native = SimpleNamespace(owner=SimpleNamespace(process=SimpleNamespace(pid=1)), session_id="fixture", launch_directory=None)
            case.view = lambda: (native, SimpleNamespace(available=True, safe_terminal=True))
            case.keys = lambda *args: keys.append(args)
            case.startup_pending = lambda: False
            def screen():
                if completes and len(seen) == 1:
                    assert not keys
                    renderer.feed(("\x1b[4;1H❯ " + _MCP_OPTIONS[2]).encode())
                    frame = captured(lambda value: _MCP_OPTIONS[2] in value)
                elif completes and len(seen) >= 2:
                    renderer.feed(b"\x1b[2J\x1b[H? for shortcuts")
                    frame = captured(lambda value: "? for shortcuts" in value and _MCP_HEADER not in value)
                else:
                    frame = renderer.capture()
                seen.append(frame)
                return {"text":frame,"fields":["1","0","","2","37","120","40","2"]}
            case.screen = screen
            clock_api = SimpleNamespace(monotonic=lambda:clock[0], sleep=lambda amount:clock.__setitem__(0,clock[0]+amount))
            with patch.object(controller, "time", clock_api):
                if completes:
                    assert case.onboard() is native and len(keys) == 1 and keys[0][-1] == "Enter"
                else:
                    try: case.onboard()
                    except TimeoutError: pass
                    else: raise AssertionError("permanent missing option became success")
                    assert not keys and not case.state.get("mcp_declined",False) and clock[0] >= 1
            assert case.deadline == 1 and len(seen) > 1
            loop_results.append({"completes":completes,"same_deadline":case.deadline,"frames":len(seen),"synthetic_Enter_callbacks":len(keys),"result":"verified-fixture-ready" if completes else "TimeoutError"})
        invalid_results = []
        for name, invalid in (("foreign",text.replace("git-harness","foreign")), ("duplicate",text+"\r\n"+_MCP_HEADER), ("malformed",text.replace(_MCP_OPTIONS[2],"changed unknown option"))):
            renderer.feed(("\x1b[2J\x1b[H"+invalid).encode())
            frame = captured(lambda value: ("foreign" in value if name=="foreign" else value.count(_MCP_HEADER)==2 if name=="duplicate" else "changed unknown option" in value))
            keys = []
            try: decline_managed_mcp(frame, {}, lambda *args:keys.append(args))
            except RuntimeError: pass
            else: raise AssertionError("invalid menu accepted")
            assert not keys
            invalid_results.append({"case":name,"refused":True,"input_callbacks":0})
    finally:
        renderer.close()

print(json.dumps({"pinned_sha256":digest,"bounded_source_ranges":hashes,
                  "fixed_payload_characters":len(PAYLOAD),"fixed_payload_newlines":1,
                  "source_collapse_character_threshold":800,"source_newline_threshold_at40rows":2,
                  "source_setup_guide_link_condition_false":True,
                  "fixed_payload_large_paste_condition_at40rows":False,
                  "retained_composer_records_checked":len(records),"retained_exact_multiline":multiline,
                  "fixture_sha256":hashlib.sha256(fixture.read_bytes()).hexdigest(),
                  "ordinary_partial_menu_region":region,
                  "partial_menu_wait_without_input":True,"actual_startup_real_Renderer":loop_results,"invalid_real_Renderer":invalid_results,"completed_menu_original_selected_index":2,
                  "input_calls":0,"native_invocations":0,
                  "qualification":"source and existing observations only; ordinary partial repaint reproduces filtered symptom, not hosted cause. Original matcher/menu parser/selection predicates unchanged; bounded caller wait only."},indent=2))
