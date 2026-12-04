"""Real ordinary PTY + exact Codex View and accepted cycle input ordering."""
import ast
import errno
import hashlib
import json
import os
import pty
import re
import select
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import MethodType, SimpleNamespace

import psutil

from git_harness.processes import ProcessIdentity
from git_harness.session import process_alive

BASE = 'f52d5afd10c098ce251c0025ef4c096c23054b79'
BASELINE_SHA256 = {'works/tests/native/codex/controller.py': '58350310ea2e0a4547ae1c763e0eeb57affd62acbcbdc55311234b61b5221fa6', 'works/tests/native/cycle_controller.py': '16e230b1795bcc4305ffe0415a61935d4e715f538193fb9fd059f023f00dc6b8', 'works/tests/native/claude/channel_controller.py': '2837aa033b546ccd5c4a45b89cabbeebd2955664788c30bedbba9c9d70fce9fd'}

def baseline(path):
    data = (Path(sys.argv[1])/path).read_bytes() if len(sys.argv)>1 else subprocess.check_output(['git','show',BASE+':'+path])
    assert hashlib.sha256(data).hexdigest()==BASELINE_SHA256[path]
    return data
source = baseline('works/tests/native/codex/controller.py')
view_class = next(n for n in ast.parse(source).body if isinstance(n, ast.ClassDef) and n.name == 'View')
methods = [n for n in view_class.body if isinstance(n, ast.FunctionDef) and n.name in {'pump', 'finish'}]
cls = ast.ClassDef(name='View', bases=[], keywords=[], body=methods, decorator_list=[])
cycle_source = baseline('works/tests/native/cycle_controller.py')
cycle = ast.parse(cycle_source)
enter = next(n for n in ast.walk(cycle) if isinstance(n, ast.FunctionDef) and n.name == 'enter')
wait = next(n for n in ast.walk(cycle) if isinstance(n, ast.FunctionDef) and n.name == 'wait')

ACTOR = r'''
import os,select,sys,tty,time
from pathlib import Path
tty.setraw(0)
mode,gate=sys.argv[1],Path(sys.argv[2])
os.write(1,b'ACTOR_READY\r\n')
text=bytearray();command=False;ready=False;partial=False
def consume(raw):
 global command
 for char in raw:
  if char==13:
   if ready:os._exit(5 if mode=='exit5' else 0)
   os.write(1,b'EARLY_ENTER\r\n')
  else:text.append(char)
 command=bytes(text)==b'/quit'
def commit():
 global ready
 if mode in {'chunked','ansi'}:os.write(1,b'it'+(b'\x1b[0m' if mode=='ansi' else b''))
 else:os.write(1,b'/quit')
 ready=True
while True:
 if select.select([0],[],[],.01)[0]:consume(os.read(0,1024))
 if command and not ready:
  if mode in {'chunked','ansi'} and not partial:
   os.write(1,b'/qu'+(b'\x1b[31m' if mode=='ansi' else b''));partial=True
  if mode in {'immediate','exit5'}:commit()
  elif mode!='missing' and gate.exists():
   # Parent releases only after the second pump. Drain any Enter already
   # queued before that release, making the asynchronous model deterministic.
   while select.select([0],[],[],0)[0]:consume(os.read(0,1024))
   commit()
'''

