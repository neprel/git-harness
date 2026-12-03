"""Ordinary PTY output counter: actual Claude View/message capture, accepted Pi pump."""

import ast
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.native.claude.channel_controller import View
from tests.native.claude.controller import _message_command, _with_pty_pump

ROOT = Path.cwd().parent
tree = ast.parse((ROOT / "works/tests/native/pi/controller.py").read_text())
pump = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "_with_pty_pump")
actor = '''import os,socket,sys
server=socket.socket(socket.AF_UNIX);server.bind(sys.argv[1]);server.listen(1)
from pathlib import Path
Path(sys.argv[1]+".ready").touch()
connection,_=server.accept();assert connection.recv(1)==b'Q'
data=b'x'*262144
while data:data=data[os.write(1,data):]
connection.sendall(b'R');connection.close();server.close();os.unlink(sys.argv[1])
'''
query = '''import socket,sys
s=socket.socket(socket.AF_UNIX);s.settimeout(0.6);s.connect(sys.argv[1]);s.sendall(b'Q')
try:assert s.recv(1)==b'R'
except TimeoutError:raise SystemExit(5)
print('RESPONSE')
'''
rows = []
for pumping in (False, "accepted-Pi", "corrected-Claude"):
    with tempfile.TemporaryDirectory(prefix="gh-claude-pty-", dir="/tmp") as temporary:
        directory = Path(temporary).resolve()
        endpoint = directory / "socket"
        view = View([sys.executable, "-I", "-B", "-c", actor, str(endpoint)],
                    {**os.environ, "TERM": "xterm-256color"}, directory)
        namespace = {"threading": threading, "views": [view]}
        exec(compile(ast.Module(body=[pump], type_ignores=[]), "<accepted-pi-pump>", "exec"), namespace)
        try:
            end = time.monotonic() + 3
            while not Path(str(endpoint)+".ready").exists():
                assert time.monotonic() < end
                view.pump()
            arguments = [sys.executable, "-I", "-B", "-c", query, str(endpoint)]
            result = (namespace["_with_pty_pump"](_message_command, arguments, 2, directory)
                      if pumping == "accepted-Pi" else _with_pty_pump(view, _message_command, arguments, 2, directory)
                      if pumping else _message_command(arguments, 2, directory))
            assert result.returncode == (0 if pumping else 5)
            assert result.stdout == ("RESPONSE\n" if pumping else "")
            end = time.monotonic() + 3
            while view.status is None:
                assert time.monotonic() < end
                view.pump()
            # With no pump, requester timed out while actor was blocked in PTY write.
            assert view.status == (0 if pumping else 1)
            assert len(view.output) >= 262144
            rows.append({"pumping": pumping, "callback_exit": result.returncode,
                         "output_bytes": len(view.output), "actor_exit": view.status,
                         "same_message_callback_bound_seconds": 2,
                         "same_requester_bound_seconds": 0.6,
                         "actual_View": True, "actual_message_capture": True,
                         "accepted_Pi_pump_AST": pumping == "accepted-Pi",
                         "corrected_Claude_pump": pumping == "corrected-Claude", "workers_joined": True})
        finally:
            assert not view.close(), "ordinary actor required forced cleanup"
print(json.dumps({"observations": rows, "native_invocations": 0,
                  "qualification": "ordinary local Python PTY output counter; not hosted Claude causal proof"}, indent=2))
