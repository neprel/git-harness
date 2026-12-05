"""Current cycle close with real ordinary PTYs and the existing display renderer."""

import json
import os
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import psutil

sys.path.insert(0, str(Path.cwd()))
from tests.native import cycle_controller as cycle
from tests.native.antigravity.oracle import MODEL

records = []
with tempfile.TemporaryDirectory(prefix="task016-agy-exit-") as temporary:
    root = Path(temporary).resolve()
    actor = root / "ordinary_actor.py"
    actor.write_text(r"""import os,sys,time,tty
mode=sys.argv[1]
tty.setraw(0)
model=sys.argv[2]
rows=[' '*120 for _ in range(40)]
rows[0]='Gemini API key'
rows[1]=model
rows[36]='─'*120
rows[37]='> '
rows[38]='─'*120
os.write(1,('\x1b[2J\x1b[H'+'\r\n'.join(rows)+'\x1b[38;3H\x1b[?2004h').encode())
raw=b''
while b'/exit' not in raw:
    raw+=os.read(0,1024)
if mode!='missing-echo':
    if mode=='delayed':time.sleep(.15)
    if mode=='chunked':
        os.write(1,b'\x1b[38;1H\x1b[2K> /ex')
        time.sleep(.1)
        os.write(1,b'it')
    else:os.write(1,b'\x1b[38;1H\x1b[2K> /exit')
    if mode=='slash-menu':
        os.write(1,b'\x1b[40;1Henter select / tab complete / esc to cancel\x1b[38;8H')
while b'\r' not in raw:
    raw+=os.read(0,1024)
raise SystemExit(7 if mode=='nonzero' else 0)
""")
    for mode in (
        "normal",
        "delayed",
        "chunked",
        "slash-menu",
        "missing-echo",
        "nonzero",
        "forced-cleanup",
    ):
        environment = dict(os.environ, HOME=str(root), TERM="xterm-256color")
        for key in ("TMUX", "TMUX_PANE"):
            environment.pop(key, None)
        view = cycle.View([sys.executable, "-I", "-B", str(actor), mode, MODEL], environment, root)
        case = cycle.Cycle.__new__(cycle.Cycle)
        case.view = view
        case.report = {}
        case.responses = set()
        case.env = environment
        case.cwd = root
        case.server = SimpleNamespace(rejections=[])
        case.deadline = time.monotonic() + 8
        case.timing = {"close": 35}
        case.remaining = lambda maximum: min(maximum, 1)
        writes = []
        original_write = view.write

        def write(raw, writes=writes, original_write=original_write):
            writes.append(raw)
            return original_write(raw)

        view.write = write
        original_close = view.close
        closed = [False]

        def close(original_close=original_close, closed=closed, mode=mode):
            result = original_close()
            closed[0] = True
            return True if mode == "forced-cleanup" else result

        view.close = close
        error = None
        try:
            case.close_normally("antigravity", [], {}, case.deadline)
        except (AssertionError, TimeoutError) as exception:
            error = type(exception).__name__
        finally:
            # Only the owned counter child/renderer; forced cleanup here is never
            # a positive case's normal-exit receipt.
            if case.view is not None and not closed[0]:
                original_close()
        assert view.status is not None and not psutil.pid_exists(view.pid)
        assert not view.renderer.socket.exists()
        if mode == "missing-echo":
            assert error == "TimeoutError" and writes == [b"/exit"]
        else:
            assert writes == [b"/exit", b"\r"]
            if mode in ("nonzero", "forced-cleanup"):
                assert error == "AssertionError"
            else:
                assert error is None and view.status == 0 and case.view is None
        assert b"\x04" not in writes
        assert not psutil.Process().children(recursive=True)
        records.append(
            {
                "mode": mode,
                "error_type": error,
                "writes": [x.decode() for x in writes],
                "observed_exit": view.status,
                "close_actions": case.report.get("close_inputs", [{}])[0].get("actions"),
                "owned_child_reaped": True,
                "private_renderer_absent": True,
                "counter_negative_cleanup_not_acceptance": True,
            }
        )
print(
    json.dumps(
        {
            "cases": records,
            "Native_invocations": 0,
            "actual_current_Cycle_enter_wait_close_and_View_Renderer": True,
            "same_accepted_input_and_exit_oracles": True,
            "counter_remaining_cap": 1,
            "actual_fixture_bounds_changed": False,
            "historical_CI_cause_proved": False,
        },
        indent=2,
    )
)
