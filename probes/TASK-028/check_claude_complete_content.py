"""Ordinary Renderer proves formerly dropped menu text and qualified late comparison."""

import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.native.claude.channel_controller import Renderer
from tests.native.claude.controller import PAYLOAD
from tests.native.claude import failure_projection as current

ROOT = Path.cwd().parent
source=subprocess.check_output(["git","show","22889b18:works/tests/native/claude/failure_projection.py"],cwd=ROOT)
names={"_CLI_REASONS","_CLI_STATUSES","_CLI_TRANSPORTS","_CLI_ERROR_CODES","_MCP_HEADER","_MCP_OPTIONS","_CHANNEL_PREFIX","_CHANNEL_SCHEMA","_CHANNEL_WARNINGS"}
helpers={"_channel_tag","_consent_line","_consent_region","closed_text_facts"}
nodes=[node for node in ast.parse(source).body if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in names or isinstance(node,ast.FunctionDef) and node.name in helpers]
assert len(nodes)==13
namespace={"json":json,"re":re}
exec(compile(ast.Module(body=nodes,type_ignores=[]),"<previous-pure-region-filter>","exec"),namespace)
with tempfile.TemporaryDirectory(prefix="gh-complete-content-",dir="/tmp") as temporary:
    renderer=Renderer({"HOME":temporary,"PATH":os.environ["PATH"],"TERM":"xterm-256color","LANG":"C.UTF-8"})
    def capture(predicate):
        end=time.monotonic()+2
        while True:
            text=renderer.capture()
            if predicate(text):return text
            assert time.monotonic()<end
            time.sleep(0.02)
    try:
        generated=[current._MCP_HEADER,"MCP servers may execute code or access system resources.","",current._MCP_OPTIONS[0],current._MCP_OPTIONS[1],"  ◉\u2009Unknown generated option with changed selector","",current._MCP_FOOTER]
        renderer.feed(("\x1b[2J\x1b[HOUTSIDE BEFORE\r\n"+"\r\n".join(generated)+"\r\nOUTSIDE AFTER").encode())
        frame=capture(lambda text:"OUTSIDE AFTER" in text)
        old=namespace["_consent_region"](frame.splitlines())
        complete=current._consent_region(frame.splitlines())
        assert len(old)==4 and len(complete)==8
        assert any("Unknown generated option" in line for line in complete) and not any("Unknown generated option" in line for line in old)
        assert not any("OUTSIDE" in line for line in complete)
        assert current.closed_text_facts({"mcp_consent_region":complete})["mcp_consent_region"]==complete
        lines=[""]*40;parts=PAYLOAD.split("\n")
        lines[0]="OUTSIDE CHAT ABOVE COMPOSER"
        lines[35],lines[38]="─"*120,"─"*120
        lines[36],lines[37]="❯\u00a0"+parts[0],"  "+parts[1]
        lines[39]="  Unknown generated footer"
        renderer.feed(("\x1b[2J\x1b[H"+"\r\n".join(lines)+"\x1b[38;20H").encode())
        text=capture(lambda text:"Unknown generated footer" in text)
        fields=renderer.tmux("display-message","-p","-t","render","#{pane_pid}\t#{pane_dead}\t#{pane_dead_status}\t#{pane_width}\t#{pane_height}\t#{cursor_x}\t#{cursor_y}")
        state={"cli":[{"argv":["message",PAYLOAD],"exit":5}],"cleanup_observation":{"text":{"exit":0,"stdout":text},"fields":{"exit":0,"stdout":fields}}}
        snapshot=current.later_message_snapshot(state)
        assert snapshot["later_than_cli"] and snapshot["payload_rows_match"] and snapshot["cursor_at_payload_end"]
        assert snapshot["footer_known"] is False and snapshot["exact_match"] is False
        assert snapshot["footer"]=="  Unknown generated footer" and "OUTSIDE" not in json.dumps(snapshot)
        assert current.closed_text_facts({"cli_later_snapshot":snapshot})["cli_later_snapshot"]==snapshot
    finally:renderer.close()
print(json.dumps({"baseline":"22889b18","previous_source_sha256":hashlib.sha256(source).hexdigest(),"previous_filtered_region":old,"entire_bounded_generated_region":complete,"late_comparison":snapshot,"source_safe_predicates":["current registration/owner/enrollment verify returns state","available is True","status is IDLE","safe_terminal true","same existing pane/foreground check"],"native_invocations":0,"terminal_input_calls":0,"qualification":"ordinary generated output and synthetic CLI-failure state; later snapshot is neither actual rejection evidence nor input authority"},indent=2))
