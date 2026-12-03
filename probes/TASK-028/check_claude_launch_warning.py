"""Ordinary Core-warning callback + child TUI counter; separate Python stderr only."""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
from tests.native.claude.channel_controller import View
from tests.native.claude.controller import managed_mcp_selection

warning="warning: native integration did not confirm init; configure its first-start hook or extension\n"
actor='''import os,sys,json,time
from pathlib import Path
root=Path(sys.argv[1]);(root/'child.json').write_text(json.dumps({'pid':os.getpid(),'ppid':os.getppid(),'pgid':os.getpgrp(),'cwd':os.getcwd(),'tty':[os.isatty(i) for i in (0,1,2)],'marker':os.environ['TASK028_MARKER']}))
menu='New MCP server found in this project: git-harness\\r\\n  Use this MCP server\\r\\n  Use this and all future MCP servers in this project\\r\\n❯ Continue without using this MCP server\\r\\nEnter to confirm · Esc to cancel'
os.write(1,('\\x1b[2J\\x1b[H'+menu+'\\x1b[4;1H').encode());(root/'painted').touch()
while not (root/'release').exists():time.sleep(0.005)
'''
parent='''import os,sys,subprocess,time
from pathlib import Path
root=Path(sys.argv[1]);original=sys.stderr
if sys.argv[2]=='separate':sys.stderr=(root/'core.stderr').open('a',encoding='utf-8',buffering=1)
child=subprocess.Popen([sys.executable,'-I','-B','-c',sys.argv[3],str(root)])
while not (root/'painted').exists():time.sleep(0.005)
print('warning: native integration did not confirm init; configure its first-start hook or extension',file=sys.stderr,flush=True)
(root/'warned').touch();code=child.wait()
if sys.stderr is not original:sys.stderr.close();sys.stderr=original
raise SystemExit(code)
'''
rows=[]
for mode in ('shared','separate'):
    with tempfile.TemporaryDirectory(prefix='gh-launch-warning-',dir='/tmp') as temporary:
        root=Path(temporary).resolve();capture=root/'core.stderr';capture.touch(mode=0o600)
        view=View([sys.executable,'-I','-B','-c',parent,str(root),mode,actor],{**os.environ,'TERM':'xterm-256color','TASK028_MARKER':'same-controlled-marker'},root)
        try:
            end=time.monotonic()+4
            while not (root/'warned').exists():
                assert time.monotonic()<end;view.pump()
            frame=''
            while True:
                view.pump();frame=view.renderer.capture()
                if ('warning: native integration' in frame) if mode=='shared' else ('Continue without using this MCP server' in frame):break
                assert time.monotonic()<end
            result=None
            try:result=managed_mcp_selection(frame)
            except RuntimeError:assert mode=='shared'
            assert result==(2 if mode=='separate' else None)
            child=json.loads((root/'child.json').read_text());assert child['ppid']==view.pid and child['pgid']==os.getpgid(view.pid)
            assert child['tty']==[True,True,True] and child['cwd']==str(root) and child['marker']=='same-controlled-marker'
            assert capture.read_text()==(warning if mode=='separate' else '')
            assert capture.stat().st_mode&0o777==0o600
            (root/'release').touch();end=time.monotonic()+3
            while view.status is None:assert time.monotonic()<end;view.pump()
            assert view.status==0
            rows.append({'mode':mode,'strict_selected_index':result,'warning_in_menu':mode=='shared','warning_preserved_private0600':mode=='separate','child_same_parent_group_cwd_environment':True,'child_stdin_stdout_stderr_all_TTY':True,'normal_parent_child_exit_zero':True})
        finally:assert not view.close()
print(json.dumps({'observations':rows,'native_invocations':0,'terminal_input_calls':0,'qualification':'ordinary Python parent/child with exact Core warning literal; not hosted paint timing or Native support proof'},indent=2))
