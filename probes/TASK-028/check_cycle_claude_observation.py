"""Actual Cycle.View/parser, ordinary Python actors only; no hosted cause claim."""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.native.cycle_controller import Cycle, View
from tests.native.cycle_observation import closed_cycle_details

ACTOR = r'''import json,os,sys,time
from pathlib import Path
root=Path(sys.argv[1]); mode=sys.argv[2]
(root/'child.json').write_text(json.dumps({'tty':[os.isatty(i) for i in (0,1,2)],'same_parent':os.getppid()==int(sys.argv[3])}))
paint='\x1b[2J\x1b[H\x1b[37;1H'+'─'*120+'\x1b[38;1H❯\u00a0'+'\x1b[39;1H'+'─'*120+'\x1b[38;3H'
if mode=='cursor':paint+='\x1b[38;4H'
if mode=='modal':paint+='\x1b[2;1HSecurity notes: controlled synthetic modal\x1b[38;3H'
os.write(1,paint.encode());(root/'painted').touch()
while not (root/'release').exists():time.sleep(.005)
'''
PARENT = r'''import os,subprocess,sys,time
from pathlib import Path
root=Path(sys.argv[1]);mode=sys.argv[2];original=sys.stderr
if mode=='separate':sys.stderr=(root/'core.stderr').open('a',encoding='utf-8',buffering=1)
child=subprocess.Popen([sys.executable,'-I','-B','-c',sys.argv[3],str(root),mode,str(os.getpid())])
while not (root/'painted').exists():time.sleep(.005)
if mode in ('shared','separate'):
 print('warning: native integration did not confirm init; configure its first-start hook or extension',file=sys.stderr,flush=True)
(root/'ready').touch();code=child.wait()
if sys.stderr is not original:sys.stderr.close();sys.stderr=original
raise SystemExit(code)
'''
observations = []
for mode in ('clean', 'shared', 'separate', 'cursor', 'modal'):
    with tempfile.TemporaryDirectory(prefix='task028-cycle-observation-', dir='/tmp') as tmp:
        root = Path(tmp).resolve()
        capture = root / 'core.stderr'
        capture.touch(mode=0o600)
        env = {**os.environ, 'TERM': 'xterm-256color'}
        view = View([sys.executable, '-I', '-B', '-c', PARENT, str(root), mode, ACTOR], env, root)
        case = Cycle.__new__(Cycle)
        case.view, case.cwd, case.env, case.report, case.responses = view, root, env, {}, set()
        inputs = []
        original_write = view.write
        def write(data):
            inputs.append(data)
            return original_write(data)
        view.write = write
        try:
            until = time.monotonic() + 5
            while not (root / 'ready').exists():
                assert time.monotonic() < until
                view.pump()
            while (b'extension' if mode == 'shared' else b'\x1b[38;') not in view.output:
                assert time.monotonic() < until
                view.pump()
            frame = case.frame('claude', ['security'] if mode == 'modal' else [], {})
            result = case.claude_empty_input(frame)
            details = closed_cycle_details(case.report)
            assert result is (mode in {'clean', 'separate'}), (mode, details)
            assert details['claude_empty_input']['exact_match'] is result
            assert details['last_frame']['rows_status'] == 'available'
            assert len(details['last_frame']['rows']) == 40
            if mode == 'shared':
                assert any('warning: native integration' in row for row in details['last_frame']['rows'])
                assert details['claude_empty_input']['prompt_empty'] is False
            if mode == 'cursor':
                assert details['claude_empty_input']['cursor_x_two'] is False
            if mode == 'modal':
                assert frame == '' and details['claude_empty_input']['cursor_x'] is None
                assert any('controlled synthetic modal' in row for row in details['last_frame']['rows'])
                assert details['claude_empty_input']['frame_sha256'] != details['last_frame']['sha256']
            assert bool(capture.read_text()) is (mode == 'separate')
            assert capture.stat().st_mode & 0o777 == 0o600
            child = json.loads((root/'child.json').read_text())
            assert child == {'tty': [True, True, True], 'same_parent': True}
            assert not inputs
            (root/'release').touch()
            until = time.monotonic() + 5
            while view.status is None:
                assert time.monotonic() < until
                view.pump()
            assert view.status == 0
            observations.append({'mode': mode, 'guard_result': result,
                                 'cycle_details': details, 'terminal_input_calls': len(inputs),
                                 'native_child_all_fds_TTY': True, 'same_parent': True,
                                 'normal_parent_child_exit_zero': True})
        finally:
            assert not view.close()
print(json.dumps({'observations': observations, 'Native_invocations': 0,
                  'qualification': 'ordinary controlled Python parent/child and actual Cycle.View/parser; no historical hosted cause proof, guard fix or support acceptance'}, indent=2))