rows = []
plain_source = baseline('works/tests/native/claude/channel_controller.py')
plain_node = next(n for n in ast.parse(plain_source).body if isinstance(n,ast.FunctionDef) and n.name=='plain')
plain_ns={'re':re};exec(compile(ast.Module(body=[plain_node],type_ignores=[]),'existing-pure-plain','exec'),plain_ns)
current=Path('tests/native/codex/controller.py').read_text()
current_class=next(n for n in ast.parse(current).body if isinstance(n,ast.ClassDef) and n.name=='View')
current_methods=[n for n in current_class.body if isinstance(n,ast.FunctionDef) and n.name in {'pump','finish'}]
for approach in ('legacy', 'accepted-cycle-enter', 'current-source'):
    for mode, expected in [('immediate', 0), ('delayed', 0), ('chunked', 0), ('ansi', 0), ('missing', 0), ('exit5', 0), ('exit5', 5)]:
        with tempfile.TemporaryDirectory(prefix='task016-quit-counter-', dir='/tmp') as temporary:
            root = Path(temporary);gate = root / 'echo-gate'
            scope = {'os': os, 're':re, 'errno': errno, 'select': select, 'time': time, 'Path': Path,
                     'psutil': psutil, 'ProcessIdentity': ProcessIdentity, 'process_alive': process_alive,
                     'TIMING': {'close': 35}, 'remaining': lambda cap: min(cap, 1.0),
                     'checkpoint': lambda *args, **kwargs: None, 'OUT': root,
                     'report': {}, 'active': None}
            selected=cls if approach!='current-source' else ast.ClassDef(name='View',bases=[],keywords=[],body=current_methods,decorator_list=[])
            exec(compile(ast.fix_missing_locations(ast.Module(body=[selected], type_ignores=[])), 'exact-View', 'exec'), scope)
            view = scope['View'].__new__(scope['View'])
            view.transcript, view.status, view.proof = bytearray(), None, None
            view.trust_seen = view.trust_selected = None;view.trust_confirmed = False
            view.state, view.timer, view.name = {}, None, 'ordinary'
            view.native = SimpleNamespace(endpoints={'socket': str(root / 'absent/socket')})
            view.endpoint = SimpleNamespace(physical=root / 'absent-endpoint')
            pid, master = pty.fork()
            if pid == 0:
                os.chdir(root)
                os.execve(sys.executable, [sys.executable, '-I', '-c', ACTOR, mode, str(gate)], {'HOME': str(root), 'PATH': '/usr/bin:/bin'})
            view.pid, view.master = pid, master
            identity = ProcessIdentity(pid, psutil.Process(pid).create_time())
            view.owner, view.tui = SimpleNamespace(process=identity), identity
            writes = [];forced = False;accepted = False;actions = []
            def tracked_write(fd,raw):
                writes.append(raw.hex());return os.write(fd,raw)
            scope['os']=SimpleNamespace(write=tracked_write,read=os.read,waitpid=os.waitpid,waitstatus_to_exitcode=os.waitstatus_to_exitcode,close=os.close,WNOHANG=os.WNOHANG)
            try:
                until = time.monotonic() + 5
                while b'ACTOR_READY' not in view.transcript and time.monotonic() < until:view.pump()
                assert b'ACTOR_READY' in view.transcript and view.status is None
                marker = len(view.transcript);pumps = [0];original_pump = view.pump
                def pump():
                    pumps[0] += 1
                    if pumps[0] >= 2:gate.touch()
                    original_pump()
                view.pump = pump
                if approach in {'legacy','current-source'}:
                    view.finish(expected)
                    accepted = True
                else:
                    def write(raw):
                        writes.append(raw.hex());os.write(master, raw)
                    def screen():
                        view.pump();return plain_ns['plain'](view.transcript[marker:])
                    view.write, view.screen = write, screen
                    ns = {'time': time, 'sys': sys, 'controlled_view': lambda frame, environment: frame.splitlines()}
                    exec(compile(ast.Module(body=[enter, wait], type_ignores=[]), 'exact-cycle-enter', 'exec'), ns)
                    end = time.monotonic() + 1.0
                    actor = SimpleNamespace(view=view, env={}, report={}, server=SimpleNamespace(rejections=[]), deadline=end)
                    actor.operation_deadline = lambda cap, until: min(end, until, time.monotonic() + cap)
                    actor.frame = lambda *args: screen()
                    actor.wait = MethodType(ns['wait'], actor)
                    ns['enter'](actor, 'codex', [], {}, '/quit', end, paste=False)
                    actions = actor.report['close_inputs'][0]['actions']
                    while view.status is None and time.monotonic() < end:view.pump()
                    actual = os.waitstatus_to_exitcode(view.status) if view.status is not None else None
                    assert actual == expected
                    assert process_alive(identity) is False
                    accepted = True
            except (AssertionError, TimeoutError, OSError):
                pass
            finally:
                if view.status is None:
                    forced = True
                    with __import__('contextlib').suppress(ProcessLookupError):os.kill(pid, signal.SIGKILL)
                    os.waitpid(pid, 0)
                with __import__('contextlib').suppress(OSError):os.close(master)
            desired = mode in {'immediate', 'exit5'} and (mode != 'exit5' or expected == 5) or approach != 'legacy' and mode in {'delayed', 'chunked', 'ansi'}
            assert accepted is desired, (approach, mode, expected, accepted)
            rows.append({'approach': approach, 'mode': mode, 'expected_exit': expected,
                         'accepted': accepted, 'early_Enter_observed': b'EARLY_ENTER' in view.transcript,
                         'legacy_recorded_exit': view.state.get('exit'), 'counter_forced_cleanup': forced,
                         'accepted_cycle_actions': actions, 'writes_hex': writes, 'current_close_fields':{k:v for k,v in view.state.items() if k in {'expected_close_exit','quit_echo_observed','quit_enter_sent','close_warnings'}}})
print(json.dumps({'baseline': BASE, 'current_source_sha256':hashlib.sha256(current.encode()).hexdigest(),'cases': rows, 'all_children_reaped': True,
                  'fixture_close_cap_unchanged': 35, 'counter_remaining_clamped_to': 1.0,
                  'Native_invocations': 0,
                  'qualification': 'Exact View legacy methods and accepted cycle enter/wait with ordinary PTY actor and controlled screen boundary. Delayed/chunked echo model is not proof of the hosted Native cause or its missing actual exit.'}, indent=2))
