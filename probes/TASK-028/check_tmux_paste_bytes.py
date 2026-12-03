"""Disposable ordinary raw-PTY receiver: verify tmux framing, no Native client."""
import hashlib
import json
import re
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from git_harness.tmux import TmuxTransport

PAYLOAD = 'TASK012_CORE_世界\nexact second line'.encode()
FRAME = b'\x1b[200~' + PAYLOAD + b'\x1b[201~'
ACTOR = '''import os,sys,tty,time,select
from pathlib import Path
root=Path(sys.argv[1]);tty.setraw(0)
if sys.argv[2]=='on':os.write(1,b'\\x1b[?2004h')
(root/'ready').touch()
received=b'';deadline=time.monotonic()+5
while time.monotonic()<deadline:
 if select.select([0],[],[],.1)[0]:
  received+=os.read(0,65536)
  if received.endswith(b'~') or received.endswith(b'line'):break
(root/'received').write_bytes(received)
while not (root/'done').exists() and time.monotonic()<deadline:time.sleep(.01)
'''

def main():
    rows=[]
    with tempfile.TemporaryDirectory(prefix='task028-tmux-bytes-',dir='/tmp') as temporary:
        root=Path(temporary)
        actor=root/'actor.py';actor.write_text(ACTOR)
        socket=root/'server.sock'
        base=['tmux','-S',str(socket),'-f','/dev/null']
        def run(*args,input=None):
            return subprocess.run([*base,*args],input=input,capture_output=True,check=True,timeout=5).stdout
        try:
            run('new-session','-d','-s','anchor','sleep 30')
            for mode in ('off','on'):
                for label,flags,data in (
                    ('product-explicit-r', ['-r'], FRAME),
                    ('explicit-r-S', ['-r','-S'], FRAME),
                    ('payload-r-p', ['-r','-p'], PAYLOAD),
                ):
                    case=root/f'{mode}-{label}';case.mkdir()
                    command=shlex.join([sys.executable,'-I','-B',str(actor),str(case),mode])
                    pane=run('new-session','-d','-P','-F','#{pane_id}','-s',case.name,'-x','120','-y','40',command).decode().strip()
                    end=time.monotonic()+3
                    while not (case/'ready').exists() and time.monotonic()<end:time.sleep(.01)
                    assert (case/'ready').exists(),'raw actor startup timeout'
                    # This query only describes our disposable actor, never any agent pane.
                    bracket=run('display-message','-p','-t',pane,'#{bracket_paste_flag}').decode().strip()
                    transport=TmuxTransport()
                    syntax=transport._run(str(socket),['list-commands','paste-buffer'],5)
                    match=re.fullmatch(r'paste-buffer \(pasteb\) \[-([A-Za-z]+)\](?: \[[^\]\r\n]+\])*\n?',syntax)
                    assert match,repr(syntax)
                    supports_raw='S' in match[1]
                    if label=='explicit-r-S' and not supports_raw:
                        (case/'done').touch()
                        continue
                    transport._run(str(socket),['load-buffer','-b','fixture','-'],5,data.decode())
                    assert transport._run(str(socket),['save-buffer','-b','fixture','-'],5).encode()==data
                    transport._run(str(socket),['paste-buffer',*flags,'-b','fixture','-t',pane],5)
                    end=time.monotonic()+3
                    while not (case/'received').exists() and time.monotonic()<end:time.sleep(.01)
                    observed=(case/'received').read_bytes()
                    if label=='product-explicit-r' and supports_raw:
                        expected=b'^[[200~'+PAYLOAD+b'^[[201~'
                    elif label in ('product-explicit-r','explicit-r-S') or mode=='on':expected=FRAME
                    else:expected=PAYLOAD
                    assert observed==expected,(mode,label,observed.hex(),expected.hex())
                    rows.append(dict(mode=mode,variant=label,flags=flags,bracket_paste_flag=bracket,supports_raw_flag=supports_raw,command_syntax=syntax.strip(),loaded_bytes_exact=True,actual_TmuxTransport_run_load_save_paste=True,received_hex=observed.hex(),received_sha256=hashlib.sha256(observed).hexdigest(),expected_match=True,literal_caret_framing=observed.startswith(b'^[[200~')))
                    (case/'done').touch()
        finally:
            subprocess.run([*base,'kill-server'],capture_output=True,timeout=5)
    print(json.dumps(dict(tmux_version=subprocess.run(['tmux','-V'],capture_output=True,text=True,check=True).stdout.strip(),observations=rows,native_invocations=0,agent_panes_accessed=0,enter_keys_sent=0,limits='Local tmux/raw actor mechanism only; not hosted original rejection-time frame or Native parser branch'),indent=2))

if __name__=='__main__':main()
