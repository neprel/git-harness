"""Actual send/owner verification against disposable raw Python TTY, no Native."""
import json
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import psutil
from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from git_harness.tmux import TmuxTransport

PAYLOAD = 'TASK012_CORE_世界\nexact second line'
FRAME = ('\x1b[200~' + PAYLOAD + '\x1b[201~').encode()
ACTOR = '''import os,sys,tty,time,select
from pathlib import Path
root=Path(sys.argv[1]);tty.setraw(0)
if sys.argv[2]=='on':os.write(1,b'\\x1b[?2004h')
(root/'pid').write_text(str(os.getpid()))
(root/'ready').touch()
received=b'';deadline=time.monotonic()+6
while time.monotonic()<deadline:
 if select.select([0],[],[],.05)[0]:
  received+=os.read(0,65536)
  if received.endswith(b'\\x1b[201~'):break
(root/'received').write_bytes(received)
while not (root/'done').exists() and time.monotonic()<deadline:
 if select.select([0],[],[],.01)[0]:(root/'after').write_bytes(os.read(0,65536))
'''

class ObservedTransport(TmuxTransport):
    def __init__(self):
        self.operations=[]
        self.stored_exact=False
    def _run(self,socket,arguments,timeout,data=None,environment=None):
        self.operations.append(arguments)
        output=super()._run(socket,arguments,timeout,data,environment)
        if arguments[0]=='load-buffer':
            assert data.encode()==FRAME
            stored=super()._run(socket,['save-buffer','-b',arguments[2],'-'],timeout)
            self.stored_exact=stored.encode()==FRAME
            assert self.stored_exact
        return output


def main():
    rows=[]
    with tempfile.TemporaryDirectory(prefix='task028-send-',dir='/tmp') as temporary:
        root=Path(temporary);actor=root/'actor.py';actor.write_text(ACTOR)
        socket=str(root/'server.sock');base=['tmux','-S',socket,'-f','/dev/null']
        def run(*args):
            return subprocess.run([*base,*args],capture_output=True,text=True,check=True,timeout=5).stdout
        try:
            run('new-session','-d','-s','anchor','sleep 30')
            for mode in ('off','on'):
                for reject in (False,True):
                    case=root/f'{mode}-{reject}';case.mkdir()
                    pane=run('new-session','-d','-P','-F','#{pane_id}','-s',case.name,'-x','120','-y','40',shlex.join([sys.executable,'-I','-B',str(actor),str(case),mode])).strip()
                    end=time.monotonic()+3
                    while not (case/'ready').exists() and time.monotonic()<end:time.sleep(.01)
                    assert (case/'ready').exists()
                    pid=int((case/'pid').read_text())
                    session=NativeSession('fixture','ordinary',case,{'tmux_socket':socket,'tmux_pane_id':pane},owner=RuntimeOwner('fixture',ProcessIdentity(pid,psutil.Process(pid).create_time()),'fixture'))
                    expected_calls=[]
                    def verify(expected=None):
                        expected_calls.append(expected)
                        safe=True
                        if expected is not None:
                            assert expected==PAYLOAD
                            until=time.monotonic()+2
                            while not (case/'received').exists() and time.monotonic()<until:time.sleep(.01)
                            safe=(case/'received').read_bytes()==FRAME and not reject
                        return ProbeResult(True,Activity.IDLE,'ordinary byte fixture',safe_terminal=safe)
                    transport=ObservedTransport()
                    # Fixture creates new PTYs after imports. A real message CLI starts
                    # after its recipient PTY exists; refresh this memoized device map
                    # only in this long-lived counter, without replacing any guard.
                    from psutil import _psposix
                    _psposix.get_terminal_map.cache_clear()
                    assert transport._pane(session,5) is not None
                    result=transport.send(session,PAYLOAD,5,verify)
                    assert expected_calls==[None,None,PAYLOAD]
                    assert (case/'received').read_bytes()==FRAME
                    assert transport.stored_exact
                    operations=[args[0] for args in transport.operations]
                    paste=next(args for args in transport.operations if args[0]=='paste-buffer')
                    end=time.monotonic()+(.15 if reject else 1)
                    while not (case/'after').exists() and time.monotonic()<end:time.sleep(.01)
                    if reject:
                        assert result.status==DeliveryStatus.UNCERTAIN
                        assert 'send-keys' not in operations and not (case/'after').exists()
                    else:
                        assert result.status==DeliveryStatus.ACCEPTED
                        assert (case/'after').read_bytes()==b'\r'
                        assert operations.index('paste-buffer')<operations.index('send-keys')
                    assert operations[-1]=='delete-buffer'
                    assert run('list-buffers')==''
                    rows.append(dict(mode=mode,postpaste_refusal=reject,real_owner_foreground_and_pane_verified=True,fixture_new_pty_device_map_refreshed=True,stored_and_received_frame_exact=True,paste_flags=paste[1:paste.index('-b')],verify_calls_original_payload=True,result=result.status.value,separate_enter_received=not reject,no_enter_on_refusal=reject,buffers_removed=True))
                    (case/'done').touch()
        finally:subprocess.run([*base,'kill-server'],capture_output=True,timeout=5)
    print(json.dumps(dict(tmux_version=subprocess.run(['tmux','-V'],capture_output=True,text=True,check=True).stdout.strip(),observations=rows,native_invocations=0,agent_panes_accessed=0,limits='Ordinary byte/owner guard proof, not Native delivery acceptance or original hosted rejection-time facts'),indent=2))

if __name__=='__main__':main()
